// S-105 — capa transparente de graficos, cuadros sueltos y hoja.
// Fixtures sinteticos generados al vuelo (nunca material real).
import { test, before, after } from "node:test";
import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import { mkdtempSync, mkdirSync, writeFileSync, readFileSync, rmSync, existsSync } from "node:fs";
import { join, dirname, resolve } from "node:path";
import { tmpdir } from "node:os";
import { fileURLToPath } from "node:url";

const AQUI = dirname(fileURLToPath(import.meta.url));
const RENDER = resolve(AQUI, "..", "render.mjs");
const HYPERFRAMES = resolve(AQUI, "..", "..", "hyperframes");

const ANCHO = 360;
const ALTO = 640;
const DUR_VIDEO = 2;
const FPS = 30;

let raiz;          // carpeta temporal de toda la corrida
let dirOk;         // fixture con window.seek
let video;         // 2 s 360x640 con audio
let videoMudo;     // 2 s 360x640 sin audio
let chrome = null; // ruta del Chrome sin pantalla

// --- utilidades -----------------------------------------------------------

function corre(args) {
  return spawnSync(process.execPath, [RENDER, ...args], { encoding: "utf8" });
}

function correRender(args) {
  const conChrome = chrome ? ["--chrome", chrome] : [];
  return corre([...args, ...conChrome]);
}

function ffmpeg(args, opts = {}) {
  return spawnSync("ffmpeg", ["-hide_banner", "-loglevel", "error", "-y", ...args], {
    encoding: opts.encoding ?? null,
    maxBuffer: 1 << 28,
  });
}

function ffprobeJson(file, entries) {
  const r = spawnSync(
    "ffprobe",
    ["-hide_banner", "-v", "error", "-of", "json", "-show_entries", entries, file],
    { encoding: "utf8" },
  );
  if (r.status !== 0) return null;
  return JSON.parse(r.stdout);
}

function pistaVideo(file) {
  const r = spawnSync(
    "ffprobe",
    ["-hide_banner", "-v", "error", "-of", "json", "-select_streams", "v:0",
     "-show_entries", "stream=codec_name,pix_fmt,width,height,nb_read_frames",
     "-count_frames", file],
    { encoding: "utf8" },
  );
  if (r.status !== 0) return null;
  return JSON.parse(r.stdout).streams[0] ?? null;
}

function duracion(file) {
  const j = ffprobeJson(file, "format=duration");
  return j ? Number(j.format.duration) : NaN;
}

function tieneAudio(file) {
  const j = ffprobeJson(file, "stream=codec_type");
  return !!j && j.streams.some((s) => s.codec_type === "audio");
}

// pixeles RGBA de un archivo (png o video en t) leidos con ffmpeg
function rgba(file, { t = null } = {}) {
  const pre = t === null ? [] : ["-ss", String(t)];
  const r = spawnSync(
    "ffmpeg",
    ["-hide_banner", "-loglevel", "error", ...pre, "-i", file, "-frames:v", "1",
     "-f", "rawvideo", "-pix_fmt", "rgba", "-"],
    { maxBuffer: 1 << 28 },
  );
  assert.equal(r.status, 0, `no se pudo leer ${file}: ${r.stderr}`);
  assert.equal(r.stdout.length, ANCHO * ALTO * 4, `tamano inesperado de ${file}`);
  return r.stdout;
}

function px(buf, x, y) {
  const i = (y * ANCHO + x) * 4;
  return [buf[i], buf[i + 1], buf[i + 2], buf[i + 3]];
}

function esRojo(p, tol = 25) {
  return Math.abs(p[0] - 255) <= tol && p[1] <= tol && p[2] <= tol;
}

function cerca(a, b, tol) {
  return a.every((v, i) => Math.abs(v - b[i]) <= tol);
}

// --- fixtures -------------------------------------------------------------

