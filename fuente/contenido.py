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
     "las sospechas de reacciones adversas de sus productos (NOM-220-SSA1-2016). Esas sospechas llegan sobre todo como "
     "texto y voz no estructurados: llamadas al centro de atención, correos de médicos y pacientes, formularios web y "
     "comentarios que recogen los representantes médicos. Hoy un equipo pequeño las lee una por una, identifica si "
     "contienen un caso válido, transcribe los datos a la base de seguridad y codifica los términos médicos. Con el "
     "volumen creciente, el riesgo es doble: casos que se reconocen tarde y se notifican fuera de plazo, y especialistas "
     "que dedican la mayor parte de su tiempo a capturar datos en lugar de evaluar la seguridad del paciente."),
    ("La propuesta, Pulso FV, usa servicios de inteligencia artificial disponibles en el mercado para hacer el trabajo "
     "mecánico de esa cadena: transcribir las llamadas, ocultar los datos personales innecesarios, detectar las "
     "comunicaciones que probablemente contienen un evento adverso, extraer medicamento, síntomas, dosis y fechas, "
     "proponer un borrador de caso con su codificación MedDRA sugerida y ordenar la bandeja por gravedad y por plazo. "
     "Se apoya en Azure AI Speech, Azure AI Language (detección de datos personales, clasificación personalizada y "
     "Text Analytics for health, que admite español), un modelo de lenguaje de Azure OpenAI con salida estructurada, "
     "una base de seguridad comercial y Power BI para el seguimiento."),
    ("La decisión sigue siendo humana: ningún caso se notifica ni se descarta sin la revisión de un especialista de "
     "farmacovigilancia, y cada sugerencia queda registrada con el fragmento de texto que la justifica. La propuesta "
     "trata los datos de salud como datos personales sensibles (LFPDPPP), se valida como sistema computarizado "
     "regulado y sigue los principios de riesgo, explicabilidad y gobierno del informe CIOMS XIV sobre IA en "
     "farmacovigilancia. Su valor se medirá contra una línea base del proceso actual, sin prometer cifras antes "
     "del piloto."),
]

INTRODUCCION = [
    ("La farmacovigilancia es el conjunto de actividades destinadas a detectar, evaluar, comprender y prevenir los "
     "efectos adversos de los medicamentos una vez que están en el mercado. Los ensayos clínicos se hacen con miles de "
     "pacientes durante un tiempo limitado; muchas reacciones raras, tardías o propias de poblaciones concretas solo "
     "aparecen cuando el medicamento lo usan cientos de miles de personas. Por eso la regulación traslada al titular "
     "del registro sanitario la obligación de vigilar sus productos durante todo su ciclo de vida."),
    ("En México esa obligación está en la NOM-220-SSA1-2016 (Secretaría de Salud, 2017), publicada en el Diario Oficial de la Federación el 19 de "
     "julio de 2017, que regula la instalación y operación de la farmacovigilancia y la notificación al Centro Nacional "
     "de Farmacovigilancia de la COFEPRIS. En el plano internacional, la guía ICH E2D(R1) (International Council for Harmonisation, 2025) define "
     "qué es un informe individual de seguridad (ICSR) válido: un paciente identificable, un notificador "
     "identificable, al menos un medicamento sospechoso y al menos un evento adverso. Si falta cualquiera de los "
     "cuatro, el caso no es notificable todavía, pero exige seguimiento."),
    ("El caso de uso se sitúa en el área de farmacovigilancia de un laboratorio farmacéutico mediano con presencia "
     "nacional, un portafolio de medicamentos de prescripción y de venta libre, un centro de atención telefónica y una "
     "fuerza de ventas que visita médicos. La empresa es hipotética y la propuesta no usa información de ninguna "
     "organización real. El alcance se limita a la entrada de casos (de la comunicación recibida al borrador de caso "
     "revisado); la evaluación médica de causalidad, la detección de señales y la notificación siguen en manos del "
     "equipo, aunque el diseño las deja preparadas para fases posteriores."),
]

