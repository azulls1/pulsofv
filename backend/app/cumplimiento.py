"""Cumplimiento del enunciado y de la rúbrica, comprobado en el servidor: cada requisito se busca en el contenido del
portal y en el .docx/.pdf entregado (nada se marca a mano). El enunciado literal viene de la base (scripts/generar_semilla.py)."""
import logging
import re
import zipfile
from xml.etree import ElementTree as ET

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
W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
CABECERA_HERRAMIENTAS = ("Servicio o producto", "Técnica de IA o función", "Uso en la propuesta y por qué se elige")
REFERENCIA_APA = re.compile(r"(.+?)\. \((\d{4}|s\. f\.(?:-[a-z])?)(?:, \d{1,2} de \w+)?\)\. ")


def _req(id_: str, criterio: str, texto: str, cumplido: bool, evidencia: str, ruta: str, aviso: bool = False) -> dict:
    return {"id": id_, "criterio": criterio, "texto": texto, "cumplido": cumplido, "aviso": aviso,
            "evidencia": evidencia, "ruta": ruta}


def _norm(t: str) -> str:
    return re.sub(r"\s+", " ", t.replace(" ", " ").replace(" ", " ")).strip()


def _texto(elemento: ET.Element) -> str:
    return _norm("".join(nodo.text or "" for nodo in elemento.iter(W + "t")))


def _atributo(propiedades: list, elemento: str, atributo: str = "val") -> str | None:
    for grupo in propiedades:
        hijo = grupo.find(W + elemento) if grupo is not None else None
        if hijo is not None and W + atributo in hijo.attrib:
            return hijo.get(W + atributo)
    return None


def _medidas(parrafos: list[ET.Element], estilos: ET.Element) -> dict:
    por_id = {e.get(W + "styleId"): e for e in estilos.findall(W + "style")}
    predeterminado = next((e.get(W + "styleId") for e in por_id.values()
                           if e.get(W + "type") == "paragraph" and e.get(W + "default") == "1"), "Normal")

    def cadena(id_: str | None, grupo: str) -> list:
        niveles = []
        visitados = set()
        while id_ in por_id and id_ not in visitados:
            visitados.add(id_)
            estilo = por_id[id_]
            niveles.append(estilo.find(W + grupo))
            id_ = _atributo([estilo], "basedOn")
        return niveles

    fuentes, puntos, lineas = set(), set(), set()
    for parrafo in parrafos:
        ppr = parrafo.find(W + "pPr")
        id_ = _atributo([ppr], "pStyle") or predeterminado
        formato_p = [ppr, *cadena(id_, "pPr"), estilos.find(f"{W}docDefaults/{W}pPrDefault/{W}pPr")]
        linea = _atributo(formato_p, "spacing", "line")
        regla = _atributo(formato_p, "spacing", "lineRule") or "auto"
        lineas.add(int(linea or 240) / 240 if regla == "auto" else None)
        formato_r = [*cadena(id_, "rPr"), estilos.find(f"{W}docDefaults/{W}rPrDefault/{W}rPr")]
        for corrida in parrafo.iter(W + "r"):
            if not _texto(corrida):
                continue
            rpr = corrida.find(W + "rPr")
            propiedades = [rpr, *cadena(_atributo([rpr], "rStyle"), "rPr"), *formato_r]
            for atributo in ("ascii", "hAnsi"):
                fuentes.add(_atributo(propiedades, "rFonts", atributo))
            tamano = _atributo(propiedades, "sz")
            puntos.add(int(tamano) / 2 if tamano else None)
    return {"fuentes": fuentes, "puntos": puntos, "interlineados": lineas}


