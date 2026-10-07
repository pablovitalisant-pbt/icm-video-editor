// cajas.mjs (S-093): las cajas de un gráfico en un segundo, con el navegador del motor.
//
// Uso: node cajas.mjs <carpeta del proyecto> <navegador> <ancho>x<alto> <id>=<t> [<id>=<t> ...]
//
// Imprime un solo JSON por la salida estándar y no escribe ningún archivo. Código 0 si pudo
// abrir el navegador (aunque algún gráfico traiga su `error`), 2 si los argumentos, la carpeta
// o el navegador no sirven. El navegador y el servidor se cierran siempre.
import fs from "node:fs";
import http from "node:http";
import path from "node:path";
import puppeteer from "puppeteer-core";

const malo = (motivo) => { console.error(motivo); process.exit(2); };
const [carpeta, navegador, tamano, ...resto] = process.argv.slice(2);
const medidas = /^(\d+)x(\d+)$/.exec(tamano || "");
if (!carpeta || !navegador || !medidas || !resto.length) malo("faltan argumentos o el tamaño no es <ancho>x<alto>");
const [ancho, alto] = [Number(medidas[1]), Number(medidas[2])];
const raiz = path.resolve(carpeta);
const nombre_valido = /^[\w.\-]+$/;
if (!fs.existsSync(raiz) || !fs.statSync(raiz).isDirectory()) malo(`no existe la carpeta: ${carpeta}`);
if (!fs.existsSync(navegador)) malo(`no existe el navegador: ${navegador}`);
const pedidos = resto.map((p) => {
  const corte = p.lastIndexOf("=");
  return { id: p.slice(0, corte), t: Number(p.slice(corte + 1)) };
});

const TIPOS = { ".html": "text/html", ".css": "text/css", ".js": "text/javascript",
  ".svg": "image/svg+xml", ".json": "application/json", ".png": "image/png",
  ".jpg": "image/jpeg", ".woff": "font/woff", ".woff2": "font/woff2", ".ttf": "font/ttf" };

// La página del gráfico: el encabezado del index.html del proyecto y, en el cuerpo, lo de
// adentro del <template>. Se sirve como documento para que sus <script> se ejecuten.
function pagina(id) {
  const ruta = path.join(raiz, "compositions", `${id}.html`);
  if (!nombre_valido.test(id) || !fs.existsSync(ruta)) return null;
  const dentro = /<template[^>]*>([\s\S]*?)<\/template>/i.exec(fs.readFileSync(ruta, "utf8"));
  return `<!doctype html><html lang="es"><head><meta charset="utf-8">
<base href="/"><link rel="stylesheet" href="estilo/base.css">
<script src="estilo/vendor/gsap.min.js"></script>
<style>html,body{margin:0;width:${ancho}px;height:${alto}px;overflow:hidden;background:transparent}</style>
</head><body>${dentro ? dentro[1] : ""}</body></html>`;
}

// Solo archivos de adentro del proyecto: una ruta que sale de la carpeta, 404.
const servidor = http.createServer((pedido, respuesta) => {
  const url = decodeURIComponent((pedido.url || "/").split("?")[0]);
  if (url.startsWith("/__cajas/")) {
    const html = pagina(url.slice(9));
    if (html === null) return respuesta.writeHead(404).end();
    return respuesta.writeHead(200, { "content-type": "text/html; charset=utf-8" }).end(html);
  }
  const archivo = path.resolve(raiz, url.replace(/^\/+/, ""));
  if (!archivo.startsWith(raiz + path.sep) || !fs.existsSync(archivo) || !fs.statSync(archivo).isFile()) {
    return respuesta.writeHead(404).end();
  }
  respuesta.writeHead(200, { "content-type": TIPOS[path.extname(archivo).toLowerCase()] || "application/octet-stream" });
  respuesta.end(fs.readFileSync(archivo));
});

