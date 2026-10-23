// S-134 — el control de la persona: tapada por los graficos o con el borde de su
// cuadro a la vista. Fixtures sinteticos generados al vuelo (nunca material real):
// un rectangulo blanco que toca el borde de arriba del cuadro hace de silueta.
import { test, before, after } from "node:test";
import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import { mkdtempSync, mkdirSync, writeFileSync, readFileSync, rmSync, copyFileSync, statSync } from "node:fs";
import { join, dirname, resolve } from "node:path";
import { tmpdir } from "node:os";
import { fileURLToPath, pathToFileURL } from "node:url";

const AQUI = dirname(fileURLToPath(import.meta.url));
const RENDER = resolve(AQUI, "..", "render.mjs");
const MODULO = pathToFileURL(resolve(AQUI, "..", "subtitulos.mjs")).href;
const SUBS_FIXTURA = join(AQUI, "fixtures", "subtitulos", "subtitulos.json");
const HYPERFRAMES = resolve(AQUI, "..", "..", "hyperframes");

const ANCHO = 360;
const ALTO = 640;
const FPS = 30;
const DUR = 2;      // 2 s: entran los cuadros 0, 0.5, 1, 1.5 y el ultimo
const SILUETA = { x: 120, ancho: 120, alto: 400 };   // llega hasta la fila 0 del cuadro

let raiz;    // carpeta temporal de toda la corrida
let video;   // 2 s 360x640 testsrc2 con audio (la persona)
let base;    // alfa.mp4 y contorno.mp4 de referencia, se copian por recorte
let chrome = null;

// --- utilidades -----------------------------------------------------------

function corre(args) {
  return spawnSync(process.execPath, [RENDER, ...args], { encoding: "utf8" });
}

function correRender(args) {
  return corre([...args, ...(chrome ? ["--chrome", chrome] : [])]);
}

function salida(r) {
  return r.stdout + r.stderr;
}

// los casos que esperan codigo 2 tienen que fallar por lo que dicen, no porque la
// opcion todavia no exista ("opcion desconocida"): si no, pasarian en verde solos.
function reconocida(texto) {
  assert.doesNotMatch(texto, /opcion desconocida/, `la opcion no existe todavia: ${texto.trim()}`);
}

function ffmpeg(args) {
  return spawnSync("ffmpeg", ["-hide_banner", "-loglevel", "error", "-y", ...args], {
    encoding: "utf8",
    maxBuffer: 1 << 28,
  });
}

function json(file) {
  return JSON.parse(readFileSync(file, "utf8"));
}

// --- paginas --------------------------------------------------------------

const pagina = (texto) => `<meta charset="utf-8"><body style="margin:0">` +
  `<canvas id="c" width="${ANCHO}" height="${ALTO}"></canvas><script>
const g = document.getElementById("c").getContext("2d");
${texto}
</script>`;

// gris y encima lo que pida el test
const paginaPersona = (extra) => pagina(`
window.seek = async (t) => {
  g.clearRect(0, 0, ${ANCHO}, ${ALTO});
  g.fillStyle = "#808080";
  g.fillRect(0, 0, ${ANCHO}, ${ALTO});
  ${extra}
};`);

const PANTALLA_COMPLETA = `g.drawImage(await persona(t), 0, 0, ${ANCHO}, ${ALTO});`;
const MITAD_ABAJO = `
  g.drawImage(await persona(t), 0, 0, ${ANCHO}, ${ALTO});
  g.fillStyle = "#000000";
  g.fillRect(0, 200, ${ANCHO}, ${ALTO - 200});`;

