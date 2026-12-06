# Pulso FV · farmacovigilancia asistida por inteligencia artificial

Portal web de la **Actividad 1 individual** de *Inteligencia Artificial y Computación Cognitiva* (UNIR México, Maestría en Inteligencia Artificial;
alumno Adonai Samael Hernández Mata; profesora Adriana Cervantes Castillo). Presenta de forma navegable la propuesta del documento entregado y,
sobre todo, permite **probar el flujo**: se pega o se elige un reporte *sintético* de sospecha de reacción adversa y el simulador muestra, paso a paso, lo que
haría la herramienta de mercado que propone el documento.

- Dominio previsto: `pulsofv.iagentek.com.mx` (el registro DNS y el despliegue están pendientes).
- Repositorio: `github.com/azulls1/pulsofv`.
- Todo el texto académico sale de **una sola fuente**: `fuente/contenido.py`, la misma que genera el .docx y el .pdf entregados. El portal no lo reescribe.

> **Dos capas que no se mezclan.** La capa A es el documento académico (ya entregado). La capa B es este software. Lo que el portal agrega
> —el simulador del flujo y la evaluación en lote— se rotula siempre como **demostración del diseño**: no es una prueba de concepto del documento
> ni lo sustituye. Los casos son inventados y nunca debe pegarse información real de pacientes.

## Qué hay en el portal

| Ruta | Página | Qué muestra | Criterio de la rúbrica |
|---|---|---|---|
| `/resumen` | Resumen | Portada, resumen ejecutivo, cifras y mapa de la rúbrica | — |
| `/propuesta` | Introducción y problema | Contexto, problema de negocio, propuesta de valor | C1 · 10 % |
| `/lienzo` | Lienzo | Los siete elementos del enunciado (Tabla 1) | C1 |
| `/herramientas` | Herramientas | Ocho servicios y productos de mercado (Tabla 2) y el paso del flujo donde actúa cada uno | C3 · 30 % |
| `/arquitectura` | Arquitectura y flujo | Figura 1 (cuatro capas) y los seis pasos del flujo | C4 · 20 % |
| `/simulador` | **Probar el flujo** | El simulador y la evaluación en lote | C2 · 20 % |
| `/regulacion` | Regulación y ética | NOM-220, ICH E2D, LFPDPPP, GAMP 5, NIST AI RMF, OMS, CIOMS XIV, Reglamento (UE) 2024/1689; seis riesgos con su control (Tabla 3) | C2 |
| `/plan` | Plan y conclusiones | Cinco etapas, cuatro indicadores, cuatro mejoras y conclusiones | C5 · 20 % |
| `/referencias` | Referencias | Doce referencias APA 7, todas citadas | C5 |
| `/cumplimiento` | Cumplimiento | 26 comprobaciones del enunciado y la rúbrica contra el .docx y el .pdf | — |
| `/metodologia` | Metodología | Spec Kit y BMad, con enlaces a cada artefacto | — |
| `/entregables` | Entregables | Descarga del .docx, el .pdf, el paquete de entrega, los casos en CSV y los artefactos del método; ZIP generado por un worker | — |

## El simulador del flujo

Es **determinista y local**: reglas y léxicos en Python (`backend/app/flujo.py`, `backend/app/lexico.py`), sin servicios de IA, sin red, sin llaves y sin costo.
La misma entrada da siempre la misma salida. El texto pegado **no se guarda**: solo queda un conteo anónimo (canal, veredicto, prioridad) en `pulsofv.analisis`.

Recorre los pasos del apartado 4 del documento, con la herramienta que el documento propone para cada uno:

| Paso | Qué hace | Herramienta del documento |
|---|---|---|
| 1 | Recepción: canal y fecha de recepción (el día cero de los plazos) | Conectores de canal y cola de entrada |
| 2 | Privacidad: oculta correo, teléfono, dirección, CURP y nombres; conserva solo iniciales, edad y sexo; marca instrucciones escondidas en el texto | Azure AI Speech y Azure AI Language: PII |
| 3 | Triage: posible evento, con duda (va a la bandeja) o sin evento (muestreo de descartes, nunca se borra) | Azure AI Language: clasificación personalizada |
| 4.1 | Entidades: paciente (iniciales, edad, sexo), notificador, fármaco (dosis y frecuencia), reacción (con término sugerido y negación o duda), fechas | Text Analytics for health |
| 4.2 | Los **cuatro criterios mínimos** de un caso válido (paciente, notificador, medicamento sospechoso y evento); si falta alguno, pide el seguimiento preciso | Azure OpenAI (salida estructurada) |
| 4.3 | **Gravedad** según criterios regulatorios: muerte, amenaza para la vida, hospitalización, discapacidad, anomalía congénita, evento médicamente importante; respeta la negación | Azure OpenAI (salida estructurada) |
| 4.4 | **Posible duplicado** frente a la base de muestra: medicamento, reacción, edad, sexo, iniciales y fecha de inicio | Base de seguridad (Oracle Argus Safety o equivalente) |
| 4.5 | **Plazo de notificación**: fecha límite, días transcurridos y restantes | Reglas de plazo (NOM-220-SSA1-2016) |
| 5 | **Revisión humana obligatoria**: prioridad en la bandeja y qué debe confirmar el especialista; la decisión siempre queda pendiente | Base de seguridad |
| 6 | Mejora continua: lo que se registraría para medir y recalibrar | Azure Machine Learning y Power BI |

