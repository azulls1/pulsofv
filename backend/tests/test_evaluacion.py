"""Evaluación en lote del simulador sobre los casos de muestra (tarea de Celery en modo inmediato)."""
from datetime import date, timedelta

import pytest

from app import evaluacion


def test_las_metricas_cubren_los_indicadores_del_documento(casos):
    r = evaluacion.evaluar(casos)
    m = r["metricas"]
    assert r["total_casos"] == 12 and len(r["casos"]) == 12
    assert m["sensibilidad_triage"]["total"] == 11 and m["especificidad_triage"]["total"] == 1
    assert m["sensibilidad_triage"]["razon"] == 1.0   # el documento prioriza no perder casos
    assert m["exactitud_por_campo"]["total"] == 48 and m["exactitud_por_campo"]["razon"] == 1.0
    assert m["duplicados"]["razon"] == 1.0 and m["gravedad"]["razon"] == 1.0 and m["criterios_minimos"]["razon"] == 1.0
    assert "no es el desempeño de un sistema real" in r["nota"]


@pytest.mark.parametrize("hoy", [date(2024, 3, 5), date(2031, 1, 4)])
def test_lote_compara_las_muestras_reubicadas_y_conserva_el_cien_por_ciento(casos, hoy, monkeypatch):
    corridas = []
    analizar = evaluacion.flujo.analizar

    def registrar(texto, canal, recepcion, base, **parametros):
        corridas.append((recepcion, parametros["hoy"]))
        return analizar(texto, canal, recepcion, base, **parametros)

    monkeypatch.setattr(evaluacion.flujo, "analizar", registrar)
    resultado = evaluacion.evaluar(casos, hoy=hoy)
    assert len(corridas) == resultado["total_casos"] == 12
    assert corridas[1] == (hoy - timedelta(days=11), hoy)
    assert all(m["razon"] == 1.0 for m in resultado["metricas"].values())


def test_una_etiqueta_equivocada_baja_la_medicion(casos):
    import copy
    malos = copy.deepcopy(casos)
    next(c for c in malos if c["id"] == "C02")["esperado"]["grave"] = False
    r = evaluacion.evaluar(malos)
    assert r["metricas"]["gravedad"]["aciertos"] == 11 and r["metricas"]["gravedad"]["razon"] < 1
    assert next(f for f in r["casos"] if f["id"] == "C02")["aciertos"]["grave"] is False


def test_la_tarea_de_celery_guarda_el_resultado(memoria):
    from app import consultas
    from app.celery_app import celery
    from app.tareas import evaluar_muestra
    celery.conf.update(task_always_eager=True, task_store_eager_result=False)
    e = consultas.crear_evaluacion()
    evaluar_muestra.apply_async(args=[e["id"]], task_id=e["id"])
    guardada = consultas.evaluacion(e["id"])
    assert guardada["estado"] == "completada" and guardada["resultado"]["total_casos"] == 12
