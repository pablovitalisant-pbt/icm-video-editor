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

export type Plan = {
  estilo: Estilo;
  formato: 'reel';
  video: {archivo: string; duracion_s: number};
  /** Si viene, el video va muteado y suena este archivo (la mezcla de B11). */
  audio: {archivo: string} | null;
  encuadre: {origen_y: number; cortes: Corte[]};
  /** Zoom de enfasis que vuelve seco en `hasta_s` (es un corte, no un desfase). */
  zoom: Zoom | null;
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
};