const HTML_BASE = `<meta charset="utf-8"><body style="margin:0"><canvas id="c" width="${ANCHO}" height="${ALTO}"></canvas>`;
const SCRIPT_OK = `<script>
const g = document.getElementById("c").getContext("2d");
window.seek = (t) => {
  g.clearRect(0, 0, ${ANCHO}, ${ALTO});
  g.fillStyle = "#ff0000";
  g.fillRect(Math.round(100 * t), 200, 60, 60);
};
</script>`;
const SCRIPT_SIN_SEEK = `<script>const g = document.getElementById("c").getContext("2d");</script>`;
const SCRIPT_LANZA = `<script>
const g = document.getElementById("c").getContext("2d");
window.seek = (t) => {
  if (t > 0.5) throw new Error("explota");
  g.clearRect(0, 0, ${ANCHO}, ${ALTO});
  g.fillStyle = "#ff0000";
  g.fillRect(Math.round(100 * t), 200, 60, 60);
};
</script>`;

function escribePagina(dir, script) {
  mkdirSync(dir, { recursive: true });
  writeFileSync(join(dir, "index.html"), HTML_BASE + script, "utf8");
}

function videoSintetico(destino, conAudio) {
  const fuente = [
    "-f", "lavfi", "-i", `testsrc2=size=${ANCHO}x${ALTO}:rate=${FPS}:duration=${DUR_VIDEO}`,
  ];
  if (conAudio) fuente.push("-f", "lavfi", "-i", `sine=frequency=440:duration=${DUR_VIDEO}`);
  fuente.push("-c:v", "libx264", "-pix_fmt", "yuv420p");
  if (conAudio) fuente.push("-c:a", "aac", "-shortest");
  fuente.push(destino);
  const r = ffmpeg(fuente);
  assert.equal(r.status, 0, `no se pudo crear el video: ${r.stderr}`);
}

before(() => {
  raiz = mkdtempSync(join(tmpdir(), "s105-render-"));
  dirOk = join(raiz, "graficos");
  escribePagina(dirOk, SCRIPT_OK);
  escribePagina(join(raiz, "sin-seek"), SCRIPT_SIN_SEEK);
  // sin el canvas: escribePagina siempre mete #c, asi que esta pagina va aparte
  mkdirSync(join(raiz, "sin-canvas"), { recursive: true });
  writeFileSync(join(raiz, "sin-canvas", "index.html"),
    `<meta charset="utf-8"><body><script>window.seek = () => {};</script>`, "utf8");
  escribePagina(join(raiz, "lanza"), SCRIPT_LANZA);

  video = join(raiz, "video.mp4");
  videoMudo = join(raiz, "video-mudo.mp4");
  videoSintetico(video, true);
  videoSintetico(videoMudo, false);

  const r = spawnSync("npx hyperframes browser path", {
    cwd: HYPERFRAMES,
    encoding: "utf8",
    shell: true,
  });
  if (r.status === 0) {
    const lineas = (r.stdout || "").trim().split(/\r?\n/);
    chrome = lineas[lineas.length - 1].trim();
  }
});

after(() => {
  if (raiz) rmSync(raiz, { recursive: true, force: true });
});

// --- 1. capa --------------------------------------------------------------

test("la capa de 1 s a 30 fps es qtrle argb con 30 cuadros y su json", () => {
  const salida = join(raiz, "capa.mov");
  const r = correRender([dirOk, "--dur", "1", "--fps", String(FPS), "--salida", salida]);
  assert.equal(r.status, 0, r.stderr || r.stdout);

  const p = pistaVideo(salida);
  assert.equal(p.codec_name, "qtrle");
  assert.equal(p.pix_fmt, "argb");
  assert.equal(p.width, ANCHO);
  assert.equal(p.height, ALTO);

  assert.equal(Number(p.nb_read_frames), 30);

  assert.ok(existsSync(salida + ".json"), "falta el json de la capa");
  const meta = JSON.parse(readFileSync(salida + ".json", "utf8"));
  for (const k of ["cuadros", "fps", "dur", "ancho", "alto", "ms_por_cuadro", "segundos"]) {
    assert.ok(k in meta, `falta ${k} en el json de la capa`);
  }
  assert.equal(meta.cuadros, 30);
  assert.equal(meta.fps, 30);
  assert.equal(meta.ancho, ANCHO);
  assert.equal(meta.alto, ALTO);

  assert.match(r.stdout, /^OK capa /m);
});

