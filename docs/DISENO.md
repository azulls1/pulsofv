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
| Trabajos asíncronos | Celery 5.6 con Redis 7 (AOF, volumen persistente y `noeviction`) como broker y backend de resultados |
| Datos | PostgreSQL 15 de Supabase maestría (secreto Swarm `pulsofv_db_dsn_v1`) |
| Despliegue | Docker Swarm (stack `pulsofv`), Traefik v3.7.16 con proveedor Swarm y Let's Encrypt, red `iagenteknet` |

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

El análisis de un reporte se calcula en la petición. El worker confirma tras completar el trabajo y reencola al perder el proceso.
Límite blando de 45 s, duro de 60 s y visibilidad de 120 s. La reserva del ZIP dura 180 s y se protege durante la escritura.

## 4. Modelo de datos (Supabase maestría, esquema `pulsofv`)

| Tabla | Contenido |
|---|---|
| `pulsofv.contenido` | una fila (`actividad1`) en jsonb: portada, textos del documento, normas, enunciado y rúbrica, parámetros del simulador y 12 casos de muestra |
| `pulsofv.analisis` | agregados anónimos de cada análisis (canal, veredicto, válido, grave, duplicado, prioridad, huella); se conservan 5000 |
| `pulsofv.evaluaciones` | evaluaciones en lote: estado y resultado (jsonb); se conservan 100 |
| `pulsofv.entregables` | catálogo de archivos entregables con tamaño y SHA-256 |
| `pulsofv.paquetes` | ZIP generados por el worker |

Seguridad: RLS forzado en todas las tablas, `PUBLIC`, `anon`, `authenticated` y `service_role` sin privilegios, una política por
tabla para `pulsofv_app`. **No se guarda** el texto pegado, la IP ni las entidades extraídas.

Los diagramas técnicos están en [arquitectura del portal](figuras/diagramas/arquitectura-portal.html) y
[modelo de datos](figuras/diagramas/modelo-datos.html), con el perfil Forest compartido.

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
| La propuesta | `/lienzo` | Cadena de valor y lienzo de siete elementos | C1 |
| La propuesta | `/herramientas` | Ocho herramientas del mercado, con su técnica o función y motivo de elección | C3 |
| La propuesta | `/arquitectura` | Figura 1, cuatro capas y seis pasos con etiquetas de actor | C4 |
| La propuesta | `/regulacion` | Obligaciones en México, marcos voluntarios, aplicación condicionada en la UE y seis riesgos con su control | C2 |
| La propuesta | `/plan` | Plan por etapas, indicadores, mejoras y conclusiones | C5 |
| La propuesta | `/referencias` | 21 referencias en APA 7 con cursivas y 19 enlaces | C5 |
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
| Éxito | `#047857` | Estado `ok`, requisito cumplido |
| Aviso | `#B45309` | Estado `alerta` |
| Error | `#B91C1C` | Requisito no cumplido |

Tipografías: **Sora** (títulos), **DM Sans** (texto) y **JetBrains Mono** (datos, evidencias, huellas y SHA-256).
Esquinas redondeadas, sombras suaves y curva de movimiento tipo Apple (`--ease-apple`).

## 8. Componentes

| Componente | Función |
|---|---|
| `encabezado` | Título de página con rótulo de criterio |
| `estado` | Carga, vacío con acción, error con reintento y actualización con datos previos (FR-028) |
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
4. **Evidencia:** cada resultado permite abrir un valor verificado o enmascarado en su propia fila.
5. **Resumen del caso:** válido o no, gravedad, duplicado, plazo, prioridad y **decisión pendiente**, con la lista
   de puntos a confirmar por el especialista.
6. **Evaluación en lote:** botón, sondeo, métricas con aciertos y total, tabla caso por caso y nota de que no es
   desempeño real.

## 10. Sistema de diseño (Forest DS)

Identidad Forest de iAgentek, **solo modo claro**. El **maestro** de todas las fichas es `frontend/src/styles.css`; el kit
`frontend/src/forest/` aporta componentes, página y utilidades y consume esas fichas. Ningún otro archivo escribe a mano un color,
tamaño, radio, sombra o capa: lo impide el guardián `frontend/herramientas/revisa-estilo-global.mjs` (topes en
`frontend/.estilo-global.json`, todos en 0) y lo comprueba `backend/tests/test_diseno.py`, que cruza este documento con el maestro
(valores y razones de contraste). La paleta de fábrica de Tailwind está apagada (`--color-*: initial`): `bg-emerald-400` ya no
compila; solo existen las fichas de abajo. Dentro de SVG y de código TypeScript se usa `var(--color-…)`.

### 10.1 Roles de color

