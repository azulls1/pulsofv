"""Evaluación en lote del simulador contra los casos de muestra (los ejecuta un worker de Celery).

Mide al propio simulador de demostración sobre casos SINTÉTICOS con la etiqueta que se escribió a mano en cada caso.
No es el desempeño de un sistema real ni un resultado del piloto del documento: sirve para ver, con los mismos
indicadores que el documento propone (sensibilidad del triage, exactitud por campo), cómo se calcularían."""
import time
from datetime import date

from . import flujo


def _ok(a, b) -> bool:
    return sorted(a) == sorted(b) if isinstance(a, list) else a == b


def evaluar(casos: list[dict], parametros: dict | None = None, *, hoy: date | None = None) -> dict:
    t0 = time.perf_counter()
    hoy = hoy or date.today()
    casos = flujo.muestras_a_fecha(casos, hoy)
    filas = []
    for c in sorted(casos, key=lambda x: x["orden"]):
        e = c["esperado"]
        base = flujo.preparar_base(casos, c["orden"], parametros)
        r = flujo.analizar(c["texto"], c["canal"], date.fromisoformat(c["fecha_recepcion"]), base, hoy=hoy, parametros=parametros)
        s, cp = r["resumen"], r["campos"]
        obtenido = {
            "evento": s["hay_evento"], "valido": s["caso_valido"], "grave": s["grave"],
            "duplicado": s["posible_duplicado"],
            "edad": cp["paciente"]["edad"], "sexo": cp["paciente"]["sexo"],
            "farmacos": [f["nombre"] for f in cp["farmacos"]], "reacciones": [x["termino"] for x in cp["reacciones"]],
        }
        esperado = {"evento": e["evento"], "valido": e["valido"], "grave": e["grave"], "duplicado": e["duplicado_de"] is not None,
                    "edad": e["edad"], "sexo": e["sexo"], "farmacos": e["farmacos"], "reacciones": e["reacciones"]}
        filas.append({"id": c["id"], "titulo": c["titulo"], "esperado": esperado, "obtenido": obtenido,
                      "aciertos": {k: _ok(obtenido[k], esperado[k]) for k in esperado}})

    def razon(clave: str, solo_positivos: bool | None = None) -> dict:
        usados = [f for f in filas if solo_positivos is None or f["esperado"][clave] == solo_positivos]
        n = sum(f["aciertos"][clave] for f in usados)
        return {"aciertos": n, "total": len(usados), "razon": n / len(usados) if usados else None}

    campos = {k: razon(k) for k in ("edad", "sexo", "farmacos", "reacciones")}
    total_campos = sum(v["total"] for v in campos.values())
    acierto_campos = sum(v["aciertos"] for v in campos.values())
    return {
        "total_casos": len(filas),
        "metricas": {
            "sensibilidad_triage": razon("evento", True),
            "especificidad_triage": razon("evento", False),
            "criterios_minimos": razon("valido"),
            "gravedad": razon("grave"),
            "duplicados": razon("duplicado"),
            "exactitud_por_campo": {"aciertos": acierto_campos, "total": total_campos,
                                    "razon": acierto_campos / total_campos if total_campos else None},
        },
        "campos": campos, "casos": filas,
        "nota": ("Medición del simulador de demostración sobre casos sintéticos: no es el desempeño de un sistema real "
                 "ni un resultado del piloto. El documento no promete cifras antes del piloto."),
        "duracion_ms": round((time.perf_counter() - t0) * 1000),
    }
