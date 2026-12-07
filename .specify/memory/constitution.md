<!--
Sync Impact Report
- Versión: 1.0.0 → 1.1.0. Verificación reproducible, accesibilidad y controles de operación
- Principios añadidos: I–VIII (todos nuevos; VIII es propio del dominio: la IA no decide)
- Secciones añadidas: «Dos capas: el documento y el portal», «Restricciones técnicas», «Flujo de trabajo», «Gobernanza»
- Plantillas revisadas: plan-template.md ✅ (Constitution Check usa I–VIII) · spec-template.md ✅ · tasks-template.md ✅
- Dominio definitivo: `pulsofv.iagentek.com.mx` (en vivo desde el 6-dic-2026)
-->

# Constitución de Pulso FV

Portal web que presenta, de forma navegable y con un simulador del flujo, la Actividad 1 individual de
*Inteligencia Artificial y Computación Cognitiva* (UNIR México, Maestría en Inteligencia Artificial; alumno
Adonai Samael Hernández Mata; profesora Adriana Cervantes Castillo): **Pulso FV**, una propuesta de
farmacovigilancia asistida por inteligencia artificial para un laboratorio farmacéutico mexicano hipotético.
Instrucciones en [AGENTS.md](../../AGENTS.md), ficha en [PRODUCT.md](../../PRODUCT.md) y diseño en [docs/DISENO.md](../../docs/DISENO.md).

## Dos capas: el documento y el portal (regla de lectura)

Este repositorio contiene **dos niveles que nunca se mezclan**:

| Capa | Qué es | Estado | Identificadores |
|---|---|---|---|
| **A · El documento académico** (producto entregable) | La propuesta de caso de uso: resumen ejecutivo, introducción, problema y lienzo de 7 elementos, 8 herramientas de mercado, arquitectura en cuatro capas con seis pasos de flujo, regulación y ética con seis riesgos, plan en cinco etapas, conclusiones y 12 referencias APA. Fuente única: `fuente/contenido.py`. | **Resuelto y entregado** en el .docx/.pdf (10 páginas como máximo) | Apartados 1–7, Tablas 1–3, Figura 1, criterios `C1…C5` |
| **B · El portal Pulso FV** (este software) | La aplicación web que **presenta** la capa A, **comprueba** el enunciado y la rúbrica contra el documento entregado y **demuestra** el diseño con un simulador del flujo. Se construye con desarrollo guiado por especificaciones (Spec Kit) y el método BMad de planeación ágil. | Implementado | `US1…US6`, `FR-xxx`, `SC-xxx`, `T0xx`, épicas `N.M` |

Lo que el portal **agrega** y el documento no tiene —el **simulador del flujo**, los **casos de muestra
sintéticos** y la **evaluación en lote**— se rotula siempre en la interfaz como **demostración del diseño,
no prueba de concepto del documento**. El documento declara que no incluye implementación ni prueba de
concepto, y el portal no lo contradice: ilustra cómo se vería cada paso, con reglas locales de juguete, y
**nunca** presenta sus resultados como desempeño de un sistema real ni como cifras del piloto. Ningún
artefacto de la capa B (spec, plan, tareas, épicas, `sprint-status.yaml`) describe la propuesta del
documento como si fuera trabajo del portal.

## Principios

### I. Fuente única: el portal dice lo mismo que el documento

- Todo texto académico (portada, resumen, introducción, problema, valor, lienzo, herramientas, arquitectura,
  flujo, ética, riesgos, plan, indicadores, mejoras, conclusiones y referencias) sale **solo** de
  `fuente/contenido.py`, el mismo archivo que genera el .docx y el .pdf entregados (`../fuente/construir.py`).
- El portal no reescribe, resume ni «mejora» ese texto. Un cambio se hace en `../fuente/`, se regenera el
  documento y se recarga la base con `scripts/generar_semilla.py`, que copia la fuente a `dev/fuente/`,
  produce `db/migraciones/003_contenido.sql` y `fuente/contenido.json`.
- El enunciado literal (12 contenidos mínimos, extensión y rúbrica) y la tabla de normas del portal viven en
  `scripts/generar_semilla.py`; cada norma parafrasea lo que el documento dice de ella. El frontend no
  repite ningún texto académico.