// la persona y despues un subtitulo del fixture encima de la silueta
const PAGINA_SUBTITULO = `<meta charset="utf-8"><body style="margin:0">
<canvas id="c" width="${ANCHO}" height="${ALTO}"></canvas>
<script type="module">
import { cargarSubtitulos, dibujarSubtitulo } from ${JSON.stringify(MODULO)};
const g = document.getElementById("c").getContext("2d");
const subs = cargarSubtitulos("./subtitulos.json");
window.seek = async (t) => {
  g.clearRect(0, 0, ${ANCHO}, ${ALTO});
  g.fillStyle = "#808080";
  g.fillRect(0, 0, ${ANCHO}, ${ALTO});
  g.drawImage(await persona(t), 0, 0, ${ANCHO}, ${ALTO});
  dibujarSubtitulo(g, t, await subs, { x: 180, y: 200 });
};
</script>`;

function paginaEn(dir, texto) {
  mkdirSync(dir, { recursive: true });
  writeFileSync(join(dir, "index.html"), texto, "utf8");
  return dir;
}

// --- fixtures -------------------------------------------------------------

// negro con el rectangulo blanco de la silueta, pegado al borde de arriba
function capaSilueta(destino) {
  const r = ffmpeg([
    "-f", "lavfi", "-i", `color=c=black:s=${ANCHO}x${ALTO}:r=${FPS}:d=${DUR}`,
    "-f", "lavfi", "-i", `color=c=white:s=${SILUETA.ancho}x${SILUETA.alto}:r=${FPS}:d=${DUR}`,
    "-filter_complex", `[0:v][1:v]overlay=${SILUETA.x}:0`,
    "-c:v", "libx264", "-pix_fmt", "yuv420p", destino,
  ]);
  assert.equal(r.status, 0, `no se pudo crear ${destino}: ${r.stderr}`);
}

// la carpeta que devuelve recorte.py: alfa, contorno y su json
function creaRecorte(nombre, cambia = (j) => j) {
  const dir = join(raiz, nombre);
  mkdirSync(dir, { recursive: true });
  copyFileSync(join(base, "alfa.mp4"), join(dir, "alfa.mp4"));
  copyFileSync(join(base, "contorno.mp4"), join(dir, "contorno.mp4"));
  const s = statSync(video);
  const j = cambia({
    video: { ruta: resolve(video), tamano: s.size, fecha: s.mtimeMs },
    fps: FPS, ancho: ANCHO, alto: ALTO, borde: 8,
  });
  writeFileSync(join(dir, "recorte.json"), JSON.stringify(j, null, 2), "utf8");
  return dir;
}

// --- control --------------------------------------------------------------

let n = 0;

// corre el control sobre una pagina y devuelve {r, salida, json}
function control(textoPagina, nombre, extra = []) {
  const dir = paginaEn(join(raiz, nombre), textoPagina);
  const rec = creaRecorte(`rec-${nombre}`);
  const destino = join(raiz, `control-${n++}.json`);
  const r = correRender([dir, "--fondo", video, "--recorte", rec, "--control", destino,
    "--dur", String(DUR), "--fps", String(FPS), ...extra]);
  const d = r.status === 0 || r.status === 1 ? json(destino) : null;
  return { r, texto: salida(r), d };
}

const cuadrosConPersona = (d) => d.cuadros.filter((c) => c.en_pantalla);

before(() => {
  raiz = mkdtempSync(join(tmpdir(), "s134-persona-"));
  video = join(raiz, "persona.mp4");
  const v = ffmpeg([
    "-f", "lavfi", "-i", `testsrc2=size=${ANCHO}x${ALTO}:rate=${FPS}:duration=${DUR}`,
    "-f", "lavfi", "-i", `sine=frequency=440:duration=${DUR}`,
    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", video,
  ]);
  assert.equal(v.status, 0, `no se pudo crear el video: ${v.stderr}`);

  base = join(raiz, "base");
  mkdirSync(base, { recursive: true });
  capaSilueta(join(base, "alfa.mp4"));
  capaSilueta(join(base, "contorno.mp4"));

  const c = spawnSync("npx", ["hyperframes", "browser", "path"], {
    cwd: HYPERFRAMES, encoding: "utf8", shell: true,
  });
  if (c.status === 0) {
    const lineas = (c.stdout || "").trim().split(/\r?\n/);
    chrome = lineas[lineas.length - 1].trim();
  }
});

