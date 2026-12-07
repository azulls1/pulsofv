/*
 * Modelo de la línea de entrada de casos de Pulso FV.
 * Los pasos, sus títulos, las herramientas y los parámetros salen de dev/backend/app/flujo.py y lexico.py
 * (simulador determinista del documento, apartado 4). Un único modelo puro: la figura solo lo dibuja.
 */
(function (global) {
  "use strict";

  // Parámetros de demostración (flujo.PARAMETROS). El plazo es un parámetro: lo confirma el responsable sanitario.
  const PARAMETROS = { plazo_grave_dias: 15, dias_por_vencer: 3, umbral_posible_evento: 0.7, umbral_duda: 0.4, umbral_duplicado: 0.75 };

  // Canales de entrada (lexico.CANALES)
  const CANALES = [
    { id: "llamada", nombre: "Centro de contacto (llamada)", corto: "Llamada" },
    { id: "correo", nombre: "Correo corporativo", corto: "Correo" },
    { id: "formulario", nombre: "Formulario web", corto: "Formulario" },
    { id: "visita", nombre: "Aplicación de la fuerza de ventas", corto: "Visita" },
  ];

  // Quién actúa en cada paso, según la herramienta que el flujo le asigna:
  //   conector = conectores y cola; ia = servicio de IA; reglas = reglas y base de seguridad; persona = especialista.
  const ACTORES = {
    conector: { etiqueta: "Conector", frase: "Conector de canal, sin IA" },
    ia: { etiqueta: "IA", frase: "Actúa la IA y propone" },
    reglas: { etiqueta: "Reglas", frase: "Reglas y base de seguridad, sin IA" },
    persona: { etiqueta: "Persona", frase: "Decide una persona" },
  };

  const PASOS = [
    {
      id: "recepcion", numero: "1", corto: "Recepción", actor: "conector",
      titulo: "Recepción en la cola de entrada", herramienta: "Conectores de canal y cola de entrada",
      texto: "La comunicación llega por uno de cuatro canales y entra a la cola con su fecha y hora de recepción, que es la que cuenta para los plazos.",
      cifras: "4 canales · día cero del plazo",
    },
    {
      id: "privacidad", numero: "2", corto: "Seudonimización", actor: "ia",
      titulo: "Transcripción y datos personales", herramienta: "Azure AI Speech (llamadas) y Azure AI Language: PII",
      texto: "Oculta nombres, teléfonos, direcciones y otros identificadores que el caso no necesita; conserva solo iniciales, edad y sexo. El original queda cifrado y con acceso restringido.",
      cifras: "se conserva: iniciales, edad y sexo",
    },
    {
      id: "triage", numero: "3", corto: "Triage", actor: "ia",
      titulo: "Triage: ¿hay una posible reacción adversa?", herramienta: "Azure AI Language: clasificación personalizada",
      texto: "Con duda, el mensaje va a la bandeja; sin evento, no se borra: pasa al muestreo humano periódico de descartes. El umbral se ajusta para no perder casos.",
      cifras: "posible evento ≥ 0.70 · duda ≥ 0.40",
    },
    {
      id: "entidades", numero: "4.1", corto: "Extracción", actor: "ia",
      titulo: "Extracción de entidades", herramienta: "Text Analytics for health",
      texto: "Extrae medicamento, dosis, reacción, fechas y desenlace. Cada campo conserva el fragmento de texto que lo justifica, y se respetan la negación y la duda.",
      cifras: "cada campo con su evidencia",
    },
    {
      id: "criterios", numero: "4.2", corto: "4 criterios", actor: "ia",
      titulo: "Los cuatro criterios mínimos de un caso válido", herramienta: "Azure OpenAI (salida estructurada)",
      texto: "Paciente identificable, notificador identificable, al menos un medicamento sospechoso y al menos un evento adverso. Si falta alguno, quien notifica recibe una solicitud de seguimiento precisa.",
      cifras: "4 criterios mínimos",
    },
    {
      id: "gravedad", numero: "4.3", corto: "Gravedad", actor: "ia",
      titulo: "Gravedad según criterios regulatorios", herramienta: "Azure OpenAI (salida estructurada)",
      texto: "Evalúa seis criterios: muerte, amenaza para la vida, hospitalización, discapacidad persistente, anomalía congénita y evento médicamente importante. La negación se respeta: «No murió» no cuenta. La sugerencia la confirma el especialista.",
      cifras: "6 criterios · la negación apaga el criterio",
    },
    {
      id: "duplicado", numero: "4.4", corto: "Duplicado", actor: "reglas",
      titulo: "Posible duplicado", herramienta: "Base de seguridad (Oracle Argus Safety o equivalente)",
      texto: "Compara medicamento, reacción, edad, sexo, iniciales y fecha de inicio con los casos ya registrados. Solo decide el especialista si se fusiona.",
      cifras: "umbral de similitud 0.75",
    },
    {
      id: "plazo", numero: "4.5", corto: "Plazo", actor: "reglas",
      titulo: "Plazo de notificación", herramienta: "Reglas de plazo (NOM-220-SSA1-2016)",
      texto: "Si el caso es grave, el plazo se cuenta en días naturales desde la recepción. Los 15 días son un parámetro de demostración: lo confirma el responsable sanitario con el texto vigente de la NOM-220.",
      cifras: "15 días naturales · por vencer: últimos 3",
    },
    {
      id: "revision", numero: "5", corto: "Revisión humana", actor: "persona",
      titulo: "Revisión humana obligatoria", herramienta: "Base de seguridad (Oracle Argus Safety o equivalente)",
      texto: "Ningún caso se notifica ni se descarta sin un especialista de farmacovigilancia: acepta, corrige o rechaza. Cada decisión y corrección se registra con el fragmento que la justifica.",
      cifras: "aceptar · corregir · rechazar",
    },
  ];

  const M = { PARAMETROS, CANALES, ACTORES, PASOS };
  if (typeof module !== "undefined" && module.exports) module.exports = M;
  else global.FlujoModelo = M;
})(this);
