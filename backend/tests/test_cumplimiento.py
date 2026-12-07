"""Cada requisito del enunciado y la rúbrica se comprueba contra el contenido y el .docx/.pdf entregados."""
import shutil
import zipfile
from xml.etree import ElementTree as ET

import pytest

from conftest import DEV


def test_todos_los_requisitos_se_cumplen(sin_base):
    from app import cumplimiento
    req = cumplimiento.requisitos()
    fallan = [(q["id"], q["evidencia"]) for q in req if not q["cumplido"]]
    assert not fallan, fallan
    ids = {q["id"] for q in req}
    assert {f"M.{i}" for i in range(1, 13)} <= ids
    assert {"C1.1", "C1.2", "C2.1", "C2.2", "C3.1", "C3.2", "C3.3", "C4.1", "C4.2", "C5.1", "C5.2", "C5.3", "C5.4", "P.1"} <= ids
    assert len(req) == 26


def test_detecta_un_lienzo_incompleto(sin_base, contenido, monkeypatch):
    from app import consultas, cumplimiento
    contenido["lienzo"][0]["texto"] = "Texto que no está en el documento entregado, escrito para esta prueba."
    monkeypatch.setattr(consultas, "contenido", lambda: contenido)
    c11 = next(q for q in cumplimiento.requisitos() if q["id"] == "C1.1")
    assert not c11["cumplido"] and "6/7" in c11["evidencia"]


def test_detecta_una_referencia_sin_cita(sin_base, contenido, monkeypatch):
    from app import consultas, cumplimiento
    contenido["referencias"].append("Autor Inventado, A. (2031). Un libro que el texto nunca cita. Editorial.")
    monkeypatch.setattr(consultas, "contenido", lambda: contenido)
    c53 = next(q for q in cumplimiento.requisitos() if q["id"] == "C5.3")
    assert not c53["cumplido"] and "Autor Inventado" in c53["evidencia"]


def test_detecta_si_la_tecnica_del_portal_difiere_de_la_tabla_2(sin_base, contenido, monkeypatch):
    from app import consultas, cumplimiento

    contenido["herramientas"][0]["tecnica"] = "Función ajena a la Tabla 2"
    monkeypatch.setattr(consultas, "contenido", lambda: contenido)
    requisito = next(q for q in cumplimiento.requisitos() if q["id"] == "C3.1")
    assert not requisito["cumplido"] and "7/8" in requisito["evidencia"]


def test_los_textos_del_portal_son_los_del_documento(contenido):
    """El contenido que sirve el portal (semilla) es literalmente el de fuente/contenido.py."""
    import contenido as C
    assert contenido["resumen"] == C.RESUMEN and contenido["referencias"] == C.REFERENCIAS
    assert [x["elemento"] for x in contenido["lienzo"]] == [e for e, _ in C.LIENZO]
    assert [h["nombre"] for h in contenido["herramientas"]] == [n for n, _, _ in C.HERRAMIENTAS]
    assert contenido["flujo"] == [texto for _, texto in C.FLUJO]
    assert contenido["actores_flujo"] == [actor for actor, _ in C.FLUJO]
    mexico, marcos, europa = [bloque["texto"] for bloque in contenido["regulacion"]]
    assert [mexico, f"{marcos} {europa}"] == C.ETICA_INTRO


def test_la_figura_del_portal_y_del_catalogo_es_la_del_word():
    docx = next((DEV / "entregables" / "documento").glob("*.docx"))
    with zipfile.ZipFile(docx) as word:
        figura = word.read("word/media/image1.png")
    assert (DEV / "docs" / "figuras" / "arquitectura.png").read_bytes() == figura
    assert (DEV / "entregables" / "figuras" / "arquitectura.png").read_bytes() == figura


def test_el_formato_compacto_se_informa_y_las_paginas_se_leen_del_pdf(sin_base):
    from app import cumplimiento

    requisitos = {r["id"]: r for r in cumplimiento.requisitos()}
    assert requisitos["C5.1"]["cumplido"] and "10 páginas" in requisitos["C5.1"]["evidencia"]
    formato = requisitos["C5.2"]
    assert formato["cumplido"] and formato["aviso"]
    assert "Calibri 12" in formato["evidencia"]
    assert "10.5 pt" in formato["evidencia"]
    assert "interlineado sencillo" in formato["evidencia"]


@pytest.mark.parametrize("cambio", ["tamaño", "fuente", "interlineado"])
def test_mide_el_formato_real_del_cuerpo_aunque_el_estilo_normal_siga_correcto(
    sin_base, monkeypatch, tmp_path, cambio
):
    from app import config, cumplimiento

    origen = DEV / "entregables" / "documento"
    destino = tmp_path / "documento"
    destino.mkdir()
    docx = next(origen.glob("*.docx"))
    pdf = next(origen.glob("*.pdf"))
    shutil.copyfile(pdf, destino / pdf.name)
    ns = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
    w = "{" + ns["w"] + "}"
    with zipfile.ZipFile(docx) as entrada, zipfile.ZipFile(destino / docx.name, "w") as salida:
        documento = ET.fromstring(entrada.read("word/document.xml"))
        parrafos = documento.findall("w:body/w:p", ns)
        indice = next(i for i, p in enumerate(parrafos) if "".join(p.itertext()).strip() == "Resumen ejecutivo")
        parrafo = parrafos[indice + 1]
        if cambio == "interlineado":
            propiedades = parrafo.find("w:pPr", ns)
            ET.SubElement(propiedades, w + "spacing", {w + "line": "240", w + "lineRule": "auto"})
        else:
            corrida = parrafo.find("w:r", ns)
            propiedades = ET.Element(w + "rPr")
            corrida.insert(0, propiedades)
            if cambio == "fuente":
                ET.SubElement(propiedades, w + "rFonts", {w + "hAnsi": "Arial"})
            else:
                ET.SubElement(propiedades, w + "sz", {w + "val": "22"})
        for nombre in entrada.namelist():
            datos = ET.tostring(documento) if nombre == "word/document.xml" else entrada.read(nombre)
            salida.writestr(nombre, datos)

    monkeypatch.setenv("ENTREGABLES_DIR", str(tmp_path))
    config.config.cache_clear()
    formato = next(q for q in cumplimiento.requisitos() if q["id"] == "C5.2")
    assert not formato["cumplido"]
