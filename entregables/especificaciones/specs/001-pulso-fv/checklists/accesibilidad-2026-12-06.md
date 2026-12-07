# Registro de accesibilidad y verificación — 6-dic-2026

T067, FR-029 y SC-009. Corrida en la copia de trabajo basada en `2b5d511`, con el build de producción y la API local.
Las fichas, valores y razones de contraste están en [Diseño §10](../../../docs/DISENO.md#10-sistema-de-diseño-forest-ds).

| Comprobación | Evidencia |
|---|---|
| 12 rutas, idioma y título | `lang="es-MX"`, un encabezado principal y título distinto por página. |
| Reflujo | 360, 640, 768 y 1440 px, sin desplazamiento horizontal de página, incluido C01 analizado en el simulador. Se comparó el ancho CSS de 640 px como aproximación al 200 % sobre 1280 px. |
| Teclado y foco | Tab, Shift+Tab, salto al contenido, menú a 360 px y anillo de 3 px. El recorrido entra a ambas figuras y vuelve a la página. |
| Movimiento reducido | Sin animaciones infinitas activas en arquitectura, simulador y sus figuras. |
| Objetivos del simulador | Botones, navegación y controles de evidencia de al menos 24 × 24 px. |
| Análisis y evaluación | Evidencia de C01 accesible con el botón y celdas con «Sí, acierto» en la tabla de evaluación en lote. |
| Estados | Recuperación del catálogo vacío, dos reintentos de lectura, error anunciado con reintento y datos previos durante la actualización. El POST fallido se envía una vez. |
| Contraste | `backend/tests/test_diseno.py` calcula y compara los pares de texto y control del maestro. |

`bash scripts/verificar.sh`, `bash scripts/verificar.sh --e2e`, `npx ng build` y **127 pruebas de pytest** en verde.
El recorrido de Chromium pasó **15 de 15 comprobaciones**.
La restauración de Spec Kit 1.2.2 (diez habilidades) y BMad 6.12.4 se ensayó en carpetas desechables.

La URL pública respondió **HTTP 200** en `/api/health`, con `db: true` y `redis: true`, sobre la versión ya publicada.
Los cambios de la base se probaron en local. Quedan por verificar el despliegue de esta revisión, el acceso REST
con llave `anon` de Supabase, la carga en 4G y un recorrido con lector de pantalla real.