after(() => {
  if (raiz) rmSync(raiz, { recursive: true, force: true });
});

// --- 1. la persona a pantalla completa: nada tapado y el corte en el borde --

test("a pantalla completa no hay tapada ni corte y el codigo es 0", () => {
  const { r, texto, d } = control(paginaPersona(PANTALLA_COMPLETA), "pantalla");
  assert.equal(r.status, 0, texto);
  assert.ok(cuadrosConPersona(d).length > 0, `la persona tiene que estar en pantalla: ${texto}`);
  for (const c of cuadrosConPersona(d)) {
    assert.ok(c.tapada < 0.02, `en ${c.t} no debe haber tapada: ${c.tapada}`);
    assert.equal(c.corte_px, 0, `en ${c.t} el corte cae en el borde del lienzo: ${c.corte_px}`);
  }
  assert.deepEqual(d.tapadas, [], texto);
  assert.deepEqual(d.cortes, [], texto);
  assert.match(texto, /OK control: \d+ cuadros con persona, 0 tapadas, 0 cortes/);
});

// --- 2. la persona achicada y bajada: el borde del cuadro a la vista -------

test("achicada y bajada el borde del cuadro de la persona queda a la vista", () => {
  const { r, texto, d } = control(
    paginaPersona(`g.drawImage(await persona(t), 90, 200, 180, 320);`), "achicada ñ con tilde");
  assert.equal(r.status, 1, texto);
  assert.match(texto, /CORTE t=/);
  assert.ok(cuadrosConPersona(d).length > 0, texto);
  for (const c of cuadrosConPersona(d)) {
    assert.ok(c.corte_px > 20, `en ${c.t} tiene que haber corte: ${c.corte_px}`);
  }
  assert.ok(d.cortes.length > 0, `cortes tiene que traer los t: ${JSON.stringify(d.cortes)}`);
  assert.deepEqual(d.tapadas, [], texto);
});

// --- 3. lo que se dibuja despues de la persona la tapa ---------------------

test("un rectangulo sobre la mitad de abajo de la silueta la tapa", () => {
  const { r, texto, d } = control(paginaPersona(MITAD_ABAJO), "tapada");
  assert.equal(r.status, 1, texto);
  assert.match(texto, /TAPADA t=/);
  assert.ok(d.tapadas.length > 0, texto);
  for (const c of cuadrosConPersona(d)) {
    assert.ok(c.tapada > 0.4 && c.tapada < 0.6, `en ${c.t} la mitad de abajo esta tapada: ${c.tapada}`);
  }
  assert.match(texto, /OK control: \d+ cuadros con persona, [1-9]\d* tapadas, 0 cortes/);
});

// --- 4. lo mismo dibujado antes de la persona no la tapa -------------------

test("el mismo rectangulo dibujado antes de la persona no la tapa", () => {
  const { r, texto, d } = control(paginaPersona(`
  g.fillStyle = "#000000";
  g.fillRect(0, 200, ${ANCHO}, ${ALTO - 200});
  g.drawImage(await persona(t), 0, 0, ${ANCHO}, ${ALTO});`), "antes");
  assert.equal(r.status, 0, texto);
  assert.ok(cuadrosConPersona(d).length > 0, texto);
  for (const c of cuadrosConPersona(d)) {
    assert.ok(c.tapada < 0.02, `en ${c.t} no debe haber tapada: ${c.tapada}`);
  }
  assert.deepEqual(d.tapadas, [], texto);
  assert.match(texto, /OK control: \d+ cuadros con persona, 0 tapadas, 0 cortes/);
});

// --- 5. los subtitulos no cuentan como tapada ------------------------------

