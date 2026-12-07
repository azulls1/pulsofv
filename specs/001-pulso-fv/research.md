# Research — Fase 0

Cada decisión resuelve una incógnita del caso o del contexto técnico. Formato: Decisión · Justificación ·
Alternativas.

## R1. Reglas deterministas en lugar de servicios de IA

- **Decisión**: el simulador aplica reglas y léxicos locales (`backend/app/flujo.py`, `lexico.py`) con la
  biblioteca estándar. No llama a ningún servicio de IA, no necesita llaves ni red y produce siempre la misma
  salida para la misma entrada.
- **Justificación**: el documento propone herramientas de mercado pero declara que no incluye
  implementación ni prueba de concepto. El portal solo necesita **mostrar qué haría cada herramienta en cada
  paso**; lo logra con reglas explícitas que se pueden leer, probar y explicar. Además, el portal es público:
  un servicio de pago o con llaves añadiría costo, un secreto más y un riesgo de enviar texto de salud a un
  tercero. Cada paso rotula la herramienta del documento que haría ese trabajo en la propuesta real.
- **Alternativas**: llamar a un modelo de lenguaje (costo, llaves, no determinista, el texto saldría del
  servidor); incluir un modelo local (peso en la imagen y resultados que no se pueden explicar por reglas).

## R2. Esquema propio `pulsofv` en lugar de prefijo en `public`

- **Decisión**: todas las tablas viven en el esquema `pulsofv` (`pulsofv.contenido`, `analisis`,
  `evaluaciones`, `entregables`, `paquetes`); el rol `pulsofv_app` tiene `search_path = pulsofv` y se le
  revoca todo a `public`, `anon` y `authenticated` sobre el esquema.
- **Justificación**: la base es la Supabase compartida de la maestría; un esquema aparte aísla el proyecto sin
  depender de convenciones de nombres, los privilegios por defecto de `public` (que Supabase abre a
  `anon` y `authenticated`) no se heredan y `002_seguridad.sql` recorre solo `pulsofv`. RLS forzado y una
  política única por tabla siguen aplicando.
- **Alternativas**: tablas `PulsoFV_*` en `public` (obligan a revocar privilegios tabla por tabla y mezclan
  proyectos); una base propia (no se justifica para una demostración).

## R3. El texto pegado no se guarda

- **Decisión**: `POST /api/flujo/analizar` calcula y responde; solo inserta en `pulsofv.analisis` un agregado
  anónimo (canal, veredicto, caso válido, grave, posible duplicado, prioridad, huella de 12 caracteres). No se
  guardan el texto, la IP ni datos del visitante; si la inserción falla, el análisis se entrega igual.
- **Justificación**: aunque la interfaz pide casos sintéticos, alguien puede pegar datos reales. Un portal de
  farmacovigilancia que guarda lo que se le pega contradiría la propuesta (minimización desde el diseño,
  datos de salud como sensibles). Antes de analizar, el simulador seudonimiza (paso 2) y la salida solo
  muestra marcadores, nunca los valores originales.
- **Alternativas**: guardar el texto para depurar (riesgo de privacidad); no registrar nada (se pierde el
  contador de usos que muestra *Resumen*).

## R4. El análisis es síncrono; la evaluación en lote y el ZIP van en Celery

- **Decisión**: el análisis de un reporte se calcula dentro de la petición (milisegundos). Celery se reserva
  para `pulsofv.evaluar_muestra` (pasa los 12 casos por el simulador y mide aciertos) y
  `pulsofv.generar_entregable` (arma el ZIP con manifiesto SHA-256).
- **Justificación**: meter una cola en un cálculo de milisegundos solo añadiría latencia y fallos posibles.
  La evaluación en lote y el ZIP sí son trabajos que conviene sacar de la petición, y ejercitan el worker,
  Redis y el volumen compartido como en la referencia de la maestría. El servidor local corre Celery en modo
  inmediato.
- **Alternativas**: cola para todo (complejidad sin beneficio); sin cola (el ZIP bloquearía la API).

## R5. El plazo es un parámetro de demostración

- **Decisión**: el documento dice que los plazos de notificación de los casos graves se cuentan «en días
  naturales desde que la empresa conoce el caso» y que la fecha de recepción es la que cuenta. No fija el
  número de días. El simulador usa `plazo_grave_dias = 15` como **parámetro** (en `PARAMETROS` y en la fila de
  contenido), lo rotula así en la interfaz y no calcula plazo individual para un caso no grave.
- **Justificación**: la regla de «no inventar datos» obliga a distinguir lo que dice el documento (días
  naturales, desde la recepción) de lo que el simulador necesita para mostrar el paso. El valor vigente lo
  confirma el responsable sanitario con el texto de la NOM-220-SSA1-2016; el parámetro se cambia sin tocar el
  código. El estado «por vencer» se activa a 3 días o menos (`dias_por_vencer`).
- **Alternativas**: afirmar un plazo como si fuera la norma (riesgo de error); omitir el paso (el documento
  lo menciona y el enunciado del encargo lo pide).

## R6. Léxicos sin acentos y aplanado que conserva la longitud

