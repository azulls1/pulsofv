# Pulso FV · farmacovigilancia asistida por IA — documento de diseño (fuente única)

Portal web que presenta, de forma interactiva y verificable, la **Actividad 1 individual** de *Inteligencia
Artificial y Computación Cognitiva* (UNIR México, Maestría en Inteligencia Artificial): una propuesta de caso de
uso de IA aplicada a negocio, la farmacovigilancia de un laboratorio farmacéutico. Alumno: Adonai Samael
Hernández Mata · Profesora: Adriana Cervantes Castillo.

- Dominio previsto: **https://pulsofv.iagentek.com.mx** (VPS iaGentek, Docker Swarm + Traefik); el registro DNS
  aún no existe, por lo que el primer despliegue está pendiente.
- Repositorio: **github.com/azulls1/pulsofv**
- Base de datos: **Supabase maestría** (`supabase-maestria_db`, esquema propio `pulsofv`, rol `pulsofv_app`)
- Fuente de textos: `../fuente/contenido.py` (el mismo archivo que genera el .docx y el .pdf entregados con
  `../fuente/construir.py`; copia sincronizada en `dev/fuente/`)

## 1. Dos capas

| Capa | Qué es | Dónde vive |
|---|---|---|
| **A · El documento** | Propuesta de caso de uso: resumen ejecutivo, introducción, problema, lienzo, herramientas, arquitectura, regulación y ética, plan, conclusiones y referencias | `fuente/contenido.py` → `pulsofv.contenido` |
| **B · El portal** | Este software, que presenta, comprueba y demuestra la capa A | código, `specs/`, `_bmad-output/` |

Lo que el portal agrega —el **simulador del flujo**, los **12 casos sintéticos** y la **evaluación en lote**—
se rotula como **demostración del diseño, no prueba de concepto del documento**. El documento declara que no
incluye implementación; el portal solo muestra qué haría cada herramienta en cada paso.

## 2. Stack

| Capa | Tecnología |
|---|---|
| Frontend | Angular 22 (standalone, signals, `httpResource`, View Transitions) + Tailwind CSS 4 + Forest Design System |
| API | Python 3.11 · FastAPI · psycopg 3 (pool) · pypdf (lectura del PDF entregado) |
| Simulador | `backend/app/flujo.py` y `lexico.py`: reglas y léxicos locales, solo biblioteca estándar |
| Trabajos asíncronos | Celery 5.6 con Redis 7 (sin persistencia) como broker y backend de resultados |
| Datos | PostgreSQL 15 de Supabase maestría (secreto Swarm `pulsofv_db_dsn_v1`) |
| Despliegue | Docker Swarm (stack `pulsofv`), Traefik v3 con Let's Encrypt, red `iagenteknet` |

Servicios del stack: `web` (nginx sin privilegios :8080), `api` (uvicorn :8000), `worker` (celery, concurrencia
2) y `redis` (direccionado como `pulsofv_redis`). Routers de Traefik: `pulsofv-web`, `pulsofv-api` y
`pulsofv-api-escritura`; middlewares `pulsofv-hsts`, `pulsofv-cabeceras-api`, `pulsofv-limite`,
`pulsofv-limite-escritura` y `pulsofv-cuerpo`.

## 3. Trabajos de Celery

1. **`pulsofv.evaluar_muestra`** — pasa los 12 casos de muestra por el simulador, cada uno contra los casos
   recibidos antes, y compara con la etiqueta esperada: sensibilidad y especificidad del triage, criterios
   mínimos, gravedad, duplicados y exactitud por campo (edad, sexo, fármacos, reacciones). Se rotula como
   medición del simulador, no como desempeño real. Conserva las 100 evaluaciones más recientes.
2. **`pulsofv.generar_entregable`** — empaqueta el catálogo de entregables en un ZIP con manifiesto SHA-256;
   conserva los 3 más recientes.

El análisis de un reporte **no** usa la cola: se calcula dentro de la petición y no guarda el texto.

## 4. Modelo de datos (Supabase maestría, esquema `pulsofv`)

| Tabla | Contenido |
|---|---|
| `pulsofv.contenido` | una fila (`actividad1`) en jsonb: portada, textos del documento, normas, enunciado y rúbrica, parámetros del simulador y 12 casos de muestra |
| `pulsofv.analisis` | agregados anónimos de cada análisis (canal, veredicto, válido, grave, duplicado, prioridad, huella); se conservan 5000 |
| `pulsofv.evaluaciones` | evaluaciones en lote: estado y resultado (jsonb); se conservan 100 |
| `pulsofv.entregables` | catálogo de archivos entregables con tamaño y SHA-256 |
| `pulsofv.paquetes` | ZIP generados por el worker |