test("un subtitulo encima de la silueta no cuenta como tapada", () => {
  const dir = join(raiz, "subtitulo");
  paginaEn(dir, PAGINA_SUBTITULO);
  copyFileSync(SUBS_FIXTURA, join(dir, "subtitulos.json"));
  const rec = creaRecorte("rec-subtitulo");
  const destino = join(raiz, `control-${n++}.json`);
  const r = correRender([dir, "--fondo", video, "--recorte", rec, "--control", destino,
    "--dur", String(DUR), "--fps", String(FPS)]);
  const texto = salida(r);
  assert.equal(r.status, 0, texto);
  const d = json(destino);
  assert.ok(cuadrosConPersona(d).length > 0, texto);
  for (const c of cuadrosConPersona(d)) {
    assert.ok(c.tapada < 0.02, `en ${c.t} el subtitulo no tapa: ${c.tapada}`);
  }
  assert.deepEqual(d.tapadas, [], texto);
  assert.doesNotMatch(texto, /TAPADA t=/);
});

// --- 6. sin persona en pantalla -------------------------------------------

test("una pagina que no dibuja la persona no la ve en pantalla", () => {
  const { r, texto, d } = control(
    paginaPersona(`g.fillStyle = "#00ff00"; g.fillRect(0, 0, ${ANCHO}, ${ALTO});`), "sin-persona");
  assert.equal(r.status, 0, texto);
  assert.ok(d.cuadros.length > 0, texto);
  for (const c of d.cuadros) {
    assert.equal(c.en_pantalla, false, `en ${c.t} no hay persona en pantalla`);
  }
  assert.deepEqual(d.tapadas, [], texto);
  assert.deepEqual(d.cortes, [], texto);
  assert.match(texto, /OK control: 0 cuadros con persona, 0 tapadas, 0 cortes/);
});

// --- 7. lo que recorta el clip no es tapado --------------------------------

test("con un clip que deja ver media persona nada esta tapado", () => {
  const { r, texto, d } = control(paginaPersona(`
  g.save();
  g.beginPath();
  g.rect(0, 0, 180, ${ALTO});
  g.clip();
  g.drawImage(await persona(t), 0, 0, ${ANCHO}, ${ALTO});
  g.restore();`), "clip");
  assert.equal(r.status, 0, texto);
  assert.ok(cuadrosConPersona(d).length > 0, texto);
  for (const c of cuadrosConPersona(d)) {
    assert.ok(c.tapada < 0.02, `en ${c.t} el clip no tapa: ${c.tapada}`);
  }
  assert.deepEqual(d.tapadas, [], texto);
});

// --- 8. --control mal pedido ----------------------------------------------

test("--control sin --recorte falla con codigo 2", () => {
  const dir = paginaEn(join(raiz, "mal-pedido"), paginaPersona(PANTALLA_COMPLETA));
  const r = correRender([dir, "--fondo", video, "--control", join(raiz, "control-8.json"),
    "--dur", "1", "--fps", String(FPS)]);
  assert.equal(r.status, 2, salida(r));
  reconocida(salida(r));
});

// --- 9 a 12. la persona dibujada con fondo(t) tambien se mide (S-137) ------

const FONDO_COMPLETO = `g.drawImage(await fondo(t), 0, 0, ${ANCHO}, ${ALTO});`;
const FONDO_MITAD = FONDO_COMPLETO + `
  g.fillStyle = "#000000";
  g.fillRect(0, 200, ${ANCHO}, ${ALTO - 200});`;

test("fondo(t) a pantalla completa: en pantalla, sin tapada ni corte, codigo 0", () => {
  const { r, texto, d } = control(paginaPersona(FONDO_COMPLETO), "fondo-completo");
  assert.equal(r.status, 0, texto);
  assert.ok(cuadrosConPersona(d).length > 0, `tiene que ver la persona: ${texto}`);
  for (const c of cuadrosConPersona(d)) {
    assert.ok(c.tapada < 0.02, `en ${c.t} no debe haber tapada: ${c.tapada}`);
    assert.equal(c.corte_px, 0, `una ventana de fondo no es un corte: ${c.corte_px}`);
  }
  assert.deepEqual(d.cortes, [], texto);
});

