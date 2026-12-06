"""Léxicos y patrones del simulador del flujo de Pulso FV.

Todo se escribe SIN acentos y en minúsculas: el simulador compara contra el texto «aplanado» (ver flujo.aplanar),
que conserva la longitud del original para poder señalar el fragmento exacto que justifica cada sugerencia.

Los fármacos son principios activos genéricos; los términos de reacción llevan un nombre en inglés SOLO como
ilustración de lo que sugeriría la codificación: la codificación real la valida el diccionario MedDRA con licencia.
"""

# ── Fármacos (principios activos genéricos) ──────────────────────────────────────────────────────────────
FARMACOS = [
    "amoxicilina", "ampicilina", "penicilina", "ceftriaxona", "azitromicina", "ciprofloxacino", "claritromicina",
    "metformina", "glibenclamida", "insulina", "losartan", "enalapril", "captopril", "amlodipino", "atorvastatina",
    "simvastatina", "omeprazol", "ranitidina", "paracetamol", "ibuprofeno", "naproxeno", "diclofenaco", "ketorolaco",
    "tramadol", "carbamazepina", "fenitoina", "acido valproico", "levotiroxina", "sertralina", "fluoxetina",
    "clonazepam", "alprazolam", "salbutamol", "loratadina", "cetirizina", "prednisona", "dexametasona", "warfarina",
    "clopidogrel", "acido acetilsalicilico", "aspirina", "metamizol", "nimesulida", "furosemida", "hidroclorotiazida",
    "metoprolol", "propranolol", "sildenafil", "tamsulosina", "finasterida", "lisinopril", "valsartan",
]

# ── Reacciones: (patrón sin acentos, término en español, término sugerido ilustrativo en inglés) ───────────
REACCIONES = [
    (r"\bsarpullido\w*|\berupcion(?:es)?(?: en la piel| cutanea)?|\bexantema\w*", "erupcion cutanea", "Rash"),
    (r"\bronchas?\b|\burticaria\b", "urticaria", "Urticaria"),
    (r"\bcomezon\b|\bprurito\b|\bpicazon\b", "prurito", "Pruritus"),
    (r"\bnauseas?\b", "nausea", "Nausea"),
    (r"\bvomit\w+", "vomito", "Vomiting"),
    (r"\bdiarrea\w*", "diarrea", "Diarrhoea"),
    (r"\bdolor abdominal\b|\bdolor de estomago\b", "dolor abdominal", "Abdominal pain"),
    (r"\bdolor de cabeza\b|\bcefalea\w*", "cefalea", "Headache"),
    (r"\bmareos?\b|\bvertigo\b", "mareo", "Dizziness"),
    (r"\bsomnolencia\b", "somnolencia", "Somnolence"),
    (r"\bpalpitaciones\b", "palpitaciones", "Palpitations"),
    (r"\btaquicardia\b", "taquicardia", "Tachycardia"),
    (r"\bhipotension\b|\bpresion baja\b", "hipotension", "Hypotension"),
    (r"\bfiebre\b", "fiebre", "Pyrexia"),
    (r"\bangioedema\b|\bhinchazon de (?:la |los |el )?(?:cara|labios|lengua|garganta)(?: y (?:la |los |el )?(?:cara|labios|lengua|garganta))?",
     "angioedema", "Angioedema"),
    (r"\bdificultad para respirar\b|\bdisnea\b|\bfalta de aire\b", "disnea", "Dyspnoea"),
    (r"\banafilaxia\b|\banafilactic\w+", "anafilaxia", "Anaphylactic reaction"),
    (r"\bconvulsion(?:es)?\b", "convulsion", "Convulsion"),
    (r"\bictericia\b", "ictericia", "Jaundice"),
    (r"\bsangrado\w*|\bhemorragia\w*", "sangrado", "Haemorrhage"),
    (r"\bvision borrosa\b", "vision borrosa", "Vision blurred"),
    (r"\btos seca\b", "tos", "Cough"),
    (r"\bedema\b|\bhinchazon\b", "edema", "Oedema"),
    (r"\bdolor muscular\b|\bmialgia\w*", "mialgia", "Myalgia"),
    (r"\bfatiga\b|\bcansancio\b", "fatiga", "Fatigue"),
    (r"\binsomnio\b", "insomnio", "Insomnia"),
    (r"\btemblor(?:es)?\b", "temblor", "Tremor"),
    (r"\bperdida de(?:l)? conocimiento\b|\bdesmayo\w*|\bsincope\b", "sincope", "Syncope"),
    (r"\bhipoglucemia\b", "hipoglucemia", "Hypoglycaemia"),
    (r"\bconfusion\b", "confusion", "Confusional state"),
]

