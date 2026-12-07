"""Concordancia entre docs/DISENO.md y el maestro de estilos (frontend/src/styles.css), contraste calculado (WCAG) y guardián.
Si una ficha cambia en un lado y no en el otro, o una pareja de colores baja de su mínimo, estas pruebas fallan."""
import re
import shutil
import subprocess
from pathlib import Path

import pytest

DEV = Path(__file__).resolve().parents[2]
FRONT = DEV / "frontend"
CSS = (FRONT / "src" / "styles.css").read_text(encoding="utf-8")
DISENO = (DEV / "docs" / "DISENO.md").read_text(encoding="utf-8")

# Declaraciones del maestro: `--ficha: valor;` (se excluye el apagado de la paleta de fábrica)
FICHAS = {m.group(1): " ".join(m.group(2).split()) for m in re.finditer(r"(--[\w-]+):\s*([^;]+);", CSS) if m.group(1) != "--color-*"}
COLORES = {k[len("--color-"):]: v for k, v in FICHAS.items() if re.fullmatch(r"#[0-9A-Fa-f]{6}", v) and k.startswith("--color-")}


def _filas(seccion_desde: str, seccion_hasta: str) -> list[list[str]]:
    texto = DISENO[DISENO.index(seccion_desde):DISENO.index(seccion_hasta)]
    return [[c.strip() for c in linea.strip().strip("|").split("|")] for linea in texto.splitlines() if linea.startswith("| `")]


def _luminancia(h: str) -> float:
    canales = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    lineal = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in canales]
    return 0.2126 * lineal[0] + 0.7152 * lineal[1] + 0.0722 * lineal[2]


def _mezcla(fg: str, bg: str, alfa: float) -> str:
    return "#" + "".join(f"{round(int(fg[i:i + 2], 16) * alfa + int(bg[i:i + 2], 16) * (1 - alfa)):02X}" for i in (1, 3, 5))


def razon(a: str, b: str) -> float:
    claro, oscuro = sorted((_luminancia(a), _luminancia(b)), reverse=True)
    return (claro + 0.05) / (oscuro + 0.05)


def _color(ficha: str, fondo: str) -> str:
    m = re.fullmatch(r"([\w-]+)(?:/(\d+))?", ficha.strip("`"))
    base = COLORES[m.group(1)]
    return base if not m.group(2) else _mezcla(base, COLORES[fondo], int(m.group(2)) / 100)


def test_la_paleta_de_fabrica_de_tailwind_esta_apagada():
    assert re.search(r"@theme static \{\s*(/\*.*?\*/\s*)?--color-\*: initial;", CSS, re.S), "falta `--color-*: initial` al inicio del @theme"
    # y nada del app usa clases de esa paleta (el guardián lo vigila; aquí, un barrido independiente)
    prohibidas = re.compile(r"\b(?:bg|text|border|ring|fill|stroke|from|to|via)-(?:slate|gray|zinc|neutral|stone|red|orange|amber|yellow|lime|green|"
                            r"emerald|teal|cyan|sky|blue|indigo|violet|purple|fuchsia|pink|rose)-\d{2,3}\b|\b(?:bg|text|border)-(?:white|black)\b")
    for archivo in list((FRONT / "src" / "app").rglob("*.ts")) + [FRONT / "src" / "app" / "app.html", FRONT / "src" / "index.html"]:
        hallazgo = prohibidas.search(archivo.read_text(encoding="utf-8"))
        assert not hallazgo, f"{archivo.name}: {hallazgo.group(0)}"


def test_cada_ficha_del_maestro_esta_documentada_con_su_valor():
    sin_documentar = []
    for ficha, valor in FICHAS.items():
        lineas = [ln for ln in DISENO.splitlines() if f"`{ficha}`" in ln and ln.startswith("|")]
        esperado = valor if not valor.startswith("var(") else valor
        if not any(f"`{esperado}`" in ln for ln in lineas):
            sin_documentar.append(f"{ficha}: {valor}")
    assert not sin_documentar, "fichas que DISENO.md no documenta o documenta con otro valor:\n" + "\n".join(sin_documentar)


