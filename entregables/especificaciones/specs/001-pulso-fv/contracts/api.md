# Contrato REST — `https://pulsofv.iagentek.com.mx/api`

JSON UTF-8. Errores con forma `{"detail": "<mensaje en español>"}` y el código HTTP correspondiente (los de
validación de Pydantic, `{"detail": [ … ]}` con 422). Fechas ISO (`2026-11-24`). Implementación:
`backend/app/main.py` (sin `/docs`, `/redoc` ni `/openapi.json`). Modelo de datos en `data-model.md`.

| Método | Ruta | Éxito | Errores |
|---|---|---|---|
| GET | `/health` | 200 | 503 si falta db o redis |
| GET | `/contenido` | 200 | 404 si el contenido no está cargado |
| GET | `/resumen` | 200 | 404 |
| GET | `/cumplimiento` | 200 | 404 |
| GET | `/casos` | 200 | 404 |
| POST | `/flujo/analizar` | 200 | 403 sin cabecera · 404 sin contenido · 422 texto o fecha inválidos · 429 límite |
| POST | `/evaluacion` | **202** `{id, estado}` | 403 · 404 · 429 · 503 cola |
| GET | `/evaluacion/ultima` | 200 | 404 si nunca hubo una completada |
| GET | `/evaluacion/{id}` | 200 | 404 (también si el id no es uuid) |
| GET | `/entregables` | 200 | |
| GET | `/entregables/archivo?ruta=…[&ver=1]` | 200 binario | 404 si la ruta no está en el catálogo o sale de la carpeta |
| POST | `/entregables/generar` | **202** `{paquete_id}` o `{paquete_id, reutilizado: true}` | 403 · 429 · 503 |
| GET | `/entregables/paquete/{id}` | 200 | 404 |
| GET | `/entregables/paquete/{id}/descargar` | 200 `application/zip` | 404 si no existe o no está listo · 410 si el ZIP ya no está |

**Cabeceras**: toda petición `POST` exige `X-Requested-With: portal-pulsofv` (si falta → 403 «Petición no
permitida»); el interceptor de `app.config.ts` la añade a toda llamada a `/api/`. CORS solo para los orígenes
de `CORS_ORIGINS` (en producción, el propio dominio; por defecto también `http://localhost:4200`), métodos
`GET` y `POST`. En Traefik: cuerpo limitado; tasa por IP de 20/s (ráfaga 60) en lecturas y de 60/min (ráfaga
10) en `POST`. Las descargas usan `Content-Disposition: attachment`; con `ver=1`, `inline`.

---

## GET `/health`

```json
{ "status": "ok", "db": true, "redis": true }
```

Con algún componente caído: `"status": "degradado"` y código 503. (El servidor local responde
`{"status": "ok", "db": "memoria", "redis": "inmediato"}`.)

## GET `/contenido`

El contenido de `pulsofv.contenido` **sin** `casos` (véase `/casos`), más `actualizado_en` y `canales`
(`{llamada, correo, formulario, visita}` con su nombre en español):

```json
{
  "portada": { "alumno": "Adonai Samael Hernández Mata", "profesora": "Adriana Cervantes Castillo", "fecha": "6 de diciembre de 2026", "…": "…" },
  "resumen": ["…", "…", "…"],
  "introduccion": ["…"], "problema": ["…"], "valor": "…",
  "lienzo": [ { "elemento": "Socios y proveedores", "texto": "…" } ],
  "herramientas_intro": "…",
  "herramientas": [ { "nombre": "Azure AI Speech", "tecnica": "Reconocimiento automático de voz", "categoria": "Reconocimiento automático de voz", "descripcion": "…" } ],
  "arquitectura_intro": "…", "flujo": ["…", "…", "…", "…", "…", "…"],
  "actores_flujo": ["[Sistema]", "[IA]", "[IA]", "[IA]", "[Persona]", "[Persona]"],
  "etica_intro": ["…"], "riesgos": [ { "riesgo": "…", "control": "…" } ],
  "regulacion": [ { "norma": "Obligaciones en México", "texto": "…" } ],
  "plan_intro": "…", "plan": [ { "etapa": "1. Diagnóstico y gobierno", "texto": "…" } ],
  "indicadores": [ { "nombre": "Sensibilidad del triage", "descripcion": "…" } ],
  "mejoras": ["…"], "conclusiones": ["…"], "referencias": ["Autor. (2026). *Título en cursiva*. https://example.org/…"],
  "enunciado": { "minimos": ["…"], "extension": "…", "fuera_de_alcance": "…", "rubrica": [ { "criterio": "C1", "descripcion": "…", "puntos": 1, "peso": 10 } ] },
  "parametros": { "plazo_grave_dias": 15, "dias_por_vencer": 3, "umbral_posible_evento": 0.7, "umbral_duda": 0.4, "umbral_duplicado": 0.75 },
  "canales": { "llamada": "Centro de contacto (llamada)", "correo": "Correo corporativo", "formulario": "Formulario web", "visita": "Aplicación de la fuerza de ventas" },
  "actualizado_en": "2026-12-06T…"
}
```