| Ficha | Valor | Rol |
|---|---|---|
| `--color-fondo` | `#F7F8F7` | Fondo de la página (`body`, `bg-fondo`) |
| `--color-panel` | `#FFFFFF` | Superficie de tarjetas, campos y esquemas (`.panel`, `bg-panel`) |
| `--color-borde` | `#DFE4E0` | Filetes y bordes de tablas y campos (decorativo) |
| `--color-texto` | `#04202C` | Texto principal y trazos de tinta |
| `--color-tenue` | `#5B7065` | Texto secundario, rótulos de sección y marcadores de posición |
| `--color-acento` | `#04202C` | Relleno de acción primaria (botón, número activo) |
| `--color-acento-suave` | `#EFF2F0` | Fondo de chips, filas resaltadas y estado «hover» |
| `--color-sobre-acento` | `#FFFFFF` | Texto e iconos sobre relleno oscuro o de color |
| `--color-control` | `#7D8F84` | Borde de campos de formulario |
| `--color-foco` | `#04202C` | Anillo de foco de 3 px |
| `--color-sombra` | `#000000` | Velo translúcido bajo texto sobre fondo oscuro (`bg-sombra/25`) |
| `--color-forest` | `#04202C` | Nombre del kit Forest para la tinta (`text-forest`, `bg-forest`) |
| `--color-bark` | `#1A3036` | Tinta más clara: estado «hover» del botón |
| `--color-evergreen` | `#304040` | Texto de lectura sobre `panel` y `fondo` |
| `--color-pine` | `#5B7065` | Nombre del kit para el texto secundario (`text-pine`) |
| `--color-moss` | `#9EADA3` | Relleno decorativo (barras inactivas, orbes); nunca texto sobre claro |
| `--color-fog` | `#C9D1C8` | Bordes y conectores inactivos (decorativo) |
| `--color-apagado` | `#7D8F84` | Trazos no textuales de bajo énfasis (flechas de apoyo) |
| `--color-bien` | `#047857` | Éxito: texto, icono y relleno |
| `--color-bien-suave` | `#ECFDF5` | Fondo de un mensaje de éxito |
| `--color-mal` | `#B91C1C` | Error y valores negativos: texto, icono y relleno |
| `--color-mal-suave` | `#FEF2F2` | Fondo de un error |
| `--color-aviso` | `#B45309` | Advertencia y valores de alerta: texto, icono y relleno |
| `--color-aviso-suave` | `#FFFBEB` | Fondo de una advertencia |
| `--color-bien-claro` | `#34D399` | Indicador de éxito sobre fondo oscuro |
| `--color-bien-texto-claro` | `#6EE7B7` | Texto de éxito sobre fondo oscuro |
| `--color-mal-texto-claro` | `#FCA5A5` | Texto de error sobre fondo oscuro |

### 10.2 Contraste calculado (WCAG 2.x)

Razón de luminancia relativa entre el primer plano y el fondo en que de verdad se usa; los primeros planos con `/NN` son
translúcidos y se mezclan antes con su fondo. Mínimo 4,5 para texto y 3 para elementos no textuales. Lo recalcula
`test_diseno.py` en cada corrida: si una ficha cambia y la razón baja del mínimo, la prueba falla.

| Primer plano | Fondo | Razón | Mínimo | Dónde |
|---|---|---|---|---|
| `texto` | `fondo` | 15.80 | 4.5 | Cuerpo de texto |
| `texto` | `panel` | 16.83 | 4.5 | Texto en tarjetas |
| `evergreen` | `panel` | 10.86 | 4.5 | Texto de lectura |
| `tenue` | `fondo` | 4.99 | 4.5 | Texto secundario y rótulos de sección |
| `tenue` | `panel` | 5.32 | 4.5 | Texto secundario en tarjetas |
| `tenue` | `acento-suave` | 4.72 | 4.5 | Texto secundario en chips |
| `sobre-acento` | `texto` | 16.83 | 4.5 | Botón primario y barra de marca |
| `sobre-acento` | `bark` | 13.82 | 4.5 | Botón primario en hover |
| `sobre-acento/70` | `texto` | 8.73 | 4.5 | Texto atenuado sobre la tarjeta oscura (mínimo permitido: 70 %) |
| `sobre-acento/70` | `evergreen` | 6.29 | 4.5 | Ídem, en la parte clara del degradado |
| `bien` | `panel` | 5.48 | 4.5 | Éxito sobre tarjeta |
| `bien` | `bien-suave` | 5.21 | 4.5 | Éxito sobre su fondo |
| `mal` | `panel` | 6.47 | 4.5 | Error sobre tarjeta |
| `mal` | `mal-suave` | 5.91 | 4.5 | Error sobre su fondo |
| `aviso` | `panel` | 5.02 | 4.5 | Advertencia sobre tarjeta |
| `aviso` | `aviso-suave` | 4.84 | 4.5 | Advertencia sobre su fondo |
| `bien-texto-claro` | `texto` | 11.04 | 4.5 | Texto de éxito sobre la tarjeta oscura |
| `mal-texto-claro` | `texto` | 8.86 | 4.5 | Texto de error sobre la tarjeta oscura |
| `fog` | `texto` | 10.77 | 4.5 | Descripción de la tarjeta oscura |
| `foco` | `panel` | 16.83 | 3.0 | Anillo de foco sobre tarjetas (no textual) |
| `foco` | `fondo` | 15.80 | 3.0 | Anillo de foco sobre el fondo (no textual) |
| `sobre-acento` | `texto` | 16.83 | 3.0 | Anillo de foco sobre la tarjeta oscura (no textual) |
| `apagado` | `panel` | 3.42 | 3.0 | Flechas de apoyo (no textual) |
| `bien-claro` | `texto` | 8.75 | 3.0 | Indicadores sobre la tarjeta oscura (no textual) |

