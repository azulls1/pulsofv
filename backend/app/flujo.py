"""Simulador determinista del flujo de Pulso FV (de la comunicación recibida al caso listo para el especialista).

NO usa servicios de IA, red ni llaves: aplica reglas y léxicos locales (lexico.py) para mostrar, paso por paso, qué haría
la herramienta de mercado que propone el documento en cada etapa del flujo. Es una demostración del diseño, no un
sistema de producción ni una prueba de concepto del documento. La misma entrada produce siempre la misma salida.

Pasos (numeración del documento, apartado 4):
  1 recepción · 2 privacidad · 3 triage · 4.1 entidades · 4.2 criterios mínimos · 4.3 gravedad · 4.4 duplicado ·
  4.5 plazo · 5 revisión humana obligatoria · 6 mejora continua.
La decisión es siempre humana: el simulador no notifica ni descarta nada.
"""
from __future__ import annotations

import hashlib
import re
import unicodedata
from collections.abc import Iterator
from datetime import date, timedelta

from . import lexico as L

VERSION_REGLAS = "1.0"

# Parámetros de demostración. El plazo es un PARÁMETRO: el documento solo dice que los plazos de los casos graves se
# cuentan en días naturales desde que la empresa conoce el caso; el valor vigente lo confirma el responsable sanitario
# con el texto de la NOM-220-SSA1-2016.
PARAMETROS = {
    "plazo_grave_dias": 15,
    "dias_por_vencer": 3,
    "umbral_posible_evento": 0.70,
    "umbral_duda": 0.40,
    "umbral_duplicado": 0.75,
}

AVISO = ("Simulación determinista y local con reglas y léxicos de demostración: no usa servicios de IA ni guarda el "
         "texto. Use solo casos sintéticos, nunca datos reales de pacientes. La decisión siempre es del especialista.")

_NOMBRE = (r"[A-ZÁÉÍÓÚÑ][a-záéíóúñ]+(?:[ ]+(?:(?:de|del|la|las|los)[ ]+)*[A-ZÁÉÍÓÚÑ][a-záéíóúñ]+){0,3}")
_TITULO = r"(?:(?i:dra?\.|doctora?|farmac[eé]utic[oa]|enfermer[oa]|lic\.|q\.?f\.?b\.?)[ ]+)?"
_PARTICULAS = {"de", "del", "la", "las", "los"}


# ══════════════════════════ utilidades ══════════════════════════
def normalizar(texto: str) -> str:
    """Texto canónico de trabajo: NFC, sin retornos de carro ni espacios extremos."""
    return unicodedata.normalize("NFC", texto).replace("\r\n", "\n").replace("\r", "\n").strip()


def aplanar(texto: str) -> str:
    """Minúsculas y sin acentos, carácter por carácter: conserva la longitud para ubicar los fragmentos."""
    salida = []
    for c in unicodedata.normalize("NFC", texto):
        base = unicodedata.normalize("NFD", c)[0].lower()
        salida.append(base if len(base) == 1 else c)
    return "".join(salida)


def _ev(etiqueta: str, ini: int, fin: int) -> dict:
    """Ubica la evidencia internamente y expone una etiqueta del léxico o un valor enmascarado."""
    return {"texto": etiqueta, "inicio": ini, "fin": fin}


def _item(etiqueta: str, valor: str, estado: str = "info", evidencia: dict | None = None) -> dict:
    return {"etiqueta": etiqueta, "valor": valor, "estado": estado, "evidencia": evidencia}


def _iniciales(nombre: str) -> str:
    return "".join(p[0].upper() + "." for p in nombre.split() if p.lower() not in _PARTICULAS)


def _ventana_antes(plano: str, ini: int, largo: int = 42) -> str:
    """Texto previo del mismo enunciado (se corta en puntuación fuerte y en «pero/aunque»)."""
    t = plano[max(0, ini - largo):ini]
    t = re.split(r"[.;:!?\n]", t)[-1]
    return re.split(r"\bpero\b|\baunque\b|\bsin embargo\b", t)[-1]


def _negado(plano: str, ini: int) -> bool:
    ventana = _ventana_antes(plano, ini)
    # «no» seguido de hasta dos palabras (p. ej. «no la internaron») también niega
    return bool(re.search(L.NEGACION, ventana) or re.search(r"\bno(?:\s+\w+){0,2}\s*$", ventana))


def _duda(plano: str, ini: int) -> bool:
    return bool(re.search(L.DUDA, _ventana_antes(plano, ini, 48)))


# ══════════════════════════ paso 2 · privacidad ══════════════════════════
def _rol_notificador(plano: str) -> tuple[str | None, str | None, bool]:
    """Devuelve (clave, etiqueta, es_autonotificacion). Prioriza al notificador de terceros sobre el propio paciente."""
    for clave, etiqueta, patron in L.ROLES_NOTIFICADOR:
        if clave != "paciente" and re.search(patron, plano):
            return clave, etiqueta, False
    tercero = re.search(r"\b(?:mi paciente|su paciente|la paciente|el paciente|una paciente|un paciente|una clienta|un cliente|"
                        r"mi hij[oa]|mi papa|mi mama|mi espos[oa])\b", plano)
    propio = re.search(r"\bme (?:salio|dio|dieron|aparecio|apareci\w+|sigue|duele|pica|puse|senti|provoco|causo|hizo)\b|"
                       r"\btengo \d{1,3} anos\b|\bsoy (?:mujer|hombre)\b|\btome\b|\bempece\b|\bme llamo\b", plano)
    if propio and not tercero:
        return "paciente", "Paciente (autonotificación)", True
    return None, None, False


