/**
 * Tipos y validacion del plan de montaje (S-029). Puro, sin React.
 * Los tiempos son los de la composicion (segundos absolutos, D-... "ningun componente
 * se mete dentro de un Sequence"): el plan no reinicia el reloj en ningun lado.
 */

import type {Estilo} from '../estilo';
import type {Corte} from '../componentes/persona/Encuadre';

/** Donde va una capa que no se posiciona sola (S-038): caja en px y alineacion adentro. */
export type Caja = {
  x: number;
  y: number;
  ancho: number;
  alto: number;
  /** Alineacion horizontal del contenido en la caja; "centro" por defecto. */
  alinear?: 'centro' | 'izquierda' | 'derecha';
  /** Alineacion vertical del contenido en la caja; "centro" por defecto. */
  vertical?: 'centro' | 'arriba' | 'abajo';
};

/** Una capa de graficos o texto, con su ventana de tiempo y las props del componente. */
export type Capa = {
  componente: string;
  desde_s: number;
  hasta_s: number;
  props: Record<string, unknown>;
  /** Sin `caja`, la capa se dibuja como siempre (cada componente se ubica a su modo). */
  caja?: Caja;
};

/** Panel del estilo (S-018): reemplaza a la persona a pantalla completa y lleva sus capas. */
export type Panel = {
  desde_s: number;
  hasta_s: number;
  capas: Capa[];
  /** Altura de los ojos de la persona, medida por el bloque B en el raw. */
  persona_ojos_y?: number;
};

export type Zoom = {inicio_s: number; hasta_s: number; origen_y: number};

/** S-119: un zoom repetido (A-041); `escala` ya resuelta por el plan, no es un token. */
export type ZoomN = {
  inicio_s: number;
  hasta_s: number;
  origen_y: number;
  escala: number;
  tipo: 'suave' | 'golpe';
};

/** S-119: un movimiento de camara sobre la persona. */
export type Camara = {
  tipo: 'empuje' | 'paneo' | 'temblor';
  desde_s: number;
  hasta_s: number;
  intensidad: number;
  direccion: 'izquierda' | 'derecha';
  origen_y: number;
};

/** S-120: una transición entre bloques; su centro es el corte que tapa (A-041). */
export type Transicion = {
  tipo: 'destello' | 'fundido_negro' | 'desenfoque' | 'zoom' | 'barrido';
  centro_s: number;
  dur_s: number;
  direccion: 'izquierda' | 'derecha';
};

/** S-154: una ventana de b-roll a pantalla completa (A-050). */
export type Broll = {src: string; desde_s: number; hasta_s: number};

export const TIPOS_ZOOM = new Set(['suave', 'golpe']);
export const TIPOS_CAMARA = new Set(['empuje', 'paneo', 'temblor']);
export const DIRECCIONES = new Set(['izquierda', 'derecha']);
export const TIPOS_TRANSICION = new Set(['destello', 'fundido_negro', 'desenfoque', 'zoom', 'barrido']);
/** La luz ocupa `centro_s ± esto` para el piso de pisados (S-120). */
const LUZ_VENTANA_S = 0.3;

export type Plan = {
  estilo: Estilo;
  formato: 'reel';
  video: {archivo: string; duracion_s: number};
  /** Si viene, el video va muteado y suena este archivo (la mezcla de B11). */
  audio: {archivo: string} | null;
  encuadre: {origen_y: number; cortes: Corte[]};
  /** Zoom de enfasis que vuelve seco en `hasta_s` (es un corte, no un desfase). */
  zoom: Zoom | null;
  /** S-119: zooms repetidos y movimientos de camara; sin ellos el plan viejo vale igual. */
  zooms?: ZoomN[];
  camara?: Camara[];
  /** S-120: transiciones entre bloques; sin la clave, ninguna. */
  transiciones?: Transicion[];
  /** S-154: ventanas de b-roll; sin la clave, ninguna. */
  broll?: Broll[];
  paneles: Panel[];
  capas: Capa[];
  luz: {centro_s: number} | null;
  fundido: {fin_s: number} | null;
  entrada_desenfoque: boolean;
  /** S-046: render de control sin ningun grafico (solo la persona), para medir si la tapan. */
  solo_persona?: boolean;
};

/** Los componentes que el Montaje sabe dibujar (registro explicito, EDITING_STYLE.md). */
export const COMPONENTES = [
  'FraseClave',
  'Contador',
  'Lienzo',
  'MaquinaEscribir',
  'Pop',
  'Escalonado',
  'Brillo',
  'Marca',
  'Lista',
  'Flujo',
  'DosColumnas',
  'TarjetaTitulo',
  'RotuloEnlace',
] as const;

/** Los que reciben hijos: `props.hijos` es otra lista de capas, armada igual. */
export const CON_HIJOS = new Set(['Lienzo', 'Pop', 'Escalonado']);

