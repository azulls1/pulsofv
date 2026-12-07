# Data Model — Fase 1

PostgreSQL 15 de Supabase maestría, **esquema propio `pulsofv`** (no se toca `public`). Cinco tablas.
Migraciones: `db/migraciones/001_esquema.sql`, `002_seguridad.sql` y `003_contenido.sql` (generada), más
`db/catalogo_entregables.sql` (generado). Todas son idempotentes.

**Quién escribe**: `pulsofv.contenido` la llena `003_contenido.sql` (de `scripts/generar_semilla.py`) y
`pulsofv.entregables`, `db/catalogo_entregables.sql` (de `scripts/preparar_entregables.py`); `deploy.sh` aplica
ambos con el administrador de la base. La API solo las lee. `pulsofv.analisis`, `pulsofv.evaluaciones` y
`pulsofv.paquetes` las escribe la API (insertar) y el worker (actualizar evaluaciones y paquetes).

**Lo que no se guarda**: el texto que se pega en el simulador, las entidades extraídas, la IP y cualquier
dato del visitante. El resultado completo del análisis se calcula en cada petición y se devuelve, no se
almacena (principio III).

```mermaid
erDiagram
  contenido ||..o{ evaluaciones : "casos de muestra de"
  entregables ||..o{ paquetes : "se empaquetan en"
  contenido ||..o{ analisis : "parámetros y base de"
```

(Relaciones lógicas, sin claves foráneas: la evaluación lee los casos de la fila de contenido y copia el
resultado; el paquete copia los archivos en el ZIP; el análisis solo guarda un agregado.)

## 1. `pulsofv.contenido` — una sola fila

| Columna | Tipo | Restricciones / origen |
|---|---|---|
| `id` | text | PK, `check (id = 'actividad1')` |
| `datos` | jsonb | not null · todo el contenido (ver estructura) |
| `actualizado_en` | timestamptz | not null, `default now()`; se renueva en cada carga |

Estructura de `datos` (la arma `generar_semilla.construir()`):

| Clave | Contenido | Origen |
|---|---|---|
| `portada` | universidad, programa, asignatura, actividad, título, subtítulo, alumno, profesora, fecha, aviso | `contenido.PORTADA` |
| `resumen` | tres párrafos del resumen ejecutivo | `contenido.RESUMEN` |
| `introduccion` | tres párrafos | `contenido.INTRODUCCION` |
| `problema` | dos párrafos (cuatro puntos débiles del proceso manual) | `contenido.PROBLEMA` |
| `valor` | propuesta de valor y etapas de la cadena de valor | `contenido.VALOR` |
| `lienzo` | 7 × `{elemento, texto}` | `contenido.LIENZO` |
| `herramientas_intro`, `herramientas` | introducción y 8 × `{nombre, tecnica, categoria, descripcion}` con `categoria` como alias de `tecnica` | `contenido.HERRAMIENTAS*` |
| `arquitectura_intro`, `flujo`, `actores_flujo` | introducción, 6 pasos del flujo y 6 etiquetas de actor en el mismo orden. El paso 1 distingue el sello de recepción del día cero regulatorio | `contenido.ARQUITECTURA_INTRO`, `FLUJO` |
| `etica_intro`, `riesgos` | 2 párrafos y 6 × `{riesgo, control}` | `contenido.ETICA_INTRO`, `RIESGOS` |
| `regulacion` | 3 × `{norma, texto}` con las obligaciones en México, los marcos voluntarios y la aplicación condicionada en la UE | `contenido.ETICA_INTRO`, agrupado por párrafos y por la oración con el identificador `2024/1689` |
| `plan_intro`, `plan` | introducción y 5 × `{etapa, texto}` | `contenido.PLAN*` |
| `indicadores` | 4 × `{nombre, descripcion}` | `contenido.INDICADORES` |
| `mejoras` | 4 textos | `contenido.MEJORAS` |
| `conclusiones` | 3 párrafos | `contenido.CONCLUSIONES` |
| `referencias` | 17 cadenas en APA 7 con segmentos en cursiva delimitados por `*` y 15 URL al final de sus entradas | `contenido.REFERENCIAS` |
| `enunciado` | 12 contenidos mínimos, extensión, fuera de alcance y rúbrica C1–C5 con puntos y peso | `generar_semilla.ENUNCIADO` |
| `parametros` | `plazo_grave_dias` 15, `dias_por_vencer` 3, `umbral_posible_evento` 0,70, `umbral_duda` 0,40, `umbral_duplicado` 0,75 | `generar_semilla.PARAMETROS` |
| `casos` | 12 casos de muestra sintéticos: `id`, `orden`, `canal`, `fecha_recepcion`, `titulo`, `texto`, `esperado` | `fuente/casos_muestra.py` |

