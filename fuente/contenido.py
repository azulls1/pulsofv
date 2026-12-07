# -*- coding: utf-8 -*-
"""Contenido único de la Actividad 1 individual (IACC). De aquí salen el .docx, el .pdf y la semilla del portal.
Editar este archivo y correr construir.py."""

PORTADA = {
    "universidad": "Universidad Internacional de La Rioja (UNIR) México",
    "programa": "Maestría en Inteligencia Artificial",
    "asignatura": "Inteligencia Artificial y Computación Cognitiva",
    "actividad": "Actividad 1 individual. Propuesta de caso de uso: inteligencia artificial aplicada a negocio",
    "titulo": "Pulso FV: farmacovigilancia asistida por inteligencia artificial",
    "subtitulo": ("Detección, estructuración y priorización de sospechas de reacciones adversas a medicamentos "
                  "a partir de comunicaciones no estructuradas en un laboratorio farmacéutico"),
    "alumno": "Adonai Samael Hernández Mata",
    "profesora": "Adriana Cervantes Castillo",
    "fecha": "6 de diciembre de 2026",
    "aviso": ("Documento académico de propuesta a nivel de negocio y de arquitectura. No incluye implementación, "
              "prueba de concepto, análisis financiero ni planificación detallada de recursos."),
}

RESUMEN = [
    ("Un laboratorio farmacéutico que comercializa medicamentos en México está obligado a recibir, evaluar y notificar "
     "las sospechas de reacciones adversas de sus productos (Secretaría de Salud, 2017). Esas sospechas llegan como "
     "texto y voz no estructurados: llamadas al centro de atención, correos de médicos y pacientes, formularios web y "
     "comentarios de los representantes médicos. Hoy un equipo pequeño las lee una por una, identifica los casos "
     "válidos, transcribe sus datos a la base de seguridad y codifica los términos médicos. Con el volumen "
     "creciente, el riesgo es doble: casos que se reconocen tarde y se notifican fuera de plazo, y especialistas que "
     "dedican su tiempo a capturar datos en lugar de evaluar la seguridad del paciente."),
    ("La propuesta, Pulso FV, usa servicios de inteligencia artificial (IA) disponibles en el mercado para hacer el "
     "trabajo mecánico de esa cadena: transcribir las llamadas, ocultar los datos personales innecesarios, detectar las "
     "comunicaciones que probablemente contienen un evento adverso, extraer medicamento, síntomas, dosis y fechas, "
     "proponer un borrador de caso con su codificación MedDRA sugerida y ordenar la bandeja por gravedad y por plazo. "
     "Se apoya en Azure AI Speech, Azure AI Language, Azure OpenAI, una base de seguridad comercial y Power BI."),
    ("La decisión sigue siendo humana: ningún caso se notifica sin la revisión de un especialista de "
     "farmacovigilancia; lo que el sistema marca como «sin evento» no se borra y un muestreo humano periódico "
     "verifica que no se esté perdiendo ningún caso. Cada sugerencia queda registrada con el fragmento de texto que la "
     "justifica. La propuesta trata los datos de salud como datos personales sensibles (Ley Federal de Protección de "
     "Datos Personales en Posesión de los Particulares [LFPDPPP], 2025), se valida como sistema computarizado "
     "regulado y sigue los principios de riesgo, explicabilidad y gobierno del informe sobre IA en farmacovigilancia "
     "(Council for International Organizations of Medical Sciences [CIOMS], 2025). Su valor se medirá contra una "
     "línea base del proceso actual, sin prometer cifras antes del piloto."),
]