Seguridad: RLS forzado en todas las tablas, `public`, `anon` y `authenticated` sin privilegios, una política por
tabla para `pulsofv_app`. **No se guarda** el texto pegado, la IP ni las entidades extraídas.

## 5. El simulador: diez pasos

Cada paso muestra la herramienta del documento que haría ese trabajo en la propuesta real, un estado (`ok`,
`alerta`, `omitido` o `info`), filas de resultado con evidencia sobre el texto seudonimizado y el texto del
documento para esa fase.

| Paso | Qué hace el simulador | Herramienta del documento |
|---|---|---|
| 1 · Recepción | Registra canal, fecha de recepción, caracteres y palabras | Conectores de canal y cola de entrada |
| 2 · Privacidad | Sustituye correo, URL, CURP, teléfono, dirección, fecha de nacimiento y nombres por marcadores; separa iniciales del paciente; distingue autonotificación de terceros | Azure AI Speech (llamadas) y Azure AI Language: PII |
| 3 · Triage | Puntaje y veredicto `posible_evento` (≥ 0,70), `duda` (≥ 0,40) o `sin_evento`; detecta consulta comercial e instrucciones incrustadas | Azure AI Language: clasificación personalizada |
| 4.1 · Entidades | Paciente, notificador, medicamentos con dosis y frecuencia, reacciones afirmadas, dudosas y negadas, fechas y desenlace | Text Analytics for health |
| 4.2 · Criterios mínimos | Paciente, notificador, medicamento y reacción; qué falta y qué seguimiento se pediría | Modelo de lenguaje con salida estructurada (herramienta 5 de la Tabla 2) |
| 4.3 · Gravedad | Seis criterios (muerte, amenaza para la vida, hospitalización, discapacidad, anomalía congénita, evento médicamente importante) con negación; muestra los descartados | Modelo de lenguaje con salida estructurada (herramienta 5 de la Tabla 2) |
| 4.4 · Duplicado | Similitud ponderada contra los casos recibidos antes (umbral 0,75) | Base de seguridad (Oracle Argus Safety o equivalente) |
| 4.5 · Plazo | Días naturales desde la recepción; estados en plazo, por vencer (3 días o menos) y vencido | Reglas de plazo (NOM-220-SSA1-2016) |
| 5 · Revisión humana | Prioridad (urgente, alta, media, normal), ruta y puntos a confirmar; **decisión siempre `pendiente`** | Base de seguridad (Oracle Argus Safety o equivalente) |
| 6 · Mejora continua | Indicadores que alimentaría el caso | Azure Machine Learning y Power BI |

Reglas transversales:

- **Determinista y local:** misma entrada, misma fecha de recepción y mismo día, misma salida y misma huella.
- **Aplanado que conserva la longitud:** minúsculas y sin acentos carácter por carácter, para que la evidencia
  coincida con lo resaltado.
- **Negación y duda:** ventana de hasta 42 caracteres dentro del mismo enunciado; lo negado se descarta y se
  muestra, lo dudoso se acepta marcado.
- **Instrucciones incrustadas:** se tratan como dato, se señalan y no cambian el resultado.
- **Plazo de demostración:** el documento dice «días naturales desde que la empresa conoce el caso»; los 15
  días son un parámetro (`plazo_grave_dias`) que confirma el responsable sanitario con la NOM-220-SSA1-2016. Se
  rotula así en la interfaz y no se calcula plazo individual para un caso no grave.
- **Términos en inglés:** el término sugerido de una reacción es un ejemplo de demostración, no una codificación
  oficial.

## 6. Páginas

Doce rutas con carga diferida, agrupadas en la barra lateral:

| Grupo | Ruta | Página | Criterio |
|---|---|---|---|
| Principal | `/resumen` | Portada, resumen ejecutivo, KPI y mapa de la rúbrica | — |
| La propuesta | `/propuesta` | Introducción y problema | C1 |
| La propuesta | `/lienzo` | Lienzo de siete elementos | C1 |
| La propuesta | `/herramientas` | Ocho herramientas del mercado | C3 |
| La propuesta | `/arquitectura` | Figura 1, cuatro capas y seis pasos | C4 |
| La propuesta | `/regulacion` | Ocho normas, ética y seis riesgos con su control | C2 |
| La propuesta | `/plan` | Plan por etapas, indicadores, mejoras y conclusiones | C5 |
| La propuesta | `/referencias` | Doce referencias en APA 7 | C5 |
| En vivo | `/simulador` | Probar el flujo y evaluación en lote | demostración |
| Entrega | `/cumplimiento` | 26 comprobaciones contra el .docx y el .pdf | — |
| Entrega | `/metodologia` | Dos capas, Spec Kit y BMad | — |
| Entrega | `/entregables` | Catálogo con SHA-256 y ZIP | — |

