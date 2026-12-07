// Recorrido del build de producción con la API local. No requiere credenciales ni toca servicios externos.
import assert from 'node:assert/strict';
import { spawn } from 'node:child_process';
import { existsSync, createReadStream, mkdtempSync, rmSync, statSync } from 'node:fs';
import http from 'node:http';
import { tmpdir } from 'node:os';
import { dirname, extname, join, resolve, sep } from 'node:path';
import { fileURLToPath } from 'node:url';
import { createRequire } from 'node:module';
import { setTimeout as espera } from 'node:timers/promises';

const RAIZ = resolve(dirname(fileURLToPath(import.meta.url)), '..');
const DIST = join(RAIZ, 'frontend', 'dist', 'frontend', 'browser');
const FIGURAS = join(RAIZ, 'docs', 'figuras');
const cargar = createRequire(join(RAIZ, 'frontend', 'package.json'));
const { chromium } = cargar(process.env.PLAYWRIGHT_MODULE ?? 'playwright-core');
const PUERTO_API = Number(process.env.PULSOFV_E2E_PUERTO_API ?? 8765);
const RUTAS = ['resumen', 'propuesta', 'lienzo', 'herramientas', 'arquitectura', 'simulador', 'regulacion',
  'plan', 'referencias', 'cumplimiento', 'metodologia', 'entregables'];
const TIPOS = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript', '.css': 'text/css', '.svg': 'image/svg+xml',
  '.png': 'image/png', '.webp': 'image/webp', '.json': 'application/json' };

function servidorEstatico() {
  return http.createServer((req, res) => {
    if (req.url.startsWith('/api/')) {
      const envio = http.request({ host: '127.0.0.1', port: PUERTO_API, path: req.url, method: req.method,
        headers: req.headers }, (r) => { res.writeHead(r.statusCode, r.headers); r.pipe(res); });
      envio.on('error', () => { res.writeHead(502); res.end(); });
      req.pipe(envio);
      return;
    }
    const ruta = decodeURIComponent(new URL(req.url, 'http://127.0.0.1').pathname);
    const figura = ruta.startsWith('/figuras/');
    const base = figura ? FIGURAS : DIST;
    let archivo = resolve(base, '.' + (figura ? ruta.slice('/figuras'.length) : ruta));
    if (archivo !== base && !archivo.startsWith(base + sep)) {
      res.writeHead(404).end();
      return;
    }
    if (!existsSync(archivo) || !statSync(archivo).isFile()) {
      if (figura || extname(ruta)) {
        res.writeHead(404).end();
        return;
      }
      archivo = join(DIST, 'index.html');
    }
    res.writeHead(200, { 'content-type': TIPOS[extname(archivo)] ?? 'application/octet-stream' });
    createReadStream(archivo).pipe(res);
  }).listen(0, '127.0.0.1');
}

async function esperarApi(api) {
  for (let i = 0; i < 60; i++) {
    if (api.exitCode !== null) throw new Error(`la API local terminó con código ${api.exitCode}`);
    try {
      const r = await fetch(`http://127.0.0.1:${PUERTO_API}/api/casos`);
      if (r.ok && (await r.json()).length === 12) return;
    } catch { /* Aún no escucha. */ }
    await espera(250);
  }
  throw new Error('la API local no respondió en 15 segundos');
}

let fallas = 0;
let total = 0;
async function paso(nombre, fn) {
  total++;
  try {
    await fn();
    console.log(`  OK     ${nombre}`);
  } catch (error) {
    fallas++;
    console.error(`  FALLA  ${nombre}\n         ${String(error.message ?? error).split('\n')[0]}`);
  }
}