const cuantos = (x: unknown): number => (Array.isArray(x) ? x.length : x ? 1 : 0);

// ponytail: hoy solo hay perfil reel (A-013); el lienzo de la caja es el de la composicion.
const LIENZO = {ancho: 1080, alto: 1920};

/** Valida la `caja` de una capa (S-038): numeros, ancho/alto > 0 y dentro del lienzo. */
const validarCaja = (caja: Caja | undefined, quien: string): void => {
  if (!caja) {
    return;
  }
  for (const k of ['x', 'y', 'ancho', 'alto'] as const) {
    if (typeof caja[k] !== 'number' || Number.isNaN(caja[k])) {
      throw new Error(`plan: ${quien}: caja.${k} no es un numero (${caja[k]})`);
    }
  }
  if (!(caja.ancho > 0)) {
    throw new Error(`plan: ${quien}: caja.ancho no es mayor que 0 (${caja.ancho})`);
  }
  if (!(caja.alto > 0)) {
    throw new Error(`plan: ${quien}: caja.alto no es mayor que 0 (${caja.alto})`);
  }
  if (caja.x < 0 || caja.y < 0 || caja.x + caja.ancho > LIENZO.ancho || caja.y + caja.alto > LIENZO.alto) {
    throw new Error(
      `plan: ${quien}: caja [${caja.x}, ${caja.y}, ${caja.ancho}x${caja.alto}] fuera de ${LIENZO.ancho}x${LIENZO.alto}`,
    );
  }
};

/** Valida una capa (y sus hijas). Falla nombrando la capa: indice y componente. */
export const validarCapa = (capa: Capa, i: number, duracion: number, donde = 'capa'): void => {
  const quien = `${donde} ${i} (${capa?.componente ?? 'sin componente'})`;
  if (!(COMPONENTES as readonly string[]).includes(capa?.componente)) {
    throw new Error(`plan: ${quien}: componente desconocido`);
  }
  validarCaja(capa.caja, quien);
  if (!(capa.hasta_s > capa.desde_s)) {
    throw new Error(`plan: ${quien}: hasta_s (${capa.hasta_s}) no es mayor que desde_s (${capa.desde_s})`);
  }
  if (capa.desde_s < 0 || capa.hasta_s > duracion) {
    throw new Error(`plan: ${quien}: ventana [${capa.desde_s}, ${capa.hasta_s}] fuera de [0, ${duracion}]`);
  }
  if (CON_HIJOS.has(capa.componente)) {
    const hijos = (capa.props?.hijos ?? []) as Capa[];
    hijos.forEach((hijo, j) => validarCapa(hijo, j, duracion, `${quien} > hijos`));
  }
};

/** Un numero dentro de [bajo, alto], o error nombrando la regla (S-119). */
const enRango = (v: unknown, bajo: number, alto: number, quien: string, que: string): void => {
  if (typeof v !== 'number' || Number.isNaN(v) || v < bajo || v > alto) {
    throw new Error(`plan: ${quien}: ${que} ${v} fuera de [${bajo}, ${alto}]`);
  }
};

/** Dos ventanas que se solapan no tienen sentido: la de arriba gana y esto avisa (S-119). */
const pisados = (ventanas: [string, number, number][], quien: string): void => {
  const orden = [...ventanas].sort((a, b) => a[1] - b[1]);
  for (let i = 1; i < orden.length; i++) {
    const [antes, ahora] = [orden[i - 1], orden[i]];
    if (ahora[1] < antes[2]) {
      throw new Error(`plan: los ${quien} se pisan (${antes[1]}-${antes[2]} y ${ahora[1]}-${ahora[2]})`);
    }
  }
};

/** Valida los zooms de `plan.zooms` y los movimientos de `plan.camara` (S-119). */
export const validarMovimientos = (plan: Plan): void => {
  (plan.zooms ?? []).forEach((z, i) => {
    const quien = `zoom ${i}`;
    if (!TIPOS_ZOOM.has(z.tipo)) {
      throw new Error(`plan: ${quien}: tipo desconocido (${z.tipo})`);
    }
    enRango(z.escala, 1, 1.6, quien, 'escala');
    enRango(z.origen_y, 0, 1, quien, 'origen_y');
    if (!(z.hasta_s > z.inicio_s)) {
      throw new Error(`plan: ${quien}: hasta_s (${z.hasta_s}) no es mayor que inicio_s (${z.inicio_s})`);
    }
  });
  (plan.camara ?? []).forEach((c, i) => {
    const quien = `camara ${i}`;
    if (!TIPOS_CAMARA.has(c.tipo)) {
      throw new Error(`plan: ${quien}: tipo desconocido (${c.tipo})`);
    }
    if (!DIRECCIONES.has(c.direccion)) {
      throw new Error(`plan: ${quien}: direccion desconocida (${c.direccion})`);
    }
    enRango(c.intensidad, 0, 1, quien, 'intensidad');
    enRango(c.origen_y, 0, 1, quien, 'origen_y');
    if (!(c.hasta_s > c.desde_s)) {
      throw new Error(`plan: ${quien}: hasta_s (${c.hasta_s}) no es mayor que desde_s (${c.desde_s})`);
    }
  });
  // El `zoom` de siempre cuenta para el piso: dos zooms vigentes a la vez no tienen sentido.
  const ventanas: [string, number, number][] = (plan.zooms ?? []).map(
    (z, i) => [`zoom ${i}`, z.inicio_s, z.hasta_s],
  );
  if (plan.zoom) ventanas.push(['zoom', plan.zoom.inicio_s, plan.zoom.hasta_s]);
  pisados(ventanas, 'zooms');
  pisados((plan.camara ?? []).map((c, i) => [`camara ${i}`, c.desde_s, c.hasta_s]), 'camaras');
};

