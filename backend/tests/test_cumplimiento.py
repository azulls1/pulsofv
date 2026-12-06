"""Cada requisito del enunciado y la rúbrica se comprueba contra el contenido y el .docx/.pdf entregados."""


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


def test_los_textos_del_portal_son_los_del_documento(contenido):
    """El contenido que sirve el portal (semilla) es literalmente el de fuente/contenido.py."""
    import contenido as C
    assert contenido["resumen"] == C.RESUMEN and contenido["referencias"] == C.REFERENCIAS
    assert [x["elemento"] for x in contenido["lienzo"]] == [e for e, _ in C.LIENZO]
    assert [h["nombre"] for h in contenido["herramientas"]] == [n for n, _, _ in C.HERRAMIENTAS]
    assert contenido["flujo"] == C.FLUJO