INTRODUCCION = [
    ("La farmacovigilancia es el conjunto de actividades destinadas a detectar, evaluar, comprender y prevenir los "
     "efectos adversos de los medicamentos una vez que están en el mercado. Los ensayos clínicos se hacen con un número "
     "limitado de pacientes y durante un tiempo limitado; muchas reacciones raras, tardías o propias de poblaciones "
     "concretas solo aparecen con el uso masivo. Por eso la regulación traslada al titular del registro sanitario la "
     "obligación de vigilar sus productos durante todo su ciclo de vida."),
    ("En México esa obligación está en la NOM-220-SSA1-2016, publicada en el Diario Oficial de la Federación el 19 de "
     "julio de 2017 (Secretaría de Salud, 2017) y modificada el 30 de septiembre de 2020 (Secretaría de Salud, 2020), "
     "que regula la operación de la farmacovigilancia y la notificación al Centro Nacional de Farmacovigilancia de la "
     "COFEPRIS. En el plano internacional, la guía ICH E2D(R1) (International Council for Harmonisation of Technical "
     "Requirements for Pharmaceuticals for Human Use [ICH], 2025) define qué es un informe individual de seguridad "
     "(ICSR) válido: un paciente identificable, un notificador identificable, al menos un medicamento sospechoso y al "
     "menos un evento adverso. Si falta alguno, el caso no es notificable todavía, pero exige seguimiento."),
    ("El caso de uso se sitúa en el área de farmacovigilancia de un laboratorio farmacéutico mediano con presencia "
     "nacional, un portafolio de medicamentos de prescripción y de venta libre, un centro de atención telefónica y una "
     "fuerza de ventas que visita médicos. La empresa es hipotética. El alcance se limita a la entrada de casos (de la "
     "comunicación recibida al borrador de caso revisado); la evaluación médica de causalidad, la detección de señales "
     "y la notificación siguen en manos del equipo, aunque el diseño las deja preparadas para fases posteriores."),
]

PROBLEMA = [
    ("El problema de negocio no es la falta de información, sino su forma. Casi todo lo que recibe "
     "el área llega como lenguaje natural: una paciente que llama porque le salió un sarpullido después de tomar un "
     "antibiótico, un médico que escribe que dos de sus pacientes tuvieron mareo con una nueva presentación, un "
     "comentario anotado por un representante médico tras una visita. Muchas de esas comunicaciones no son casos "
     "(son dudas de precio, de disponibilidad o de dosis), y las que sí lo son mezclan datos relevantes con datos "
     "personales que no deberían circular."),
    ("El proceso manual tiene cuatro puntos débiles. Primero, el reconocimiento: una sospecha escondida en un correo "
     "comercial puede pasar inadvertida. Segundo, el tiempo: los plazos de notificación se cuentan en días naturales a "
     "partir del «día cero», el día en que el responsable de notificar tiene conocimiento del caso (Secretaría de "
     "Salud, 2017, 2020); una comunicación que espera sin leerse consume plazo. Tercero, la consistencia: dos "
     "especialistas pueden codificar el mismo síntoma con términos MedDRA distintos. Cuarto, el costo de oportunidad: "
     "el tiempo de los profesionales de la salud se consume en transcribir. El problema que resuelve la IA es reducir "
     "el tiempo y la variabilidad entre que llega una comunicación y que un especialista tiene delante un caso "
     "estructurado, completo y priorizado, con la menor pérdida posible de sospechas (se medirá como la sensibilidad "
     "del triage)."),
]

VALOR = (
    "La propuesta de valor es convertir comunicaciones no estructuradas en casos estructurados, priorizados y "
    "trazables, para que el especialista evalúe en lugar de capturar. La IA cambia de forma distinta cada eslabón de la "
    "cadena de valor de la farmacovigilancia. En la recepción aporta más: transcribe, filtra, oculta datos personales, "
    "extrae y estructura. En la evaluación asiste: presenta el caso con evidencia resaltada, codificación sugerida y "
    "prioridad, pero el juicio de causalidad y de gravedad sigue siendo del especialista. En la notificación solo "
    "prepara: la base de seguridad genera el informe E2B(R3) (ICH, s. f.; Oracle, 2026), que se envía con aprobación "
    "humana. Para el laboratorio, significa más holgura en los plazos regulatorios y evidencia auditable de cada "
    "decisión; para quien notifica, una atención más rápida. Son beneficios esperados, que el piloto comprobará "
    "frente a la línea base."
)