PROBLEMA = [
    ("El problema de negocio no es la falta de información, sino su forma. Casi todo lo que recibe "
     "el área llega como lenguaje natural: una paciente que llama porque le salió un sarpullido después de tomar un "
     "antibiótico, un médico que escribe que dos de sus pacientes tuvieron mareo con una nueva presentación, un "
     "comentario anotado por un representante médico al final de una visita. Muchas de esas comunicaciones no son "
     "casos (son dudas de precio, de disponibilidad o de dosis), y las que sí lo son mezclan datos relevantes con datos "
     "personales que no deberían circular."),
    ("El proceso manual tiene cuatro puntos débiles. Primero, el reconocimiento: una sospecha escondida en un correo "
     "comercial puede pasar inadvertida. Segundo, el tiempo: los plazos de notificación de los casos graves se cuentan "
     "en días naturales desde que la empresa conoce el caso, no desde que alguien lo lee. Tercero, la consistencia: dos "
     "especialistas pueden codificar el mismo síntoma con términos MedDRA distintos. Cuarto, el costo de oportunidad: "
     "el tiempo de los profesionales de la salud se consume en transcribir. El problema que resuelve la IA es reducir "
     "el tiempo y la variabilidad entre que llega una comunicación y que un especialista tiene delante un caso "
     "estructurado, completo y priorizado, sin perder ninguna sospecha en el camino."),
]

VALOR = (
    "La propuesta de valor es convertir comunicaciones no estructuradas en casos estructurados, priorizados y "
    "trazables, para que el especialista dedique su tiempo a evaluar y no a capturar. Para el laboratorio significa "
    "cumplir con más holgura los plazos regulatorios, tener evidencia auditable de cada decisión y detectar antes los "
    "problemas de seguridad de sus productos. Para el paciente y el médico que notifican significa una atención más "
    "rápida y un seguimiento más oportuno. Los beneficios son esperados y se comprobarán en el piloto frente a la línea "
    "base; no se presentan como resultados."
)

# Lienzo del caso de uso (los siete elementos que pide el enunciado)
LIENZO = [
    ("Socios y proveedores",
     "Proveedor de nube y de servicios de IA (Microsoft Azure); proveedor de la base de seguridad (p. ej. Oracle Argus "
     "Safety o equivalente); MSSO de MedDRA (licencia del diccionario); proveedor del centro de contacto; áreas "
     "internas de Calidad, TI, Jurídico y Privacidad; COFEPRIS como autoridad receptora."),
    ("Actividades principales",
     "Ingestar y transcribir comunicaciones; ocultar datos personales innecesarios; clasificar si hay una posible "
     "reacción adversa; extraer entidades clínicas; proponer el borrador de caso y su codificación; priorizar por "
     "gravedad y plazo; revisar y decidir; medir el desempeño y recalibrar los modelos."),
    ("Recursos y herramientas de IA",
     "Azure AI Speech (voz a texto); Azure AI Language (detección de datos personales, clasificación personalizada, "
     "Text Analytics for health); Azure OpenAI con salida estructurada; Azure Machine Learning para registro y "
     "monitoreo de modelos; histórico de casos ya evaluados para entrenar y evaluar; especialistas de "
     "farmacovigilancia."),
    ("Propuesta de valor añadido por la IA",
     "Ninguna sospecha se queda sin leer; cada caso llega estructurado, con su fragmento de evidencia resaltado, "
     "codificación sugerida y una prioridad por gravedad y plazo; la decisión humana queda registrada y auditable."),
    ("Clientes y usuarios",
     "Usuarios directos: especialistas y responsable sanitario de farmacovigilancia, Calidad y Asuntos Regulatorios. "
     "Beneficiarios: pacientes, médicos y farmacéuticos que notifican; la autoridad sanitaria, que recibe casos más "
     "completos y a tiempo."),
    ("Canales de implementación",
     "Bandeja de trabajo integrada en la base de seguridad; conectores con el correo corporativo, el centro de "
     "contacto, el formulario web y la aplicación de la fuerza de ventas; tablero en Power BI; alertas por los canales "
     "internos aprobados."),
    ("Experiencia del cliente",
     "Quien notifica recibe acuse inmediato y, si faltan datos, una solicitud de seguimiento precisa en lugar de un "
     "cuestionario genérico; el especialista revisa casos prellenados con evidencia, acepta, corrige o rechaza, y su "
     "corrección mejora el sistema."),
]

