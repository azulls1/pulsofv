# Pulso FV · producto

Resumen de una página. El alcance y sus decisiones viven en el [brief de producto](_bmad-output/planning-artifacts/product-brief.md),
el [PRD](_bmad-output/planning-artifacts/prd.md), la [arquitectura](_bmad-output/planning-artifacts/architecture.md) y las
[épicas](_bmad-output/planning-artifacts/epics.md). Las reglas de trabajo están en [AGENTS.md](AGENTS.md) y en la
[constitución](.specify/memory/constitution.md).

## Problema

El documento de la Actividad 1 individual presenta un diseño para detectar, estructurar y priorizar sospechas de reacciones
adversas. El portal facilita revisar la propuesta, comprobar la entrega y recorrer el flujo con reportes sintéticos.

## Para quién

- La profesora y el alumno que revisan la entrega y la rúbrica de UNIR México.
- Cualquier persona con la dirección del portal, sin cuenta.

## Qué hace

1. Presenta el documento académico a partir de su fuente única.
2. Comprueba 26 requisitos del enunciado y la rúbrica contra el .docx y el .pdf.
3. Muestra una demostración determinista de los diez pasos, con 12 casos sintéticos y evaluación en lote.
4. Ofrece los entregables y un ZIP con manifiesto SHA-256.

## Datos y alcance

La simulación usa casos sintéticos. Conserva agregados anónimos, evaluaciones y estados de paquetes. La revisión humana
es obligatoria. Quedan fuera la captura de reportes reales, la notificación automática, los servicios de pago y las cuentas.

## Cómo sabremos que funciona

El verificador local pasa, Cumplimiento muestra 26 comprobaciones en verde y `/api/health` responde 200 en
https://pulsofv.iagentek.com.mx.
