"""Cumplimiento del enunciado y de la rúbrica, comprobado en el servidor: cada requisito se busca en el contenido del
portal y en el .docx/.pdf entregado (nada se marca a mano). El enunciado literal viene de la base (scripts/generar_semilla.py)."""
import logging
import re
import zipfile

from pypdf import PdfReader

from . import consultas
from .config import config

logging.getLogger("pypdf").setLevel(logging.ERROR)  # avisos inofensivos del PDF que exporta Word

MAX_PAGINAS = 10
# Apartados del documento (los escribe fuente/construir.py) que corresponden a cada contenido mínimo del enunciado
APARTADOS = [
    ("Introducción al contexto de negocio", "1. Introducción y contexto de negocio", "/propuesta"),
    ("Descripción del problema de negocio (lienzo)", "2. Problema de negocio y lienzo del caso de uso", "/lienzo"),
    ("Servicios, productos y herramientas de IA", "3. Servicios y herramientas de IA propuestos", "/herramientas"),
    ("Diseño esquemático de alto nivel", "4. Arquitectura de alto nivel", "/arquitectura"),
    ("Consideraciones regulatorias y éticas", "5. Consideraciones regulatorias y éticas", "/regulacion"),
    ("Planificación a alto nivel y mejoras futuras", "6. Planificación a alto nivel y mejoras futuras", "/plan"),
    ("Principales conclusiones", "7. Conclusiones", "/plan"),
    ("Referencias y bibliografía", "Referencias", "/referencias"),
    ("Resumen ejecutivo", "Resumen ejecutivo", "/propuesta"),
]
MERCADO = r"Azure|Text Analytics|MedDRA|Argus|Power BI"


def _req(id_: str, criterio: str, texto: str, cumplido: bool, evidencia: str, ruta: str, aviso: bool = False) -> dict:
    return {"id": id_, "criterio": criterio, "texto": texto, "cumplido": cumplido, "aviso": aviso,
            "evidencia": evidencia, "ruta": ruta}


def _norm(t: str) -> str:
    return re.sub(r"\s+", " ", t.replace(" ", " ").replace(" ", " ")).strip()


def _documento() -> dict | None:
    """Párrafos, estilo Normal, imágenes y páginas del documento entregado (.docx y su .pdf)."""
    base = config().dir_entregables
    docx = next(iter(sorted(base.glob("**/*.docx"))), None)
    pdf = next(iter(sorted(base.glob("documento/*.pdf"))), None)
    if not docx:
        return None
    with zipfile.ZipFile(docx) as z:
        estilos = z.read("word/styles.xml").decode()
        documento = z.read("word/document.xml").decode()
        imagenes = [n for n in z.namelist() if n.startswith("word/media/")]
    normal = re.search(r'<w:style [^>]*w:styleId="Normal".*?</w:style>', estilos, re.S)
    bloque = normal.group(0) if normal else ""
    fuente = re.search(r'w:ascii="([^"]+)"', bloque)
    tam = re.search(r'<w:sz w:val="(\d+)"', bloque)
    lineas = re.search(r'<w:spacing [^>]*w:line="(\d+)"', bloque)
    parrafos = [_norm("".join(re.findall(r"<w:t(?: [^>]*)?>([^<]*)</w:t>", p)))
                for p in re.findall(r"<w:p[ >].*?</w:p>", documento, re.S)]
    parrafos = [p for p in parrafos if p]
    lector = PdfReader(pdf) if pdf else None
    return {"archivo": docx.name, "parrafos": parrafos, "texto": " ".join(parrafos), "imagenes": len(imagenes),
            "fuente": fuente.group(1) if fuente else None, "puntos": int(tam.group(1)) / 2 if tam else None,
            "interlineado": int(lineas.group(1)) / 240 if lineas else 1.0,
            "paginas": len(lector.pages) if lector else None}