test("sin --chrome tambien resuelve el Chrome solo", () => {
  const salida = join(raiz, "capa-sin-chrome.mov");
  const r = corre([dirOk, "--dur", "0.2", "--salida", salida]);
  assert.equal(r.status, 0, r.stderr || r.stdout);
  assert.ok(existsSync(salida));
});

// --- 2. transparencia -----------------------------------------------------

test("un cuadro de la capa conserva alfa 0 fuera del cuadrado y 255 dentro", () => {
  const salida = join(raiz, "capa-alfa.mov");
  const png = join(raiz, "cuadro0.png");
  const r = correRender([dirOk, "--dur", "1", "--fps", String(FPS), "--salida", salida]);
  assert.equal(r.status, 0, r.stderr || r.stdout);

  const x = ffmpeg(["-i", salida, "-frames:v", "1", png]);
  assert.equal(x.status, 0, x.stderr);

  const b = rgba(png);
  assert.equal(px(b, 350, 630)[3], 0, "la esquina lejos del cuadrado debe ser transparente");
  assert.equal(px(b, 30, 230)[3], 255, "dentro del cuadrado debe ser opaco");
});

// --- 3. candidato ---------------------------------------------------------

test("el candidato dura lo del video, con audio, y el video se ve por debajo", () => {
  const salida = join(raiz, "cand-capa.mov");
  const cand = join(raiz, "cand.mp4");
  const r = correRender([
    dirOk, "--dur", "1", "--fps", String(FPS),
    "--salida", salida, "--sobre", video, "--candidato", cand,
  ]);
  assert.equal(r.status, 0, r.stderr || r.stdout);
  assert.match(r.stdout, /^OK candidato /m);

  const p = pistaVideo(cand);
  assert.equal(Number(p.width), ANCHO);
  assert.equal(Number(p.height), ALTO);
  assert.ok(Math.abs(duracion(cand) - DUR_VIDEO) <= 0.1, `duracion ${duracion(cand)}`);
  assert.ok(tieneAudio(cand), "el candidato debe traer el audio del video");

  const enCand = rgba(cand, { t: 0.5 });
  const enVideo = rgba(video, { t: 0.5 });
  assert.ok(esRojo(px(enCand, 80, 230)), `el cuadrado debe ser rojo: ${px(enCand, 80, 230)}`);
  assert.ok(
    cerca(px(enCand, 350, 630), px(enVideo, 350, 630), 30),
    `la esquina debe ser el video: ${px(enCand, 350, 630)} vs ${px(enVideo, 350, 630)}`,
  );
  assert.ok(!esRojo(px(enCand, 350, 630)), "la esquina no debe ser el cuadrado");
});

// --- 4. cuadros sueltos y hoja -------------------------------------------

test("--cuadros 0,0.5 con --sobre deja dos png y una hoja de dos celdas", () => {
  const hoja = join(raiz, "hoja.png");
  const r = correRender([
    dirOk, "--cuadros", "0,0.5", "--hoja", hoja, "--sobre", video, "--columnas", "2",
  ]);
  assert.equal(r.status, 0, r.stderr || r.stdout);
  assert.match(r.stdout, /^OK hoja /m);

  const c0 = join(dirOk, "cuadros", "t0.00.png");
  const c05 = join(dirOk, "cuadros", "t0.50.png");
  assert.ok(existsSync(c0), "falta el png del segundo 0");
  assert.ok(existsSync(c05), "falta el png del segundo 0.5");

  const b0 = rgba(c0);
  assert.equal(px(b0, 30, 230)[3], 255, "en 0 el cuadrado esta en x=0");
  const b05 = rgba(c05);
  assert.equal(px(b05, 80, 230)[3], 255, "en 0.5 el cuadrado esta en x=50");
  assert.ok(b05[3 * 4 + 3] > 0, "con --sobre el cuadro lleva el video de fondo");

  const h = pistaVideo(hoja);
  assert.ok(h, "la hoja no es una imagen legible");
  assert.ok(Number(h.width) >= 2 * 270, `la hoja debe tener dos celdas de 270: ${h.width}`);
  assert.ok(Number(h.width) < 2 * 270 + 200, `la hoja no debe tener mas de dos celdas: ${h.width}`);
  assert.ok(Number(h.height) >= 270, `la hoja debe tener el alto de una celda: ${h.height}`);
});