test("fondo(t) a pantalla completa y un rectangulo que tapa la mitad de abajo de la silueta", () => {
  const { r, texto, d } = control(paginaPersona(FONDO_MITAD), "fondo-tapada");
  assert.equal(r.status, 1, texto);
  assert.match(texto, /TAPADA t=/);
  for (const c of cuadrosConPersona(d)) {
    assert.ok(c.tapada > 0.4 && c.tapada < 0.6, `en ${c.t} media silueta tapada: ${c.tapada}`);
  }
  assert.deepEqual(d.cortes, [], texto);
});

test("fondo(t) achicado en una ventana sin nada encima: sin tapada ni corte", () => {
  const { r, texto, d } = control(
    paginaPersona(`g.drawImage(await fondo(t), 90, 200, 180, 320);`), "fondo-ventana ñ");
  assert.equal(r.status, 0, texto);
  assert.ok(cuadrosConPersona(d).length > 0, texto);
  for (const c of cuadrosConPersona(d)) {
    assert.ok(c.tapada < 0.02, `en ${c.t} no debe haber tapada: ${c.tapada}`);
    assert.equal(c.corte_px, 0, `en ${c.t} la ventana no es un corte: ${c.corte_px}`);
  }
});

test("fondo(t) a pantalla completa y encima persona(t) achicada: cuenta el corte de la persona", () => {
  const { r, texto, d } = control(paginaPersona(FONDO_COMPLETO + `
  g.drawImage(await persona(t), 90, 200, 180, 320);`), "fondo-persona");
  assert.equal(r.status, 1, texto);
  assert.match(texto, /CORTE t=/);
  assert.ok(cuadrosConPersona(d).length > 0, texto);
  for (const c of cuadrosConPersona(d)) {
    assert.ok(c.corte_px > 20, `en ${c.t} el corte de la persona: ${c.corte_px}`);
  }
});

// --- 13 a 17. S-143: donde quedo la persona (caja) y la huella del cuadro (firma) --

const SIN_PERSONA = `g.fillStyle = "#00ff00"; g.fillRect(0, 0, ${ANCHO}, ${ALTO});`;
const MITADES = `
  g.fillStyle = "#ff0000";
  g.fillRect(0, 0, ${ANCHO}, ${ALTO / 2});
  g.fillStyle = "#0000ff";
  g.fillRect(0, ${ALTO / 2}, ${ANCHO}, ${ALTO / 2});`;

function cajaCerca(caja, esperada, salida) {
  assert.ok(Array.isArray(caja) && caja.length === 4,
    `caja tiene que ser [x, y, w, h]: ${JSON.stringify(caja)} ${salida}`);
  for (let i = 0; i < 4; i++) {
    assert.ok(Math.abs(caja[i] - esperada[i]) <= 0.02,
      `caja[${i}] = ${caja[i]}, se esperaba ${esperada[i]} (± 0,02)`);
  }
}

function firmaOk(firma) {
  assert.ok(Array.isArray(firma) && firma.length === 60,
    `firma tiene que traer 60 celdas (6x10): ${firma && firma.length}`);
  for (const c of firma) {
    assert.ok(Array.isArray(c) && c.length === 3 && c.every((v) => Number.isInteger(v) && v >= 0 && v <= 255),
      `cada celda es [r, g, b] entero 0-255: ${JSON.stringify(c)}`);
  }
}

test("la caja de la persona a pantalla completa es la del alfa del recorte", () => {
  const { r, texto, d } = control(paginaPersona(PANTALLA_COMPLETA), "caja-pantalla");
  assert.equal(r.status, 0, texto);
  const esperada = [SILUETA.x / ANCHO, 0, SILUETA.ancho / ANCHO, SILUETA.alto / ALTO];
  for (const c of cuadrosConPersona(d)) {
    cajaCerca(c.caja, esperada, texto);
    firmaOk(c.firma);
  }
});