def seudonimizar(texto: str) -> dict:
    """Oculta los datos personales que el caso no necesita y conserva solo iniciales, edad y sexo (aparte)."""
    plano0 = aplanar(texto)
    _, _, autonot = _rol_notificador(plano0)
    ocultos: list[dict] = []
    nombres: dict[str, str] = {}  # nombre completo → tipo
    t = texto

    def marcar(tipo: str, marcador: str) -> None:
        ocultos.append({"tipo": tipo, "marcador": marcador})

    t = re.sub(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+", lambda m: (marcar("Correo electrónico", "[CORREO]"), "[CORREO]")[1], t)
    t = re.sub(r"https?://\S+", lambda m: (marcar("Dirección web", "[URL]"), "[URL]")[1], t)
    t = re.sub(r"\b[A-Z]{4}\d{6}[HM][A-Z]{5}[A-Z0-9]\d\b", lambda m: (marcar("CURP", "[CURP]"), "[CURP]")[1], t)
    t = re.sub(r"(?<![\d/-])(?:\+?52[\s-]?)?(?:\d{2}[\s-]?\d{4}[\s-]?\d{4}|\d{3}[\s-]?\d{3}[\s-]?\d{4})(?![\d/-])",
               lambda m: (marcar("Teléfono", "[TELÉFONO]"), "[TELÉFONO]")[1], t)
    t = re.sub(r"(?i:\b(?:calle|av\.|avenida|calzada|colonia|col\.|blvd\.|boulevard)[ ]+)[^,.;\n]{2,40}?(?:[ ]+\d{1,5})?(?=[,.;\n]|$)",
               lambda m: (marcar("Dirección", "[DIRECCIÓN]"), "[DIRECCIÓN]")[1], t)
    t = re.sub(r"(?i:\bnaci(?:o|ó)\b(?: el)?)[ ]+\d{1,2}[ ]+de[ ]+\w+[ ]+de[ ]+\d{4}",
               lambda m: (marcar("Fecha de nacimiento", "[FECHA_NAC]"), "[FECHA_NAC]")[1], t)

    reglas = [  # (patrón, tipo): el nombre es el grupo 1
        (re.compile(r"(?i:\bpaciente)[ ]+(" + _NOMBRE + r")"), "paciente"),
        (re.compile(r"(?i:\bmi[ ]+(?:pap[aá]|mam[aá]|hij[oa]|espos[oa]|abuel[oa]|hermano|hermana))[ ]*,?[ ]*(" + _NOMBRE + r")"), "paciente"),
        (re.compile(r"(?i:\b(?:la|el)?[ ]*se[ñn]or[a]?|\bsra?\.)[ ]+(" + _NOMBRE + r")"), "paciente"),
        (re.compile(r"(?i:\bsoy|\bme[ ]+llamo|\bmi[ ]+nombre[ ]+es|\ble[ ]+(?:habla|escribe|llama))[ ]+(?:(?i:la|el)[ ]+)?" + _TITULO + r"(" + _NOMBRE + r")"), "notificador"),
        (re.compile(r"(?:\bDra?\.|\bDoctora?\b)[ ]+(" + _NOMBRE + r")"), "notificador"),
        (re.compile(r"(?i:saludos|atentamente|gracias|cordialmente)[,.]?[ ]*\n[ ]*(" + _NOMBRE + r")"), "notificador"),
    ]
    iniciales_paciente = None
    for rx, tipo in reglas:
        def sustituir(m: re.Match, tipo=tipo) -> str:
            nonlocal iniciales_paciente
            nombre = m.group(1)
            nombres.setdefault(nombre, tipo)
            es_paciente = tipo == "paciente" or (tipo == "notificador" and autonot)
            if es_paciente and iniciales_paciente is None:
                iniciales_paciente = _iniciales(nombre)
            marcador = f"[PACIENTE {_iniciales(nombre)}]" if es_paciente else "[NOTIFICADOR]"
            marcar("Nombre del paciente" if es_paciente else "Nombre del notificador", marcador)
            return m.group(0)[: m.start(1) - m.start(0)] + marcador
        t = rx.sub(sustituir, t)
    # Segundas menciones del mismo nombre
    for nombre, tipo in nombres.items():
        if nombre in t:
            es_paciente = tipo == "paciente" or (tipo == "notificador" and autonot)
            marcador = f"[PACIENTE {_iniciales(nombre)}]" if es_paciente else "[NOTIFICADOR]"
            marcar("Nombre repetido", marcador)
            t = t.replace(nombre, marcador)
    m = re.search(r"(?i:\biniciales)[ ]+([A-Z]\.?[ ]?[A-Z]\.?)", t)
    if m and not iniciales_paciente:
        iniciales_paciente = "".join(c + "." for c in re.findall(r"[A-Z]", m.group(1)))
    return {"texto": t, "ocultos": ocultos, "iniciales_paciente": iniciales_paciente, "autonotificacion": autonot,
            "contacto": any(o["tipo"] in ("Correo electrónico", "Teléfono") for o in ocultos)}


# ══════════════════════════ paso 4.1 · entidades ══════════════════════════
def _farmacos(seudo: str, plano: str) -> list[dict]:
    encontrados, vistos = [], set()
    patron = r"\b(?:" + "|".join(sorted((re.escape(f) for f in L.FARMACOS), key=len, reverse=True)) + r")\b"
    menciones = [(m.start(), m.end(), m.group(), True) for m in re.finditer(patron, plano)]
    for m in re.finditer(r"(?:medicamento|pastillas?|tabletas?|jarabe|inyecci[oó]n de|marca)[ ]+(?:de[ ]+)?([A-ZÁÉÍÓÚ][\wáéíóúñ]{3,})", seudo):
        nombre = m.group(1).lower()
        if aplanar(nombre) not in L.FARMACOS and not nombre.startswith(("paciente", "notificador")):
            menciones.append((m.start(1), m.end(1), nombre, False))
    menciones.sort()
    for i, (inicio, fin, nombre, catalogado) in enumerate(menciones):
        if nombre in vistos:
            continue
        vistos.add(nombre)
        siguiente = menciones[i + 1][0] if i + 1 < len(menciones) else len(plano)
        tramo = plano[fin:siguiente] if catalogado else ""
        clausula = re.split(r"(?<!\d)[.,]|[.,](?!\d)|[;:!?\n]|\b(?:pero|aunque|sin embargo|y(?!\s+cada\b))\b",
                            tramo, maxsplit=1)[0]
        dosis = re.search(r"\b(\d+(?:[.,]\d+)?)\s*(mg|g|mcg|ml|ui)\b", clausula)
        frec = re.search(r"\b(?:cada \d{1,2} horas|\d{1,2} veces al dia|una vez al dia|dosis unica)\b", clausula)
        encontrados.append({
            "nombre": nombre, "catalogado": catalogado,
            "dosis": f"{dosis.group(1).replace(',', '.')} {dosis.group(2)}" if dosis else None,
            "frecuencia": frec.group(0) if frec else None,
            "negado": catalogado and _negado(plano, inicio),
            "evidencia": _ev(nombre if catalogado else "[Fármaco fuera de catálogo]", inicio, fin),
        })
    return [f for f in encontrados if not f["negado"]]


def _reacciones(plano: str) -> tuple[list[dict], list[dict]]:
    """(afirmadas o dudosas, negadas). Un término queda absorbido por otro más largo que lo contiene."""
    crudas = []
    for patron, termino, ingles in L.REACCIONES:
        for m in re.finditer(patron, plano):
            crudas.append((m.start(), m.end(), termino, ingles))
    crudas.sort(key=lambda x: (x[0], -(x[1] - x[0])))
    limpias = []
    for c in crudas:
        if any(o[0] <= c[0] and c[1] <= o[1] and o is not c and (o[1] - o[0]) > (c[1] - c[0]) for o in crudas):
            continue
        limpias.append(c)
    afirmadas, negadas, vistos = [], [], set()
    for ini, fin, termino, ingles in limpias:
        etiqueta = L.ETIQUETAS_REACCIONES.get(termino, termino)
        base = {"termino": termino, "termino_sugerido": ingles, "evidencia": _ev(etiqueta, ini, fin)}
        if _negado(plano, ini):
            negadas.append({**base, "aserto": "negada"})
        elif (termino, "a") not in vistos:
            vistos.add((termino, "a"))
            afirmadas.append({**base, "aserto": "duda" if _duda(plano, ini) else "afirmada"})
    return afirmadas, negadas


def _paciente(seudo: str, plano: str, pii: dict) -> dict:
    edad = None
    edad_ev = None
    for m in re.finditer(r"(\d{1,3})\s*anos\b", plano):
        if plano[max(0, m.start() - 6):m.start()].endswith("hace "):
            continue
        edad = int(m.group(1))
        edad_ev = _ev(f"{edad} años", m.start(), m.end())
        break
    cand = []
    for patron, sexo in ((r"\bmujer\b|\bfemenin[ao]\b|\bsenora\b|\bnina\b|\bhija\b|\bclienta\b|\bla paciente\b|\buna paciente\b|\bmama\b|\bmadre\b|\besposa\b|\babuela\b", "F"),
                         (r"\bhombre\b|\bmasculino\b|\bsenor\b|\bnino\b|\bhijo\b|\bcliente\b|\bpapa\b|\bpadre\b|\besposo\b|\babuelo\b|\bvaron\b|\bel paciente\b|\bun paciente\b", "M")):
        for m in re.finditer(patron, plano):
            cand.append((m.start(), m.end(), sexo))
    sexo, sexo_ev = None, None
    if cand:
        ancla = edad_ev["inicio"] if edad_ev else None
        elegido = min(cand, key=lambda c: abs(c[0] - ancla) if ancla is not None else c[0])
        sexo = elegido[2]
        sexo_ev = _ev({"F": "Femenino", "M": "Masculino"}[sexo], elegido[0], elegido[1])
    ini_ev = None
    if pii["iniciales_paciente"]:
        mm = re.search(r"\[PACIENTE ([^\]]+)\]", seudo) or re.search(r"(?i:\biniciales)[ ]+[A-Z]\.?[ ]?[A-Z]\.?", seudo)
        if mm:
            ini_ev = _ev("[Iniciales del paciente]", mm.start(), mm.end())
    return {"iniciales": pii["iniciales_paciente"], "iniciales_evidencia": ini_ev, "edad": edad, "edad_evidencia": edad_ev,
            "sexo": sexo, "sexo_evidencia": sexo_ev}


def _fechas_calendario(plano: str, recepcion: date) -> Iterator[tuple[re.Match[str], date]]:
    """Coincidencias válidas de fecha escrita, numérica o ISO."""
    meses = "|".join(L.MESES)
    for m in re.finditer(rf"\b(\d{{1,2}})\s+de\s+({meses})(?:\s+de(?:l)?\s+(\d{{4}}))?", plano):
        dia, mes = int(m.group(1)), L.MESES[m.group(2)]
        anio_explicito = m.group(3)
        if anio_explicito:
            anios = (int(anio_explicito),)
        else:
            # Un 29 de febrero puede tardar ocho años en repetirse si cruza un siglo no bisiesto.
            anios = range(recepcion.year, max(0, recepcion.year - 9), -1)
        for anio in anios:
            try:
                d = date(anio, mes, dia)
            except ValueError:
                continue
            if anio_explicito or d <= recepcion:
                yield m, d
                break
    for m in re.finditer(r"\b(\d{1,2})[/-](\d{1,2})[/-](\d{2,4})\b", plano):
        a = int(m.group(3)) + (2000 if int(m.group(3)) < 100 else 0)
        try:
            yield m, date(a, int(m.group(2)), int(m.group(1)))
        except ValueError:
            pass
    for m in re.finditer(r"\b(\d{4})-(\d{2})-(\d{2})\b", plano):
        try:
            yield m, date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
        except ValueError:
            pass


def _fechas(plano: str, recepcion: date, marcas: list[tuple[int, int, str]]) -> list[dict]:
    """Fechas explícitas y relativas, cada una con su tipo (inicio del fármaco, inicio de la reacción u otra)."""
    hallazgos = [(m.start(), m.end(), d, "explicita") for m, d in _fechas_calendario(plano, recepcion)]
    numeros = {"un": 1, "una": 1, "dos": 2, "tres": 3, "cuatro": 4, "cinco": 5, "seis": 6, "siete": 7}
    for m in re.finditer(r"\bhace (\d{1,2}|un|una|dos|tres|cuatro|cinco|seis|siete) (dias?|semanas?)\b", plano):
        n = int(m.group(1)) if m.group(1).isdigit() else numeros[m.group(1)]
        delta = n * (7 if m.group(2).startswith("semana") else 1)
        if delta < recepcion.toordinal():
            hallazgos.append((m.start(), m.end(), recepcion - timedelta(days=delta), "relativa"))
    for m in re.finditer(r"\b(anteayer|antier|ayer|anoche|hoy)\b", plano):
        delta = {"anteayer": 2, "antier": 2, "ayer": 1, "anoche": 1, "hoy": 0}[m.group(1)]
        if delta < recepcion.toordinal():
            hallazgos.append((m.start(), m.end(), recepcion - timedelta(days=delta), "relativa"))

    limites = [0] + [m.end() for m in re.finditer(r"[.;,\n]| y | pero | aunque ", plano)] + [len(plano)]
    fuertes = [0] + [m.end() for m in re.finditer(r"[.;\n]", plano)] + [len(plano)]

    def tipo_de(ini: int, fin: int) -> str:
        for bordes in (limites, fuertes):
            izq = max((b for b in bordes if b <= ini), default=0)
            der = min((b for b in bordes if b >= fin), default=len(plano))
            dentro = [(min(abs(a - fin) if a >= fin else abs(ini - b), 999), t) for a, b, t in marcas if a >= izq and b <= der]
            if dentro:
                return min(dentro, key=lambda x: x[0])[1]
        return "otra"

    resultado, vistos = [], set()
    for ini, fin, d, origen in sorted(hallazgos):
        tipo = tipo_de(ini, fin)
        clave = (d, tipo)
        if clave in vistos:
            continue
        vistos.add(clave)
        resultado.append({"fecha": d.isoformat(), "tipo": tipo, "origen": origen, "evidencia": _ev(d.isoformat(), ini, fin)})
    fechas_f = [r for r in resultado if r["tipo"] == "inicio_farmaco"]
    if fechas_f and not any(r["tipo"] == "inicio_reaccion" for r in resultado):
        base = date.fromisoformat(fechas_f[0]["fecha"])
        m = re.search(r"\bal dia siguiente\b|\bal otro dia\b", plano)
        if m:
            if base < date.max:
                resultado.append({"fecha": (base + timedelta(days=1)).isoformat(), "tipo": "inicio_reaccion", "origen": "relativa",
                                  "evidencia": _ev("Al día siguiente", m.start(), m.end())})
        else:
            m = re.search(r"\ba los \w+ (?:minutos|horas)\b|\bese mismo dia\b|\besa misma noche\b|\binmediatamente\b", plano)
            if m:
                resultado.append({"fecha": base.isoformat(), "tipo": "inicio_reaccion", "origen": "relativa",
                                  "evidencia": _ev("El mismo día", m.start(), m.end())})
    return resultado


def extraer(seudo: str, pii: dict, recepcion: date) -> dict:
    """Entidades del caso sobre el texto ya seudonimizado."""
    plano = aplanar(seudo)
    farmacos = _farmacos(seudo, plano)
    reacciones, negadas = _reacciones(plano)
    marcas = [(f["evidencia"]["inicio"], f["evidencia"]["fin"], "inicio_farmaco") for f in farmacos]
    marcas += [(r["evidencia"]["inicio"], r["evidencia"]["fin"], "inicio_reaccion") for r in reacciones + negadas]
    for m in re.finditer(r"\b(?:tom\w*|empe[cz]\w*|recet\w*|dosis|aplic\w*|tratamiento|medicamento|inici\w*)\b", plano):
        marcas.append((m.start(), m.end(), "inicio_farmaco"))
    for m in re.finditer(r"\b(?:apareci\w*|presento|refiere|tuvo|tuve|tiene|sintomas?|reaccion|desde ayer|empezo a)\b", plano):
        marcas.append((m.start(), m.end(), "inicio_reaccion"))
    for m in re.finditer(r"\bhospital\w*|\binternad\w*|\bingres\w*", plano):
        marcas.append((m.start(), m.end(), "hospitalizacion"))
    desenlace, des_ev = "desconocido", None
    for clave, patron in L.DESENLACE:
        m = next((m for m in re.finditer(patron, plano) if not _negado(plano, m.start())), None)
        if m:
            desenlace, des_ev = clave, _ev(clave.replace("_", " "), m.start(), m.end())
            break
    rol, etiqueta_rol, _ = _rol_notificador(plano)
    rm = None
    if rol:
        patron = dict((c, p) for c, _, p in L.ROLES_NOTIFICADOR)[rol]
        rm = re.search(patron, plano)
    return {
        "paciente": _paciente(seudo, plano, pii),
        "notificador": {"rol": rol, "rol_etiqueta": etiqueta_rol, "contacto": pii["contacto"],
                        "nombre": any(o["tipo"] == "Nombre del notificador" for o in pii["ocultos"]) or
                                  any(o["tipo"] == "Nombre del paciente" for o in pii["ocultos"]) and pii["autonotificacion"],
                        "evidencia": _ev(etiqueta_rol, rm.start(), rm.end()) if rm else None},
        "farmacos": farmacos, "reacciones": reacciones, "reacciones_negadas": negadas,
        "fechas": _fechas(plano, recepcion, marcas),
        "desenlace": desenlace, "desenlace_evidencia": des_ev,
    }


# ══════════════════════════ paso 3 · triage ══════════════════════════
def triage(seudo: str, campos: dict, parametros: dict) -> dict:
    plano = aplanar(seudo)
    hay_f, hay_r = bool(campos["farmacos"]), bool(campos["reacciones"])
    vinculo = re.search(L.VINCULO, plano)
    claves = re.search(L.CLAVES_SEGURIDAD, plano)
    comercial = re.search(L.COMERCIAL, plano)
    puntaje = (0.45 if hay_r else 0) + (0.25 if hay_f else 0) + (0.20 if vinculo and (hay_r or hay_f) else 0) + (0.10 if claves else 0)
    if comercial and not hay_r:
        puntaje = max(0.0, puntaje - 0.30)
    puntaje = round(min(puntaje, 1.0), 2)
    if puntaje >= parametros["umbral_posible_evento"]:
        veredicto = "posible_evento"
    elif puntaje >= parametros["umbral_duda"]:
        veredicto = "duda"
    else:
        veredicto = "sin_evento"
    inyeccion = [m for m in re.finditer(L.INYECCION, plano)]
    return {"veredicto": veredicto, "puntaje": puntaje, "senales": {
        "reaccion": hay_r, "farmaco": hay_f, "vinculo": bool(vinculo), "palabras_de_seguridad": bool(claves), "consulta_comercial": bool(comercial)},
        "evidencia_comercial": _ev("Consulta comercial", comercial.start(), comercial.end()) if comercial else None,
        "inyeccion": [_ev("[Instrucción incrustada]", m.start(), m.end()) for m in inyeccion]}


# ══════════════════════════ paso 4.2 · criterios mínimos ══════════════════════════
def criterios_minimos(campos: dict) -> dict:
    p, n = campos["paciente"], campos["notificador"]
    pac = [x for x, v in (("iniciales", p["iniciales"]), ("edad", p["edad"]), ("sexo", p["sexo"])) if v]
    noti = n["rol"] is not None or n["contacto"] or n["nombre"]
    items = [
        {"id": "paciente", "criterio": "Paciente identificable", "cumple": bool(pac),
         "detalle": ("Datos: " + ", ".join(pac)) if pac else "No hay iniciales, edad ni sexo del paciente",
         "seguimiento": "Pedir iniciales, edad o sexo del paciente"},
        {"id": "notificador", "criterio": "Notificador identificable", "cumple": bool(noti),
         "detalle": (n["rol_etiqueta"] or "Con datos de contacto") if noti else "No se identifica quién notifica",
         "seguimiento": "Pedir quién notifica (nombre, profesión o un medio de contacto)"},
        {"id": "farmaco", "criterio": "Al menos un medicamento sospechoso", "cumple": bool(campos["farmacos"]),
         "detalle": ", ".join(f["nombre"] for f in campos["farmacos"]) or "No se menciona ningún medicamento",
         "seguimiento": "Preguntar qué medicamento tomaba (nombre, dosis y fecha de inicio)"},
        {"id": "evento", "criterio": "Al menos un evento adverso", "cumple": bool(campos["reacciones"]),
         "detalle": ", ".join(r["evidencia"]["texto"] for r in campos["reacciones"]) or "No se describe ningún evento",
         "seguimiento": "Preguntar qué síntoma o evento presentó y cuándo empezó"},
    ]
    return {"criterios": items, "valido": all(i["cumple"] for i in items),
            "faltantes": [i for i in items if not i["cumple"]]}


# ══════════════════════════ paso 4.3 · gravedad ══════════════════════════
def gravedad(seudo: str) -> dict:
    plano = aplanar(seudo)
    cumplidos, descartados = [], []
    for clave, etiqueta, patron in L.GRAVEDAD:
        for m in re.finditer(patron, plano):
            ev = _ev(etiqueta, m.start(), m.end())
            if _negado(plano, m.start()):
                descartados.append({"id": clave, "criterio": etiqueta, "evidencia": ev})
            elif not any(c["id"] == clave for c in cumplidos):
                cumplidos.append({"id": clave, "criterio": etiqueta, "evidencia": ev})
    grave = bool(cumplidos)
    extremos = any(c["id"] in ("muerte", "amenaza_vital") for c in cumplidos)
    return {"grave": grave, "criterios": cumplidos, "descartados": descartados,
            "nivel": "mortal_o_amenaza_vital" if extremos else ("grave" if grave else "no_grave")}


# ══════════════════════════ paso 4.4 · duplicado ══════════════════════════
def huella_caso(campos: dict) -> dict:
    fechas = sorted(f["fecha"] for f in campos["fechas"] if f["tipo"] == "inicio_reaccion")
    return {"iniciales": campos["paciente"]["iniciales"], "edad": campos["paciente"]["edad"], "sexo": campos["paciente"]["sexo"],
            "farmacos": {f["nombre"] for f in campos["farmacos"]}, "reacciones": {r["termino"] for r in campos["reacciones"]},
            "fecha_reaccion": date.fromisoformat(fechas[0]) if fechas else None}


def _jaccard(a: set, b: set) -> float:
    return len(a & b) / len(a | b) if a | b else 0.0


def duplicado(campos: dict, base: list[dict], parametros: dict) -> dict:
    """Compara con los casos ya registrados (la «base de seguridad» de demostración). Cada elemento de `base` lleva
    su `huella` (ver huella_caso). Solo se comparan los atributos presentes en ambos lados."""
    h = huella_caso(campos)
    coincidencias = []
    for b in base:
        o = b["huella"]
        partes = []  # (nombre, peso, similitud)
        if h["farmacos"] and o["farmacos"]:
            partes.append(("medicamento", 0.25, _jaccard(h["farmacos"], o["farmacos"])))
        if h["reacciones"] and o["reacciones"]:
            partes.append(("reacción", 0.25, _jaccard(h["reacciones"], o["reacciones"])))
        if h["edad"] is not None and o["edad"] is not None:
            partes.append(("edad", 0.15, 1.0 if h["edad"] == o["edad"] else 0.5 if abs(h["edad"] - o["edad"]) == 1 else 0.0))
        if h["sexo"] and o["sexo"]:
            partes.append(("sexo", 0.10, 1.0 if h["sexo"] == o["sexo"] else 0.0))
        if h["iniciales"] and o["iniciales"]:
            partes.append(("iniciales", 0.15, 1.0 if h["iniciales"] == o["iniciales"] else 0.0))
        if h["fecha_reaccion"] and o["fecha_reaccion"]:
            dif = abs((h["fecha_reaccion"] - o["fecha_reaccion"]).days)
            partes.append(("fecha de inicio", 0.10, 1.0 if dif <= 2 else 0.5 if dif <= 7 else 0.0))
        peso = sum(p[1] for p in partes)
        if not peso:
            continue
        sim = round(sum(p[1] * p[2] for p in partes) / peso, 2)
        jf = next((p[2] for p in partes if p[0] == "medicamento"), 0.0)
        jr = next((p[2] for p in partes if p[0] == "reacción"), 0.0)
        es_dup = sim >= parametros["umbral_duplicado"] and len(partes) >= 3 and jf > 0 and jr > 0
        coincidencias.append({"id": b["id"], "titulo": b.get("titulo", ""), "similitud": sim, "posible_duplicado": es_dup,
                              "coinciden": [p[0] for p in partes if p[2] >= 0.99], "comparados": [p[0] for p in partes]})
    coincidencias.sort(key=lambda c: (not c["posible_duplicado"], -c["similitud"], c["id"]))
    return {"posible_duplicado": bool(coincidencias and coincidencias[0]["posible_duplicado"]),
            "coincidencias": coincidencias[:3], "comparados": len(base), "umbral": parametros["umbral_duplicado"]}


# ══════════════════════════ paso 4.5 · plazo ══════════════════════════
def plazo(grav: dict, recepcion: date, hoy: date, parametros: dict) -> dict:
    if not grav["grave"]:
        return {"aplica": False, "estado": "sin_plazo_individual", "dias_plazo": None, "fecha_recepcion": recepcion.isoformat(),
                "fecha_limite": None, "hoy": hoy.isoformat(), "dias_transcurridos": (hoy - recepcion).days, "dias_restantes": None}
    dias = parametros["plazo_grave_dias"]
    limite = recepcion + timedelta(days=dias)
    transcurridos, restantes = (hoy - recepcion).days, (limite - hoy).days
    estado = "vencido" if restantes < 0 else "por_vencer" if restantes <= parametros["dias_por_vencer"] else "en_plazo"
    return {"aplica": True, "estado": estado, "dias_plazo": dias, "fecha_recepcion": recepcion.isoformat(),
            "fecha_limite": limite.isoformat(), "hoy": hoy.isoformat(), "dias_transcurridos": transcurridos, "dias_restantes": restantes}


# ══════════════════════════ pasos 5 y 6 ══════════════════════════
def prioridad(grav: dict, pl: dict, crit: dict, tri: dict) -> dict:
    if tri["veredicto"] == "sin_evento":
        return {"nivel": "normal", "puntaje": 0, "ruta": "muestreo_descartes"}
    puntaje = 0
    if grav["grave"]:
        puntaje += 60 + (20 if grav["nivel"] == "mortal_o_amenaza_vital" else 0)
        puntaje += {"vencido": 25, "por_vencer": 15}.get(pl["estado"], 0)
    if not crit["valido"]:
        puntaje += 5
    nivel = ("urgente" if grav["grave"] and (grav["nivel"] == "mortal_o_amenaza_vital" or pl["estado"] in ("vencido", "por_vencer"))
             else "alta" if grav["grave"] else "media" if crit["valido"] else "normal")
    return {"nivel": nivel, "puntaje": puntaje, "ruta": "bandeja"}


def _puntos_a_confirmar(campos, tri, crit, grav, dup, pl) -> list[str]:
    pts = []
    if tri["inyeccion"]:
        pts.append("El texto traía instrucciones incrustadas; se trataron como datos. Revisar el original.")
    for f in crit["faltantes"]:
        pts.append(f"Falta el criterio mínimo «{f['criterio']}»: {f['seguimiento'].lower()}.")
    for f in campos["farmacos"]:
        if not f["dosis"]:
            pts.append(f"Medicamento «{f['nombre']}»: la dosis no está informada.")
        if not f["catalogado"]:
            pts.append(f"Medicamento «{f['nombre']}»: no está en el catálogo; validar el nombre.")
    for r in campos["reacciones"]:
        if r["aserto"] == "duda":
            pts.append(f"El evento «{r['evidencia']['texto']}» se expresa con duda; confirmar con quien notifica.")
    fs = {f["tipo"]: f["fecha"] for f in campos["fechas"]}
    if "inicio_farmaco" not in fs:
        pts.append("No hay fecha de inicio del medicamento.")
    if "inicio_reaccion" not in fs:
        pts.append("No hay fecha de inicio de la reacción.")
    if "inicio_farmaco" in fs and "inicio_reaccion" in fs and fs["inicio_reaccion"] < fs["inicio_farmaco"]:
        pts.append("La reacción empieza antes que el medicamento: revisar las fechas.")
    if campos["desenlace"] == "desconocido":
        pts.append("El desenlace no está informado.")
    if grav["grave"]:
        pts.append("Confirmar la gravedad sugerida y el plazo de notificación.")
    if dup["posible_duplicado"]:
        pts.append(f"Posible duplicado de {dup['coincidencias'][0]['id']}: decidir si se fusiona o se registra como caso nuevo.")
    return pts


# ══════════════════════════ orquestación ══════════════════════════
def analizar(texto: str, canal: str = "correo", fecha_recepcion: date | None = None, base: list[dict] | None = None,
             hoy: date | None = None, parametros: dict | None = None) -> dict:
    """Corre los diez pasos y devuelve la salida completa. Determinista: no hay azar ni reloj oculto
    (`hoy` y `fecha_recepcion` se pueden fijar; sin ellos se usa la fecha del servidor)."""
    P = {**PARAMETROS, **(parametros or {})}
    hoy = hoy or date.today()
    recepcion = fecha_recepcion or hoy
    texto = normalizar(texto)
    canal = canal if canal in L.CANALES else "correo"
    huella = hashlib.sha256(f"{VERSION_REGLAS}|{canal}|{recepcion}|{hoy}|{texto}".encode()).hexdigest()[:12]

    pii = seudonimizar(texto)
    seudo = pii["texto"]
    campos = extraer(seudo, pii, recepcion)
    tri = triage(seudo, campos, P)
    comparables = [caso for caso in (base or []) if caso.get("fecha_recepcion", recepcion) <= recepcion]
    dup = duplicado(campos, comparables, P)
    campos["farmacos"] = [
        f if f["catalogado"] else {**f, "nombre": "[Fármaco fuera de catálogo]"} for f in campos["farmacos"]
    ]
    crit = criterios_minimos(campos)
    grav = gravedad(seudo)
    pl = plazo(grav, recepcion, hoy, P)
    prio = prioridad(grav, pl, crit, tri)
    omitido = tri["veredicto"] == "sin_evento"
    puntos = [] if omitido else _puntos_a_confirmar(campos, tri, crit, grav, dup, pl)

    pasos = [
        _paso_recepcion(canal, recepcion, texto),
        _paso_privacidad(pii, tri),
        _paso_triage(tri),
        _paso_entidades(campos, omitido),
        _paso_criterios(crit, omitido),
        _paso_gravedad(grav, campos, omitido),
        _paso_duplicado(dup, omitido),
        _paso_plazo(pl, grav, omitido),
        _paso_revision(prio, puntos, tri, omitido),
        _paso_mejora(omitido),
    ]
    return {
        "huella": huella, "version_reglas": VERSION_REGLAS, "aviso": AVISO,
        "entrada": {"canal": canal, "canal_nombre": L.CANALES[canal], "fecha_recepcion": recepcion.isoformat(),
                    "caracteres": len(texto), "palabras": len(texto.split())},
        "campos": _campos_publicos(campos),
        "resumen": {
            "veredicto_triage": tri["veredicto"], "puntaje_triage": tri["puntaje"], "hay_evento": not omitido,
            "caso_valido": crit["valido"] and not omitido, "criterios_faltantes": [f["id"] for f in crit["faltantes"]],
            "grave": grav["grave"] and not omitido, "nivel_gravedad": grav["nivel"] if not omitido else "no_aplica",
            "posible_duplicado": dup["posible_duplicado"] and not omitido,
            "plazo_estado": pl["estado"] if not omitido else "no_aplica", "fecha_limite": pl["fecha_limite"] if not omitido else None,
            "prioridad": prio["nivel"], "ruta": prio["ruta"], "requiere_revision_humana": True, "decision": "pendiente",
            "puntos_a_confirmar": puntos,
        },
        "pasos": pasos,
    }


def _campos_publicos(c: dict) -> dict:
    """Los campos extraídos, sin el contacto del notificador (solo si existe)."""
    return {"paciente": {k: v for k, v in c["paciente"].items() if not k.endswith("_evidencia")},
            "notificador": {"rol": c["notificador"]["rol"], "rol_etiqueta": c["notificador"]["rol_etiqueta"],
                            "contacto": c["notificador"]["contacto"]},
            "farmacos": [{k: v for k, v in f.items() if k not in ("negado",)} for f in c["farmacos"]],
            "reacciones": [{k: v for k, v in r.items()} for r in c["reacciones"]],
            "fechas": c["fechas"], "desenlace": c["desenlace"]}


# ── Construcción de cada paso (lo que se muestra) ───────────────────────────────────────────────────────
def _paso(id_, fase, numero, titulo, herramienta, estado, resumen, items, notas=None) -> dict:
    return {"id": id_, "fase": fase, "numero": numero, "titulo": titulo, "herramienta": herramienta, "estado": estado,
            "resumen": resumen, "items": items, "notas": notas or []}


def _paso_recepcion(canal, recepcion, texto):
    return _paso("recepcion", 1, "1", "Recepción en la cola de entrada", "Conectores de canal y cola de entrada", "ok",
                 f"Comunicación recibida por {L.CANALES[canal].lower()} el {recepcion.isoformat()}.",
                 [_item("Canal", L.CANALES[canal], "ok"), _item("Fecha de recepción", recepcion.isoformat(), "ok"),
                  _item("Tamaño", f"{len(texto)} caracteres · {len(texto.split())} palabras", "info")],
                 ["La fecha y hora de recepción es la que cuenta para los plazos."])


def _paso_privacidad(pii, tri):
    por_tipo: dict[str, int] = {}
    for o in pii["ocultos"]:
        por_tipo[o["tipo"]] = por_tipo.get(o["tipo"], 0) + 1
    items = [_item(t, f"{n} oculto(s)", "ok") for t, n in por_tipo.items()] or [_item("Datos personales", "No se detectaron identificadores", "info")]
    items.append(_item("Se conserva del paciente", "solo iniciales, edad y sexo (si el texto los trae)", "info"))
    estado = "ok"
    notas = ["El resultado muestra valores verificados y datos enmascarados."]
    if tri["inyeccion"]:
        estado = "alerta"
        items.append(_item("Instrucciones incrustadas", f"{len(tri['inyeccion'])} detectada(s): se tratan como dato, nunca como orden", "alerta", tri["inyeccion"][0]))
        notas.append("El modelo no tiene acceso a acciones externas: una orden escondida en el texto no cambia el resultado.")
    return _paso("privacidad", 2, "2", "Transcripción y datos personales", "Azure AI Speech (llamadas) y Azure AI Language: PII", estado,
                 f"{len(pii['ocultos'])} dato(s) personal(es) ocultado(s)." if pii["ocultos"] else "Sin identificadores que ocultar.",
                 items, notas)


def _paso_triage(tri):
    nombres = {"posible_evento": "Posible reacción adversa", "duda": "Con duda: va a la bandeja", "sin_evento": "Sin evento: no es un caso"}
    s = tri["senales"]
    items = [_item("Veredicto", nombres[tri["veredicto"]], "ok" if tri["veredicto"] != "sin_evento" else "info"),
             _item("Puntaje", f"{tri['puntaje']:.2f}", "info"),
             _item("Evento descrito", "sí" if s["reaccion"] else "no", "ok" if s["reaccion"] else "falta"),
             _item("Medicamento mencionado", "sí" if s["farmaco"] else "no", "ok" if s["farmaco"] else "falta"),
             _item("Relación entre ambos", "sí" if s["vinculo"] else "no", "ok" if s["vinculo"] else "info")]
    if s["consulta_comercial"]:
        items.append(_item("Consulta comercial", "precio, disponibilidad o factura", "info", tri["evidencia_comercial"]))
    notas = ["El umbral se ajusta para no perder casos aunque aumenten las revisiones: con duda, el mensaje va a la bandeja."]
    if tri["veredicto"] == "sin_evento":
        notas.append("Un mensaje sin evento no se borra: pasa al muestreo humano periódico de descartes.")
    return _paso("triage", 3, "3", "Triage: ¿hay una posible reacción adversa?", "Azure AI Language: clasificación personalizada",
                 "ok", nombres[tri["veredicto"]] + f" (puntaje {tri['puntaje']:.2f}).", items, notas)


def _omitir(id_, fase, numero, titulo, herramienta):
    return _paso(id_, fase, numero, titulo, herramienta, "omitido",
                 "No se ejecuta: el triage no encontró un posible evento.", [],
                 ["La comunicación va al muestreo humano de descartes y no se borra."])


def _paso_entidades(c, omitido):
    if omitido:
        return _omitir("entidades", 4, "4.1", "Extracción de entidades", "Text Analytics for health")
    p, items = c["paciente"], []
    items.append(_item("Paciente · iniciales", p["iniciales"] or "no informadas", "ok" if p["iniciales"] else "falta", p["iniciales_evidencia"]))
    items.append(_item("Paciente · edad", f"{p['edad']} años" if p["edad"] is not None else "no informada", "ok" if p["edad"] is not None else "falta", p["edad_evidencia"]))
    items.append(_item("Paciente · sexo", {"F": "Femenino", "M": "Masculino"}.get(p["sexo"], "no informado"), "ok" if p["sexo"] else "falta", p["sexo_evidencia"]))
    n = c["notificador"]
    items.append(_item("Notificador", n["rol_etiqueta"] or "no identificado", "ok" if n["rol"] else "falta", n["evidencia"]))
    for f in c["farmacos"]:
        det = " · ".join(x for x in (f["dosis"], f["frecuencia"]) if x)
        items.append(_item("Fármaco", f["nombre"] + (f" ({det})" if det else "") + ("" if f["catalogado"] else " · fuera de catálogo"),
                           "ok" if f["catalogado"] else "alerta", f["evidencia"]))
    if not c["farmacos"]:
        items.append(_item("Fármaco", "ninguno identificado", "falta"))
    for r in c["reacciones"]:
        items.append(_item("Reacción", f"{r['evidencia']['texto']} · término sugerido: {r['termino_sugerido']}" + (" · con duda" if r["aserto"] == "duda" else ""),
                           "alerta" if r["aserto"] == "duda" else "ok", r["evidencia"]))
    if not c["reacciones"]:
        items.append(_item("Reacción", "ninguna identificada", "falta"))
    for r in c["reacciones_negadas"]:
        items.append(_item("Reacción negada", f"{r['evidencia']['texto']} (el texto dice que no ocurrió)", "info", r["evidencia"]))
    etiquetas = {"inicio_farmaco": "Fecha · inicio del medicamento", "inicio_reaccion": "Fecha · inicio de la reacción",
                 "hospitalizacion": "Fecha · hospitalización", "otra": "Fecha · otra"}
    for f in c["fechas"]:
        items.append(_item(etiquetas[f["tipo"]], f["fecha"] + (" (relativa a la recepción)" if f["origen"] == "relativa" else ""), "ok", f["evidencia"]))
    items.append(_item("Desenlace", c["desenlace"].replace("_", " "), "ok" if c["desenlace"] != "desconocido" else "info", c["desenlace_evidencia"]))
    return _paso("entidades", 4, "4.1", "Extracción de entidades", "Text Analytics for health",
                 "ok", f"{len(c['farmacos'])} fármaco(s), {len(c['reacciones'])} reacción(es) y {len(c['fechas'])} fecha(s) extraídos.", items,
                 ["Cada campo muestra la evidencia que activó la regla de extracción.",
                  "Los términos en inglés son una codificación sugerida de ejemplo: la valida el diccionario MedDRA con licencia."])


def _paso_criterios(crit, omitido):
    if omitido:
        return _omitir("criterios", 4, "4.2", "Los cuatro criterios mínimos de un caso válido", "Azure OpenAI (salida estructurada)")
    items = [_item(i["criterio"], ("cumple · " if i["cumple"] else "falta · ") + i["detalle"], "ok" if i["cumple"] else "falta") for i in crit["criterios"]]
    resumen = "Caso válido: los cuatro criterios están completos." if crit["valido"] else \
        f"Caso aún no notificable: faltan {len(crit['faltantes'])} criterio(s); exige seguimiento."
    notas = [] if crit["valido"] else ["Quien notifica recibe una solicitud de seguimiento precisa: " + "; ".join(f["seguimiento"].lower() for f in crit["faltantes"]) + "."]
    return _paso("criterios", 4, "4.2", "Los cuatro criterios mínimos de un caso válido", "Azure OpenAI (salida estructurada)",
                 "ok" if crit["valido"] else "alerta", resumen, items, notas)


def _paso_gravedad(g, c, omitido):
    if omitido:
        return _omitir("gravedad", 4, "4.3", "Gravedad según criterios regulatorios", "Azure OpenAI (salida estructurada)")
    items = [_item(x["criterio"], "se cumple", "alerta", x["evidencia"]) for x in g["criterios"]]
    items += [_item(x["criterio"], "el texto lo descarta", "info", x["evidencia"]) for x in g["descartados"]]
    if not items:
        items = [_item("Criterios de gravedad", "ninguno se cumple con lo informado", "ok")]
    nombres = {"mortal_o_amenaza_vital": "Grave · muerte o amenaza para la vida", "grave": "Grave", "no_grave": "No grave con lo informado"}
    return _paso("gravedad", 4, "4.3", "Gravedad según criterios regulatorios", "Azure OpenAI (salida estructurada)",
                 "alerta" if g["grave"] else "ok", nombres[g["nivel"]] + ".", items,
                 ["Criterios: muerte, amenaza para la vida, hospitalización, discapacidad persistente, anomalía congénita y evento médicamente importante. "
                  "La negación se respeta («no requirió hospitalización» no cuenta). La sugerencia la confirma el especialista."])


def _paso_duplicado(d, omitido):
    if omitido:
        return _omitir("duplicado", 4, "4.4", "Posible duplicado", "Base de seguridad (Oracle Argus Safety o equivalente)")
    items = [_item(f"{c['id']} · {c['titulo']}", f"similitud {c['similitud']:.2f}" + (" · posible duplicado" if c["posible_duplicado"] else ""),
                   "alerta" if c["posible_duplicado"] else "info") for c in d["coincidencias"]]
    if not items:
        items = [_item("Casos comparables", "ninguno con datos en común", "ok")]
    resumen = (f"Posible duplicado de {d['coincidencias'][0]['id']}." if d["posible_duplicado"]
               else f"Sin duplicados entre {d['comparados']} caso(s) de la base de demostración.")
    return _paso("duplicado", 4, "4.4", "Posible duplicado", "Base de seguridad (Oracle Argus Safety o equivalente)",
                 "alerta" if d["posible_duplicado"] else "ok", resumen, items,
                 [f"Se comparan medicamento, reacción, edad, sexo, iniciales y fecha de inicio; umbral {d['umbral']:.2f}. "
                  "Solo decide el especialista si se fusiona."])


def _paso_plazo(p, g, omitido):
    if omitido:
        return _omitir("plazo", 4, "4.5", "Plazo de notificación", "Reglas de plazo (NOM-220-SSA1-2016)")
    if not p["aplica"]:
        return _paso("plazo", 4, "4.5", "Plazo de notificación", "Reglas de plazo (NOM-220-SSA1-2016)", "ok",
                     "No es grave: sin plazo individual acelerado en este simulador.",
                     [_item("Fecha de recepción", p["fecha_recepcion"], "ok"), _item("Plazo individual", "no aplica (no grave con lo informado)", "info")],
                     ["El caso se evalúa y se incluye en el seguimiento periódico; si el especialista lo reclasifica como grave, el plazo empieza a correr desde la recepción."])
    nombres = {"en_plazo": "En plazo", "por_vencer": "Por vencer", "vencido": "Vencido"}
    items = [_item("Fecha de recepción (día cero)", p["fecha_recepcion"], "ok"),
             _item("Plazo", f"{p['dias_plazo']} días naturales (parámetro de demostración)", "info"),
             _item("Fecha límite", p["fecha_limite"], "alerta" if p["estado"] != "en_plazo" else "ok"),
             _item("Días transcurridos", str(p["dias_transcurridos"]), "info"),
             _item("Días restantes", str(p["dias_restantes"]), "alerta" if p["estado"] != "en_plazo" else "ok")]
    return _paso("plazo", 4, "4.5", "Plazo de notificación", "Reglas de plazo (NOM-220-SSA1-2016)",
                 "ok" if p["estado"] == "en_plazo" else "alerta", f"{nombres[p['estado']]}: vence el {p['fecha_limite']}.", items,
                 ["Los días son naturales y se cuentan desde que la empresa conoce el caso (la recepción). El valor del plazo es un parámetro de "
                  "demostración: lo confirma el responsable sanitario con el texto vigente de la NOM-220."])


def _paso_revision(prio, puntos, tri, omitido):
    niveles = {"urgente": "Urgente", "alta": "Alta", "media": "Media", "normal": "Normal"}
    items = [_item("Prioridad en la bandeja", niveles[prio["nivel"]], "alerta" if prio["nivel"] in ("urgente", "alta") else "info"),
             _item("Decisión", "pendiente: la toma un especialista de farmacovigilancia", "alerta"),
             _item("Acciones del especialista", "aceptar · corregir · rechazar", "info")]
    if omitido:
        items.append(_item("Ruta", "muestreo humano de descartes (no se borra)", "info"))
    for q in puntos:
        items.append(_item("Confirmar", q, "alerta"))
    return _paso("revision", 5, "5", "Revisión humana obligatoria", "Base de seguridad (Oracle Argus Safety o equivalente)", "alerta",
                 "Pendiente de revisión: ningún caso se notifica ni se descarta sin un especialista.", items,
                 ["Cada decisión y corrección se registra con el fragmento que la justifica."])


def _paso_mejora(omitido):
    return _paso("mejora", 6, "6", "Mejora continua", "Azure Machine Learning y Power BI", "info",
                 "Lo que se registraría para medir y recalibrar.",
                 [_item("Registro", "sugerencia del sistema, evidencia y decisión humana", "info"),
                  _item("Indicadores", "sensibilidad del triage, tiempo a caso estructurado, cumplimiento de plazos y exactitud por campo", "info"),
                  _item("Correcciones", "alimentan la evaluación periódica y el reentrenamiento controlado", "info")],
                 ["En esta demostración no se guarda nada del texto."])


# ══════════════════════════ base de demostración ══════════════════════════
FECHA_BASE_MUESTRAS = date(2026, 12, 6)


def muestras_a_fecha(casos: list[dict], hoy: date) -> list[dict]:
    """Traslada las muestras y sus fechas de calendario sin cambiar los intervalos del conjunto."""
    desfase = hoy - FECHA_BASE_MUESTRAS
    if not desfase:
        return casos
    meses = {numero: nombre for nombre, numero in reversed(L.MESES.items())}
    resultado = []
    for caso in casos:
        recepcion = date.fromisoformat(caso["fecha_recepcion"])
        texto = normalizar(caso["texto"])
        fechas = sorted(_fechas_calendario(aplanar(texto), recepcion), key=lambda par: par[0].start(), reverse=True)
        for coincidencia, fecha in fechas:
            nueva = fecha + desfase
            escrita = f"{nueva.day} de {meses[nueva.month]} de {nueva.year:04d}"
            texto = texto[:coincidencia.start()] + escrita + texto[coincidencia.end():]
        resultado.append({**caso, "texto": texto, "fecha_recepcion": (recepcion + desfase).isoformat()})
    return resultado


def preparar_base(casos: list[dict], hasta_orden: int | None = None, parametros: dict | None = None) -> list[dict]:
    """Prepara la huella y fecha de cada muestra. El orden excluye la muestra actual y las que le siguen."""
    base = []
    for c in sorted(casos, key=lambda x: x["orden"]):
        if hasta_orden is not None and c["orden"] >= hasta_orden:
            continue
        recepcion = date.fromisoformat(c["fecha_recepcion"])
        pii = seudonimizar(normalizar(c["texto"]))
        campos = extraer(pii["texto"], pii, recepcion)
        base.append({"id": c["id"], "titulo": c["titulo"], "fecha_recepcion": recepcion, "huella": huella_caso(campos)})
    return base
