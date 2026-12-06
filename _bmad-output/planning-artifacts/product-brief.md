---
title: Pulso FV · farmacovigilancia asistida por IA
type: product-brief
created: 2026-12-06
updated: 2026-12-06
status: final
inputDocuments:
  - ../../docs/DISENO.md
  - ../../fuente/contenido.py
  - ../../README.md
---

# Product Brief: Pulso FV · farmacovigilancia asistida por IA

## Executive Summary

Pulso FV es un portal web, en `pulsofv.iagentek.com.mx`, que presenta de forma interactiva y verificable la
Actividad 1 individual de *Inteligencia Artificial y Computación Cognitiva* (UNIR México, Maestría en
Inteligencia Artificial; alumno Adonai Samael Hernández Mata; profesora Adriana Cervantes Castillo): una
propuesta de caso de uso de IA aplicada a negocio. El caso es la farmacovigilancia de un laboratorio
farmacéutico: detectar, estructurar y priorizar sospechas de reacciones adversas a medicamentos a partir de
comunicaciones no estructuradas (llamadas, correos, formularios y notas de visita).

El documento entregado (resumen ejecutivo, lienzo, ocho herramientas, arquitectura de cuatro capas, ética y
riesgos, plan por etapas y 12 referencias) describe un diseño, pero es estático: no deja ver cómo se
comportaría el flujo con un reporte concreto ni comprobar que el texto cumple el enunciado y la rúbrica. El
portal toma **exactamente** el mismo contenido, comprueba 26 requisitos contra el .docx y el .pdf entregados y
deja **recorrer el flujo de diez pasos con un simulador determinista y local**, siempre con casos sintéticos.

## Dos capas: el documento y el portal

| | Capa A · El documento académico | Capa B · Portal Pulso FV |
|---|---|---|
| Qué es | Propuesta de caso de uso: resumen, introducción, problema, lienzo, herramientas, arquitectura, regulación y ética, plan, conclusiones y referencias | Este software |
| Estado | Entregado en .docx y .pdf | Construido y probado en local; el primer despliegue espera el registro DNS de `pulsofv.iagentek.com.mx` |
| Método | Enunciado de la actividad y su rúbrica | Desarrollo guiado por especificaciones (integración de Spec Kit) + método BMad de planeación ágil |
| Dónde vive | `fuente/contenido.py` → fila `actividad1` de `pulsofv.contenido` | `specs/`, `_bmad-output/`, código |

El documento declara que **no incluye implementación ni prueba de concepto**. Por eso lo que el portal agrega
(simulador, casos sintéticos y evaluación en lote) se rotula siempre como **demostración del diseño, no prueba
de concepto del documento**, y no sustituye a ningún apartado. Este brief, el PRD, la arquitectura y las épicas
son de la **capa B**.

## The Problem

- La profesora califica cinco criterios (C1 problema y sector 10 %, C2 plausibilidad de la IA 20 %, C3 recursos
  y herramientas 30 %, C4 arquitectura 20 %, C5 coherencia, formato y referencias 20 %): para juzgar si el uso
  de la IA es plausible tiene que imaginar cómo se comportaría cada herramienta.
- El proceso de farmacovigilancia manual tiene puntos débiles que el documento explica en palabras; ver, con un
  reporte concreto, qué extraería, qué pediría de seguimiento y qué plazo corre vuelve la propuesta tangible.
- El enunciado fija 12 contenidos mínimos, 10 páginas máximo y Calibri 12 a 1,5 de interlineado; eso se rompe
  al editar y no se nota a simple vista.
- Un portal de farmacovigilancia que guardara lo que se le pega contradiría la propuesta (datos de salud como
  sensibles, minimización desde el diseño).

## The Solution

Un portal de lectura pública con 12 rutas: Resumen, Propuesta, Lienzo, Herramientas, Arquitectura, Simulador,
Regulación, Plan, Referencias, Cumplimiento, Metodología y Entregables. Cada texto sale de la fuente única; la
rúbrica se comprueba sola (26 comprobaciones, incluidas las páginas y la fuente leídas del propio PDF y .docx);
y el **simulador** recorre diez pasos (recepción, privacidad, triage, extracción de entidades, cuatro criterios
mínimos, gravedad, duplicado, plazo, revisión humana y mejora continua) con la herramienta del documento que
haría cada paso, evidencia citada sobre el texto seudonimizado y la decisión siempre `pendiente` para el
especialista.

## Principios que lo distinguen

- **La IA no decide:** el paso 5 nunca notifica, descarta ni borra; solo ordena y propone, con evidencia.
- **Determinista y local:** reglas y léxicos explícitos, sin servicios externos ni llaves; misma entrada, misma
  salida.
- **El texto no se guarda:** solo un agregado anónimo; el portal avisa que los casos son sintéticos.
- **El plazo es un parámetro:** el documento dice «días naturales desde que la empresa conoce el caso»; los 15
  días del simulador son un parámetro de demostración que confirma el responsable sanitario.

## Users

| Usuario | Necesidad | Cómo la cubre el portal |
|---|---|---|
| Profesora evaluadora | Calificar C1–C5 y comprobar el formato sin recorrer el documento línea por línea | *Resumen* (mapa de la rúbrica), *Cumplimiento* y *Entregables* |
| Alumno | Verificar antes de entregar que el documento cumple y que el portal dice lo mismo | `Cumplimiento` en rojo con evidencia si algo diverge |
| Visitante | Entender qué haría la IA con un reporte | *Simulador* con 12 casos sintéticos |

## Success Metrics

- *Cumplimiento* muestra 26 de 26 comprobaciones en verde, incluido que el portal dice lo mismo que el documento (P.1).
- Los 12 casos de muestra, analizados uno por uno, coinciden con su etiqueta esperada (SC-003).
- Dos análisis de la misma entrada el mismo día devuelven el mismo resultado (SC-004).
- Ninguna tabla de `pulsofv` contiene fragmentos del texto analizado (SC-010).
- Cada página es utilizable con teclado, desde 360 px y con movimiento reducido (SC-009).

## Scope

**Dentro:** presentación del documento, simulador, evaluación en lote de los casos de muestra, comprobación de
cumplimiento, entregables descargables y la metodología de la capa B.

**Fuera:** implementar o conectar las herramientas del documento, procesar reportes reales, resultados de
piloto, análisis financiero, planificación detallada de recursos (el propio enunciado lo deja fuera),
autenticación de usuarios y notificación a autoridades.

## Constraints

- Contenido solo desde `fuente/contenido.py`; no se inventa contenido académico.
- Español de México en toda la interfaz, los errores y la documentación.
- Esquema propio `pulsofv` en la base compartida de la maestría, rol `pulsofv_app`, RLS forzado.
- Despliegue reproducible con `deploy/deploy.sh` en Docker Swarm detrás de Traefik; no se ejecuta hasta que
  exista el registro DNS.

## Risks

| Riesgo | Mitigación |
|---|---|
| Alguien pega datos reales en el simulador | Aviso de casos sintéticos, seudonimización antes de analizar, el texto no se guarda |
| Se confunda la demostración con una prueba de concepto | Rótulo permanente y nota en la evaluación en lote: no es desempeño real |
| El plazo parezca la norma | Rótulo de parámetro de demostración y texto del documento al lado |
| El portal y el documento diverjan | P.1 compara el contenido con el .docx en cada consulta |
| Falsos graves por negaciones | Ventana de negación y duda; se muestra también lo descartado |
