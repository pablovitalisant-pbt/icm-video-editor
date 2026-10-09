// S-129 — la persona ya recortada en la pagina, el fundido final sobre el cuadro
// entero y el aviso de render lento. Fixtures sinteticos generados al vuelo
// (nunca material real).
import { test, before, after } from "node:test";
import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import { mkdtempSync, mkdirSync, writeFileSync, readFileSync, rmSync, copyFileSync, statSync } from "node:fs";
import { join, dirname, resolve } from "node:path";
import { tmpdir } from "node:os";
import { fileURLToPath } from "node:url";

const AQUI = dirname(fileURLToPath(import.meta.url));
const RENDER = resolve(AQUI, "..", "render.mjs");
const HYPERFRAMES = resolve(AQUI, "..", "..", "hyperframes");

const ANCHO = 360;
const ALTO = 640;
const FPS = 30;
const DUR = 2;
const FILA = 320;   // la fila donde se miran los tres pixeles del test 1

let raiz;    // carpeta temporal de toda la corrida
let video;   // 2 s 360x640 testsrc2 con audio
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

// Los casos que esperan codigo 2 tienen que fallar por lo que dicen, no porque la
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

// todos los cuadros de un video como rgba (para el ultimo) o uno en t
function rgbTodos(file) {
  const r = spawnSync("ffmpeg", ["-hide_banner", "-loglevel", "error", "-i", file,
    "-f", "rawvideo", "-pix_fmt", "rgba", "-"], { maxBuffer: 1 << 28 });
  assert.equal(r.status, 0, `no se pudo leer ${file}: ${r.stderr}`);
  const f = ANCHO * ALTO * 4;
  assert.ok(r.stdout.length >= f, `sin cuadros en ${file}`);
  return { ultimo: r.stdout.subarray(r.stdout.length - f), cuadros: Math.round(r.stdout.length / f) };
}

function rgbEn(file, t) {
  const r = spawnSync("ffmpeg", ["-hide_banner", "-loglevel", "error", "-ss", String(t), "-i", file,
    "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgba", "-"], { maxBuffer: 1 << 28 });
  assert.equal(r.status, 0, `no se pudo leer ${file} en ${t}`);
  assert.equal(r.stdout.length, ANCHO * ALTO * 4, `tamano inesperado de ${file} en ${t}`);
  return r.stdout;
}

function px(b, x, y) {
  const i = (y * ANCHO + x) * 4;
  return [b[i], b[i + 1], b[i + 2], b[i + 3]];
}

function mediaRgb(b) {
  let s = 0;
  for (let i = 0; i < b.length; i += 4) s += (b[i] + b[i + 1] + b[i + 2]) / 3;
  return s / (b.length / 4);
}

function esAzul(p, tol = 40) { return p[2] >= 255 - tol && p[0] <= tol && p[1] <= tol; }
function esRojo(p, tol = 25) { return Math.abs(p[0] - 255) <= tol && p[1] <= tol && p[2] <= tol; }
function cerca(a, b, tol) { return a.every((v, i) => Math.abs(v - b[i]) <= tol); }

// --- paginas --------------------------------------------------------------

const pagina = (texto) => `<meta charset="utf-8"><body style="margin:0">` +
  `<canvas id="c" width="${ANCHO}" height="${ALTO}"></canvas><script>
const g = document.getElementById("c").getContext("2d");
${texto}
</script>`;

// azul puro de fondo, el contorno en rojo y encima la persona recortada
const SCRIPT_RECORTE = `
window.seek = async (t) => {
  g.clearRect(0, 0, ${ANCHO}, ${ALTO});
  g.fillStyle = "#0000ff";
  g.fillRect(0, 0, ${ANCHO}, ${ALTO});
  g.drawImage(await contorno(t, "#ff0000"), 0, 0);
  g.drawImage(await persona(t), 0, 0);
};`;

const SCRIPT_BLANCO = `
window.seek = (t) => { g.fillStyle = "#ffffff"; g.fillRect(0, 0, ${ANCHO}, ${ALTO}); };`;

// verde si la pagina tiene persona o contorno, azul si no
const SCRIPT_MIRA_RECORTE = `
window.seek = (t) => {
  const hay = typeof window.persona !== "undefined" || typeof window.contorno !== "undefined";
  g.fillStyle = hay ? "#00ff00" : "#0000ff";
  g.fillRect(0, 0, ${ANCHO}, ${ALTO});
};`;