# Lienzo del caso de uso (los siete elementos que pide el enunciado)
LIENZO = [
    ("Socios y proveedores",
     "Proveedor de nube y de servicios de IA (Microsoft Azure); proveedor de la base de seguridad (p. ej. Oracle Argus "
     "Safety o equivalente); MSSO de MedDRA (licencia del diccionario); proveedor del centro de contacto; Calidad, TI, "
     "Jurídico y Privacidad; COFEPRIS como autoridad receptora."),
    ("Actividades principales",
     "Ingestar y transcribir comunicaciones; ocultar datos personales; clasificar si hay una posible reacción adversa; "
     "extraer entidades clínicas; proponer el borrador de caso y su codificación; priorizar por gravedad y plazo; "
     "revisar y decidir; medir el desempeño y recalibrar los modelos."),
    ("Recursos y herramientas de IA",
     "Azure AI Speech; Azure AI Language (datos personales, clasificación personalizada, Text Analytics for health); "
     "Azure OpenAI con salida estructurada; Azure Machine Learning; histórico de casos evaluados para entrenar y "
     "evaluar; especialistas de farmacovigilancia."),
    ("Propuesta de valor añadido por la IA",
     "Cada comunicación queda clasificada y trazada; las que el triage marca como posible evento llegan "
     "estructuradas, con evidencia resaltada, codificación sugerida y prioridad por gravedad y plazo; la decisión "
     "humana queda registrada y auditable."),
    ("Clientes y usuarios",
     "Usuarios: especialistas y responsable sanitario de farmacovigilancia, Calidad y Asuntos Regulatorios. "
     "Beneficiarios: pacientes, médicos y farmacéuticos que notifican; la autoridad sanitaria, que recibe casos más "
     "completos y a tiempo."),
    ("Canales de implementación",
     "Bandeja de trabajo en la base de seguridad; conectores con el correo, el centro de contacto, el formulario web y "
     "la aplicación de la fuerza de ventas; tablero en Power BI; alertas por canales internos aprobados."),
    ("Experiencia del cliente",
     "Quien notifica recibe acuse inmediato y, si faltan datos, una solicitud de seguimiento precisa en lugar de un "
     "cuestionario genérico: el sistema la prepara y el especialista la revisa y la envía. El especialista revisa "
     "casos prellenados con evidencia, acepta, corrige o rechaza, y su corrección mejora el sistema."),
]

HERRAMIENTAS_INTRO = (
    "La solución se construye con servicios comerciales de la nube y con productos de mercado de la propia industria, "
    "no con desarrollos a medida (Universidad Internacional de La Rioja [UNIR], 2026): el trabajo propio es integrar, "
    "etiquetar datos y validar. Se toma Microsoft Azure como referencia porque reúne voz, lenguaje clínico en español, "
    "modelos de lenguaje y gobierno de modelos en una sola plataforma; AWS o Google Cloud serían una alternativa "
    "válida. La región, la versión y la fecha de soporte de cada servicio se fijan en la validación del sistema. La "
    "tabla 2 indica la técnica de IA de cada servicio y por qué se eligió."
)

