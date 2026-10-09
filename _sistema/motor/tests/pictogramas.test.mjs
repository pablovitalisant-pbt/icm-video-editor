// S-139 — los pictogramas del motor: dibujos de verdad (Phosphor, MIT) con el color
// y el recorte que pida la pagina. El fixture del repo se copia a una carpeta temporal
// y ahi deja el render sus salidas; los medios son sinteticos (el propio canvas).
import { test, before, after } from "node:test";
import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import { mkdtempSync, mkdirSync, writeFileSync, readFileSync, copyFileSync, existsSync, rmSync } from "node:fs";
import { join, dirname, resolve } from "node:path";
import { tmpdir } from "node:os";
import { fileURLToPath, pathToFileURL } from "node:url";

const AQUI = dirname(fileURLToPath(import.meta.url));
const RENDER = resolve(AQUI, "..", "render.mjs");
const MODULO = pathToFileURL(resolve(AQUI, "..", "pictogramas.mjs")).href;
const FIXTURA = join(AQUI, "fixtures", "pictogramas");
const REAL = resolve(AQUI, "..", "..", "hyperframes", "iconos", "iconos.svg");
const REAL_BOLD = resolve(AQUI, "..", "..", "hyperframes", "iconos", "iconos-bold.svg");

const ANCHO = 600;
const ALTO = 600;
const X0 = 200;   // donde el fixture dibuja el pictograma sin recorte
const Y0 = 200;
const LADO = 200;

let raiz;
let chrome = null;
let n = 0;

// --- utilidades -----------------------------------------------------------

// Copia el fixture a la carpeta temporal y le deja el caso del test.
function arma(nombre, extra = {}) {
  const dir = join(raiz, nombre);
  mkdirSync(dir, { recursive: true });
  const html = readFileSync(join(FIXTURA, "index.html"), "utf8")
    .replace('"../../../pictogramas.mjs"', JSON.stringify(MODULO));
  writeFileSync(join(dir, "index.html"), html, "utf8");
  copyFileSync(join(FIXTURA, "iconos.svg"), join(dir, "iconos.svg"));
  copyFileSync(join(FIXTURA, "iconos-linea.svg"), join(dir, "iconos-linea.svg"));
  if (extra.svgReal) copyFileSync(REAL, join(dir, "iconos-real.svg"));
  if (extra.svgBold) copyFileSync(REAL_BOLD, join(dir, "iconos-bold.svg"));
  writeFileSync(join(dir, "caso.json"), JSON.stringify({ caso: nombre, ...extra }), "utf8");
  return dir;
}

// un solo cuadro (t = 0) y su hoja
function render(dir) {
  const hoja = join(raiz, `hoja-${n++}.png`);
  return spawnSync(process.execPath,
    [RENDER, dir, "--cuadros", "0", "--hoja", hoja, "--columnas", "1",
     ...(chrome ? ["--chrome", chrome] : [])], { encoding: "utf8" });
}

function pixeles(dir) {
  const archivo = join(dir, "cuadros", "t0.00.png");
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
      if (f(buf[i], buf[i + 1], buf[i + 2])) out.push({ x, y });
    }
  }
  return out;
}

function enLaFila(buf, y, f) {
  const out = [];
  for (let x = 0; x < ANCHO; x++) {
    const i = (y * ANCHO + x) * 4;
    if (f(buf[i], buf[i + 1], buf[i + 2])) out.push(x);
  }
  return out;
}

const gris = (r, g, b) => Math.abs(r - 128) <= 6 && Math.abs(g - 128) <= 6 && Math.abs(b - 128) <= 6;
const rojo = (r, g, b) => r > 200 && g < 60 && b < 60;
const negro = (r, g, b) => r < 40 && g < 40 && b < 40;
const blanco = (r, g, b) => r > 235 && g > 235 && b > 235;
const azul = (r, g, b) => b > 200 && r < 80 && g < 80;
const verde = (r, g, b) => r < 80 && g > 200 && b < 80;
const cerca = (r, g, b, R, G, B, tol = 40) =>
  Math.abs(r - R) <= tol && Math.abs(g - G) <= tol && Math.abs(b - B) <= tol;
// el color de la silueta mezclado con el gris del fondo (lo que deja el borde antialias):
// #00a000 sobre #808080 da r=b y g = 128 + 32*(1 - r/128)
const verdeGris = (r, g, b) => Math.abs(b - r) <= 8 && Math.abs(g - (128 + 32 * (1 - r / 128))) <= 14;
const MARCA = { x0: 550, x1: 600, y0: 550, y1: 600 };