// Adentro de la raíz del gráfico junta, de lo que se ve (ni el elemento ni ninguno de sus
// padres con display:none, visibility:hidden u opacidad menor que 0,5): las letras de cada
// texto (la caja de sus letras, no la de su elemento), cada dibujo de un <svg> y cada imagen;
// y los bloques que pintan algo propio (fondo, degradado o borde).
const juntar = (id) => {
  const raiz = document.querySelector(`[data-composition-id="${id}"]`);
  if (!raiz) return { bloques: [], contenido: [] };
  const visible = (el) => {
    for (let n = el; n && n !== document.documentElement; n = n.parentElement) {
      const s = getComputedStyle(n);
      if (s.display === "none" || s.visibility === "hidden" || parseFloat(s.opacity) < 0.5) return false;
    }
    return true;
  };
  const entero = (r) => ({ x0: Math.round(r.left), y0: Math.round(r.top),
                           x1: Math.round(r.right), y1: Math.round(r.bottom) });
  const anda = (el) => {
    const b = entero(el.getBoundingClientRect());
    return b.x1 > b.x0 && b.y1 > b.y0 && visible(el) ? b : null;
  };
  const contenido = [];
  const paseo = document.createTreeWalker(raiz, NodeFilter.SHOW_TEXT);
  for (let n = paseo.nextNode(); n; n = paseo.nextNode()) {
    if (!n.textContent.trim() || n.parentElement.closest("svg")) continue;
    const alcance = document.createRange();
    alcance.selectNodeContents(n);
    const b = entero(alcance.getBoundingClientRect());
    if (b.x1 > b.x0 && b.y1 > b.y0 && visible(n.parentElement)) contenido.push({ tipo: "texto", ...b });
  }
  for (const el of raiz.querySelectorAll("path,use,circle,rect,ellipse,line,polygon,polyline,text,image")) {
    const b = anda(el);
    if (b) contenido.push({ tipo: "dibujo", ...b });
  }
  for (const el of raiz.querySelectorAll("img,canvas,video")) {
    const b = anda(el);
    if (b) contenido.push({ tipo: "imagen", ...b });
  }
  const bloques = [];
  for (const el of raiz.querySelectorAll("*")) {
    if (el.closest("svg")) continue;
    const s = getComputedStyle(el);
    const pinta = (s.backgroundColor !== "transparent" && s.backgroundColor !== "rgba(0, 0, 0, 0)")
      || (s.backgroundImage !== "none" && s.backgroundImage !== "")
      || ["Top", "Right", "Bottom", "Left"].some((l) => parseFloat(s[`border${l}Width`]) > 0
        && s[`border${l}Style`] !== "none");
    if (!pinta) continue;
    const b = anda(el);
    if (!b) continue;
    const nombre = el.id ? `#${el.id}` : el.classList.length ? `.${el.classList[0]}` : el.tagName.toLowerCase();
    bloques.push({ nombre, ...b });
  }
  return { bloques, contenido };
};

async function medir(pagina, puerto, id, t) {
  const base = { id, t, error: null, bloques: [], contenido: [] };
  if (!nombre_valido.test(id) || !fs.existsSync(path.join(raiz, "compositions", `${id}.html`))) {
    return { ...base, error: `falta compositions/${id}.html` };
  }
  try {
    await pagina.goto(`http://127.0.0.1:${puerto}/__cajas/${encodeURIComponent(id)}`,
                      { waitUntil: "load", timeout: 30000 });
    await pagina.evaluate(() => document.fonts.ready);
  } catch (e) {
    return { ...base, error: `no cargó: ${e.message}` };
  }
  const hay = await pagina.evaluate((id, t) => {
    const tl = window.__timelines && window.__timelines[id];
    if (!tl) return false;
    tl.pause();
    tl.time(t);
    return true;
  }, id, t);
  if (!hay) return { ...base, error: "sin timeline" };
  return { ...base, ...(await pagina.evaluate(juntar, id)) };
}

let abierto = null;
let codigo = 0;
try {
  await new Promise((listo) => servidor.listen(0, "127.0.0.1", listo));
  const puerto = servidor.address().port;
  abierto = await puppeteer.launch({
    headless: true,
    executablePath: navegador,
    args: ["--no-sandbox", "--disable-dev-shm-usage", "--disable-gpu",
      "--disable-background-timer-throttling", "--disable-renderer-backgrounding"],
  });
  const pagina = await abierto.newPage();
  await pagina.setViewport({ width: ancho, height: alto });
  const graficos = [];
  for (const { id, t } of pedidos) graficos.push(await medir(pagina, puerto, id, t));
  process.stdout.write(JSON.stringify({ graficos }));
} catch (e) {
  console.error(`no se pudo abrir el navegador: ${e.message}`);
  codigo = 2;
} finally {
  if (abierto) await abierto.close();
  servidor.close();
}
process.exit(codigo);
