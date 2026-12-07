"""Contrato HTTP: validación, cabecera anti-CSRF, el texto no se guarda, casos de muestra y entregables."""
import zipfile
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from datetime import date, timedelta
from threading import Barrier
from types import SimpleNamespace

import pytest

from app import config, main, tareas

TEXTO = ("Soy el Dr. Luis Prado, correo l.prado@clinicaejemplo.mx. Mi paciente, mujer de 40 años, empezó metformina de 850 mg "
         "el 1 de diciembre de 2026 y el 3 de diciembre de 2026 presentó diarrea. Fue hospitalizada.")


def _fijar_hoy(monkeypatch, hoy):
    class FechaFija(date):
        @classmethod
        def today(cls):
            return hoy

    monkeypatch.setattr(main, "date", FechaFija)


def test_analizar_devuelve_los_diez_pasos(cliente):
    r = cliente.post("/api/flujo/analizar", json={"texto": TEXTO, "canal": "correo"})
    assert r.status_code == 200
    j = r.json()
    assert len(j["pasos"]) == 10 and j["resumen"]["grave"] is True and j["resumen"]["requiere_revision_humana"] is True
    # cada paso trae lo que dice el documento en su fase
    assert all(p["texto_documento"] for p in j["pasos"])
    assert "Text Analytics for health" in j["pasos"][3]["texto_documento"]


def test_las_escrituras_exigen_la_cabecera_del_portal(cliente):
    cliente.headers.pop("X-Requested-With")
    assert cliente.post("/api/flujo/analizar", json={"texto": TEXTO}).status_code == 403
    assert cliente.post("/api/evaluacion").status_code == 403
    assert cliente.post("/api/entregables/generar").status_code == 403


def test_el_texto_no_se_guarda_solo_agregados_anonimos(cliente, memoria):
    cliente.post("/api/flujo/analizar", json={"texto": TEXTO})
    assert len(memoria["analisis"]) == 1
    guardado = str(memoria["analisis"][0])
    assert "Prado" not in guardado and "metformina" not in guardado and "diarrea" not in guardado
    assert set(memoria["analisis"][0]) == {"canal", "veredicto", "huella", "caso_valido", "grave", "posible_duplicado", "prioridad"}


def test_el_analisis_solo_publica_evidencia_verificada_o_enmascarada(cliente):
    texto = ("Nombre registrado: JUANA XOCOTZIN, folio SECRETOPRUEBA123. Mujer de 37 años. "
             "Llamo por xocotzin y tomó el medicamento Xocotzin. Después de la amoxicilina tuvo mareo.")
    r = cliente.post("/api/flujo/analizar", json={"texto": texto})
    assert r.status_code == 200
    assert all(dato not in r.text.lower() for dato in ("juana", "xocotzin", "secretoprueba123"))
    assert "texto_seudonimizado" not in r.json()
    assert next(f for f in r.json()["campos"]["farmacos"] if f["catalogado"])["evidencia"]["texto"] == "amoxicilina"


def test_el_error_de_validacion_no_devuelve_el_texto_recibido(cliente):
    texto = "FOLIOPRIVADO " * 400
    r = cliente.post("/api/flujo/analizar", json={"texto": texto})
    assert r.status_code == 422
    assert "FOLIOPRIVADO" not in r.text


def test_validacion_de_entradas(cliente):
    assert cliente.post("/api/flujo/analizar", json={"texto": "corto"}).status_code == 422
    assert cliente.post("/api/flujo/analizar", json={"texto": "x" * 4001}).status_code == 422
    assert cliente.post("/api/flujo/analizar", json={"texto": TEXTO, "canal": "paloma"}).status_code == 422
    assert cliente.post("/api/flujo/analizar", json={"texto": TEXTO, "fecha_recepcion": "2099-01-01"}).status_code == 422
    assert cliente.post("/api/flujo/analizar", json={"texto": TEXTO, "caso_id": "../etc"}).status_code == 422


def test_un_caso_de_muestra_no_se_compara_consigo_mismo(cliente, caso):
    c01, c06 = caso("C01"), caso("C06")
    a = cliente.post("/api/flujo/analizar", json={"texto": c01["texto"], "canal": c01["canal"], "caso_id": "C01", "fecha_recepcion": c01["fecha_recepcion"]}).json()
    b = cliente.post("/api/flujo/analizar", json={"texto": c06["texto"], "canal": c06["canal"], "caso_id": "C06", "fecha_recepcion": c06["fecha_recepcion"]}).json()
    assert a["resumen"]["posible_duplicado"] is False and b["resumen"]["posible_duplicado"] is True


