# Requisitos Checklist: Portal Pulso FV · farmacovigilancia asistida por IA

**Purpose**: validar la calidad de los requisitos de `spec.md` (completos, claros, medibles y coherentes con la constitución) antes de planear e implementar.
**Created**: 2026-12-06
**Feature**: [spec.md](../spec.md)

**Note**: `[x]` significa que el criterio de calidad del requisito se revisó y se cumple; no significa que la implementación esté terminada. La trazabilidad de cada requisito del enunciado y de la rúbrica a su comprobación automática vive en `/api/cumplimiento` (26 comprobaciones).

## Calidad del contenido

- [x] CHK001 La spec se centra en el valor para la profesora, el alumno y el visitante, no en la tecnología
- [x] CHK002 Todas las secciones obligatorias de la plantilla están completas
- [x] CHK003 La separación capa A (el documento) / capa B (el portal) es explícita [spec §Input, FR-001, FR-019]
- [x] CHK004 Simulador, casos y evaluación en lote están rotulados «demostración del diseño, no prueba de concepto del documento» y no sustituyen a ningún apartado [US1, US5, FR-019]
- [x] CHK005 El stack queda fuera de la spec y vive en `plan.md` (excepciones: dominio provisional, fuente de contenido y lectura del .pdf, que son requisitos del encargo)

## Completitud de requisitos

- [x] CHK006 Los doce contenidos mínimos del enunciado (M.1–M.12) tienen su comprobación y su página [FR-001…FR-007, FR-020]
- [x] CHK007 C1 (problema de negocio y sector, 10 %): el problema, la propuesta de valor y el lienzo de siete elementos se muestran con el texto exacto del documento [FR-001, FR-002, US2]
- [x] CHK008 C2 (plausibilidad del uso de la IA, 20 %): el flujo de seis pasos del documento se puede recorrer en el simulador, con la herramienta de cada paso, y la regulación, la ética y los riesgos con su control están a la vista [FR-005, FR-009, US1]
- [x] CHK009 C3 (recursos y herramientas, 30 %): las ocho herramientas con categoría y descripción, la introducción y las alternativas de proveedor [FR-003]
- [x] CHK010 C4 (arquitectura de alto nivel, 20 %): la Figura 1, las cuatro capas y los seis pasos [FR-004]
- [x] CHK011 C5 (coherencia, formato, conclusiones y referencias, 20 %): plan por etapas, indicadores, mejoras, conclusiones y 12 referencias en APA 7, y el formato leído del archivo [FR-006, FR-007, FR-021]
- [x] CHK012 La extensión, la fuente y el interlineado del documento se leen del archivo entregado, no del contenido que lo generó [FR-021, P.1]
- [x] CHK013 El origen único del contenido está definido (`fuente/contenido.py`) y nada académico se escribe en el frontend [FR-001]
- [x] CHK014 Los diez pasos del simulador, su numeración y la herramienta del documento que haría cada uno están fijados [FR-009, data-model]
- [x] CHK015 Las reglas del simulador (aplanado que conserva la longitud, negación y duda, similitud ponderada, umbrales 0,70, 0,40 y 0,75) están escritas [FR-010…FR-015, research R6–R8]
- [x] CHK016 El plazo de 15 días está declarado como parámetro de demostración, con el texto del documento («días naturales desde que la empresa conoce el caso») como única base [FR-016, research R5]
- [x] CHK017 La decisión del paso 5 es siempre `pendiente` y la IA no notifica, borra ni descarta [FR-017, constitución VIII]
- [x] CHK018 Qué se guarda y qué no (agregado anónimo sí; texto, IP y entidades no) está definido y se puede comprobar [FR-019, SC-010]
- [x] CHK019 Requisitos de seguridad (cabecera `portal-pulsofv`, límite por IP, RLS forzado, rol propio) y de salud presentes [FR-027, FR-030, SC-007]
- [x] CHK020 Accesibilidad, movimiento reducido e idioma con norma medible (WCAG 2.2 AA, foco de 3 px, 360 px, español MX) [FR-026, FR-029, SC-009]

## Claridad y medibilidad

- [x] CHK021 Cada historia tiene prioridad, justificación y prueba independiente
- [x] CHK022 Los escenarios de aceptación citan resultados verificables (C02 grave con plazo y prioridad alta; C03 sin evento con los pasos 4.x omitidos)
- [x] CHK023 Los criterios de éxito son medibles y no dependen de la implementación [SC-001–SC-010]
- [x] CHK024 La salida del simulador es determinista y se puede comprobar (misma entrada, misma fecha, misma huella) [FR-018, SC-004]
- [x] CHK025 No quedan marcadores [NEEDS CLARIFICATION]

## Casos límite

- [x] CHK026 Texto fuera de 10–4000 caracteres, fecha futura y canal no válido responden 422 con mensaje en español
- [x] CHK027 Sin contenido en la base, `/api/contenido`, `/api/resumen`, `/api/casos`, `/api/cumplimiento` y `POST /api/flujo/analizar` responden 404 con mensaje claro
- [x] CHK028 Fallo de base, de Redis y del worker cubiertos con comportamiento definido (503 «degradado», evaluación en `error` con mensaje genérico) [FR-022, FR-030]
- [x] CHK029 Instrucciones incrustadas en el texto se tratan como dato y se señalan, no se obedecen [FR-011]
- [x] CHK030 Ráfagas (429), escrituras sin cabecera (403) y rutas fuera del catálogo (404) definidos [FR-023, FR-027]
- [x] CHK031 Si falla el registro del agregado anónimo, el análisis se entrega igual [FR-019, research R3]

## Preparación para planear

- [x] CHK032 Las decisiones que condicionan el plan están en `research.md` (R1–R10) y ninguna depende de un servicio externo
- [x] CHK033 El plan pasa la revisión de la constitución (principios I–VIII) sin violaciones [plan §Constitution Check]
- [x] CHK034 Lo que queda fuera de alcance (despliegue en vivo hasta que exista el DNS, implementación real de las herramientas, resultados de piloto) está declarado
