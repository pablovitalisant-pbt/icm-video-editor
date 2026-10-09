// S-115 — dibuja en el canvas los subtitulos que deja subtitulos.py.
// No toca el DOM al importarse (se puede importar en Node para bloqueEn).
// cargarSubtitulos usa XMLHttpRequest: fetch no lee file:// en el render.
import { springDe } from "./anima.mjs";

const CAJA = { color: "#1E1E1E", opacidad: 0.55, relleno_x: 22, relleno_y: 10, radio: 14 };
const CONTORNO = { color: "#000000", px: 6 };
const SOMBRA = { color: "rgba(0,0,0,0.85)", blur: 6, dx: 0, dy: 4 };

export function bloqueEn(datos, t) {
  if (!datos || datos.activo === false) return null;
  for (const b of datos.bloques ?? []) {
    if (b.desde_s <= t && t < b.hasta_s) return b;
  }
  return null;
}

export function cargarSubtitulos(ruta) {
  return new Promise((listo, falla) => {
    const x = new XMLHttpRequest();
    x.open("GET", ruta);
    x.onload = () => {
      try { listo(JSON.parse(x.responseText)); } catch (e) { falla(e); }
    };
    x.onerror = () => falla(new Error(`no se pudo leer ${ruta}`));
    x.send();
  });
}

// la palabra del bloque que se esta diciendo en t, como indice de `palabras`
function indiceActiva(bloque, palabras, t) {
  const ps = bloque.palabras ?? [];
  for (let i = 0; i < ps.length; i++) {
    if (ps[i].desde_s <= t && t < ps[i].hasta_s) {
      return ps.length === palabras.length ? i : palabras.indexOf(ps[i].texto);
    }
  }
  return -1;
}

// la palabra con tiempos de `bloque.palabras` que corresponde a `palabras[i]`
// (los dos textos pueden no coincidir palabra por palabra, S-115)
function palabraDe(bloque, palabras, i) {
  const ps = bloque.palabras ?? [];
  if (ps.length === palabras.length) return ps[i] ?? null;
  return ps.find((p) => p.texto === palabras[i]) ?? null;
}

function familia(nombre) {
  return /^[\w-]+$/.test(nombre) ? nombre : `"${nombre}"`;
}

function rectRedondo(g, x, y, ancho, alto, radio) {
  const r = Math.min(radio, ancho / 2, alto / 2);
  g.beginPath();
  g.moveTo(x + r, y);
  g.arcTo(x + ancho, y, x + ancho, y + alto, r);
  g.arcTo(x + ancho, y + alto, x, y + alto, r);
  g.arcTo(x, y + alto, x, y, r);
  g.arcTo(x, y, x + ancho, y, r);
  g.closePath();
}

// S-134: se marca mientras dibuja (globalThis.__subtitulo) para que el modo control
// del render lo deje fuera; fuera de ese modo no cambia nada.
export function dibujarSubtitulo(g, t, datos, opciones = {}) {
  globalThis.__subtitulo = true;
  try { return dibujaSubtitulo(g, t, datos, opciones); } finally { globalThis.__subtitulo = false; }
}