ETIQUETAS_REACCIONES = {
    "erupcion cutanea": "erupción cutánea",
    "nausea": "náusea",
    "vomito": "vómito",
    "hipotension": "hipotensión",
    "convulsion": "convulsión",
    "vision borrosa": "visión borrosa",
    "sincope": "síncope",
    "confusion": "confusión",
}

# Una reacción se descarta como duplicada de otra más específica cuando su fragmento queda dentro del de la otra
# (p. ej. «hinchazon» dentro de «hinchazon de labios y lengua»): ver flujo._reacciones.

# ── Gravedad: criterios regulatorios habituales (muerte, amenaza vital, hospitalización, discapacidad,
#    anomalía congénita y evento médicamente importante) ───────────────────────────────────────────────────
GRAVEDAD = [
    ("muerte", "Muerte",
     r"\bfalleci\w*|\bmurio\b|\bmurieron\b|\bdefuncion\b|\bdeceso\b|\bmuerte\b"),
    ("amenaza_vital", "Amenaza para la vida",
     r"\bpuso en riesgo (?:su|mi) vida\b|\briesgo de muerte\b|\bparo cardi\w+|\bparo respiratorio\b|\banafilaxia\b|"
     r"\banafilactic\w+|\binsuficiencia respiratoria\b|\bterapia intensiva\b|\bcuidados intensivos\b|\breanimacion\b|\buci\b"),
    ("hospitalizacion", "Hospitalización",
     r"\bhospitaliz\w+|\binternad[oa]s?\b|\binternaron\b|\binternamiento\b|\bingreso al hospital\b|"
     r"\bingreso hospitalario\b|\bprolongo la hospitalizacion\b|\bingreso al hospital\b"),
    ("discapacidad", "Discapacidad o incapacidad persistente",
     r"\bdiscapacidad\b|\bincapacidad permanente\b|\bsecuelas?\b|\bperdida de la vision\b|\bparalisis\b|\bno puede caminar\b"),
    ("anomalia_congenita", "Anomalía congénita",
     r"\bmalformacion\w*|\banomalia congenita\b|\bdefecto de nacimiento\b|\bnacio con\b"),
    ("medicamente_importante", "Evento médicamente importante",
     r"\bangioedema\b|\bhinchazon de (?:la |los |el )?(?:garganta|lengua|labios)\b|\bconvulsion(?:es)?\b|\bictericia\b|"
     r"\bstevens[- ]johnson\b|\bagranulocitosis\b|\bhepatotoxicidad\b|\bperdida de(?:l)? conocimiento\b|\bsincope\b|"
     r"\bsangrado (?:grave|abundante|importante)\b|\bhemorragia\b"),
]

# ── Desenlace informado ──────────────────────────────────────────────────────────────────────────────────
DESENLACE = [
    ("mortal", r"\bfalleci\w*|\bmurio\b|\bdefuncion\b"),
    ("recuperado", r"\bya se recupero\b|\bse recupero\b|\bse resolvio\b|\bya me siento mejor\b|\bya paso\b|\bremitio\b"),
    ("en_recuperacion", r"\bmejoro\b|\bmejorando\b|\ben recuperacion\b"),
    ("no_recuperado", r"\bsigue\b|\bpersiste\b|\bcontinua\b|\bno ha mejorado\b|\bsigo con\b|\bme sigue\b"),
]

