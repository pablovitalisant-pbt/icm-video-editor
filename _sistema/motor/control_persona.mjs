// S-134 — control de la persona: la tapa que le hacen los graficos y el borde de su
// cuadro cortado a la vista. Lo importa render.mjs (--control); no escribe video.
// Por cada t, dos dibujos del mismo seek(t) en modo control: "marcado" (la persona en
// magenta, en cian las 3 filas o columnas de un borde de su cuadro, sin subtitulos) y
// "esperado" (igual, sin nada de lo que la pagina dibuja despues del primer drawImage
// de esa persona); se cuentan los pixeles de los dos en el lienzo.
import { mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { dirname, join } from "node:path";

export const PASO = 0.5;         // segundos entre muestras
export const TOPE_TAPADA = 0.1;  // fraccion de la persona tapada que ya avisa
export const TOPE_CORTE = 20;    // px de borde cortado a la vista que ya avisan
const BORDE = 3;                 // filas o columnas de cada borde que van en cian
const TOL = 40;                  // tolerancia por canal para el magenta y el cian
const EN_PANTALLA = 0.005;       // menos de esto del lienzo: no esta en pantalla
const COL = 6, FIL = 10;         // grilla de la firma (6 columnas x 10 filas)

// El modo control en la pagina: persona(t) devuelve la silueta pintada y contorno(t) un
// canvas transparente (los dos recalculan, sin cache), y el contexto de #c no dibuja
// los subtitulos ni, en "esperado", lo de despues de la persona. S-137: fondo(t) tambien
// devuelve su silueta (gris opaco con el alfa del recorte en magenta, sin cian), asi se
// mide igual la persona que la pagina dibuja con el cuadro entero o en una ventana.
export function instalaControl(pagina) {
  return pagina.evaluate((BORDE) => {
    const original = window.persona, originalContorno = window.contorno;
    const originalFondo = window.fondo;
    const cv = document.createElement("canvas"), g = cv.getContext("2d");
    const vacio = document.createElement("canvas");
    const cf = document.createElement("canvas"), gf = cf.getContext("2d");
    const cm = document.createElement("canvas"), gm = cm.getContext("2d");
    window.__control = null;
    window.__bloquea = false;
    window.__crudo = false;   // mientras dura, fondo(t) es el cuadro de la persona
    // la capa alfa (original) pide el cuadro a window.fondo: sin el guardia, la silueta
    // de fondo se llamaria a si misma.
    const alfa = async (t) => {
      window.__crudo = true;
      try { return await original(t); } finally { window.__crudo = false; }
    };
    window.fondo = async (t) => {
      if (!window.__control || window.__crudo) return originalFondo(t);
      const { ancho, alto } = window.fondoInfo;
      if (cf.width !== ancho || cf.height !== alto) { cf.width = ancho; cf.height = alto; }
      if (cm.width !== ancho || cm.height !== alto) { cm.width = ancho; cm.height = alto; }
      gm.globalCompositeOperation = "source-over";
      gm.clearRect(0, 0, ancho, alto);
      gm.drawImage(await alfa(t), 0, 0, ancho, alto);
      const d = gm.getImageData(0, 0, ancho, alto);           // el alfa del recorte, > 50 %
      for (let i = 3; i < d.data.length; i += 4) d.data[i] = d.data[i] > 127 ? 255 : 0;
      gm.putImageData(d, 0, 0);
      gm.globalCompositeOperation = "source-in";
      gm.fillStyle = "#FF00FF";
      gm.fillRect(0, 0, ancho, alto);
      gm.globalCompositeOperation = "source-over";
      gf.globalCompositeOperation = "source-over";
      gf.fillStyle = "#808080";
      gf.fillRect(0, 0, ancho, alto);
      gf.drawImage(cm, 0, 0, ancho, alto);
      window.__fondoControl = cf;
      return cf;
    };
    window.persona = async (t) => {
      if (!window.__control) return original(t);
      const base = await alfa(t), { ancho, alto } = window.fondoInfo;
      if (cv.width !== ancho || cv.height !== alto) { cv.width = ancho; cv.height = alto; }
      g.globalCompositeOperation = "source-over";
      g.clearRect(0, 0, ancho, alto);
      g.fillStyle = "#FF00FF";
      g.fillRect(0, 0, ancho, alto);
      g.fillStyle = "#00FFFF";
      g.fillRect(0, 0, ancho, BORDE);
      g.fillRect(0, alto - BORDE, ancho, BORDE);
      g.fillRect(0, 0, BORDE, alto);
      g.fillRect(ancho - BORDE, 0, BORDE, alto);
      g.globalCompositeOperation = "destination-in";
      g.drawImage(base, 0, 0, ancho, alto);
      g.globalCompositeOperation = "source-over";
      window.__personaControl = cv;
      return cv;
    };
    window.contorno = (t, color) => {
      if (!window.__control) return originalContorno(t, color);
      const { ancho, alto } = window.fondoInfo;
      if (vacio.width !== ancho || vacio.height !== alto) { vacio.width = ancho; vacio.height = alto; }
      return vacio;
    };
    const ctx = document.getElementById("c").getContext("2d");
    for (const nombre of ["drawImage", "fill", "fillRect", "fillText", "stroke", "strokeRect", "strokeText", "putImageData"]) {
      const propio = ctx[nombre].bind(ctx);
      ctx[nombre] = (...args) => {
        if (globalThis.__subtitulo) return undefined;
        if (window.__control === "esperado" && window.__bloquea) return undefined;
        const r = propio(...args);
        if (nombre === "drawImage" && window.__control === "esperado" &&
            (args[0] === window.__personaControl || args[0] === window.__fondoControl)) window.__bloquea = true;
        return r;
      };
    }
  }, BORDE);
}

// un dibujo de control del cuadro t: lo que quedo en #c, contado, con la caja de la
// persona (S-143) y la firma del cuadro (color medio de cada celda de la grilla).
function dibuja(pagina, t, modo) {
  return pagina.evaluate(async (segundo, m, tol, col, fil) => {
    window.__control = m;
    window.__bloquea = false;
    await window.seek(segundo);
    const c = document.getElementById("c");
    const d = c.getContext("2d").getImageData(0, 0, c.width, c.height).data;
    let magenta = 0, cian = 0, corte = 0;
    let x0 = c.width, y0 = c.height, x1 = -1, y1 = -1;
    const suma = Array.from({ length: col * fil }, () => [0, 0, 0, 0]);
    for (let y = 0; y < c.height; y++) {
      for (let x = 0; x < c.width; x++) {
        const i = (y * c.width + x) * 4;
        const s = suma[Math.floor((y * fil) / c.height) * col + Math.floor((x * col) / c.width)];
        s[0] += d[i]; s[1] += d[i + 1]; s[2] += d[i + 2]; s[3]++;
        const mag = d[i] >= 255 - tol && d[i + 1] <= tol && d[i + 2] >= 255 - tol;
        if (mag) magenta++;
        else if (d[i] <= tol && d[i + 1] >= 255 - tol && d[i + 2] >= 255 - tol) {
          cian++;
          if (x > 6 && x < c.width - 7 && y > 6 && y < c.height - 7) corte++;
        } else continue;
        if (x < x0) x0 = x;
        if (x > x1) x1 = x;
        if (y < y0) y0 = y;
        if (y > y1) y1 = y;
      }
    }
    return {
      magenta, cian, corte, ancho: c.width, alto: c.height,
      caja: x1 < 0 ? null : [x0, y0, x1 - x0 + 1, y1 - y0 + 1],
      firma: suma.map((s) => [0, 1, 2].map((k) => Math.round(s[k] / (s[3] || 1)))),
    };
  }, t, modo, TOL, COL, FIL);
}

// S-155: las ventanas [desde_s, hasta_s) de b-roll de paquetes.json. Sin archivo, sin
// clave o ilegible: ninguna, y el control mide como siempre.
function ventanasBroll(carpeta) {
  try {
    const g = JSON.parse(readFileSync(join(carpeta, "paquetes.json"), "utf8"));
    return (Array.isArray(g.broll) ? g.broll : []).map((b) => [Number(b.desde_s), Number(b.hasta_s)]);
  } catch { return []; }
}

// el control entero: muestrea, escribe el json, imprime y deja el codigo de salida 1
// si hay alguna tapada o algun corte.
export async function correControl(pagina, o) {
  await instalaControl(pagina);
  const ventanas = ventanasBroll(o.carpeta);
  const momentos = [];
  for (let i = 0; i * o.paso < o.dur; i++) momentos.push(i * o.paso);
  const ultimo = o.dur - 1 / o.fps;
  if (ultimo > 0 && ultimo > (momentos[momentos.length - 1] ?? -1) + 1e-9) momentos.push(ultimo);
  const cuadros = [], tapadas = [], cortes = [];
  let conPersona = 0;
  for (const t of momentos) {
    const seg = Number(t.toFixed(3));
    // S-155: en una ventana de b-roll la pantalla no es la persona: no se mide.
    if (ventanas.some(([d, h]) => seg >= d && seg < h)) {
      cuadros.push({ t: seg, broll: true });
      continue;
    }
    const m = await dibuja(pagina, t, "marcado");
    const e = await dibuja(pagina, t, "esperado");
    const persona = e.magenta + e.cian;
    const visible = m.magenta + m.cian;
    const enPantalla = persona >= EN_PANTALLA * m.ancho * m.alto;
    const tapada = enPantalla ? Math.max(0, Math.min(1, 1 - visible / persona)) : 0;
    const caja = enPantalla && e.caja
      ? e.caja.map((v, i) => Number((v / (i % 2 ? e.alto : e.ancho)).toFixed(3)))
      : null;
    cuadros.push({
      t: seg, en_pantalla: enPantalla, tapada: Number(tapada.toFixed(4)),
      corte_px: enPantalla ? m.corte : 0, caja, firma: m.firma,
    });
    if (!enPantalla) continue;
    conPersona++;
    if (tapada > o.topeTapada) { tapadas.push(seg); console.log(`TAPADA t=${seg} s: ${(tapada * 100).toFixed(1)} % de la persona bajo graficos`); }
    if (m.corte > o.topeCorte) { cortes.push(seg); console.log(`CORTE t=${seg} s: ${m.corte} px del borde del cuadro de la persona a la vista`); }
  }
  mkdirSync(dirname(o.salida), { recursive: true });
  writeFileSync(o.salida, JSON.stringify({ paso: o.paso, cuadros, tapadas, cortes }, null, 2), "utf8");
  console.log(`OK control: ${conPersona} cuadros con persona, ${tapadas.length} tapadas, ${cortes.length} cortes`);
  if (tapadas.length || cortes.length) process.exitCode = 1;
}
