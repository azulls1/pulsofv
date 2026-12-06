"""Contrato HTTP: validación, cabecera anti-CSRF, el texto no se guarda, casos de muestra y entregables."""
import zipfile

import pytest

from app import config

TEXTO = ("Soy el Dr. Luis Prado, correo l.prado@clinicaejemplo.mx. Mi paciente, mujer de 40 años, empezó metformina de 850 mg "
         "el 1 de diciembre de 2026 y el 3 de diciembre de 2026 presentó diarrea. Fue hospitalizada.")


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
def test_caso_id_solo_identifica_una_muestra_sin_cambios(cliente, caso, cambio):
    c = caso("C01")
    datos = {k: c[k] for k in ("texto", "canal", "fecha_recepcion")} | cambio
    if "texto" in cambio:
        datos["texto"] = c["texto"] + " " + cambio["texto"]
    editado = cliente.post("/api/flujo/analizar", json={**datos, "caso_id": c["id"]})
    sin_id = cliente.post("/api/flujo/analizar", json=datos)
    assert editado.status_code == sin_id.status_code == 200
    assert editado.json() == sin_id.json()
    assert editado.json()["resumen"]["posible_duplicado"]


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
    assert (r["n_herramientas"], r["n_pasos"], r["n_referencias"], r["n_casos"]) == (8, 6, 12, 12)
    assert r["cumplimiento"]["cumplidos"] == r["cumplimiento"]["total"]


def test_descarga_solo_de_rutas_del_catalogo(cliente):
    lista = cliente.get("/api/entregables").json()
    assert lista["entrega"]["tipo"] == "Paquete" and "Actividad 1 individual" in lista["entrega"]["leeme"]
    ruta = next(a["ruta"] for a in lista["archivos"] if a["ruta"].endswith(".pdf"))
    ok = cliente.get("/api/entregables/archivo", params={"ruta": ruta})
    assert ok.status_code == 200 and ok.content[:4] == b"%PDF"
    for malo in ("../fuente/contenido.py", "../../etc/passwd", "documento/no-existe.pdf"):
        assert cliente.get("/api/entregables/archivo", params={"ruta": malo}).status_code == 404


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


def test_la_api_no_publica_su_documentacion(cliente):
    for ruta in ("/docs", "/openapi.json", "/redoc"):
        assert cliente.get(ruta).status_code == 404
