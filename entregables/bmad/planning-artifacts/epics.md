---
status: final
stepsCompleted: [requirements-inventory, epic-list, stories]
inputDocuments:
  - ../../specs/001-pulso-fv/spec.md
  - ../../specs/001-pulso-fv/tasks.md
  - prd.md
  - architecture.md
---

# Pulso FV · farmacovigilancia asistida por IA - Epic Breakdown

## Overview

Épicas e historias del **portal** (capa B). Siguen las historias de usuario de Spec Kit (US1–US6) más una
épica de plataforma y una de despliegue. Los requisitos no se copian: se citan por id (FR-/SC-) y las tareas
detalladas están en `tasks.md` (T001–T068).

> No confundir con los **apartados del documento** (capa A: resumen, introducción, lienzo, herramientas,
> arquitectura, ética, plan, conclusiones, referencias). Esos son *contenido* que el portal muestra, no
> trabajo de estas épicas.

## Requirements Inventory

### Functional Requirements

FR-001…FR-030 de `spec.md`.

### NonFunctional Requirements

SC-001…SC-010 de `spec.md`; regla de las dos capas y principios I–VIII de la constitución.

### Additional Requirements

Datos en Supabase maestría, esquema `pulsofv`; portal en vivo en `pulsofv.iagentek.com.mx` desde el 6-dic-2026; repositorio `github.com/azulls1/pulsofv`.

### UX Design Requirements

Forest DS, WCAG 2.2 AA, 360 px, movimiento reducido (FR-029).

### FR Coverage Map

| Épica | Requisitos | Tareas Spec Kit |
|---|---|---|
| 1 · Plataforma y datos | FR-001, FR-026…FR-028, FR-030, SC-007 | T001–T018 |
| 2 · Simulador del flujo (US1) | FR-008…FR-019, SC-003…SC-005, SC-010 | T019–T036 |
| 3 · Contenido del documento (US2, US3) | FR-001…FR-007, SC-001, SC-006 | T037–T050 |
| 4 · Cumplimiento (US4) | FR-020, FR-021, SC-001, SC-002 | T051–T054 |
| 5 · Evaluación en lote (US5) | FR-022 | T055–T058 |
| 6 · Entregables y metodología (US6) | FR-023…FR-025 | T059–T063 |
| 7 · Despliegue y calidad | FR-027, FR-029, SC-006…SC-009 | T064–T068 |

## Epic List

1. Plataforma y datos
2. Simulador del flujo
3. Contenido del documento
4. Cumplimiento
5. Evaluación en lote
6. Entregables y metodología
7. Despliegue y calidad

## Epic 1: Plataforma y datos

Base segura con el contenido cargado desde la fuente única y la API y el shell en pie.

### Story 1.1: Esquema y seguridad

As a alumno, I want las cinco tablas con RLS forzado, So that el contenido y los análisis no queden expuestos por la API de Supabase.

**Given** `db/migraciones/` **When** se aplican **Then** existen cinco tablas en el esquema `pulsofv` con RLS forzado y una política para `pulsofv_app` **And** `anon` no lee filas.

### Story 1.2: Semilla desde la fuente única

As a alumno, I want cargar `contenido.py` y los casos de muestra con un comando, So that el portal diga lo mismo que el .pdf.

**Given** `../fuente/` **When** corre `scripts/generar_semilla.py` y se aplica `003_contenido.sql` **Then** hay una fila `actividad1` con el contenido, el enunciado, la tabla de normas, los parámetros del simulador y los 12 casos **And** el comando es idempotente.

### Story 1.3: API base y shell del portal

As a visitante, I want navegar el portal desde la barra lateral, So that llegue a cualquier página con teclado o con el menú móvil.

**Given** la base cargada **When** se abre el portal **Then** `/api/health` responde con db y redis **And** las 12 rutas son navegables con teclado desde la barra lateral **And** «Saltar al contenido» es el primer elemento enfocable.

## Epic 2: Simulador del flujo

Un visitante recorre los diez pasos con un reporte sintético y ve la evidencia de cada sugerencia.

### Story 2.1: Casos de muestra y léxicos

As a alumno, I want 12 casos sintéticos con etiqueta esperada y léxicos sin acentos, So that el simulador tenga con qué demostrarse y medirse.

**Given** `fuente/casos_muestra.py` y `backend/app/lexico.py` **When** se genera la semilla **Then** los casos C01–C12 cubren caso válido, criterios incompletos, no es caso, duplicado, negación, instrucción incrustada, datos personales, falta de medicamento y amenaza para la vida **And** ningún caso corresponde a una persona real.

### Story 2.2: Seudonimización y extracción

