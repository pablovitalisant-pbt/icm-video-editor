// S-139 — los pictogramas del motor: los dibujos de iconos.svg (Phosphor 2.1.1, MIT,
// `_sistema/hyperframes/iconos/`) como imagenes listas para drawImage, con el color y
// el recorte que pida la pagina. Una sola vez, fuera de seek.
// S-141 — el pictograma como materia prima: silueta (un solo color), temblor (trazo a
// mano) y parte (un pedazo del dibujo), en ese orden, antes del recorte.
const VB = 256;   // el viewBox de todos los simbolos
const OPCIONES = { px: 200, linea: "#111111", relleno: null, recorte: null, silueta: null, temblor: null, parte: null };
const RECORTE = { borde: 10, color: "#ffffff", sombra: { x: 0, y: 4, blur: 6, color: "rgba(0,0,0,0.4)" } };
const TEMBLOR = { amplitud: 3, onda: 40, semilla: 1 };

// XMLHttpRequest y no fetch: fetch no lee file:// en el render (como cargarSubtitulos).
export function cargarPictogramas(ruta) {
  return new Promise((listo, falla) => {
    const x = new XMLHttpRequest();
    x.open("GET", ruta);
    x.onload = () => {
      try { listo(arma(x.responseText)); } catch (e) { falla(e); }
    };
    x.onerror = () => falla(new Error(`no se pudo leer ${ruta}`));
    x.send();
  });
}

// S-142 — cada <path> del symbol es relleno o linea segun su fill, y los de un mismo
// tipo se juntan: los pesos de solo linea (thin, light, regular, bold, fill) traen uno
// o mas path de linea y ninguno de relleno. Antes se daba por hecho que el primero era
// el relleno y el segundo la linea, cierto solo en duotone: los otros salian vacios.
function arma(texto) {
  const doc = new DOMParser().parseFromString(texto, "image/svg+xml");
  const dibujos = new Map();
  for (const s of doc.querySelectorAll("symbol")) {
    const dib = { relleno: [], linea: [] };
    for (const p of s.querySelectorAll("path")) {
      const d = p.getAttribute("d");
      if (d) dib[(p.getAttribute("fill") || "").includes("--icono-relleno") ? "relleno" : "linea"].push(d);
    }
    if (dib.relleno.length || dib.linea.length) dibujos.set(s.id.replace(/^i-/, ""), dib);
  }
  const nombres = [...dibujos.keys()];
  const cache = new Map();
  return {
    existe: (nombre) => dibujos.has(nombre),
    imagen(nombre, opciones = {}) {
      const ds = dibujos.get(nombre);
      if (!ds) {
        const cerca = nombres.filter((n) => n.includes(nombre) || nombre.includes(n)).slice(0, 5);
        throw new Error(`pictograma desconocido: ${nombre} (parecidos: ${cerca.join(", ")})`);
      }
      const o = { ...OPCIONES, ...opciones };
      // mismo nombre y mismas opciones, el mismo canvas: dibujarlo en cada cuadro no cuesta
      const clave = JSON.stringify([nombre, o.px, o.linea, o.relleno, o.recorte, o.silueta,
        o.temblor && { ...TEMBLOR, ...o.temblor }, o.parte]);
      if (!cache.has(clave)) cache.set(clave, pinta(ds, o));
      return cache.get(clave);
    },
  };
}

function pinta(ds, o) {
  let cv = dibuja(ds, o);
  if (o.temblor) cv = tiembla(cv, { ...TEMBLOR, ...o.temblor });
  if (o.parte) cv = parteDe(cv, o.parte);
  return o.recorte ? enmarca(cv, { ...RECORTE, ...o.recorte }) : cv;
}

// el dibujo en un canvas de px x px: con la silueta (relleno y linea del mismo color,
// sin linea aparte) o con su relleno y su linea
function dibuja(ds, o) {
  const cv = document.createElement("canvas");
  cv.width = cv.height = o.px;
  const g = cv.getContext("2d");
  const esc = o.px / VB;
  const mat = new DOMMatrix([esc, 0, 0, esc, 0, 0]);
  const relleno = new Path2D(), linea = new Path2D();
  for (const d of ds.relleno) relleno.addPath(new Path2D(d), mat);
  for (const d of ds.linea) linea.addPath(new Path2D(d), mat);
  if (o.silueta) {
    g.fillStyle = o.silueta; g.fill(relleno); g.fill(linea);
    return cv;
  }
  if (o.relleno) { g.fillStyle = o.relleno; g.fill(relleno); }
  g.fillStyle = o.linea;
  g.fill(linea);
  return cv;
}