// --- 5. errores -----------------------------------------------------------

test("sin window.seek falla con codigo 2 y su mensaje", () => {
  const r = correRender([join(raiz, "sin-seek"), "--dur", "0.2"]);
  assert.equal(r.status, 2, r.stdout + r.stderr);
  assert.match(r.stdout + r.stderr, /index\.html no define window\.seek/);
});

test("sin canvas #c falla con codigo 2", () => {
  const r = correRender([join(raiz, "sin-canvas"), "--dur", "0.2"]);
  assert.equal(r.status, 2, r.stdout + r.stderr);
});

test("seek que lanza falla con codigo 1 y el segundo", () => {
  const r = correRender([join(raiz, "lanza"), "--dur", "1", "--fps", String(FPS)]);
  assert.equal(r.status, 1, r.stdout + r.stderr);
  const salida = r.stdout + r.stderr;
  assert.match(salida, /explota/);
  assert.match(salida, /0\.5[0-9]/);
});

// --- 6. determinismo ------------------------------------------------------

test("dos capas del mismo index.html dan los mismos cuadros", () => {
  const a = join(raiz, "det-a.mov");
  const b = join(raiz, "det-b.mov");
  const ra = correRender([dirOk, "--dur", "1", "--fps", String(FPS), "--salida", a]);
  const rb = correRender([dirOk, "--dur", "1", "--fps", String(FPS), "--salida", b]);
  assert.equal(ra.status, 0, ra.stderr || ra.stdout);
  assert.equal(rb.status, 0, rb.stderr || rb.stdout);

  const md5 = (f) => spawnSync("ffmpeg", ["-hide_banner", "-loglevel", "error", "-i", f, "-f", "framemd5", "-"], { encoding: "utf8" }).stdout;
  assert.equal(md5(a), md5(b));
});

// --- 7. rutas con espacio, tilde y ñ -------------------------------------

test("una carpeta con espacio, tilde y ñ funciona igual", () => {
  const rara = join(raiz, "carpeta con tilde ñ");
  escribePagina(rara, SCRIPT_OK);
  const salida = join(rara, "capa.mov");
  const cand = join(raiz, "cand con ñ.mp4");
  const r = correRender([rara, "--dur", "0.5", "--fps", String(FPS), "--salida", salida, "--sobre", video, "--candidato", cand]);
  assert.equal(r.status, 0, r.stderr || r.stdout);
  assert.ok(existsSync(salida));
  assert.ok(existsSync(cand));
});

// --- 8. video sin audio ---------------------------------------------------

test("candidato sobre un video sin audio sale sin audio y sin fallar", () => {
  const cand = join(raiz, "cand-mudo.mp4");
  const r = correRender([dirOk, "--dur", "0.5", "--sobre", videoMudo, "--candidato", cand]);
  assert.equal(r.status, 0, r.stderr || r.stdout);
  assert.ok(!tieneAudio(cand), "no debe inventar audio");
});

// --- 9. vidrio esmerilado (S-106) -----------------------------------------
// El fixture vive en tests/fixtures/vidrio y se copia a la carpeta temporal:
// asi el render deja sus salidas ahi y no ensucia el repo.

const FIXTURA_VIDRIO = join(AQUI, "fixtures", "vidrio", "index.html");

function copiaFixture(nombre, quitarVidrio) {
  const dir = join(raiz, nombre);
  let html = readFileSync(FIXTURA_VIDRIO, "utf8");
  if (quitarVidrio) html = html.replace(/<canvas id="vidrio"[^>]*><\/canvas>\r?\n/, "");
  mkdirSync(dir, { recursive: true });
  writeFileSync(join(dir, "index.html"), html, "utf8");
  return dir;
}

