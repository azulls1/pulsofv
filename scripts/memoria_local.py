# -*- coding: utf-8 -*-
"""Sustituye en memoria las consultas SQL de backend/app/consultas.py para correr la API sin Postgres ni Redis.
Lo usan scripts/servidor_local.py (prueba del portal en local) y las pruebas de backend/tests (conftest.py)."""
import re
import uuid
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
from pathlib import Path
from threading import RLock


def ahora():
    return datetime.now(timezone.utc)


def instalar(consultas, contenido: dict, raiz: Path) -> dict:
    """Reemplaza las funciones de `consultas` por versiones en memoria. Devuelve los almacenes para inspeccionarlos."""
    est = {"analisis": [], "evaluaciones": {}, "paquetes": {}}

    consultas.contenido = lambda: {**contenido, "actualizado_en": ahora()}
    consultas.registrar_analisis = lambda canal, resumen, huella: est["analisis"].append(
        {"canal": canal, "veredicto": resumen["veredicto_triage"], "huella": huella, **{k: resumen[k] for k in ("caso_valido", "grave", "posible_duplicado", "prioridad")}})
    consultas.total_analisis = lambda: len(est["analisis"])
    consultas.purgar_analisis = lambda conservar=5000: None

    E = est["evaluaciones"]
    consultas.crear_evaluacion = lambda: E.setdefault(i := str(uuid.uuid4()), {
        "id": i, "estado": "pendiente", "resultado": None, "error": None, "duracion_ms": None, "creado_en": ahora(), "completado_en": None})
    consultas.asignar_tarea_evaluacion = lambda eid, t: None

    def terminar_evaluacion(eid, estado, **campos):
        fila = E.get(eid)
        if fila and fila["estado"] == "pendiente":
            fila.update(estado=estado, completado_en=ahora(), **campos)

    consultas.completar_evaluacion = lambda eid, r: terminar_evaluacion(eid, "completada", resultado=r, duracion_ms=r["duracion_ms"])
    consultas.fallar_evaluacion = lambda eid, e: terminar_evaluacion(eid, "error", error=e)
    consultas.evaluacion = lambda eid: E.get(eid)
    consultas.ultima_evaluacion = lambda: next((e for e in reversed(E.values()) if e["estado"] == "completada"), None)
    consultas.purgar_evaluaciones = lambda conservar=100: None

    def catalogo():
        sql = (raiz / "db" / "catalogo_entregables.sql").read_text(encoding="utf-8")
        filas = re.findall(r"\(\s*'([^']*)', '([^']*)', '([^']*)', '([^']*)', '([^']*)', (\d+), '([0-9a-f]{64})', (\d+)\)", sql)
        return [{"ruta": f[0], "nombre": f[1], "tipo": f[2], "criterio": f[3], "detalle": f[4], "bytes": int(f[5]), "sha256": f[6]} for f in filas]

    consultas.entregables = catalogo
    consultas.entregable_por_ruta = lambda ruta: next((a for a in catalogo() if a["ruta"] == ruta), None)
    P = est["paquetes"]
    bloqueo = RLock()

    def paquete_en_curso():
        with bloqueo:
            limite = ahora() - timedelta(seconds=consultas.VIGENCIA_PAQUETE_SEGUNDOS)
            return next((p for p in P.values() if p["estado"] == "pendiente" and p["creado_en"] > limite), None)

    def reservar_paquete():
        with bloqueo:
            if p := paquete_en_curso():
                return p, False
            for p in P.values():
                if p["estado"] == "pendiente":
                    p.update(estado="error", error="La reserva del paquete expiró.", completado_en=ahora())
            i = str(uuid.uuid4())
            p = {"id": i, "estado": "pendiente", "archivo": None, "n_archivos": None,
                 "bytes": None, "sha256": None, "error": None, "creado_en": ahora(), "completado_en": None}
            P[i] = p
            return p, True

    @contextmanager
    def bloquear_paquete(pid):
        with bloqueo:
            p = P.get(pid)
            if not p or p["estado"] != "pendiente":
                yield None
                return

            def completar(archivo, n, bytes_, sha):
                p.update(estado="completada", archivo=archivo, n_archivos=n, bytes=bytes_, sha256=sha, completado_en=ahora())

            yield completar

    def archivos_paquetes():
        with bloqueo:
            return [p.copy() for p in P.values() if p["archivo"] or p["estado"] == "pendiente"]

    consultas.reservar_paquete = reservar_paquete
    consultas.bloquear_paquete = bloquear_paquete
    consultas.asignar_tarea_paquete = lambda pid, t: None
    consultas.fallar_paquete = lambda pid, e: P[pid].update(estado="error", error=e)
    consultas.paquete = lambda pid: P.get(pid)
    consultas.paquete_en_curso = paquete_en_curso
    consultas.ultimo_paquete = lambda: next((p for p in reversed(P.values()) if p["estado"] == "completada"), None)
    consultas.paquetes_recientes = lambda n=5: list(reversed(P.values()))[:n]
    consultas.archivos_paquetes = archivos_paquetes
    consultas.purgar_paquetes = lambda conservar: None
    return est
