/*
 * Modelo del criterio de gravedad y del plazo de notificación de Pulso FV.
 * Es el mismo cálculo de dev/backend/app/flujo.py (gravedad, plazo y prioridad) y los mismos criterios de lexico.GRAVEDAD,
 * con la negación de flujo._negado. Un único modelo puro: los interruptores, la aguja y el reloj salen de aquí.
 * Se asume un caso con evento y con los cuatro criterios mínimos completos (si no, la prioridad sin gravedad sería «normal»).
 */
(function (global) {
  "use strict";

  const PARAMETROS = { plazo_grave_dias: 15, dias_por_vencer: 3 };

  // Los seis criterios regulatorios (lexico.GRAVEDAD) con una frase que el léxico sí reconoce y su forma negada.
  const CRITERIOS = [
    { id: "muerte", nombre: "Muerte", corto: "MUERTE", frase: "murió", negada: "No murió", extremo: true },
    { id: "amenaza_vital", nombre: "Amenaza para la vida", corto: "AMENAZA", frase: "tuvo un paro cardíaco", negada: "No tuvo un paro cardíaco", extremo: true },
    { id: "hospitalizacion", nombre: "Hospitalización", corto: "HOSPITAL", frase: "la internaron", negada: "No la internaron", extremo: false },
    { id: "discapacidad", nombre: "Discapacidad persistente", corto: "DISCAP.", frase: "quedó con secuelas", negada: "No quedó con secuelas", extremo: false },
    { id: "anomalia_congenita", nombre: "Anomalía congénita", corto: "CONGÉN.", frase: "nació con malformación", negada: "No nació con malformación", extremo: false },
    { id: "medicamente_importante", nombre: "Evento médicamente importante", corto: "MÉD. IMP.", frase: "presentó angioedema", negada: "No hubo angioedema", extremo: false },
  ];

  // estado: { texto: {id: bool} (el texto menciona el término), no: {id: bool} (lo niega), dias: días desde la recepción }
  function evaluar(estado) {
    const efectivos = CRITERIOS.filter((c) => estado.texto[c.id] && !estado.no[c.id]).map((c) => c.id);
    const grave = efectivos.length > 0;
    const extremos = CRITERIOS.some((c) => c.extremo && efectivos.includes(c.id));
    const nivelGravedad = extremos ? "mortal_o_amenaza_vital" : grave ? "grave" : "no_grave";
    const dias = estado.dias;
    let plazo = { aplica: false, estado: "sin_plazo_individual", dias_plazo: null, dias_restantes: null };
    if (grave) {
      const restantes = PARAMETROS.plazo_grave_dias - dias;
      const est = restantes < 0 ? "vencido" : restantes <= PARAMETROS.dias_por_vencer ? "por_vencer" : "en_plazo";
      plazo = { aplica: true, estado: est, dias_plazo: PARAMETROS.plazo_grave_dias, dias_restantes: restantes };
    }
    let puntaje = 0;
    if (grave) puntaje += 60 + (extremos ? 20 : 0) + ({ vencido: 25, por_vencer: 15 }[plazo.estado] || 0);
    const prioridad = grave && (extremos || plazo.estado === "vencido" || plazo.estado === "por_vencer") ? "urgente" : grave ? "alta" : "media";
    return { efectivos, grave, extremos, nivelGravedad, plazo, puntaje, prioridad };
  }

  const NIVELES = { urgente: "Urgente", alta: "Alta", media: "Media", normal: "Normal" };
  const PLAZOS = { en_plazo: "En plazo", por_vencer: "Por vencer", vencido: "Vencido", sin_plazo_individual: "Sin plazo individual" };
  const GRAVEDADES = { mortal_o_amenaza_vital: "Grave · muerte o amenaza para la vida", grave: "Grave", no_grave: "No grave con lo informado" };

  const M = { PARAMETROS, CRITERIOS, evaluar, NIVELES, PLAZOS, GRAVEDADES, PUNTAJE_MAX: 105 };
  if (typeof module !== "undefined" && module.exports) module.exports = M;
  else global.GravedadModelo = M;
})(this);
