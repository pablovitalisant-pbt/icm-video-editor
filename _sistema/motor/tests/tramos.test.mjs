// S-136 — render por tramos: solo los cuadros que cambiaron, pegados sobre el
// candidato anterior. Fixtures sinteticos al vuelo (nunca material real).
import { test, before, after } from "node:test";
import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import { mkdtempSync, mkdirSync, writeFileSync, readFileSync, copyFileSync, rmSync } from "node:fs";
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
const CUADROS = DUR * FPS;

let raiz;      // carpeta temporal de toda la corrida
let graf;      // carpeta de graficos (empieza con la pagina A, sigue con la B)
let video;     // 2 s 360x640 con audio
let videoRaro; // el mismo, con espacio y ñ en la ruta
let anterior;  // compuesto completo con la pagina A
let chrome = null;

// --- utilidades -----------------------------------------------------------

function corre(args) {
  const conChrome = chrome ? ["--chrome", chrome] : [];
  return spawnSync(process.execPath, [RENDER, ...args, ...conChrome], { encoding: "utf8" });
}

function ffmpeg(args) {
  return spawnSync("ffmpeg", ["-hide_banner", "-loglevel", "error", "-y", ...args], { maxBuffer: 1 << 28 });
}

function pistaVideo(file) {
  const r = spawnSync("ffprobe", ["-hide_banner", "-v", "error", "-of", "json", "-select_streams", "v:0",
    "-show_entries", "stream=codec_name,width,height,nb_read_frames", "-count_frames", file], { encoding: "utf8" });
  if (r.status !== 0) return null;
  return JSON.parse(r.stdout).streams[0] ?? null;
}

function duracion(file) {
  const r = spawnSync("ffprobe", ["-hide_banner", "-v", "error", "-of", "json",
    "-show_entries", "format=duration", file], { encoding: "utf8" });
  return r.status === 0 ? Number(JSON.parse(r.stdout).format.duration) : NaN;
}

function tieneAudio(file) {
  const r = spawnSync("ffprobe", ["-hide_banner", "-v", "error", "-of", "json",
    "-select_streams", "a", "-show_entries", "stream=codec_type", file], { encoding: "utf8" });
  return r.status === 0 && JSON.parse(r.stdout).streams.length > 0;
}

// el cuadro n exacto, en RGBA
function cuadro(file, n) {
  const r = spawnSync("ffmpeg", ["-hide_banner", "-loglevel", "error", "-i", file,
    "-vf", `select=eq(n\\,${n})`, "-vsync", "0", "-frames:v", "1",
    "-f", "rawvideo", "-pix_fmt", "rgba", "-"], { maxBuffer: 1 << 28 });
  assert.equal(r.status, 0, `no se pudo leer el cuadro ${n} de ${file}: ${r.stderr}`);
  assert.equal(r.stdout.length, ANCHO * ALTO * 4, `el cuadro ${n} de ${file} no mide ${ANCHO}x${ALTO}`);
  return r.stdout;
}

function mediaRGB(buf) {
  let r = 0, g = 0, b = 0;
  for (let i = 0; i < buf.length; i += 4) { r += buf[i]; g += buf[i + 1]; b += buf[i + 2]; }
  const n = buf.length / 4;
  return [r / n, g / n, b / n];
}

function difMedia(a, b) {
  let s = 0;
  for (let i = 0; i < a.length; i += 4) {
    s += (Math.abs(a[i] - b[i]) + Math.abs(a[i + 1] - b[i + 1]) + Math.abs(a[i + 2] - b[i + 2])) / 3;
  }
  return s / (a.length / 4);
}

const esRojo = (p, tol = 40) => p[0] >= 255 - tol && p[1] <= tol && p[2] <= tol;
const esAzul = (p, tol = 40) => p[2] >= 255 - tol && p[0] <= tol && p[1] <= tol;
const esVerde = (p, tol = 40) => p[1] >= 255 - tol && p[0] <= tol && p[2] <= tol;

function json(salida) {
  return JSON.parse(readFileSync(salida + ".json", "utf8"));
}

// tramos (los juntados): [[a, b], ...] o [{"desde_s", "hasta_s"}, ...]
function paresDeTramos(t) {
  return (t ?? []).map((x) => (Array.isArray(x) ? [Number(x[0]), Number(x[1])] : [Number(x.desde_s), Number(x.hasta_s)]));
}

