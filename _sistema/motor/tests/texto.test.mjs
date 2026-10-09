// S-131 — el texto se mide primero y el marco se hace a su medida.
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
const MODULO = pathToFileURL(resolve(AQUI, "..", "texto.mjs")).href;
const FUENTE = pathToFileURL(resolve(AQUI, "..", "..", "fuentes", "ArchivoNarrow-wght.ttf")).href;
const FIXTURA = join(AQUI, "fixtures", "texto", "index.html");
const HYPERFRAMES = resolve(AQUI, "..", "..", "hyperframes");

const ANCHO = 540;
const ALTO = 960;

// medidor de los tests de logica pura: el ancho crece con las letras, sin canvas
const medir = (t, px) => t.length * px * 0.5;
const OPCIONES = { ancho_max: 400, letra_max: 80, lineas_max: 2 };

let raiz;
let chrome = null;

// --- utilidades -----------------------------------------------------------

// Copia el fixture a la carpeta temporal con la ruta real del modulo y de la letra
function armaFixture(nombre) {
  const dir = join(raiz, nombre);
  mkdirSync(dir, { recursive: true });
  const html = readFileSync(FIXTURA, "utf8")
    .replace('"../../../texto.mjs"', JSON.stringify(MODULO))
    .replace('url("../../../../fuentes/ArchivoNarrow-wght.ttf")', `url(${JSON.stringify(FUENTE)})`);
  writeFileSync(join(dir, "index.html"), html, "utf8");
  return dir;
}

function pixeles(archivo) {
  const r = spawnSync("ffmpeg",
    ["-hide_banner", "-loglevel", "error", "-i", archivo, "-frames:v", "1",
     "-f", "rawvideo", "-pix_fmt", "rgba", "-"], { maxBuffer: 1 << 28 });
  assert.equal(r.status, 0, `no se pudo leer ${archivo}: ${r.stderr}`);
  assert.equal(r.stdout.length, ANCHO * ALTO * 4, `tamano inesperado de ${archivo}`);
  return r.stdout;
}

before(() => {
  raiz = mkdtempSync(join(tmpdir(), "s131-texto-"));
  const r = spawnSync("npx hyperframes browser path", { cwd: HYPERFRAMES, encoding: "utf8", shell: true });
  if (r.status === 0) {
    const lineas = (r.stdout || "").trim().split(/\r?\n/);
    chrome = lineas[lineas.length - 1].trim();
  }
});

after(() => {
  if (raiz) rmSync(raiz, { recursive: true, force: true });
});

// --- 1. el tamano mas grande que entra ------------------------------------

test("elige el tamano mas grande que entra en el ancho y en las lineas", async () => {
  const { ajustarTexto } = await import(MODULO);
  const a = ajustarTexto(medir, "Salir con los amigos", OPCIONES);

  assert.equal(a.cabe, true);
  assert.ok(a.lineas.length <= 2, `lineas: ${a.lineas.length}`);
  for (const l of a.lineas) {
    assert.ok(medir(l, a.letra_px) <= 400, `la linea "${l}" no entra: ${medir(l, a.letra_px)}`);
  }
  assert.equal(a.ancho, Math.max(...a.lineas.map((l) => medir(l, a.letra_px))), "ancho = la linea mas ancha");
  assert.equal(a.alto, a.lineas.length * a.letra_px * 1.15, "alto = lineas x letra x interlineado");
  assert.equal(a.letra_px, 80, "la letra mas grande entra: no hay que achicar");

  // con un tope un paso mas arriba, la letra baja: no elige un tamano de mas
  const arriba = ajustarTexto(medir, "Salir con los amigos", { ...OPCIONES, letra_max: a.letra_px + 2 });
  assert.ok(arriba.letra_px < a.letra_px + 2, `con letra_max ${a.letra_px + 2} tiene que bajar: ${arriba.letra_px}`);
});

// --- 2. palabra mas ancha que el marco ------------------------------------

