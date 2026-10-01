import type {ReactNode} from 'react';
import {AbsoluteFill, useCurrentFrame, useVideoConfig} from 'remotion';
import {type Estilo} from '../../estilo';

export type PropsTransicionLuz = {
  estilo: Estilo;
  /** Segundo del corte: antes se ve `antes`, desde ahí `despues`. */
  centro_s: number;
  antes: ReactNode;
  despues: ReactNode;
};

type TokensAnim = {transicion_luz: {s: number}};

/** Radio de las manchas de luz. */
const RADIO_PX = 900;
/** Alpha del velo blanco en el centro de la luz: casi blanco, no blanco puro. */
const VELO_BLANCO = 0.9;

/**
 * Transición de luz (EDITING_STYLE.md §8): corte seco a `despues` en `centro_s`, con
 * manchas de luz cálidas (`acento_principal`) y blanco encima, mezcla `screen`, que suben
 * hasta casi blanco en `centro_s` y bajan; fuera de la ventana la capa de luz no existe.
 */
export const TransicionLuz = ({estilo, centro_s, antes, despues}: PropsTransicionLuz) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps;
  const {s} = (estilo.animacion as unknown as TokensAnim).transicion_luz;
  // 1 en el centro de la luz, 0 en los bordes de la ventana (y menos, fuera).
  const intensidad = 1 - Math.abs(t - centro_s) / (s / 2);
  const acento = estilo.colores.acento_principal;

  return (
    <AbsoluteFill>
      {t < centro_s ? antes : despues}
      {intensidad > 0 ? (
        <AbsoluteFill
          style={{
            mixBlendMode: 'screen',
            opacity: intensidad,
            // En CSS la PRIMERA capa de fondo va arriba: el velo blanco tapa a las manchas
            // y deja pasar un resto de su color (cálido, no blanco puro).
            background: [
              `linear-gradient(rgba(255,255,255,${VELO_BLANCO}), rgba(255,255,255,${VELO_BLANCO}))`,
              `radial-gradient(circle ${RADIO_PX}px at 30% 35%, ${acento} 0%, rgba(0,0,0,0) 70%)`,
              `radial-gradient(circle ${RADIO_PX}px at 72% 62%, #FFFFFF 0%, rgba(0,0,0,0) 70%)`,
              `radial-gradient(circle ${RADIO_PX}px at 50% 88%, ${acento} 0%, rgba(0,0,0,0) 70%)`,
            ].join(','),
          }}
        />
      ) : null}
    </AbsoluteFill>
  );
};
