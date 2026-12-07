"""API REST — contrato en specs/001-pulso-fv/contracts/api.md."""
import logging
import zipfile
from contextlib import asynccontextmanager
from datetime import date
from typing import Literal

import redis
from fastapi import Depends, FastAPI, HTTPException, Request, Response
from fastapi.exception_handlers import request_validation_exception_handler
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel, Field

from . import consultas, cumplimiento, db, flujo, lexico
from .config import config

log = logging.getLogger("pulsofv")


@asynccontextmanager
async def ciclo_vida(_: FastAPI):
    yield
    db.cerrar()


# Sin documentación interactiva en producción: no se publica el mapa de la API
app = FastAPI(title="Pulso FV · simulador del flujo", version="1.0.0", lifespan=ciclo_vida,
              docs_url=None, openapi_url=None, redoc_url=None)
app.add_middleware(CORSMiddleware, allow_origins=config().cors, allow_methods=["GET", "POST"],
                   allow_headers=["content-type", "x-requested-with"])

CABECERA_PORTAL = "portal-pulsofv"


@app.exception_handler(RequestValidationError)
async def error_de_validacion(request: Request, exc: RequestValidationError):
    if request.url.path == "/api/flujo/analizar":
        detalle = [{k: error[k] for k in ("type", "loc", "msg")} for error in exc.errors()]
        return JSONResponse({"detail": detalle}, status_code=422)
    return await request_validation_exception_handler(request, exc)


def desde_el_portal(request: Request) -> None:
    """Las acciones que escriben exigen una cabecera propia: obliga a un preflight CORS, así que otra web no
    puede dispararlas desde el navegador de un visitante (solo se permite el origen del portal)."""
    if request.headers.get("x-requested-with") != CABECERA_PORTAL:
        raise HTTPException(403, "Petición no permitida")


def _contenido() -> dict:
    c = consultas.contenido()
    if not c:
        raise HTTPException(404, "El contenido de la actividad no está cargado")
    return c


def _casos_publicos(c: dict) -> list[dict]:
    """Casos de muestra sin la etiqueta esperada (esa solo la usa la evaluación en lote)."""
    muestras = flujo.muestras_a_fecha(c["casos"], date.today())
    return [{k: v for k, v in x.items() if k != "esperado"} for x in sorted(muestras, key=lambda x: x["orden"])]


# ── Salud ───────────────────────────────────────────────────────────────────
@app.get("/api/health")
def health():
    estado = {"db": False, "redis": False}
    try:
        estado["db"] = db.uno("select 1 as ok")["ok"] == 1
    except Exception as e:
        log.warning("db no responde: %s", e)
    try:
        estado["redis"] = bool(redis.Redis.from_url(config().redis_url, socket_timeout=2).ping())
    except Exception as e:
        log.warning("redis no responde: %s", e)
    ok = all(estado.values())
    return JSONResponse({"status": "ok" if ok else "degradado", **estado}, status_code=200 if ok else 503)


# ── Contenido de la actividad ───────────────────────────────────────────────
@app.get("/api/contenido")
def contenido():
    """Textos del documento (de fuente/contenido.py), el enunciado y los parámetros del simulador."""
    c = _contenido()
    return {k: v for k, v in c.items() if k != "casos"} | {"canales": lexico.CANALES}


@app.get("/api/resumen")
def resumen():
    c = _contenido()
    req = cumplimiento.requisitos()
    ultima = None
    try:
        ultima = consultas.ultima_evaluacion()
    except Exception:
        log.warning("No se pudo leer la última evaluación")
    return {"portada": c["portada"], "resumen": c["resumen"], "n_herramientas": len(c["herramientas"]),
            "n_pasos": len(c["flujo"]), "n_referencias": len(c["referencias"]), "n_casos": len(c["casos"]),
            "cumplimiento": {"cumplidos": sum(q["cumplido"] for q in req), "total": len(req)},
            "analisis": consultas.total_analisis(), "evaluacion": ultima and ultima.get("resultado", {}).get("metricas")}


