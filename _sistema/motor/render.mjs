// S-105 — capa transparente de graficos, cuadros sueltos y hoja sobre la persona.
// S-106 — vidrio esmerilado: canvas #vidrio que desenfoca la persona bajo su mascara.
// S-107 — modo --fondo: el render le da a la pagina los cuadros de la persona y la
// pagina dibuja el cuadro final entero (persona incluida donde quiera).
import { spawn, spawnSync } from "node:child_process";
import { existsSync, mkdirSync, readFileSync, readdirSync, statSync, writeFileSync } from "node:fs";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";

const RAIZ = fileURLToPath(new URL("..", import.meta.url));
const PUPPETEER = new URL("../hyperframes/node_modules/puppeteer-core/lib/puppeteer/puppeteer-core.js", import.meta.url).href;
const CON_VALOR = new Set(["--dur", "--fps", "--salida", "--chrome", "--cuadros", "--hoja", "--sobre", "--columnas", "--candidato", "--desenfoque", "--fondo", "--compuesto"]);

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
      await escribe(fc.p.stdin, c);
      if (fv) await escribe(fv.p.stdin, v);
    }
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

// El cuadro del canvas es el cuadro final: H.264 crf 18 yuv420p con el audio del
// video recortado a la duracion (sin audio, sin audio).
async function compuesto(pagina, datos, cuadros, video, destino) {
  mkdirSync(dirname(destino), { recursive: true });
  const p = spawn("ffmpeg", ["-hide_banner", "-loglevel", "error", "-y",
    "-f", "image2pipe", "-framerate", String(datos.fps), "-i", "-",
    "-i", video, "-map", "0:v:0", "-map", "1:a?",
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
      await escribe(p.stdin, c);
    }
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
  };
  writeFileSync(`${destino}.json`, JSON.stringify(meta, null, 2), "utf8");
  console.log(`OK compuesto ${destino}: ${cuadros} cuadros en ${segundos.toFixed(1)} s (${ms} ms por cuadro)`);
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
  if (o.fondo && !o.compuesto && !lista) throw new Falla("--fondo necesita --compuesto o --cuadros", 2);
  const fps = numero(o.fps, "--fps", 1);
  const sigma = numero(o.desenfoque ?? 24, "--desenfoque", 0);
  const dur = lista ? null : numero(o.dur, "--dur", 0);
  const columnas = Math.round(numero(o.columnas, "--columnas", 1));
  const chrome = o.chrome ?? chromePorDefecto();
  if (!existsSync(chrome)) throw new Falla(`Chrome no encontrado: ${chrome}`, 2);

  const puppeteer = (await import(PUPPETEER)).default;
  const { navegador, pagina, ancho, alto, vidrio } = await abrirPagina(puppeteer, chrome, o.carpeta);
  try {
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
    }
    if (lista) {
      const png = await hoja(pagina, await cuadrosSueltos(pagina, o, lista, o.carpeta, sigma), columnas);
      mkdirSync(dirname(o.hoja), { recursive: true });
      writeFileSync(o.hoja, Buffer.from(png.slice(png.indexOf(",") + 1), "base64"));
      console.log(`OK hoja ${o.hoja}: ${lista.length} cuadros`);
      return;
    }
    if (o.compuesto) {
      await compuesto(pagina, { fps, dur, segundosFondo }, Math.round(dur * fps), o.fondo, o.compuesto);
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