// --- fixtures -------------------------------------------------------------

const CABEZA = `<meta charset="utf-8"><body style="margin:0"><canvas id="c" width="${ANCHO}" height="${ALTO}"></canvas><script>
const g = document.getElementById("c").getContext("2d");
`;
const PAGINA_A = CABEZA + `window.seek = () => { g.fillStyle = "#0000ff"; g.fillRect(0, 0, ${ANCHO}, ${ALTO}); };
</script>`;
const PAGINA_B = CABEZA + `window.seek = (t) => {
  g.fillStyle = (t >= 0.5 && t < 1.0) ? "#ff0000" : "#0000ff";
  g.fillRect(0, 0, ${ANCHO}, ${ALTO});
};
</script>`;
// S-138: rojo en el tramo pedido y verde fuera de el (el cambio que la
// verificacion tiene que ver).
const PAGINA_C = CABEZA + `window.seek = (t) => {
  g.fillStyle = (t >= 0.5 && t < 1.0) ? "#ff0000" : (t >= 1.5 ? "#00ff00" : "#0000ff");
  g.fillRect(0, 0, ${ANCHO}, ${ALTO});
};
</script>`;
// S-138: como B, mas un cambio de 0,1 s (1,32-1,42) entre dos muestras de 0,25 s.
const PAGINA_D = CABEZA + `window.seek = (t) => {
  g.fillStyle = (t >= 0.5 && t < 1.0) ? "#ff0000" : ((t >= 1.32 && t < 1.42) ? "#00ff00" : "#0000ff");
  g.fillRect(0, 0, ${ANCHO}, ${ALTO});
};
</script>`;

function escribePagina(dir, html) {
  mkdirSync(dir, { recursive: true });
  writeFileSync(join(dir, "index.html"), html, "utf8");
}