@pytest.mark.parametrize("cambio", [
    {"texto": "Se agrega una nota al reporte."},
    {"canal": "visita"},
    {"fecha_recepcion": "2026-11-25"},
])
def test_caso_id_solo_identifica_una_muestra_sin_cambios(cliente, caso, cambio, monkeypatch):
    _fijar_hoy(monkeypatch, date(2026, 12, 6))
    c = caso("C01")
    datos = {k: c[k] for k in ("texto", "canal", "fecha_recepcion")} | cambio
    if "texto" in cambio:
        datos["texto"] = c["texto"] + " " + cambio["texto"]
    editado = cliente.post("/api/flujo/analizar", json={**datos, "caso_id": c["id"]})
    sin_id = cliente.post("/api/flujo/analizar", json=datos)
    assert editado.status_code == sin_id.status_code == 200
    assert editado.json() == sin_id.json()
    assert editado.json()["resumen"]["posible_duplicado"]


@pytest.mark.parametrize("hoy", [date(2024, 3, 5), date(2031, 1, 4)])
def test_las_muestras_desplazan_recepcion_fechas_y_plazo_por_igual(cliente, caso, casos, monkeypatch, hoy):
    _fijar_hoy(monkeypatch, hoy)
    delta = hoy - date(2026, 12, 6)
    publicadas = cliente.get("/api/casos").json()
    assert [c["fecha_recepcion"] for c in publicadas] == [
        (date.fromisoformat(c["fecha_recepcion"]) + delta).isoformat() for c in casos
    ]
    c02 = publicadas[1]
    fecha_reaccion = date(2026, 11, 23) + delta
    assert str(fecha_reaccion.year) in c02["texto"] and "2026" not in c02["texto"]

    for muestra in (c02, caso("C02")):
        pedido = {"caso_id": "C02", **{k: muestra[k] for k in ("texto", "canal", "fecha_recepcion")}}
        r = cliente.post("/api/flujo/analizar", json=pedido)
        assert r.status_code == 200
        resultado = r.json()
        assert resultado["entrada"]["fecha_recepcion"] == (hoy - timedelta(days=11)).isoformat()
        assert resultado["resumen"]["fecha_limite"] == (hoy + timedelta(days=4)).isoformat()
        assert resultado["resumen"]["plazo_estado"] == "en_plazo"
        assert fecha_reaccion.isoformat() in [f["fecha"] for f in resultado["campos"]["fechas"]]

    c06 = publicadas[5]
    r = cliente.post("/api/flujo/analizar", json={"caso_id": c06["id"], "texto": c06["texto"], "canal": c06["canal"]})
    assert r.status_code == 200
    assert r.json()["entrada"]["fecha_recepcion"] == c06["fecha_recepcion"]
    assert r.json()["resumen"]["posible_duplicado"] is True


def test_un_reporte_editado_conserva_la_fecha_que_indico_el_usuario(cliente, caso, monkeypatch):
    _fijar_hoy(monkeypatch, date(2031, 1, 4))
    c02 = caso("C02")
    fecha = "2026-11-25"
    r = cliente.post("/api/flujo/analizar", json={
        "caso_id": c02["id"], "texto": c02["texto"] + " Nota adicional.", "canal": c02["canal"], "fecha_recepcion": fecha,
    })
    assert r.status_code == 200
    assert r.json()["entrada"]["fecha_recepcion"] == fecha
    assert r.json()["resumen"]["plazo_estado"] == "vencido"


def test_analisis_excluye_un_caso_con_recepcion_posterior(cliente, caso):
    c = caso("C06")
    r = cliente.post("/api/flujo/analizar", json={**c, "fecha_recepcion": "2026-11-23"})
    assert r.status_code == 200
    assert not r.json()["resumen"]["posible_duplicado"]
    duplicado = next(p for p in r.json()["pasos"] if p["id"] == "duplicado")
    assert duplicado["resumen"] == "Sin duplicados entre 0 caso(s) de la base de demostración."


def test_los_casos_publicos_no_traen_la_etiqueta_esperada(cliente):
    casos = cliente.get("/api/casos").json()
    assert len(casos) == 12 and all("esperado" not in c for c in casos) and casos[0]["id"] == "C01"
    assert "casos" not in cliente.get("/api/contenido").json()