HERRAMIENTAS_INTRO = (
    "La solución se construye con servicios comerciales de la nube y con productos de mercado de la propia industria, "
    "no con desarrollos a medida (Universidad Internacional de La Rioja, 2026). Se toma Microsoft Azure como referencia porque reúne en una sola plataforma voz, "
    "lenguaje clínico en español, modelos de lenguaje y gobierno de modelos, con regiones y contratos de tratamiento "
    "de datos; los equivalentes de AWS o Google Cloud serían una alternativa válida si la organización ya los usa."
)

HERRAMIENTAS = [
    ("Azure AI Speech", "Voz a texto",
     "Transcribe las llamadas grabadas del centro de contacto en español, con marcas de tiempo para volver al audio."),
    ("Azure AI Language: PII", "Privacidad",
     "Detecta y oculta nombres, teléfonos, direcciones y otros identificadores que el caso no necesita (Microsoft, s. f.-b)."),
    ("Azure AI Language: clasificación personalizada", "Triage",
     "Modelo entrenado con el histórico etiquetado que decide si la comunicación contiene una posible reacción adversa."),
    ("Text Analytics for health", "PLN clínico",
     "Extrae medicamentos, dosis, síntomas, diagnósticos y fechas, sus relaciones y aserciones (negación, duda); "
     "admite español (Microsoft, s. f.-a)."),
    ("Azure OpenAI (salida estructurada)", "Borrador de caso",
     "Arma el borrador con los cuatro criterios mínimos, el relato y la gravedad sugerida, con el texto fuente de cada campo (Microsoft, s. f.-c)."),
    ("Diccionario MedDRA (licencia MSSO)", "Codificación",
     "Valida los términos sugeridos contra el diccionario oficial; el modelo solo propone, el diccionario decide."),
    ("Base de seguridad (Oracle Argus Safety o equivalente)", "Sistema de registro",
     "Aloja el caso, el flujo de revisión y la generación de informes E2B(R3); es donde decide el especialista."),
    ("Azure Machine Learning y Power BI", "Gobierno y seguimiento",
     "Versiona y monitorea los modelos; el tablero muestra volumen, plazos, precisión y casos pendientes."),
]

ARQUITECTURA_INTRO = (
    "La figura 1 muestra el recorrido de una comunicación desde que llega hasta que un especialista decide. La "
    "arquitectura separa cuatro capas: canales, procesamiento con IA, decisión humana y gobierno, para que cada "
    "servicio pueda sustituirse sin rehacer el resto y para que nada salga del laboratorio sin revisión."
)

FLUJO = [
    "Los canales autorizados (centro de contacto, correo, formulario web y aplicación de la fuerza de ventas) "
    "depositan cada comunicación en una cola de entrada con su fecha y hora de recepción, que es la que cuenta para "
    "los plazos.",
    "Las llamadas se transcriben y todo el texto pasa por la detección de datos personales: se conservan solo los "
    "datos mínimos del caso (iniciales, edad, sexo) y el original queda cifrado y con acceso restringido.",
    "El clasificador decide si hay una posible reacción adversa. Con duda, el mensaje va a la bandeja: el umbral se "
    "ajusta para no perder casos aunque aumenten las revisiones.",
    "Text Analytics for health extrae entidades y relaciones; el modelo de lenguaje arma el borrador de caso, sugiere "
    "términos MedDRA validados contra el diccionario y calcula la prioridad por gravedad y plazo.",
    "El especialista revisa el caso en la base de seguridad con la evidencia resaltada; acepta, corrige o rechaza, y "
    "solo él lo envía a evaluación médica y a notificación. Cada decisión y corrección se registra.",
    "Las correcciones alimentan la evaluación periódica y el reentrenamiento controlado; el tablero vigila plazos, "
    "precisión, sensibilidad y deriva de los modelos.",
]

