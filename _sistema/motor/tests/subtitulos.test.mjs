// S-115 — el motor dibuja los subtitulos del estilo (bloques con tiempos y estilo propio).
// El fixture del repo se copia a una carpeta temporal y ahi deja el render sus salidas
// (cuadros, hoja); los medios son sinteticos (el propio canvas), nunca material real.
import { test, before, after } from "node:test";
import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import { mkdtempSync, mkdirSync, writeFileSync, readFileSync, rmSync } from "node:fs";
import { join, dirname, resolve } from "node:path";
import { tmpdir } from "node:os";
import { fileURLToPath, pathToFileURL } from "node:url";

const AQUI = dirname(fileURLToPath(import.meta.url));
const RENDER = resolve(AQUI, "..", "render.mjs");
const MODULO = pathToFileURL(resolve(AQUI, "..", "subtitulos.mjs")).href;
const FIXTURA = join(AQUI, "fixtures", "subtitulos", "index.html");
const HYPERFRAMES = resolve(AQUI, "..", "..", "hyperframes");

const ANCHO = 1080;
const ALTO = 1920;
const Y = 1190;

const BLOQUES = [
  { texto: "HOLA", desde_s: 1.0, hasta_s: 2.0,
    palabras: [{ texto: "HOLA", desde_s: 1.0, hasta_s: 2.0 }] },
  { texto: "MUNDO", desde_s: 2.5, hasta_s: 3.5,
    palabras: [{ texto: "MUNDO", desde_s: 2.5, hasta_s: 3.5 }] },
];

let raiz;
let chrome = null;
let n = 0;

// --- utilidades -----------------------------------------------------------

// Copia el fixture a la carpeta temporal y le deja los bloques y el estilo del test.
function armaFixture(nombre, { estilo = {}, bloques = BLOQUES, activo = true } = {}) {
  const dir = join(raiz, nombre);
  mkdirSync(dir, { recursive: true });
  const html = readFileSync(FIXTURA, "utf8").replace('"../../../subtitulos.mjs"', JSON.stringify(MODULO));
  writeFileSync(join(dir, "index.html"), html, "utf8");
  writeFileSync(join(dir, "subtitulos.json"), JSON.stringify({ activo, estilo, bloques }), "utf8");
  return dir;
}

function render(dir, cuadros) {
  const hoja = join(raiz, `hoja-${n++}.png`);
  return spawnSync(process.execPath,
    [RENDER, dir, "--cuadros", cuadros, "--hoja", hoja, "--columnas", "1",
     ...(chrome ? ["--chrome", chrome] : [])], { encoding: "utf8" });
}

function png(dir, t) {
  return join(dir, "cuadros", `t${t.toFixed(2)}.png`);
}

function pixeles(archivo) {
  const r = spawnSync("ffmpeg",
    ["-hide_banner", "-loglevel", "error", "-i", archivo, "-frames:v", "1",
     "-f", "rawvideo", "-pix_fmt", "rgba", "-"], { maxBuffer: 1 << 28 });
  assert.equal(r.status, 0, `no se pudo leer ${archivo}: ${r.stderr}`);
  assert.equal(r.stdout.length, ANCHO * ALTO * 4, `tamano inesperado de ${archivo}`);
  return r.stdout;
}

function busca(buf, f, { x0 = 0, x1 = ANCHO, y0 = 0, y1 = ALTO } = {}) {
  const out = [];
  for (let y = y0; y < y1; y++) {
    for (let x = x0; x < x1; x++) {
      const i = (y * ANCHO + x) * 4;
      if (f(buf[i], buf[i + 1], buf[i + 2], buf[i + 3])) out.push({ x, y });
    }
  }
  return out;
}

function anchoDe(pts) {
  const xs = pts.map((p) => p.x);
  return Math.max(...xs) - Math.min(...xs);
}