// S-141 — el trazo a mano: cada fila se corre en x y cada columna en y (primero las
// filas, despues las columnas), con un ruido suave de periodo onda y tamano amplitud.
function tiembla(cv, t) {
  cv = corre(cv, "x", (i) => t.amplitud * ruido(i / t.onda, t.semilla));
  return corre(cv, "y", (i) => t.amplitud * ruido(i / t.onda, t.semilla + 977));
}

// mueve cada fila (eje "x") o cada columna (eje "y") los pixeles que diga desplaza.
// El pixel que se sale del cuadro se pierde y nada mas: la tinta no se duplica.
function corre(cv, eje, desplaza) {
  const W = cv.width, H = cv.height;
  const g = cv.getContext("2d");
  const fuera = document.createElement("canvas");
  fuera.width = W; fuera.height = H;
  const f = fuera.getContext("2d");
  for (let i = 0; i < (eje === "x" ? H : W); i++) {
    const d = Math.round(desplaza(i));
    const tira = eje === "x" ? g.getImageData(0, i, W, 1) : g.getImageData(i, 0, 1, H);
    if (eje === "x") f.putImageData(tira, d, i); else f.putImageData(tira, i, d);
  }
  return fuera;
}

// ruido suave y determinista en [-1, 1]: un valor al azar por unidad de x, interpolado
function ruido(x, semilla) {
  const i = Math.floor(x), f = x - i;
  const u = f * f * (3 - 2 * f);
  const a = azar(i, semilla), b = azar(i + 1, semilla);
  return a + (b - a) * u;
}

function azar(i, semilla) {
  let h = Math.imul(i, 0x27d4eb2d) ^ Math.imul(semilla + 1, 0x9e3779b9);
  h = Math.imul(h ^ (h >>> 15), 0x85ebca6b);
  h ^= h >>> 13;
  return ((h >>> 0) / 4294967295) * 2 - 1;
}

// S-141 — un pedazo del dibujo: x, y, w y h en fracciones de su tamano. El canvas
// devuelto mide w*px por h*px.
function parteDe(cv, p) {
  const fuera = document.createElement("canvas");
  fuera.width = Math.max(1, Math.round(p.w * cv.width));
  fuera.height = Math.max(1, Math.round(p.h * cv.height));
  fuera.getContext("2d").drawImage(cv, -Math.round(p.x * cv.width), -Math.round(p.y * cv.height));
  return fuera;
}

// S-139 — el recorte: el borde blanco alrededor de lo dibujado (que ahora puede venir
// temblado o recortado, asi que se engorda por pixeles) y su sombra
function enmarca(cv, rec) {
  const s = rec.sombra;
  const mg = Math.ceil(rec.borde + Math.max(Math.abs(s.x), Math.abs(s.y)) + s.blur);
  const W = cv.width + 2 * mg, H = cv.height + 2 * mg;
  const fuera = document.createElement("canvas");
  fuera.width = W; fuera.height = H;
  const borde = document.createElement("canvas");
  borde.width = W; borde.height = H;
  const b = borde.getContext("2d");
  const r = Math.ceil(rec.borde);
  for (let dy = -r; dy <= r; dy++) {
    for (let dx = -r; dx <= r; dx++) {
      if (dx * dx + dy * dy <= r * r) b.drawImage(cv, mg + dx, mg + dy);
    }
  }
  b.globalCompositeOperation = "source-in";
  b.fillStyle = rec.color;
  b.fillRect(0, 0, W, H);
  const g = fuera.getContext("2d");
  g.save();
  g.shadowColor = s.color; g.shadowBlur = s.blur; g.shadowOffsetX = s.x; g.shadowOffsetY = s.y;
  g.drawImage(borde, 0, 0);
  g.restore();
  g.drawImage(cv, mg, mg);
  return fuera;
}