HERRAMIENTAS = [
    ("Azure AI Speech", "Reconocimiento automático de voz",
     "Transcribe las llamadas en español, con marcas de tiempo. Se elige porque admite español de México "
     "(Microsoft, s. f.-c)."),
    ("Azure AI Language: PII", "Extracción de entidades (datos personales)",
     "Detecta y oculta nombres, teléfonos y direcciones innecesarios. Se elige para minimizar datos antes de que los "
     "vea otro modelo (Microsoft, s. f.-e)."),
    ("Azure AI Language: clasificación personalizada", "Clasificación supervisada de texto",
     "Entrenada con el histórico etiquetado, propone «posible evento» o «sin evento» con umbral ajustable. Se elige "
     "por aprender el criterio del equipo. Anuncia su retiro el 31 de marzo de 2029: se migrará a Microsoft Foundry "
     "(Microsoft, s. f.-d)."),
    ("Text Analytics for health", "Extracción de entidades y relaciones (PLN clínico)",
     "Extrae medicamentos, dosis, síntomas y fechas, con relaciones y aserciones (negación, duda). Se elige por ser un "
     "modelo clínico ya entrenado que admite español (Microsoft, s. f.-g)."),
    ("Azure OpenAI (salida estructurada)", "Modelo de lenguaje con salida estructurada",
     "Arma el borrador con los cuatro criterios mínimos y el texto fuente de cada campo. Se elige porque la salida "
     "estructurada fija un formato que la base recibe (Microsoft, s. f.-a)."),
    ("Diccionario MedDRA (licencia MSSO)", "Terminología controlada (no es un modelo)",
     "Valida los términos sugeridos contra el diccionario oficial de la ICH; el modelo propone, el diccionario "
     "decide (MedDRA Maintenance and Support Services Organization [MSSO], s. f.)."),
    ("Base de seguridad (Oracle Argus Safety o equivalente)", "Sistema de registro (reglas, sin IA)",
     "Aloja el caso, la revisión y los informes E2B(R3), el formato que exige la NOM-220; es donde decide el "
     "especialista (Secretaría de Salud, 2017; Oracle, 2026)."),
    ("Azure Machine Learning y Power BI", "Gestión de modelos y analítica visual",
     "El primero versiona y monitorea modelos y deriva (Microsoft, s. f.-b); el tablero muestra volumen, plazos y "
     "precisión (Microsoft, s. f.-f)."),
]

ARQUITECTURA_INTRO = (
    "El recorrido de una comunicación, desde que llega hasta que un especialista decide, se describe en seis pasos y "
    "se resume en la figura 1, que sigue a la lista. La etiqueta de cada paso indica quién actúa: [IA], la inteligencia artificial; "
    "[Sistema], el sistema con reglas fijas; [Persona], un especialista. La arquitectura separa canales, "
    "procesamiento con IA, decisión humana y gobierno, para que cada servicio pueda sustituirse sin rehacer el resto "
    "y para que nada se notifique sin revisión."
)

FLUJO = [
    ("[Sistema]", "Los canales autorizados (centro de contacto, correo, formulario web y aplicación de la fuerza de "
     "ventas) depositan cada comunicación en una cola de entrada con su fecha y hora de recepción, que se sella antes "
     "de transcribir nada: es el día cero de los plazos."),
    ("[IA]", "Las llamadas se transcriben y todo el texto pasa por la detección de datos personales: se conservan solo "
     "los datos mínimos del caso (iniciales, edad, sexo) y el original queda cifrado y con acceso restringido."),
    ("[IA]", "El clasificador propone si hay una posible reacción adversa; con duda, el mensaje va a la bandeja, porque "
     "el umbral prioriza no perder casos aunque aumenten las revisiones. Lo marcado «sin evento» no se borra: pasa a un "
     "muestreo humano periódico que mide los casos que el clasificador dejó pasar."),
    ("[IA]", "Text Analytics for health extrae entidades y relaciones; el modelo de lenguaje arma el borrador de caso, "
     "sugiere términos MedDRA que se validan contra el diccionario y calcula la prioridad por gravedad y plazo."),
    ("[Persona]", "Un control del sistema marca posibles duplicados (NOM-220, punto 8.1.13.2). El especialista revisa el "
     "caso en la base de seguridad con la evidencia resaltada, investiga los duplicados sospechosos; acepta, corrige o "
     "rechaza, y solo él lo envía a evaluación médica y a notificación. Cada decisión y corrección se registra."),
    ("[Persona]", "El comité de gobierno aprueba el reentrenamiento controlado de los modelos con las correcciones y con "
     "los resultados del muestreo; el tablero vigila plazos, precisión, sensibilidad y deriva."),
]

