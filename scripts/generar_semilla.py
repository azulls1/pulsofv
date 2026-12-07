# -*- coding: utf-8 -*-
"""Genera db/migraciones/003_contenido.sql a partir de fuente/contenido.py (la misma fuente del .docx y el .pdf
entregados) y de fuente/casos_muestra.py (casos SINTÉTICOS del simulador). Así el portal nunca dice algo distinto
del documento.

La fuente original vive en la carpeta de la actividad (../fuente); se copia a dev/fuente/ para que el repositorio
sea reproducible por sí solo. casos_muestra.py es propio del portal y vive solo en dev/fuente/.

Uso:  python3 scripts/generar_semilla.py
"""
import importlib
import json
import re
import shutil
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
ORIGEN = RAIZ.parent / "fuente"
FUENTE = RAIZ / "fuente"
DESTINO = RAIZ / "db" / "migraciones" / "003_contenido.sql"

# Enunciado literal (mexmiart01_act1_individual.docx): contenidos mínimos y rúbrica
ENUNCIADO = {
    "minimos": [
        "Nombre y apellidos del estudiante.",
        "Fecha de realización de la actividad.",
        "Título descriptivo del caso de uso diseñado.",
        "Introducción al contexto de negocio en el que se desarrolla el caso de uso.",
        "Descripción del problema de negocio que se pretende mejorar con el uso de IA (lienzo del modelo de negocio).",
        "Descripción de los servicios, productos y/o herramientas de IA que se propone utilizar para construir la solución propuesta.",
        "Diseño esquemático de alto nivel (preferiblemente incluyendo un esquema o figura) que ilustre la arquitectura de la solución propuesta.",
        "Consideraciones regulatorias y éticas de la propuesta.",
        "Planificación a alto nivel de la implantación de la solución propuesta y posibles mejoras futuras.",
        "Principales conclusiones del trabajo realizado.",
        "Referencias y bibliografía.",
        "Resumen ejecutivo.",
    ],
    "extension": "Extensión máxima de la actividad: 10 páginas, fuente Calibri 12 e interlineado 1,5.",
    "fuera_de_alcance": ("Queda fuera del alcance de esta actividad el análisis financiero de costes, beneficios, facturación, etc. "
                         "Tampoco se requiere hacer un análisis detallado de la planificación ni de las tareas y personas que tendrían "
                         "que participar en el proyecto."),
    "rubrica": [
        {"criterio": "C1", "descripcion": "Descripción clara del problema de negocio seleccionado y el sector de actividad", "puntos": 1, "peso": 10},
        {"criterio": "C2", "descripcion": "Plausibilidad y adecuación del uso de la IA para el planteamiento del caso de uso (solución propuesta)", "puntos": 2, "peso": 20},
        {"criterio": "C3", "descripcion": "Identificación de los recursos, herramientas y/o plataformas adecuados para el potencial desarrollo de la solución propuesta", "puntos": 3, "peso": 30},
        {"criterio": "C4", "descripcion": "Ilustración clara de la arquitectura de alto nivel de la solución propuesta", "puntos": 2, "peso": 20},
        {"criterio": "C5", "descripcion": "Coherencia del documento, formato profesional, conclusiones y referencias adecuadas", "puntos": 2, "peso": 20},
    ],
}

# El plazo de demostración usa la recepción. El documento registra aparte el día en que el responsable conoce el caso.
PARAMETROS = {"plazo_grave_dias": 15, "dias_por_vencer": 3, "umbral_posible_evento": 0.70, "umbral_duda": 0.40, "umbral_duplicado": 0.75}


