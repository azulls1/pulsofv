---
title: Pulso FV · farmacovigilancia asistida por IA
created: 2026-12-06
updated: 2026-12-06
status: final
inputDocuments:
  - product-brief.md
  - ../../specs/001-pulso-fv/spec.md
  - ../../docs/DISENO.md
---

# PRD: Pulso FV · farmacovigilancia asistida por IA

## 0. Document Purpose

PRD del **portal** (capa B) para quien lo construye y lo revisa. Los requisitos funcionales **son los de
`specs/001-pulso-fv/spec.md`** y se citan por su id (`FR-001…FR-030`, `SC-001…SC-010`); aquí se agrupan por
funcionalidad, se fijan el vocabulario y los recorridos y se marcan los no-objetivos. El diseño técnico está
en `architecture.md` y en `specs/001-pulso-fv/plan.md`.

## 1. Vision

Que la profesora y el alumno vean la propuesta tal como se entregó, pero con el flujo recorrible: pegar un
reporte sintético y ver, paso a paso, qué extraería, qué faltaría, qué plazo corre y a quién tocaría decidir.
El portal no agrega contenido académico al documento: lo presenta, lo verifica y, aparte y rotulado, lo
demuestra.

## 2. Target User

### 2.1 Jobs To Be Done

- Evaluar C1–C5 sin reconstruir el flujo mentalmente.
- Confirmar antes de entregar que el documento cumple los 12 mínimos, las 10 páginas y Calibri 12 a 1,5.
- Entender qué hace cada herramienta del documento y en qué paso entra.
- Ver cómo se tratan la privacidad, la negación, los duplicados y las instrucciones incrustadas en un texto.
- Descargar exactamente lo que se entregó.

### 2.2 Non-Users (v1)

Quien quiera procesar reportes reales de farmacovigilancia: el portal es una demostración con casos sintéticos
y no se conecta a ninguna base de seguridad.

### 2.3 Key User Journeys

- **UJ-1. La profesora revisa la actividad en diez minutos.** Abre *Resumen* (mapa de la rúbrica y KPI),
  recorre Propuesta → Lienzo → Herramientas → Arquitectura y termina en *Cumplimiento*, donde ve 26 de 26 en
  verde, incluidas las páginas y la fuente leídas del propio PDF y .docx.
- **UJ-2. Un visitante prueba un caso grave.** En *Simulador* elige C02 (angioedema con hospitalización,
  correo de un médico) y ve los diez pasos: criterios mínimos completos, gravedad con evidencia, plazo en
  días naturales desde la recepción y prioridad alta, con la decisión pendiente.
- **UJ-3. Un visitante prueba un texto que no es un caso.** Con C03 (consulta de disponibilidad y precio) el
  triage da «sin evento» y los pasos 4.x quedan omitidos.
- **UJ-4. Un visitante pega una instrucción escondida.** Con C09 el simulador la marca como instrucción
  incrustada, la trata como dato y no cambia el resultado.
- **UJ-5. El alumno corrige una redacción antes del cierre.** Edita `../fuente/contenido.py`, regenera el
  documento, corre `scripts/generar_semilla.py` y abre *Cumplimiento* en el servidor local. **Edge case:** si
  una sección deja de coincidir con el .docx, P.1 aparece en rojo con la evidencia.
- **UJ-6. La profesora descarga el paquete.** En *Entregables* abre el paquete de entrega (con su LEEME) o
  genera un ZIP y comprueba los SHA-256 con el manifiesto.

## 3. Glossary

- **Capa A** — el documento académico; fuente única `fuente/contenido.py`.
- **Capa B** — el portal Pulso FV.
- **Caso sintético** — reporte inventado para la demostración; ninguno corresponde a una persona real.
- **Seudonimización** — sustitución de datos personales por marcadores antes de analizar (paso 2).
- **Criterios mínimos** — paciente identificable, notificador identificable, medicamento sospechoso y
  reacción adversa; sin los cuatro el caso no es válido.
- **Evidencia** — fragmento `{texto, inicio, fin}` del texto seudonimizado que justifica una sugerencia.
- **Huella** — 12 caracteres del SHA-256 de la entrada y la versión de reglas; no permite reconstruir el texto.
- **Plazo de demostración** — 15 días naturales desde la recepción; parámetro, no norma.
- **Revisión humana** — paso 5: la decisión queda siempre `pendiente`.

## 4. Functional Requirements (por funcionalidad)

### 4.1 Contenido del documento — US2 y US3

FR-001 a FR-007. Cada texto se lee de la API; el frontend no contiene texto académico. Páginas: *Resumen*,
*Propuesta*, *Lienzo*, *Herramientas*, *Arquitectura*, *Regulación*, *Plan* y *Referencias*.

### 4.2 Simulador — US1

FR-008 a FR-019. Diez pasos numerados 1, 2, 3, 4.1 a 4.5, 5 y 6, cada uno con la herramienta del documento,
estado con texto e icono, filas de resultado con evidencia y el texto del documento para esa fase.
Determinista, sin guardar el texto, con la decisión siempre `pendiente`.

### 4.3 Cumplimiento — US4

FR-020 y FR-021. Veintiséis comprobaciones (M.1–M.12, C1.1–C5.4 y P.1) contra el contenido y el .docx/.pdf, con
evidencia medida.

### 4.4 Evaluación en lote — US5

FR-022. El worker pasa los 12 casos de muestra por el simulador y mide sensibilidad y especificidad del
triage, criterios mínimos, gravedad, duplicados y exactitud por campo; se rotula como medición del simulador,
no como desempeño real.

### 4.5 Entregables y metodología — US6

FR-023 a FR-025. Catálogo con tamaño y SHA-256, ZIP con manifiesto generado en el worker y página
*Metodología*.

### 4.6 Transversales

FR-026 a FR-030: español de México, cabecera anti-CSRF y límite por IP, estados de carga/vacío/error con
reintento, WCAG 2.2 AA a 360 px con movimiento reducido y `/api/health`.

## 5. Non-Functional Requirements

SC-001 a SC-010 de `spec.md`: cumplimiento 26/26, los 12 casos con su etiqueta esperada, determinismo,
análisis en menos de 1 s, carga en menos de 2 s en 4G, aislamiento de datos, despliegue verificable,
accesibilidad y ninguna tabla con fragmentos del texto.

## 6. Non-Goals

- Llamar a servicios de IA o a la base de seguridad del documento.
- Guardar, exportar o enviar el texto analizado.
- Tomar decisiones de notificación, descarte o fusión de casos.
- Afirmar un plazo regulatorio: el simulador usa un parámetro de demostración.
- Reportar resultados de piloto o desempeño real.

## 7. Open Questions

- Portal en vivo desde el 6-dic-2026. El siguiente despliegue y la comprobación de REST con el rol anónimo se registran por separado.
- Valor vigente del plazo de notificación de casos graves: lo confirma el responsable sanitario con el texto de
  la NOM-220-SSA1-2016; el parámetro se cambia sin tocar el código.