function vidrioMov(salida) {
  return salida.replace(/\.[^.\\/]+$/, "") + "-vidrio.mov";
}

function varParche(buf, x, y, n) {
  const v = [];
  for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) {
    const k = ((y + j) * ANCHO + x + i) * 4;
    v.push((buf[k] + buf[k + 1] + buf[k + 2]) / 3);
  }
  const m = v.reduce((s, c) => s + c, 0) / v.length;
  return v.reduce((s, c) => s + (c - m) ** 2, 0) / v.length;
}

function difMedia(a, b, x, y, n) {
  let s = 0;
  for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) {
    const k = ((y + j) * ANCHO + x + i) * 4;
    s += (Math.abs(a[k] - b[k]) + Math.abs(a[k + 1] - b[k + 1]) + Math.abs(a[k + 2] - b[k + 2])) / 3;
  }
  return s / (n * n);
}

test("con #vidrio salen la capa, el -vidrio.mov y vidrio:true en el json", () => {
  const dir = copiaFixture("vidrio", false);
  const salida = join(raiz, "g-capa.mov");
  const r = correRender([dir, "--dur", "1", "--fps", String(FPS), "--salida", salida]);
  assert.equal(r.status, 0, r.stderr || r.stdout);
  assert.match(r.stdout, /^OK capa /m);
  assert.match(r.stdout, /con vidrio/);

  const p = pistaVideo(salida);
  assert.equal(p.codec_name, "qtrle");
  assert.equal(p.pix_fmt, "argb");

  const vm = vidrioMov(salida);
  assert.ok(existsSync(vm), `falta ${vm}`);
  const v = pistaVideo(vm);
  assert.ok(v, "el -vidrio.mov no es un video legible");
  assert.equal(v.codec_name, "qtrle");
  assert.equal(v.pix_fmt, "argb");
  assert.equal(Number(v.width), ANCHO);
  assert.equal(Number(v.height), ALTO);
  assert.equal(Number(v.nb_read_frames), 30);

  const meta = JSON.parse(readFileSync(salida + ".json", "utf8"));
  assert.equal(meta.vidrio, true, "el json de la capa debe decir vidrio:true");
});

test("sin #vidrio no hay -vidrio.mov y el json dice vidrio:false", () => {
  const dir = copiaFixture("sin-vidrio", true);
  const salida = join(raiz, "g-capa-sin.mov");
  const r = correRender([dir, "--dur", "0.5", "--fps", String(FPS), "--salida", salida]);
  assert.equal(r.status, 0, r.stderr || r.stdout);
  assert.ok(!existsSync(vidrioMov(salida)), "no debe haber -vidrio.mov sin #vidrio");
  const meta = JSON.parse(readFileSync(salida + ".json", "utf8"));
  assert.equal(meta.vidrio, false);
});

test("el candidato con vidrio desenfoca dentro del rectangulo y deja el video fuera", () => {
  const dir = copiaFixture("vidrio", false);
  const salida = join(raiz, "g-cand-capa.mov");
  const cand = join(raiz, "g-cand.mp4");
  const r = correRender([
    dir, "--dur", "1", "--fps", String(FPS),
    "--salida", salida, "--sobre", video, "--candidato", cand,
  ]);
  assert.equal(r.status, 0, r.stderr || r.stdout);

  const enCand = rgba(cand, { t: 0.5 });
  const enVideo = rgba(video, { t: 0.5 });

  const dentro = varParche(enCand, 160, 300, 40);
  const fuera = varParche(enVideo, 160, 300, 40);
  assert.ok(
    dentro < fuera / 2,
    `dentro del rectangulo debe estar desenfocado: var ${dentro.toFixed(1)} vs ${fuera.toFixed(1)}`,
  );

  const dif = difMedia(enCand, enVideo, 300, 580, 40);
  assert.ok(dif < 3, `fuera del rectangulo debe ser el video: diferencia media ${dif.toFixed(2)}`);
});