ETICA_INTRO = [
    ("Obligan en México la NOM-220 y su modificación de 2020 (Secretaría de Salud, 2017, 2020), que asignan al titular "
     "del registro y a su responsable sanitario la evaluación y la notificación de los casos: la IA asiste y la persona "
     "decide. Su base es la Ley General de Salud, que exige la farmacovigilancia tras el registro sanitario (art. 222) y "
     "un responsable de ella en los establecimientos que procesan medicamentos (art. 259) (Ley General de Salud, 1984). "
     "Obliga también la LFPDPPP (2025): el estado de salud es un dato sensible (art. 2, fracc. VI) que por regla exige "
     "consentimiento expreso y por escrito (art. 8) y aviso de privacidad (arts. 14 y 15). La excepción aplicable es el "
     "artículo 9, fracción I: no se requiere consentimiento cuando una disposición jurídica lo dispone, y notificar las "
     "sospechas de reacciones adversas es una obligación de la NOM-220. El fundamento para recibir y notificar un caso "
     "es, entonces, esa obligación y no el consentimiento; el envío a la autoridad se apoya además en el art. 36, "
     "fracc. V. La excepción no cubre usos adicionales, como reentrenar modelos, que se harían con datos disociados "
     "(art. 9, fracc. III) o con otro fundamento. Rigen además la finalidad, la proporcionalidad y la seguridad (arts. "
     "11, 12 y 18): los modelos usan texto seudonimizado y el contrato con el proveedor prohíbe entrenar sus modelos "
     "con estos datos."),
    ("Como la solución forma parte de un proceso regulado, se valida como sistema computarizado con un enfoque de "
     "riesgo y se garantiza la integridad de los datos con registros de auditoría inalterables. Son marcos voluntarios "
     "o de referencia, no leyes vigentes en México: GAMP 5 (International Society for Pharmaceutical Engineering "
     "[ISPE], 2022), el marco de riesgos de la IA del NIST (Tabassi, 2023), las pautas éticas de la OMS (World Health "
     "Organization [WHO], 2021) y el informe CIOMS XIV (CIOMS, 2025). El Reglamento (UE) 2024/1689 sobre IA "
     "(Reglamento (UE) 2024/1689, 2024) solo aplicaría si el laboratorio opera en Europa, donde añadiría obligaciones "
     "de transparencia y supervisión humana. La tabla 3 resume los riesgos principales y sus controles."),
]

RIESGOS = [
    ("Un caso real se clasifica como «sin evento» y nunca se revisa",
     "Umbral orientado a sensibilidad; muestreo humano periódico de los descartes; ningún mensaje se borra."),
    ("El modelo de lenguaje inventa un dato que no está en el texto",
     "Cada campo cita su fragmento fuente; los campos sin evidencia quedan vacíos; codificación validada contra MedDRA."),
    ("Sesgos por regionalismos, lenguaje coloquial o poblaciones poco representadas",
     "Evaluación desagregada por canal, región y tipo de notificador; ampliación del conjunto de entrenamiento."),
    ("Instrucciones maliciosas escondidas en un correo (inyección de instrucciones)",
     "El texto recibido se trata como dato, nunca como orden; el modelo no tiene acceso a acciones externas."),
    ("Exposición o uso secundario de datos de salud",
     "Seudonimización, cifrado, mínimo privilegio, región contratada y prohibición contractual de entrenamiento."),
    ("Confianza excesiva del revisor en la sugerencia",
     "La evidencia se muestra junto a la sugerencia; indicadores de aceptación sin cambios; auditorías de calidad."),
]

PLAN_INTRO = (
    "La implantación avanza por etapas, cada una solo cuando la anterior demuestra su valor; no se fijan fechas, "
    "costos ni equipos, porque quedan fuera del alcance."
)

