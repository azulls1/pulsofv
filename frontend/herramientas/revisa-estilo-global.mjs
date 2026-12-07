#!/usr/bin/env node
// GUARDIÁN DEL ESTILO GLOBAL: un solo archivo maestro gobierna color, tipografía, radio y sombra.
// Fuera de él, ningún archivo escribe un valor visual a mano: usa los tokens del maestro.
//
// Configuración: `.estilo-global.json` (archivos globales, carpetas revisadas y topes; aquí todos en 0).
// Sin dependencias: corre con cualquier Node ≥ 20. Lo corren `scripts/verificar.sh`, el gancho de pre-commit y el CI.
//
//   node herramientas/revisa-estilo-global.mjs            revisa contra los topes de .estilo-global.json
//   node herramientas/revisa-estilo-global.mjs --fijar    escribe los conteos de hoy como topes (arranque)
//   node herramientas/revisa-estilo-global.mjs --json     conteos y hallazgos en JSON (para otras herramientas)
//   node herramientas/revisa-estilo-global.mjs --lista    imprime cada hallazgo con archivo:línea
//   … --config=/ruta/fuera.json                            lee la configuración de otro lado (diagnóstico)
//
// Trinquete: un tope solo puede BAJAR. Si una categoría supera su tope, sale con 1; si quedó por debajo,
// avisa para que el tope se baje en el mismo commit (lo arreglado ya no puede volver).
import { readdirSync, readFileSync, statSync, writeFileSync } from 'node:fs';
import { join, relative, resolve } from 'node:path';
import { pathToFileURL } from 'node:url';

const PALETA =
  'slate|gray|zinc|neutral|stone|red|orange|amber|yellow|lime|green|emerald|teal|cyan|sky|blue|indigo|violet|purple|fuchsia|pink|rose';
const PREFIJOS =
  'bg|text|border|ring|fill|stroke|from|to|via|outline|divide|placeholder|accent|caret|decoration|shadow';

