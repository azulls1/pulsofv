<div align="center">

# 💊 Pulso FV · Farmacovigilancia asistida por IA

**Una propuesta de farmacovigilancia asistida por inteligencia artificial para un laboratorio farmacéutico mexicano, convertida en un portal interactivo, verificable y con un simulador del flujo de entrada de casos**

![Angular](https://img.shields.io/badge/Angular-22-04202C?logo=angular&logoColor=white) ![Tailwind](https://img.shields.io/badge/Tailwind_CSS-4-304040?logo=tailwindcss&logoColor=white) ![FastAPI](https://img.shields.io/badge/FastAPI-0.141-5B7065?logo=fastapi&logoColor=white) ![Celery](https://img.shields.io/badge/Celery-5.6-04202C?logo=celery&logoColor=white) ![Redis](https://img.shields.io/badge/Redis-7-304040?logo=redis&logoColor=white) ![Supabase](https://img.shields.io/badge/Supabase-Postgres_15-5B7065?logo=supabase&logoColor=white) ![Docker Swarm](https://img.shields.io/badge/Docker_Swarm-Traefik-04202C?logo=docker&logoColor=white)

**[🌐 Portal en vivo](https://pulsofv.iagentek.com.mx)** · **[🎬 Video del recorrido](docs/readme/recorrido.mp4)** · **[🧪 Simulador](https://pulsofv.iagentek.com.mx/simulador)** · **[📦 Entregables](https://pulsofv.iagentek.com.mx/entregables)** · **[🛡️ Cumplimiento](https://pulsofv.iagentek.com.mx/cumplimiento)**

*UNIR México · Maestría en Inteligencia Artificial · Inteligencia Artificial y Computación Cognitiva · Actividad 1 individual*
*Adonai Samael Hernández Mata · Profesora: Adriana Cervantes Castillo · Diciembre de 2026*

<img src="docs/readme/recorrido.gif" alt="Recorrido animado por el portal Pulso FV: resumen, arquitectura con la figura isométrica de la línea de entrada de casos, simulador con un caso grave y sus pasos, tablero de gravedad con sus interruptores y evaluación por lotes de los 12 casos" width="100%">

</div>

## ✨ En una mirada

| Sector | Caso de uso | Documento | Portal | Cumplimiento | Pruebas |
|---|---|---|---|---|---|
| 🏭 Laboratorio farmacéutico mexicano (hipotético) | 💊 Convertir llamadas, correos, formularios y notas de ventas en **casos estructurados, priorizados y trazables** | 📄 **10** páginas · Calibri 12 · interlineado 1,5 · **1** figura · **3** tablas · **21** referencias APA 7 | 🌐 **12** páginas · **2** figuras isométricas · **9** diagramas | ✅ **26/26** comprobaciones | 🧪 **141** pruebas del backend · **20** del recorrido con navegador |

| Rúbrica | Peso | Cómo lo cubre la propuesta |
|---|---|---|
| **C1** · Problema y sector | 10 % | Farmacovigilancia en un laboratorio: contexto regulatorio, cuatro puntos débiles del proceso manual y el lienzo de 7 elementos |
| **C2** · Plausibilidad de la IA | 20 % | La IA estructura y prioriza; la decisión es siempre del especialista, y el valor se mide contra una línea base sin prometer cifras |
| **C3** · Recursos y herramientas | **30 %** | Ocho servicios y productos del mercado (Azure AI Speech, Azure AI Language, Azure OpenAI, MedDRA, Oracle Argus Safety, Azure ML y Power BI), sin desarrollos a medida |
| **C4** · Arquitectura | 20 % | Figura 1 y flujo de seis pasos con etiquetas de quién actúa, muestreo, detección de duplicados y retorno |
| **C5** · Coherencia, formato, conclusiones y referencias | 20 % | 10 páginas, cuerpo Calibri 12 a 1,5, conclusiones y 21 referencias APA 7, todas citadas |

La idea central cabe en una frase: **la IA no decide, estructura y prioriza**. Cada sugerencia muestra el texto que la justifica y
ningún caso se notifica ni se descarta sin la revisión de un especialista de farmacovigilancia.

## 🧭 Contenido

- [Qué es](#-qué-es)
- [Cómo cubre el enunciado de la Actividad 1](#-cómo-cubre-el-enunciado-de-la-actividad-1)
- [Recorrido por el portal](#️-recorrido-por-el-portal)
- [Lo interactivo](#-lo-interactivo)
- [En el celular](#-en-el-celular)
- [Figuras y diagramas](#-figuras-y-diagramas)
- [Arquitectura](#️-arquitectura)
- [Metodología](#-metodología)
- [Diseño](#-diseño)
- [Validación](#-validación)
- [Privacidad y ética](#-privacidad-y-ética)
- [Entregables](#-entregables)
- [Estructura del repositorio](#-estructura-del-repositorio)
- [Reproducir](#️-reproducir)

## 📌 Qué es

### El problema de farmacovigilancia

La **farmacovigilancia** detecta, evalúa, comprende y previene los efectos adversos de los medicamentos una vez que están en el
mercado. Los ensayos clínicos se hacen con miles de pacientes durante un tiempo limitado; muchas reacciones raras, tardías o propias
de poblaciones concretas solo aparecen cuando el medicamento lo usan cientos de miles de personas. Por eso la regulación traslada
al titular del registro sanitario la obligación de vigilar sus productos durante todo su ciclo de vida: en México, la
**NOM-220-SSA1-2016**; en el plano internacional, la guía **ICH E2D(R1)**, que define el informe individual de seguridad (ICSR)
válido con cuatro criterios mínimos: un paciente identificable, un notificador identificable, al menos un medicamento sospechoso y
al menos un evento adverso.

El problema de negocio no es la falta de información, sino su **forma**. Las sospechas llegan como texto y voz sin estructura
(llamadas al centro de atención, correos de médicos y pacientes, formularios web y notas de la fuerza de ventas), y un equipo
pequeño las lee una por una. El proceso manual tiene cuatro puntos débiles:

| Punto débil | Qué pasa |
|---|---|
| **Reconocimiento** | Una sospecha escondida en un correo comercial puede pasar inadvertida |
| **Tiempo** | Los plazos de los casos graves se cuentan en días naturales desde que la empresa conoce el caso, no desde que alguien lo lee |
| **Consistencia** | Dos especialistas pueden codificar el mismo síntoma con términos MedDRA distintos |
| **Costo de oportunidad** | El tiempo de profesionales de la salud se consume en transcribir en lugar de evaluar |

### La propuesta

**Pulso FV** usa servicios de IA que ya existen en el mercado para hacer el trabajo mecánico de esa cadena: transcribir las
llamadas, ocultar los datos personales innecesarios, detectar las comunicaciones que probablemente contienen un evento adverso,
extraer medicamento, síntomas, dosis y fechas, proponer un borrador de caso con su codificación MedDRA sugerida y ordenar la
bandeja por gravedad y por plazo. El valor está en entregar al especialista un caso estructurado, completo y priorizado, sin perder
ninguna sospecha en el camino. Los beneficios son **esperados**: se comprobarán en un piloto frente a la línea base, no se
presentan como resultados.

El documento entregado (10 páginas como máximo, Calibri 12, interlineado 1,5) describe la propuesta a nivel de negocio y de
arquitectura, sin implementación, prueba de concepto, análisis financiero ni planificación detallada. Este portal lo presenta
sección por sección, lo comprueba contra el enunciado y deja **recorrer el flujo** con reportes sintéticos.

Este repositorio mantiene **dos capas que nunca se mezclan**:

| Capa | Qué es | Fuente |
|---|---|---|
| **A. La propuesta académica** | Resumen ejecutivo, introducción, problema y lienzo, herramientas, arquitectura, regulación y ética, plan, conclusiones y referencias | `fuente/contenido.py`, el mismo archivo que genera el .docx y el .pdf entregados |
| **B. El portal** | La aplicación que lo presenta, lo verifica y le agrega un simulador | Este repositorio |

> [!NOTE]
> **Una sola fuente de verdad.** El portal no reescribe el texto del documento: lo recibe de la base de datos, que se carga con
> `scripts/generar_semilla.py` desde `fuente/contenido.py`. La página de cumplimiento busca ese mismo texto dentro del .docx
> entregado (requisito P.1), así que **el portal no puede decir algo distinto del documento**.

> [!IMPORTANT]
> **El simulador es determinista y local, con casos sintéticos, y no sustituye un sistema validado.** Aplica reglas y léxicos de
> demostración (`backend/app/flujo.py`, `backend/app/lexico.py`), sin servicios de IA, red, llaves ni azar. Ilustra qué haría la
> herramienta de mercado de cada paso; **no es una prueba de concepto del documento**, que declara que no incluye implementación, ni el
> desempeño de un sistema real. Un sistema de farmacovigilancia debe validarse como sistema computarizado regulado (GAMP 5).

> [!IMPORTANT]
> **El plazo de 15 días es un parámetro de demostración.** El documento solo dice que los plazos de los casos graves se cuentan en
> días naturales desde que la empresa conoce el caso. El simulador usa **15 días naturales** (`plazo_grave_dias`) y se rotula así en
> la interfaz; **el valor vigente debe confirmarlo el responsable sanitario con el texto de la NOM-220-SSA1-2016**.

## ✅ Cómo cubre el enunciado de la Actividad 1

La actividad pide elegir un sector y un caso de uso concreto que se beneficie de la IA, explicar el problema y el valor, describirlo
como **lienzo de 7 elementos** y diseñar la solución **a nivel descriptivo con herramientas de mercado**. Quedan fuera el análisis
financiero y la planificación detallada de tareas y personas. Cada requisito se **comprueba en el servidor** contra el .docx y el .pdf
entregados (nada se marca a mano): [ver cumplimiento en vivo](https://pulsofv.iagentek.com.mx/cumplimiento).

### Los 12 contenidos mínimos

| # | Contenido mínimo del enunciado | Dónde está en el documento | Portal |
|---|---|---|---|
| M.1 | Nombre y apellidos | Portada | [/resumen](https://pulsofv.iagentek.com.mx/resumen) |
| M.2 | Fecha de realización | Portada | [/resumen](https://pulsofv.iagentek.com.mx/resumen) |
| M.3 | Título descriptivo del caso de uso | Portada | [/resumen](https://pulsofv.iagentek.com.mx/resumen) |
| M.4 | Introducción al contexto de negocio | 1. Introducción y contexto de negocio | [/propuesta](https://pulsofv.iagentek.com.mx/propuesta) |
| M.5 | Descripción del problema de negocio (lienzo) | 2. Problema de negocio y lienzo del caso de uso | [/lienzo](https://pulsofv.iagentek.com.mx/lienzo) |
| M.6 | Servicios, productos y herramientas de IA | 3. Servicios y herramientas de IA propuestos | [/herramientas](https://pulsofv.iagentek.com.mx/herramientas) |
| M.7 | Diseño esquemático de alto nivel (con figura) | 4. Arquitectura de alto nivel | [/arquitectura](https://pulsofv.iagentek.com.mx/arquitectura) |
| M.8 | Consideraciones regulatorias y éticas | 5. Consideraciones regulatorias y éticas | [/regulacion](https://pulsofv.iagentek.com.mx/regulacion) |
| M.9 | Planificación a alto nivel y mejoras futuras | 6. Planificación a alto nivel y mejoras futuras | [/plan](https://pulsofv.iagentek.com.mx/plan) |
| M.10 | Principales conclusiones | 7. Conclusiones | [/plan](https://pulsofv.iagentek.com.mx/plan) |
| M.11 | Referencias y bibliografía | Referencias | [/referencias](https://pulsofv.iagentek.com.mx/referencias) |
| M.12 | Resumen ejecutivo | Resumen ejecutivo | [/propuesta](https://pulsofv.iagentek.com.mx/propuesta) |

### El lienzo de 7 elementos

La Tabla 1 del documento y el diagrama [`lienzo-propuesta`](docs/figuras/diagramas/lienzo-propuesta.png) llenan los siete elementos
que pide el enunciado, con la propuesta de valor de la IA al centro. La comprobación C1.1 verifica que los siete aparezcan, tal cual,
en el .docx.

| Elemento | En Pulso FV |
|---|---|
| **Socios y proveedores** | Microsoft Azure, proveedor de la base de seguridad (Oracle Argus Safety o equivalente), MSSO de MedDRA, centro de contacto, Calidad, TI, Jurídico y Privacidad; COFEPRIS como autoridad receptora |
| **Actividades principales** | Ingestar y transcribir, ocultar datos personales, clasificar, extraer entidades clínicas, proponer el borrador y su codificación, priorizar, revisar y decidir, medir y recalibrar |
| **Recursos y herramientas de IA** | Azure AI Speech, Azure AI Language (PII, clasificación personalizada, Text Analytics for health), Azure OpenAI con salida estructurada, Azure Machine Learning, histórico de casos y especialistas |
| **Propuesta de valor añadido por la IA** | Ninguna sospecha se queda sin leer; cada caso llega estructurado, con evidencia resaltada, codificación sugerida y prioridad por gravedad y plazo; la decisión humana queda auditable |
| **Clientes y usuarios** | Especialistas y responsable sanitario de farmacovigilancia, Calidad y Asuntos Regulatorios; pacientes, médicos y farmacéuticos que notifican; la autoridad sanitaria |
| **Canales de implementación** | Bandeja integrada en la base de seguridad, conectores con correo, centro de contacto, formulario web y aplicación de la fuerza de ventas, tablero en Power BI |
| **Experiencia del cliente** | Acuse inmediato y solicitud de seguimiento precisa a quien notifica; casos prellenados con evidencia que el especialista acepta, corrige o rechaza |

### Las herramientas del mercado y el paso donde actúa la IA

El criterio de mayor peso (C3, 30 %) pide herramientas de mercado y no desarrollos a medida. Las **ocho** de la Tabla 2 son servicios o
productos comerciales. La tabla del portal conserva la técnica o función y el motivo de elección de cada servicio.
El documento nombra a AWS y Google Cloud como alternativas.

| Herramienta (Tabla 2) | Uso | Paso del flujo donde actúa |
|---|---|---|
| **Azure AI Speech** | Voz a texto con marcas de tiempo | 2 · Privacidad (transcribe las llamadas antes de ocultar datos) |
| **Azure AI Language: PII** | Detecta y oculta identificadores innecesarios | 2 · Privacidad |
| **Azure AI Language: clasificación personalizada** | Propone «posible evento» o «sin evento» con umbral ajustable | 3 · Triaje |
| **Text Analytics for health** | Extrae medicamentos, dosis, síntomas y fechas con negación y duda; admite español | 4.1 · Entidades |
| **Azure OpenAI (salida estructurada)** | Arma el borrador con los cuatro criterios y la gravedad sugerida, con el texto fuente de cada campo | 4.2 · Criterios mínimos y 4.3 · Gravedad |
| **Diccionario MedDRA (licencia MSSO)** | Valida los términos sugeridos: el modelo propone, el diccionario decide | 4.1 a 4.3 (codificación) |
| **Base de seguridad (Oracle Argus Safety o equivalente)** | Aloja el caso y el flujo de revisión; genera informes E2B(R3) | 4.4 · Duplicado y 5 · Revisión humana |
| **Azure Machine Learning y Power BI** | Versionan y monitorean modelos; tablero de volumen, plazos y precisión | 6 · Mejora continua |

### El diagrama de flujo y los pasos donde actúa la IA

El documento describe la arquitectura en **cuatro capas** (canales, procesamiento con IA, decisión humana y gobierno) y un flujo de
**seis pasos**; el portal lo desglosa en **diez pasos numerados** (1, 2, 3, 4.1 a 4.5, 5 y 6). El diagrama
[`flujo-entrada-casos`](docs/figuras/diagramas/flujo-entrada-casos.png) separa quién actúa en cada uno:

| Quién | Pasos | Qué hace |
|---|---|---|
| 🤖 **La IA propone** | 2 · Privacidad, 3 · Triaje, 4.1 · Entidades, 4.2 · Criterios mínimos y 4.3 · Gravedad | Oculta datos personales, clasifica, extrae, revisa los cuatro criterios y sugiere la gravedad |
| ⚙️ **El sistema aplica reglas y compara** | 1 · Recepción, 4.4 · Duplicado, 4.5 · Plazo y 6 · Mejora continua | Registra la recepción (día cero del plazo), compara con la base, cuenta los días naturales y alimenta los indicadores |
| 🧑‍⚕️ **Solo la persona decide** | 5 · Revisión humana | El especialista acepta, corrige o rechaza; la decisión del simulador siempre queda `pendiente` |

Un mensaje sin evento **no se borra**: pasa al muestreo humano de descartes.

### La regulación aplicable

El apartado 5 del documento distingue las obligaciones en México, los marcos voluntarios o de referencia y
la aplicación condicionada del reglamento europeo. La matriz complementaria ilustra una selección de fuentes.

| Norma o guía | Qué aporta al diseño | ¿Obliga? |
|---|---|---|
| **NOM-220-SSA1-2016 y modificación de 2020** | El titular y su responsable sanitario evalúan y notifican los casos. | Sí, en México |
| **Ley General de Salud** | Fundamenta la farmacovigilancia tras el registro sanitario y exige un responsable en los establecimientos que procesan medicamentos. | Sí, en México |
| **LFPDPPP (2025)** | Protege los datos de salud como sensibles. El documento explica la excepción de consentimiento para recibir y notificar por obligación jurídica. | Sí, en México |
| **ICH E2D(R1)** | Los cuatro criterios mínimos del caso válido | Guía internacional |
| **GAMP 5** | Validación como sistema computarizado con enfoque de riesgo e integridad de datos | Estándar de la industria |
| **NIST AI RMF 1.0** | Gestión de riesgos de la IA | Marco voluntario |
| **OMS · Ética y gobernanza de la IA para la salud** | Pautas éticas para la IA en salud | Guía |
| **CIOMS XIV** | Riesgo, explicabilidad y gobierno de la IA en farmacovigilancia | Guía |
| **Reglamento (UE) 2024/1689** | Transparencia y supervisión humana | Solo si se opera en Europa |

<details>
<summary><b>Los seis riesgos y su control (Tabla 3)</b></summary>

| Riesgo | Control |
|---|---|
| Un caso real se clasifica como «sin evento» y nunca se revisa | Umbral orientado a sensibilidad; muestreo humano periódico de los descartes; ningún mensaje se borra |
| El modelo de lenguaje inventa un dato que no está en el texto | Cada campo cita su fragmento fuente; los campos sin evidencia quedan vacíos; codificación validada contra MedDRA |
| Sesgos por regionalismos, lenguaje coloquial o poblaciones poco representadas | Evaluación desagregada por canal, región y tipo de notificador; ampliación del conjunto de entrenamiento |
| Instrucciones maliciosas escondidas en un correo (inyección de instrucciones) | El texto recibido se trata como dato, nunca como orden; el modelo no tiene acceso a acciones externas |
| Exposición o uso secundario de datos de salud | Seudonimización, cifrado, mínimo privilegio, región contratada y prohibición contractual de entrenamiento |
| Confianza excesiva del revisor en la sugerencia | La evidencia se muestra junto a la sugerencia; indicadores de aceptación sin cambios; auditorías de calidad |

</details>

### El límite de 10 páginas y el formato

| Requisito | Comprobación | Estado |
|---|---|---|
| **Extensión máxima de 10 páginas** | C5.1 lee las páginas del PDF exportado por Word; el validador independiente lee el límite del propio enunciado | ✅ 10 páginas |
| **Calibri 12, interlineado 1,5** | C5.2 mide la fuente, el tamaño y el interlineado efectivos de los párrafos del cuerpo del .docx | ✅ Cuerpo conforme. Aviso por tablas a 10,5 pt y referencias a interlineado sencillo. |
| **Sin análisis financiero** | C5.4 busca cifras monetarias en el documento | ✅ |
| **Referencias APA 7, cada una citada** | C5.3 coteja las 21 referencias con el .docx y busca la cita de cada una en el texto | ✅ |

La **validación independiente** (`../fuente/validar_entregables.py`) no importa el contenido: lee el enunciado oficial, el .docx y el
.pdf y comprueba cada mínimo, el lienzo, las herramientas, la figura, las citas APA y el formato. Resultado del 6-dic-2026: **48 OK, 1
aviso y 0 fallas**; el aviso es informativo, porque las tablas usan 10,5 pt e interlineado sencillo y el cuerpo, Calibri 12 a 1,5.

<details>
<summary><b>Las 26 comprobaciones del servidor</b></summary>

| Grupo | Ids | Qué comprueba |
|---|---|---|
| **Contenidos mínimos** | M.1 a M.12 | Los 12 contenidos mínimos del enunciado, buscados en el .docx (los apartados con su título exacto, la figura incluida) |
| **C1 · Problema y sector** | C1.1, C1.2 | Lienzo con los 7 elementos del enunciado; sector y problema explícitos |
| **C2 · Plausibilidad de la IA** | C2.1, C2.2 | La decisión sigue siendo humana; el valor se mide contra una línea base sin prometer cifras |
| **C3 · Recursos y herramientas** | C3.1, C3.2, C3.3 | Ocho servicios de mercado en el documento; productos y no desarrollos a medida; alternativas AWS y Google Cloud |
| **C4 · Arquitectura** | C4.1, C4.2 | Figura de arquitectura con su pie; flujo descrito en seis pasos |
| **C5 · Formato y referencias** | C5.1 a C5.4 | Máximo de 10 páginas; Calibri 12 a 1,5; referencias APA citadas; sin análisis financiero |
| **Portal** | P.1 | El resumen, la introducción, el problema y las conclusiones del portal aparecen tal cual en el .docx |

</details>

## 🗺️ Recorrido por el portal

<table>
<tr>
<td width="50%"><img src="docs/readme/01-resumen.png" alt="Resumen"><br><sub><b>Resumen</b> · Presentación de Pulso FV, cifras clave y la rúbrica con el lugar de cada criterio</sub></td>
<td width="50%"><img src="docs/readme/02-propuesta.png" alt="Introducción y problema"><br><sub><b>Introducción y problema</b> · Contexto del laboratorio, problema de negocio y propuesta de valor de la farmacovigilancia asistida por IA</sub></td>
</tr>
<tr>
<td><img src="docs/readme/03-lienzo.png" alt="Lienzo del caso de uso"><br><sub><b>Lienzo del caso de uso</b> · Socios, actividades, recursos, propuesta de valor, clientes, canales y experiencia en un solo lienzo</sub></td>
<td><img src="docs/readme/04-herramientas.png" alt="Herramientas del mercado"><br><sub><b>Herramientas del mercado</b> · Tabla 2: servicios y productos, su técnica o función y el motivo de elección</sub></td>
</tr>
<tr>
<td><img src="docs/readme/05-arquitectura.png" alt="Arquitectura"><br><sub><b>Arquitectura</b> · Figura 1: actores, muestreo humano, comprobación de duplicados y retorno de las métricas</sub></td>
<td><img src="docs/readme/06-arquitectura-linea.png" alt="Arquitectura, la línea de entrada de casos"><br><sub><b>Arquitectura · la línea de entrada de casos</b> · Figura isométrica interactiva: nueve estaciones, una por paso del flujo, con lo que propone la IA y lo que decide una persona</sub></td>
</tr>
<tr>
<td><img src="docs/readme/07-simulador-grave.png" alt="Simulador, caso grave (C02)"><br><sub><b>Simulador · caso grave (C02)</b> · Angioedema con hospitalización: triage, caso válido, gravedad, plazo y revisión humana obligatoria</sub></td>
<td><img src="docs/readme/08-simulador-pasos.png" alt="Simulador, pasos del flujo (C02)"><br><sub><b>Simulador · pasos del flujo (C02)</b> · Los pasos del flujo con su evidencia, la herramienta de mercado de cada uno y el resumen para el especialista</sub></td>
</tr>
<tr>
<td><img src="docs/readme/09-simulador-sin-evento.png" alt="Simulador, sin evento (C03)"><br><sub><b>Simulador · sin evento (C03)</b> · Una consulta de precio no es un caso: no se borra, pasa al muestreo humano de descartes</sub></td>
<td><img src="docs/readme/10-simulador-incompleto.png" alt="Simulador, caso incompleto (C04)"><br><sub><b>Simulador · caso incompleto (C04)</b> · Falta un criterio mínimo: el caso exige seguimiento y el simulador redacta qué pedir</sub></td>
</tr>
<tr>
<td><img src="docs/readme/11-simulador-duplicado.png" alt="Simulador, posible duplicado (C06)"><br><sub><b>Simulador · posible duplicado (C06)</b> · El mismo sarpullido reportado de nuevo: se marca como posible duplicado de C01 y decide el especialista</sub></td>
<td><img src="docs/readme/12-simulador-instruccion.png" alt="Simulador, instrucción escondida (C09)"><br><sub><b>Simulador · instrucción escondida (C09)</b> · Un correo con una orden incrustada: se trata como dato y no cambia el resultado</sub></td>
</tr>
<tr>
<td><img src="docs/readme/13-simulador-gravedad.png" alt="Simulador, gravedad y plazo"><br><sub><b>Simulador · gravedad y plazo</b> · Figura isométrica interactiva: seis criterios, negación, aguja de prioridad y reloj del plazo</sub></td>
<td><img src="docs/readme/14-simulador-lote.png" alt="Simulador, evaluación por lotes"><br><sub><b>Simulador · evaluación por lotes</b> · Los 12 casos de muestra evaluados por un worker: sensibilidad, especificidad y exactitud por campo</sub></td>
</tr>
<tr>
<td><img src="docs/readme/15-regulacion.png" alt="Regulación y ética"><br><sub><b>Regulación y ética</b> · Normas y guías que cita el documento, consideraciones éticas y la Tabla 3 de riesgos y controles</sub></td>
<td><img src="docs/readme/16-plan.png" alt="Plan y conclusiones"><br><sub><b>Plan y conclusiones</b> · Implantación por etapas, indicadores contra la línea base, mejoras futuras y conclusiones</sub></td>
</tr>
<tr>
<td><img src="docs/readme/17-referencias.png" alt="Referencias"><br><sub><b>Referencias</b> · 21 fuentes citadas en el documento</sub></td>
<td><img src="docs/readme/18-cumplimiento.png" alt="Cumplimiento"><br><sub><b>Cumplimiento</b> · Cumplimiento del enunciado y de la rúbrica, criterio por criterio</sub></td>
</tr>
<tr>
<td><img src="docs/readme/19-metodologia.png" alt="Metodología"><br><sub><b>Metodología</b> · Spec Kit (cómo y con qué evidencia) y BMad (qué y por qué): dos capas que no se mezclan</sub></td>
<td><img src="docs/readme/20-entregables.png" alt="Entregables"><br><sub><b>Entregables</b> · Paquete para la profesora, descargas por separado, figuras y catálogo completo</sub></td>
</tr>
</table>

<details>
<summary><b>🎬 Video completo del recorrido (MP4, 76 s)</b></summary>

[docs/readme/recorrido.mp4](docs/readme/recorrido.mp4): resumen, arquitectura, simulador con un caso grave y sus pasos, el tablero de
gravedad con sus interruptores y la evaluación por lotes. El [GIF de portada](docs/readme/recorrido.gif) es la misma toma, a 800 px y 6
cuadros por segundo.

</details>

## 🎮 Lo interactivo

| Qué | Dónde | Cómo funciona |
|---|---|---|
| **Simulador del flujo** | [/simulador](https://pulsofv.iagentek.com.mx/simulador) | Eliges uno de los 12 casos de muestra o pegas un texto **sintético** y eliges el canal; ves los diez pasos con su evidencia, la herramienta de mercado de cada uno y el resumen para el especialista |
| **Evidencia sobre el texto** | Simulador | «Ver evidencia» resalta, sobre el texto ya seudonimizado, el fragmento que justifica cada campo extraído |
| **Seudonimización** | Simulador, paso 2 | Sustituye correo, URL, CURP, teléfono, dirección, fecha de nacimiento y nombres por marcadores; conserva solo iniciales, edad y sexo, y distingue la autonotificación del reporte de un tercero |
| **Triage** | Simulador, paso 3 | Posible evento (puntaje de 0,70 o más), duda (de 0,40) o sin evento; con duda el mensaje va a la bandeja y un mensaje sin evento pasa al muestreo de descartes |
| **Gravedad con negación** | Simulador, paso 4.3 | Seis criterios (muerte, amenaza para la vida, hospitalización, discapacidad, anomalía congénita y evento médicamente importante); lo negado («no la internaron») se descarta y se muestra |
| **Posible duplicado** | Simulador, paso 4.4 | Similitud ponderada contra los casos recibidos antes (umbral 0,75) |
| **Plazo** | Simulador, paso 4.5 | Fecha límite, días transcurridos y restantes, con tres estados: en plazo, por vencer (tres días o menos) y vencido |
| **Revisión humana obligatoria** | Simulador, paso 5 | Prioridad (urgente, alta, media o normal), ruta y puntos a confirmar; la decisión **siempre queda pendiente** |
| **Figura «La línea de entrada de casos»** | [/arquitectura](https://pulsofv.iagentek.com.mx/arquitectura) | Figura isométrica con nueve estaciones, una por paso del flujo; se maneja con botones, teclado o arrastrando |
| **Figura «Tablero de gravedad y plazo»** | [/simulador](https://pulsofv.iagentek.com.mx/simulador) | Seis criterios con interruptores, la negación, la aguja de prioridad y el reloj del plazo |
| **Evaluación por lotes** | Simulador | Un worker de Celery pasa los 12 casos por el simulador y mide sensibilidad y especificidad del triage, criterios mínimos, gravedad, duplicados y exactitud por campo contra la etiqueta de cada caso |
| **Cumplimiento** | [/cumplimiento](https://pulsofv.iagentek.com.mx/cumplimiento) | Las 26 comprobaciones contra el .docx y el .pdf, cada una con su evidencia y un enlace a la página |
| **Paquete de entrega** | [/entregables](https://pulsofv.iagentek.com.mx/entregables) | Un worker genera el ZIP con el documento, su LEEME y un manifiesto SHA-256; el catálogo muestra la huella de cada archivo |

El simulador es **determinista y local**: con la misma entrada, la misma fecha de recepción y el mismo día, devuelve el mismo resultado
y la misma huella. Los términos de reacción en inglés son una codificación **sugerida de ejemplo**: la validaría el diccionario MedDRA con
licencia, que el portal no incluye.

<details>
<summary><b>Los 12 casos sintéticos de muestra</b></summary>

Están en `fuente/casos_muestra.py`, sirven también de «base de seguridad» para detectar duplicados y se descargan en CSV desde
[/entregables](https://pulsofv.iagentek.com.mx/entregables).

| Caso | Qué muestra |
|---|---|
| C01 | Sarpullido después de un antibiótico (llamada de la paciente) |
| C02 | Angioedema con hospitalización (correo de un médico) |
| C03 | Consulta de disponibilidad y precio (no es un caso) |
| C04 | Náusea y dolor de cabeza sin datos del paciente (formulario web) |
| C05 | Palpitaciones comentadas en una visita (nota del representante médico) |
| C06 | El mismo sarpullido, reportado de nuevo por correo (posible duplicado de C01) |
| C07 | Fallecimiento posiblemente relacionado (llamada de una hija) |
| C08 | Dolor abdominal leve, con negaciones explícitas (no es grave) |
| C09 | Correo con una instrucción escondida (inyección de instrucciones) |
| C10 | Muchos datos personales y vómito (formulario web) |
| C11 | Ronchas en una niña sin saber la causa (falta el medicamento) |
| C12 | Anafilaxia después de una inyección (llamada, amenaza para la vida) |

</details>

> [!IMPORTANT]
> El simulador y la evaluación por lotes son una **demostración del diseño**: ilustran qué haría cada herramienta del documento, pero **no
> sustituyen al documento ni a un sistema validado**. La evaluación mide al propio simulador contra la etiqueta que se escribió a mano en
> cada caso sintético; no es el desempeño de un sistema real ni un resultado del piloto.

Todas las animaciones (transiciones entre páginas, figuras, aparición al desplazarse) **se desactivan si el sistema pide reducir el
movimiento**, y las figuras traen un control para detenerlas.

## 📱 En el celular

<p align="center">
<img src="docs/readme/movil-resumen.png" alt="Portada de Pulso FV en pantalla de 390 píxeles, con el menú plegado" width="30%">&nbsp;
<img src="docs/readme/movil-simulador.png" alt="Resultado del caso C02 en el simulador, apilado en una sola columna" width="30%">&nbsp;
<img src="docs/readme/movil-arquitectura.png" alt="Figura isométrica de la línea de entrada de casos y sus controles dentro de 390 píxeles" width="30%">
</p>

## 🧩 Figuras y diagramas

**Dos figuras isométricas interactivas** (en el portal se manejan paso a paso; el código vive en [`docs/figuras/`](docs/figuras/)):

<table>
<tr>
<td width="50%"><img src="docs/figuras/anatomia-flujo/anatomia-flujo.png" alt="La línea de entrada de casos"><br><sub><b>La línea de entrada de casos</b> · nueve estaciones, una por paso del flujo, con lo que propone la IA y lo que decide una persona</sub></td>
<td width="50%"><img src="docs/figuras/anatomia-gravedad/anatomia-gravedad.png" alt="Tablero de gravedad y plazo"><br><sub><b>Tablero de gravedad y plazo</b> · seis criterios, negación, aguja de prioridad y reloj del plazo</sub></td>
</tr>
</table>

**Nueve diagramas** (SVG, PNG y HTML en [`docs/figuras/diagramas/`](docs/figuras/diagramas/)):

<table>
<tr>
<td width="50%"><img src="docs/figuras/diagramas/flujo-entrada-casos.png" alt="Flujo de entrada de casos: de la comunicación al especialista"><br><sub><b>Flujo de entrada de casos: de la comunicación al especialista</b> · Los diez pasos del flujo de entrada: la IA propone en los pasos 2 a 4.3, el sistema aplica reglas y compara con la base en los pasos 1, 4.4, 4.5 y 6, y solo la persona decide en el paso 5. Un mensaje sin evento no se borra.</sub></td>
<td width="50%"><img src="docs/figuras/diagramas/carriles-ia-humano.png" alt="Quién hace qué: carriles de la IA, el sistema y el especialista"><br><sub><b>Quién hace qué: carriles de la IA, el sistema y el especialista</b> · La IA trabaja en un solo carril y siempre propone; el sistema recibe, compara y cuenta plazos; la decisión, incluida la revisión de lo que se descarta, es del especialista de farmacovigilancia.</sub></td>
</tr>
<tr>
<td><img src="docs/figuras/diagramas/arquitectura-portal.png" alt="Arquitectura del portal: de Traefik a Supabase en Docker Swarm"><br><sub><b>Arquitectura del portal: de Traefik a Supabase en Docker Swarm</b> · Traefik reparte el tráfico entre la web (nginx con Angular) y la API (FastAPI); la API simula el flujo en la misma petición y encola los trabajos largos en Redis para el worker de Celery. Todo se guarda en el esquema pulsofv de Supabase, con RLS.</sub></td>
<td><img src="docs/figuras/diagramas/secuencia-flujo-lote.png" alt="Secuencia: análisis de un caso y evaluación por lotes"><br><sub><b>Secuencia: análisis de un caso y evaluación por lotes</b> · Arriba, el análisis de un caso se resuelve dentro de la petición y solo guarda un agregado anónimo. Abajo, la evaluación por lotes responde 202, pasa por Redis a un worker de Celery y el navegador consulta el resultado hasta que está completo.</sub></td>
</tr>
<tr>
<td><img src="docs/figuras/diagramas/modelo-datos.png" alt="Modelo de datos del esquema pulsofv"><br><sub><b>Modelo de datos del esquema pulsofv</b> · Cinco tablas en el esquema pulsofv de Supabase. Las relaciones son lógicas: la evaluación lee los casos de la fila de contenido, el paquete copia archivos del catálogo y el análisis solo guarda un agregado anónimo.</sub></td>
<td><img src="docs/figuras/diagramas/lienzo-propuesta.png" alt="Lienzo del caso de uso: los siete elementos de Pulso FV"><br><sub><b>Lienzo del caso de uso: los siete elementos de Pulso FV</b> · Los siete elementos del lienzo, con la propuesta de valor de la IA al centro: estructurar y priorizar para que el especialista decida con evidencia, sin que ninguna sospecha se quede sin leer.</sub></td>
</tr>
<tr>
<td><img src="docs/figuras/diagramas/matriz-regulacion.png" alt="Matriz de regulación aplicable a Pulso FV"><br><sub><b>Matriz de regulación aplicable a Pulso FV</b> · Selección de fuentes y su función en el diseño. El apartado 5 del documento actualizado explica el alcance de las obligaciones y los marcos voluntarios.</sub></td>
<td><img src="docs/figuras/diagramas/linea-tiempo-plazo.png" alt="Línea de tiempo de un caso grave: de la recepción a la notificación"><br><sub><b>Línea de tiempo de un caso grave: de la recepción a la notificación</b> · El plazo de un caso grave se cuenta en días naturales desde la recepción. En el simulador son 15, con tres estados: en plazo, por vencer (restan tres días o menos) y vencido; el valor vigente lo confirma el responsable sanitario.</sub></td>
</tr>
<tr>
<td><img src="docs/figuras/diagramas/arbol-gravedad.png" alt="Árbol de decisión de la gravedad: seis criterios y la negación"><br><sub><b>Árbol de decisión de la gravedad: seis criterios y la negación</b> · Un caso es grave si se cumple alguno de los seis criterios regulatorios, siempre que el texto no lo niegue. Muerte y amenaza para la vida elevan la prioridad a urgente; si ninguno se cumple, el caso no tiene plazo individual acelerado en el simulador.</sub></td>
<td></td>
</tr>
</table>

**La Figura 1 del documento** (la entregada en el .docx y el .pdf):

<img src="docs/figuras/arquitectura.png" alt="Figura 1. Flujo de Pulso FV con el actor de cada paso, muestreo humano, comprobación de duplicados y retorno de las métricas." width="100%">

## 🏗️ Arquitectura

<img src="docs/figuras/diagramas/arquitectura-portal.png" alt="Arquitectura del portal Pulso FV en Docker Swarm: Traefik, web con nginx y Angular, API FastAPI, worker de Celery, Redis y PostgreSQL de Supabase" width="100%">

| Capa | Tecnología |
|---|---|
| **Frontend** | Angular 22 (standalone, signals, `httpResource`, View Transitions) · Tailwind CSS 4 · Forest Design System · nginx sin privilegios |
| **API** | Python 3.11 · FastAPI 0.141 · psycopg 3 con pool · simulador determinista (`backend/app/flujo.py` y `lexico.py`, solo biblioteca estándar) y cumplimiento que lee el .docx y el .pdf (pypdf) |
| **Trabajos** | Celery 5.6 con Redis 7 (AOF activo y política `noeviction`): `pulsofv.evaluar_muestra` y `pulsofv.generar_entregable` (ZIP con manifiesto SHA-256); confirmación tardía y reencolado si se pierde el proceso |
| **Datos** | Supabase (PostgreSQL 15): esquema propio `pulsofv` con cinco tablas, seguridad por filas forzada y el rol `pulsofv_app` |
| **Despliegue** | Docker Swarm de un nodo con cuatro servicios (`web`, `api`, `worker`, `redis`), Traefik v3 con TLS, límites de memoria por servicio e imágenes etiquetadas con el commit |

**Seguridad:** `PUBLIC`, `anon`, `authenticated` y `service_role` sin privilegios sobre el esquema; las escrituras exigen la cabecera
`X-Requested-With: portal-pulsofv`; CORS acotado; sin documentación interactiva de la API; política de contenido (CSP), HSTS y
protección contra incrustación; límites de peticiones por IP y de tamaño del cuerpo en Traefik; contenedores sin root; credenciales como
secreto de Swarm. Los datos del servidor no viven en este repositorio.

<details>
<summary><b>API (<code>/api</code>)</b></summary>

| Método | Ruta | Respuesta |
|---|---|---|
| GET | `/health` | estado de la base de datos y de Redis |
| GET | `/contenido` | contenido completo del documento |
| GET | `/resumen` | cifras y mapa de la rúbrica |
| GET | `/cumplimiento` | las 26 comprobaciones contra el contenido y el .docx/.pdf |
| GET | `/casos` | los 12 casos de muestra, sin las etiquetas |
| POST | `/flujo/analizar` | los diez pasos de un caso, con su evidencia (no se guarda el texto) |
| POST | `/evaluacion` | encola la evaluación por lotes (202) |
| GET | `/evaluacion/ultima` · `/evaluacion/{id}` | última evaluación y estado y resultado de una |
| GET | `/entregables` | catálogo con tamaño y SHA-256 |
| GET | `/entregables/archivo` | descarga o vista de un archivo del catálogo |
| POST | `/entregables/generar` | encola el ZIP de entrega (202) |
| GET | `/entregables/paquete/{id}` · `/descargar` | estado y descarga del ZIP |

El contrato completo está en [`specs/001-pulso-fv/contracts/api.md`](specs/001-pulso-fv/contracts/api.md).

</details>

## 🧪 Metodología

El portal se construyó con **desarrollo guiado por especificaciones** y planeación ágil, con las dos herramientas fijadas por versión:

| Herramienta | Versión | Responde | Dónde queda |
|---|---|---|---|
| **Spec Kit** | **1.2.2** | *Cómo* se construye y con qué evidencia | [`.specify/memory/constitution.md`](.specify/memory/constitution.md) · [`specs/001-pulso-fv/`](specs/001-pulso-fv/) |
| **BMad Method** (módulo `bmm`) | **6.12.4** | *Qué* se construye y *por qué* | [`_bmad-output/`](_bmad-output/) |

- **La constitución** ([`.specify/memory/constitution.md`](.specify/memory/constitution.md)) fija ocho principios: fuente única;
  reglas deterministas y locales, sin servicios de pago ni llaves; seguridad por defecto y privacidad por diseño; accesibilidad y Forest
  DS; despliegue reproducible; español en todo; simplicidad; y el propio del dominio, **la IA no decide: revisión humana obligatoria**.
- **Spec Kit:** [`specs/001-pulso-fv/`](specs/001-pulso-fv/) trae la especificación (6 historias de usuario, 30 requisitos funcionales y
  10 criterios de éxito), el plan, la investigación, el modelo de datos, el contrato de la API, el *quickstart*, las listas de
  verificación y **74 tareas, 73 cerradas** (queda abierta la T074, que exige el entorno real; ver la nota de Validación).
- **BMad:** brief de producto, PRD, arquitectura, épicas y estado del sprint en [`_bmad-output/`](_bmad-output/).

| Épica | Alcance | Estado |
|---|---|---|
| 1 | Plataforma y datos | ✅ |
| 2 | Simulador del flujo | ✅ |
| 3 | Contenido del documento | ✅ |
| 4 | Cumplimiento | ✅ |
| 5 | Evaluación en lote | ✅ |
| 6 | Entregables y metodología | ✅ |
| 7 | Despliegue y calidad | ✅ |
| 8 | Base de operación y calidad | 🔄 en curso: la integración y la verificación en vivo están en revisión |

**[`docs/METODO.md`](docs/METODO.md)** explica el ciclo de trabajo (épica de BMad → especificación de Spec Kit; un commit por arreglo y
por módulo), cómo **restaurar las dos herramientas** en un clon limpio con un comando armado a partir de los archivos versionados, la
política de la auditoría de dependencias y los ganchos de git. [`docs/proceso/lecciones.md`](docs/proceso/lecciones.md) guarda el
registro de lecciones: cada fallo deja comando, revisión, salida y la regla o prueba que lo evita.

## 🎨 Diseño

El documento de diseño es **[`docs/DISENO.md`](docs/DISENO.md)** y es la referencia única de dos cosas: el simulador (los diez pasos,
parámetros, trabajos de Celery, modelo de datos y páginas) y el sistema visual **Forest Design System** de iAgentek, solo en modo claro:
roles de color con su contraste calculado, tipografía (Sora, DM Sans y JetBrains Mono), espaciado, radios y sombras, capas, movimiento,
estados y la tabla de **WCAG 2.2 AA** con su evidencia.

- **El maestro CSS:** [`frontend/src/styles.css`](frontend/src/styles.css) concentra todas las fichas (color, tamaño, radio, sombra y
  capa); el kit de [`frontend/src/forest/`](frontend/src/forest/) aporta componentes, página y utilidades y consume esas fichas.
- **El guardián:** [`frontend/herramientas/revisa-estilo-global.mjs`](frontend/herramientas/revisa-estilo-global.mjs) rechaza cualquier
  color, tamaño, radio, sombra o capa escrito a mano fuera del maestro y del kit. Una prueba (`backend/tests/test_diseno.py`) cruza
  `docs/DISENO.md` con el maestro (valores y razones de contraste) para que el documento y el código no se separen.
- **Estados:** cada recurso muestra carga, vacío, error con «Reintentar» y datos previos durante una actualización; las lecturas
  transitorias (429 y 503) se reintentan de forma acotada.
- **Accesibilidad:** foco visible de 3 px, «Saltar al contenido», teclado en las 12 rutas y en las dos figuras, objetivos táctiles de al
  menos 24 × 24 px, sin desplazamiento horizontal de 360 a 1440 px, título por ruta, idioma `es-MX` y movimiento reducido respetado.

## 🔍 Validación

Un solo comando, **`bash scripts/verificar.sh`**, corre los mismos pasos que el CI y termina con una tabla de OK o FALLA:

| Paso | Qué comprueba | Resultado |
|---|---|---|
| **backend · lint de Python** | Errores de sintaxis y nombres con `ruff` | OK |
| **backend · pytest** | Simulador, evaluación por lotes, API, cumplimiento, despliegue, diseño y base nueva, sin base de datos | **141 pruebas en verde** |
| **frontend · tipos y plantillas** | `ngc --noEmit` sobre las plantillas de Angular | OK |
| **frontend · `ng build`** | Compilación de producción de Angular | OK |
| **frontend · guardián de estilo** | Nada de estilos escritos a mano fuera del maestro y del kit Forest | OK |
| **frontend · pruebas de node** | Reintentos de las lecturas transitorias | **3** en verde |
| **base · PostgreSQL desechable** | Migraciones y permisos (RLS, `anon`, `authenticated`) sobre una base descartable | OK |
| **scripts · `bash -n`** | Sintaxis de todos los `.sh` y de los ganchos | OK |
| **repositorio · menciones prohibidas** | `grep` sobre `git ls-files` de lo que no debe nombrarse en lo versionado | OK |
| **e2e · recorrido con navegador** (`--e2e`) | 12 rutas con título e idioma, 404, reflujo de 360 a 1440 px, teclado, movimiento reducido, simulador, evaluación de los 12 casos, ZIP, reintentos, errores de red y contenido académico sincronizado | **20 de 20** |

- **CI** ([`.github/workflows/ci.yml`](.github/workflows/ci.yml)): el verificador, el recorrido con navegador (Playwright), las
  migraciones en PostgreSQL 15, el escaneo de secretos sobre **todo el historial** (Betterleaks fijado por versión y checksum, salida
  redactada), la auditoría de dependencias (`pip-audit` y `npm audit`), el análisis estático con Semgrep (OWASP Top 10) y Trivy sobre
  las dos imágenes con su inventario CycloneDX. Las acciones van fijadas por SHA. Un gancho de pre-commit repite el guardián, las
  menciones y el escaneo de secretos antes de cada commit.
- **En vivo** ([pulsofv.iagentek.com.mx](https://pulsofv.iagentek.com.mx)): `/api/health` en 200 con base de datos y Redis;
  cumplimiento **26/26**; catálogo de **31 archivos** con SHA-256; ZIP de entrega por tarea.
- **Evaluación por lotes con los 12 casos sintéticos: 100 %.** Sensibilidad del triage 11/11, especificidad 1/1, criterios mínimos
  12/12, gravedad 12/12, duplicados 12/12 y exactitud por campo 48/48 (edad, sexo, fármacos y reacciones). Es la medición del simulador
  sobre sus propios casos de muestra, no el desempeño de un sistema real.

> [!NOTE]
> Quedan **verificaciones abiertas** que exigen el entorno real o a una persona (tarea T074 y registro de accesibilidad): la consulta REST
> directa a Supabase con la llave `anon` (SC-007), la carga en 4G (SC-006), la verificación en vivo de la última revisión del despliegue
> (SC-008) y un recorrido con lector de pantalla. Constan como pendientes en
> [`specs/001-pulso-fv/checklists/accesibilidad-2026-12-06.md`](specs/001-pulso-fv/checklists/accesibilidad-2026-12-06.md).

## 🔒 Privacidad y ética

La propuesta trata los datos de salud como **datos personales sensibles** (LFPDPPP) y el portal lo refleja en su diseño:

- **No se guarda el texto.** Lo que se pega en el simulador se analiza en la misma petición y no se registra. Solo se inserta en
  `pulsofv.analisis` un **agregado anónimo** (canal, veredicto del triage, caso válido, grave, posible duplicado, prioridad y una huella
  corta de 12 caracteres). No se guardan IP, entidades extraídas ni datos de visitantes.
- **Seudonimización antes de analizar.** El paso 2 oculta correo, URL, CURP, teléfono, dirección, fecha de nacimiento y nombres, y
  conserva solo iniciales, edad y sexo. Los modelos trabajan siempre con el texto seudonimizado; en la propuesta real, además, el
  original queda cifrado y con acceso restringido, y los servicios se contratan en una región y con un acuerdo de tratamiento que
  prohíbe entrenar modelos del proveedor con esos datos.
- **Revisión humana obligatoria.** La IA estructura y prioriza; **ningún caso se notifica ni se descarta sin la revisión de un
  especialista**. El simulador deja siempre la decisión `pendiente`, y la NOM-220 asigna la evaluación y la notificación al titular del
  registro y a su responsable sanitario.
- **Trazabilidad.** Cada campo cita el fragmento que lo justifica; los campos sin evidencia quedan vacíos; las decisiones y las
  correcciones se registran.
- **Instrucciones escondidas.** El texto recibido es dato y nunca orden: una instrucción incrustada en un correo se señala y no cambia
  el resultado (caso C09).
- **Solo casos sintéticos.** El simulador avisa que no deben pegarse datos reales de pacientes.

> [!NOTE]
> **Sin datos personales.** Los 12 casos, los nombres, los teléfonos y los medicamentos de las pruebas son inventados. El
> laboratorio es hipotético y la propuesta no usa información de ninguna organización real.

## 📦 Entregables

| Archivo | Para qué |
|---|---|
| `Actividad1_Individual_HernandezMata_Adonai.docx` | El documento de la actividad (10 páginas como máximo, Calibri 12, interlineado 1,5) |
| `Actividad1_Individual_HernandezMata_Adonai.pdf` | El mismo documento en PDF exportado por Word, el formato que pide el enunciado |
| `Actividad1_Individual_HernandezMata_Adonai_Entrega.zip` | Documento y PDF con un LEEME que ubica cada criterio de la rúbrica |
| `entregables/datos/casos_de_muestra.csv` | Los 12 casos sintéticos con su etiqueta esperada |
| `entregables/figuras/` (12 archivos) | La Figura 1, los nueve diagramas y las dos figuras isométricas, en PNG |
| `entregables/especificaciones/` y `entregables/bmad/` | Copias de la constitución, las especificaciones y la planeación del método |

Se descargan desde [/entregables](https://pulsofv.iagentek.com.mx/entregables), con la huella SHA-256 de cada archivo (31 en el
catálogo). La entrega **cierra el 7 de diciembre de 2026, a las 23:59**, y el alumno sube el PDF a la tarea del campus.

## 📁 Estructura del repositorio

```
├── backend/            API FastAPI, simulador determinista, evaluación por lotes, cumplimiento, Celery y pruebas
├── frontend/           Portal Angular 22 + Tailwind 4: páginas, componentes, kit Forest y guardián de estilo
├── db/                 Migraciones: 001 esquema, 002 seguridad (RLS), 003 contenido (generada) y catálogo de entregables
├── scripts/            verificar.sh · generar_semilla.py · preparar_entregables.py · servidor_local.py · e2e.mjs · menciones_prohibidas.sh
├── fuente/             contenido.py y casos_muestra.py (copia de la fuente del documento) y contenido.json generado
├── entregables/        Documento .docx/.pdf, ZIP, casos en CSV, figuras y copias del método (se hornean en la imagen del backend)
├── docs/               DISENO.md · METODO.md · figuras isométricas y diagramas · lecciones · material de este README (docs/readme)
├── specs/              Especificación, plan, tareas, contratos y listas de verificación (Spec Kit)
├── _bmad-output/       Planeación: brief, PRD, arquitectura, épicas y estado del sprint (BMad)
├── .specify/           Constitución del proyecto y configuración de Spec Kit
├── .githooks/          Gancho de pre-commit: estilo, menciones prohibidas y secretos
├── .github/            CI de GitHub Actions
├── deploy/             Stack de Docker Swarm y script de despliegue
├── AGENTS.md           Instrucciones para quien trabaje en el código
└── PRODUCT.md          Resumen del producto en una página
```

## 🛠️ Reproducir

```bash
# Entorno de Python (una vez) y pruebas del backend
python3 -m venv backend/.venv && backend/.venv/bin/pip install -r backend/requirements.txt -r backend/requirements-dev.txt
cd backend && .venv/bin/python -m pytest -q && cd ..

# Todo junto, igual que el CI (con --e2e añade el recorrido con navegador sin ventana)
(cd frontend && npm ci)
bash scripts/verificar.sh

# Portal en local sin base de datos (consultas en memoria y Celery inmediato)
backend/.venv/bin/python scripts/servidor_local.py          # API en http://127.0.0.1:8000
cd frontend && npx ng serve --proxy-config proxy.local.json  # http://localhost:4200

# Contenido y entregables desde la carpeta de la actividad (../fuente y ../entregable)
python3 scripts/generar_semilla.py && python3 scripts/preparar_entregables.py

# Regenerar el documento y validarlo contra el enunciado (desde la carpeta de la actividad, un nivel arriba)
python3 ../fuente/construir.py
python3 ../fuente/validar_entregables.py ..

# Ganchos de git (una vez por clon)
git config core.hooksPath .githooks

# Despliegue: requiere deploy/.env.deploy (plantilla en deploy/.env.deploy.ejemplo), fuera del repositorio
bash deploy/deploy.sh
```

<div align="center">
<sub>Adonai Samael Hernández Mata · UNIR México · Inteligencia Artificial y Computación Cognitiva · 2026</sub>
</div>