ETICA_INTRO = [
    ("Los datos de salud son datos personales sensibles. La Ley Federal de Protección de Datos Personales en Posesión "
     "de los Particulares (Cámara de Diputados del H. Congreso de la Unión, 2025) exige para ellos consentimiento expreso, aviso "
     "de privacidad y medidas de seguridad reforzadas; el tratamiento con fines de farmacovigilancia tiene además base "
     "en una obligación sanitaria. La propuesta aplica minimización desde el diseño: los modelos trabajan con texto "
     "seudonimizado y los servicios se contratan en una región y con un acuerdo de tratamiento que impide usar los "
     "datos para entrenar modelos del proveedor."),
    ("La NOM-220 asigna al titular del registro y a su "
     "responsable sanitario la evaluación y notificación de los casos; la IA asiste y la persona decide. Como la "
     "solución forma parte de un proceso regulado, se valida como sistema computarizado (enfoque de riesgo de GAMP 5; ISPE, 2022) "
     "y se garantiza la integridad de los datos con registros de auditoría inalterables. El marco de gestión de riesgos "
     "de la IA del NIST (Tabassi, 2023), las pautas éticas de la OMS para la IA en salud (Organización Mundial de la Salud, 2021) y los "
     "principios del informe CIOMS XIV (Council for International Organizations of Medical Sciences, 2025) sirven como guía; si el laboratorio opera en Europa, el Reglamento (UE) 2024/1689 "
     "sobre IA (Parlamento Europeo y Consejo de la Unión Europea, 2024) añade obligaciones de transparencia y supervisión humana."),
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
    "La implantación se plantea por etapas que avanzan solo cuando la anterior demuestra su valor; no se fijan "
    "fechas, costos ni equipos, porque quedan fuera del alcance de la actividad."
)

PLAN = [
    ("1. Diagnóstico y gobierno",
     "Mapa de canales y volúmenes, línea base del proceso actual (tiempo a caso, casos fuera de plazo, variabilidad de "
     "codificación), evaluación de impacto en privacidad y comité de gobierno con Calidad, Jurídico y TI."),
    ("2. Datos y modelos",
     "Histórico de casos evaluados, seudonimizado y etiquetado; entrenamiento del clasificador y pruebas del borrador "
     "de caso fuera de producción, con métricas de sensibilidad, precisión y exactitud por campo."),
    ("3. Piloto en paralelo",
     "El sistema sugiere y el equipo sigue trabajando como hoy; se comparan ambos resultados caso por caso sin afectar "
     "la notificación."),
    ("4. Operación asistida validada",
     "Tras la validación del sistema computarizado, la bandeja priorizada pasa a ser el flujo de trabajo, con "
     "revisión humana obligatoria y monitoreo continuo."),
    ("5. Mejora continua",
     "Reentrenamientos controlados con las correcciones, nuevos canales y revisión anual del gobierno del modelo."),
]

INDICADORES = [
    ("Sensibilidad del triage", "Proporción de casos reales que el sistema marca como posibles eventos"),
    ("Tiempo a caso estructurado", "Horas entre la recepción y el caso listo para revisión"),
    ("Cumplimiento de plazos", "Casos graves notificados dentro del plazo regulatorio"),
    ("Exactitud por campo", "Campos del borrador aceptados sin corrección por el especialista"),
]

MEJORAS = [
    "Detección de señales sobre la base acumulada con análisis de desproporcionalidad y apoyo de modelos.",
    "Revisión asistida de literatura científica y de fuentes digitales autorizadas.",
    "Generación directa del informe E2B(R3) para el envío electrónico a la autoridad, con firma del responsable.",
    "Seguimiento automatizado al notificador cuando faltan criterios mínimos, en lenguaje claro.",
]