## GET `/resumen`

```json
{
  "portada": { "…": "…" }, "resumen": ["…"],
  "n_herramientas": 8, "n_pasos": 6, "n_referencias": 17, "n_casos": 12,
  "cumplimiento": { "cumplidos": 26, "total": 26 },
  "analisis": 0,
  "evaluacion": null
}
```

`analisis` es el número de filas de `pulsofv.analisis`. `evaluacion` es el objeto `metricas` de la última
evaluación completada, o `null`.

## GET `/cumplimiento`

Arreglo de requisitos calculados en el servidor (ver `checklists/requisitos.md`):

```json
[ { "id": "M.1", "criterio": "Mínimos", "texto": "Nombre y apellidos del estudiante", "cumplido": true,
    "aviso": false, "evidencia": "Adonai Samael Hernández Mata", "ruta": "/resumen" } ]
```

Ids: `M.1`–`M.12`, `C1.1`, `C1.2`, `C2.1`, `C2.2`, `C3.1`–`C3.3`, `C4.1`, `C4.2`, `C5.1`–`C5.4` y `P.1`. C5.2 puede devolver `cumplido: true`
con `aviso: true` para informar el formato de las tablas. El cuerpo y las referencias se comprueban a interlineado 1,5.

## GET `/casos`

Los 12 casos de muestra sintéticos, ordenados por `orden` y sin la etiqueta `esperado`. La recepción y las
fechas de calendario del texto se desplazan respecto al día del servidor (R11). Ejemplo al 6 de diciembre de 2026.

```json
[ { "id": "C01", "orden": 1, "canal": "llamada", "fecha_recepcion": "2026-11-24",
    "titulo": "Sarpullido después de un antibiótico (llamada de la paciente)", "texto": "Buenas tardes, le llamo porque …" } ]
```

## POST `/flujo/analizar`

Cuerpo (`PeticionFlujo`):

| Campo | Tipo | Regla |
|---|---|---|
| `texto` | string | obligatorio, 10 a 4000 caracteres |
| `canal` | string | `llamada` · `correo` (por defecto) · `formulario` · `visita` |
| `fecha_recepcion` | fecha ISO | opcional, hoy para un reporte propio. Una recepción futura de un reporte propio devuelve 422. |
| `caso_id` | string | opcional, `^C\d{2}$`. La muestra se identifica cuando coinciden texto, canal y, si se envía, fecha de la misma versión. |

La API reconoce la versión original y la publicada ese día. En ambos casos analiza la versión del día. Si
se edita el reporte, se conservan el texto y la fecha de entrada. La búsqueda de duplicados compara con
las muestras reubicadas recibidas hasta la fecha del análisis. Una muestra identificada se compara solo con
las muestras anteriores en orden.

Respuesta 200: el modelo de salida de `data-model.md` (`huella`, `entrada`, `campos`,
`resumen`, `pasos[10]`). Ejemplo abreviado:

```json
{
  "huella": "3f9a1c0b7e42",
  "version_reglas": "1.0",
  "entrada": { "canal": "llamada", "canal_nombre": "Centro de contacto (llamada)", "fecha_recepcion": "2026-11-24", "caracteres": 395, "palabras": 66 },
  "campos": { "paciente": { "iniciales": "M.G.", "edad": 34, "sexo": "F" },
              "notificador": { "rol": "paciente", "rol_etiqueta": "Paciente (autonotificación)", "contacto": true },
              "farmacos": [ { "nombre": "amoxicilina", "catalogado": true, "dosis": "500 mg", "frecuencia": "cada 8 horas",
                              "evidencia": { "texto": "amoxicilina", "inicio": 96, "fin": 107 } } ],
              "reacciones": [ { "termino": "erupcion cutanea", "termino_sugerido": "Rash", "aserto": "afirmada", "evidencia": { "texto": "erupción cutánea", "inicio": 50, "fin": 60 } } ],
              "fechas": [ { "fecha": "2026-11-20", "tipo": "inicio_farmaco", "origen": "explicita", "evidencia": { "texto": "2026-11-20", "inicio": 150, "fin": 173 } } ],
              "desenlace": "desconocido" },
  "resumen": { "veredicto_triage": "posible_evento", "puntaje_triage": 0.9, "hay_evento": true, "caso_valido": true,
               "criterios_faltantes": [], "grave": false, "nivel_gravedad": "no_grave", "posible_duplicado": false,
               "plazo_estado": "sin_plazo_individual", "fecha_limite": null, "prioridad": "media", "ruta": "bandeja",
               "requiere_revision_humana": true, "decision": "pendiente", "puntos_a_confirmar": ["…"] },
  "pasos": [ { "id": "recepcion", "fase": 1, "numero": "1", "titulo": "Recepción en la cola de entrada",
               "herramienta": "Conectores de canal y cola de entrada", "estado": "ok", "resumen": "…",
               "items": [ { "etiqueta": "Canal", "valor": "Centro de contacto (llamada)", "estado": "ok", "evidencia": null } ],
               "notas": ["…"], "texto_documento": "Los canales autorizados (centro de contacto, …", "actor_documento": "[Sistema]" } ]
}
```