test("la caja sigue a la persona achicada y bajada", () => {
  const { r, texto, d } = control(
    paginaPersona(`g.drawImage(await persona(t), 90, 200, 180, 320);`), "caja-achicada");
  assert.equal(r.status, 1, texto);
  const sx = 180 / ANCHO, sy = 320 / ALTO;
  const esperada = [(90 + SILUETA.x * sx) / ANCHO, 200 / ALTO,
    (SILUETA.ancho * sx) / ANCHO, (SILUETA.alto * sy) / ALTO];
  for (const c of cuadrosConPersona(d)) cajaCerca(c.caja, esperada, texto);
});

test("sin persona la caja es null y la firma sigue estando", () => {
  const { r, texto, d } = control(paginaPersona(SIN_PERSONA), "caja-sin-persona");
  assert.equal(r.status, 0, texto);
  assert.ok(d.cuadros.length > 0, texto);
  for (const c of d.cuadros) {
    assert.equal(c.caja, null, `en ${c.t} no hay persona: ${JSON.stringify(c.caja)}`);
    firmaOk(c.firma);
  }
});

test("la firma resume los colores del cuadro: arriba rojo, abajo azul", () => {
  const { r, texto, d } = control(paginaPersona(MITADES), "firma-mitades");
  assert.equal(r.status, 0, texto);
  const c = d.cuadros[0];
  firmaOk(c.firma);
  for (let i = 0; i < 30; i++) {
    assert.ok(c.firma[i][0] > 245 && c.firma[i][1] < 10 && c.firma[i][2] < 10,
      `la celda ${i} es roja: ${JSON.stringify(c.firma[i])}`);
  }
  for (let i = 30; i < 60; i++) {
    assert.ok(c.firma[i][2] > 245 && c.firma[i][0] < 10 && c.firma[i][1] < 10,
      `la celda ${i} es azul: ${JSON.stringify(c.firma[i])}`);
  }
});

// --- 18 a 20. S-155: las ventanas de b-roll no se miden ---------------------

// la persona a pantalla completa y encima un negro entero: tapada en todos los cuadros
const TAPA_ENTERA = `
  g.drawImage(await persona(t), 0, 0, ${ANCHO}, ${ALTO});
  g.fillStyle = "#000000";
  g.fillRect(0, 0, ${ANCHO}, ${ALTO});`;

const BROLL_DESDE = 0.5, BROLL_HASTA = 1.5;
const dentroBroll = (t) => t >= BROLL_DESDE && t < BROLL_HASTA;

// el control de una pagina, con o sin paquetes.json en su carpeta
function controlPaquetes(textoPagina, nombre, conPaquetes) {
  const dir = paginaEn(join(raiz, nombre), textoPagina);
  if (conPaquetes) {
    writeFileSync(join(dir, "paquetes.json"), JSON.stringify({
      duracion_s: DUR, graficos: [],
      broll: [{ momento: 1, desde_s: BROLL_DESDE, hasta_s: BROLL_HASTA, que: "prueba" }],
    }), "utf8");
  }
  const rec = creaRecorte(`rec-${nombre}`);
  const destino = join(raiz, `control-${n++}.json`);
  const r = correRender([dir, "--fondo", video, "--recorte", rec, "--control", destino,
    "--dur", String(DUR), "--fps", String(FPS)]);
  return { r, texto: salida(r), d: r.status === 0 || r.status === 1 ? json(destino) : null };
}