def test_evaluacion_en_lote_por_la_api(cliente):
    from app.celery_app import celery
    celery.conf.update(task_always_eager=True, task_store_eager_result=False)
    r = cliente.post("/api/evaluacion")
    assert r.status_code == 202
    e = cliente.get(f"/api/evaluacion/{r.json()['id']}").json()
    assert e["estado"] == "completada" and e["resultado"]["metricas"]["sensibilidad_triage"]["razon"] == 1.0
    assert cliente.get("/api/evaluacion/ultima").json()["id"] == r.json()["id"]
    assert cliente.get("/api/evaluacion/no-es-uuid").status_code == 404


def test_resumen_y_cumplimiento(cliente):
    r = cliente.get("/api/resumen").json()
    assert (r["n_herramientas"], r["n_pasos"], r["n_referencias"], r["n_casos"]) == (8, 6, 17, 12)
    assert r["cumplimiento"]["cumplidos"] == r["cumplimiento"]["total"]


def test_el_contenido_publica_la_tecnica_y_razon_de_la_tabla_2(cliente):
    from contenido import HERRAMIENTAS

    herramientas = cliente.get("/api/contenido").json()["herramientas"]
    assert [(h["nombre"], h["tecnica"], h["descripcion"]) for h in herramientas] == HERRAMIENTAS


def test_el_contenido_publica_las_17_referencias_con_cursivas_y_urls(cliente):
    from contenido import REFERENCIAS

    referencias = cliente.get("/api/contenido").json()["referencias"]
    assert referencias == REFERENCIAS
    assert len(referencias) == 17
    assert all(r.count("*") == 2 for r in referencias)
    assert sum("https://" in r for r in referencias) == 15
    assert all("Recuperado el" not in r for r in referencias)


def test_actores_del_documento_en_contenido_y_simulacion(cliente):
    actores = ["[Sistema]", "[IA]", "[IA]", "[IA]", "[Persona]", "[Persona]"]
    assert cliente.get("/api/contenido").json()["actores_flujo"] == actores
    pasos = cliente.post("/api/flujo/analizar", json={"texto": TEXTO}).json()["pasos"]
    assert [p["actor_documento"] for p in pasos] == [actores[p["fase"] - 1] for p in pasos]


def test_la_recepcion_y_el_dia_cero_regulatorio_se_muestran_por_separado(cliente):
    pasos = cliente.post("/api/flujo/analizar", json={"texto": TEXTO, "fecha_recepcion": "2026-12-06"}).json()["pasos"]
    recepcion = {dato["etiqueta"]: dato["valor"] for dato in pasos[0]["items"]}
    assert recepcion["Fecha de recepción"] == "2026-12-06"
    assert "responsable de notificar" in recepcion["Día cero regulatorio"]
    assert "conoce el caso" in recepcion["Día cero regulatorio"]
    assert "registra por separado el día cero regulatorio" in pasos[0]["texto_documento"]


def test_descarga_solo_de_rutas_del_catalogo(cliente):
    lista = cliente.get("/api/entregables").json()
    assert lista["entrega"]["tipo"] == "Paquete" and "Actividad 1 individual" in lista["entrega"]["leeme"]
    ruta = next(a["ruta"] for a in lista["archivos"] if a["ruta"].endswith(".pdf"))
    ok = cliente.get("/api/entregables/archivo", params={"ruta": ruta})
    assert ok.status_code == 200 and ok.content[:4] == b"%PDF"
    for malo in ("../fuente/contenido.py", "../../etc/passwd", "documento/no-existe.pdf"):
        assert cliente.get("/api/entregables/archivo", params={"ruta": malo}).status_code == 404


@pytest.mark.parametrize("extension, tipo", [
    (".docx", "application/vnd.openxmlformats-officedocument.wordprocessingml.document"),
    (".md", "text/markdown; charset=utf-8"),
    (".yaml", "text/plain; charset=utf-8"),
])
def test_descarga_publica_el_tipo_de_contenido_del_archivo(cliente, extension, tipo):
    archivos = cliente.get("/api/entregables").json()["archivos"]
    ruta = next(a["ruta"] for a in archivos if a["ruta"].endswith(extension))
    r = cliente.get("/api/entregables/archivo", params={"ruta": ruta})
    assert r.status_code == 200
    assert r.headers["content-type"] == tipo