## 7. Identidad visual: Forest DS

Solo modo claro. Los tokens están en `frontend/src/styles.css` (`@theme`) sobre el kit de `frontend/src/forest/`.

| Token | Valor | Uso |
|---|---|---|
| Fondo | `#F7F8F7` | Fondo de la aplicación |
| Panel | `#FFFFFF` | Tarjetas |
| Forest | `#04202C` | Texto, acento, botón primario |
| Evergreen | `#304040` | Texto secundario fuerte |
| Pine | `#5B7065` | Texto tenue |
| Moss | `#9EADA3` | Detalles |
| Fog | `#C9D1C8` | Separadores suaves |
| Borde | `#DFE4E0` | Bordes de tarjetas y campos |
| Éxito | `#059669` | Estado `ok`, requisito cumplido |
| Aviso | `#D97706` | Estado `alerta` |
| Error | `#DC2626` | Requisito no cumplido |

Tipografías: **Sora** (títulos), **DM Sans** (texto) y **JetBrains Mono** (datos, evidencias, huellas y SHA-256).
Esquinas redondeadas, sombras suaves y curva de movimiento tipo Apple (`--ease-apple`).

## 8. Componentes

| Componente | Función |
|---|---|
| `encabezado` | Título de página con rótulo de criterio |
| `estado` | Carga, vacío y error con botón de reintento (FR-028) |
| `kpi` | Cifra grande con rótulo |
| `icono` | Trazos propios, sin librería de iconos |
| `paginador` | Navegación entre listas largas |
| `revelar` | Aparición al desplazar, anulada con movimiento reducido |

## 9. Flujo visual del simulador

1. **Entrada:** selector de los 12 casos, área de texto (10 a 4000 caracteres), canal y fecha de recepción; aviso
   permanente de casos sintéticos y rótulo «demostración del diseño, no prueba de concepto del documento».
2. **Tira de diez pasos:** cada paso con número, estado en texto e icono (nunca solo color) y enlace a su tarjeta.
3. **Tarjeta por paso:** herramienta del documento, resumen, filas de resultado (`ok`, `falta`, `alerta`,
   `info`), notas y el texto del documento para esa fase.
4. **Texto seudonimizado:** los marcadores `[CORREO]`, `[TELÉFONO]`, `[DIRECCIÓN]`, `[PACIENTE M.G.]` y
   `[NOTIFICADOR]` sustituyen los datos; al pasar el puntero por una fila (o enfocarla) se resalta su fragmento.
5. **Resumen del caso:** válido o no, gravedad, duplicado, plazo, prioridad y **decisión pendiente**, con la lista
   de puntos a confirmar por el especialista.
6. **Evaluación en lote:** botón, sondeo, métricas con aciertos y total, tabla caso por caso y nota de que no es
   desempeño real.

## 10. Accesibilidad y movimiento

- WCAG 2.1 AA; `lang="es-MX"`; «Saltar al contenido» como primer elemento enfocable; foco visible con anillo
  doble; menú móvil operable con teclado.
- Usable desde 360 px; se revisa a 360, 768 y 1440 px.
- El estado nunca depende solo del color: lleva texto e icono.
- `prefers-reduced-motion: reduce` anula View Transitions, aparición al desplazar y animaciones del simulador
  (`sinMovimiento()`).
- Errores en español, con reintento donde aplica (403, 429, 503).

## 11. Seguridad y privacidad

- Escrituras (`POST`) con la cabecera `X-Requested-With: portal-pulsofv`; sin ella, 403.
- Límite de tasa general y de escritura y límite de cuerpo en Traefik; CSP, `frame-ancestors`, COOP y
  `Permissions-Policy` en nginx.
- Contenedores sin root; secreto Swarm para el DSN; sin `/docs` ni `/openapi.json`.
- Sin autenticación de usuarios: el contenido es de solo lectura para la aplicación.
- El texto analizado no se guarda; solo un agregado anónimo y una huella de 12 caracteres.

## 12. Cómo se construyó

Dos métodos complementarios para la capa B: la integración de **Spec Kit** (`/speckit-specify → clarify → plan →
tasks → analyze → implement`; artefactos en `specs/001-pulso-fv/`) responde *cómo y con qué evidencia*, y **BMad**
(`_bmad-output/planning-artifacts/`: brief, PRD, arquitectura y épicas) responde *qué y por qué*. La
constitución del proyecto (`.specify/memory/constitution.md`) fija los principios I–VIII.