- **Decisión**: los patrones de `lexico.py` se escriben en minúsculas y sin acentos. `flujo.aplanar()` baja a
  minúsculas y quita acentos **carácter por carácter** (`unicodedata.normalize("NFD", c)[0]`), de modo que el
  texto aplanado tiene la misma longitud que el original y los índices de un hallazgo señalan el fragmento
  exacto del texto mostrado. El texto se normaliza a NFC antes de todo.
- **Justificación**: cada sugerencia debe citar el texto que la justifica (principio VIII). Quitar acentos con
  una normalización global cambiaría las posiciones; hacerlo por carácter las conserva y deja que «náusea»,
  «Nausea» y «nausea» coincidan.
- **Alternativas**: patrones con clases `[aá]` en cada letra (ilegibles); comparar sobre un texto distinto del
  que se muestra (evidencia que no coincide con lo resaltado).

## R7. Negación y duda como aserciones

- **Decisión**: antes de aceptar un síntoma o un criterio de gravedad, se examina una ventana de hasta 42
  caracteres del mismo enunciado (se corta en puntuación fuerte, «pero», «aunque», «sin embargo»). Si contiene
  una negación («sin», «niega», «ni», «no presentó/tuvo/requirió…»), el hallazgo se descarta y se muestra como
  «negado» o «el texto lo descarta»; si contiene una expresión de duda («posible», «probablemente», «no
  sabemos si»), se acepta marcado «con duda».
- **Justificación**: el documento describe que Text Analytics for health extrae «aserciones (negación,
  duda)». Sin negación, «no requirió hospitalización» marcaría un caso grave y la prioridad sería falsa, el
  error más costoso del simulador. Mostrar también lo descartado evita la desconfianza de que el sistema
  «se comió» información.
- **Alternativas**: ignorar la negación (falsos graves); análisis sintáctico completo (excesivo y no
  determinista de explicar).

## R8. Duplicado por similitud ponderada

- **Decisión**: se compara contra los casos de muestra recibidos antes (`orden` menor) para que un caso no se
  compare consigo mismo ni con posteriores. Atributos y pesos: medicamento 0,25 (Jaccard), reacción 0,25
  (Jaccard), edad 0,15 (igual = 1; ±1 = 0,5), iniciales 0,15, sexo 0,10 y fecha de inicio 0,10 (≤ 2 días = 1;
  ≤ 7 = 0,5). La similitud se calcula solo con los atributos presentes en ambos lados. Es posible duplicado si
  la similitud ≥ 0,75, hay al menos tres atributos comparables y coinciden medicamento y reacción en algo.
- **Justificación**: un duplicado real casi nunca es idéntico (otro canal, otra redacción) pero comparte
  paciente, medicamento y evento; exigir medicamento y reacción evita fusionar a dos personas distintas que
  comparten edad y sexo. Solo decide el especialista si se fusiona.
- **Alternativas**: coincidencia exacta de texto (no detecta C06); incrustaciones (no deterministas y sin
  explicación por atributo).

## R9. Cumplimiento comprobado contra el documento con pypdf

- **Decisión**: `cumplimiento.py` lee el .docx con `zipfile` y `ElementTree` y cuenta las páginas del PDF con `pypdf`.
  La comprobación de formato resuelve las propiedades directas y las heredadas de cada párrafo y fragmento
  del cuerpo. El tamaño de las tablas y el interlineado de las referencias se miden y se reportan en un aviso. Los apartados del documento (`1. Introducción y contexto de
  negocio`, …) están declarados en el propio módulo porque los escribe `../fuente/construir.py`.
- **Justificación**: el enunciado pide 12 contenidos mínimos, extensión de 10 páginas y formato Calibri 12 a
  1,5; comprobarlos contra el archivo entregado permite detectar divergencias entre el portal y el archivo entregado (P.1).
- **Alternativas**: checklist manual (se desactualiza); depender de python-docx en la imagen (peso extra).

## R10. Servidor local sin base ni cola

- **Decisión**: `scripts/servidor_local.py` monta la misma API con las consultas en memoria (contenido de
  `fuente/contenido.json`, catálogo de `db/catalogo_entregables.sql`) y Celery en modo inmediato.
- **Justificación**: el desarrollo y la verificación en esta máquina no tienen Postgres, Redis ni Docker; el
  portal completo, incluida la evaluación en lote y el ZIP, se comprueba igual.
- **Alternativas**: contenedores locales (no hay Docker); mocks parciales (esconden fallos de integración).

## R11. Calendario relativo de los casos de muestra

La fecha base del conjunto sintético es el **6 de diciembre de 2026**. En cada consulta o análisis, el servidor
suma a las recepciones y a las fechas de calendario del texto la diferencia entre hoy y esa fecha base.
Las expresiones como «ayer» o «al día siguiente» conservan su redacción y se interpretan sobre las fechas
reubicadas. Así se preservan la secuencia de los eventos y las coincidencias entre muestras.

`GET /api/casos` entrega el texto y la recepción del día al portal. La API reconoce una muestra por su ID,
canal, texto y, si se incluye, recepción. Puede recibir los datos originales o los publicados ese día y
analiza la versión reubicada. Un reporte editado conserva las fechas que escribió la persona.

C02 se recibe 11 días antes de hoy, por lo que con el plazo de demostración de 15 días siempre quedan
cuatro días. La base de duplicados y el lote usan el mismo desplazamiento. Las pruebas cambian el día de
referencia para cubrir un cruce de año, un año bisiesto y la exactitud del 100 % en el lote.