// el marcador de control de la pagina: verde si el caso se cumple, rojo si no
function exigeVerde(dir, r, porque) {
  assert.equal(r.status, 0, r.stdout + r.stderr);
  const b = pixeles(dir);
  const rojos = busca(b, rojo, MARCA).length;
  const verdes = busca(b, verde, MARCA).length;
  assert.equal(rojos, 0, `la pagina pinto rojo: ${porque}`);
  assert.ok(verdes > 100, `la pagina no pinto verde: ${porque}`);
}

before(() => {
  raiz = mkdtempSync(join(tmpdir(), "s139-pics-"));
  const r = spawnSync("npx hyperframes browser path", { cwd: join(AQUI, "..", "..", "hyperframes"), encoding: "utf8", shell: true });
  if (r.status === 0) {
    const lineas = (r.stdout || "").trim().split(/\r?\n/);
    chrome = lineas[lineas.length - 1].trim();
  }
});

after(() => {
  if (raiz) rmSync(raiz, { recursive: true, force: true });
});

// --- 1. el dibujo, su relleno y su linea ---------------------------------

test("un pictograma se dibuja con su relleno y su linea, y no sale de su cuadrado", () => {
  const dir = arma("basico");
  const r = render(dir);
  assert.equal(r.status, 0, r.stdout + r.stderr);

  const b = pixeles(dir);
  const dentro = { x0: X0, x1: X0 + LADO, y0: Y0, y1: Y0 + LADO };
  assert.ok(busca(b, rojo, dentro).length > 200, "el relleno rojo debe verse dentro del cuadrado");
  assert.ok(busca(b, negro, dentro).length > 200, "la linea negra debe verse dentro del cuadrado");

  const zonas = [
    { x0: 0, x1: ANCHO, y0: 0, y1: Y0 },
    { x0: 0, x1: ANCHO, y0: Y0 + LADO, y1: ALTO },
    { x0: 0, x1: X0, y0: Y0, y1: Y0 + LADO },
    { x0: X0 + LADO, x1: ANCHO, y0: Y0, y1: Y0 + LADO },
  ];
  let fuera = 0;
  for (const z of zonas) fuera += busca(b, (r2, g2, b2) => !gris(r2, g2, b2), z).length;
  assert.equal(fuera, 0, `fuera del cuadrado todo debe seguir gris: ${fuera} pixeles`);
});

// --- 2. recorte: borde blanco y canvas mas grande -------------------------

test("con recorte hay borde blanco alrededor del dibujo y el canvas es mas grande", () => {
  // la carpeta lleva espacio, tilde y ñ como cualquier ruta de este ICM
  const dir = arma("recorte con tilde ñ");
  const r = render(dir);
  assert.equal(r.status, 0, r.stdout + r.stderr);

  const b = pixeles(dir);
  const marco = busca(b, azul);
  assert.ok(marco.length > 100, "falta el marco azul del canvas devuelto");
  const ancho = Math.max(...marco.map((p) => p.x)) - Math.min(...marco.map((p) => p.x));
  assert.ok(ancho > LADO, `el canvas con recorte debe pasar de ${LADO}: ${ancho}`);

  // el fixture centra el canvas devuelto en (300, 300): en esa fila, el blanco
  // sobra a los dos lados del dibujo justo el borde (12 px, mas el suavizado)
  const blancos = enLaFila(b, 300, blanco);
  const negros = enLaFila(b, 300, negro);
  assert.ok(blancos.length > 0, "en la fila del medio debe haber borde blanco");
  assert.ok(negros.length > 0, "en la fila del medio debe estar la linea del dibujo");
  const izq = Math.min(...negros) - Math.min(...blancos);
  const der = Math.max(...blancos) - Math.max(...negros);
  assert.ok(izq >= 6 && izq <= 20, `a la izquierda el borde blanco debe medir ~12 px: ${izq}`);
  assert.ok(der >= 6 && der <= 20, `a la derecha el borde blanco debe medir ~12 px: ${der}`);
});

// --- 3. cache -------------------------------------------------------------

test("el mismo nombre y las mismas opciones dan el mismo canvas, y con otro px otro", () => {
  const dir = arma("cache");
  exigeVerde(dir, render(dir), "dos llamadas iguales no devolvieron el mismo objeto o el px no cambia el canvas");
});

// --- 4. nombre que no existe ---------------------------------------------

test("un nombre que no existe lanza con los parecidos, y existe() responde", () => {
  const dir = arma("error");
  exigeVerde(dir, render(dir), "el error no dice 'pictograma desconocido' y 'parecidos:' o existe() falla");
});