test("en una ventana de b-roll no se mide: broll:true, sin caja ni firma, sin TAPADA ni CORTE", () => {
  const { r, texto, d } = controlPaquetes(paginaPersona(TAPA_ENTERA), "broll-ventana", true);
  assert.equal(r.status, 1, texto);
  assert.ok(d, `falta el json del control: ${texto}`);
  const enVentana = d.cuadros.filter((c) => dentroBroll(c.t));
  assert.equal(enVentana.length, 2, `los cuadros de la ventana: ${JSON.stringify(d.cuadros)}`);
  for (const c of enVentana) {
    assert.equal(c.broll, true, `en ${c.t} tiene que decir broll:true: ${JSON.stringify(c)}`);
    assert.ok(!("caja" in c), `en ${c.t} no lleva caja: ${JSON.stringify(c)}`);
    assert.ok(!("firma" in c), `en ${c.t} no lleva firma: ${JSON.stringify(c)}`);
    assert.ok(!d.tapadas.includes(c.t), `en ${c.t} no puede haber TAPADA`);
    assert.ok(!d.cortes.includes(c.t), `en ${c.t} no puede haber CORTE`);
  }
  const tapadas = [...texto.matchAll(/TAPADA t=([\d.]+)/g)].map((m) => Number(m[1]));
  assert.ok(tapadas.length > 0, `tiene que haber TAPADA afuera de la ventana: ${texto}`);
  for (const t of tapadas) assert.ok(!dentroBroll(t), `TAPADA dentro de la ventana: t=${t}`);
  assert.doesNotMatch(texto, /CORTE t=/, texto);
  for (const c of d.cuadros.filter((c) => !dentroBroll(c.t))) {
    assert.notEqual(c.broll, true, `en ${c.t} no es broll`);
    assert.ok("caja" in c && "firma" in c, `en ${c.t} se sigue midiendo: ${JSON.stringify(c)}`);
    assert.ok(d.tapadas.includes(c.t), `en ${c.t} la persona esta tapada y tiene que avisar`);
  }
});

test("con paquetes.json, dos corridas del control dan el mismo json", () => {
  const a = controlPaquetes(paginaPersona(TAPA_ENTERA), "broll-ida", true);
  const b = controlPaquetes(paginaPersona(TAPA_ENTERA), "broll-vuelta", true);
  assert.ok(a.d && b.d, `falta algun json: ${a.texto}\n${b.texto}`);
  assert.deepEqual(b.d, a.d);
});

test("sin paquetes.json el control mide todos los cuadros como hoy", () => {
  const { r, texto, d } = controlPaquetes(paginaPersona(TAPA_ENTERA), "broll-sin-paquetes", false);
  assert.equal(r.status, 1, texto);
  assert.ok(d, `falta el json del control: ${texto}`);
  assert.equal(d.cuadros.length, 5, `los cuadros de 2 s a 0,5 s: ${JSON.stringify(d.cuadros)}`);
  for (const c of d.cuadros) {
    assert.ok(!("broll" in c), `en ${c.t} no lleva broll: ${JSON.stringify(c)}`);
    assert.ok("caja" in c && "firma" in c, `en ${c.t} se mide como hoy: ${JSON.stringify(c)}`);
  }
  assert.equal(d.tapadas.length, d.cuadros.length, JSON.stringify(d.tapadas));
  assert.equal([...texto.matchAll(/TAPADA t=/g)].length, d.cuadros.length, texto);
});

test("un subtitulo dibujado no cambia la firma", () => {
  const sinSub = PAGINA_SUBTITULO.replace(/^.*dibujarSubtitulo\(.*$/m, "");
  const corre = (textoPagina, nombre) => {
    const dir = join(raiz, nombre);
    paginaEn(dir, textoPagina);
    copyFileSync(SUBS_FIXTURA, join(dir, "subtitulos.json"));
    const rec = creaRecorte(`rec-${nombre}`);
    const destino = join(raiz, `control-${n++}.json`);
    const r = correRender([dir, "--fondo", video, "--recorte", rec, "--control", destino,
      "--dur", String(DUR), "--fps", String(FPS)]);
    return { r, texto: salida(r), d: json(destino) };
  };
  const a = corre(PAGINA_SUBTITULO, "firma-con-sub");
  const b = corre(sinSub, "firma-sin-sub");
  assert.equal(a.r.status, 0, a.texto);
  assert.equal(b.r.status, 0, b.texto);
  assert.ok(cuadrosConPersona(a.d).length > 0, a.texto);
  firmaOk(cuadrosConPersona(a.d)[0].firma);
  assert.deepEqual(cuadrosConPersona(a.d)[0].firma, cuadrosConPersona(b.d)[0].firma);
});