def test_paquete_zip_con_manifiesto(cliente, tmp_path, monkeypatch):
    from app.celery_app import celery
    monkeypatch.setenv("PAQUETES_DIR", str(tmp_path))
    config.config.cache_clear()
    celery.conf.update(task_always_eager=True, task_store_eager_result=False)
    r = cliente.post("/api/entregables/generar")
    assert r.status_code == 202
    pid = r.json()["paquete_id"]
    assert cliente.get(f"/api/entregables/paquete/{pid}").json()["estado"] == "completada"
    z = cliente.get(f"/api/entregables/paquete/{pid}/descargar")
    assert z.status_code == 200
    archivo = next(tmp_path.glob("*.zip"))
    with zipfile.ZipFile(archivo) as zz:
        assert zz.testzip() is None and any(n.endswith("MANIFIESTO_SHA256.txt") for n in zz.namelist())
    config.config.cache_clear()


def test_solicitudes_simultaneas_reservan_un_solo_paquete(cliente, memoria, monkeypatch):
    inicio = Barrier(2)
    encolados = []

    def encolar(*, args, task_id):
        encolados.append(task_id)
        return SimpleNamespace(id=task_id)

    def solicitar():
        inicio.wait(timeout=5)
        return cliente.post("/api/entregables/generar")

    monkeypatch.setattr(tareas.generar_entregable, "apply_async", encolar)
    with ThreadPoolExecutor(max_workers=2) as grupo:
        solicitudes = [grupo.submit(solicitar) for _ in range(2)]
        respuestas = [s.result(timeout=5) for s in solicitudes]
    assert [r.status_code for r in respuestas] == [202, 202]
    assert len(encolados) == len(memoria["paquetes"]) == 1
    assert {r.json()["paquete_id"] for r in respuestas} == set(encolados)
    assert sum(r.json().get("reutilizado", False) for r in respuestas) == 1


def test_zip_se_publica_completo_y_la_purga_ignora_archivos_parciales(cliente, tmp_path, monkeypatch):
    from app.celery_app import celery

    monkeypatch.setenv("PAQUETES_DIR", str(tmp_path))
    config.config.cache_clear()
    monkeypatch.setitem(celery.conf, "task_always_eager", True)
    abrir_zip = zipfile.ZipFile
    reemplazar = tareas.os.replace

    @contextmanager
    def abrir(ruta, modo, *args, **kwargs):
        with abrir_zip(ruta, modo, *args, **kwargs) as z:
            assert ruta.name.endswith(".zip.part")
            tareas._purgar(tmp_path)
            assert ruta.is_file()
            assert not list(tmp_path.glob("*.zip"))
            yield z

    def publicar(origen, destino):
        with abrir_zip(origen) as z:
            assert z.testzip() is None
        reemplazar(origen, destino)
        tareas._purgar(tmp_path)
        assert destino.is_file()

    monkeypatch.setattr(tareas.zipfile, "ZipFile", abrir)
    monkeypatch.setattr(tareas.os, "replace", publicar)
    r = cliente.post("/api/entregables/generar")
    pid = r.json()["paquete_id"]
    assert cliente.get(f"/api/entregables/paquete/{pid}").json()["estado"] == "completada"
    assert len(list(tmp_path.glob("*.zip"))) == 1
    assert not list(tmp_path.glob("*.part"))


def test_una_reserva_expirada_se_reemplaza_y_su_tarea_tardia_no_publica(cliente, memoria, monkeypatch):
    monkeypatch.setattr(tareas.generar_entregable, "apply_async", lambda *, args, task_id: SimpleNamespace(id=task_id))
    anterior = cliente.post("/api/entregables/generar").json()["paquete_id"]
    memoria["paquetes"][anterior]["creado_en"] -= timedelta(minutes=3)
    nuevo = cliente.post("/api/entregables/generar").json()["paquete_id"]
    assert anterior != nuevo
    assert memoria["paquetes"][anterior]["estado"] == "error"
    assert tareas.generar_entregable.run(anterior) == {}
    assert memoria["paquetes"][nuevo]["estado"] == "pendiente"


def test_la_api_no_publica_su_documentacion(cliente):
    for ruta in ("/docs", "/openapi.json", "/redoc"):
        assert cliente.get(ruta).status_code == 404