PLAN = [
    ("1. Diagnóstico y gobierno",
     "Canales y volúmenes, línea base del proceso actual (tiempo a caso, casos fuera de plazo, variabilidad de "
     "codificación), evaluación de impacto en privacidad y comité de gobierno."),
    ("2. Datos y modelos",
     "Histórico de casos seudonimizado y etiquetado; entrenamiento del clasificador y pruebas del borrador fuera de "
     "producción, con sensibilidad, precisión y exactitud por campo."),
    ("3. Piloto en paralelo",
     "El sistema sugiere y el equipo trabaja como hoy; se comparan ambos resultados sin afectar la notificación."),
    ("4. Operación asistida validada",
     "Tras la validación del sistema computarizado, la bandeja priorizada es el flujo de trabajo, con revisión humana "
     "obligatoria y monitoreo continuo."),
    ("5. Mejora continua",
     "Reentrenamientos controlados, nuevos canales, migración de servicios que se retiren y revisión anual del gobierno."),
]

INDICADORES = [
    ("Sensibilidad del triage", "Proporción de casos reales que el sistema marca como posibles eventos"),
    ("Tiempo a caso estructurado", "Horas entre la recepción y el caso listo para revisión"),
    ("Cumplimiento de plazos", "Casos graves notificados dentro del plazo"),
    ("Exactitud por campo", "Campos del borrador aceptados sin corrección"),
]

MEJORAS = [
    "Detección de señales sobre la base acumulada con análisis de desproporcionalidad y apoyo de modelos.",
    "Revisión asistida de literatura científica y de fuentes digitales autorizadas.",
    "Envío automático, con autorización y firma del responsable, del informe E2B(R3) que ya genera la base de "
    "seguridad y de las solicitudes de seguimiento al notificador cuando faltan criterios mínimos.",
]

CONCLUSIONES = [
    ("La farmacovigilancia es un caso de uso adecuado para la IA aplicada a negocio: el insumo es lenguaje natural en "
     "volumen creciente, el proceso tiene reglas claras (los cuatro criterios mínimos, la codificación MedDRA, los "
     "plazos) y el costo de equivocarse por omisión es alto. Las tecnologías necesarias ya existen como servicios "
     "comerciales: la propuesta integra, no investiga."),
    ("El diseño se sostiene en tres decisiones. La IA no decide: propone, estructura y prioriza, y el especialista "
     "conserva la responsabilidad regulatoria. Todo es trazable: cada sugerencia muestra su evidencia y cada decisión "
     "queda registrada. Y el valor se demuestra, no se promete: el piloto en paralelo y la línea base permiten saber "
     "si la herramienta mejora los plazos y la consistencia con una sensibilidad medida y vigilada. Con esos límites, "
     "la IA libera al equipo de la captura y la transcripción para que dedique su criterio clínico a proteger al "
     "paciente."),
]