`resumen.nivel_gravedad`: `no_grave` | `grave` | `mortal_o_amenaza_vital` | `no_aplica`. `resumen.plazo_estado`:
`en_plazo` | `por_vencer` | `vencido` | `sin_plazo_individual` | `no_aplica`. `resumen.prioridad`: `urgente` |
`alta` | `media` | `normal`. `resumen.ruta`: `bandeja` | `muestreo_descartes`. Cuando el triage dice
`sin_evento`, los pasos 4.1–4.5 llevan `estado: "omitido"` y `items` vacío. La evidencia pública se limita
a valores verificados o enmascarados. El plazo (`dias_plazo`, 15) es un parámetro de demostración que parte de la recepción. El paso 1 presenta el
día cero regulatorio como dato separado por confirmar. Si no se puede registrar el agregado anónimo, la respuesta se entrega igual.

## POST `/evaluacion`

Sin cuerpo. Crea la fila en `pulsofv.evaluaciones`, encola `pulsofv.evaluar_muestra` y responde 202:

```json
{ "id": "7b0c…", "estado": "pendiente" }
```

Si la cola no está disponible: la fila queda en `error` y la API responde 503 «La cola de trabajos no está
disponible».

## GET `/evaluacion/ultima` · GET `/evaluacion/{id}`

```json
{ "id": "7b0c…", "estado": "completada", "error": null, "duracion_ms": 12,
  "creado_en": "…", "completado_en": "…",
  "resultado": {
    "total_casos": 12,
    "metricas": { "sensibilidad_triage": { "aciertos": 10, "total": 10, "razon": 1.0 },
                  "especificidad_triage": { "aciertos": 1, "total": 1, "razon": 1.0 },
                  "criterios_minimos": { "aciertos": 12, "total": 12, "razon": 1.0 },
                  "gravedad": { "…": "…" }, "duplicados": { "…": "…" }, "exactitud_por_campo": { "…": "…" } },
    "campos": { "edad": { "…": "…" }, "sexo": { "…": "…" }, "farmacos": { "…": "…" }, "reacciones": { "…": "…" } },
    "casos": [ { "id": "C01", "titulo": "…", "esperado": { "…": "…" }, "obtenido": { "…": "…" }, "aciertos": { "evento": true } } ],
    "nota": "Medición del simulador de demostración sobre casos sintéticos: no es el desempeño de un sistema real ni un resultado del piloto. …",
    "duracion_ms": 12 } }
```

Mientras corre, `estado` es `pendiente` y `resultado` es `null`. (Los números del ejemplo son solo de forma.)

## GET `/entregables`

```json
{
  "archivos": [ { "ruta": "documento/Actividad1_Individual_HernandezMata_Adonai.pdf", "nombre": "Documento de la actividad (PDF)",
                  "tipo": "PDF", "criterio": "Entrega", "detalle": "…", "bytes": 425188, "sha256": "…" } ],
  "total_bytes": 0,
  "entrega": { "ruta": "documento/…_Entrega.zip", "tipo": "Paquete", "bytes": 0, "sha256": "…",
               "contenido": [ { "nombre": "LEEME.md", "bytes": 0 } ], "leeme": "# Actividad 1 individual — …" },
  "ultimo_paquete": null,
  "recientes": []
}
```

`entrega` se lee del propio ZIP de entrega (lista de archivos y `LEEME.md`).

## GET `/entregables/archivo?ruta=…[&ver=1]`

Descarga (o muestra en línea con `ver=1`) un archivo del catálogo. Solo se sirven rutas registradas en
`pulsofv.entregables` y que no salgan de la carpeta de entregables; si no → 404 «Archivo no encontrado».

## POST `/entregables/generar`

Sin cuerpo. Si ya hay un paquete en curso (pendiente de menos de 2 minutos) o el último completado es
posterior al catálogo desplegado, lo reutiliza:

```json
{ "paquete_id": "c1d2…", "reutilizado": true }
```

Si no, crea la fila, encola `pulsofv.generar_entregable` y responde 202 `{ "paquete_id": "…" }`. Cola caída →
503.

## GET `/entregables/paquete/{id}` · GET `/entregables/paquete/{id}/descargar`

```json
{ "id": "…", "estado": "completada", "archivo": "PulsoFV_Actividad1_HernandezMata_20261206-120000_c1d2e3f4.zip",
  "n_archivos": 0, "bytes": 0, "sha256": "…", "error": null, "creado_en": "…", "completado_en": "…" }
```

`/descargar` entrega el ZIP (`application/zip`) con `MANIFIESTO_SHA256.txt` dentro de `PulsoFV_Actividad1/`.
Paquete inexistente o no completado → 404; ZIP ya purgado del volumen → 410 «El archivo del paquete ya no
está en el servidor; genera uno nuevo».