`esperado` (etiqueta escrita a mano): `evento`, `valido`, `grave`, `duplicado_de` (id o null), `edad`,
`sexo`, `farmacos`, `reacciones`. La API pública **quita** `esperado` de `/api/casos`; solo la evaluación en
lote lo usa.

## 2. `pulsofv.analisis` — agregados anónimos del simulador

| Columna | Tipo | Restricciones / origen |
|---|---|---|
| `id` | uuid | PK, `default gen_random_uuid()` |
| `canal` | text | not null (`llamada`, `correo`, `formulario`, `visita`) |
| `veredicto` | text | not null, `check in ('posible_evento','duda','sin_evento')` |
| `caso_valido` | boolean | not null |
| `grave` | boolean | not null |
| `posible_duplicado` | boolean | not null |
| `prioridad` | text | not null (`urgente`, `alta`, `media`, `normal`) |
| `huella` | text | not null · primeros 12 caracteres del SHA-256 de la entrada; no permite reconstruir el texto |
| `creado_en` | timestamptz | not null, `default now()` |

Índice `analisis_creado (creado_en desc)`. La API conserva los 5000 más recientes (`purgar_analisis`). Sirve
solo para el contador «análisis hechos» de *Resumen*.

## 3. `pulsofv.evaluaciones` — evaluaciones en lote

| Columna | Tipo | Restricciones / origen |
|---|---|---|
| `id` | uuid | PK, `default gen_random_uuid()` |
| `task_id` | text | id de la tarea de Celery |
| `estado` | text | not null, `default 'pendiente'`, `check in ('pendiente','completada','error')` |
| `resultado` | jsonb | métricas, campos y casos (ver «Modelo de la evaluación») |
| `error` | text | mensaje genérico si falló |
| `duracion_ms` | int | |
| `creado_en` | timestamptz | not null, `default now()` |
| `completado_en` | timestamptz | |

Índice `evaluaciones_creado`. Se conservan las 100 más recientes.

## 4. `pulsofv.entregables` — catálogo con huellas

| Columna | Tipo | Restricciones / origen |
|---|---|---|
| `ruta` | text | PK · ruta relativa dentro de `entregables/` |
| `nombre`, `tipo`, `criterio`, `detalle` | text | `detalle` por defecto vacío |
| `bytes` | bigint | not null |
| `sha256` | text | not null, `check (length(sha256) = 64)` |
| `orden` | smallint | not null, por defecto 0 |

Tipos: `Documento`, `PDF`, `Paquete`, `Datos`, `Figura`, `Especificación`, `BMad`.

## 5. `pulsofv.paquetes` — ZIP generados

| Columna | Tipo | Restricciones / origen |
|---|---|---|
| `id` | uuid | PK |
| `task_id` | text | |
| `estado` | text | not null, `check in ('pendiente','completada','error')` |
| `archivo`, `sha256`, `error` | text | |
| `n_archivos` | int | incluye `MANIFIESTO_SHA256.txt` |
| `bytes` | bigint | |
| `creado_en`, `completado_en` | timestamptz | |

Se conservan los 3 más recientes; el worker borra del volumen los ZIP que ya no están registrados.

## Seguridad

`001_esquema.sql` habilita RLS y revoca privilegios públicos en la transacción que crea las tablas.
`002_seguridad.sql` reaplica la protección al final del despliegue. Fuerza RLS y revoca los permisos de
`PUBLIC`, `anon`, `authenticated` y `service_role` en el esquema, sus tablas y sus secuencias.
`pulsofv_app` puede leer el contenido y catálogo, y gestionar análisis, evaluaciones y paquetes.
El rol admite 25 conexiones, 15 s por sentencia, 5 s por bloqueo y 75 s de inactividad dentro de una transacción.

