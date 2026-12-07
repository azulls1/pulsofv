# -*- coding: utf-8 -*-
"""Arma la carpeta entregables/ (lo que se hornea en la imagen del backend) y su catálogo:
- el .docx y el .pdf entregados (../entregable/), y el paquete de entrega con un LEEME que mapea la rúbrica;
- los casos de muestra del simulador en CSV (sintéticos);
- la figura de arquitectura, las especificaciones (Spec Kit) y los artefactos de BMad.
Escribe db/catalogo_entregables.sql (upsert de pulsofv.entregables) que deploy.sh aplica en Supabase maestría.

Uso:  python3 scripts/preparar_entregables.py   (después de scripts/generar_semilla.py)
"""
import csv
import hashlib
import io
import os
import shutil
import sys
import time
import zipfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
ACTIVIDAD = RAIZ.parent
DESTINO = RAIZ / "entregables"
NOMBRE_DOC = "Actividad1_Individual_HernandezMata_Adonai"
URL = "https://" + os.getenv("DOMINIO", "pulsofv.iagentek.com.mx")
REPO = os.getenv("REPO", "https://github.com/azulls1/pulsofv")

sys.path.insert(0, str(RAIZ / "fuente"))
import casos_muestra as M  # noqa: E402
import contenido as C  # noqa: E402


def csv_texto(encabezado: list[str], filas: list[tuple]) -> str:
    b = io.StringIO()
    w = csv.writer(b)
    w.writerow(encabezado)
    w.writerows(filas)
    return "﻿" + b.getvalue()  # BOM: Excel abre los acentos bien


def leeme(c) -> str:
    return f"""# Actividad 1 individual — Propuesta de caso de uso: IA aplicada a negocio

**{c.PORTADA['alumno']}**
**Asignatura:** {c.PORTADA['asignatura']} · {c.PORTADA['programa']}
**Profesora:** {c.PORTADA['profesora']}
**Caso de uso:** {c.PORTADA['titulo']}

## Archivos

| Archivo | Qué es |
|---|---|
| `{NOMBRE_DOC}.docx` | Documento de la actividad. Cuerpo Calibri 12, interlineado 1.5 en cuerpo y referencias, y tablas de 10.5 pt. |
| `{NOMBRE_DOC}.pdf` | El mismo documento en PDF |

## Dónde está cada criterio de la rúbrica

| Criterio | Peso | En el documento | En el portal |
|---|---|---|---|
| C1 · Problema de negocio y sector | 10 % | 1. Introducción · 2. Problema y lienzo | {URL}/propuesta · {URL}/lienzo |
| C2 · Plausibilidad de la IA | 20 % | 2. Problema y lienzo · 5. Regulación y ética | {URL}/simulador · {URL}/regulacion |
| C3 · Recursos y herramientas | 30 % | 3. Servicios y herramientas de IA | {URL}/herramientas |
| C4 · Arquitectura de alto nivel | 20 % | 4. Arquitectura (Figura 1) | {URL}/arquitectura |
| C5 · Coherencia, formato, conclusiones y referencias | 20 % | 6. Plan · 7. Conclusiones · Referencias | {URL}/plan · {URL}/referencias · {URL}/cumplimiento |

Portal interactivo, con el simulador que recorre el flujo de la propuesta paso a paso con casos sintéticos:
**{URL}** · código: {REPO}

Los casos del simulador son sintéticos: no corresponden a ningún paciente ni notificador real.
"""