def _documento() -> dict | None:
    """Lee el texto y formato efectivo del Word y cuenta las páginas del PDF."""
    base = config().dir_entregables
    docx = next(iter(sorted(base.glob("**/*.docx"))), None)
    pdf = next(iter(sorted(base.glob("documento/*.pdf"))), None)
    if not docx:
        return None
    with zipfile.ZipFile(docx) as z:
        estilos = ET.fromstring(z.read("word/styles.xml"))
        cuerpo = ET.fromstring(z.read("word/document.xml")).find(W + "body")
        imagenes = [n for n in z.namelist() if n.startswith("word/media/")]
    tablas = cuerpo.findall(W + "tbl")
    filas = [tuple(_texto(celda) for celda in fila.findall(W + "tc"))
             for tabla in tablas for fila in tabla.findall(W + "tr")]
    parrafos = [p for p in cuerpo.iter(W + "p") if _texto(p)]
    textos = [_texto(p) for p in parrafos]
    parrafos_cuerpo, referencias = [], []
    apartados = {titulo for _, titulo, _ in APARTADOS}
    en_cuerpo = en_referencias = titulo_apa = False
    for parrafo in cuerpo.findall(W + "p"):
        texto = _texto(parrafo)
        if not texto:
            continue
        if texto == "Resumen ejecutivo":
            en_cuerpo = True
        elif texto == "Referencias":
            en_cuerpo, en_referencias = False, True
        elif en_referencias:
            referencias.append(parrafo)
        elif en_cuerpo:
            if titulo_apa:
                titulo_apa = False
            elif re.fullmatch(r"(Tabla \d+|Figura \d+)", texto):
                titulo_apa = True
            elif texto not in apartados and not texto.startswith("Nota. "):
                parrafos_cuerpo.append(parrafo)

    return {"parrafos": textos, "texto": " ".join(textos), "imagenes": len(imagenes), "filas": filas,
            "referencias": [_texto(p) for p in referencias],
            "formato_cuerpo": _medidas(parrafos_cuerpo, estilos),
            "formato_tablas": _medidas([p for tabla in tablas for p in tabla.iter(W + "p") if _texto(p)], estilos),
            "formato_referencias": _medidas(referencias, estilos),
            "paginas": len(PdfReader(pdf).pages) if pdf else None}


def _detallar(valores: set) -> str:
    if not valores:
        return "sin datos"
    etiquetas = ["sin medida" if dato is None else str(dato).removesuffix(".0") for dato in valores]
    return ", ".join(sorted(etiquetas))


def _formato_documento(doc: dict | None) -> tuple[bool, bool, str]:
    if not doc:
        return False, False, "No se encontró el documento Word"
    cuerpo = doc["formato_cuerpo"]
    puntos_tablas = doc["formato_tablas"]["puntos"]
    lineas_refs = doc["formato_referencias"]["interlineados"]
    bien = cuerpo == {"fuentes": {"Calibri"}, "puntos": {12}, "interlineados": {1.5}} and lineas_refs == {1.5}
    evidencia = (f"Cuerpo en {_detallar(cuerpo['fuentes'])} {_detallar(cuerpo['puntos'])} pt con interlineado "
                 f"{_detallar(cuerpo['interlineados'])}. Referencias a interlineado {_detallar(lineas_refs)}.")
    aviso = bool(puntos_tablas and puntos_tablas != {12})
    if aviso:
        evidencia += f" Aviso: tablas a {_detallar(puntos_tablas)} pt."
    return bien, aviso, evidencia