@app.get("/api/cumplimiento")
def get_cumplimiento():
    _contenido()
    return cumplimiento.requisitos()


# ── Simulador del flujo (cálculo inmediato, sin guardar el texto) ───────────
@app.get("/api/casos")
def casos(response: Response):
    response.headers["Cache-Control"] = "no-store"
    return _casos_publicos(_contenido())


class PeticionFlujo(BaseModel):
    texto: str = Field(min_length=10, max_length=4000)
    canal: Literal["llamada", "correo", "formulario", "visita"] = "correo"
    fecha_recepcion: date | None = None
    caso_id: str | None = Field(None, pattern=r"^C\d{2}$")


@app.post("/api/flujo/analizar", dependencies=[Depends(desde_el_portal)])
def analizar(p: PeticionFlujo):
    """Corre los diez pasos del flujo. El texto no se guarda: solo un registro anónimo del resultado agregado."""
    c = _contenido()
    hoy = date.today()
    muestras = flujo.muestras_a_fecha(c["casos"], hoy)
    texto = flujo.normalizar(p.texto)
    recepcion = p.fecha_recepcion or hoy
    orden = None
    for original, actual in zip(c["casos"], muestras, strict=True):
        if actual["id"] != p.caso_id:
            continue
        if p.canal == actual["canal"] and any(
            texto == flujo.normalizar(version["texto"]) and (
                p.fecha_recepcion is None or p.fecha_recepcion.isoformat() == version["fecha_recepcion"]
            )
            for version in (actual, original)
        ):
            texto = actual["texto"]
            recepcion = date.fromisoformat(actual["fecha_recepcion"])
            orden = actual["orden"]
        break
    if recepcion > hoy:
        raise HTTPException(422, "La fecha de recepción no puede ser futura")
    base = flujo.preparar_base(muestras, orden)
    r = flujo.analizar(texto, p.canal, recepcion, base, hoy=hoy, parametros=c.get("parametros"))
    r["pasos"] = _con_documento(r["pasos"], c)
    try:
        consultas.registrar_analisis(p.canal, r["resumen"], r["huella"])
    except Exception:
        log.warning("No se pudo registrar el análisis (el resultado se entrega igual)")
    return r


def _con_documento(pasos: list[dict], c: dict) -> list[dict]:
    """A cada paso se le agrega lo que dice el documento (el texto de la fase del flujo), para que se lea al lado."""
    actores = c.get("actores_flujo", [])
    for p in pasos:
        i = p["fase"] - 1
        p["texto_documento"] = c["flujo"][i] if 0 <= i < len(c["flujo"]) else None
        p["actor_documento"] = actores[i] if 0 <= i < len(actores) else None
    return pasos


# ── Evaluación en lote del simulador (Celery) ───────────────────────────────
@app.post("/api/evaluacion", status_code=202, dependencies=[Depends(desde_el_portal)])
def evaluar():
    from .tareas import evaluar_muestra

    _contenido()
    e = consultas.crear_evaluacion()
    try:
        r = evaluar_muestra.apply_async(args=[e["id"]], task_id=e["id"])
    except Exception as ex:
        log.exception("No se pudo encolar la evaluación")
        consultas.fallar_evaluacion(e["id"], "La cola de trabajos no está disponible.")
        raise HTTPException(503, "La cola de trabajos no está disponible") from ex
    consultas.asignar_tarea_evaluacion(e["id"], r.id)
    return {"id": e["id"], "estado": e["estado"]}


@app.get("/api/evaluacion/ultima")
def evaluacion_ultima():
    e = consultas.ultima_evaluacion()
    if not e:
        raise HTTPException(404, "Todavía no hay evaluaciones")
    return e


@app.get("/api/evaluacion/{eid}")
def evaluacion(eid: str):
    try:
        e = consultas.evaluacion(eid)
    except Exception:
        e = None  # un id que no es uuid
    if not e:
        raise HTTPException(404, "Evaluación no encontrada")
    return e