REFERENCIAS = [
    "Council for International Organizations of Medical Sciences. (2025). *Artificial intelligence in pharmacovigilance: "
    "Report of the CIOMS Working Group XIV*. https://doi.org/10.56759/cdob6397",
    "International Council for Harmonisation of Technical Requirements for Pharmaceuticals for Human Use. (s. f.). "
    "*ICH E2B(R3) implementation guide and Q&A*. Recuperado el 6 de diciembre de 2026 de "
    "https://ich.org/guidelines-products/estri/ich-e2br3-implementation-guide-and-qa/",
    "International Council for Harmonisation of Technical Requirements for Pharmaceuticals for Human Use. (2025). "
    "*ICH harmonised guideline: Post-approval safety data: Definitions and standards for management and reporting of "
    "individual case safety reports E2D(R1)*. https://database.ich.org/sites/default/files/"
    "ICH_E2D(R1)_Step4_FinalGuideline_2025_0819.pdf",
    "International Society for Pharmaceutical Engineering. (2022). *GAMP 5 guide: A risk-based approach to compliant "
    "GxP computerized systems* (2.ª ed.). ISPE.",
    "Ley Federal de Protección de Datos Personales en Posesión de los Particulares. (2025, 20 de marzo). *Diario "
    "Oficial de la Federación*. https://dof.gob.mx/nota_detalle.php?codigo=5752569&fecha=20/03/2025",
    "Ley General de Salud. (1984, 7 de febrero). *Diario Oficial de la Federación*. Última reforma: 15 de enero de "
    "2026. https://www.diputados.gob.mx/LeyesBiblio/pdf/LGS.pdf",
    "MedDRA Maintenance and Support Services Organization. (s. f.). *MedDRA*. Recuperado el 6 de diciembre de 2026 de "
    "https://www.meddra.org/",
    "Microsoft. (s. f.-a). *How to use structured outputs with Azure OpenAI in Microsoft Foundry Models*. Microsoft "
    "Learn. Recuperado el 6 de diciembre de 2026 de "
    "https://learn.microsoft.com/azure/ai-services/openai/how-to/structured-outputs",
    "Microsoft. (s. f.-b). *What is Azure Machine Learning?* Microsoft Learn. Recuperado el 6 de diciembre de 2026 de "
    "https://learn.microsoft.com/azure/machine-learning/overview-what-is-azure-machine-learning",
    "Microsoft. (s. f.-c). *What is Azure Speech?* Microsoft Learn. Recuperado el 6 de diciembre de 2026 de "
    "https://learn.microsoft.com/azure/ai-services/speech-service/overview",
    "Microsoft. (s. f.-d). *What is custom text classification?* Microsoft Learn. Recuperado el 6 de diciembre de "
    "2026 de https://learn.microsoft.com/azure/ai-services/language-service/custom-text-classification/overview",
    "Microsoft. (s. f.-e). *What is PII detection in Azure Language?* Microsoft Learn. Recuperado el 6 de diciembre "
    "de 2026 de https://learn.microsoft.com/azure/ai-services/language-service/personally-identifiable-information/overview",
    "Microsoft. (s. f.-f). *What is Power BI?* Microsoft Learn. Recuperado el 6 de diciembre de 2026 de "
    "https://learn.microsoft.com/power-bi/fundamentals/power-bi-overview",
    "Microsoft. (s. f.-g). *What is Text analytics for health in Azure Language?* Microsoft Learn. Recuperado el 6 de "
    "diciembre de 2026 de https://learn.microsoft.com/azure/ai-services/language-service/text-analytics-for-health/overview",
    "Oracle. (2026). *Oracle Life Sciences Argus Interchange user's guide: Release 2026.1.01* (G45994-01). "
    "https://docs.oracle.com/en/industries/life-sciences/argus-safety/2026.1.01/aeoba/"
    "oracle-life-sciences-argus-interchange-users-guide.pdf",
    "Reglamento (UE) 2024/1689 del Parlamento Europeo y del Consejo, de 13 de junio de 2024, por el que se establecen "
    "normas armonizadas en materia de inteligencia artificial. (2024, 12 de julio). *Diario Oficial de la Unión Europea*, L 2024/1689. https://eur-lex.europa.eu/eli/reg/2024/1689/oj/spa",
    "Secretaría de Salud. (2017, 19 de julio). Norma Oficial Mexicana NOM-220-SSA1-2016, Instalación y operación de la "
    "farmacovigilancia. *Diario Oficial de la Federación*. https://dof.gob.mx/nota_detalle.php?codigo=5490830&fecha=19/07/2017",
    "Secretaría de Salud. (2020, 30 de septiembre). Modificación a la Norma Oficial Mexicana NOM-220-SSA1-2016, "
    "Instalación y operación de la farmacovigilancia. *Diario Oficial de la Federación*. "
    "https://dof.gob.mx/nota_detalle.php?codigo=5601541&fecha=30/09/2020",
    "Tabassi, E. (2023). *Artificial intelligence risk management framework (AI RMF 1.0)* (NIST AI 100-1). National "
    "Institute of Standards and Technology. https://doi.org/10.6028/NIST.AI.100-1",
    "Universidad Internacional de La Rioja. (2026). *Inteligencia Artificial y Computación Cognitiva: Temas 2 y 3* "
    "[Material de la asignatura]. UNIR México.",
    "World Health Organization. (2021). *Ethics and governance of artificial intelligence for health: WHO guidance*. "
    "https://www.who.int/publications/i/item/9789240029200",
]
