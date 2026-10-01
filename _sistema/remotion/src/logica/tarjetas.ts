/**
 * Tratamiento "tarjetas" (S-040): lógica pura, sin React ni DOM, para poder probarla
 * con `node` (type stripping). Devuelve objetos de estilo CSS en camelCase, como los
 * quiere React; el componente les agrega lo tipográfico.
 */
import type {Estilo} from '../estilo';

export type Nivel = 'titulos' | 'texto';
export type EstiloCSS = Record<string, string | number>;

type Tarjetas = {
  radio_px: number;
  borde_px: number;
  sombra_px: number;
  relleno_titulos_px: number[];
  relleno_texto_px: number[];
  giros_deg: number[];
  pildora: {radio_px: number; relleno_px: number[]; giro_deg: number};
};

// La anotación explícita es la que hace que TypeScript entienda que no vuelve (y achique el tipo).
const falta: (ruta: string) => never = (ruta) => {
  throw new Error(`Falta el token "${ruta}" del estilo`);
};

const color = (estilo: Estilo, nombre: string): string => {
  const valor = estilo.colores[nombre];
  if (valor === undefined) {
    falta(`colores.${nombre}`);
  }
  return valor;
};

/** Los tokens de `formatos.<formato>.tarjetas`; si no están, el error nombra la ruta. */
export const tarjetasDe = (estilo: Estilo, formato: string): Tarjetas => {
  const reel = estilo.formatos[formato] as {tarjetas?: Tarjetas} | undefined;
  const tarjetas = reel?.tarjetas;
  if (tarjetas === undefined) {
    falta(`formatos.${formato}.tarjetas`);
  }
  return tarjetas;
};

/** "tarjetas" solo si el estilo lo dice; cualquier otra cosa (o nada) es "texto". */
export const tratamiento = (estilo: Estilo): 'tarjetas' | 'texto' =>
  estilo.tratamiento_graficos === 'tarjetas' ? 'tarjetas' : 'texto';

const rellenoDe = (t: Tarjetas, nivel: Nivel): number[] =>
  nivel === 'titulos' ? t.relleno_titulos_px : t.relleno_texto_px;

const rellenoCSS = (r: number[]): string => `${r[0]}px ${r[1]}px ${r[2]}px ${r[3]}px`;

/**
 * La tarjeta de fondo claro (o de acento, con `acento`), con borde y sombra dura en
 * fondo_oscuro. `i` elige el giro de `giros_deg` (rotando); sin `i`, sin giro.
 */
export const estiloTarjeta = (
  estilo: Estilo,
  formato: string,
  {acento = false, nivel, i}: {acento?: boolean; nivel: Nivel; i?: number}
): EstiloCSS => {
  const t = tarjetasDe(estilo, formato);
  const tarjeta: EstiloCSS = {
    padding: rellenoCSS(rellenoDe(t, nivel)),
    backgroundColor: color(estilo, acento ? 'acento_principal' : 'fondo_claro'),
    color: color(estilo, acento ? 'texto_sobre_acento' : 'texto_sobre_claro'),
    border: `${t.borde_px}px solid ${color(estilo, 'fondo_oscuro')}`,
    borderRadius: t.radio_px,
    boxShadow: `${t.sombra_px}px ${t.sombra_px}px 0 ${color(estilo, 'fondo_oscuro')}`,
    boxSizing: 'border-box',
  };
  return i === undefined ? tarjeta : {...tarjeta, transform: `rotate(${t.giros_deg[i % t.giros_deg.length]}deg)`};
};

/** La píldora oscura del logo (`tarjetas.pildora`), con su giro propio. */
export const estiloPildora = (estilo: Estilo, formato: string): EstiloCSS => {
  const p = tarjetasDe(estilo, formato).pildora;
  return {
    backgroundColor: color(estilo, 'fondo_oscuro'),
    color: color(estilo, 'texto_sobre_oscuro'),
    borderRadius: p.radio_px,
    padding: `${p.relleno_px[0]}px ${p.relleno_px[1]}px`,
    transform: `rotate(${p.giro_deg}deg)`,
  };
};

/** La tarjeta de lo descartado (ANTES): colores apagado_*, borde punteado, sin sombra ni giro. */
export const estiloApagado = (estilo: Estilo, formato: string, nivel: Nivel): EstiloCSS => {
  const t = tarjetasDe(estilo, formato);
  return {
    padding: rellenoCSS(rellenoDe(t, nivel)),
    backgroundColor: color(estilo, 'apagado_fondo'),
    color: color(estilo, 'apagado_texto'),
    border: `${t.borde_px}px dashed ${color(estilo, 'apagado_borde')}`,
    borderRadius: t.radio_px,
    boxSizing: 'border-box',
  };
};