// --- 5. el iconos.svg real ------------------------------------------------

test("el iconos.svg real carga y trae heartbeat en menos de 2 s", { skip: !existsSync(REAL) }, () => {
  const dir = arma("real", { svgReal: true, svg: "./iconos-real.svg" });
  exigeVerde(dir, render(dir), "el iconos.svg real no carga, no trae heartbeat o tarda 2 s o mas");
});

// --- 6. silueta -----------------------------------------------------------

test("silueta: el dibujo entero queda de un solo color y no pinta menos que la linea sola", () => {
  const dir = arma("silueta");
  const r = render(dir);
  assert.equal(r.status, 0, r.stdout + r.stderr);

  const b = pixeles(dir);
  const pintado = (r2, g2, b2) => !gris(r2, g2, b2);
  const silueta = busca(b, pintado, { x0: 200, x1: 400, y0: 200, y1: 400 });
  const soloLinea = busca(b, pintado, { x0: 200, x1: 400, y0: 0, y1: 200 });
  assert.ok(silueta.length > 1000, `la silueta tiene que pintar: ${silueta.length}`);
  assert.ok(soloLinea.length > 100, `el dibujo sin relleno tiene que pintar: ${soloLinea.length}`);

  // todo pintado es el verde de la silueta, salvo lo que deja el borde antialias
  const otro = silueta.filter((p) => { const i = (p.y * ANCHO + p.x) * 4; return !verdeGris(b[i], b[i + 1], b[i + 2]); });
  assert.ok(otro.length <= silueta.length * 0.05, `pintado con otro color que la silueta: ${otro.length} de ${silueta.length}`);
  assert.ok(silueta.length >= soloLinea.length,
    `la silueta tiene que pintar al menos lo que la linea sola: ${silueta.length} < ${soloLinea.length}`);
});

// --- 7. temblor -----------------------------------------------------------

test("temblor: cambia el dibujo, conserva el area, y la misma semilla da los mismos pixeles", () => {
  const dir = arma("temblor");
  const r = render(dir);
  assert.equal(r.status, 0, r.stdout + r.stderr);
  const primera = pixeles(dir);
  const r2 = render(dir);
  assert.equal(r2.status, 0, r2.stdout + r2.stderr);
  assert.ok(pixeles(dir).equals(primera), "la misma semilla tiene que dar los mismos pixeles en cada render");

  const caja = (k) => ({ x0: k * 200, x1: k * 200 + 200, y0: 0, y1: 200 });
  const pinta = (k) => busca(primera, (r3, g3, b3) => !gris(r3, g3, b3), caja(k));
  const sin = pinta(0), con = pinta(1);
  assert.ok(sin.length > 1000 && con.length > 1000, `las imagenes tienen que pintar: ${sin.length} y ${con.length}`);
  assert.ok(con.length >= sin.length * 0.75 && con.length <= sin.length * 1.25,
    `el area pintada cambio mas del 25 %: ${con.length} contra ${sin.length}`);

  // cuantos pixeles cambian entre la imagen sin temblor y la temblada (misma zona)
  const distintos = (k, j) => {
    let n2 = 0;
    for (let y = 0; y < 200; y++) {
      for (let x = 0; x < 200; x++) {
        const i = (y * ANCHO + k * 200 + x) * 4, i2 = (y * ANCHO + j * 200 + x) * 4;
        const d = Math.abs(primera[i] - primera[i2]) + Math.abs(primera[i + 1] - primera[i2 + 1]) +
          Math.abs(primera[i + 2] - primera[i2 + 2]);
        if (d > 30) n2++;
      }
    }
    return n2;
  };
  const cambian = distintos(0, 1);
  assert.ok(cambian > sin.length * 0.05, `el temblor casi no cambio el dibujo: ${cambian} pixeles de ${sin.length}`);
  assert.ok(distintos(1, 2) > 100, "con otra semilla el dibujo tiene que salir distinto");
});

// --- 8. parte -------------------------------------------------------------

test("parte: el canvas mide la fraccion pedida del dibujo y trae tinta", () => {
  const dir = arma("parte");
  exigeVerde(dir, render(dir), "el canvas de la parte no mide 100 x 200 o no hay tinta");
  const b = pixeles(dir);
  const pintado = (r2, g2, b2) => !gris(r2, g2, b2);
  assert.ok(busca(b, pintado, { x0: 200, x1: 300, y0: 200, y1: 400 }).length > 100, "la parte tiene que traer tinta");
  assert.equal(busca(b, pintado, { x0: 300, x1: 600, y0: 200, y1: 400 }).length, 0,
    "la parte no puede pintar fuera de su canvas de 100 x 200");
});