def requisitos() -> list[dict]:
    c = consultas.contenido()
    doc = _documento()
    if not c:
        return []
    texto = doc["texto"] if doc else ""
    en_doc = (lambda s: _norm(s) in texto) if doc else (lambda s: False)
    out: list[dict] = []
    p = c["portada"]

    # ── Contenidos mínimos del enunciado (12) ──
    out.append(_req("M.1", "Mínimos", "Nombre y apellidos del estudiante", en_doc(p["alumno"]), p["alumno"], "/resumen"))
    out.append(_req("M.2", "Mínimos", "Fecha de realización de la actividad", en_doc(p["fecha"]), p["fecha"], "/resumen"))
    out.append(_req("M.3", "Mínimos", "Título descriptivo del caso de uso", en_doc(p["titulo"]), p["titulo"], "/resumen"))
    for i, (texto_min, titulo, ruta) in enumerate(APARTADOS, start=4):
        ok = bool(doc) and titulo in doc["parrafos"]
        extra = ""
        if titulo.startswith("4.") and doc:
            ok = ok and doc["imagenes"] >= 1
            extra = f" con {doc['imagenes']} figura(s)"
        out.append(_req(f"M.{i}", "Mínimos", texto_min, ok, f"Apartado «{titulo}»{extra}", ruta))

    # ── C1 · Problema y sector ──
    nombres = [x["elemento"] for x in c["lienzo"]]
    hallados = [x for x in c["lienzo"] if en_doc(x["texto"][:70])]
    out.append(_req("C1.1", "C1", "Lienzo con los 7 elementos del enunciado", len(c["lienzo"]) == 7 and len(hallados) == 7,
                    f"{len(hallados)}/7 elementos del lienzo, tal cual, en el documento: " + "; ".join(nombres), "/lienzo"))
    out.append(_req("C1.2", "C1", "Sector y problema explícitos", "farmacovigilancia" in texto.lower() and "laboratorio farmacéutico" in texto.lower(),
                    "farmacovigilancia en un laboratorio farmacéutico mexicano", "/propuesta"))

    # ── C2 · Plausibilidad de la IA ──
    out.append(_req("C2.1", "C2", "La decisión sigue siendo humana", en_doc(c["resumen"][2][:90]),
                    "«ningún caso se notifica ni se descarta sin la revisión de un especialista»", "/simulador"))
    cuerpo_sin_refs = _cuerpo_sin_referencias(doc)
    out.append(_req("C2.2", "C2", "El valor se mide contra una línea base, sin prometer cifras",
                    "línea base" in texto and not re.search(r"\b\d{2,3} ?%", cuerpo_sin_refs),
                    "línea base del proceso actual y ningún porcentaje prometido", "/plan"))

    # ── C3 · Recursos y herramientas (30 %) ──
    herr = [h["nombre"] for h in c["herramientas"]]
    en_texto = [h for h in herr if en_doc(h)]
    mercado = [h for h in herr if re.search(MERCADO, h)]
    out.append(_req("C3.1", "C3", "Ocho servicios y productos de mercado en el documento", len(herr) == 8 and len(en_texto) == 8,
                    f"{len(en_texto)}/{len(herr)} herramientas en el documento", "/herramientas"))
    out.append(_req("C3.2", "C3", "Productos de mercado, no desarrollos a medida", len(mercado) == len(herr),
                    f"{len(mercado)}/{len(herr)} son servicios o productos comerciales; alternativas: AWS y Google Cloud",
                    "/herramientas"))
    out.append(_req("C3.3", "C3", "Alternativas de proveedor mencionadas", "AWS" in texto and "Google Cloud" in texto,
                    "AWS y Google Cloud como equivalentes", "/herramientas"))

    # ── C4 · Arquitectura ──
    out.append(_req("C4.1", "C4", "Figura de arquitectura con pie", bool(doc) and doc["imagenes"] >= 1 and any(q.startswith("Figura 1.") for q in doc["parrafos"]),
                    f"{doc['imagenes'] if doc else 0} imagen(es) y el pie «Figura 1.»", "/arquitectura"))
    pasos = [s for s in c["flujo"] if en_doc(s[:70])]
    out.append(_req("C4.2", "C4", "Flujo descrito en seis pasos", len(c["flujo"]) == 6 and len(pasos) == 6,
                    f"{len(pasos)}/6 pasos del flujo, tal cual, en el documento", "/arquitectura"))

    # ── C5 · Coherencia, formato, conclusiones y referencias ──
    if doc:
        out.append(_req("C5.1", "C5", f"Extensión máxima de {MAX_PAGINAS} páginas", (doc["paginas"] or 99) <= MAX_PAGINAS,
                        f"{doc['paginas']} páginas en el PDF entregado", "/entregables"))
        out.append(_req("C5.2", "C5", "Cuerpo en Calibri 12 con interlineado 1,5",
                        doc["fuente"] == "Calibri" and doc["puntos"] == 12 and abs(doc["interlineado"] - 1.5) < 0.01,
                        f"{doc['fuente']} {doc['puntos']:g} pt · interlineado {doc['interlineado']:g}", "/entregables"))
    refs = c["referencias"]
    sin_cita = []
    for r in refs:
        autor = r.split(". (")[0].split(",")[0]
        anio = re.search(r"\((\d{4}|s\. f\.(?:-[a-z])?)\)", r)
        if not anio or not re.search(re.escape(autor) + r"[^()]{0,60}" + re.escape(anio.group(1)), cuerpo_sin_refs):
            sin_cita.append(autor)
    apa = all(re.search(r"\. \((\d{4}|s\. f\.(-[a-z])?)\)\.", r) for r in refs)
    out.append(_req("C5.3", "C5", "Referencias en APA, cada una citada en el texto", len(refs) >= 8 and apa and not sin_cita,
                    f"{len(refs)} referencias" + (f"; sin cita: {', '.join(sin_cita)}" if sin_cita else "; todas citadas"), "/referencias"))
    dinero = re.findall(r"(\$\s?\d|\bUSD\b|\bMXN\b|\bROI\b|retorno de la inversión)", texto)
    out.append(_req("C5.4", "C5", "Sin análisis financiero (fuera de alcance)", bool(doc) and not dinero,
                    "ninguna cifra monetaria en el documento" if not dinero else str(dinero), "/plan"))
    pendientes = [s for s in (c["resumen"] + c["introduccion"] + c["problema"] + c["conclusiones"]) if not en_doc(s[:80])]
    out.append(_req("P.1", "Portal", "El portal dice lo mismo que el documento", bool(doc) and not pendientes,
                    "resumen, introducción, problema y conclusiones aparecen tal cual en el .docx" if not pendientes else f"{len(pendientes)} párrafo(s) difieren",
                    "/propuesta"))
    return out


def _cuerpo_sin_referencias(doc: dict | None) -> str:
    if not doc:
        return ""
    partes = doc["parrafos"]
    i = max((k for k, q in enumerate(partes) if q == "Referencias"), default=len(partes))
    return " ".join(partes[:i])