const blanco = (r, g, b, a) => r >= 230 && g >= 230 && b >= 230 && a >= 200;
const amarillo = (r, g, b, a) => r >= 230 && g >= 170 && g <= 245 && b <= 80 && a >= 180;
const verde = (r, g, b, a) => r <= 80 && g >= 200 && b <= 80 && a >= 180;
const cajaOscura = (r, g, b, a) => a >= 90 && a <= 200 && r <= 60 && g <= 60 && b <= 60;

before(() => {
  raiz = mkdtempSync(join(tmpdir(), "s115-subs-"));
  const r = spawnSync("npx hyperframes browser path", { cwd: HYPERFRAMES, encoding: "utf8", shell: true });
  if (r.status === 0) {
    const lineas = (r.stdout || "").trim().split(/\r?\n/);
    chrome = lineas[lineas.length - 1].trim();
  }
});

after(() => {
  if (raiz) rmSync(raiz, { recursive: true, force: true });
});

// --- 1. bloqueEn, en Node -------------------------------------------------

test("bloqueEn da el bloque del segundo y null fuera de los bloques", async () => {
  const { bloqueEn } = await import(MODULO);
  const datos = { activo: true, estilo: {}, bloques: BLOQUES };
  assert.equal(bloqueEn(datos, 1.0).texto, "HOLA", "en desde_s el bloque ya esta");
  assert.equal(bloqueEn(datos, 1.2).texto, "HOLA");
  assert.equal(bloqueEn(datos, 2.0), null, "en hasta_s el bloque ya no esta");
  assert.equal(bloqueEn(datos, 2.2), null);
  assert.equal(bloqueEn(datos, 2.6).texto, "MUNDO");
  assert.equal(bloqueEn({ ...datos, activo: false }, 1.2), null, "apagado no hay nunca bloque");
});

// --- 2. dibujo en su franja y nada entre bloques --------------------------

test("un bloque dibuja texto blanco en su franja y entre bloques no hay nada", () => {
  const dir = armaFixture("basico");
  const r = render(dir, "1.5,2.2");
  assert.equal(r.status, 0, r.stdout + r.stderr);

  const dentro = busca(pixeles(png(dir, 1.5)), blanco, { y0: Y - 40, y1: Y + 40 });
  assert.ok(dentro.length > 0, "en 1.5 debe haber pixeles blancos en la franja del subtitulo");

  const fuera = busca(pixeles(png(dir, 2.2)), blanco);
  assert.equal(fuera.length, 0, "en 2.2, entre bloques, no debe haber texto");
});

// --- 3. color_activa ------------------------------------------------------

test("color_activa pinta la palabra que se dice en su mitad", () => {
  // la palabra activa va entera en la mitad derecha: la primera es mas ancha que la segunda
  const bloques = [{ texto: "PRIMERO HOLA", desde_s: 1.0, hasta_s: 2.0,
    palabras: [
      { texto: "PRIMERO", desde_s: 1.0, hasta_s: 1.5 },
      { texto: "HOLA", desde_s: 1.5, hasta_s: 2.0 },
    ] }];
  const dir = armaFixture("activa", { estilo: { color_activa: "#FFD400" }, bloques });
  const r = render(dir, "1.7");
  assert.equal(r.status, 0, r.stdout + r.stderr);

  const b = pixeles(png(dir, 1.7));
  const franja = { y0: Y - 40, y1: Y + 40 };
  const der = busca(b, amarillo, { ...franja, x0: 540 });
  const izq = busca(b, amarillo, { ...franja, x1: 540 });
  assert.ok(der.length > 0, "la segunda palabra, activa en 1.7, va en #FFD400 a la derecha");
  assert.equal(izq.length, 0, "a la izquierda no debe haber color activo");
});

// --- 4. caja --------------------------------------------------------------

