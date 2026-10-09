// S-131 — el texto se mide primero y el marco se hace a su medida (modulo ES sin dependencias).
// medidor(g, fuente, peso) -> medir(texto, letra_px): ancho real con esa letra
export function medidor(g, fuente, peso = 700) {
  return (texto, letra_px) => {
    g.font = `${peso} ${letra_px}px "${fuente}"`;
    return g.measureText(texto).width;
  };
}
// lineas que no pasan de ancho_max; null si una palabra sola no entra
function partir(medir, texto, ancho_max, letra_px) {
  const lineas = [];
  let actual = "";
  for (const palabra of texto.trim().split(/\s+/)) {
    if (medir(palabra, letra_px) > ancho_max) return null;
    const prueba = actual ? `${actual} ${palabra}` : palabra;
    if (medir(prueba, letra_px) <= ancho_max) actual = prueba;
    else {
      lineas.push(actual);
      actual = palabra;
    }
  }
  lineas.push(actual);
  return lineas;
}
// ajustarTexto(medir, texto, opciones) -> { cabe, letra_px, lineas, ancho, alto }
export function ajustarTexto(medir, texto, opciones = {}) {
  const { ancho_max, alto_max = Infinity, letra_max,
          letra_min = 24, lineas_max = 3, interlineado = 1.15, paso = 2 } = opciones;
  if (!texto || !texto.trim()) throw new Error("texto vacío");
  const candidato = (letra_px) => {
    const partidas = partir(medir, texto, ancho_max, letra_px);
    const lineas = partidas ?? [texto.trim()];
    const alto = lineas.length * letra_px * interlineado;
    const ancho = Math.max(...lineas.map((l) => medir(l, letra_px)));
    // una palabra sola mas ancha que el marco hace que este tamano no sirva
    const cabe = partidas !== null && lineas.length <= lineas_max && alto <= alto_max;
    return { cabe, letra_px, lineas, ancho, alto };
  };
  for (let letra_px = letra_max; letra_px >= letra_min; letra_px -= paso) {
    const ajuste = candidato(letra_px);
    if (ajuste.cabe) return ajuste;
  }
  return candidato(letra_min); // ninguno sirve: la pagina lo nota y acorta el texto
}
// cajaTexto(ajuste, x, y, opciones) -> { x, y, w, h }; y es siempre el borde de arriba
export function cajaTexto(ajuste, x, y, { relleno_x = 0, relleno_y = 0, alinear = "centro" } = {}) {
  const w = ajuste.ancho + 2 * relleno_x;
  return { x: alinear === "centro" ? x - w / 2 : x, y, w, h: ajuste.alto + 2 * relleno_y };
}
// dibujarTexto(g, ajuste, caja, opciones): las lineas dentro de la caja
export function dibujarTexto(g, ajuste, caja, opciones = {}) {
  const { fuente, peso = 700, color = "#000000", alinear = "centro",
          relleno_x = 0, relleno_y = 0 } = opciones;
  // el interlineado con que se midio, para que las lineas caigan donde dice el alto
  const interlineado = ajuste.alto / (ajuste.lineas.length * ajuste.letra_px);
  const centrado = alinear === "centro";
  g.save();
  g.font = `${peso} ${ajuste.letra_px}px "${fuente}"`;
  g.fillStyle = color;
  g.textBaseline = "top";
  g.textAlign = centrado ? "center" : "left";
  const x = centrado ? caja.x + caja.w / 2 : caja.x + relleno_x;
  ajuste.lineas.forEach((linea, k) => {
    g.fillText(linea, x, caja.y + relleno_y + k * ajuste.letra_px * interlineado);
  });
  g.restore();
}