| `control` | `panel` | 3.42 | 3.0 | Borde de campo |
| `tenue` | `mal-suave` | 4.86 | 4.5 | Mensaje de error |
| `sobre-acento` | `aviso` | 5.02 | 4.5 | Número del paso con alerta |
| `bien-texto-claro` | `evergreen` | 7.13 | 4.5 | Éxito sobre extremo claro del degradado |
| `mal-texto-claro` | `evergreen` | 5.72 | 4.5 | Error sobre extremo claro del degradado |
| `foco` | `acento-suave` | 14.93 | 3.0 | Anillo en filas resaltadas |

Ajustes hechos para llegar a AA (6-dic-2026): `bien` pasó de `#059669` a `#047857`, `aviso` de `#D97706` a `#B45309` y `mal` de
`#DC2626` a `#B91C1C`; el texto de sección y los marcadores de posición pasaron de `moss` (2,2:1) a `tenue`; el texto atenuado
sobre la tarjeta oscura no baja de 70 % de opacidad. `moss`, `fog`, `borde` y `apagado` no se usan para texto sobre fondo claro.

### 10.3 Estados del flujo

| Estado | Fichas | Señal adicional |
|---|---|---|
| Continuar | `bien` / `bien-suave` | Icono de acierto o etiqueta del dato |
| Revisar | `aviso` / `aviso-suave` | Icono de alerta y razón |
| Error | `mal` / `mal-suave` | Mensaje anunciado y acción de reintento |
| Omitido | `tenue` / `acento-suave` | Explicación del motivo |

### 10.4 Tipografía

| Ficha | Valor | Uso |
|---|---|---|
| `--font-sans` | `"DM Sans", system-ui, -apple-system, sans-serif` | Texto corrido (15 px en `body`) |
| `--font-display` | `"Sora", sans-serif` | Títulos (`h1`–`h3`, `.titulo`) |
| `--font-mono` | `"JetBrains Mono", ui-monospace, monospace` | Datos, cifras, rótulos y código |
| `--text-minimo` | `0.5rem` | 8 px: «powered by» |
| `--text-micro` | `0.625rem` | 10 px: rótulos en mayúsculas dentro de tarjetas |
| `--text-etiqueta` | `0.6875rem` | 11 px: etiquetas, rótulos de sección |
| `--text-nota` | `0.78125rem` | 12,5 px: pasos de los flujos |
| `--text-detalle` | `0.8125rem` | 13 px: detalle de listas |
| `--text-lectura` | `0.9375rem` | 15 px: tamaño base y entradas de encabezado |
| `--tracking-rotulo` | `0.14em` | Rótulos de grupo |
| `--tracking-seccion` | `0.12em` | Rótulos de sección |

Escala estándar de Tailwind 4 sin cambios para el resto: `text-xs` (12 px), `text-sm` (14), `text-base` (16), `text-lg` (18),
`text-xl` (20), `text-2xl` (24), `text-3xl` (30), `text-4xl` (36). Interlineado `leading-snug`, `leading-relaxed` y los
propios de la escala. Los rótulos en mayúsculas son siempre mono y con espaciado de letras.

### 10.5 Espaciado, radios y sombras

| Ficha | Valor | Uso |
|---|---|---|
| `--spacing` | `0.25rem` | Base de 4 px: `p-1` = 4 px, `p-4` = 16 px, `gap-6` = 24 px |
| `--radius-sm` | `4px` | Chips pequeños |
| `--radius-md` | `8px` | Botones de paginación, campos pequeños |
| `--radius-lg` | `12px` | Botones y campos (`rounded-lg`) |
| `--radius-xl` | `16px` | Tarjetas y esquemas (`rounded-xl`) |
| `--radius-full` | `9999px` | Píldoras y puntos |
| `--shadow-tarjeta` | `0 1px 2px rgb(0 0 0 / 0.03), 0 4px 12px -2px rgb(0 0 0 / 0.04)` | `.panel` en reposo |
| `--shadow-tarjeta-hover` | `0 1px 2px rgb(0 0 0 / 0.03), 0 8px 20px -4px rgb(4 32 44 / 0.1)` | `.panel` al pasar el puntero |
| `--shadow-boton` | `0 4px 16px rgb(4 32 44 / 0.25)` | `.boton` al pasar el puntero |
| `--shadow-icono` | `0 8px 24px -8px rgb(4 32 44 / 0.5)` | Icono de encabezado |
| `--shadow-carta-elegida` | `0 12px 24px -8px rgb(4 32 44 / 0.35)` | Carta de planeación al interactuar |