test("una palabra mas ancha que el marco baja a letra_min y avisa con cabe false", async () => {
  const { ajustarTexto } = await import(MODULO);
  const palabra = "a".repeat(30); // 30 x 24 x 0,5 = 360 > 300
  const a = ajustarTexto(medir, palabra, { ancho_max: 300, letra_max: 80, letra_min: 24 });

  assert.equal(a.cabe, false, "nunca se dibuja sin avisar");
  assert.equal(a.letra_px, 24, "se queda con el resultado de letra_min");
});

// --- 3. el alto tambien manda ---------------------------------------------

test("baja el tamano para que el alto entre en alto_max", async () => {
  const { ajustarTexto } = await import(MODULO);
  const a = ajustarTexto(medir, "uno dos tres cuatro", { ancho_max: 200, letra_max: 80, alto_max: 100 });

  assert.equal(a.cabe, true);
  assert.ok(a.alto <= 100, `alto: ${a.alto}`);
  assert.ok(a.lineas.length >= 2, `tiene que partirse en lineas: ${a.lineas.length}`);
  assert.equal(a.alto, a.lineas.length * a.letra_px * 1.15);
});

// --- 4. la caja, a la medida del ajuste ------------------------------------

test("cajaTexto hace la caja a la medida del ajuste", async () => {
  const { cajaTexto } = await import(MODULO);
  const ajuste = { cabe: true, letra_px: 40, lineas: ["uno", "dos"], ancho: 200, alto: 92 };

  const centro = cajaTexto(ajuste, 540, 100, { relleno_x: 20 });
  assert.equal(centro.w, 200 + 40, "w = ancho + 2 relleno_x");
  assert.equal(centro.h, 92, "h = alto + 2 relleno_y");
  assert.equal(centro.x, 540 - centro.w / 2, "centrada: x es el centro");
  assert.equal(centro.y, 100, "y es siempre el borde de arriba");

  const izq = cajaTexto(ajuste, 30, 100, { alinear: "izq", relleno_y: 5 });
  assert.equal(izq.x, 30, "a la izquierda: x es el borde");
  assert.equal(izq.y, 100);
  assert.equal(izq.h, 92 + 10);
});

// --- 5. texto vacio --------------------------------------------------------

test("texto vacio o solo espacios: lanza texto vacio", async () => {
  const { ajustarTexto } = await import(MODULO);
  assert.throws(() => ajustarTexto(medir, "   ", OPCIONES), /texto vacío/);
});

// --- 6. el render: el texto rojo no se sale del marco blanco ---------------

test("ningun pixel rojo del texto cae fuera del rectangulo blanco", () => {
  const dir = armaFixture("texto");
  const hoja = join(raiz, "hoja-texto.png");
  const r = spawnSync(process.execPath,
    [RENDER, dir, "--cuadros", "0", "--hoja", hoja, "--columnas", "1",
     ...(chrome ? ["--chrome", chrome] : [])], { encoding: "utf8" });
  assert.equal(r.status, 0, r.stdout + r.stderr);

  const buf = pixeles(join(dir, "cuadros", "t0.00.png"));
  const blancos = [];
  const rojos = [];
  for (let y = 0; y < ALTO; y++) {
    for (let x = 0; x < ANCHO; x++) {
      const i = (y * ANCHO + x) * 4;
      if (buf[i] >= 230 && buf[i + 1] >= 230 && buf[i + 2] >= 230) blancos.push({ x, y });
      else if (buf[i] > 200 && buf[i + 1] < 80) rojos.push({ x, y });
    }
  }
  assert.ok(blancos.length > 0, "tiene que haber rectangulo blanco");
  assert.ok(rojos.length > 0, "tiene que haber texto rojo dentro");

  const xs = blancos.map((p) => p.x);
  const ys = blancos.map((p) => p.y);
  const caja = { x0: Math.min(...xs), x1: Math.max(...xs), y0: Math.min(...ys), y1: Math.max(...ys) };
  const fuera = rojos.filter((p) => p.x < caja.x0 || p.x > caja.x1 || p.y < caja.y0 || p.y > caja.y1);
  assert.equal(fuera.length, 0,
    `${fuera.length} pixeles rojos fuera del marco ${JSON.stringify(caja)}, por ejemplo ${JSON.stringify(fuera[0])}`);
});