Cada campo cita el fragmento del texto que lo justifica (se resalta con *ver en el texto*). Los 12 casos de muestra (`fuente/casos_muestra.py`) son sintéticos y
sirven también de «base de seguridad» para detectar duplicados. Una tarea de Celery los pasa en lote por el simulador y mide sensibilidad del triage, exactitud por campo
y demás frente a la etiqueta que se escribió al redactar cada caso: es una medición del simulador, no del sistema real ni un resultado del piloto.

**Parámetro, no dato del documento.** El documento solo dice que los plazos de los casos graves se cuentan en días naturales desde que la empresa conoce el caso.
El simulador usa **15 días naturales** como valor de demostración (`parametros` en el contenido); lo confirma el responsable sanitario con el texto vigente de la NOM-220.

## Arquitectura

```
Traefik ─┬─ web    (nginx, Angular 22 + Tailwind 4 + estilos Forest)
         └─ /api → api (FastAPI)  ─┬─ Postgres (Supabase maestría, esquema pulsofv, RLS)
                    worker (Celery) ┴─ Redis (pulsofv_redis)
```

- `backend/` · FastAPI + Celery + Redis; `app/flujo.py` es el simulador; `tests/` con pytest.
- `frontend/` · Angular 22, Tailwind 4 y el kit `src/forest/`; una página por ruta, `httpResource` para los datos.
- `db/migraciones/` · `001_esquema.sql` (esquema `pulsofv`), `002_seguridad.sql` (rol `pulsofv_app`, RLS forzado, `anon` y `authenticated` sin acceso) y `003_contenido.sql` (generado).
- `scripts/` · `generar_semilla.py` y `preparar_entregables.py` leen `../fuente` y `../entregable`; `servidor_local.py` corre la API sin base de datos.
- `deploy/` · `deploy.sh` y `stack.yml` para Docker Swarm con Traefik; secreto `pulsofv_db_dsn_v1`.
- `specs/001-pulso-fv/` · especificación, plan, tareas, investigación, modelo de datos y contrato de la API (Spec Kit).
- `_bmad-output/` · brief, PRD, arquitectura, épicas y estado del sprint (BMad).
- `entregables/` · lo que se hornea en la imagen del backend y se ofrece para descargar.

## Correrlo en local

```bash
# 1) Contenido y entregables (leen ../fuente y ../entregable)
python3 scripts/generar_semilla.py
python3 scripts/preparar_entregables.py

# 2) Backend: pruebas
python3 -m venv backend/.venv && backend/.venv/bin/pip install -r backend/requirements-dev.txt
cd backend && .venv/bin/pytest -q && cd ..

# 3) API sin Postgres ni Redis (consultas en memoria, Celery inmediato) y frontend con proxy
backend/.venv/bin/python scripts/servidor_local.py          # http://127.0.0.1:8000
cd frontend && npm ci && npx ng serve --proxy-config proxy.local.json
```

Compilar el frontend: `cd frontend && npx ng build`.

## Seguridad

- Esquema propio `pulsofv` con RLS habilitado y forzado; `anon` y `authenticated` sin privilegios; una política por tabla para `pulsofv_app`.
- Credencial de la base solo como secreto de Swarm; los datos del servidor viven en `deploy/.env.deploy`, fuera del repositorio.
- Las escrituras (`POST`) exigen la cabecera `X-Requested-With: portal-pulsofv`; Traefik limita la tasa por IP y el tamaño del cuerpo; la API no publica su documentación.
- El texto del simulador no se guarda ni se registra; las descargas solo sirven rutas del catálogo.
- Contenedores sin privilegios; imágenes etiquetadas con el hash del commit.

## Despliegue

`deploy/deploy.sh` regenera la semilla y los entregables, sincroniza el código, migra, construye las imágenes, crea el secreto si falta, despliega el stack `pulsofv`
y verifica réplicas, imagen, portada y `/api/health`. Requiere `deploy/.env.deploy` (plantilla en `deploy/.env.deploy.ejemplo`) y que el registro DNS de
`pulsofv.iagentek.com.mx` ya apunte al servidor. **Pendiente:** el registro DNS y el primer despliegue.

## Regenerar el documento

El texto vive en `../fuente/contenido.py`. Tras cualquier cambio: `python3 ../fuente/construir.py`, luego `python3 scripts/generar_semilla.py` y
`python3 scripts/preparar_entregables.py`, y volver a correr las pruebas.
