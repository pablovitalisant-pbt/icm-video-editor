import type {ReactNode} from 'react';
import {AbsoluteFill, useCurrentFrame, useVideoConfig} from 'remotion';
import {type Estilo} from '../../estilo';
import {avance, freno} from '../../logica/animacion';
import {ORIGEN_Y_POR_DEFECTO, origenSeguro} from './Encuadre';

export type PropsZoomEnfasis = {
  estilo: Estilo;
  /** Segundo en que arranca el zoom. */
  inicio_s: number;
  /** Fracción del alto donde se centra la escala (0,35 = la altura de los ojos en reel). */
  origen_y?: number;
  hijos: ReactNode;
};

type TokensAnim = {zoom_enfasis: {escala_final: number; s: number}};

/**
 * Zoom animado de énfasis (EDITING_STYLE.md §17): 1 -> `escala_final` en `s` segundos con
 * freno, y después se queda. Uno por reel como máximo. Anidado dentro de `Encuadre` las
 * escalas se multiplican. Nunca baja de 1, así que no deja bordes vacíos.
 */
export const ZoomEnfasis = ({estilo, inicio_s, origen_y = ORIGEN_Y_POR_DEFECTO, hijos}: PropsZoomEnfasis) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const {escala_final, s} = (estilo.animacion as unknown as TokensAnim).zoom_enfasis;

  origenSeguro(origen_y, 'ZoomEnfasis');
  const escala = 1 + (escala_final - 1) * freno(avance(frame / fps, inicio_s, s));

  return (
    <AbsoluteFill style={{transform: `scale(${escala})`, transformOrigin: `50% ${origen_y * 100}%`}}>
      {hijos}
    </AbsoluteFill>
  );
};