## Modelo de salida del simulador (`POST /api/flujo/analizar`)

No se almacena. Estructura de la respuesta (`flujo.analizar` + `main._con_documento`):

| Clave | Contenido |
|---|---|
| `huella` | 12 caracteres del SHA-256 de versión de reglas, canal, fecha de recepción, día y texto |
| `version_reglas` | `"1.0"` |
| `aviso` | simulación determinista y local; solo casos sintéticos |
| `entrada` | `canal`, `canal_nombre`, `fecha_recepcion`, `caracteres`, `palabras` |
| `campos` | `paciente` (`iniciales`, `edad`, `sexo`), `notificador` (`rol`, `rol_etiqueta`, `contacto`), `farmacos[]`, `reacciones[]`, `fechas[]`, `desenlace` |
| `resumen` | `veredicto_triage`, `puntaje_triage`, `hay_evento`, `caso_valido`, `criterios_faltantes[]`, `grave`, `nivel_gravedad`, `posible_duplicado`, `plazo_estado`, `fecha_limite`, `prioridad`, `ruta`, `requiere_revision_humana` (siempre `true`), `decision` (siempre `"pendiente"`), `puntos_a_confirmar[]` |
| `pasos[]` | diez pasos (ver abajo) |

**Paso**: `id`, `fase` (1–6 del documento), `numero` (`"1"`, `"2"`, `"3"`, `"4.1"`…`"4.5"`, `"5"`, `"6"`),
`titulo`, `herramienta` (la del documento), `estado` (`ok` | `alerta` | `omitido` | `info`), `resumen`,
`items[]`, `notas[]` y `texto_documento` y `actor_documento` (el texto y la etiqueta de la fase en `flujo` y `actores_flujo`).

| id | numero | Herramienta del documento |
|---|---|---|
| `recepcion` | 1 | Conectores de canal y cola de entrada |
| `privacidad` | 2 | Azure AI Speech (llamadas) y Azure AI Language: PII |
| `triage` | 3 | Azure AI Language: clasificación personalizada |
| `entidades` | 4.1 | Text Analytics for health |
| `criterios` | 4.2 | Modelo de lenguaje con salida estructurada (herramienta 5 de la Tabla 2) |
| `gravedad` | 4.3 | Modelo de lenguaje con salida estructurada (herramienta 5 de la Tabla 2) |
| `duplicado` | 4.4 | Base de seguridad (Oracle Argus Safety o equivalente) |
| `plazo` | 4.5 | Reglas de plazo (NOM-220-SSA1-2016) |
| `revision` | 5 | Base de seguridad (Oracle Argus Safety o equivalente) |
| `mejora` | 6 | Azure Machine Learning y Power BI |

**Fila de resultado** (`items[]`): `etiqueta`, `valor`, `estado` (`ok` | `falta` | `alerta` | `info`) y
`evidencia` (`{texto, inicio, fin}` o `null`).

**Evidencia**. `texto` contiene un valor verificado o enmascarado. `inicio` y `fin` ubican la coincidencia
en el texto de trabajo interno.

**Plazo** (paso 4.5, en `resumen`): `aplica`, `estado` (`en_plazo` | `por_vencer` | `vencido` |
`sin_plazo_individual`), `dias_plazo` (15, parámetro de demostración), `fecha_recepcion`, `fecha_limite`,
`dias_transcurridos`, `dias_restantes`.

## Modelo de la evaluación (`resultado` de `pulsofv.evaluaciones`)

`total_casos`; `metricas`: `sensibilidad_triage`, `especificidad_triage`, `criterios_minimos`, `gravedad`,
`duplicados` y `exactitud_por_campo`, cada una `{aciertos, total, razon}`; `campos`: `edad`, `sexo`,
`farmacos`, `reacciones`; `casos[]`: `id`, `titulo`, `esperado`, `obtenido`, `aciertos` por campo; `nota`
(no es desempeño real ni resultado del piloto); `duracion_ms`.