def test_diseno_no_documenta_fichas_que_el_maestro_no_tiene():
    documentadas = set(re.findall(r"^\| `(--[\w-]+)` \|", DISENO, re.M))
    sobran = documentadas - set(FICHAS)
    assert not sobran, f"DISENO.md documenta fichas inexistentes: {sorted(sobran)}"


def test_la_tabla_de_contraste_coincide_con_el_calculo_y_cumple_el_minimo():
    filas = _filas("### 10.2", "### 10.3")
    assert len(filas) >= 29, "la tabla de contraste está incompleta"
    for fg, bg, documentada, minimo, _ in filas:
        fondo = bg.strip("`")
        calculada = razon(_color(fg, fondo), COLORES[fondo])
        assert abs(calculada - float(documentada)) <= 0.011, f"{fg} sobre {bg}: DISENO.md dice {documentada}, el cálculo da {calculada:.2f}"
        assert calculada >= float(minimo), f"{fg} sobre {bg}: {calculada:.2f} < {minimo}"


def test_los_pares_criticos_del_portal_estan_en_la_tabla():
    pares = {(f.strip("`"), b.strip("`")) for f, b, *_ in _filas("### 10.2", "### 10.3")}
    for par in [("texto", "fondo"), ("tenue", "fondo"), ("tenue", "panel"), ("sobre-acento", "texto"), ("bien", "bien-suave"),
                ("mal", "mal-suave"), ("aviso", "aviso-suave"), ("foco", "panel"), ("control", "panel"), ("foco", "acento-suave")]:
        assert par in pares, par


def test_el_foco_es_de_3_px_en_todo_el_portal():
    assert re.search(r":focus-visible \{ outline: 3px solid var\(--color-foco\)", CSS)
    for archivo in list((FRONT / "src" / "app").rglob("*.ts")) + [FRONT / "src" / "styles.css"]:
        texto = archivo.read_text(encoding="utf-8")
        assert not re.search(r"focus-visible[^;{]*\{[^}]*outline:\s*2px", texto), archivo.name
        assert "has-[:focus-visible]:outline-2" not in texto, archivo.name
    assert "anillo de 3 px" in DISENO.lower() and "WCAG 2.2 AA" in DISENO


def test_la_pagina_50x_solo_usa_colores_del_maestro():
    html = (FRONT / "50x.html").read_text(encoding="utf-8")
    valores = {v.upper() for v in COLORES.values()}
    for h in re.findall(r"#[0-9A-Fa-f]{6}\b", html):
        assert h.upper() in valores, f"50x.html usa {h}, que no es una ficha del maestro"


def test_el_guardian_de_estilo_pasa_con_topes_en_cero():
    node = shutil.which("node")
    if not node:
        pytest.skip("sin node")
    r = subprocess.run([node, "herramientas/revisa-estilo-global.mjs"], cwd=FRONT, capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr
    import json
    topes = json.loads((FRONT / ".estilo-global.json").read_text(encoding="utf-8"))["topes"]
    assert set(topes.values()) == {0}, "el guardián debe correr con todos los topes en 0"


def test_el_guardian_rechaza_un_color_suelto(tmp_path):
    node = shutil.which("node")
    if not node:
        pytest.skip("sin node")
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "styles.css").write_text(":root { --color-a: #112233; }", encoding="utf-8")
    (tmp_path / "src" / "malo.ts").write_text("const c = '#ABCDEF'; const k = 'bg-emerald-400 text-[13px] z-40';", encoding="utf-8")
    (tmp_path / ".estilo-global.json").write_text(
        '{"globales":["src/styles.css"],"carpetas":["src"],"excluir":[],"topes":{}}', encoding="utf-8")
    r = subprocess.run([node, str(FRONT / "herramientas" / "revisa-estilo-global.mjs")], cwd=tmp_path, capture_output=True, text=True)
    assert r.returncode == 1
    for categoria in ("color", "paleta", "arbitrario", "capa"):
        assert f"estilo global · {categoria}" in r.stderr, categoria
