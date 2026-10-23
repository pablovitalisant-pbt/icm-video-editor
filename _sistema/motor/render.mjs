// S-105 — capa transparente de graficos, cuadros sueltos y hoja sobre la persona.
// S-106 — vidrio esmerilado: canvas #vidrio que desenfoca la persona bajo su mascara.
// S-107 — modo --fondo: el render le da a la pagina los cuadros de la persona y la
// pagina dibuja el cuadro final entero (persona incluida donde quiera).
// S-129 — --recorte (persona y contorno ya recortados), --fundido y aviso de lentitud.
// S-134 — --control: mide la persona tapada por los graficos y su borde cortado.
// S-136 — --anterior y --tramos: el compuesto de solo los tramos que cambiaron.
import { spawn, spawnSync } from "node:child_process";
import { copyFileSync, existsSync, mkdirSync, mkdtempSync, readFileSync, readdirSync, rmSync, statSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";
import { correControl, PASO, TOPE_TAPADA, TOPE_CORTE } from "./control_persona.mjs";

const RAIZ = fileURLToPath(new URL("..", import.meta.url));
const PUPPETEER = new URL("../hyperframes/node_modules/puppeteer-core/lib/puppeteer/puppeteer-core.js", import.meta.url).href;
const CON_VALOR = new Set(["--dur", "--fps", "--salida", "--chrome", "--cuadros", "--hoja", "--sobre", "--columnas", "--candidato", "--desenfoque", "--fondo", "--compuesto", "--recorte", "--fundido", "--control", "--paso", "--tope_tapada", "--tope_corte", "--tramos", "--anterior"]);

const vidrioMov = (salida) => salida.replace(/\.[^.\\/]+$/, "") + "-vidrio.mov";

// La mascara no puede ir en gray: alphaextract lo devuelve asi y maskedmerge, al
// convertir un gray a yuv420p, deja U=V=128 y mezcla el croma al 50% en toda la
// imagen. En gbrp el gris se replica en los tres planos y la mascara manda.
// El video va a gbrp por el mismo motivo. Deja la persona ya mezclada en [mv].
const FILTRO_VIDRIO = (sigma) =>
  `[1:v]alphaextract,format=gbrp[mas];[0:v]format=gbrp,split[base][des];[des]gblur=sigma=${sigma}[blr];` +
  "[base][blr][mas]maskedmerge[m];[m]format=yuv420p[mv]";

class Falla extends Error {
  constructor(mensaje, codigo) { super(mensaje); this.codigo = codigo; }
}

function leerOpciones(argv) {
  const o = { fps: 30, columnas: 6 };
  const sueltos = [];
  for (let i = 0; i < argv.length; i++) {
    const a = argv[i];
    if (!a.startsWith("--")) { sueltos.push(a); continue; }
    if (!CON_VALOR.has(a)) throw new Falla(`opcion desconocida: ${a}`, 2);
    const v = argv[++i];
    if (v === undefined) throw new Falla(`falta el valor de ${a}`, 2);
    o[a.slice(2)] = v;
  }
  if (sueltos.length !== 1) throw new Falla(`falta la carpeta de los graficos (uso: node render.mjs <carpeta> --dur <s> | --cuadros <t,...> --hoja <png>)`, 2);
  o.carpeta = sueltos[0];
  return o;
}

// S-136: los tramos, en segundos y ordenados; los que se tocan o se pisan son uno solo.
function juntaTramos(texto, dur) {
  const crudos = texto.split(",").map((s) => {
    const m = /^(\d*\.?\d+)-(\d*\.?\d+)$/.exec(s.trim());
    const [a, b] = m ? [Number(m[1]), Number(m[2])] : [];
    if (!m || !(a >= 0 && a < b && b <= dur)) throw new Falla(`tramo invalido: ${s} (el video dura ${dur} s)`, 2);
    return [a, b];
  });
  crudos.sort((x, y) => x[0] - y[0]);
  const juntos = [];
  for (const t of crudos) {
    const u = juntos[juntos.length - 1];
    if (u && t[0] <= u[1]) u[1] = Math.max(u[1], t[1]);
    else juntos.push([...t]);
  }
  return juntos;
}

function duracionDe(archivo) {
  const r = spawnSync("ffprobe", ["-hide_banner", "-v", "error", "-show_entries", "format=duration",
    "-of", "csv=p=0", archivo], { encoding: "utf8" });
  const d = Number((r.stdout || "").trim());
  if (!d) throw new Falla(`no se pudo medir ${archivo}`, 2);
  return d;
}

function numero(valor, nombre, minimo) {
  const n = Number(valor);
  if (!Number.isFinite(n) || n < minimo) throw new Falla(`${nombre} invalido: ${valor}`, 2);
  return n;
}

function chromePorDefecto() {
  // en Windows un .cmd no se puede lanzar sin shell (EINVAL)
  const r = spawnSync("npx hyperframes browser path", { cwd: join(RAIZ, "hyperframes"), encoding: "utf8", shell: true });
  if (r.status !== 0) throw new Falla("no se pudo obtener el Chrome (npx hyperframes browser path)", 2);
  const lineas = (r.stdout || "").trim().split(/\r?\n/), ruta = lineas[lineas.length - 1].trim();
  if (!ruta || !existsSync(ruta)) throw new Falla(`Chrome no encontrado: ${ruta}`, 2);
  return ruta;
}

function ffmpeg(args, entrada) {
  const r = spawnSync("ffmpeg", ["-hide_banner", "-loglevel", "error", "-y", ...args], { input: entrada, maxBuffer: 1 << 26 });
  if (r.status !== 0) throw new Falla(`ffmpeg fallo: ${(r.stderr || "").toString().trim().split("\n").pop() || `codigo ${r.status}`}`, 1);
  return r.stdout;
}

function mide(archivo) {
  const r = spawnSync("ffprobe", ["-hide_banner", "-v", "error", "-select_streams", "v:0",
    "-show_entries", "stream=width,height", "-of", "csv=p=0", archivo], { encoding: "utf8" });
  const [ancho, alto] = (r.stdout || "").trim().split(",").map(Number);
  if (!ancho || !alto) throw new Falla(`no se pudo medir ${archivo}`, 2);
  return { ancho, alto };
}

async function abrirPagina(puppeteer, chrome, carpeta) {
  const html = join(carpeta, "index.html");
  if (!existsSync(html)) throw new Falla(`no existe ${html}`, 2);
  const navegador = await puppeteer.launch({
    executablePath: chrome,
    headless: /chrome-headless-shell/i.test(chrome) ? "shell" : true,
    args: ["--allow-file-access-from-files"],
  });
  try {
    const pagina = await navegador.newPage();
    await pagina.goto(pathToFileURL(html).href);
    const info = await pagina.evaluate(() => {
      const c = document.getElementById("c");
      return c ? { ancho: c.width, alto: c.height, seek: typeof window.seek, vidrio: !!document.getElementById("vidrio") } : null;
    });
    if (!info) throw new Falla("index.html no tiene un canvas #c", 2);
    if (info.seek !== "function") throw new Falla("index.html no define window.seek", 2);
    await pagina.setViewport({ width: info.ancho, height: info.alto });
    await pagina.evaluate(async () => { await document.fonts.ready; return true; });
    return { navegador, pagina, ancho: info.ancho, alto: info.alto, vidrio: info.vidrio };
  } catch (e) {
    await navegador.close();
    throw e;
  }
}

async function cuadro(pagina, t) {
  try {
    // los dos canvas se leen en la misma evaluacion: #c y, si esta, #vidrio.
    // seek puede devolver una promesa: se espera antes de leer el canvas.
    const d = await pagina.evaluate(async (segundo) => {
      await window.seek(segundo);
      const v = document.getElementById("vidrio");
      return { c: document.getElementById("c").toDataURL("image/png"), v: v ? v.toDataURL("image/png") : null };
    }, t);
    const png = (s) => (s === null ? null : Buffer.from(s.slice(s.indexOf(",") + 1), "base64"));
    return { c: png(d.c), v: png(d.v) };
  } catch (e) {
    throw new Falla(`seek(${t.toFixed(2)}) fallo: ${String(e.message).split("\n")[0]}`, 1);
  }
}

function escribe(flujo, buf) {
  return new Promise((res) => {
    const listo = () => { flujo.off("error", listo); flujo.off("close", listo); flujo.off("drain", listo); res(); };
    flujo.once("error", listo);
    flujo.once("close", listo);
    if (flujo.write(buf)) listo();
    else flujo.once("drain", listo);
  });
}

async function capa(pagina, datos, cuadros, salida) {
  mkdirSync(dirname(salida), { recursive: true });
  const lanza = (destino) => {
    const p = spawn("ffmpeg", ["-hide_banner", "-loglevel", "error", "-y", "-f", "image2pipe",
      "-framerate", String(datos.fps), "-i", "-", "-c:v", "qtrle", "-pix_fmt", "argb", destino]);
    let err = "";
    p.stderr.on("data", (d) => (err += d));
    return { p, err: () => err, cierre: new Promise((res) => p.on("close", res)) };
  };
  const fc = lanza(salida);
  const fv = datos.vidrio ? lanza(vidrioMov(salida)) : null;
  const arranque = Date.now();
  let msCuadro = 0;
  try {
    for (let i = 0; i < cuadros; i++) {
      const t0 = Date.now();
      const { c, v } = await cuadro(pagina, i / datos.fps);
      msCuadro += Date.now() - t0;
      if (i === 29) avisaLento(msCuadro, 30);
      await escribe(fc.p.stdin, c);
      if (fv) await escribe(fv.p.stdin, v);
    }
    if (cuadros < 30) avisaLento(msCuadro, cuadros);
    fc.p.stdin.end();
    if (fv) fv.p.stdin.end();
    const codigos = await Promise.all([fc.cierre, fv ? fv.cierre : 0]);
    if (codigos[0] !== 0) throw new Falla(`ffmpeg fallo al escribir la capa: ${fc.err().trim().split("\n").pop()}`, 1);
    if (fv && codigos[1] !== 0) throw new Falla(`ffmpeg fallo al escribir el vidrio: ${fv.err().trim().split("\n").pop()}`, 1);
  } catch (e) {
    fc.p.kill();
    if (fv) fv.p.kill();
    await Promise.all([fc.cierre, fv ? fv.cierre : 0]);
    throw e;
  }
  const segundos = (Date.now() - arranque) / 1000;
  const ms = Math.round(msCuadro / cuadros);
  const meta = {
    cuadros, fps: datos.fps, dur: datos.dur, ancho: datos.ancho, alto: datos.alto,
    ms_por_cuadro: ms, segundos: Math.round(segundos * 100) / 100, vidrio: !!datos.vidrio,
  };
  writeFileSync(`${salida}.json`, JSON.stringify(meta, null, 2), "utf8");
  console.log(`OK capa ${salida}: ${cuadros} cuadros en ${segundos.toFixed(1)} s (${ms} ms por cuadro)${fv ? " con vidrio" : ""}`);
}

function candidato(video, capaMov, vm, sigma, destino) {
  mkdirSync(dirname(destino), { recursive: true });
  const entradas = vm
    ? ["-i", video, "-i", vm, "-i", capaMov, "-filter_complex",
       FILTRO_VIDRIO(sigma) + ";[mv][2:v]overlay=0:0:format=auto:eof_action=pass[v]"]
    : ["-i", video, "-i", capaMov, "-filter_complex", "[0:v][1:v]overlay=0:0:format=auto:eof_action=pass[v]"];
  ffmpeg([...entradas, "-map", "[v]", "-map", "0:a?", "-c:v", "libx264", "-crf", "18",
    "-pix_fmt", "yuv420p", "-c:a", "copy", destino]);
  console.log(`OK candidato ${destino}`);
}

async function cuadrosSueltos(pagina, o, lista, carpeta, sigma) {
  const dir = join(carpeta, "cuadros");
  mkdirSync(dir, { recursive: true });
  const celdas = [];
  for (const t of lista) {
    const { c, v } = await cuadro(pagina, t);
    let buf = c;
    if (o.sobre) {
      // con vidrio van dos png por el mismo tubo: el cuadro 0 es la mascara y el 1 el color
      const filtro = v
        ? "[1:v]split[ma][ca];[ma]select=eq(n\\,0),alphaextract,format=gbrp[mas];[ca]select=eq(n\\,1)[capa];" +
          `[0:v]format=gbrp,split[base][des];[des]gblur=sigma=${sigma}[blr];` +
          "[base][blr][mas]maskedmerge[m];[m]format=yuv420p[mv];[mv][capa]overlay=0:0:format=auto"
        : "[0:v][1:v]overlay=0:0:format=auto";
      buf = ffmpeg(["-ss", String(t), "-i", o.sobre, "-f", "image2pipe", "-i", "-",
        "-filter_complex", filtro, "-frames:v", "1",
        "-f", "image2pipe", "-c:v", "png", "-"], v ? Buffer.concat([v, c]) : c);
    }
    writeFileSync(join(dir, `t${t.toFixed(2)}.png`), buf);
    celdas.push({ t, buf });
  }
  return celdas;
}

function hoja(pagina, celdas, columnas) {
  const datos = celdas.map((c) => ({ segundo: c.t.toFixed(2), imagen: "data:image/png;base64," + c.buf.toString("base64") }));
  return pagina.evaluate(async (celdasDatos, cols) => {
    const imgs = await Promise.all(celdasDatos.map((c) => new Promise((res, rej) => {
      const im = new Image();
      im.onload = () => res(im);
      im.onerror = () => rej(new Error("no se pudo cargar una celda"));
      im.src = c.imagen;
    })));
    const ancho = 270, etiqueta = 30;
    const alto = Math.round((imgs[0].height * ancho) / imgs[0].width);
    const cv = document.createElement("canvas");
    cv.width = cols * ancho;
    cv.height = Math.ceil(imgs.length / cols) * (alto + etiqueta);
    const g = cv.getContext("2d");
    g.fillStyle = "#1e1e1e";
    g.fillRect(0, 0, cv.width, cv.height);
    g.font = "16px sans-serif";
    g.textBaseline = "top";
    imgs.forEach((im, i) => {
      const x = (i % cols) * ancho, y = Math.floor(i / cols) * (alto + etiqueta);
      g.drawImage(im, x, y, ancho, alto);
      g.fillStyle = "#ffffff";
      g.fillText(`${celdasDatos[i].segundo} s`, x + 4, y + alto + 6);
    });
    return cv.toDataURL("image/png");
  }, datos, columnas);
}

// S-107: cuadros de la persona en <carpeta>/.fondo/<fps>/00001.jpg (el cuadro i es
// el segundo (i-1)/fps). Si ya estan (mismo video, fps y alcance) no se sacan de nuevo.
// ponytail: la clave es ruta+tamano+fecha; un video nuevo mas corto deja jpg viejos
// de mas en la carpeta, se recuentan y no estorban.
function extraeFondo(video, carpeta, fps, necesarios) {
  const dir = join(carpeta, ".fondo", String(fps));
  const meta = join(dir, "fondo.json");
  const s = statSync(video);
  const clave = { ruta: resolve(video), tamano: s.size, fecha: s.mtimeMs };
  if (existsSync(meta)) {
    try {
      const g = JSON.parse(readFileSync(meta, "utf8"));
      const v = g.video;
      if (g.fps === fps && g.cuadros >= necesarios && v && v.ruta === clave.ruta &&
          v.tamano === clave.tamano && v.fecha === clave.fecha) {
        return { dir, cuadros: g.cuadros, segundos: 0 };
      }
    } catch { /* json roto: se vuelven a sacar */ }
  }
  mkdirSync(dir, { recursive: true });
  const arranque = Date.now();
  ffmpeg(["-i", video, "-vf", `fps=${fps}`, "-frames:v", String(necesarios), "-q:v", "2", join(dir, "%05d.jpg")]);
  const cuadros = readdirSync(dir).filter((f) => f.endsWith(".jpg")).length;
  writeFileSync(meta, JSON.stringify({ video: clave, fps, cuadros }, null, 2), "utf8");
  return { dir, cuadros, segundos: Math.round((Date.now() - arranque)) / 1000 };
}

// S-129: el recorte es de este video (misma ruta, tamano y fecha) y mide lo mismo.
// Devuelve el texto de recorte.json: es la clave de la cache de alfa y contorno.
function leeRecorte(rec, video, ancho, alto) {
  const faltan = ["recorte.json", "alfa.mp4", "contorno.mp4"].filter((f) => !existsSync(join(rec, f)));
  if (faltan.length) throw new Falla(`falta ${faltan.join(", ")} en el recorte ${rec}`, 2);
  const texto = readFileSync(join(rec, "recorte.json"), "utf8");
  let g; try { g = JSON.parse(texto); } catch { throw new Falla(`recorte.json ilegible: ${join(rec, "recorte.json")}`, 2); }
  const s = statSync(video), v = g.video || {};
  // S-133: la fecha va en milisegundos (mtimeMs) y el float puede diferir en la ultima cifra.
  const mismo = v.tamano === s.size && Math.abs(v.fecha - s.mtimeMs) < 1 &&
    resolve(String(v.ruta || "")) === resolve(video);
  if (!mismo) throw new Falla("el recorte no es de este video: vuelve a correr recorte.py", 2);
  if (g.ancho !== ancho || g.alto !== alto) throw new Falla(`el recorte mide ${g.ancho}x${g.alto} y el video ${ancho}x${alto}`, 2);
  return texto;
}

// S-129: cuadros de alfa o contorno en <graficos>/.fondo/<fps>/<capa>/, misma
// numeracion y misma cache que los de la persona. Si recorte.json cambia, se
// vuelven a sacar.
function extraeCapa(dir, fuente, fps, necesarios, clave) {
  const meta = join(dir, "capa.json");
  try {
    const g = JSON.parse(readFileSync(meta, "utf8"));
    if (g.fps === fps && g.cuadros >= necesarios && g.clave === clave) return { dir, cuadros: g.cuadros, segundos: 0 };
  } catch { /* sin json o roto: se vuelven a sacar */ }
  mkdirSync(dir, { recursive: true });
  const arranque = Date.now();
  ffmpeg(["-i", fuente, "-vf", `fps=${fps}`, "-frames:v", String(necesarios), "-q:v", "2", join(dir, "%05d.jpg")]);
  const cuadros = readdirSync(dir).filter((f) => f.endsWith(".jpg")).length;
  writeFileSync(meta, JSON.stringify({ clave, fps, cuadros }, null, 2), "utf8");
  return { dir, cuadros, segundos: Math.round((Date.now() - arranque)) / 1000 };
}

// window.fondo(t) en la pagina: la imagen del cuadro round(t*fps), ya cargada, la
// ultima si t se pasa. Misma imagen para el mismo indice.
function fondoEnPagina(pagina, dirFondo, fps, cuadros, ancho, alto) {
  const url = pathToFileURL(dirFondo).href + "/";
  return pagina.evaluate((base, fps, cuadros, ancho, alto) => {
    window.fondoInfo = { ancho, alto, fps };
    const cache = new Map();
    window.fondo = (t) => {
      let i = Math.round(t * fps);
      if (i < 0) i = 0;
      if (i > cuadros - 1) i = cuadros - 1;
      if (cache.has(i)) return cache.get(i);
      const p = new Promise((res, rej) => {
        const im = new Image();
        im.onload = () => im.decode().then(() => res(im)).catch(() => res(im));
        im.onerror = () => rej(new Error(`no se pudo cargar el cuadro ${i + 1}`));
        im.src = base + String(i + 1).padStart(5, "0") + ".jpg";
      });
      cache.set(i, p);
      return p;
    };
  }, url, fps, cuadros, ancho, alto);
}

// S-129: window.persona(t) y window.contorno(t, color) en la pagina. El alfa de cada
// capa es la luma de su cuadro de alfa o contorno: un filtro de SVG la lleva al canal
// alfa, que un JPG no trae. Cada funcion tiene su canvas y su ultimo indice.
function capasEnPagina(pagina, dirAlfa, dirContorno, fps, cuadros, ancho, alto) {
  const base = (dir) => pathToFileURL(dir).href + "/";
  return pagina.evaluate((urlAlfa, urlContorno, fps, cuadros, ancho, alto) => {
    const svg = document.createElementNS("http://www.w3.org/2000/svg", "svg");
    svg.innerHTML = '<filter id="luma"><feColorMatrix type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  .2126 .7152 .0722 0 0"/></filter>';
    document.body.appendChild(svg);
    const capa = (url, pintada) => {
      const cv = document.createElement("canvas");
      cv.width = ancho; cv.height = alto;
      const g = cv.getContext("2d");
      let ultimo = -1;
      return async (t, color) => {
        let i = Math.round(t * fps);
        if (i < 0) i = 0;
        if (i > cuadros - 1) i = cuadros - 1;
        if (i === ultimo) return cv;
        const im = await new Promise((res, rej) => {
          const img = new Image();
          img.onload = () => img.decode().then(() => res(img)).catch(() => res(img));
          img.onerror = () => rej(new Error(`no se pudo cargar el cuadro ${i + 1}`));
          img.src = url + String(i + 1).padStart(5, "0") + ".jpg";
        });
        g.globalCompositeOperation = "source-over";
        g.clearRect(0, 0, ancho, alto);
        if (pintada) { g.fillStyle = color; g.fillRect(0, 0, ancho, alto); }
        else g.drawImage(await window.fondo(t), 0, 0, ancho, alto);
        g.globalCompositeOperation = "destination-in";
        g.filter = "url(#luma)";
        g.drawImage(im, 0, 0, ancho, alto);
        g.filter = "none";
        g.globalCompositeOperation = "source-over";
        ultimo = i;
        return cv;
      };
    };
    const persona = capa(urlAlfa, false), contorno = capa(urlContorno, true);
    window.persona = (t) => persona(t);
    window.contorno = (t, color = "#ffffff") => contorno(t, color);
  }, base(dirAlfa), base(dirContorno), fps, cuadros, ancho, alto);
}

// S-129: una sola linea si el promedio pasa de 200 ms por cuadro (a los 30 cuadros,
// o al terminar si son menos). El render sigue igual.
function avisaLento(msTotal, cuadros) {
  const ms = msTotal / cuadros;
  if (ms > 200) {
    console.log(`AVISO: ${Math.round(ms)} ms por cuadro (tope 200). Un filtro sobre el lienzo entero en cada cuadro (blur, drop-shadow) es la causa habitual: usar persona(t) y contorno(t) de --recorte.`);
  }
}

// El cuadro del canvas es el cuadro final: H.264 crf 18 yuv420p con el audio del
// video recortado a la duracion (sin audio, sin audio).
async function compuesto(pagina, datos, cuadros, video, destino, cola = "") {
  mkdirSync(dirname(destino), { recursive: true });
  // S-129: el fundido arranca en el ultimo cuadro menos s, para que ese cuadro sea
  // negro del todo (con st = dur - s la rampa terminaria un cuadro despues).
  const fade = datos.fundido > 0 ? ["-vf", `fade=t=out:st=${((cuadros - 1) / datos.fps - datos.fundido).toFixed(3)}:d=${datos.fundido}`] : [];
  const p = spawn("ffmpeg", ["-hide_banner", "-loglevel", "error", "-y",
    "-f", "image2pipe", "-framerate", String(datos.fps), "-i", "-",
    "-i", video, "-map", "0:v:0", "-map", "1:a?", ...fade,
    "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac",
    "-t", String(datos.dur), destino]);
  let err = "";
  p.stderr.on("data", (d) => (err += d));
  const cierre = new Promise((res) => p.on("close", res));
  const arranque = Date.now();
  let msCuadro = 0;
  try {
    for (let i = 0; i < cuadros; i++) {
      const t0 = Date.now();
      const { c } = await cuadro(pagina, i / datos.fps);
      msCuadro += Date.now() - t0;
      if (i === 29) avisaLento(msCuadro, 30);
      await escribe(p.stdin, c);
    }
    if (cuadros < 30) avisaLento(msCuadro, cuadros);
    p.stdin.end();
    const codigo = await cierre;
    if (codigo !== 0) throw new Falla(`ffmpeg fallo al escribir el compuesto: ${err.trim().split("\n").pop()}`, 1);
  } catch (e) {
    p.kill();
    await cierre;
    throw e;
  }
  const segundos = (Date.now() - arranque) / 1000;
  const ms = Math.round(msCuadro / cuadros);
  const meta = {
    cuadros, fps: datos.fps, dur: datos.dur, ms_por_cuadro: ms,
    segundos: Math.round(segundos * 100) / 100, segundos_fondo: datos.segundosFondo,
    fundido_s: datos.fundido ?? 0,
  };
  writeFileSync(`${destino}.json`, JSON.stringify(meta, null, 2), "utf8");
  console.log(`OK compuesto ${destino}: ${cuadros} cuadros en ${segundos.toFixed(1)} s (${ms} ms por cuadro)${cola}`);
}

// S-136: los cuadros del canvas de un tramo, por el mismo tubo que el compuesto.
async function grabaCuadros(pagina, datos, desde, hasta, destino) {
  const p = spawn("ffmpeg", ["-hide_banner", "-loglevel", "error", "-y", "-f", "image2pipe",
    "-framerate", String(datos.fps), "-i", "-", "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p",
    "-an", destino]);
  let err = "";
  p.stderr.on("data", (d) => (err += d));
  const cierre = new Promise((res) => p.on("close", res));
  let msCuadro = 0;
  try {
    for (let i = desde; i <= hasta; i++) {
      const t0 = Date.now();
      const { c } = await cuadro(pagina, i / datos.fps);
      msCuadro += Date.now() - t0;
      await escribe(p.stdin, c);
    }
    p.stdin.end();
    if ((await cierre) !== 0) throw new Falla(`ffmpeg fallo al escribir un tramo: ${err.trim().split("\n").pop()}`, 1);
  } catch (e) {
    p.kill();
    await cierre;
    throw e;
  }
  return { cuadros: hasta - desde + 1, msCuadro };
}

// S-138: la verificacion de los cuadros de afuera. Los dos lados se miden en
// RGB 540x960; distinto si la diferencia absoluta media pasa de 3 o si mas del
// 0,5 % de los pixeles difiere en mas de 40 (la compresion sola no llega ahi).
const VER = { ancho: 540, alto: 960, paso: 0.25, media: 3, px: 0.5, dif: 40 };

// S-138: los cuadros que se vuelven a mirar: uno cada 0,25 s, mas el de justo
// antes y el de justo despues de cada tramo. Los de adentro los dibujo el canvas
// recien; los de afuera son los que vinieron del candidato anterior.
function indicesDeVerificacion(tramos, M, fps) {
  const dentro = (i) => tramos.some(([a, b]) => i >= Math.floor(a * fps) && i <= Math.ceil(b * fps));
  const indices = new Set();
  for (let k = 0; ; k++) {
    const i = Math.round(k * VER.paso * fps);
    if (i > M - 1) break;
    if (!dentro(i)) indices.add(i);
  }
  for (const [a, b] of tramos) {
    for (const i of [Math.floor(a * fps) - 1, Math.ceil(b * fps) + 1]) {
      if (i >= 0 && i <= M - 1 && !dentro(i)) indices.add(i);
    }
  }
  return [...indices].sort((x, y) => x - y);
}

// S-138: los cuadros pedidos de la salida ya escrita, en RGB 540x960. Se leen del
// tubo de a uno y se guardan solo los pedidos: el video entero no entra en RAM.
async function cuadrosDeSalida(archivo, indices) {
  const tam = VER.ancho * VER.alto * 4;
  const p = spawn("ffmpeg", ["-hide_banner", "-loglevel", "error", "-i", archivo,
    "-vf", `scale=${VER.ancho}:${VER.alto}`, "-vsync", "0", "-f", "rawvideo", "-pix_fmt", "rgba", "-"]);
  let err = "";
  p.stderr.on("data", (d) => (err += d));
  const quiero = new Set(indices), leidos = new Map();
  let resto = Buffer.alloc(0), n = 0;
  for await (const trozo of p.stdout) {
    let b = resto.length ? Buffer.concat([resto, trozo]) : trozo;
    while (b.length >= tam) {
      if (quiero.has(n)) leidos.set(n, b.subarray(0, tam));
      b = b.subarray(tam);
      n++;
    }
    resto = b;
  }
  const codigo = await new Promise((res) => p.on("close", res));
  if (codigo !== 0) throw new Falla(`ffmpeg fallo al leer la salida para verificar: ${err.trim().split("\n").pop()}`, 1);
  return indices.map((i) => leidos.get(i) ?? null);
}

// S-138: el cuadro nuevo del canvas (el seek de siempre) llevado a 540x960, con el
// mismo factor de oscurecido del fundido si el indice cae en el (el compuesto le
// aplica el fundido a la salida entera, no al canvas).
function cuadroDelCanvas(pagina, i, fps, factor) {
  return pagina.evaluate(async (segundo, ancho, alto, fac) => {
    await window.seek(segundo);
    const cv = document.createElement("canvas");
    cv.width = ancho; cv.height = alto;
    const g = cv.getContext("2d");
    g.drawImage(document.getElementById("c"), 0, 0, ancho, alto);
    const d = g.getImageData(0, 0, ancho, alto).data;
    if (fac < 1) for (let k = 0; k < d.length; k += 4) { d[k] *= fac; d[k + 1] *= fac; d[k + 2] *= fac; }
    let s = "";
    for (let k = 0; k < d.length; k += 8192) s += String.fromCharCode.apply(null, d.subarray(k, k + 8192));
    return btoa(s);
  }, i / fps, VER.ancho, VER.alto, factor);
}

// S-138: los segundos de afuera que no coinciden, redondeados a centesimas.
async function verificaAfuera(pagina, datos, indices, destino) {
  const deSalida = await cuadrosDeSalida(destino, indices);
  const st = (Math.round(datos.dur * datos.fps) - 1) / datos.fps - (datos.fundido ?? 0);
  const distintos = [];
  for (const [k, i] of indices.entries()) {
    const t = i / datos.fps;
    const fac = datos.fundido > 0 && t > st ? Math.max(0, 1 - (t - st) / datos.fundido) : 1;
    const nuevo = Buffer.from(await cuadroDelCanvas(pagina, i, datos.fps, fac), "base64");
    const viejo = deSalida[k];
    let suma = 0, muchos = 0;
    if (viejo) {
      for (let j = 0; j < nuevo.length; j += 4) {
        const d = (Math.abs(nuevo[j] - viejo[j]) + Math.abs(nuevo[j + 1] - viejo[j + 1]) +
          Math.abs(nuevo[j + 2] - viejo[j + 2])) / 3;
        suma += d;
        if (d > VER.dif) muchos++;
      }
    }
    const n = nuevo.length / 4;
    if (!viejo || suma / n > VER.media || muchos / n > VER.px / 100) distintos.push(Number(t.toFixed(2)));
  }
  return distintos;
}

// S-138: la clave verificacion se agrega al json que ya escribio el compuesto.
function anotaVerificacion(destino, verificacion) {
  const archivo = `${destino}.json`;
  const meta = JSON.parse(readFileSync(archivo, "utf8"));
  meta.verificacion = verificacion;
  writeFileSync(archivo, JSON.stringify(meta, null, 2), "utf8");
}

// S-136: solo los cuadros de los tramos salen del canvas; los de afuera son los del
// anterior, cuadro por cuadro. La salida se arma en una carpeta temporal y se copia
// encima del destino al final: el destino puede ser el mismo anterior.
async function compuestoTramos(pagina, datos, tramos, anterior, video, destino) {
  const { fps, dur } = datos;
  const M = Math.round(dur * fps);
  const piezas = [];
  let i = 0;
  for (const [a, b] of tramos) {
    const d = Math.max(Math.floor(a * fps), i), h = Math.min(Math.ceil(b * fps), M - 1);
    if (d > i) piezas.push([i, d - 1, false]);
    piezas.push([d, h, true]);
    i = h + 1;
  }
  if (i < M) piezas.push([i, M - 1, false]);

  const tmp = mkdtempSync(join(tmpdir(), "motor-tramos-"));
  const arranque = Date.now();
  let msCuadro = 0, nuevos = 0;
  try {
    const listos = [];
    for (const [k, [d, h, esNuevo]] of piezas.entries()) {
      const f = join(tmp, `p${String(k).padStart(3, "0")}.mp4`);
      if (esNuevo) {
        const r = await grabaCuadros(pagina, datos, d, h, f);
        msCuadro += r.msCuadro;
        nuevos += r.cuadros;
      } else {
        ffmpeg(["-i", anterior, "-vf", `trim=start_frame=${d}:end_frame=${h + 1},setpts=PTS-STARTPTS`,
          "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", "-an", f]);
      }
      listos.push(f);
    }
    const fade = datos.fundido > 0 ? `,fade=t=out:st=${((M - 1) / fps - datos.fundido).toFixed(3)}:d=${datos.fundido}` : "";
    const filtro = listos.map((_, k) => `[${k}:v]`).join("") + `concat=n=${listos.length}:v=1:a=0${fade}[v]`;
    ffmpeg([...listos.flatMap((f) => ["-i", f]), "-i", video, "-filter_complex", filtro,
      "-map", "[v]", "-map", `${listos.length}:a?`, "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p",
      "-c:a", "aac", "-t", String(dur), join(tmp, "salida.mp4")]);
    mkdirSync(dirname(destino), { recursive: true });
    copyFileSync(join(tmp, "salida.mp4"), destino);
  } finally {
    rmSync(tmp, { recursive: true, force: true });
  }
  const segundos = (Date.now() - arranque) / 1000;
  const ms = Math.round(msCuadro / nuevos);
  // S-138: antes de dar la salida por buena se vuelven a dibujar los cuadros de
  // afuera y se comparan con los que quedaron: si alguno cambio, la salida por
  // tramos dejo una parte vieja y se rehace entera.
  const indices = indicesDeVerificacion(tramos, M, fps);
  const distintos = await verificaAfuera(pagina, datos, indices, destino);
  const verificacion = { cuadros: indices.length, distintos, completo: false };
  if (distintos.length) {
    const mas = distintos.length > 1 ? ` (y ${distintos.length - 1} más)` : "";
    console.log(`AVISO: fuera de los tramos cambió t=${distintos[0]} s${mas}: render completo`);
    verificacion.completo = true;
    await compuesto(pagina, datos, M, video, destino, `; verificados ${indices.length} cuadros de afuera`);
    anotaVerificacion(destino, verificacion);
    return;
  }
  writeFileSync(`${destino}.json`, JSON.stringify({
    cuadros: M, fps, dur, ms_por_cuadro: ms, segundos: Math.round(segundos * 100) / 100,
    segundos_fondo: datos.segundosFondo, fundido_s: datos.fundido ?? 0,
    tramos: tramos.map((t) => [...t]), cuadros_renderizados: nuevos, verificacion,
  }, null, 2), "utf8");
  console.log(`OK compuesto ${destino}: ${nuevos} de ${M} cuadros nuevos en ${segundos.toFixed(0)} s (${ms} ms por cuadro); verificados ${indices.length} cuadros de afuera`);
}

async function correr() {
  const o = leerOpciones(process.argv.slice(2));
  if (!existsSync(o.carpeta)) throw new Falla(`no existe la carpeta ${o.carpeta}`, 2);
  const lista = o.cuadros === undefined ? null : o.cuadros.split(",").map((s) => numero(s, "--cuadros", 0));
  if (lista && !o.hoja) throw new Falla("--cuadros necesita --hoja", 2);
  if (!lista && o.dur === undefined) throw new Falla("falta --dur (o --cuadros)", 2);
  if (o.candidato && !o.sobre) throw new Falla("--candidato necesita --sobre", 2);
  if (o.sobre && o.fondo) throw new Falla("--sobre y --fondo no van juntos", 2);
  if (o.compuesto && !o.fondo) throw new Falla("--compuesto necesita --fondo", 2);
  if (o.fondo && !o.compuesto && !lista && !o.control) throw new Falla("--fondo necesita --compuesto o --cuadros", 2);
  if (o.recorte && !o.fondo) throw new Falla("--recorte necesita --fondo", 2);
  if (o.control && (!o.fondo || !o.recorte)) throw new Falla("--control necesita --fondo y --recorte", 2);
  if (o.fundido !== undefined && !o.compuesto) throw new Falla("--fundido necesita --compuesto", 2);
  const fps = numero(o.fps, "--fps", 1);
  const sigma = numero(o.desenfoque ?? 24, "--desenfoque", 0);
  const dur = lista ? null : numero(o.dur, "--dur", 0);
  const fundido = o.fundido === undefined ? 0 : Number(o.fundido);
  if (o.fundido !== undefined && !(fundido > 0 && fundido <= dur)) throw new Falla(`--fundido invalido: ${o.fundido} (el compuesto dura ${dur} s)`, 2);
  if (o.anterior !== undefined && o.tramos === undefined) throw new Falla("--anterior necesita --tramos", 2);
  if (o.tramos !== undefined && (!o.compuesto || !o.anterior)) throw new Falla("--tramos necesita --compuesto y --anterior", 2);
  const tramos = o.tramos === undefined ? null : juntaTramos(o.tramos, dur);
  if (tramos && Math.abs(duracionDe(o.anterior) - dur) > 1 / fps + 1e-6) {
    throw new Falla("el candidato anterior no es de este video: render completo", 2);
  }
  const columnas = Math.round(numero(o.columnas, "--columnas", 1));
  const chrome = o.chrome ?? chromePorDefecto();
  if (!existsSync(chrome)) throw new Falla(`Chrome no encontrado: ${chrome}`, 2);

  const puppeteer = (await import(PUPPETEER)).default;
  const { navegador, pagina, ancho, alto, vidrio } = await abrirPagina(puppeteer, chrome, o.carpeta);
  try {
    if (tramos) {
      const a = mide(o.anterior);
      if (a.ancho !== ancho || a.alto !== alto) throw new Falla("el candidato anterior no es de este video: render completo", 2);
    }
    if (vidrio && o.sobre) {
      const v = mide(o.sobre);
      if (v.ancho !== ancho || v.alto !== alto) throw new Falla("el video y la capa no miden lo mismo", 2);
    }
    let segundosFondo = 0;
    if (o.fondo) {
      const f = mide(o.fondo);
      const necesarios = lista ? Math.round(Math.max(...lista) * fps) + 1 : Math.round(dur * fps);
      const ex = extraeFondo(o.fondo, o.carpeta, fps, necesarios);
      segundosFondo = ex.segundos;
      await fondoEnPagina(pagina, ex.dir, fps, ex.cuadros, f.ancho, f.alto);
      if (o.recorte) {
        const clave = leeRecorte(o.recorte, o.fondo, f.ancho, f.alto);
        const sub = (capa) => join(o.carpeta, ".fondo", String(fps), capa);
        const a = extraeCapa(sub("alfa"), join(o.recorte, "alfa.mp4"), fps, necesarios, clave);
        const c = extraeCapa(sub("contorno"), join(o.recorte, "contorno.mp4"), fps, necesarios, clave);
        segundosFondo += a.segundos + c.segundos;
        await capasEnPagina(pagina, a.dir, c.dir, fps, a.cuadros, f.ancho, f.alto);
      }
    }
    if (o.control) return await correControl(pagina, {
      dur, fps, salida: o.control, carpeta: o.carpeta,
      paso: numero(o.paso ?? PASO, "--paso", 1e-6),
      topeTapada: numero(o.tope_tapada ?? TOPE_TAPADA, "--tope_tapada", 0),
      topeCorte: numero(o.tope_corte ?? TOPE_CORTE, "--tope_corte", 0),
    });
    if (lista) {
      const png = await hoja(pagina, await cuadrosSueltos(pagina, o, lista, o.carpeta, sigma), columnas);
      mkdirSync(dirname(o.hoja), { recursive: true });
      writeFileSync(o.hoja, Buffer.from(png.slice(png.indexOf(",") + 1), "base64"));
      console.log(`OK hoja ${o.hoja}: ${lista.length} cuadros`);
      return;
    }
    if (o.compuesto) {
      if (tramos) {
        await compuestoTramos(pagina, { fps, dur, segundosFondo, fundido }, tramos, o.anterior, o.fondo, o.compuesto);
        return;
      }
      await compuesto(pagina, { fps, dur, segundosFondo, fundido }, Math.round(dur * fps), o.fondo, o.compuesto);
      return;
    }
    const salida = o.salida ?? join(o.carpeta, "capa.mov");
    await capa(pagina, { fps, dur, ancho, alto, vidrio }, Math.round(dur * fps), salida);
    if (o.candidato) candidato(o.sobre, salida, vidrio ? vidrioMov(salida) : null, sigma, o.candidato);
  } finally {
    await navegador.close();
  }
}

correr().catch((e) => {
  process.stderr.write(`${e.message ?? e}\n`);
  process.exit(e.codigo ?? 1);
});
