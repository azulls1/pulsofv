"""Evaluación en lote del simulador sobre los casos de muestra (tarea de Celery en modo inmediato)."""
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
