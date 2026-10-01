import type {ReactNode} from 'react';
import {useCurrentFrame, useVideoConfig} from 'remotion';
import {type Estilo} from '../../estilo';
import {escalaPop, opacidadPop} from '../../logica/animacion';

export type PropsPop = {
  estilo: Estilo;
  /** Segundo en que el elemento aparece. */
  inicio_s: number;
  hijos: ReactNode;
};

type TokensAnim = {pop: {s: number; escala_max: number}};

/** Pop con rebote (EDITING_STYLE.md §7): crece 0 → escala_max → 1. */
export const Pop = ({estilo, inicio_s, hijos}: PropsPop) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps;
  const {s, escala_max} = (estilo.animacion as unknown as TokensAnim).pop;

  return (
    <div
      style={{
        display: 'inline-block',
        opacity: opacidadPop(t, inicio_s, s),
        transform: `scale(${escalaPop(t, inicio_s, s, escala_max)})`,
      }}
    >
      {hijos}
    </div>
  );
};
