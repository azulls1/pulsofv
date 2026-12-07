# Método de trabajo y restauración de las herramientas

Pulso FV se construye con dos herramientas que dejan carpetas locales (`.specify/` y `_bmad/`) y habilidades del asistente.
Lo que se versiona es lo mínimo para volver a dejarlas idénticas; lo demás se regenera con los comandos de abajo.

| Herramienta | Versión fijada | Responde | Dónde queda lo versionado |
|---|---|---|---|
| Spec Kit | **1.2.2** | *Cómo* se construye y con qué evidencia | `.specify/memory/constitution.md`, `.specify/init-options.json`, `specs/001-pulso-fv/` |
| BMad Method (módulo `bmm`) | **6.12.4** | *Qué* se construye y *por qué* | `_bmad/_config/manifest.yaml`, `_bmad-output/` |

Una pieza no se duplica entre las dos: se referencia. Cada épica de BMad se vuelve una especificación de Spec Kit.

## Restaurar las herramientas en un clon limpio

Desde la carpeta `dev/`. Los dos archivos versionados guardan la versión y el asistente con el que se instalaron, de modo que el
comando se arma a partir de ellos y no depende de la memoria de nadie. Requiere `uv` y Node 24.

```bash
# 1. Spec Kit 1.2.2, siempre desde la etiqueta del repositorio oficial (no desde PyPI)
ASISTENTE="$(python3 -c 'import json; print((d := json.load(open(".specify/init-options.json"))).get("integration") or d["ai"])')"
uvx --from "git+https://github.com/github/spec-kit.git@v1.2.2" specify init --here --force \
    --non-interactive --script sh --integration "$ASISTENTE"

# 2. BMad 6.12.4 con el módulo bmm, en español (después de Spec Kit: así no chocan)
HERRAMIENTA="$(sed -n '/^ides:/,$ p' _bmad/_config/manifest.yaml | sed -n 's/^ *- //p' | head -1)"
npx bmad-method@6.12.4 install --directory . --modules bmm --tools "$HERRAMIENTA" \
    --user-name "Adonai Samael Hernández Mata" --communication-language Spanish --document-output-language Spanish \
    --set bmm.user_skill_level=expert --set bmm.project_knowledge=docs -y
```

La integración restaura las diez habilidades de Spec Kit. Comprobación en `.specify/init-options.json` debe decir `"speckit_version": "1.2.2"` y `_bmad/_config/manifest.yaml` debe decir
`version: 6.12.4`. Spec Kit no toca la constitución ni `specs/`; BMad no toca `_bmad-output/`. Si algún archivo versionado cambia
tras restaurar, se revisa con `git diff` antes de confirmar.

**Actualizar** una de las dos: se cambia la versión en este archivo y en el comando, se corre, se corre `bash scripts/verificar.sh`
y se confirma el manifiesto nuevo en el mismo commit.

## Ciclo de trabajo

- Capacidad nueva: épica en `_bmad-output/planning-artifacts/` y luego `specify → clarify → plan → tasks → analyze → implement`.
- Lote de correcciones: Spec Kit, con la sección «Contratos afectados y dependientes» de la especificación.
- Arreglo trivial: commit directo con su prueba.
- Un commit por arreglo y por módulo; la suite completa se corre una vez por lote, con `bash scripts/verificar.sh`.

## Verificación local (la misma que el CI)

```bash
bash scripts/verificar.sh
bash scripts/verificar.sh --e2e
```

El comando imprime una tabla de resultados. Comprueba lint de Python, pytest, tipos y plantillas Angular, build de producción,
estilo, reintentos, migraciones y permisos en PostgreSQL desechable, sintaxis Bash y el contenido que se versionará.
El proyecto desactiva la caché persistente de Angular para evitar el aborto de LMDB con Node 24 en macOS.

El recorrido opcional sirve el build de producción con la API local. Si falta el navegador, puede instalarse fuera del proyecto:

```bash
NAVEGADOR_DIR="$(mktemp -d)"
npm install --prefix "$NAVEGADOR_DIR" --no-audit --no-fund playwright-core@1.65.2
"$NAVEGADOR_DIR/node_modules/.bin/playwright-core" install chromium-headless-shell
PLAYWRIGHT_MODULE="$NAVEGADOR_DIR/node_modules/playwright-core" bash scripts/verificar.sh --e2e
```

`CHROMIUM` acepta la ruta de un navegador sin ventana ya instalado. CI usa los mismos pasos y ejecuta además el ensayo con
PostgreSQL 15 (`bash scripts/verificar-postgres.sh`), Betterleaks 1.9.0 fijado por versión y checksum sobre todo el historial,
`pip-audit`, `npm audit`, Semgrep y Trivy sobre las dos imágenes. El inventario CycloneDX de cada imagen se guarda como artefacto.

La auditoría de Python bloquea con cualquier aviso. La de npm bloquea los avisos críticos y muestra el informe completo.
El 6-dic-2026 quedaron dos avisos altos de `@angular/router` 22.2.0 limitados a SSR. El portal sirve una SPA estática en nginx.

## Ganchos de git (una vez por clon)

```bash
git config core.hooksPath .githooks
```

`.githooks/pre-commit` corre el guardián de estilo, el grep de menciones prohibidas sobre lo que se va a confirmar y, si hay
`betterleaks` o `gitleaks` instalado, el escaneo de secretos sobre lo preparado. Si frena un commit, se arregla la causa; no se
salta con `--no-verify`.

## Reglas del repositorio

- Las herramientas de asistencia no se nombran en lo versionado. `scripts/verificar.sh` y el gancho lo comprueban con un grep sobre
  `git ls-files`; las únicas excepciones son los dos archivos que registran el asistente con el que se instalaron las herramientas
  (`.specify/init-options.json` y `_bmad/_config/manifest.yaml`), que son los que alimentan el comando de restauración.
- Las instrucciones para quien trabaje en el código viven en `AGENTS.md`; el producto, en `PRODUCT.md`.
- Los secretos nunca se versionan: `deploy/.env.deploy` está fuera del repositorio y el escaneo del CI revisa todo el historial.
