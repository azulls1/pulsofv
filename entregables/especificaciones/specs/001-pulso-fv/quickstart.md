# Quickstart — Portal Pulso FV

Rutas relativas a la raíz del repositorio (`dev/`, remoto `github.com/azulls1/pulsofv`). La fuente
académica está un nivel arriba, en `../fuente/contenido.py`; `scripts/generar_semilla.py` la copia a
`dev/fuente/` para que un clon se pueda reproducir solo. Los casos de muestra (`fuente/casos_muestra.py`)
son propios del portal y viven solo en `dev/fuente/`.

## Requisitos

Python 3.11 · Node 24 + npm · para desplegar: Docker en el servidor, acceso SSH y
`deploy/.env.deploy` (plantilla en `deploy/.env.deploy.ejemplo`, fuera del repositorio). El verificador local usa un PostgreSQL embebido. CI ejecuta también el ensayo en PostgreSQL 15 con Docker.

## 1. Pruebas del backend (sin base de datos)

```bash
cd backend
python3.11 -m venv .venv && .venv/bin/pip install -r requirements-dev.txt
.venv/bin/python -m pytest -q
```

Las pruebas leen el contenido de `fuente/contenido.json` y los entregables de `entregables/`; si se cambió
la fuente, regenerarlos antes:

```bash
python3 scripts/generar_semilla.py        # → db/migraciones/003_contenido.sql y fuente/contenido.json
python3 scripts/preparar_entregables.py   # → entregables/ y db/catalogo_entregables.sql (requiere ../entregable/)
```

## 2. Portal completo en local, sin Postgres ni Redis

`scripts/servidor_local.py` levanta la misma API de `backend/app` con las consultas en memoria (contenido de
`fuente/contenido.json`, catálogo de `db/catalogo_entregables.sql`) y Celery en modo inmediato, así que el
simulador, la evaluación en lote y el ZIP funcionan igual que en producción.

```bash
# Terminal 1 — API en http://127.0.0.1:8000 (puerto con PUERTO=…)
backend/.venv/bin/python scripts/servidor_local.py

# Terminal 2 — frontend en http://localhost:4200 con /api hacia la API local
cd frontend && npm ci && npx ng serve --proxy-config proxy.local.json
```

Sin `--proxy-config proxy.local.json`, `ng serve` usa `proxy.conf.json`, que manda `/api` al dominio público.
Los ZIP generados en local quedan en `.paquetes_local/`. Al terminar, detener ambos procesos.

## 3. Probar el simulador a mano

Con el servidor local arriba:

```bash
curl -s http://127.0.0.1:8000/api/casos | python3 -m json.tool | head -20
curl -s -X POST http://127.0.0.1:8000/api/flujo/analizar \
  -H 'content-type: application/json' -H 'X-Requested-With: portal-pulsofv' \
  -d '{"texto":"Soy la Dra. Ana Torres. Mi paciente, mujer de 40 años, tomó ibuprofeno de 400 mg y tuvo vómito. Correo: ana@ejemplo.mx","canal":"correo"}'
```

En el portal: *Probar el flujo* → elegir un caso (C01 a C12) o pegar un reporte **sintético** → *Analizar*.

## 4. Comprobaciones antes de confirmar cambios

```bash
bash scripts/verificar.sh
bash scripts/verificar.sh --e2e                 # con el navegador que indica docs/METODO.md
# La página Cumplimiento (o GET /api/cumplimiento) debe mostrar 26 de 26
```

## 5. Despliegue

`deploy/deploy.sh` es la única vía. Lee `deploy/.env.deploy` (fuera del repositorio): regenera semilla y
entregables, sincroniza el código al servidor, aplica las migraciones (`002_seguridad.sql` al final), construye
las imágenes con el sha del commit, crea el secreto `pulsofv_db_dsn_v1` si falta, despliega el stack
`pulsofv` y verifica réplicas, imagen, contenedores, portada HTTPS y `/api/health`. Portal [en vivo](https://pulsofv.iagentek.com.mx) desde el 6-dic-2026.
La [evidencia local](checklists/accesibilidad-2026-12-06.md) registra el alcance de la base antes de desplegarla.