test("--desenfoque 4 desenfoca menos que el valor por defecto", () => {
  const dir = copiaFixture("vidrio", false);
  const suave = join(raiz, "g-d4.mp4");
  const fuerte = join(raiz, "g-d24.mp4");
  const a = correRender([dir, "--dur", "1", "--fps", String(FPS), "--salida", join(raiz, "g-d4.mov"),
    "--sobre", video, "--candidato", suave, "--desenfoque", "4"]);
  assert.equal(a.status, 0, a.stderr || a.stdout);
  const b = correRender([dir, "--dur", "1", "--fps", String(FPS), "--salida", join(raiz, "g-d24.mov"),
    "--sobre", video, "--candidato", fuerte]);
  assert.equal(b.status, 0, b.stderr || b.stdout);

  const v4 = varParche(rgba(suave, { t: 0.5 }), 160, 300, 40);
  const v24 = varParche(rgba(fuerte, { t: 0.5 }), 160, 300, 40);
  assert.ok(v4 > v24, `con --desenfoque 4 debe quedar mas detalle: ${v4.toFixed(1)} vs ${v24.toFixed(1)}`);
});

test("--cuadros 0.5 --sobre con vidrio deja el desenfoque en el png del cuadro", () => {
  const dir = copiaFixture("vidrio", false);
  const hojaPng = join(raiz, "g-hoja.png");
  const r = correRender([dir, "--cuadros", "0.5", "--hoja", hojaPng, "--sobre", video, "--columnas", "1"]);
  assert.equal(r.status, 0, r.stderr || r.stdout);

  const c = join(dir, "cuadros", "t0.50.png");
  assert.ok(existsSync(c), `falta ${c}`);
  const b = rgba(c);
  const enVideo = rgba(video, { t: 0.5 });
  const dentro = varParche(b, 160, 300, 40);
  const fuera = varParche(enVideo, 160, 300, 40);
  assert.ok(dentro < fuera / 2, `el cuadro de la hoja debe estar desenfocado: ${dentro.toFixed(1)} vs ${fuera.toFixed(1)}`);
});

test("un video de otro tamano que la capa falla con codigo 2 y su mensaje", () => {
  const dir = copiaFixture("vidrio", false);
  const chico = join(raiz, "video-chico.mp4");
  const g = ffmpeg(["-f", "lavfi", "-i", "testsrc2=size=320x240:rate=30:duration=1",
    "-c:v", "libx264", "-pix_fmt", "yuv420p", chico]);
  assert.equal(g.status, 0, g.stderr);

  const r = correRender([
    dir, "--dur", "0.5", "--fps", String(FPS),
    "--sobre", chico, "--candidato", join(raiz, "g-chico.mp4"),
  ]);
  assert.equal(r.status, 2, r.stdout + r.stderr);
  assert.match(r.stdout + r.stderr, /el video y la capa no miden lo mismo/);
});

// --- 10. modo --fondo: la pagina dibuja a la persona (S-107) --------------
// El fixture vive en tests/fixtures/dividida y se copia a la carpeta temporal:
// asi el render deja sus salidas (.fondo, cuadros) ahi y no ensucia el repo.

const FIXTURA_DIVIDIDA = join(AQUI, "fixtures", "dividida", "index.html");

let dirDividida;   // carpeta con #c y window.seek async que usa window.fondo
let videoDiv;      // 2 s 360x640: mitad izquierda roja, derecha verde, con audio

function copiaDividida(nombre) {
  const dir = join(raiz, nombre);
  mkdirSync(dir, { recursive: true });
  writeFileSync(join(dir, "index.html"), readFileSync(FIXTURA_DIVIDIDA, "utf8"), "utf8");
  return dir;
}

function videoDividido(destino, conAudio) {
  const f = [
    "-f", "lavfi", "-i", `color=c=0xff0000:s=${ANCHO}x${ALTO}:r=${FPS}:d=${DUR_VIDEO}`,
    "-f", "lavfi", "-i", `color=c=0x00ff00:s=${ANCHO / 2}x${ALTO}:r=${FPS}:d=${DUR_VIDEO}`,
    "-filter_complex", "[0:v][1:v]overlay=180:0[v]",
  ];
  if (conAudio) f.push("-f", "lavfi", "-i", `sine=frequency=440:duration=${DUR_VIDEO}`);
  f.push("-map", "[v]");
  if (conAudio) f.push("-map", "2:a");
  f.push("-c:v", "libx264", "-pix_fmt", "yuv420p");
  if (conAudio) f.push("-c:a", "aac", "-shortest");
  f.push(destino);
  const r = ffmpeg(f);
  assert.equal(r.status, 0, `no se pudo crear el video dividido: ${r.stderr}`);
}