function videoSintetico(destino, dur) {
  const r = ffmpeg(["-f", "lavfi", "-i", `color=c=0x123456:s=${ANCHO}x${ALTO}:r=${FPS}:d=${dur}`,
    "-f", "lavfi", "-i", `sine=frequency=440:duration=${dur}`,
    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", destino]);
  assert.equal(r.status, 0, `no se pudo crear ${destino}: ${r.stderr}`);
}

function videoDeOtroTamano(destino, dur) {
  const r = ffmpeg(["-f", "lavfi", "-i", `color=c=0x123456:s=320x240:r=${FPS}:d=${dur}`,
    "-c:v", "libx264", "-pix_fmt", "yuv420p", destino]);
  assert.equal(r.status, 0, `no se pudo crear ${destino}: ${r.stderr}`);
}

before(() => {
  const r0 = spawnSync("npx hyperframes browser path", { cwd: HYPERFRAMES, encoding: "utf8", shell: true });
  if (r0.status === 0) {
    const lineas = (r0.stdout || "").trim().split(/\r?\n/);
    chrome = lineas[lineas.length - 1].trim();
  }

  raiz = mkdtempSync(join(tmpdir(), "s136-tramos-"));
  graf = join(raiz, "graficos");
  escribePagina(graf, PAGINA_A);
  video = join(raiz, "video.mp4");
  videoRaro = join(raiz, "video con tilde ñ.mp4");
  videoSintetico(video, DUR);
  videoSintetico(videoRaro, DUR);

  anterior = join(raiz, "anterior.mp4");
  const r = corre([graf, "--fondo", video, "--dur", String(DUR), "--fps", String(FPS), "--compuesto", anterior]);
  assert.equal(r.status, 0, r.stderr || r.stdout);
  assert.equal(Number(pistaVideo(anterior).nb_read_frames), CUADROS, "el anterior debe tener 60 cuadros");

  // la pagina B va en la misma carpeta: el tramo se renderiza con ella y el resto
  // de los cuadros salen del anterior.
  escribePagina(graf, PAGINA_B);
});

after(() => {
  if (raiz) rmSync(raiz, { recursive: true, force: true });
});

// --- 1. el tramo nuevo sobre el anterior ----------------------------------

test("--tramos renderiza solo el tramo y lo pega sobre el anterior", () => {
  const salida = join(raiz, "t1.mp4");
  const r = corre([graf, "--fondo", video, "--dur", String(DUR), "--fps", String(FPS),
    "--compuesto", salida, "--anterior", anterior, "--tramos", "0.5-1.0"]);
  assert.equal(r.status, 0, r.stderr || r.stdout);
  assert.match(r.stdout, /^OK compuesto /m);
  assert.match(r.stdout, /cuadros nuevos/);

  const m = json(salida);
  assert.ok(m.cuadros_renderizados >= 15 && m.cuadros_renderizados <= 17,
    `cuadros_renderizados ${m.cuadros_renderizados}`);
  assert.equal(Number(pistaVideo(salida).nb_read_frames), CUADROS, "la salida debe tener 60 cuadros");

  assert.ok(esRojo(mediaRGB(cuadro(salida, 20))), `el 20 debe ser rojo: ${mediaRGB(cuadro(salida, 20))}`);
  assert.ok(esRojo(mediaRGB(cuadro(salida, 25))), `el 25 debe ser rojo: ${mediaRGB(cuadro(salida, 25))}`);

  const a5 = cuadro(salida, 5), b5 = cuadro(anterior, 5);
  assert.ok(esAzul(mediaRGB(a5)), `el 5 debe ser azul: ${mediaRGB(a5)}`);
  assert.ok(difMedia(a5, b5) < 2, `el 5 debe ser el del anterior: diferencia ${difMedia(a5, b5).toFixed(2)}`);
  const a45 = cuadro(salida, 45), b45 = cuadro(anterior, 45);
  assert.ok(esAzul(mediaRGB(a45)), `el 45 debe ser azul: ${mediaRGB(a45)}`);
  assert.ok(difMedia(a45, b45) < 2, `el 45 debe ser el del anterior: diferencia ${difMedia(a45, b45).toFixed(2)}`);
});

// --- 2. duracion y audio --------------------------------------------------

test("la salida dura lo mismo que el anterior y trae el audio del fondo", () => {
  const salida = join(raiz, "t2.mp4");
  const r = corre([graf, "--fondo", video, "--dur", String(DUR), "--fps", String(FPS),
    "--compuesto", salida, "--anterior", anterior, "--tramos", "0.5-1.0"]);
  assert.equal(r.status, 0, r.stderr || r.stdout);

  const d = duracion(salida), da = duracion(anterior);
  assert.ok(Math.abs(d - da) <= 1 / FPS + 1e-6, `duracion ${d} contra ${da} del anterior`);
  assert.ok(tieneAudio(salida), "la salida debe traer el audio del fondo");
});

// --- 3. tramos que se juntan ---------------------------------------------

test("--tramos 0.2-0.6,0.5-1.0 se juntan en 0.2-1.0", () => {
  const salida = join(raiz, "t3.mp4");
  const r = corre([graf, "--fondo", video, "--dur", String(DUR), "--fps", String(FPS),
    "--compuesto", salida, "--anterior", anterior, "--tramos", "0.2-0.6,0.5-1.0"]);
  assert.equal(r.status, 0, r.stderr || r.stdout);

  const pares = paresDeTramos(json(salida).tramos);
  assert.equal(pares.length, 1, `tramos: ${JSON.stringify(json(salida).tramos)}`);
  assert.ok(Math.abs(pares[0][0] - 0.2) < 1e-6 && Math.abs(pares[0][1] - 1.0) < 1e-6,
    `tramos: ${JSON.stringify(json(salida).tramos)}`);
});

// --- 4. usos invalidos ----------------------------------------------------

test("--tramos y --anterior mal usados fallan con codigo 2", () => {
  const base = [graf, "--fondo", video, "--dur", String(DUR), "--fps", String(FPS)];
  const casos = [
    ["--tramos sin --anterior", [...base, "--compuesto", join(raiz, "x1.mp4"), "--tramos", "0.5-1.0"]],
    ["--anterior sin --tramos", [...base, "--compuesto", join(raiz, "x2.mp4"), "--anterior", anterior]],
    ["tramo 1.5-3 con --dur 2", [...base, "--compuesto", join(raiz, "x3.mp4"), "--anterior", anterior, "--tramos", "1.5-3"]],
  ];
  for (const [que, args] of casos) {
    const r = corre(args);
    const texto = r.stdout + r.stderr;
    assert.equal(r.status, 2, `${que}: ${texto}`);
    assert.doesNotMatch(texto, /opcion desconocida/, `${que}: la opcion no se reconocio`);
  }

  const corto = join(raiz, "anterior-corto.mp4");
  videoSintetico(corto, 1);
  const rCorto = corre([...base, "--compuesto", join(raiz, "x4.mp4"), "--anterior", corto, "--tramos", "0.5-1.0"]);
  assert.equal(rCorto.status, 2, rCorto.stdout + rCorto.stderr);
  assert.match(rCorto.stdout + rCorto.stderr, /el candidato anterior no es de este video/);

  const chico = join(raiz, "anterior-chico.mp4");
  videoDeOtroTamano(chico, DUR);
  const rChico = corre([...base, "--compuesto", join(raiz, "x5.mp4"), "--anterior", chico, "--tramos", "0.5-1.0"]);
  assert.equal(rChico.status, 2, rChico.stdout + rChico.stderr);
  assert.match(rChico.stdout + rChico.stderr, /el candidato anterior no es de este video/);
});

// --- 5. la salida es el mismo archivo que el anterior --------------------

test("--compuesto y --anterior pueden ser el mismo archivo", () => {
  const mismo = join(raiz, "mismo.mp4");
  copyFileSync(anterior, mismo);
  const r = corre([graf, "--fondo", video, "--dur", String(DUR), "--fps", String(FPS),
    "--compuesto", mismo, "--anterior", mismo, "--tramos", "0.5-1.0"]);
  assert.equal(r.status, 0, r.stderr || r.stdout);

  assert.equal(Number(pistaVideo(mismo).nb_read_frames), CUADROS, "el archivo debe quedar con 60 cuadros");
  assert.ok(esRojo(mediaRGB(cuadro(mismo, 20))), "el tramo nuevo debe estar en el archivo");
  assert.ok(esAzul(mediaRGB(cuadro(mismo, 5))), "el resto debe seguir del anterior");
});

// --- 6. fundido -----------------------------------------------------------

test("--fundido 0.5 apaga el ultimo cuadro tambien con --tramos", () => {
  const salida = join(raiz, "t6.mp4");
  const r = corre([graf, "--fondo", video, "--dur", String(DUR), "--fps", String(FPS),
    "--compuesto", salida, "--anterior", anterior, "--tramos", "0.5-1.0", "--fundido", "0.5"]);
  assert.equal(r.status, 0, r.stderr || r.stdout);

  const m = mediaRGB(cuadro(salida, CUADROS - 1));
  assert.ok(m.every((v) => v < 8), `el ultimo cuadro debe ser negro: ${m}`);
});

// --- 7. rutas con espacio, tilde y ñ -------------------------------------

test("una carpeta y un video con espacio, tilde y ñ funcionan con --tramos", () => {
  const rara = join(raiz, "graficos con tilde ñ");
  escribePagina(rara, PAGINA_B);
  const salida = join(raiz, "tramo con tilde ñ.mp4");
  const r = corre([rara, "--fondo", videoRaro, "--dur", String(DUR), "--fps", String(FPS),
    "--compuesto", salida, "--anterior", anterior, "--tramos", "0.5-1.0"]);
  assert.equal(r.status, 0, r.stderr || r.stdout);

  assert.equal(Number(pistaVideo(salida).nb_read_frames), CUADROS);
  assert.ok(esRojo(mediaRGB(cuadro(salida, 20))), "el tramo nuevo debe estar");
  assert.ok(esAzul(mediaRGB(cuadro(salida, 45))), "el resto debe venir del anterior");
});

// --- 8. S-138: la verificacion de los cuadros de afuera -------------------

test("solo cambio el tramo: la verificacion no dispara el render completo", () => {
  const salida = join(raiz, "v1.mp4");
  const r = corre([graf, "--fondo", video, "--dur", String(DUR), "--fps", String(FPS),
    "--compuesto", salida, "--anterior", anterior, "--tramos", "0.5-1.0"]);
  assert.equal(r.status, 0, r.stderr || r.stdout);
  assert.doesNotMatch(r.stdout, /AVISO: fuera de los tramos/, r.stdout);
  assert.match(r.stdout, /; verificados \d+ cuadros de afuera\s*$/m, r.stdout);

  const v = json(salida).verificacion;
  assert.ok(v, `falta la clave verificacion: ${JSON.stringify(json(salida))}`);
  // el tramo 0.5-1.0 son los cuadros 15 a 30: afuera quedan las muestras 0, 8, 38,
  // 45 y 53, mas los cuadros 14 y 31 (el de justo antes y el de justo despues).
  assert.equal(v.cuadros, 7, `cuadros verificados: ${v.cuadros}`);
  assert.deepEqual(v.distintos, []);
  assert.equal(v.completo, false);
  assert.equal(Number(pistaVideo(salida).nb_read_frames), CUADROS);
});

test("un cambio fuera del tramo pedido termina en render completo", () => {
  const grafC = join(raiz, "graficos C");
  escribePagina(grafC, PAGINA_C);
  const salida = join(raiz, "v2.mp4");
  const r = corre([grafC, "--fondo", video, "--dur", String(DUR), "--fps", String(FPS),
    "--compuesto", salida, "--anterior", anterior, "--tramos", "0.5-1.0"]);
  assert.equal(r.status, 0, r.stderr || r.stdout);
  assert.match(r.stdout, /AVISO: fuera de los tramos cambió t=1\.5\d* s/, r.stdout);

  const v = json(salida).verificacion;
  assert.ok(v, "falta la clave verificacion");
  assert.equal(v.completo, true);
  assert.ok(v.distintos.length >= 2, `distintos: ${JSON.stringify(v.distintos)}`);
  assert.ok(v.distintos.every((t) => t >= 1.4), `distintos: ${JSON.stringify(v.distintos)}`);
  assert.equal(Number(pistaVideo(salida).nb_read_frames), CUADROS, "el render completo deja el video entero");
  assert.ok(esVerde(mediaRGB(cuadro(salida, 51))), `el 1,7 s debe ser verde: ${mediaRGB(cuadro(salida, 51))}`);
});

test("con --fundido la comparacion de la cola no dispara el render completo", () => {
  const salida = join(raiz, "v3.mp4");
  const r = corre([graf, "--fondo", video, "--dur", String(DUR), "--fps", String(FPS),
    "--compuesto", salida, "--anterior", anterior, "--tramos", "0.5-1.0", "--fundido", "0.5"]);
  assert.equal(r.status, 0, r.stderr || r.stdout);
  assert.doesNotMatch(r.stdout, /AVISO: fuera de los tramos/, r.stdout);
  assert.equal(json(salida).verificacion.completo, false);
  const m = mediaRGB(cuadro(salida, CUADROS - 1));
  assert.ok(m.every((v) => v < 8), `el ultimo cuadro debe ser negro: ${m}`);
});

test("un cambio de 0,1 s entre dos muestras: se dice lo que pasa", () => {
  const grafD = join(raiz, "graficos D");
  escribePagina(grafD, PAGINA_D);
  const salida = join(raiz, "v4.mp4");
  const r = corre([grafD, "--fondo", video, "--dur", String(DUR), "--fps", String(FPS),
    "--compuesto", salida, "--anterior", anterior, "--tramos", "0.5-1.0"]);
  assert.equal(r.status, 0, r.stderr || r.stdout);
  assert.equal(Number(pistaVideo(salida).nb_read_frames), CUADROS);

  const v = json(salida).verificacion;
  assert.ok(v, "falta la clave verificacion");
  assert.ok(esRojo(mediaRGB(cuadro(salida, 20))), "el tramo pedido se renderizo");
  // el cambio vive en los cuadros 40 a 42 y las muestras caen en el 38 y el 45: o
  // la verificacion lo ve (render completo, el 40 sale verde) o no lo ve y queda
  // viejo (azul). El test fija que la salida sea coherente con lo que dice el json.
  const p40 = mediaRGB(cuadro(salida, 40));
  if (v.completo) assert.ok(esVerde(p40), `completo y el 40 no es verde: ${p40}`);
  else assert.ok(esAzul(p40), `sin render completo el 40 queda viejo, no ${p40}`);
});
