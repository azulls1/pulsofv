/*
 * Figura viva: el tablero de gravedad y plazo de Pulso FV.
 * Cada interruptor tiene dos pistas (el texto menciona el criterio / el texto lo niega); la aguja de prioridad y el reloj
 * del plazo salen de GravedadModelo (modelo.js), el mismo cálculo de flujo.py. Sin módulos ni scripts en línea (CSP).
 * Parámetros de URL: ?ej=negacion|muerte|ninguno, ?dias=0…20, ?quieto (sin demostración automática).
 * Teclado (con la figura enfocada): 1 a 6 alternan el criterio; Mayús + 1 a 6 alternan el «No»; ← → cambian los días.
 */
(function () {
  "use strict";
  const K = window.IsoKit;
  const M = window.GravedadModelo;
  const stage = document.querySelector(".gv-stage");
  if (!K || !M || !stage) return;

  const GEO = JSON.parse(stage.getAttribute("data-geo"));
  const P = GEO.P;
  const NC = GEO.nc;
  const svg = stage.querySelector("svg");
  const $ = (sel, root) => (root || svg).querySelector(sel);
  const $$ = (sel, root) => Array.from((root || svg).querySelectorAll(sel));
  const doc = (sel) => document.querySelector(sel);
  const still = window.matchMedia("(prefers-reduced-motion: reduce)");
  const params = new URLSearchParams(location.search);
  const clamp = (v, lo, hi) => Math.min(hi, Math.max(lo, v));
  const up = K.axisVector(P, [0, 0, 1]);
  const lift = (dz) => `translate(${(up[0] * dz).toFixed(2)}px, ${(up[1] * dz).toFixed(2)}px)`;
  const angPrio = (v) => GEO.a0 + (GEO.span * v) / GEO.max;

  const EJEMPLOS = {
    negacion: { texto: [1, 0, 1, 0, 0, 0], no: [1, 0, 0, 0, 0, 0], dias: 5 },
    muerte: { texto: [1, 0, 0, 0, 0, 0], no: [0, 0, 0, 0, 0, 0], dias: 5 },
    ninguno: { texto: [0, 0, 0, 0, 0, 0], no: [0, 0, 0, 0, 0, 0], dias: 5 },
  };
  const estado = { texto: [...EJEMPLOS.negacion.texto], no: [...EJEMPLOS.negacion.no], dias: EJEMPLOS.negacion.dias };
  let ejemplo = "negacion";

  const el = {
    pulgar: (i, kind) => $(`[data-part="pulgar"][data-i="${i}"][data-k="${kind}"]`),
    compuerta: (i) => $(`[data-part="compuerta"][data-i="${i}"]`),
    lampara: (i) => $(`[data-lampara="${i}"]`),
    linea: (i) => $(`[data-linea="${i}"]`),
    nivel: $$("[data-nivel]"),
    aguja: $('[data-part="aguja-prio"]'),
    reloj: $('[data-part="aguja-plazo"]'),
    tapa: $('[data-part="tapa-plazo"]'),
    puntaje: $('[data-svg="puntaje"]'),
    plazoTxt: $('[data-svg="plazo"]'),
    corner: doc("[data-readout]"),
    rango: doc('[data-control="dias"]'),
    diasOut: doc('[data-lectura="dias"]'),
    gravedad: doc('[data-lectura="gravedad"]'),
    plazo: doc('[data-lectura="plazo"]'),
    prioridad: doc('[data-lectura="prioridad"]'),
    demo: doc('[data-accion="demo"]'),
    ejemplos: $$("[data-ejemplo]", document),
    toggles: $$("button[data-k][data-i]", document),
  };

  const model = () => {
    const texto = {}, no = {};
    M.CRITERIOS.forEach((c, i) => { texto[c.id] = !!estado.texto[i]; no[c.id] = !!estado.no[i]; });
    return M.evaluar({ texto, no, dias: estado.dias });
  };
  const unos = (a) => a.map(Number);

  function render() {
    const r = model();
    M.CRITERIOS.forEach((c, i) => {
      const t = !!estado.texto[i], n = !!estado.no[i];
      const cuenta = t && !n;
      const est = !t ? "off" : n ? "negado" : "on";
      el.pulgar(i, "texto").style.transform = lift(t ? GEO.thumb.z1 - GEO.thumb.z0 : 0);
      el.pulgar(i, "no").style.transform = lift(n ? GEO.thumb.z1 - GEO.thumb.z0 : 0);
      const comp = el.compuerta(i);
      comp.style.transform = lift(n ? -GEO.shutter.down : 0);
      if (n) comp.setAttribute("data-on", ""); else comp.removeAttribute("data-on");
      el.lampara(i).setAttribute("data-estado", cuenta ? "on" : t ? "negado" : "off");
      const linea = el.linea(i);
      linea.setAttribute("data-estado", est);
      const frase = t ? (n ? c.negada : "El paciente " + c.frase) : "—";
      linea.querySelector('[data-svg="frase"]').textContent = t ? (n ? c.negada : c.frase) : "—";
      const card = doc(`[data-crit="${i}"]`);
      card.setAttribute("data-estado", est);
      doc(`[data-lectura="frase-${i}"]`).textContent = t ? "«" + (n ? c.negada : c.frase) + "»" : "—";
      doc(`[data-lectura="estado-${i}"]`).textContent = !t ? "No aparece en el texto" : n ? "El texto lo niega: no cuenta" : "Cuenta como criterio de gravedad";
      void frase;
    });
    el.toggles.forEach((b) => b.setAttribute("aria-pressed", String(!!estado[b.getAttribute("data-k")][Number(b.getAttribute("data-i"))])));
    // aguja y reloj
    el.aguja.style.transform = `rotate(${angPrio(r.puntaje)}deg)`;
    el.puntaje.textContent = r.puntaje + " PTS";
    const aplica = r.plazo.aplica;
    el.reloj.style.transform = `rotate(${(estado.dias + 0.5) * GEO.angDia}deg)`;
    if (aplica) el.tapa.setAttribute("data-off", ""); else el.tapa.removeAttribute("data-off");
    el.plazoTxt.textContent = !aplica ? "—" : r.plazo.estado === "vencido" ? "VENCIDO" : r.plazo.estado === "por_vencer" ? "QUEDAN " + r.plazo.dias_restantes : "DÍA " + estado.dias + " / " + r.plazo.dias_plazo;
    // niveles de gravedad del visor
    el.nivel.forEach((n) => (n.getAttribute("data-nivel") === r.nivelGravedad ? n.setAttribute("data-on", "") : n.removeAttribute("data-on")));
    // lecturas
    el.rango.value = String(estado.dias);
    el.diasOut.textContent = String(estado.dias);
    el.gravedad.textContent = M.GRAVEDADES[r.nivelGravedad] + (r.efectivos.length ? " · cuenta: " + M.CRITERIOS.filter((c) => r.efectivos.includes(c.id)).map((c) => c.nombre.toLowerCase()).join(", ") : "");
    el.plazo.textContent = !aplica
      ? "Sin plazo individual: el caso no es grave con lo informado"
      : `${M.PLAZOS[r.plazo.estado]} · día ${estado.dias} de ${r.plazo.dias_plazo} desde la recepción · ` + (r.plazo.dias_restantes >= 0 ? `quedan ${r.plazo.dias_restantes} día(s)` : `vencido hace ${-r.plazo.dias_restantes} día(s)`);
    el.prioridad.textContent = `${M.NIVELES[r.prioridad]} · ${r.puntaje} de ${M.PUNTAJE_MAX} puntos`;
    if (el.corner) el.corner.textContent = `${M.NIVELES[r.prioridad]} · ${r.puntaje} pts · ${M.PLAZOS[r.plazo.estado]}`;
    el.ejemplos.forEach((b) => b.setAttribute("aria-pressed", String(b.getAttribute("data-ejemplo") === ejemplo)));
  }

  function tocar() { stopDemo(); ejemplo = ""; }
  function alternar(i, kind) { tocar(); estado[kind][i] = estado[kind][i] ? 0 : 1; render(); }
  function fijarDias(d) { tocar(); estado.dias = clamp(Math.round(d), 0, 20); render(); }
  function aplicar(nombre) {
    const e = EJEMPLOS[nombre];
    estado.texto = [...e.texto]; estado.no = [...e.no]; estado.dias = e.dias;
    ejemplo = nombre;
    render();
  }

  // ---- demostración: recorre los casos de la caja de la derecha sin que nadie toque nada ----
  const GUION = [
    () => aplicar("negacion"),
    () => { estado.no[0] = 0; ejemplo = ""; render(); },
    () => { estado.no[0] = 1; estado.dias = 13; render(); },
    () => { estado.dias = 17; render(); },
    () => aplicar("ninguno"),
  ];
  let demo = false, paso = 0, timer = 0;
  function pasoDemo() {
    GUION[paso % GUION.length]();
    paso++;
    timer = setTimeout(pasoDemo, 3600);
  }
  function startDemo() { demo = true; el.demo.setAttribute("aria-pressed", "true"); clearTimeout(timer); timer = setTimeout(pasoDemo, 300); }
  function stopDemo() { demo = false; clearTimeout(timer); el.demo.setAttribute("aria-pressed", "false"); }

  el.toggles.forEach((b) => b.addEventListener("click", () => alternar(Number(b.getAttribute("data-i")), b.getAttribute("data-k"))));
  $$(".fv2-golpe[data-i]").forEach((r) => r.addEventListener("click", () => alternar(Number(r.getAttribute("data-i")), r.getAttribute("data-k"))));
  el.ejemplos.forEach((b) => b.addEventListener("click", () => { stopDemo(); aplicar(b.getAttribute("data-ejemplo")); }));
  el.rango.addEventListener("input", () => fijarDias(Number(el.rango.value)));
  el.demo.addEventListener("click", () => { if (demo) stopDemo(); else { paso = 0; startDemo(); } });
  stage.addEventListener("keydown", (e) => {
    const m = /^Digit([1-6])$/.exec(e.code);
    if (m) { e.preventDefault(); alternar(Number(m[1]) - 1, e.shiftKey ? "no" : "texto"); }
    else if (e.key === "ArrowRight" || e.key === "ArrowUp") { e.preventDefault(); fijarDias(estado.dias + 1); }
    else if (e.key === "ArrowLeft" || e.key === "ArrowDown") { e.preventDefault(); fijarDias(estado.dias - 1); }
    else if (e.key === "Home") { e.preventDefault(); fijarDias(0); }
    else if (e.key === "End") { e.preventDefault(); fijarDias(20); }
  });

  // ---- arrastrar sobre el reloj elige el día ----
  const cara = $('[data-cara="plazo"]');
  const golpe = $('[data-part="reloj-cara"]');
  let arrastre = false;
  function diaDesde(e) {
    const inv = cara.getScreenCTM().inverse();
    const p = new DOMPoint(e.clientX, e.clientY).matrixTransform(inv);
    let ang = (Math.atan2(p.x, -p.y) * 180) / Math.PI;
    if (ang < 0) ang += 360;
    let d = Math.floor(ang / GEO.angDia);
    if (estado.dias >= 18 && d === 0) d = 20;
    if (estado.dias <= 2 && d >= 18) d = 0;
    return d;
  }
  golpe.addEventListener("pointerdown", (e) => { arrastre = true; golpe.setPointerCapture(e.pointerId); fijarDias(diaDesde(e)); stage.focus({ preventScroll: true }); });
  golpe.addEventListener("pointermove", (e) => { if (arrastre) fijarDias(diaDesde(e)); });
  golpe.addEventListener("pointerup", () => { arrastre = false; });
  golpe.addEventListener("pointercancel", () => { arrastre = false; });

  // ---- arranque ----
  if (params.has("ej") && EJEMPLOS[params.get("ej")]) aplicar(params.get("ej"));
  if (params.has("dias")) { estado.dias = clamp(parseInt(params.get("dias"), 10) || 0, 0, 20); ejemplo = ""; }
  render();
  const visible = { v: true };
  new IntersectionObserver((entries) => { visible.v = entries[entries.length - 1].isIntersecting; if (!visible.v && demo) { /* se pausa solo fuera de pantalla */ } }, { rootMargin: "120px 0px" }).observe(stage);
  if (!still.matches && !params.has("quieto") && !params.has("ej") && !params.has("dias")) { paso = 1; startDemo(); }
  window.__gv = { set: (s) => { stopDemo(); Object.assign(estado, s); ejemplo = ""; render(); }, estado: () => ({ ...estado, r: model() }) };
})();