function dibujaSubtitulo(g, t, datos, opciones) {
  const bloque = bloqueEn(datos, t);
  if (!bloque) return null;
  const e = datos.estilo ?? {};
  const palabras = String(bloque.texto ?? "").split(/\s+/).filter(Boolean);
  if (!palabras.length) return null;

  const cx = opciones.x ?? 540;
  const cy = opciones.y ?? e.centro_y_completa ?? 1190;
  const peso = e.peso ?? 800;
  const fam = familia(e.fuente ?? "sans-serif");
  const color = e.color ?? "#FFFFFF";
  const activa = e.color_activa ?? null;
  const anchoMax = e.ancho_max ?? 900;
  const caja = e.caja ? { ...CAJA, ...e.caja } : null;
  const contorno = e.contorno ? { ...CONTORNO, ...e.contorno } : null;
  // lo que rodea al texto: la caja o, sin caja, el contorno
  const extra = caja ? caja.relleno_x : contorno ? contorno.px : 0;
  const fuente = (px, w = peso) => `${w} ${px}px ${fam}`;

  const todos = palabras.map((_, i) => i);
  const anchoDe = (px, idxs) => {
    g.font = fuente(px);
    const sp = g.measureText(" ").width;
    let ancho = 0;
    for (const i of idxs) ancho += g.measureText(palabras[i]).width;
    return ancho + sp * (idxs.length - 1);
  };
  const anchoMayor = (px, lineas) => Math.max(...lineas.map((l) => anchoDe(px, l)));

  // achica la letra hasta entrar en ancho_max (piso 0,7 de la letra del paso anterior,
  // no de la original); cuando el piso ya no alcanza, parte en dos renglones por el
  // espacio mas cercano al medio
  let letra = e.letra_px ?? 62;
  let lineas = [todos];
  let anchoTexto = anchoMayor(letra, lineas);
  let guarda = 0;
  while (anchoTexto + 2 * extra > anchoMax && guarda++ < 8) {
    const factor = (anchoMax / (anchoTexto + 2 * extra)) * 0.98;
    if (factor < 0.7 && lineas.length === 1 && todos.length > 1) {
      let corte = 1, mejor = Infinity;
      for (let k = 1; k < todos.length; k++) {
        const w = Math.max(anchoDe(letra, todos.slice(0, k)), anchoDe(letra, todos.slice(k)));
        if (w < mejor) { mejor = w; corte = k; }
      }
      lineas = [todos.slice(0, corte), todos.slice(corte)];
    } else {
      letra *= Math.max(0.7, factor);
    }
    anchoTexto = anchoMayor(letra, lineas);
  }

  g.font = fuente(letra);
  let asc = 0, desc = 0, visto = false;
  for (const w of palabras) {
    const m = g.measureText(w);
    if (m.actualBoundingBoxAscent > 0) {
      visto = true;
      asc = Math.max(asc, m.actualBoundingBoxAscent);
      desc = Math.max(desc, m.actualBoundingBoxDescent);
    }
  }
  if (!visto) { asc = letra * 0.8; desc = letra * 0.2; }
  const lh = asc + desc;
  const salto = letra * 0.25;
  const altoTexto = lineas.length * lh + (lineas.length - 1) * salto;
  const altoCaja = altoTexto + 2 * (caja ? caja.relleno_y : extra);
  const anchoCaja = anchoTexto + 2 * extra;
  const cajaX = cx - anchoCaja / 2;
  const cajaY = cy - altoCaja / 2;
  const topTexto = cy - altoTexto / 2;
  // S-125: por palabra = cada palabra entra al decirse (y ocupa su lugar sin dibujarse);
  // sin la clave, el bloque entero como siempre
  const porPalabra = e.aparicion === "palabra";
  const pop = e.animacion === "pop";
  const sombra = e.sombra ? { ...SOMBRA, ...e.sombra } : null;
  const colorFuerte = e.color_fuerte ?? null;
  const pesoFuerte = e.peso_fuerte ?? null;
  const fuertes = new Set(palabras.flatMap((_, i) => (palabraDe(bloque, palabras, i)?.fuerte ? [i] : [])));
  const esc = pop && !porPalabra ? 0.8 + 0.2 * springDe(t - bloque.desde_s, "ui") : 1;
  const idxActiva = activa ? indiceActiva(bloque, palabras, t) : -1;

  g.save();
  if (esc !== 1) {
    g.translate(cx, cy);
    g.scale(esc, esc);
    g.translate(-cx, -cy);
  }
  if (caja) {
    g.save();
    g.globalAlpha = caja.opacidad;
    g.fillStyle = caja.color;
    rectRedondo(g, cajaX, cajaY, anchoCaja, altoCaja, caja.radio);
    g.fill();
    g.restore();
  }
  g.textAlign = "left";
  g.textBaseline = "alphabetic";
  if (contorno) {
    g.lineWidth = contorno.px;
    g.strokeStyle = contorno.color;
    g.lineJoin = "round";
  }
  for (let j = 0; j < lineas.length; j++) {
    const base = topTexto + j * (lh + salto) + asc;
    g.font = fuente(letra);
    const sp = g.measureText(" ").width;
    let x = cx - anchoDe(letra, lineas[j]) / 2;
    for (const i of lineas[j]) {
      const p = palabraDe(bloque, palabras, i);
      const esFuerte = fuertes.has(i) && pesoFuerte;
      g.font = fuente(letra, esFuerte ? pesoFuerte : peso);
      const anchoPalabra = g.measureText(palabras[i]).width;
      if (porPalabra && p && p.desde_s > t) { x += anchoPalabra + sp; continue; }
      const escP = porPalabra && pop && p ? 0.8 + 0.2 * springDe(t - p.desde_s, "ui") : 1;
      let tinta = color;
      if (i === idxActiva && activa) tinta = activa;
      if (fuertes.has(i) && colorFuerte) tinta = colorFuerte;
      g.save();
      if (escP !== 1) {
        g.translate(x + anchoPalabra / 2, cy);
        g.scale(escP, escP);
        g.translate(-(x + anchoPalabra / 2), -cy);
      }
      if (contorno) g.strokeText(palabras[i], x, base);
      if (sombra) {
        g.shadowColor = sombra.color;
        g.shadowBlur = sombra.blur;
        g.shadowOffsetX = sombra.dx;
        g.shadowOffsetY = sombra.dy;
      }
      g.fillStyle = tinta;
      g.fillText(palabras[i], x, base);
      g.restore();
      x += anchoPalabra + sp;
    }
  }
  g.restore();

  return {
    x: cx + (cajaX - cx) * esc,
    y: cy + (cajaY - cy) * esc,
    ancho: anchoCaja * esc,
    alto: altoCaja * esc,
  };
}