As a visitante, I want ver los datos personales sustituidos por marcadores y las entidades extraídas con su evidencia, So that entienda cómo se protege la privacidad antes de analizar.

**Given** un texto con correo, teléfono, dirección y nombres **When** se analiza **Then** el texto mostrado solo contiene marcadores **And** paciente, notificador, medicamentos, reacciones afirmadas, dudosas y negadas, fechas y desenlace salen con `{texto, inicio, fin}` que coincide con lo resaltado.

### Story 2.3: Triage, criterios mínimos y gravedad

As a visitante, I want saber si el texto es un posible evento, si el caso es válido y si es grave, So that vea por qué la IA propone cada cosa.

**Given** C03, C04 y C08 **When** se analizan **Then** C03 sale «sin evento» con los pasos 4.x omitidos, C04 muestra qué criterio mínimo falta y qué seguimiento se pediría, y C08 no sale grave porque el texto niega los criterios.

### Story 2.4: Duplicado, plazo, prioridad y orquestación

As a visitante, I want ver el posible duplicado, el plazo y la prioridad con la decisión pendiente, So that vea que el especialista es quien decide.

**Given** C06 y C02 **When** se analizan **Then** C06 se marca posible duplicado de C01 con la similitud por atributo **And** C02 muestra el plazo en días naturales desde la recepción, rotulado parámetro de demostración, y prioridad alta **And** en ambos `decision` es `pendiente` y `requiere_revision_humana` es `true`.

### Story 2.5: Endpoints y servidor local

As a alumno, I want `GET /api/casos` y `POST /api/flujo/analizar` también en un servidor local sin base, So that pueda probar sin Postgres, Redis ni Docker.

**Given** un texto de 10 a 4000 caracteres **When** se llama a `POST /api/flujo/analizar` con la cabecera `portal-pulsofv` **Then** responde el análisis completo y solo registra un agregado anónimo **And** sin la cabecera responde 403 y fuera de rango, 422 **And** `servidor_local.py` sirve lo mismo.

### Story 2.6: Página del simulador

As a visitante, I want elegir un caso o pegar un texto y ver la tira de diez pasos, So that recorra el flujo sin leer código.

**Given** `/simulador` **When** se elige un caso o se pega un texto y se analiza **Then** se ven la tira de pasos, la tarjeta de cada paso con su herramienta y su estado con texto e icono, el texto seudonimizado con las evidencias resaltadas y la lista de puntos a confirmar **And** la página lleva el rótulo «demostración del diseño, no prueba de concepto del documento».

## Epic 3: Contenido del documento

El visitante lee, tal cual, lo que el documento propone.

### Story 3.1: Contenido y resumen

As a profesora evaluadora, I want un resumen con el mapa de la rúbrica, So that llegue a cada criterio en un clic.

**Given** el contenido **When** se abre *Resumen* **Then** se ven la portada, el resumen ejecutivo, los KPI (8 herramientas, 6 pasos, 17 referencias, 12 casos) y el mapa de la rúbrica con enlace a cada página **And** cada texto viene de la API.

### Story 3.2: Propuesta, lienzo, herramientas y arquitectura

As a profesora evaluadora, I want ver el problema, el lienzo de siete elementos, las ocho herramientas y la Figura 1, So that califique C1, C3 y C4 sin abrir el documento.

**Given** `/propuesta`, `/lienzo`, `/herramientas` y `/arquitectura` **When** se abren **Then** el texto coincide con el documento **And** la arquitectura muestra la figura, las cuatro capas y los seis pasos con enlace al simulador.

### Story 3.3: Regulación, plan y referencias

As a profesora evaluadora, I want ver las obligaciones en México y distinguirlas de los marcos voluntarios, los seis riesgos con su control, el plan por etapas y las referencias, So that califique C2 y C5.

**Given** `/regulacion`, `/plan` y `/referencias` **When** se abren **Then** se ven las obligaciones en México, los marcos voluntarios y la aplicación condicionada en la Unión Europea, la tabla de seis riesgos y controles, cinco etapas sin fechas ni costos, cuatro indicadores y 17 referencias en APA 7.

## Epic 4: Cumplimiento

El alumno comprueba antes de entregar que el documento cumple el enunciado y la rúbrica.

### Story 4.1: Comprobaciones contra el documento

As a alumno, I want 26 comprobaciones contra el .docx y el .pdf, So that detecte una divergencia antes del cierre.

**Given** el contenido y el documento entregado **When** se llama a `/api/cumplimiento` **Then** 26 de 26 cumplen, con las páginas, la fuente, el tamaño y el interlineado efectivo del cuerpo y las referencias leídos del archivo, con un aviso informativo sobre el tamaño de las tablas **And** si una sección deja de coincidir, P.1 falla con la evidencia.