CONCLUSIONES = [
    ("La farmacovigilancia es un caso de uso especialmente adecuado para la IA aplicada a negocio: el insumo es "
     "lenguaje natural en volumen creciente, el proceso tiene reglas claras (los cuatro criterios mínimos, la "
     "codificación MedDRA, los plazos) y el costo de equivocarse por omisión es alto. Las tecnologías necesarias ya "
     "existen como servicios comerciales (voz a texto, PLN clínico en español, modelos de lenguaje con salida "
     "estructurada y gobierno de modelos), por lo que la propuesta no depende de investigación propia, sino de "
     "integrarlas bien."),
    ("El diseño se sostiene en tres decisiones. La IA no decide: estructura y prioriza, y el especialista conserva la "
     "responsabilidad regulatoria. Todo es trazable: cada sugerencia muestra su evidencia y cada decisión queda "
     "registrada, lo que hace auditable el sistema. Y el valor se demuestra, no se promete: el piloto en paralelo y la "
     "línea base permiten saber si la herramienta mejora los plazos y la consistencia sin perder casos."),
    ("Con esos límites, la IA puede liberar al equipo de farmacovigilancia de la captura y la transcripción para que "
     "dedique su criterio clínico a lo que importa: proteger al paciente."),
]

REFERENCIAS = [
    "Cámara de Diputados del H. Congreso de la Unión. (2025). Ley Federal de Protección de Datos Personales en Posesión "
    "de los Particulares. Diario Oficial de la Federación, 20 de marzo de 2025. https://www.diputados.gob.mx/LeyesBiblio/pdf/LFPDPPP.pdf",
    "Council for International Organizations of Medical Sciences. (2025). Artificial intelligence in pharmacovigilance: "
    "Report of the CIOMS Working Group XIV. CIOMS. https://cioms.ch/working_groups/working-group-xiv-artificial-intelligence-in-pharmacovigilance/",
    "International Council for Harmonisation. (2025). E2D(R1): Post-approval safety data: Definitions and standards for "
    "management and reporting of individual case safety reports. ICH.",
    "ISPE. (2022). GAMP 5: A risk-based approach to compliant GxP computerized systems (2.ª ed.). International Society "
    "for Pharmaceutical Engineering.",
    "Microsoft. (s. f.-a). What is Text Analytics for health in Azure AI Language? Microsoft Learn. "
    "https://learn.microsoft.com/azure/ai-services/language-service/text-analytics-for-health/overview",
    "Microsoft. (s. f.-b). Detect and redact personally identifying information. Microsoft Learn. "
    "https://learn.microsoft.com/azure/ai-services/language-service/personally-identifiable-information/overview",
    "Microsoft. (s. f.-c). Structured outputs in Azure OpenAI. Microsoft Learn. "
    "https://learn.microsoft.com/azure/ai-services/openai/how-to/structured-outputs",
    "Organización Mundial de la Salud. (2021). Ethics and governance of artificial intelligence for health. OMS. "
    "https://www.who.int/publications/i/item/9789240029200",
    "Parlamento Europeo y Consejo de la Unión Europea. (2024). Reglamento (UE) 2024/1689 por el que se establecen normas "
    "armonizadas en materia de inteligencia artificial. Diario Oficial de la Unión Europea.",
    "Secretaría de Salud. (2017). Norma Oficial Mexicana NOM-220-SSA1-2016, Instalación y operación de la "
    "farmacovigilancia. Diario Oficial de la Federación, 19 de julio de 2017.",
    "Tabassi, E. (2023). Artificial Intelligence Risk Management Framework (AI RMF 1.0) (NIST AI 100-1). National "
    "Institute of Standards and Technology. https://doi.org/10.6028/NIST.AI.100-1",
    "Universidad Internacional de La Rioja. (2026). Inteligencia Artificial y Computación Cognitiva: Temas 2 y 3 "
    "[Material de la asignatura]. UNIR México.",
]