// Cada categoría: qué la delata y qué token del maestro la reemplaza.
export const REGLAS = {
  color: {
    re: /#[0-9a-fA-F]{8}\b|#[0-9a-fA-F]{6}\b|#[0-9a-fA-F]{3,4}\b(?![\w-])|\b(?:rgba?|hsla?|oklch|oklab|lab|lch)\(\s*[\d.]/g,
    usa: 'un color del maestro (bg-acento, text-tenue, var(--borde)…)',
  },
  paleta: {
    re: new RegExp(`\\b(?:${PREFIJOS})(?:-[trblxyse])?-(?:(?:${PALETA})-\\d{2,3}|white|black)\\b`, 'g'),
    usa: 'los colores con nombre del maestro, no la paleta de fábrica de Tailwind',
  },
  arbitrario: {
    // `rounded-[var(--radius-control)]` sí usa el maestro: no cuenta.
    re: /\b(?:text|bg|border(?:-[trblxy])?|ring|fill|stroke|shadow|rounded(?:-[trbl]{1,2})?|leading|tracking|font|p[xytrbl]?|m[xytrbl]?|gap(?:-[xy])?|space-[xy])-\[(?![^\]]*var\()[^\]\s]+\]/g,
    usa: 'un paso de la escala (text-body, p-medio, rounded-tarjeta…)',
  },
  medida: {
    // Valores neutros (0, círculo 50 %, píldora 9999px, 100 %) no son una decisión de diseño: no cuentan.
    re: /\b(?:font-size|border-radius|box-shadow|letter-spacing|line-height|font-family)\s*:\s*(?![^;{}"'`]*var\()(?!\s*(?:0|50%|9999px|100%|inherit)\s*[;"'`}!\n])[^;{}"'`\n]*\d[^;{}"'`\n]*/g,
    usa: 'var(--text-*), var(--radius-*), var(--shadow-*) del maestro',
  },
  capa: {
    // `z-40`, `z-[80]`, `z-index: 30` fuera del maestro. `z-0`/`z-auto` y `z-(--capa-*)` sí valen.
    re: /(?<![\w-])z-(?:[1-9]\d*|\[\d+\])(?![\w-])|\bz-index\s*:\s*[1-9]\d*/g,
    usa: 'la escala con nombre del maestro: z-(--capa-modal), var(--capa-encabezado)…',
  },
  botonPropio: {
    // Una constante con las clases de un botón (`BTN_BASE = 'rounded-lg px-3.5 py-2…'`): así nació la
    // mitad de los botones distintos de un portal. El botón sale de la familia `.boton` del maestro.
    re: /\b(?:const|readonly)\s+(?:BTN\w*|btn[A-Z]\w*|CLASE_BTN\w*|clase(?:Boton|Btn)\w*|cls(?:Boton|Btn)\w*)\s*=\s*(?:computed\(\(\)\s*=>\s*)?['"`]/g,
    usa: 'la familia .boton del maestro (boton boton-primario, boton-secundario…)',
  },
  enLinea: {
    re: /\[ngStyle\]|\[style\.(?:color|background(?:-color)?|font-size|border-radius|box-shadow)\]|style=\{\{[^}]*(?:color|background|fontSize|borderRadius|boxShadow)|style="[^"]*(?:color|background|font-size|border-radius|box-shadow)/g,
    usa: 'una clase con tokens; el estilo en línea se salta el maestro',
  },
};

const EXTENSIONES = /\.(?:ts|tsx|js|jsx|mjs|html|css|scss|sass|less|vue)$/;
const SIEMPRE_FUERA =
  /(?:^|\/)(?:node_modules|dist|build|coverage|\.angular|\.vite|generado|assets|public|__tests__|herramientas)(?:\/|$)|\.(?:spec|test)\.[jt]sx?$|\.d\.ts$/;
// Comentarios y la meta `theme-color` (el navegador la exige literal) no cuentan.
const COMENTARIO = /^\s*(?:\/\/|\/?\*|<!--)|theme-color/;

// Fichas que no son del maestro y sí existen: las internas de Tailwind y las que pone el navegador.
const FICHAS_AJENAS =
  /^--(?:tw-|radix-|base-ui-|spacing$|text-(?:xs|sm|base|lg|[2-9]?xl)(?:--|$)|font-weight-|leading-|tracking-|breakpoint-|container-|ease-|animate-|blur-|perspective-|aspect-|default-)/;

export function revisar(base, rutaConfig = join(base, '.estilo-global.json')) {
  const config = JSON.parse(readFileSync(rutaConfig, 'utf8'));
  const globales = new Set((config.globales ?? []).map((g) => resolve(base, g)));
  // fichaInexistente: `var(--x)` o `(--x)` cuyo nombre no define ningún archivo global. Así se caza el
  // `var(--c-aviso, #d9a441)`, donde la ficha no existía y siempre ganaba el respaldo.
  const definidas = new Set();
  for (const g of globales) {
    try {
      for (const m of readFileSync(g, 'utf8').matchAll(/(--[\w-]+)\s*:/g)) definidas.add(m[1]);
    } catch {
      // Un global que no existe se reporta abajo como «sin maestro».
    }
  }
  const existe = (f) => definidas.has(f) || FICHAS_AJENAS.test(f);
  const fuera = (config.excluir ?? []).map((e) => new RegExp(e));
  const hallazgos = [];
  const recorrer = (dir) => {
    for (const nombre of readdirSync(dir)) {
      const ruta = join(dir, nombre);
      const rel = relative(base, ruta);
      if (SIEMPRE_FUERA.test(rel) || fuera.some((e) => e.test(rel))) continue;
      if (statSync(ruta).isDirectory()) recorrer(ruta);
      else if (EXTENSIONES.test(nombre) && !globales.has(ruta)) {
        const texto = readFileSync(ruta, 'utf8');
        textos.push([rel, texto]);
        // Fichas de COMPONENTE (`--lado:`, `setProperty('--x'`, `[style.--x.px]`) también existen, aunque
        // las publique otro archivo (p. ej. `--alto-encabezado`, que lo mide el encabezado y lo usa el armazón).
        for (const m of texto.matchAll(
          /(--[\w-]+)\s*:|['"`](--[\w-]+)['"`]|\[style\.(--[\w-]+)(?:\.\w+)?\]/g,
        ))
          locales.add(m[1] ?? m[2] ?? m[3]);
      }
    }
  };
  const textos = [];
  const locales = new Set();
  for (const carpeta of config.carpetas ?? ['src']) recorrer(resolve(base, carpeta));
  for (const [rel, texto] of textos) {
    texto.split('\n').forEach((linea, i) => {
      if (COMENTARIO.test(linea)) return;
      for (const [categoria, { re }] of Object.entries(REGLAS)) {
        for (const m of linea.matchAll(re))
          hallazgos.push({ categoria, archivo: rel, linea: i + 1, valor: m[0] });
      }
      if (definidas.size > 0) {
        for (const m of linea.matchAll(/(?:var\(|\()(--[a-z][\w-]*)/g)) {
          // Un nombre que acaba en «-» es un prefijo armado en tiempo de ejecución (`--c-casa-${x}`).
          if (!existe(m[1]) && !locales.has(m[1]) && !m[1].endsWith('-'))
            hallazgos.push({ categoria: 'fichaInexistente', archivo: rel, linea: i + 1, valor: m[1] });
        }
      }
    });
  }
  const conteos = Object.fromEntries([...Object.keys(REGLAS), 'fichaInexistente'].map((c) => [c, 0]));
  for (const h of hallazgos) conteos[h.categoria] += 1;
  return { config, conteos, hallazgos };
}

// `pathToFileURL` y no `file://${…}`: con espacios en la ruta (esta carpeta los tiene)
// la URL viene codificada, la comparación fallaba y el guardián salía con 0 sin revisar nada.
const esPrincipal = process.argv[1] !== undefined && import.meta.url === pathToFileURL(process.argv[1]).href;
if (esPrincipal) {
  const base = process.cwd();
  const args = new Set(process.argv.slice(2));
  // `--config=<ruta>`: diagnosticar un proyecto sin escribir nada en él (diagnóstico).
  const rutaConfig =
    process.argv.find((a) => a.startsWith('--config='))?.slice(9) ?? join(base, '.estilo-global.json');
  const { config, conteos, hallazgos } = revisar(base, rutaConfig);
  if (args.has('--json')) {
    // Escritura síncrona: con `console.log` + `process.exit` una tubería se corta a los 64 KB (portales grandes).
    writeFileSync(
      1,
      `${JSON.stringify({ globales: config.globales, topes: config.topes ?? {}, conteos, hallazgos }, null, 2)}\n`,
    );
    process.exit(0);
  }
  if (args.has('--fijar')) {
    writeFileSync(rutaConfig, `${JSON.stringify({ ...config, topes: conteos }, null, 2)}\n`);
    console.log(`topes fijados: ${JSON.stringify(conteos)}`);
    process.exit(0);
  }
  if (args.has('--lista'))
    for (const h of hallazgos) console.log(`${h.archivo}:${h.linea}  [${h.categoria}]  ${h.valor}`);
  const topes = config.topes ?? {};
  let falla = false;
  for (const [categoria, n] of Object.entries(conteos)) {
    const tope = topes[categoria] ?? 0;
    if (n > tope) {
      falla = true;
      const usa = REGLAS[categoria]?.usa ?? 'una ficha que exista en el maestro (o defínela ahí)';
      console.error(`✗ estilo global · ${categoria}: ${n} (tope ${tope}) — usa ${usa}`);
      for (const h of hallazgos.filter((x) => x.categoria === categoria).slice(0, 10))
        console.error(`    ${h.archivo}:${h.linea}  ${h.valor}`);
    } else if (n < tope) {
      console.log(
        `↓ estilo global · ${categoria}: ${n} < tope ${tope} — baja el tope (--fijar) en este commit`,
      );
    }
  }
  if (!falla) console.log(`✓ estilo global: todo sale de ${(config.globales ?? []).join(', ')}`);
  process.exit(falla ? 1 : 0);
}