# ── Entregables ─────────────────────────────────────────────────────────────
def _entrega(archivos: list[dict]) -> dict | None:
    """El paquete oficial de entrega, con su contenido leído del propio archivo (no de una lista fija)."""
    registro = next((a for a in archivos if a["tipo"] == "Paquete"), None)
    if not registro:
        return None
    ruta = config().dir_entregables / registro["ruta"]
    if not ruta.is_file():
        return None
    with zipfile.ZipFile(ruta) as z:
        contenido_zip = [{"nombre": i.filename.split("/", 1)[-1], "bytes": i.file_size} for i in z.infolist() if not i.is_dir()]
        leeme = next((z.read(i).decode() for i in z.namelist() if i.endswith("LEEME.md")), "")
    return {**registro, "contenido": contenido_zip, "leeme": leeme}


@app.get("/api/entregables")
def entregables():
    archivos = consultas.entregables()
    return {"archivos": archivos, "total_bytes": sum(a["bytes"] for a in archivos), "entrega": _entrega(archivos),
            "ultimo_paquete": consultas.ultimo_paquete(), "recientes": consultas.paquetes_recientes()}


@app.get("/api/entregables/archivo")
def entregable_archivo(ruta: str, ver: bool = False):
    """Descarga (o muestra en línea, con ver=1) un archivo del catálogo. Solo se sirven rutas registradas."""
    registro = consultas.entregable_por_ruta(ruta)
    base = config().dir_entregables.resolve()
    destino = (base / ruta).resolve() if registro else None
    if not registro or base not in destino.parents or not destino.is_file():
        raise HTTPException(404, "Archivo no encontrado")
    tipos = {
        ".docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        ".md": "text/markdown",
        ".yaml": "text/plain",
        ".yml": "text/plain",
    }
    return FileResponse(destino, filename=destino.name, media_type=tipos.get(destino.suffix.lower()),
                        content_disposition_type="inline" if ver else "attachment")


@app.post("/api/entregables/generar", status_code=202, dependencies=[Depends(desde_el_portal)])
def entregables_generar():
    from .tareas import generar_entregable

    # Si ya se está generando uno, o el último sigue vigente (posterior al catálogo desplegado), se reutiliza
    en_curso = consultas.paquete_en_curso()
    if en_curso:
        return {"paquete_id": en_curso["id"], "reutilizado": True}
    ultimo = consultas.ultimo_paquete()
    if ultimo and (config().dir_paquetes / ultimo["archivo"]).is_file() and \
            ultimo["completado_en"].timestamp() > _version_catalogo():
        return {"paquete_id": ultimo["id"], "reutilizado": True}

    p, reservado = consultas.reservar_paquete()
    if not reservado:
        return {"paquete_id": p["id"], "reutilizado": True}
    try:
        r = generar_entregable.apply_async(args=[p["id"]], task_id=p["id"])
    except Exception as e:
        log.exception("No se pudo encolar el paquete")
        consultas.fallar_paquete(p["id"], "La cola de trabajos no está disponible.")
        raise HTTPException(503, "La cola de trabajos no está disponible") from e
    consultas.asignar_tarea_paquete(p["id"], r.id)
    return {"paquete_id": p["id"]}


def _version_catalogo() -> float:
    base = config().dir_entregables
    return max((f.stat().st_mtime for f in base.rglob("*") if f.is_file()), default=0.0)


@app.get("/api/entregables/paquete/{pid}")
def entregables_paquete(pid: str):
    try:
        p = consultas.paquete(pid)
    except Exception:
        p = None
    if not p:
        raise HTTPException(404, "Paquete no encontrado")
    return p


@app.get("/api/entregables/paquete/{pid}/descargar")
def entregables_descargar(pid: str):
    try:
        p = consultas.paquete(pid)
    except Exception:
        p = None
    if not p or p["estado"] != "completada":
        raise HTTPException(404, "El paquete no existe o todavía no está listo")
    destino = config().dir_paquetes / p["archivo"]
    if not destino.is_file():
        raise HTTPException(410, "El archivo del paquete ya no está en el servidor; genera uno nuevo")
    return FileResponse(destino, filename=p["archivo"], media_type="application/zip")