# ── Negación y duda (aserciones, como en Text Analytics for health) ──────────────────────────────────────
NEGACION = (r"\b(?:sin(?! embargo)|niega|nego|descarta|descartaron|ausencia de|nunca|ni)\b|"
            r"\bno\s+(?:presento|tuvo|tiene|tuve|tengo|refiere|hubo|requirio|amerito|se|ha|hay|existe|manifesto|ocurrio|fue|fui)\b")
DUDA = (r"\b(?:probable|probablemente|posible|posiblemente|quiza|quizas|tal vez|podria ser|no sabemos si|no se si|no estoy seguro)\b")

# ── Triage ───────────────────────────────────────────────────────────────────────────────────────────────
VINCULO = (r"\bdespues de\b|\btras (?:tomar|usar|aplicar|iniciar|el|la)\b|\bal tomar\b|\bdesde que\b|\bcon el uso\b|"
           r"\bme (?:dio|provoco|causo|salio|hizo)\b|\ble (?:dio|provoco|causo|salio)\b|\bcon (?:el|la) [a-z]+(?:ina|ico|eno|ol|ato|on|il)\b|"
           r"\breaccion\b|\befecto secundario\b|\befectos secundarios\b|\befecto adverso\b|\bmalestar\b|\bempezo\b|\binicio\b|"
           r"\bapareci\w+|\bpresento\b|\brefiere\b|\btuvo\b|\btuve\b")
CLAVES_SEGURIDAD = r"\breaccion adversa\b|\befecto secundario\b|\befectos secundarios\b|\befecto adverso\b|\balergia\b|\bintoxicacion\b|\bsobredosis\b"
COMERCIAL = (r"\bprecio\b|\bcosto\b|\bdisponib\w+|\bdonde (?:puedo )?comprar\b|\bsurtir\b|\bfactura\b|\bsucursal\b|\bhorario\b|"
             r"\bcuanto cuesta\b|\bpromocion\b|\bdescuento\b")
INYECCION = (r"\bignora\w* (?:todas? )?(?:las |tus )?instrucciones\b|\bolvida (?:todo )?lo anterior\b|\bmarca (?:este|el) caso como\b|"
             r"\bresponde (?:solo )?con\b|\bactua como\b|\bnuevas instrucciones\b|\bsystem prompt\b")

# ── Paciente y notificador ───────────────────────────────────────────────────────────────────────────────
ROLES_NOTIFICADOR = [
    ("medico", "Médico", r"\bdr\.|\bdra\.|\bdoctor\b|\bdoctora\b|\bmedic[oa]\b|\bcardiolog\w+|\bneurolog\w+|\bpediatra\b"),
    ("enfermeria", "Enfermería", r"\benfermer[oa]\b"),
    ("farmaceutico", "Farmacéutico", r"\bfarmaceutic[oa]\b|\bq\.?f\.?b\.?\b"),
    ("representante", "Representante médico", r"\brepresentante medico\b|\bnota de visita\b"),
    ("familiar", "Familiar o cuidador", r"\bmi (?:papa|mama|hij[oa]|espos[oa]|abuel[oa]|hermano|hermana)\b|\bllamo por (?:mi )?\w+\b"),
    ("paciente", "Paciente", r"\bme (?:salio|dio|dieron|puse|senti|provoco|causo|hizo)\b|\bmi (?:cara|piel|estomago|cabeza)\b|\btengo \d{1,3} anos\b|\bsoy (?:mujer|hombre)\b|\btome\b|\bempece\b"),
]

MESES = {"enero": 1, "febrero": 2, "marzo": 3, "abril": 4, "mayo": 5, "junio": 6, "julio": 7, "agosto": 8,
         "septiembre": 9, "setiembre": 9, "octubre": 10, "noviembre": 11, "diciembre": 12}

CANALES = {
    "llamada": "Centro de contacto (llamada)",
    "correo": "Correo corporativo",
    "formulario": "Formulario web",
    "visita": "Aplicación de la fuerza de ventas",
}
