import {AbsoluteFill, interpolate, useCurrentFrame, useVideoConfig} from 'remotion';
import {type Estilo} from '../estilo';
import {caber} from '../logica/caber';
import {formatear, valorEn} from '../logica/contador';

export type PropsContador = {
  estilo: Estilo;
  formato: 'reel';
  /** Cifra final, ≥ 0. */
  valor: number;
  /** Segundo en que entra el contador. */
  inicio_s: number;
  /** Segundo en que el contador entero se va. */
  salida_s: number;
  /** Delante de la cifra, pegado (ej. "$"). */
  prefijo?: string;
  /** Detrás de la cifra, pegado (ej. " M"). */
  sufijo?: string;
  /** Debajo de la cifra, en acento; si no viene, no se dibuja. */
  etiqueta?: string;
  decimales?: number;
};

// ponytail: los tokens que este componente usa, declarados acá porque estilo.ts (S-010)
// solo nombra los que usaba Prueba; si un tercer componente los necesita, subirlos a Estilo.
type Tokens = {
  contador: {cifra_px: number; etiqueta_px: number; centro_y: number};
  zona_segura: {x0: number; x1: number};
  frase_clave: {sombra: {color: string; desenfoque_px: number}};
};

type TokensAnim = {
  contador: {entrada_desenfoque_s: number; conteo_s: number};
  salida_frase: {cuadros: number; desenfoque_px: number};
};

/** Ancho de un texto en px, con la fuente del estilo ya cargada en el navegador. */
const medir = (texto: string, familia: string, peso: number, tamano: number): number => {
  const ctx = document.createElement('canvas').getContext('2d')!;
  ctx.font = `${peso} ${tamano}px ${familia}`;
  return ctx.measureText(texto).width;
};

/** El contador del estilo (EDITING_STYLE.md §6): la cifra cuenta hasta el valor dicho. */
export const Contador = ({
  estilo,
  formato,
  valor,
  inicio_s,
  salida_s,
  prefijo = '',
  sufijo = '',
  etiqueta,
  decimales = 0,
}: PropsContador) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const tokens = estilo.formatos[formato] as unknown as Tokens;
  const anim = estilo.animacion as unknown as TokensAnim;
  const nums = estilo.numeros as unknown as {separador_miles: string; separador_decimal: string};

  const t = frame / fps;
  const entrada = interpolate(
    t,
    [inicio_s, inicio_s + anim.contador.entrada_desenfoque_s],
    [0, 1],
    {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'}
  );
  const texto =
    prefijo +
    formatear(valorEn(t, valor, inicio_s, anim.contador.conteo_s), decimales, nums.separador_miles, nums.separador_decimal) +
    sufijo;

  // Ancho de la zona segura (x0-x1): si la cifra no entra, se achica (piso 70 %).
  const ancho_max = tokens.zona_segura.x1 - tokens.zona_segura.x0;
  const familia = estilo.tipografias.titulos.familia;
  const peso = estilo.tipografias.titulos.peso;
  const natural = medir(texto, familia, peso, tokens.contador.cifra_px);
  const cifra_px = Math.floor(caber(natural, ancho_max, tokens.contador.cifra_px));

  const salidaFrame = salida_s * fps;
  const visible = interpolate(frame, [salidaFrame, salidaFrame + anim.salida_frase.cuadros], [1, 0], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });

  return (
    <AbsoluteFill
      style={{
        opacity: visible * entrada,
        filter: visible < 1 ? `blur(${(1 - visible) * anim.salida_frase.desenfoque_px}px)` : undefined,
      }}
    >
      <div
        style={{
          position: 'absolute',
          left: 0,
          top: tokens.contador.centro_y,
          width: '100%',
          transform: 'translateY(-50%)',
          textAlign: 'center',
          fontFamily: familia,
          fontWeight: peso,
          fontSize: cifra_px,
          lineHeight: `${cifra_px}px`,
          color: estilo.colores.texto_sobre_oscuro,
          whiteSpace: 'nowrap',
          textShadow: `${tokens.frase_clave.sombra.color} 0 0 ${tokens.frase_clave.sombra.desenfoque_px}px`,
        }}
      >
        {texto}
      </div>
      {etiqueta ? (
        <div
          style={{
            position: 'absolute',
            left: 0,
            top: tokens.contador.centro_y + cifra_px / 2 + 0.2 * cifra_px,
            width: '100%',
            textAlign: 'center',
            fontFamily: familia,
            fontWeight: peso,
            fontSize: tokens.contador.etiqueta_px,
            lineHeight: `${tokens.contador.etiqueta_px}px`,
            color: estilo.colores.acento_principal,
            textTransform: 'uppercase',
            whiteSpace: 'nowrap',
          }}
        >
          {etiqueta}
        </div>
      ) : null}
    </AbsoluteFill>
  );
};