// --- 9. la cache con las opciones nuevas ----------------------------------

test("las opciones nuevas entran en la cache: mismas opciones, el mismo canvas", () => {
  const dir = arma("cache-opciones");
  exigeVerde(dir, render(dir), "con temblor y parte, dos llamadas iguales no dieron el mismo objeto, la semilla no cambia el canvas o el tamano no es w*px por h*px");
});

// --- 10. silueta con recorte ----------------------------------------------

test("silueta con recorte: borde blanco alrededor de la silueta", () => {
  const dir = arma("silueta recorte ñ");
  const r = render(dir);
  assert.equal(r.status, 0, r.stdout + r.stderr);

  const b = pixeles(dir);
  assert.ok(busca(b, azul).length > 100, "falta el marco azul del canvas devuelto");
  const blancos = enLaFila(b, 300, blanco);
  const verdes = enLaFila(b, 300, (r2, g2, b2) => cerca(r2, g2, b2, 0, 160, 0));
  assert.ok(blancos.length > 0, "en la fila del medio debe haber borde blanco");
  assert.ok(verdes.length > 0, "en la fila del medio debe estar la silueta");
  const izq = Math.min(...verdes) - Math.min(...blancos);
  const der = Math.max(...blancos) - Math.max(...verdes);
  assert.ok(izq >= 6 && izq <= 20, `a la izquierda el borde blanco debe medir ~12 px: ${izq}`);
  assert.ok(der >= 6 && der <= 20, `a la derecha el borde blanco debe medir ~12 px: ${der}`);
});

// --- 11. los pesos sin relleno --------------------------------------------

test("un simbolo de solo linea se pinta con su linea, y con dos path pinta mas", () => {
  const dir = arma("linea", { svg: "./iconos-linea.svg" });
  const r = render(dir);
  assert.equal(r.status, 0, r.stdout + r.stderr);

  const b = pixeles(dir);
  const uno = busca(b, negro, { x0: 0, x1: 200, y0: 0, y1: 200 });
  const dos = busca(b, negro, { x0: 200, x1: 400, y0: 0, y1: 200 });
  assert.ok(uno.length > 200, `el simbolo de un path tiene que pintar negro: ${uno.length}`);
  assert.ok(dos.length > 200, `el simbolo de dos path tiene que pintar negro: ${dos.length}`);
  assert.ok(dos.length > uno.length,
    `los dos path tienen que pintar mas que solo el primero: ${dos.length} contra ${uno.length}`);
});

test("un simbolo sin relleno tambien sale con temblor", () => {
  const dir = arma("linea temblor ñ", { svg: "./iconos-linea.svg" });
  const r = render(dir);
  assert.equal(r.status, 0, r.stdout + r.stderr);

  const b = pixeles(dir);
  const tinta = busca(b, negro, { x0: 200, x1: 400, y0: 200, y1: 400 });
  assert.ok(tinta.length > 100, `el temblor dejo el dibujo vacio: ${tinta.length}`);
});

// el archivo real que dejo las imagenes vacias: un peso de solo linea
test("el iconos-bold.svg real ya pinta su linea", { skip: !existsSync(REAL_BOLD) }, () => {
  const dir = arma("real linea", { svgBold: true, svg: "./iconos-bold.svg" });
  const r = render(dir);
  assert.equal(r.status, 0, r.stdout + r.stderr);

  const b = pixeles(dir);
  const tinta = busca(b, negro, { x0: 200, x1: 400, y0: 200, y1: 400 });
  assert.ok(tinta.length > 100, `heartbeat del peso bold salio vacio: ${tinta.length}`);
});

test("un simbolo sin relleno tambien sale con recorte, y con su borde blanco", () => {
  const dir = arma("linea recorte", { svg: "./iconos-linea.svg" });
  const r = render(dir);
  assert.equal(r.status, 0, r.stdout + r.stderr);

  const b = pixeles(dir);
  assert.ok(busca(b, azul).length > 100, "falta el marco azul del canvas devuelto");
  const blancos = enLaFila(b, 300, blanco);
  const negros = enLaFila(b, 300, negro);
  assert.ok(blancos.length > 0, "en la fila del medio debe haber borde blanco");
  assert.ok(negros.length > 0, "en la fila del medio debe estar la linea del dibujo");
  const izq = Math.min(...negros) - Math.min(...blancos);
  assert.ok(izq >= 6 && izq <= 20, `a la izquierda el borde blanco debe medir ~12 px: ${izq}`);
});