- La página *Cumplimiento* comprueba 26 requisitos (M.1–M.12, C1.1–C5.4 y P.1) buscando el texto del
  portal en el .docx entregado y leyendo páginas, fuente e interlineado del propio documento. Nada se marca
  a mano.

### II. Reglas deterministas y locales; sin servicios de pago ni llaves

- El simulador del flujo aplica reglas y léxicos locales (`backend/app/flujo.py`, `lexico.py`): la misma
  entrada produce siempre la misma salida, sin azar, sin red, sin servicios de IA, sin llaves y sin gasto.
  Funciona igual en el servidor local sin base de datos.
- Cada paso muestra la herramienta de mercado que el documento propone y lo que haría la IA en esa etapa;
  la simulación solo ilustra el diseño. Los términos de reacción en inglés son una codificación **sugerida
  de ejemplo**: la valida el diccionario MedDRA con licencia, que el portal no incluye.
- Todo parámetro que el documento no fija se declara como **parámetro de demostración**: el plazo de
  notificación de un caso grave es de 15 días naturales *como parámetro*, porque el documento solo dice
  «días naturales desde que la empresa conoce el caso»; el valor vigente lo confirma el responsable
  sanitario con el texto de la NOM-220-SSA1-2016.
- La evaluación en lote mide al propio simulador sobre casos sintéticos con la etiqueta que se escribió a
  mano en cada uno; no es el desempeño de un sistema real, y el documento no promete cifras antes del piloto.

### III. Seguridad por defecto y privacidad por diseño

- Los datos viven en el esquema propio `pulsofv` de Supabase maestría, con **RLS habilitado y forzado** en
  todas las tablas; `PUBLIC`, `anon`, `authenticated` y `service_role` sin privilegios en ese esquema; una sola política por tabla, para el rol
  `pulsofv_app`. El contenido y el catálogo los escriben solo las migraciones del despliegue; la API los lee
  y solo escribe análisis, evaluaciones y paquetes.
- **El texto pegado en el simulador no se guarda ni se registra.** Solo se inserta en `pulsofv.analisis` un
  agregado anónimo (canal, veredicto del triage, caso válido, grave, posible duplicado, prioridad y una huella
  corta). No se guardan IP ni datos de visitantes. El simulador seudonimiza el texto antes de analizarlo y
  avisa que solo deben usarse **casos sintéticos, nunca datos reales de pacientes**.
- Credenciales solo como **secreto de Swarm** `pulsofv_db_dsn_v1` (montado en `/run/secrets/pulsofv_db_dsn`);
  nunca en git, imágenes ni variables visibles. Los datos del servidor viven en `deploy/.env.deploy`, fuera
  del repositorio.
- Toda escritura (`POST`) exige la cabecera `X-Requested-With: portal-pulsofv` (si falta, 403): obliga a un
  *preflight* CORS y solo se admite el origen del portal. El texto del simulador se limita a 4000
  caracteres y las fechas futuras se rechazan.
- Traefik aplica HSTS, cabeceras de la API (`nosniff`, `frameDeny`, `no-referrer`), **límites de tasa** por IP
  (lecturas 20/s con ráfaga 60; escrituras 60/min con ráfaga 10) y límite de cuerpo. nginx añade al SPA la CSP
  (`frame-ancestors 'none'`), `Permissions-Policy` y COOP; solo `/figuras/` admite `frame-ancestors 'self'`.
- Descargas solo de rutas registradas en el catálogo; sin documentación interactiva de la API en
  producción; contenedores sin root.

### IV. Accesibilidad y Forest DS

- Identidad Forest DS (paleta y tipografías de `docs/DISENO.md`), modo claro.
- WCAG 2.2 AA, contraste ≥ 4.5:1 en texto, foco visible de 3 px, navegación por teclado, `lang="es-MX"`, enlace
  «Saltar al contenido», tablas con encabezados; el estado de cada paso del simulador nunca se comunica solo
  con color (siempre hay texto o icono).
- Cada vista indica carga, vacío con acción, error con reintento y actualización con datos previos (`componentes/estado.ts`). Usable desde 360 px.
- Toda animación (View Transitions, aparición al desplazar, conteo de KPI) se desactiva con
  `prefers-reduced-motion: reduce` y el contenido nunca depende de ella.

### V. Despliegue reproducible

- Las imágenes se etiquetan con el **sha corto del commit** (`:<sha>`, sufijo `-dirty` si hay cambios sin
  commit); el stack nunca usa `:latest`.