function raw(file, ancho, alto, t = null) {
  const pre = t === null ? [] : ["-ss", String(t)];
  const r = spawnSync("ffmpeg",
    ["-hide_banner", "-loglevel", "error", ...pre, "-i", file, "-frames:v", "1",
     "-f", "rawvideo", "-pix_fmt", "rgba", "-"],
    { maxBuffer: 1 << 28 });
  assert.equal(r.status, 0, `no se pudo leer ${file}`);
  assert.equal(r.stdout.length, ancho * alto * 4, `tamano inesperado de ${file}`);
  return r.stdout;
}

function pxEn(buf, ancho, x, y) {
  const i = (y * ancho + x) * 4;
  return [buf[i], buf[i + 1], buf[i + 2], buf[i + 3]];
}

function esAzul(p, tol = 40) { return p[2] >= 255 - tol && p[0] <= tol && p[1] <= tol; }
function esVerde(p, tol = 40) { return p[1] >= 255 - tol && p[0] <= tol && p[2] <= tol; }

before(() => {
  dirDividida = copiaDividida("dividida");
  videoDiv = join(raiz, "video-dividido.mp4");
  videoDividido(videoDiv, true);
});

test("--compuesto de 1 s dibuja el canvas entero: azul arriba y la persona abajo", () => {
  const comp = join(raiz, "comp.mp4");
  const r = correRender([dirDividida, "--fondo", videoDiv, "--dur", "1", "--fps", String(FPS), "--compuesto", comp]);
  assert.equal(r.status, 0, r.stderr || r.stdout);

  const p = pistaVideo(comp);
  assert.equal(p.codec_name, "h264");
  assert.equal(p.pix_fmt, "yuv420p");
  assert.equal(Number(p.width), ANCHO);
  assert.equal(Number(p.height), ALTO);
  assert.ok(Math.abs(duracion(comp) - 1) <= 0.1, `duracion ${duracion(comp)}`);
  assert.ok(tieneAudio(comp), "el compuesto debe traer el audio del video");

  const b = raw(comp, ANCHO, ALTO, 0.5);
  assert.ok(esAzul(pxEn(b, ANCHO, 180, 160)), `arriba azul: ${pxEn(b, ANCHO, 180, 160)}`);
  assert.ok(esRojo(pxEn(b, ANCHO, 90, 480)), `abajo izquierda roja: ${pxEn(b, ANCHO, 90, 480)}`);
  assert.ok(esVerde(pxEn(b, ANCHO, 270, 480)), `abajo derecha verde: ${pxEn(b, ANCHO, 270, 480)}`);

  const meta = JSON.parse(readFileSync(comp + ".json", "utf8"));
  for (const k of ["cuadros", "fps", "dur", "ms_por_cuadro", "segundos", "segundos_fondo"]) {
    assert.ok(k in meta, `falta ${k} en el json del compuesto`);
  }
  assert.equal(meta.cuadros, 30);
  assert.equal(meta.fps, 30);
  assert.ok(meta.segundos_fondo > 0, `la primera corrida saca los cuadros: ${meta.segundos_fondo}`);
});