### Story 4.2: Página Cumplimiento

As a profesora evaluadora, I want ver los requisitos agrupados con su evidencia y un enlace a la página que los cubre, So that verifique rápido.

**Given** `/cumplimiento` **When** se abre **Then** se ven los requisitos agrupados, el anillo de progreso y la insignia en el menú **And** los fallos se señalan con texto, no solo con color.

## Epic 5: Evaluación en lote

El visitante ve cómo se comporta el simulador contra los 12 casos de muestra, sin confundirlo con desempeño real.

### Story 5.1: Evaluación y tarea del worker

As a alumno, I want pasar los 12 casos por el simulador en el worker, So that vea métricas sin bloquear la API.

**Given** los casos con etiqueta esperada **When** se llama a `POST /api/evaluacion` **Then** responde 202 y el worker deja la evaluación `completada` con sensibilidad y especificidad del triage, criterios mínimos, gravedad, duplicados y exactitud por campo **And** si la cola no está disponible responde 503.

### Story 5.2: Panel de evaluación

As a visitante, I want un botón que lance la evaluación y una tabla caso por caso, So that vea dónde acierta y dónde no.

**Given** `/simulador` **When** se pulsa «evaluar» **Then** se ven las métricas con aciertos y total y la tabla caso por caso **And** una nota indica que no es desempeño real ni resultado del piloto.

## Epic 6: Entregables y metodología

La profesora descarga lo entregado y conoce cómo se construyó el portal.

### Story 6.1: Catálogo, paquete de entrega y ZIP

As a profesora evaluadora, I want descargar los archivos por separado o en un ZIP con manifiesto, So that compruebe sus SHA-256.

**Given** `entregables/` **When** se llama a `/api/entregables` **Then** el catálogo lista tipo, criterio, tamaño y SHA-256 **And** solo se sirven rutas del catálogo **And** el ZIP lo arma el worker con `MANIFIESTO_SHA256.txt` y se conservan los tres más recientes.

### Story 6.2: Páginas Entregables y Metodología

As a visitante, I want una página con las descargas y otra con el método, So that entienda las dos capas.

**Given** `/entregables` y `/metodologia` **When** se abren **Then** se ven la entrega para la profesora, las descargas, la generación del ZIP con sondeo, las dos capas y los artefactos de Spec Kit y BMad.

## Epic 7: Despliegue y calidad

El portal se despliega de forma reproducible y se comprueba en local.

### Story 7.1: Stack y Traefik

As a alumno, I want un stack con cuatro servicios y los routers y middlewares de Traefik, So that el portal viva en su dominio con HTTPS.

**Given** `deploy/stack.yml` **When** se despliega **Then** `web`, `api`, `worker` y `redis` (`pulsofv_redis`) corren con límites, los routers `pulsofv-web`, `pulsofv-api` y `pulsofv-api-escritura` y los middlewares `pulsofv-hsts`, `pulsofv-cabeceras-api`, `pulsofv-limite`, `pulsofv-limite-escritura` y `pulsofv-cuerpo`.

### Story 7.2: `deploy.sh` reproducible

As a alumno, I want un solo script que genere la semilla, aplique migraciones y verifique, So that cada despliegue sea igual.

**Given** `deploy/deploy.sh` y `.env.deploy` **When** el integrador ejecute el despliegue **Then** regenera semilla y entregables, aplica las migraciones con la seguridad al final, construye `:<sha>` y verifica servicio, réplicas, imagen, salud y HTTPS.

### Story 7.3: Cabeceras, accesibilidad y responsive

As a visitante, I want un portal usable con teclado, desde 360 px y con movimiento reducido, So that nadie quede fuera.

**Given** las 12 rutas **When** se revisan con teclado y a 360, 640, 768 y 1440 px **Then** hay foco visible, contraste suficiente y ninguna animación con `prefers-reduced-motion: reduce` **And** nginx entrega CSP, `frame-ancestors`, COOP y `Permissions-Policy`.

### Story 7.4: Verificación local completa

As a alumno, I want ejecutar `quickstart.md` de punta a punta, So that sepa que el portal funciona antes de subirlo.

**Given** un clon limpio **When** se ejecuta `bash scripts/verificar.sh --e2e` **Then** todo pasa y el simulador responde con los 12 casos.

## Epic 8: Base de operación y calidad

T069–T074 de Spec Kit. El 6-dic-2026 se comprobó la base nueva en local, incluidos el verificador, las migraciones,
el guardián y la accesibilidad del build. El despliegue y sus comprobaciones en vivo quedan en T074.