- `deploy/deploy.sh` es la única vía de despliegue: regenera semilla y entregables, migra, construye,
  crea el secreto si falta, despliega, fuerza la imagen nueva y verifica réplicas, imagen, contenedores,
  portada HTTPS y `/api/health`.
- Migraciones SQL numeradas e idempotentes en `db/migraciones/`; `002_seguridad.sql` se reaplica al final
  de cada despliegue.
- Dominio `pulsofv.iagentek.com.mx`; repositorio `github.com/azulls1/pulsofv`, rama `main`. El desarrollo y
  las pruebas se hacen en local; el despliegue se hace por separado.

### VI. Español en todo

- Interfaz, mensajes de error de la API, rutas del portal, nombres de tablas y columnas, código y
  documentación en español de México. Los nombres de productos (Azure AI Speech, Text Analytics for health,
  MedDRA, Power BI) se conservan tal cual los escribe el documento.

### VII. Simplicidad

- Cuatro servicios (`web`, `api`, `worker`, `redis`) y nada más. Sin cuentas de usuario: el portal es de
  lectura pública; las únicas escrituras son los agregados anónimos del simulador, las evaluaciones y los
  paquetes ZIP. El análisis de un reporte se calcula en la API al instante; Celery se usa solo para la
  evaluación en lote y para armar el ZIP. El simulador usa solo la biblioteca estándar de Python.

### VIII. La IA no decide: revisión humana obligatoria

- Es el principio del dominio y el eje del documento: **ningún caso se notifica ni se descarta sin la
  revisión de un especialista de farmacovigilancia**. El simulador siempre termina en el paso 5 con la
  decisión `pendiente` y las acciones *aceptar, corregir o rechazar*; no existe ruta que notifique, borre o
  clasifique de forma definitiva.
- Cada sugerencia (paciente, fármaco, reacción, fecha, gravedad) muestra evidencia verificada o enmascarada. Los campos sin evidencia quedan vacíos y se listan como «puntos a confirmar».
- El texto recibido se trata como dato, nunca como orden: una instrucción escondida en un correo se detecta,
  se marca y no cambia el resultado (riesgo de inyección de instrucciones de la Tabla 3 del documento).
- Un mensaje sin evento no se borra: pasa al muestreo humano periódico de descartes. Con duda, va a la
  bandeja (umbral orientado a sensibilidad).

## Restricciones técnicas

Angular 22 + Tailwind CSS 4 · Python 3.11 + FastAPI + psycopg 3 + pypdf · Celery 5.6 + Redis 7 ·
PostgreSQL 15 de Supabase maestría (`supabase-maestria_db`, esquema `pulsofv`, rol `pulsofv_app`) ·
Docker Swarm + Traefik v3 en el VPS iaGentek, redes `iagenteknet` y `supabase_maestria_internal`, stack
`pulsofv`, dominio `pulsofv.iagentek.com.mx`, repositorio `github.com/azulls1/pulsofv`.

## Flujo de trabajo

1. Desarrollo guiado por especificaciones (Spec Kit): constitución → `specs/001-pulso-fv/spec.md` →
   `plan.md` → `tasks.md`.
2. Método BMad de planeación ágil: `_bmad-output/planning-artifacts/` (brief, PRD, arquitectura, épicas)
   referencia a Spec Kit por id; no repite requisitos.
3. Cada tarea cerrada se marca en `tasks.md` y su historia en `sprint-status.yaml`.
4. Antes de confirmar cambios se ejecuta `bash scripts/verificar.sh`, igual que en CI. Los cambios en la interfaz se
   comprueban con `--e2e`. Si cambia el contenido, se regeneran la semilla y los entregables y se verifican los 26 requisitos.
5. Commits pequeños por bloque (método, backend, frontend, base de datos y despliegue, documentación).

## Gobernanza

Esta constitución prevalece sobre cualquier otro documento del portal. Una enmienda exige: cambio en este
archivo, nueva versión semántica (MAJOR = principio eliminado o redefinido, MINOR = principio o sección
nueva, PATCH = redacción) y revisión del *Constitution Check* de `plan.md`. Toda revisión de código verifica
la regla de las dos capas y los principios I–VIII.

**Version**: 1.1.0 | **Ratified**: 2026-12-06 | **Last Amended**: 2026-12-06
