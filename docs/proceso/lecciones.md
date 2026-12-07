# Lecciones de verificación

## 6-dic-2026 · Foco de los campos de fecha

- Revisión: base `2b5d511` y cambios de la base de operación.
- Comando: `bash scripts/verificar.sh --e2e`.
- Salida: `simulador: INPUT:date tiene outline none` en Chromium. El control de fecha nativo mueve el foco entre sus partes.
- Corrección: la envoltura del campo dibuja el anillo de 3 px con `:focus-within`. El recorrido mide ese anillo y comprueba la salida por teclado.
- Una corrida posterior mostró `simulador: IFRAME tiene outline none` mientras cargaba la figura diferida. El marco tiene un anillo interior y el recorrido espera el documento de la figura antes de recorrer sus controles.

## 6-dic-2026 · Reflujo con resultados del simulador

- Revisión: base `2b5d511` y cambios de estilos y estado del simulador.
- Comando: `node scripts/e2e.mjs`, con el build de producción y Chromium disponibles.
- Salida: `simulador a 360px: 59px de exceso` al comprobar C01 después de analizarlo.
- Corrección: en pantallas angostas la fila coloca el valor y la evidencia debajo del rótulo. La prueba de reflujo analiza C01 en todos los anchos.

## 6-dic-2026 · Manifiestos de herramientas

- Revisión: base `2b5d511` y cambios de reproducibilidad.
- Comando: `cd backend && .venv/bin/python -m pytest -q tests/test_base_nueva.py`.
- Salida: la aserción de `version: 6.12.4` a nivel raíz falló. En este instalador la versión vive bajo `installation`.
- Corrección: el contrato comprueba la ubicación real. La restauración lee la integración de Spec Kit desde el campo del manifiesto que la registra.

## 6-dic-2026 · Texto visible en capturas y calendario de muestras

- Revisión inicial: `9a70f2e`.
- Comando visual: `node scripts/e2e.mjs` con el build de producción y Chromium disponibles. La prueba detectó descripciones truncadas, el panel del ZIP fuera de la tarjeta y el ID adyacente al título. La etiqueta de duplicado usaba el ancho fijo y la fuente monoespaciada del resto de las filas.
- Comando de fechas: `cd backend && .venv/bin/python -m pytest -q tests/test_api.py -k 'desplazan or conserva_la_fecha'`. Fallaron dos fechas de referencia porque `GET /api/casos` seguía devolviendo las recepciones de 2026.
- Corrección: el recorrido mide el recorte y la etiqueta de coincidencia en las pantallas reales. La API, la base de duplicados y el lote comparten el desplazamiento del calendario. Las pruebas fijan dos días de referencia y conservan el caso de un reporte editado.

## 6-dic-2026 · Formato efectivo del documento académico

- Revisión inicial `2b0f9fd`.
- Comando ejecutado en `backend/`. `TMPDIR=/private/tmp .venv/bin/python -m pytest -q tests/test_cumplimiento.py tests/test_api.py -k 'formato or tecnica or referencias or actores or resumen_y_cumplimiento' --tb=short`.
- Fallaron ocho regresiones. La lectura del estilo Normal dejó pasar tres cambios directos en el cuerpo y la API todavía publicaba la bibliografía de 12 entradas.
- El verificador ahora mide el formato efectivo de los párrafos y fragmentos del cuerpo. Las regresiones conservan el estilo Normal y alteran por separado fuente, tamaño e interlineado. También se cotejan la Tabla 2 y las 21 referencias con el Word.

## 6-dic-2026 · Separación de los apartados de regulación

- Revisión inicial `edea0c4`.
- Comando ejecutado en `backend/`. `TMPDIR=/private/tmp .venv/bin/python -m pytest -q tests/test_api.py tests/test_cumplimiento.py -k 'regulacion_aunque or formato_compacto or dia_cero_regulatorio or 17_referencias or resumen_y_cumplimiento' --tb=short`.
- Fallaron seis pruebas. El generador lanzó `ValueError: Falta el apartado de aplicación del reglamento europeo` con dos redacciones de la misma disposición. La semilla seguía publicando 21 referencias.
- El generador separa la oración sobre la Unión Europea por el identificador de la norma. Las pruebas cubren dos redacciones, las 17 referencias, el interlineado medido y el día cero regulatorio separado de la recepción.