test("la caja oscura cae dentro de la caja que devuelve dibujarSubtitulo", () => {
  const dir = armaFixture("caja", { estilo: { caja: {} } });
  const r = render(dir, "1.5");
  assert.equal(r.status, 0, r.stdout + r.stderr);

  const b = pixeles(png(dir, 1.5));
  const marco = busca(b, verde);
  assert.ok(marco.length > 0, "el fixture dibuja en verde la caja devuelta");
  const x0 = Math.min(...marco.map((p) => p.x)), x1 = Math.max(...marco.map((p) => p.x));
  const y0 = Math.min(...marco.map((p) => p.y)), y1 = Math.max(...marco.map((p) => p.y));

  let dentro = 0, fuera = 0;
  for (let y = 0; y < ALTO; y++) {
    for (let x = 0; x < ANCHO; x++) {
      const i = (y * ANCHO + x) * 4;
      if (!cajaOscura(b[i], b[i + 1], b[i + 2], b[i + 3])) continue;
      if (x >= x0 + 5 && x <= x1 - 5 && y >= y0 + 5 && y <= y1 - 5) dentro++;
      // el trazo verde va centrado en el borde: se salta la banda del propio borde
      else if (x < x0 - 3 || x > x1 + 3 || y < y0 - 3 || y > y1 + 3) fuera++;
    }
  }
  assert.ok(dentro > 500, `debe haber caja oscura semitransparente dentro: ${dentro}`);
  assert.equal(fuera, 0, `no debe haber caja fuera de la caja devuelta: ${fuera}`);
});

// --- 5. ancho_max ---------------------------------------------------------

test("un texto muy largo no pasa de ancho_max", () => {
  const bloques = [{ texto: "ESTE ES UN SUBTITULO MUY MUY LARGO QUE NO DEBERIA PASAR EL ANCHO MAXIMO NI DE LEJOS", desde_s: 1.0, hasta_s: 2.0,
    palabras: [
      { texto: "ESTE", desde_s: 1.0, hasta_s: 1.4 },
      { texto: "SUBTITULO", desde_s: 1.4, hasta_s: 1.7 },
      { texto: "LARGO", desde_s: 1.7, hasta_s: 2.0 },
    ] }];
  const dir = armaFixture("largo", { estilo: { caja: {} }, bloques });
  const r = render(dir, "1.5");
  assert.equal(r.status, 0, r.stdout + r.stderr);

  const b = pixeles(png(dir, 1.5));
  const marco = busca(b, verde);
  assert.ok(marco.length > 0, "falta la caja de control");
  assert.ok(anchoDe(marco) <= 900, `la caja no debe pasar de 900: ${anchoDe(marco)}`);

  const texto = busca(b, blanco, { y0: Y - 300, y1: Y + 300 });
  assert.ok(texto.length > 0, "debe haber texto");
  assert.ok(anchoDe(texto) <= 900, `el texto no debe pasar de 900: ${anchoDe(texto)}`);
});

// --- 6. animacion pop -----------------------------------------------------

test("la animacion pop arranca mas angosta que a medio segundo", () => {
  const bloques = [{ texto: "SUBTITULO", desde_s: 1.0, hasta_s: 2.0,
    palabras: [{ texto: "SUBTITULO", desde_s: 1.0, hasta_s: 2.0 }] }];
  const dir = armaFixture("pop", { estilo: { animacion: "pop" }, bloques });
  const r = render(dir, "1.02,1.5");
  assert.equal(r.status, 0, r.stdout + r.stderr);

  const arranque = anchoDe(busca(pixeles(png(dir, 1.02)), blanco));
  const medio = anchoDe(busca(pixeles(png(dir, 1.5)), blanco));
  assert.ok(arranque > 0 && medio > arranque + 10, `en 1.02 debe ser mas angosto: ${arranque} vs ${medio}`);
});

// --- 7. rutas con espacio, tilde y ñ --------------------------------------

test("una carpeta con espacio, tilde y ñ se renderiza igual", () => {
  const dir = armaFixture("subtitulos con tilde ñ");
  const r = render(dir, "1.5");
  assert.equal(r.status, 0, r.stdout + r.stderr);

  const b = pixeles(png(dir, 1.5));
  assert.ok(busca(b, blanco, { y0: Y - 40, y1: Y + 40 }).length > 0, "debe dibujar el subtitulo igual");
});