/** Valida las ventanas de b-roll de `plan.broll` (S-154): forma y dentro del video. */
export const validarBroll = (plan: Plan): void => {
  (plan.broll ?? []).forEach((b, i) => {
    const quien = `broll ${i} (${b?.src ?? 'sin src'})`;
    if (typeof b?.src !== 'string' || !b.src) {
      throw new Error(`plan: ${quien}: src no es un texto`);
    }
    for (const k of ['desde_s', 'hasta_s'] as const) {
      if (typeof b[k] !== 'number' || Number.isNaN(b[k])) {
        throw new Error(`plan: ${quien}: ${k} no es un numero (${b[k]})`);
      }
    }
    if (!(b.hasta_s > b.desde_s)) {
      throw new Error(`plan: ${quien}: hasta_s (${b.hasta_s}) no es mayor que desde_s (${b.desde_s})`);
    }
    if (b.desde_s < 0 || b.hasta_s > plan.video.duracion_s) {
      throw new Error(`plan: ${quien}: ventana [${b.desde_s}, ${b.hasta_s}] fuera de [0, ${plan.video.duracion_s}]`);
    }
  });
};

/** Valida las transiciones de `plan.transiciones` (S-120), contando la luz. */
export const validarTransiciones = (plan: Plan): void => {
  const duracion = plan.video.duracion_s;
  (plan.transiciones ?? []).forEach((tr, i) => {
    const quien = `transicion ${i}`;
    if (!TIPOS_TRANSICION.has(tr.tipo)) {
      throw new Error(`plan: ${quien}: tipo desconocido (${tr.tipo})`);
    }
    if (!DIRECCIONES.has(tr.direccion)) {
      throw new Error(`plan: ${quien}: direccion desconocida (${tr.direccion})`);
    }
    enRango(tr.dur_s, 0.1, 1, quien, 'dur_s');
    const d = tr.dur_s / 2;
    if (tr.centro_s - d < 0 || tr.centro_s + d > duracion) {
      throw new Error(`plan: ${quien}: ventana [${tr.centro_s - d}, ${tr.centro_s + d}] fuera de [0, ${duracion}]`);
    }
  });
  const ventanas: [string, number, number][] = (plan.transiciones ?? []).map((tr, i) => [
    `transicion ${i}`,
    tr.centro_s - tr.dur_s / 2,
    tr.centro_s + tr.dur_s / 2,
  ]);
  if (plan.luz) ventanas.push(['luz', plan.luz.centro_s - LUZ_VENTANA_S, plan.luz.centro_s + LUZ_VENTANA_S]);
  pisados(ventanas, 'transiciones');
};

/** Valida el plan entero antes de dibujar. La llama el Montaje; si falla, el render no sale. */
export const validar = (plan: Plan): void => {
  const duracion = plan.video.duracion_s;
  plan.capas.forEach((capa, i) => validarCapa(capa, i, duracion));
  plan.paneles.forEach((panel, i) => {
    panel.capas.forEach((capa, j) => validarCapa(capa, j, duracion, `panel ${i} capa`));
  });

  const orden = [...plan.paneles].sort((a, b) => a.desde_s - b.desde_s);
  for (let i = 1; i < orden.length; i++) {
    if (orden[i].desde_s < orden[i - 1].hasta_s) {
      throw new Error(`plan: los paneles se pisan (${orden[i - 1].desde_s}-${orden[i - 1].hasta_s} y ${orden[i].desde_s}-${orden[i].hasta_s})`);
    }
  }
  if (cuantos(plan.zoom) > 1) {
    throw new Error(`plan: mas de un zoom (${cuantos(plan.zoom)})`);
  }
  if (cuantos(plan.luz) > 1) {
    throw new Error(`plan: mas de una luz (${cuantos(plan.luz)})`);
  }
  validarMovimientos(plan);
  validarTransiciones(plan);
  validarBroll(plan);
};