def main() -> None:
    catalogo: list[tuple] = []  # (ruta, nombre, tipo, criterio, detalle)

    def agregar(origen: Path | None, ruta: str, nombre: str, tipo: str, criterio: str, detalle: str, texto: str | None = None):
        d = DESTINO / ruta
        d.parent.mkdir(parents=True, exist_ok=True)
        if texto is not None:
            d.write_text(texto, encoding="utf-8")
        else:
            shutil.copy2(origen, d)
        catalogo.append((ruta, nombre, tipo, criterio, detalle))

    # 1) Documento entregado y paquete de entrega
    doc = ACTIVIDAD / "entregable"
    if not doc.exists():  # clon del repositorio sin la carpeta de la actividad: se reutiliza lo ya preparado
        print("Sin ../entregable: se conserva entregables/ tal como está en el repositorio")
        return
    if DESTINO.exists():
        shutil.rmtree(DESTINO)
    DESTINO.mkdir()
    agregar(doc / f"{NOMBRE_DOC}.docx", f"documento/{NOMBRE_DOC}.docx", "Documento de la actividad (Word)", "Documento",
            "Entrega", f"Propuesta completa · 10 páginas · cuerpo Calibri 12 a 1.5 · {len(C.REFERENCIAS)} referencias")
    agregar(doc / f"{NOMBRE_DOC}.pdf", f"documento/{NOMBRE_DOC}.pdf", "Documento de la actividad (PDF)", "PDF",
            "Entrega", "El mismo documento en PDF, listo para leer y subir al campus")
    zip_ruta = DESTINO / "documento" / f"{NOMBRE_DOC}_Entrega.zip"
    # ZIP determinista: misma fecha interna (la del .docx) → mismo SHA-256 si el contenido no cambió
    fecha = time.localtime((doc / f"{NOMBRE_DOC}.docx").stat().st_mtime)[:6]
    with zipfile.ZipFile(zip_ruta, "w", zipfile.ZIP_DEFLATED) as z:
        for nombre, datos in [*((f"{NOMBRE_DOC}.{ext}", (doc / f"{NOMBRE_DOC}.{ext}").read_bytes()) for ext in ("docx", "pdf")),
                              ("LEEME.md", leeme(C).encode())]:
            info = zipfile.ZipInfo(f"{NOMBRE_DOC}/{nombre}", date_time=fecha)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            z.writestr(info, datos)
    catalogo.append((f"documento/{NOMBRE_DOC}_Entrega.zip", "Paquete de entrega", "Paquete", "Entrega",
                     "Documento .docx + .pdf y un LEEME que ubica cada criterio de la rúbrica"))

    # 2) Datos del simulador: casos de muestra (sintéticos) con la etiqueta esperada de cada uno
    agregar(None, "datos/casos_de_muestra.csv", "Casos de muestra del simulador", "Datos", "Simulador",
            "12 reportes SINTÉTICOS con su etiqueta esperada (evento, caso válido, gravedad, duplicado)",
            csv_texto(["id", "canal", "fecha_recepcion", "titulo", "texto", "hay_evento", "caso_valido", "grave", "duplicado_de"],
                      [(x["id"], x["canal"], x["fecha_recepcion"], x["titulo"], x["texto"], int(x["esperado"]["evento"]),
                        int(x["esperado"]["valido"]), int(x["esperado"]["grave"]), x["esperado"]["duplicado_de"] or "")
                       for x in M.CASOS]))

    # 3) Figuras
    agregar(RAIZ / "docs" / "figuras" / "arquitectura.png", "figuras/arquitectura.png", "Arquitectura de alto nivel (figura 1 del documento)",
            "Figura", "C4", "Seis pasos con actores, rama de muestreo, revisión de duplicados y retorno")
    for f in sorted((RAIZ / "docs/figuras/diagramas").glob("*.png")):
        agregar(f, f"figuras/{f.name}", f.stem.replace("-", " ").capitalize(), "Figura", "Figuras", "Diagrama · PNG 2x")
    titulos = {"anatomia-flujo": "La línea de entrada de casos", "anatomia-gravedad": "El tablero de gravedad y plazo"}
    for f in sorted((RAIZ / "docs/figuras").glob("anatomia*/*.png")):
        agregar(f, f"figuras/{f.name}", titulos.get(f.stem, f.stem), "Figura", "Figuras", "Figura isométrica interactiva · PNG 2x")

    # 4) Metodología: Spec Kit y BMad
    for f in sorted((RAIZ / "specs").rglob("*.md")):
        rel = f.relative_to(RAIZ)
        agregar(f, f"especificaciones/{rel}", rel.name, "Especificación", "Spec Kit", str(rel.parent))
    constitucion = RAIZ / ".specify/memory/constitution.md"
    if constitucion.exists():
        agregar(constitucion, "especificaciones/constitution.md", "constitution.md", "Especificación", "Spec Kit",
                "Principios del proyecto")
    for f in sorted([*(RAIZ / "_bmad-output").rglob("*.md"), *(RAIZ / "_bmad-output").rglob("*.yaml")]):
        rel = f.relative_to(RAIZ / "_bmad-output")
        agregar(f, f"bmad/{rel}", rel.name, "BMad", "BMad", str(rel.parent))

    # Catálogo con SHA-256
    filas = []
    for orden, (ruta, nombre, tipo, criterio, detalle) in enumerate(catalogo):
        datos = (DESTINO / ruta).read_bytes()
        filas.append((ruta, nombre, tipo, criterio, detalle, len(datos), hashlib.sha256(datos).hexdigest(), orden))

    def q(v):
        return str(v) if isinstance(v, int) else "'" + str(v).replace("'", "''") + "'"

    sql = ["-- GENERADO por scripts/preparar_entregables.py — catálogo de entregables", "begin;",
           "delete from pulsofv.entregables;",
           "insert into pulsofv.entregables (ruta, nombre, tipo, criterio, detalle, bytes, sha256, orden) values",
           ",\n".join("    (" + ", ".join(q(v) for v in f) + ")" for f in filas) + ";", "commit;", ""]
    (RAIZ / "db" / "catalogo_entregables.sql").write_text("\n".join(sql), encoding="utf-8")
    total = sum(f[5] for f in filas)
    print(f"✓ entregables/: {len(filas)} archivos · {total / 1e6:.1f} MB · catálogo en db/catalogo_entregables.sql")


if __name__ == "__main__":
    main()