def _referencias_sin_cita(referencias: list[str], texto: str) -> list[str]:
    sin_cita = []
    for referencia in referencias:
        apa = REFERENCIA_APA.match(referencia)
        if not apa:
            sin_cita.append(referencia.split(". ", 1)[0])
            continue
        autor, anio = apa.groups()
        nombre = autor.split(", ", 1)[0]
        if nombre.startswith("Reglamento (UE)"):
            nombre = nombre.split(" del ", 1)[0]
        siglas = re.findall(re.escape(autor) + r" \[([A-Z]+)\]", texto)
        if not any(re.search(re.escape(n) + r"(?: \[[A-Z]+\])?, (?:[\w. -]+, )*" + re.escape(anio) + r"(?![\w-])",
                             texto) for n in (nombre, *siglas)):
            sin_cita.append(f"{nombre} ({anio})")
    return sin_cita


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
    revision = "ningún caso se notifica sin la revisión de un especialista de farmacovigilancia"
    out.append(_req("C2.1", "C2", "La decisión sigue siendo humana",
                    en_doc(revision) and revision in c["resumen"][2], f"«{revision}»", "/simulador"))
    cuerpo_sin_refs = _cuerpo_sin_referencias(doc)
    out.append(_req("C2.2", "C2", "El valor se mide contra una línea base, sin prometer cifras",
                    "línea base" in texto and not re.search(r"\b\d{2,3} ?%", cuerpo_sin_refs),
                    "línea base del proceso actual y ningún porcentaje prometido", "/plan"))

    # ── C3 · Recursos y herramientas (30 %) ──
    herr = [h["nombre"] for h in c["herramientas"]]
    filas = doc["filas"] if doc else []
    en_tabla = sum((_norm(h["nombre"]), _norm(h.get("tecnica", "")), _norm(h["descripcion"])) in filas
                   for h in c["herramientas"])
    mercado = [h for h in herr if re.search(MERCADO, h)]
    out.append(_req("C3.1", "C3", "Ocho servicios con su técnica y motivo de elección",
                    len(herr) == en_tabla == 8 and CABECERA_HERRAMIENTAS in filas,
                    f"{en_tabla}/{len(herr)} filas coinciden con la Tabla 2 del documento", "/herramientas"))
    out.append(_req("C3.2", "C3", "Productos de mercado, no desarrollos a medida", len(mercado) == len(herr),
                    f"{len(mercado)}/{len(herr)} son servicios o productos comerciales; alternativas: AWS y Google Cloud",
                    "/herramientas"))
    out.append(_req("C3.3", "C3", "Alternativas de proveedor mencionadas", "AWS" in texto and "Google Cloud" in texto,
                    "AWS y Google Cloud como equivalentes", "/herramientas"))

    # ── C4 · Arquitectura ──
    out.append(_req("C4.1", "C4", "Figura de arquitectura con pie",
                    bool(doc) and doc["imagenes"] >= 1 and "Figura 1" in doc["parrafos"],
                    f"{doc['imagenes'] if doc else 0} imagen(es) y el rótulo «Figura 1»", "/arquitectura"))
    pasos = [f"{i}. {actor} {paso}" for i, (actor, paso) in enumerate(zip(c.get("actores_flujo", []), c["flujo"]), 1)]
    hallados = sum(en_doc(paso) for paso in pasos)
    out.append(_req("C4.2", "C4", "Flujo descrito en seis pasos con sus actores", len(c["flujo"]) == hallados == 6,
                    f"{hallados}/6 pasos coinciden con el documento, incluidas sus etiquetas", "/arquitectura"))

    # ── C5 · Coherencia, formato, conclusiones y referencias ──
    paginas = doc["paginas"] if doc else None
    out.append(_req("C5.1", "C5", f"Extensión máxima de {MAX_PAGINAS} páginas",
                    paginas is not None and 0 < paginas <= MAX_PAGINAS,
                    f"{paginas} páginas en el PDF entregado" if paginas is not None else "No se encontró el PDF",
                    "/entregables"))
    formato_ok, formato_aviso, evidencia_formato = _formato_documento(doc)
    out.append(_req("C5.2", "C5", "Cuerpo en Calibri 12 y referencias, ambos a 1,5",
                    formato_ok, evidencia_formato, "/entregables", formato_aviso))
    refs = c["referencias"]
    sin_cita = _referencias_sin_cita(refs, cuerpo_sin_refs)
    refs_fieles = bool(doc) and doc["referencias"] == [_norm(r.replace("*", "")) for r in refs]
    evidencia_refs = f"{len(refs)} referencias. "
    if sin_cita:
        evidencia_refs += f"Sin cita verificable en APA: {', '.join(sin_cita)}. "
    if not refs_fieles:
        evidencia_refs += "La bibliografía del .docx difiere de la del portal."
    else:
        evidencia_refs += "La bibliografía coincide con el .docx."
        if not sin_cita:
            evidencia_refs += " Todas están citadas."
    out.append(_req("C5.3", "C5", "Referencias en APA, cada una citada en el texto",
                    len(refs) >= 8 and refs_fieles and not sin_cita, evidencia_refs.strip(), "/referencias"))
    dinero = re.findall(r"(\$\s?\d|\bUSD\b|\bMXN\b|\bROI\b|retorno de la inversión)", texto)
    out.append(_req("C5.4", "C5", "Sin análisis financiero (fuera de alcance)", bool(doc) and not dinero,
                    "ninguna cifra monetaria en el documento" if not dinero else str(dinero), "/plan"))
    secciones = c["resumen"] + c["introduccion"] + c["problema"] + [c["valor"]] + c["etica_intro"] + c["conclusiones"]
    pendientes = [s for s in secciones if not en_doc(s)]
    out.append(_req("P.1", "Portal", "El portal dice lo mismo que el documento", bool(doc) and not pendientes,
                    "Resumen, introducción, problema, valor, regulación y conclusiones coinciden con el .docx"
                    if not pendientes else f"{len(pendientes)} párrafo(s) difieren",
                    "/propuesta"))
    return out


def _cuerpo_sin_referencias(doc: dict | None) -> str:
    if not doc:
        return ""
    partes = doc["parrafos"]
    i = max((k for k, q in enumerate(partes) if q == "Referencias"), default=len(partes))
    return " ".join(partes[:i])