assert(existsSync(join(DIST, 'index.html')), 'falta el build de producción');
const bin = join(RAIZ, 'backend', '.venv', 'bin', 'python');
const carpeta = mkdtempSync(join(tmpdir(), 'pulsofv-e2e-'));
const api = spawn(existsSync(bin) ? bin : 'python3', [join(RAIZ, 'scripts', 'servidor_local.py')], {
  env: { ...process.env, PUERTO: String(PUERTO_API), PAQUETES_DIR: carpeta }, stdio: 'ignore',
});
const web = servidorEstatico();
let navegador;
async function cerrar() {
  await navegador?.close();
  web.close();
  api.kill();
  rmSync(carpeta, { recursive: true, force: true });
}
process.on('SIGINT', async () => { await cerrar(); process.exit(130); });
process.on('SIGTERM', async () => { await cerrar(); process.exit(143); });

try {
  await esperarApi(api);
  navegador = await chromium.launch({ executablePath: process.env.CHROMIUM || undefined });
  const base = `http://127.0.0.1:${web.address().port}`;
  const pagina = await navegador.newPage({ viewport: { width: 1440, height: 900 }, reducedMotion: 'reduce', locale: 'es-MX' });
  pagina.setDefaultTimeout(8000);
  const errores = [];
  pagina.on('pageerror', (e) => errores.push(e.message));
  // Los recursos de fuentes pueden fallar en un navegador sin acceso a Internet.
  await pagina.route('https://fonts.googleapis.com/**', (ruta) => ruta.abort());
  await pagina.route('https://fonts.gstatic.com/**', (ruta) => ruta.abort());
  const visitar = async (ruta) => {
    await pagina.goto(`${base}/${ruta}`);
    await pagina.getByRole('heading', { level: 1 }).waitFor();
    await pagina.locator('app-estado [aria-busy="true"]').waitFor({ state: 'hidden' });
  };
  const elegir = async (id) => {
    const peticion = pagina.waitForResponse((r) => r.url().endsWith('/api/flujo/analizar') && r.request().method() === 'POST');
    await pagina.getByRole('combobox', { name: /Casos de muestra/ }).selectOption(id);
    assert.equal((await peticion).status(), 200);
    await pagina.getByRole('heading', { name: /Resultado del análisis/ }).waitFor();
  };

  await paso('las seis descripciones de las cifras de Resumen se leen completas a 1440 y 390 px', async () => {
    try {
      for (const width of [1440, 390]) {
        await pagina.setViewportSize({ width, height: 900 });
        await visitar('resumen');
        const cifras = pagina.getByRole('region', { name: 'Cifras clave' }).locator('.card-stat__desc');
        await cifras.first().waitFor();
        assert.equal(await cifras.count(), 6);
        const recortadas = await cifras.evaluateAll((nodos) => nodos.filter((e) => {
          const estilo = getComputedStyle(e);
          return estilo.textOverflow === 'ellipsis' || e.scrollWidth > e.clientWidth || e.scrollHeight > e.clientHeight;
        }).map((e) => e.textContent));
        assert.deepEqual(recortadas, [], `Resumen a ${width} px`);
      }
    } finally {
      await pagina.setViewportSize({ width: 1440, height: 900 });
    }
  });

  await paso('el contenido del ZIP queda dentro de su tarjeta y envuelve los nombres largos', async () => {
    try {
      for (const width of [1440, 390]) {
        await pagina.setViewportSize({ width, height: 900 });
        await visitar('entregables');
        const panel = pagina.getByText(/^Contenido · \d+ archivos$/).locator('..');
        await panel.waitFor();
        const geometria = await panel.evaluate((e) => ({
          exceso: e.getBoundingClientRect().right - e.closest('.card-hero').getBoundingClientRect().right,
          nombres: [...e.querySelectorAll('li li')].filter((n) => n.scrollWidth > n.clientWidth || getComputedStyle(n).textOverflow === 'ellipsis')
            .map((n) => n.textContent),
        }));
        assert(geometria.exceso <= 1, `El panel rebasa la tarjeta a ${width} px`);
        assert.deepEqual(geometria.nombres, [], `Nombres recortados a ${width} px`);
      }
    } finally {
      await pagina.setViewportSize({ width: 1440, height: 900 });
    }
  });

  await paso('la coincidencia del paso 4.4 tiene ancho completo y tipografía de lectura', async () => {
    await visitar('simulador');
    await elegir('C06');
    const fila = pagina.locator('article').getByText(/^C01 · Sarpullido/);
    await fila.waitFor();
    const etiqueta = await fila.evaluate((e) => {
      const rango = document.createRange();
      rango.selectNodeContents(e);
      return { familia: getComputedStyle(e).fontFamily, lineas: rango.getClientRects().length, ancho: e.clientWidth };
    });
    assert(!/JetBrains Mono/.test(etiqueta.familia), etiqueta.familia);
    assert(etiqueta.lineas <= 2 && etiqueta.ancho > 152, JSON.stringify(etiqueta));
  });

  await paso('12 rutas, idioma es-MX, título propio y un encabezado principal', async () => {
    const titulos = new Set();
    for (const ruta of RUTAS) {
      await visitar(ruta);
      assert.equal(await pagina.locator('html').getAttribute('lang'), 'es-MX');
      assert.equal(await pagina.getByRole('heading', { level: 1 }).count(), 1, ruta);
      titulos.add(await pagina.title());
    }
    assert.equal(titulos.size, RUTAS.length);
    assert.deepEqual(errores, []);
  });

  await paso('Tabla 2, actores y bloques regulatorios coinciden con la fuente académica', async () => {
    const contenido = await (await pagina.request.get(`${base}/api/contenido`)).json();
    await visitar('herramientas');
    const tabla = pagina.getByRole('table', { name: /^Tabla 2/ });
    await tabla.waitFor();
    assert.deepEqual(await tabla.getByRole('columnheader').allTextContents(), [
      'Servicio o producto', 'Técnica de IA o función', 'Uso en la propuesta y por qué se elige',
    ]);
    const filas = await tabla.locator('tbody tr').all();
    assert.equal(filas.length, 8);
    for (const [i, fila] of filas.entries()) {
      const campos = await fila.getByRole('cell').allTextContents();
      assert(campos[0].includes(contenido.herramientas[i].nombre));
      assert.deepEqual(campos.slice(1), [contenido.herramientas[i].tecnica, contenido.herramientas[i].descripcion]);
    }

    await visitar('arquitectura');
    const actores = pagina.getByRole('list', { name: 'Los seis pasos del documento' }).locator('strong');
    await actores.last().waitFor();
    assert.deepEqual(await actores.allTextContents(), ['[Sistema]', '[IA]', '[IA]', '[IA]', '[Persona]', '[Persona]']);
    const figura = pagina.getByRole('img', { name: /retorno del reentrenamiento al paso 3/ });
    await figura.scrollIntoViewIfNeeded();
    await pagina.waitForFunction(() => document.querySelector('img[src="/figuras/arquitectura.png"]')?.naturalWidth > 0);

    await visitar('regulacion');
    const titulos = pagina.locator('app-regulacion article h3');
    await titulos.last().waitFor();
    assert.deepEqual(await titulos.allTextContents(), [
      'Obligaciones en México', 'Marcos voluntarios o de referencia', 'Aplicación condicionada en la Unión Europea',
    ]);
    assert.deepEqual(await pagina.locator('app-regulacion article p').allTextContents(), contenido.regulacion.map((n) => n.texto));
  });

  await paso('Bibliografía completa con 17 títulos en cursiva y 15 enlaces', async () => {
    const contenido = await (await pagina.request.get(`${base}/api/contenido`)).json();
    await visitar('referencias');
    const lista = pagina.getByRole('list', { name: 'Lista de referencias' });
    await lista.waitFor();
    assert.equal(await lista.getByRole('listitem').count(), 17);
    assert.deepEqual(await lista.locator('em').allTextContents(), contenido.referencias.map((r) => r.split('*')[1]));
    assert.equal(await lista.getByRole('link').count(), 15);
    assert.deepEqual(await lista.getByRole('listitem').allTextContents(), contenido.referencias.map((r) => r.replaceAll('*', '')));
  });

  await paso('404 con dirección completa y enlace a Resumen', async () => {
    await visitar('no/existe?x=1#prueba');
    assert.equal(await pagina.locator('[data-prueba="url-pedida"]').textContent(), '/no/existe?x=1#prueba');
    await pagina.getByRole('link', { name: 'Ir al Resumen' }).click();
    await pagina.waitForURL('**/resumen');
  });

  await paso('reflujo sin desplazamiento de página a 360, 640, 768 y 1440 px', async () => {
    try {
      for (const width of [360, 640, 768, 1440]) {
        await pagina.setViewportSize({ width, height: 900 });
        for (const ruta of RUTAS) {
          await visitar(ruta);
          if (ruta === 'simulador') await elegir('C01');
          const exceso = await pagina.evaluate(() => document.documentElement.scrollWidth - document.documentElement.clientWidth);
          assert(exceso <= 1, `${ruta} a ${width}px: ${exceso}px de exceso`);
        }
      }
    } finally {
      await pagina.setViewportSize({ width: 1440, height: 900 });
    }
  });

  await paso('primer Tab, anillo de 3 px y salto funcional al contenido', async () => {
    await visitar('resumen');
    await pagina.keyboard.press('Tab');
    assert.equal(await pagina.locator(':focus').textContent(), 'Saltar al contenido');
    assert.equal(await pagina.locator(':focus').evaluate((e) => getComputedStyle(e).outlineWidth), '3px');
    await pagina.keyboard.press('Tab');
    await pagina.keyboard.press('Shift+Tab');
    assert.equal(await pagina.locator(':focus').textContent(), 'Saltar al contenido');
    await pagina.keyboard.press('Enter');
    assert.equal(await pagina.locator(':focus').getAttribute('id'), 'contenido');
  });

  await paso('navegación por teclado en las 12 rutas, incluidas las figuras', async () => {
    for (const ruta of RUTAS) {
      await visitar(ruta);
      for (const figura of await pagina.locator('iframe').all()) {
        await figura.scrollIntoViewIfNeeded();
        await figura.contentFrame().locator('.iso-figure').waitFor();
      }
      await pagina.evaluate(() => window.scrollTo(0, 0));
      let visitados = 0;
      let salio = false;
      for (let i = 0; i < 140; i++) {
        await pagina.keyboard.press('Tab');
        const foco = await pagina.evaluate(() => {
          let e = document.activeElement;
          if (!e || e === document.body) return null;
          if (e instanceof HTMLIFrameElement) e = e.contentDocument?.activeElement ?? e;
          if (e === e.ownerDocument.body) return { figura: true };
          const objetivo = e.closest('.campo-fecha') ?? e;
          const vista = objetivo.ownerDocument.defaultView;
          const estilo = vista.getComputedStyle(objetivo);
          const r = objetivo.getBoundingClientRect();
          const fuera = r.bottom <= 0 || r.top >= vista.innerHeight;
          return { nombre: e.getAttribute('aria-label') || e.textContent?.trim().slice(0, 28) || (e.tagName + (e.type ? ':' + e.type : '')),
            ancho: estilo.outlineWidth, estilo: estilo.outlineStyle, fuera };
        });
        if (!foco) { salio = true; break; }
        if (foco.figura) continue;
        assert.equal(foco.ancho, '3px', `${ruta}: ${foco.nombre} (${foco.estilo})`);
        assert.notEqual(foco.estilo, 'none', `${ruta}: ${foco.nombre} tiene outline none`);
        assert(!foco.fuera, `${ruta}: ${foco.nombre} quedó fuera de la pantalla`);
        visitados++;
      }
      assert(salio && visitados >= 5, `${ruta}: ${visitados} focos, salida ${salio}`);
    }
  });

  await paso('menú móvil operable por teclado a 360 px', async () => {
    await pagina.setViewportSize({ width: 360, height: 800 });
    try {
      await visitar('resumen');
      for (let i = 0; i < 3; i++) await pagina.keyboard.press('Tab');
      const menu = pagina.getByRole('button', { name: 'Menú', exact: true });
      assert(await menu.evaluate((e) => e === document.activeElement));
      assert.equal(await menu.evaluate((e) => getComputedStyle(e).outlineWidth), '3px');
      await pagina.keyboard.press('Enter');
      await pagina.getByRole('navigation', { name: 'Secciones' }).waitFor();
      await pagina.keyboard.press('Tab');
      assert(await pagina.locator('#menu :focus').isVisible());
      assert.equal(await pagina.locator('#menu :focus').evaluate((e) => getComputedStyle(e).outlineWidth), '3px');
    } finally {
      await pagina.setViewportSize({ width: 1440, height: 900 });
    }
  });

  await paso('movimiento reducido en el portal y las dos figuras', async () => {
    for (const ruta of ['arquitectura', 'simulador']) {
      await visitar(ruta);
      if (ruta === 'simulador') await elegir('C01');
      const marcos = await pagina.locator('iframe').all();
      assert(marcos.length > 0, ruta);
      for (const marco of pagina.frames()) {
        const activas = await marco.evaluate(() => document.getAnimations().filter((a) =>
          a.playState === 'running' && a.effect?.getComputedTiming().iterations === Infinity).length);
        assert.equal(activas, 0, ruta);
      }
    }
  });

  await paso('simulador: controles principales y evidencia de al menos 24 px por lado', async () => {
    await visitar('simulador');
    await elegir('C01');
    const selector = 'nav a, nav button, app-simulador button, app-simulador summary';
    const chicos = await pagina.locator(selector).evaluateAll((controles) => controles.flatMap((e) => {
      const r = e.getBoundingClientRect();
      return r.width && r.height && (r.width < 24 || r.height < 24) ? [(e.textContent ?? '').trim()] : [];
    }));
    assert.deepEqual(chicos, []);
  });

  await paso('análisis con evidencia normalizada y evaluación de los 12 casos accesible', async () => {
    await visitar('simulador');
    await elegir('C01');
    await pagina.getByText('Día cero regulatorio', { exact: true }).waitFor();
    const reaccion = pagina.getByText('erupción cutánea · término sugerido: Rash', { exact: true });
    const evidencia = reaccion.locator('..').getByRole('button', { name: 'Ver evidencia de Reacción', exact: true });
    await evidencia.click();
    await pagina.getByText('erupción cutánea', { exact: true }).waitFor();
    await pagina.getByRole('button', { name: 'Evaluar ahora' }).click();
    await pagina.getByRole('row', { name: /^C01/ }).waitFor();
    assert.equal(await pagina.locator('tbody tr').count(), 12);
    const titulo = await pagina.getByRole('row', { name: /^C01/ }).locator('td').first().textContent();
    assert.match(titulo, /^C01\s+Sarpullido/);
    assert.match(await pagina.getByRole('row', { name: /^C01/ }).ariaSnapshot(), /cell "Sí, acierto"/);
  });

  await paso('entregables: ZIP generado, descarga y recuperación del catálogo vacío', async () => {
    await visitar('entregables');
    await pagina.getByRole('button', { name: 'Generar paquete' }).click();
    const enlace = pagina.getByRole('link', { name: 'Descargar ZIP' });
    await enlace.waitFor();
    const descarga = await pagina.request.get(await enlace.evaluate((a) => a.href));
    assert.equal(descarga.status(), 200);
    assert.equal((await descarga.body()).subarray(0, 2).toString(), 'PK');

    await pagina.route('**/api/entregables', (r) => r.fulfill({ json: { archivos: [], total_bytes: 0, entrega: null, recientes: [] } }));
    try {
      await visitar('entregables');
      await pagina.getByRole('button', { name: 'Actualizar catálogo' }).waitFor();
    } finally {
      await pagina.unroute('**/api/entregables');
    }
    await pagina.getByRole('button', { name: 'Actualizar catálogo' }).click();
    await pagina.getByRole('link', { name: /Descargar entregable/ }).waitFor();
  });

  await paso('lecturas transitorias: un 429 y un 503 antes del resultado exitoso', async () => {
    let n = 0;
    await pagina.route('**/api/contenido', (r) => {
      const status = [429, 503][n++];
      return status ? r.fulfill({ status, json: {} }) : r.continue();
    });
    try {
      await visitar('propuesta');
      await pagina.locator('app-estado section').first().waitFor();
      assert.equal(n, 3);
    } finally { await pagina.unroute('**/api/contenido'); }
  });

  await paso('el catálogo conserva sus datos durante una actualización y si la lectura falla', async () => {
    await visitar('entregables');
    const enlace = pagina.getByRole('link', { name: /Descargar entregable/ });
    await enlace.waitFor();
    await pagina.route('**/api/entregables', (r) => r.fulfill({ status: 503, json: {} }));
    try {
      await pagina.getByRole('button', { name: 'Generar paquete' }).click();
      await pagina.getByRole('status').filter({ hasText: 'Actualizando…' }).waitFor();
      assert(await enlace.isVisible());
      await pagina.getByRole('alert').filter({ hasText: 'No se pudieron actualizar los datos' }).waitFor();
      assert(await enlace.isVisible());
    } finally { await pagina.unroute('**/api/entregables'); }
    await pagina.getByRole('button', { name: 'Reintentar', exact: true }).click();
    await pagina.getByRole('alert').filter({ hasText: 'No se pudieron actualizar los datos' }).waitFor({ state: 'hidden' });
    assert(await enlace.isVisible());
  });

  await paso('lectura fallida: aparece el aviso y Reintentar recupera los datos', async () => {
    await pagina.route('**/api/cumplimiento', (r) => r.fulfill({ status: 503, json: {} }));
    try {
      await visitar('cumplimiento');
      await pagina.getByRole('alert').filter({ hasText: 'No se pudieron cargar los datos' }).waitFor();
    } finally { await pagina.unroute('**/api/cumplimiento'); }
    await pagina.getByRole('button', { name: 'Reintentar', exact: true }).click();
    await pagina.locator('app-kpi [aria-label="26/26"]').waitFor();
    const formato = pagina.getByRole('listitem').filter({ hasText: 'C5.2' });
    await formato.getByText('Aviso informativo').waitFor();
    assert.match(await formato.textContent(), /Calibri 12 pt con interlineado 1\.5\. Referencias a interlineado 1\.5\. Aviso: tablas a 10\.5 pt\./);
  });

  await paso('una escritura fallida conserva el análisis anterior y se envía una sola vez', async () => {
    await visitar('simulador');
    await elegir('C01');
    let n = 0;
    await pagina.route('**/api/flujo/analizar', async (r) => {
      n++;
      await espera(600);
      await r.fulfill({ status: 503, json: {} });
    });
    try {
      await pagina.getByRole('button', { name: 'Analizar', exact: true }).click();
      await pagina.getByRole('status').filter({ hasText: 'Actualizando el análisis' }).waitFor();
      await pagina.getByRole('alert').filter({ hasText: 'No se pudo analizar el reporte' }).waitFor();
      assert(await pagina.getByRole('heading', { name: /Resultado del análisis/ }).isVisible());
      assert.equal(n, 1);
    } finally { await pagina.unroute('**/api/flujo/analizar'); }
  });

  await paso('el recorrido termina sin excepciones de JavaScript', () => assert.deepEqual(errores, []));
} finally {
  await cerrar();
}
console.log(`\n${total - fallas} de ${total} comprobaciones del recorrido en OK`);
process.exitCode = fallas ? 1 : 0;