### 10.6 Capas y movimiento

| Ficha | Valor | Uso |
|---|---|---|
| `--capa-elevado` | `10` | Números de los pasos del análisis |
| `--capa-encabezado` | `30` | Barra lateral fija |
| `--capa-salto` | `50` | Enlace «Saltar al contenido» al recibir foco |
| `--duration-fast` | `150ms` | Botones y campos |
| `--duration-normal` | `200ms` | Enlaces de la barra lateral |
| `--duration-slow` | `300ms` | Entrada de página y de elementos escalonados |
| `--stagger-delay` | `60ms` | Retardo entre elementos escalonados |
| `--ease-apple` | `cubic-bezier(0.25, 0.1, 0.25, 1)` | Curva general |
| `--ease-spring` | `cubic-bezier(0.34, 1.56, 0.64, 1)` | Entrada de nodos y puntos |

Toda animación (transición entre páginas, aparición al desplazar, trazos que se dibujan, pulso de nodos, conteo de KPI y avance
del recorrido) se desactiva con `prefers-reduced-motion: reduce` y el contenido nunca depende de ella.

### 10.7 Fichas semánticas que consume el kit

Referencian el color de arriba y no lo repiten (se declaran en `:root`).

| Ficha | Valor |
|---|---|
| `--color-bg-page` | `var(--color-fondo)` |
| `--color-bg-surface` | `var(--color-panel)` |
| `--color-bg-hover` | `var(--color-acento-suave)` |
| `--color-bg-muted` | `var(--color-fondo)` |
| `--color-border` | `var(--color-borde)` |
| `--color-border-subtle` | `var(--color-acento-suave)` |
| `--color-text-primary` | `var(--color-texto)` |
| `--color-text-secondary` | `var(--color-evergreen)` |
| `--color-text-muted` | `var(--color-tenue)` |
| `--color-text-placeholder` | `var(--color-tenue)` |
| `--color-text-accent` | `var(--color-tenue)` |
| `--color-focus-ring` | `var(--color-foco)` |

### 10.8 Estados de carga, vacío, error y actualización

| Estado | Qué ve la persona | Qué puede hacer |
|---|---|---|
| Carga inicial | Esqueleto y aviso «Cargando…» | Esperar la respuesta |
| Vacío | Mensaje según la pantalla | Volver a solicitar los datos o escribir un reporte sintético |
| Error de lectura | Mensaje y botón «Reintentar» | Repetir la lectura |
| Actualización | Indicador y contenido previo | Seguir consultando el resultado mientras llegan nuevos datos |
| Error al actualizar | Aviso junto al último resultado | Volver a intentar la acción |
| Ruta inexistente | Dirección solicitada y página 404 | Ir a Resumen, Simulador o Entregables |
| Error del servidor web | Página estática de mantenimiento | Volver a intentar |

### 10.9 Accesibilidad: WCAG 2.2 AA

La [corrida del 6-dic-2026](../specs/001-pulso-fv/checklists/accesibilidad-2026-12-06.md) registra T067 y el alcance verificado.
El contraste se calcula en `backend/tests/test_diseno.py` y se comprueba junto con el maestro.

| Criterio | Verificación |
|---|---|
| 1.1.1, 1.3.1, 1.4.1 | Figuras con nombre y alternativa. Encabezados, tablas y estados con texto, incluido el acierto en la evaluación en lote. |
| 1.4.3, 1.4.11 | Texto de 4.5:1 y controles de 3:1 en los pares calculados de §10.2. |
| 1.4.4, 1.4.10 | Reflujo a 360, 640, 768 y 1440 px. Los 640 px representan el ancho CSS de 1280 px al 200 %. |
| 2.1.1, 2.4.1, 2.4.7, 2.4.11 | Salto al contenido, recorrido con Tab y Shift+Tab y anillo de 3 px en controles del portal y las figuras. |
| 2.2.2, 2.3.3 | Movimiento reducido y controles para detener las demostraciones de las figuras. |
| 2.4.2, 3.1.1 | Título por ruta e idioma `es-MX`. |
| 2.5.8 | Botones y enlaces principales con objetivo de al menos 24 × 24 px. |
| 4.1.3 | Carga y actualización con región de estado. Errores con `role="alert"`. |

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
