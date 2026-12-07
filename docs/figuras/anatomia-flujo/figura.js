/*
 * Figura viva: la línea de entrada de casos de Pulso FV, estación por estación.
 * Todo texto y cifra visibles salen de FlujoModelo (modelo.js). Sin módulos ni scripts en línea (CSP script-src 'self').
 * Parámetros de URL: ?paso=1…9 (fija la estación inicial y no recorre solo), ?quieto (sin recorrido automático).
 */
(function () {
  "use strict";
  const K = window.IsoKit;
  const M = window.FlujoModelo;
  const stage = document.querySelector(".fl-stage");
  if (!K || !M || !stage) return;

  const GEO = JSON.parse(stage.getAttribute("data-geo"));
  const P = GEO.P;
  const N = M.PASOS.length;
  const svg = stage.querySelector("svg");
  const $ = (sel, root) => (root || svg).querySelector(sel);
  const $$ = (sel, root) => Array.from((root || svg).querySelectorAll(sel));
  const still = window.matchMedia("(prefers-reduced-motion: reduce)");
  const params = new URLSearchParams(location.search);
  const clamp = (v, lo, hi) => Math.min(hi, Math.max(lo, v));

  const ui = {
    actor: document.querySelector('[data-lectura="actor"]'),
    quien: document.querySelector('[data-lectura="quien"]'),
    titulo: document.querySelector('[data-lectura="titulo"]'),
    herr: document.querySelector('[data-lectura="herramienta"]'),
    texto: document.querySelector('[data-lectura="texto"]'),
    cifras: document.querySelector('[data-lectura="cifras"]'),
    corner: document.querySelector("[data-readout]"),
    chips: $$(".fl-paso", document),
    prev: document.querySelector('[data-accion="anterior"]'),
    next: document.querySelector('[data-accion="siguiente"]'),
    tour: document.querySelector('[data-accion="recorrer"]'),
    canales: $$("button[data-canal]", document),
  };
  const folio = $('[data-part="folio"]');
  const tacos = $('[data-part="tacos"]');
  const haz = $('[data-part="haz"]');
  const st = Array.from({ length: N }, (_, i) => $$(`[data-st="${i}"]`));
  const lamp = (i, id) => $(`[data-st="${i}"] [data-lamp="${id}"]`);
  const lamps = {
    triage: ["posible", "duda", "sin"].map((id) => lamp(2, id)),
    crit: [0, 1, 2, 3].map((t) => lamp(4, "c" + t)),
    grav: [0, 1, 2, 3, 4, 5].map((t) => lamp(5, "g" + t)),
    igual: lamp(6, "igual"),
  };
  const tags = $$('[data-st="3"] [data-part="tag"]');
  const masks = $$('[data-st="1"] [data-part="mascara"]');
  const manec = $('[data-st="0"] [data-part="manecilla"]');
  const reloj = $('[data-st="7"] [data-part="reloj"]');
  const barrido = $('[data-st="3"] [data-part="barrido"]');
  const sellos = [0, N - 1].map((i) => ({ i, el: $(`[data-st="${i}"][data-part="sello"]`) }));
  const canalEls = $$('[data-part="canal"]');
  const desde = $$("[data-desde]");

  let target = 0;
  let canal = 0;
  let x = GEO.xs[0];
  let act = new Array(N).fill(0);
  let since = new Array(N).fill(0); // segundos desde que la estación se activó
  let touring = !still.matches && !params.has("quieto") && !params.has("paso");
  let frame = 0;
  let last = 0;
  let visible = true;
  let tourClock = 0;
  let drawnStep = -1;
  const off = (dx, dz) => K.translateAlong(P, [dx, 0, dz]);

  function texto() {
    const p = M.PASOS[target];
    const a = M.ACTORES[p.actor];
    ui.actor.textContent = a.etiqueta;
    ui.actor.setAttribute("data-actor", { conector: "con", ia: "ia", reglas: "reg", persona: "per" }[p.actor]);
    ui.quien.textContent = a.frase;
    ui.titulo.textContent = `Paso ${p.numero} · ${p.titulo}`;
    ui.herr.textContent = p.herramienta;
    ui.texto.textContent = p.texto;
    ui.cifras.textContent = p.cifras + (target === 0 ? " · canal: " + M.CANALES[canal].nombre : "");
    const lectura = `Estación ${target + 1} de ${N} · ${a.etiqueta}`;
    if (ui.corner) ui.corner.textContent = lectura;
    stage.setAttribute("aria-valuenow", String(target + 1));
    stage.setAttribute("aria-valuetext", `Paso ${p.numero} de ${N} estaciones: ${p.titulo}. ${a.frase}.`);
    ui.chips.forEach((c, t) => c.setAttribute("aria-pressed", String(t === target)));
    ui.prev.disabled = target === 0;
    ui.next.disabled = target === N - 1;
    ui.canales.forEach((c, t) => c.setAttribute("aria-pressed", String(t === canal)));
    desde.forEach((el) => (Number(el.getAttribute("data-desde")) <= target ? el.setAttribute("data-on", "") : el.removeAttribute("data-on")));
    masks.forEach((m) => (target >= 1 ? m.setAttribute("data-on", "") : m.removeAttribute("data-on")));
    drawnStep = target;
  }

  function lampOn(el, on, kind) {
    if (!el) return;
    if (on) el.setAttribute("data-on", kind || "");
    else el.removeAttribute("data-on");
  }

  function draw(time) {
    folio.setAttribute("transform", off(x, 0));
    tacos.setAttribute("d", beltTacos(x));
    st.forEach((els, i) => els.forEach((el) => (act[i] > 0.5 ? el.setAttribute("data-active", "") : el.removeAttribute("data-active"))));
    const calm = still.matches;
    // estación 1 y 9: el sello baja sobre el folio
    sellos.forEach(({ i, el }) => {
      const beat = calm ? 1 : 0.5 + 0.5 * Math.sin(time * 2.4 - Math.PI / 2);
      el.setAttribute("transform", off(0, -20 * act[i] * beat));
    });
    if (manec) manec.setAttribute("transform", `rotate(${act[0] * 360 * clamp(since[0] / 3, 0, 1)} -5 0)`);
    if (reloj) reloj.setAttribute("transform", `rotate(${act[7] * 360 * clamp(since[7] / 3.2, 0, 1)} -4.5 0)`);
    // paso 3: triage
    lampOn(lamps.triage[0], act[2] > 0.5, "");
    // paso 4.1: marcas y haz sobre el folio
    tags.forEach((t) => (act[3] > 0.5 && since[3] > 0.6 ? t.setAttribute("data-on", "") : t.removeAttribute("data-on")));
    const sweep = act[3] > 0.05 ? (calm ? 0.5 : 0.5 + 0.5 * Math.sin(time * 2.2)) : 0;
    haz.setAttribute("d", K.lineOnTop([-10 + sweep * 20, -8.4], [-10 + sweep * 20, 8.4], GEO.folioZ + 0.03, P));
    haz.style.opacity = String(act[3] * 0.9);
    if (barrido) {
      barrido.setAttribute("transform", `translate(${(sweep * 20).toFixed(2)} 0)`);
      barrido.style.opacity = String(act[3]);
    }
    // paso 4.2: los cuatro criterios se encienden uno tras otro
    const n42 = act[4] > 0.5 ? (calm ? 4 : Math.min(4, Math.floor(since[4] * 1.8) + 1)) : 0;
    lamps.crit.forEach((l, t) => lampOn(l, t < n42, ""));
    // paso 4.3: los seis criterios se revisan de uno en uno
    const n43 = act[5] > 0.5 ? (calm ? -1 : Math.floor(since[5] * 2.4) % 8) : -2;
    lamps.grav.forEach((l, t) => lampOn(l, n43 === -1 ? t === 0 : t === n43, "aviso"));
    // paso 4.4: el comparador parpadea
    lampOn(lamps.igual, act[6] > 0.5 && (calm || Math.floor(time * 2.4) % 2 === 0), "aviso");
    // buzón: el canal elegido
    canalEls.forEach((c, t) => (t === canal ? c.setAttribute("data-on", "") : c.removeAttribute("data-on")));
  }

  function beltTacos(px) {
    const d = [];
    const o = ((px % 16) + 16) % 16;
    for (let u = GEO.belt.x0 + 14 + o; u < GEO.belt.x1 - 10; u += 16) d.push(K.lineOnTop([u, GEO.belt.y0 + 4], [u, GEO.belt.y1 - 4], GEO.beltZ, P));
    return d.join("");
  }

  function tick(now) {
    const dt = last ? Math.min((now - last) / 1000, 1 / 30) : 1 / 60;
    last = now;
    const calm = still.matches;
    if (touring) {
      tourClock += dt;
      if (tourClock > 3.8) {
        tourClock = 0;
        goto(target === N - 1 ? 0 : target + 1, true);
      }
    }
    const want = GEO.xs[target];
    const rapido = target === 0 && x > GEO.xs[1];
    x = calm ? want : x + (want - x) * (1 - Math.exp(-dt / (rapido ? 0.18 : 0.5)));
    if (Math.abs(want - x) < 0.02) x = want;
    const llego = Math.abs(want - x) < 6;
    let moving = x !== want;
    for (let i = 0; i < N; i++) {
      const goal = i === target && llego ? 1 : 0;
      const prev = act[i];
      act[i] = calm ? goal : prev + (goal - prev) * (1 - Math.exp(-dt / 0.28));
      if (Math.abs(goal - act[i]) < 0.004) act[i] = goal;
      since[i] = goal ? since[i] + dt : 0;
      if (act[i] !== goal) moving = true;
    }
    draw(now / 1000);
    // sin recorrido y todo asentado, solo siguen las animaciones de la estación activa
    const cycling = !calm && (target === 3 || target === 4 || target === 5 || target === 6 || target === 0 || target === 7 || target === N - 1);
    frame = visible && (moving || touring || cycling) ? requestAnimationFrame(tick) : 0;
  }
  const run = () => { if (!frame && visible) { last = 0; frame = requestAnimationFrame(tick); } };

  function goto(i, auto) {
    const nx = clamp(i, 0, N - 1);
    if (!auto) stopTour();
    if (nx !== target) since[target] = 0;
    target = nx;
    texto();
    run();
  }
  function stopTour() {
    touring = false;
    if (ui.tour) ui.tour.setAttribute("aria-pressed", "false");
  }

  ui.prev.addEventListener("click", () => goto(target - 1));
  ui.next.addEventListener("click", () => goto(target + 1));
  ui.chips.forEach((c, t) => c.addEventListener("click", () => goto(t)));
  ui.canales.forEach((c, t) => c.addEventListener("click", () => { canal = t; stopTour(); goto(0); texto(); run(); }));
  ui.tour.addEventListener("click", () => {
    touring = !touring;
    tourClock = 0;
    ui.tour.setAttribute("aria-pressed", String(touring));
    run();
  });
  stage.addEventListener("keydown", (e) => {
    const keys = { ArrowRight: 1, ArrowDown: 1, ArrowLeft: -1, ArrowUp: -1 };
    if (e.key in keys) { e.preventDefault(); goto(target + keys[e.key]); }
    else if (e.key === "Home") { e.preventDefault(); goto(0); }
    else if (e.key === "End") { e.preventDefault(); goto(N - 1); }
  });
  // pulsar una estación en el dibujo la elige
  stage.addEventListener("click", (e) => {
    const g = e.target.closest && e.target.closest("[data-st]");
    if (g) goto(Number(g.getAttribute("data-st")));
    else stage.focus({ preventScroll: true });
  });
  new IntersectionObserver((entries) => { visible = entries[entries.length - 1].isIntersecting; if (visible) run(); }, { rootMargin: "120px 0px" }).observe(stage);

  if (params.has("paso")) target = clamp(parseInt(params.get("paso"), 10) - 1 || 0, 0, N - 1);
  if (params.has("canal")) canal = clamp(M.CANALES.findIndex((c) => c.id === params.get("canal")), 0, 3);
  x = GEO.xs[target];
  act = act.map((_, i) => (i === target ? 1 : 0));
  since = since.map((_, i) => (i === target ? 5 : 0));
  if (touring && ui.tour) ui.tour.setAttribute("aria-pressed", "true");
  texto();
  draw(0);
  run();
  // para pruebas y capturas: avanzar sin esperar la animación
  window.__fl = { goto: (i) => { goto(i); }, estado: () => ({ target, x, touring }) };
})();