test("los cuadros de la persona se cachean: la segunda corrida no los vuelve a sacar", () => {
  const comp1 = join(raiz, "comp-cache1.mp4");
  const comp2 = join(raiz, "comp-cache2.mp4");
  const args = (out) => [dirDividida, "--fondo", videoDiv, "--dur", "1", "--fps", String(FPS), "--compuesto", out];
  const r1 = correRender(args(comp1));
  assert.equal(r1.status, 0, r1.stderr || r1.stdout);
  const r2 = correRender(args(comp2));
  assert.equal(r2.status, 0, r2.stderr || r2.stdout);

  const m2 = JSON.parse(readFileSync(comp2 + ".json", "utf8"));
  assert.equal(m2.segundos_fondo, 0, `la segunda corrida no saca cuadros: ${m2.segundos_fondo}`);

  const md5 = (f) => spawnSync("ffmpeg", ["-hide_banner", "-loglevel", "error", "-i", f, "-f", "framemd5", "-"], { encoding: "utf8" }).stdout;
  assert.equal(md5(comp1), md5(comp2), "el mismo video cacheado da los mismos cuadros");
});

test("window.fondo con t mas alla del video devuelve el ultimo cuadro sin error", () => {
  const comp = join(raiz, "comp-lejos.mp4");
  const r = correRender([dirDividida, "--fondo", videoDiv, "--dur", "2.5", "--fps", String(FPS), "--compuesto", comp]);
  assert.equal(r.status, 0, r.stderr || r.stdout);

  const b = raw(comp, ANCHO, ALTO, 2.4);
  assert.ok(esAzul(pxEn(b, ANCHO, 180, 160)), `arriba azul: ${pxEn(b, ANCHO, 180, 160)}`);
  assert.ok(esRojo(pxEn(b, ANCHO, 90, 480)), `abajo izquierda roja: ${pxEn(b, ANCHO, 90, 480)}`);
  assert.ok(esVerde(pxEn(b, ANCHO, 270, 480)), `abajo derecha verde: ${pxEn(b, ANCHO, 270, 480)}`);
});

test("--cuadros con --fondo deja el png suelto y la hoja con la mitad azul", () => {
  const hoja = join(raiz, "hoja-fondo.png");
  const r = correRender([dirDividida, "--fondo", videoDiv, "--cuadros", "0.5", "--hoja", hoja, "--columnas", "1"]);
  assert.equal(r.status, 0, r.stderr || r.stdout);
  assert.ok(existsSync(hoja), "falta la hoja");

  const h = pistaVideo(hoja);
  assert.ok(h, "la hoja no es una imagen legible");
  const hb = raw(hoja, Number(h.width), Number(h.height));
  const x = Math.round(Number(h.width) / 2);
  assert.ok(esAzul(pxEn(hb, Number(h.width), x, 40)), `la celda debe empezar azul: ${pxEn(hb, Number(h.width), x, 40)}`);
});

test("--sobre con --fondo y --fondo solo fallan con codigo 2", () => {
  const r1 = correRender([dirDividida, "--fondo", videoDiv, "--dur", "0.5", "--fps", String(FPS),
    "--sobre", videoDiv, "--compuesto", join(raiz, "comp-juntos.mp4")]);
  assert.equal(r1.status, 2, r1.stdout + r1.stderr);
  assert.match(r1.stdout + r1.stderr, /--sobre y --fondo no van juntos/);

  const r2 = correRender([dirDividida, "--fondo", videoDiv]);
  assert.equal(r2.status, 2, r2.stdout + r2.stderr);
});

test("--fondo sobre un video sin audio sale sin audio y sin fallar", () => {
  const comp = join(raiz, "comp-mudo.mp4");
  const r = correRender([dirDividida, "--fondo", videoMudo, "--dur", "0.5", "--fps", String(FPS), "--compuesto", comp]);
  assert.equal(r.status, 0, r.stderr || r.stdout);
  assert.ok(!tieneAudio(comp), "no debe inventar audio");
});

test("una carpeta y un video con espacio, tilde y ñ funcionan en modo --fondo", () => {
  const rara = copiaDividida("fondo con tilde ñ");
  const vid = join(raiz, "video con ñ.mp4");
  videoDividido(vid, true);
  const comp = join(raiz, "comp con ñ.mp4");
  const r = correRender([rara, "--fondo", vid, "--dur", "0.5", "--fps", String(FPS), "--compuesto", comp]);
  assert.equal(r.status, 0, r.stderr || r.stdout);
  assert.ok(existsSync(comp), "falta el compuesto");
});