// una pagina que tarda 250 ms por cuadro
const SCRIPT_LENTO = `
window.seek = (t) => new Promise((res) => {
  setTimeout(() => { g.fillStyle = "#ffffff"; g.fillRect(0, 0, ${ANCHO}, ${ALTO}); res(); }, 250);
});`;

function paginaEn(dir, texto) {
  mkdirSync(dir, { recursive: true });
  writeFileSync(join(dir, "index.html"), pagina(texto), "utf8");
  return dir;
}

// --- fixtures -------------------------------------------------------------

// negro con una banda blanca a la izquierda, del ancho pedido
function capaBlanca(destino, anchoBlanco) {
  const r = ffmpeg([
    "-f", "lavfi", "-i", `color=c=black:s=${ANCHO}x${ALTO}:r=${FPS}:d=${DUR}`,
    "-f", "lavfi", "-i", `color=c=white:s=${anchoBlanco}x${ALTO}:r=${FPS}:d=${DUR}`,
    "-filter_complex", "[0:v][1:v]overlay=0:0", "-c:v", "libx264", "-pix_fmt", "yuv420p", destino,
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

// el test 1 y el 8 miran lo mismo: persona, contorno rojo y fondo azul
function miraRecorte(comp, r) {
  assert.equal(r.status, 0, salida(r));
  const b = rgbEn(comp, 0.5);
  const enVideo = rgbEn(video, 0.5);
  const p25 = px(b, Math.round(0.25 * ANCHO), FILA);
  const p55 = px(b, Math.round(0.55 * ANCHO), FILA);
  const p85 = px(b, Math.round(0.85 * ANCHO), FILA);
  assert.ok(cerca(p25, px(enVideo, Math.round(0.25 * ANCHO), FILA), 45), `x 25 % es la persona: ${p25}`);
  assert.ok(!esAzul(p25) && !esRojo(p25), `x 25 % no es azul ni rojo: ${p25}`);
  assert.ok(p55[0] > 200 && p55[1] < 60 && p55[2] < 60, `x 55 % es el contorno rojo: ${p55}`);
  assert.ok(p85[2] > 200 && p85[0] < 60 && p85[1] < 60, `x 85 % es el fondo azul: ${p85}`);
}

before(() => {
  raiz = mkdtempSync(join(tmpdir(), "s129-recorte-"));
  video = join(raiz, "persona.mp4");
  const v = ffmpeg([
    "-f", "lavfi", "-i", `testsrc2=size=${ANCHO}x${ALTO}:rate=${FPS}:duration=${DUR}`,
    "-f", "lavfi", "-i", `sine=frequency=440:duration=${DUR}`,
    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", video,
  ]);
  assert.equal(v.status, 0, `no se pudo crear el video: ${v.stderr}`);

  base = join(raiz, "base");
  mkdirSync(base, { recursive: true });
  capaBlanca(join(base, "alfa.mp4"), ANCHO / 2);              // mitad izquierda
  capaBlanca(join(base, "contorno.mp4"), Math.round(ANCHO * 0.6));  // 60 % izquierdo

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

// --- 1. la persona recortada en la pagina ---------------------------------

test("con --recorte el compuesto muestra la persona, su contorno y el fondo", () => {
  const dir = paginaEn(join(raiz, "graficos-1"), SCRIPT_RECORTE);
  const rec = creaRecorte("rec-1");
  const comp = join(raiz, "comp-1.mp4");
  const r = correRender([dir, "--fondo", video, "--dur", "1", "--fps", String(FPS),
    "--recorte", rec, "--compuesto", comp]);
  miraRecorte(comp, r);
});

// --- 2. cache de los cuadros del recorte ----------------------------------

test("los cuadros del recorte se cachean y recorte.json es parte de la clave", () => {
  const dir = paginaEn(join(raiz, "graficos-2"), SCRIPT_RECORTE);
  const rec = creaRecorte("rec-2");
  const args = (out) => [dir, "--fondo", video, "--dur", "1", "--fps", String(FPS),
    "--recorte", rec, "--compuesto", out];

  const a = correRender(args(join(raiz, "comp-2a.mp4")));
  assert.equal(a.status, 0, salida(a));
  assert.ok(json(join(raiz, "comp-2a.mp4.json")).segundos_fondo > 0,
    "la primera corrida saca los cuadros del recorte");

  const b = correRender(args(join(raiz, "comp-2b.mp4")));
  assert.equal(b.status, 0, salida(b));
  assert.equal(json(join(raiz, "comp-2b.mp4.json")).segundos_fondo, 0,
    "la segunda corrida no los vuelve a sacar");

  const j = json(join(rec, "recorte.json"));
  j.borde = 20;
  writeFileSync(join(rec, "recorte.json"), JSON.stringify(j, null, 2), "utf8");
  const c = correRender(args(join(raiz, "comp-2c.mp4")));
  assert.equal(c.status, 0, salida(c));
  assert.ok(json(join(raiz, "comp-2c.mp4.json")).segundos_fondo > 0,
    "con otro recorte.json los cuadros se vuelven a sacar");
});

// --- 3. recorte de otro video ---------------------------------------------

test("un recorte de otro video falla con codigo 2 y su mensaje", () => {
  const rec = creaRecorte("rec-3", (j) => { j.video.tamano += 1; return j; });
  const r = correRender([paginaEn(join(raiz, "graficos-3"), SCRIPT_RECORTE),
    "--fondo", video, "--dur", "0.5", "--fps", String(FPS),
    "--recorte", rec, "--compuesto", join(raiz, "comp-3.mp4")]);
  assert.equal(r.status, 2, salida(r));
  reconocida(salida(r));
  assert.match(salida(r), /el recorte no es de este video/);
});

test("un recorte de otro tamano falla con codigo 2", () => {
  const rec = creaRecorte("rec-3b", (j) => { j.ancho = 320; j.alto = 240; return j; });
  const r = correRender([paginaEn(join(raiz, "graficos-3b"), SCRIPT_RECORTE),
    "--fondo", video, "--dur", "0.5", "--fps", String(FPS),
    "--recorte", rec, "--compuesto", join(raiz, "comp-3b.mp4")]);
  assert.equal(r.status, 2, salida(r));
  reconocida(salida(r));
});

// --- 4. recorte mal pedido o incompleto -----------------------------------

test("--recorte sin --fondo y un recorte incompleto fallan con codigo 2", () => {
  const r1 = correRender([paginaEn(join(raiz, "graficos-4a"), SCRIPT_RECORTE),
    "--dur", "0.5", "--fps", String(FPS), "--recorte", creaRecorte("rec-4a")]);
  assert.equal(r1.status, 2, salida(r1));
  reconocida(salida(r1));

  const rec = creaRecorte("rec-4b");
  rmSync(join(rec, "contorno.mp4"));
  const r2 = correRender([paginaEn(join(raiz, "graficos-4b"), SCRIPT_RECORTE),
    "--fondo", video, "--dur", "0.5", "--fps", String(FPS),
    "--recorte", rec, "--compuesto", join(raiz, "comp-4.mp4")]);
  assert.equal(r2.status, 2, salida(r2));
  reconocida(salida(r2));
});

// --- 5. sin --recorte la pagina no tiene persona ni contorno ---------------

test("sin --recorte la pagina no ve persona ni contorno", () => {
  const dir = paginaEn(join(raiz, "graficos-5"), SCRIPT_MIRA_RECORTE);
  const comp = join(raiz, "comp-5.mp4");
  const r = correRender([dir, "--fondo", video, "--dur", "0.5", "--fps", String(FPS), "--compuesto", comp]);
  assert.equal(r.status, 0, salida(r));
  const p = px(rgbEn(comp, 0.2), Math.round(ANCHO / 2), FILA);
  assert.ok(esAzul(p), `la pagina debe salir azul: ${p}`);
});

// --- 6. fundido final ------------------------------------------------------

test("--fundido 0.5 deja negro el ultimo cuadro y lo anota en el json", () => {
  const dir = paginaEn(join(raiz, "graficos-6"), SCRIPT_BLANCO);
  const comp = join(raiz, "comp-6.mp4");
  const r = correRender([dir, "--fondo", video, "--dur", String(DUR), "--fps", String(FPS),
    "--fundido", "0.5", "--compuesto", comp]);
  assert.equal(r.status, 0, salida(r));

  const f = rgbTodos(comp);
  const ult = mediaRgb(f.ultimo);
  assert.ok(ult < 8, `el ultimo cuadro debe ser negro: media RGB ${ult.toFixed(1)}`);
  const c12 = mediaRgb(rgbEn(comp, 1.2));
  assert.ok(c12 > 230, `el cuadro de 1,2 s sigue blanco: media RGB ${c12.toFixed(1)}`);
  assert.equal(json(comp + ".json").fundido_s, 0.5, "el json del compuesto dice fundido_s");

  const r2 = correRender([dir, "--fondo", video, "--dur", String(DUR), "--fps", String(FPS),
    "--fundido", "3", "--compuesto", join(raiz, "comp-6b.mp4")]);
  assert.equal(r2.status, 2, salida(r2));
  reconocida(salida(r2));

  const r3 = correRender([dir, "--fondo", video, "--dur", String(DUR), "--fps", String(FPS),
    "--fundido", "0", "--compuesto", join(raiz, "comp-6c.mp4")]);
  assert.equal(r3.status, 2, salida(r3));
  reconocida(salida(r3));
});

test("sin --fundido el json dice fundido_s 0 y el ultimo cuadro sigue blanco", () => {
  const dir = paginaEn(join(raiz, "graficos-6d"), SCRIPT_BLANCO);
  const comp = join(raiz, "comp-6d.mp4");
  const r = correRender([dir, "--fondo", video, "--dur", "1", "--fps", String(FPS), "--compuesto", comp]);
  assert.equal(r.status, 0, salida(r));
  assert.equal(json(comp + ".json").fundido_s, 0);
  assert.ok(mediaRgb(rgbTodos(comp).ultimo) > 230, "sin --fundido el ultimo cuadro no se toca");
});

// --- 7. aviso de lentitud --------------------------------------------------

test("una pagina de 250 ms por cuadro avisa una sola vez", () => {
  const lento = paginaEn(join(raiz, "graficos-7"), SCRIPT_LENTO);
  const r = correRender([lento, "--fondo", video, "--dur", "1.1", "--fps", String(FPS),
    "--compuesto", join(raiz, "comp-7.mp4")]);
  assert.equal(r.status, 0, salida(r));
  const avisos = r.stdout.match(/AVISO:/g) || [];
  assert.equal(avisos.length, 1, `tiene que haber un solo AVISO:\n${r.stdout}`);
  assert.match(r.stdout, /tope 200/);
  assert.match(r.stdout, /persona\(t\) y contorno\(t\)/);

  const rapido = paginaEn(join(raiz, "graficos-7b"), SCRIPT_BLANCO);
  const r2 = correRender([rapido, "--fondo", video, "--dur", "1", "--fps", String(FPS),
    "--compuesto", join(raiz, "comp-7b.mp4")]);
  assert.equal(r2.status, 0, salida(r2));
  assert.ok(!/AVISO:/.test(r2.stdout), `la pagina rapida no avisa:\n${r2.stdout}`);
});

// --- 8. rutas con espacio, tilde y ñ --------------------------------------

test("una carpeta y un recorte con espacio, tilde y ñ funcionan igual", () => {
  const dir = paginaEn(join(raiz, "graficos con tilde ñ"), SCRIPT_RECORTE);
  const rec = creaRecorte("rec con tilde ñ");
  const comp = join(raiz, "comp con tilde ñ.mp4");
  const r = correRender([dir, "--fondo", video, "--dur", "1", "--fps", String(FPS),
    "--recorte", rec, "--compuesto", comp]);
  miraRecorte(comp, r);
});

// --- 9. la fecha del recorte va en milisegundos (S-133) -------------------

test("una fecha a menos de 1 ms se acepta y una de 5 ms falla", () => {
  const dir = paginaEn(join(raiz, "graficos-9"), SCRIPT_RECORTE);

  const fino = creaRecorte("rec-9a", (j) => { j.video.fecha += 0.0005; return j; });
  const a = correRender([dir, "--fondo", video, "--dur", "0.5", "--fps", String(FPS),
    "--recorte", fino, "--compuesto", join(raiz, "comp-9a.mp4")]);
  assert.equal(a.status, 0, salida(a));

  const grueso = creaRecorte("rec-9b", (j) => { j.video.fecha += 5; return j; });
  const b = correRender([dir, "--fondo", video, "--dur", "0.5", "--fps", String(FPS),
    "--recorte", grueso, "--compuesto", join(raiz, "comp-9b.mp4")]);
  assert.equal(b.status, 2, salida(b));
  reconocida(salida(b));
  assert.match(salida(b), /el recorte no es de este video/);
});