def secciones_regulacion(parrafos: list[str]) -> list[dict]:
    """Agrupa el texto del documento por su ámbito y conserva cada frase de la fuente."""
    mexico, *marcos_y_ue = parrafos
    # La redacción cambia entre revisiones. La oración sobre la UE conserva el identificador de la norma.
    oraciones = [
        oracion
        for parrafo in marcos_y_ue
        for oracion in re.split(r"(?<=[.!?])\s+(?=[A-ZÁÉÍÓÚÜÑ])", parrafo)
    ]
    inicio_ue = next((i for i, oracion in enumerate(oraciones) if "2024/1689" in oracion), 0)
    if not inicio_ue:
        raise ValueError("Se esperaba la mención de 2024/1689 después de los marcos voluntarios")
    return [
        {"norma": "Obligaciones en México", "texto": mexico},
        {"norma": "Marcos voluntarios o de referencia", "texto": " ".join(oraciones[:inicio_ue])},
        {"norma": "Aplicación condicionada en la Unión Europea", "texto": " ".join(oraciones[inicio_ue:])},
    ]


def sincronizar() -> None:
    if ORIGEN.is_dir():
        FUENTE.mkdir(exist_ok=True)
        texto = (ORIGEN / "contenido.py").read_text(encoding="utf-8")
        (FUENTE / "contenido.py").write_text(texto.rstrip("\n") + "\n", encoding="utf-8")
        shutil.copy2(ORIGEN / "arquitectura.png", RAIZ / "docs" / "figuras" / "arquitectura.png")


def construir() -> dict:
    sys.path.insert(0, str(FUENTE))
    C = importlib.import_module("contenido")
    M = importlib.import_module("casos_muestra")
    return {
        "portada": C.PORTADA,
        "resumen": C.RESUMEN,
        "introduccion": C.INTRODUCCION,
        "problema": C.PROBLEMA,
        "valor": C.VALOR,
        "lienzo": [{"elemento": e, "texto": t} for e, t in C.LIENZO],
        "herramientas_intro": C.HERRAMIENTAS_INTRO,
        "herramientas": [{"nombre": n, "tecnica": t, "categoria": t, "descripcion": d} for n, t, d in C.HERRAMIENTAS],
        "arquitectura_intro": C.ARQUITECTURA_INTRO,
        "flujo": [texto for _, texto in C.FLUJO],
        "actores_flujo": [actor for actor, _ in C.FLUJO],
        "etica_intro": C.ETICA_INTRO,
        "riesgos": [{"riesgo": r, "control": c} for r, c in C.RIESGOS],
        "regulacion": secciones_regulacion(C.ETICA_INTRO),
        "plan_intro": C.PLAN_INTRO,
        "plan": [{"etapa": e, "texto": t} for e, t in C.PLAN],
        "indicadores": [{"nombre": n, "descripcion": d} for n, d in C.INDICADORES],
        "mejoras": C.MEJORAS,
        "conclusiones": C.CONCLUSIONES,
        "referencias": C.REFERENCIAS,
        "enunciado": ENUNCIADO,
        "parametros": PARAMETROS,
        "casos": M.CASOS,
    }


def sql(c: dict) -> str:
    js = json.dumps(c, ensure_ascii=False).replace("'", "''")
    return f"""-- ════════════════════════════════════════════════════════════════════════════
-- Pulso FV · contenido. GENERADO por scripts/generar_semilla.py desde fuente/contenido.py: no editar a mano.
-- Idempotente: reemplaza el contenido académico; no toca análisis, evaluaciones, entregables ni paquetes.
-- ════════════════════════════════════════════════════════════════════════════
begin;
insert into pulsofv.contenido (id, datos, actualizado_en)
values ('actividad1', '{js}'::jsonb, now())
on conflict (id) do update set datos = excluded.datos, actualizado_en = now();
commit;
"""


if __name__ == "__main__":
    sincronizar()
    c = construir()
    DESTINO.write_text(sql(c), encoding="utf-8")
    (FUENTE / "contenido.json").write_text(json.dumps(c, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{DESTINO.relative_to(RAIZ)}: {len(c['lienzo'])} elementos del lienzo, {len(c['herramientas'])} herramientas, "
          f"{len(c['flujo'])} pasos, {len(c['referencias'])} referencias, {len(c['casos'])} casos de muestra")
