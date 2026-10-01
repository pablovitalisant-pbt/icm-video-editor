/**
 * Frase clave por golpes (S-041): lógica pura, sin React ni DOM, para poder probarla con
 * `node` (type stripping). Reparte las palabras fuertes en líneas que entran en `ancho_max`
 * y agrupa esas líneas en golpes, para que una frase larga se lea de a poco y no de golpe.
 */
// ponytail: `caber` (S-023) copiada en una línea: importarla de './caber' dejaría el módulo
// con una dependencia en tiempo de ejecución y `node` (type stripping) no resuelve './caber'
// sin extensión, que este tsconfig no permite escribir.
const caber = (natural: number, disponible: number, tamano: number, piso = 0.7): number =>
  natural <= disponible ? tamano : Math.max(piso * tamano, (tamano * disponible) / natural);

/** Una palabra fuerte: su texto, el segundo en que se dice y si lleva la idea (acento). */
export type Palabra = {texto: string; inicio_s: number; acento?: boolean};

export type Tokens = {
  ancho_max: number;
  linea_fuerte_px: number;
  max_palabras_por_linea: number;
  max_lineas_fuertes: number;
  /** Relleno izquierdo + derecho de la tarjeta de títulos. */
  relleno_horizontal_px: number;
  borde_px: number;
};

export type Linea = {palabras: Palabra[]; tamano_px: number; i: number};
export type Golpe = {lineas: Linea[]; inicio_s: number; salida_s: number; acento: number};

/** Ancho de la línea como se lee: en MAYÚSCULAS, con los espacios. */
const ancho = (palabras: Palabra[], medir: (texto: string) => number): number =>
  medir(palabras.map((p) => p.texto.toUpperCase()).join(' '));

/** Reparte las palabras en líneas: por `max_palabras_por_linea` y por ancho (en orden). */
export const armarLineas = (
  palabras: Palabra[],
  tokens: Tokens,
  medir: (texto: string) => number
): Linea[] => {
  const disponible = tokens.ancho_max - tokens.relleno_horizontal_px - 2 * tokens.borde_px;
  const entra = (ps: Palabra[]) => ancho(ps, medir) <= disponible;
  const lineas: Linea[] = [];
  let actual: Palabra[] = [];

  const cierra = () => {
    if (actual.length === 0) return;
    const natural = ancho(actual, medir);
    lineas.push({
      palabras: actual,
      // La línea que se pasa achica (piso 70 %); con varias palabras nunca pasa, porque
      // se cierra antes de agregar la que no entra.
      tamano_px: natural <= disponible ? tokens.linea_fuerte_px : caber(natural, disponible, tokens.linea_fuerte_px),
      i: lineas.length,
    });
    actual = [];
  };

  for (const p of palabras) {
    if (actual.length > 0 && (actual.length >= tokens.max_palabras_por_linea || !entra([...actual, p]))) cierra();
    actual.push(p);
    // Una palabra sola que no cabe va en su propia línea (y esa línea achica).
    if (!entra(actual)) cierra();
  }
  cierra();
  return lineas;
};

/**
 * Agrupa las líneas de a `max_lineas_fuertes`. El golpe k se ve desde el `inicio_s` de su
 * primera palabra hasta el `inicio_s` de la primera palabra del golpe k+1 (cambio seco); el
 * último, hasta `salida_s`. `acento` es el índice (dentro del golpe) de la línea que lleva la
 * idea: la que tiene una palabra con `acento`, o si ninguna, la última.
 */
export const armarGolpes = (
  palabras: Palabra[],
  tokens: Tokens,
  medir: (texto: string) => number,
  salida_s: number
): Golpe[] => {
  const lineas = armarLineas(palabras, tokens, medir);
  const golpes: Golpe[] = [];
  for (let k = 0; k < lineas.length; k += tokens.max_lineas_fuertes) {
    const grupo = lineas.slice(k, k + tokens.max_lineas_fuertes);
    const conAcento = grupo.findIndex((l) => l.palabras.some((p) => p.acento));
    golpes.push({
      lineas: grupo,
      inicio_s: grupo[0].palabras[0].inicio_s,
      salida_s: 0, // se llena abajo
      acento: conAcento === -1 ? grupo.length - 1 : conAcento,
    });
  }
  golpes.forEach((g, k) => {
    g.salida_s = k + 1 < golpes.length ? golpes[k + 1].inicio_s : salida_s;
  });
  return golpes;
};
