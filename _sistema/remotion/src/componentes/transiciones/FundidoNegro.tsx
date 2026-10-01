import {AbsoluteFill, useCurrentFrame, useVideoConfig} from 'remotion';
import {type Estilo} from '../../estilo';
import {avance, freno} from '../../logica/animacion';

export type PropsFundidoNegro = {
  estilo: Estilo;
  /** Segundo en que termina el video. */
  fin_s: number;
};

type TokensAnim = {fundido_final: {s: number}};

/** Negro puro, no `fondo_oscuro`: el video termina apagado del todo (EDITING_STYLE.md §8). */
const NEGRO = '#000000';

/** Fundido de cierre (EDITING_STYLE.md §8): negro 0 -> 1 en los últimos `fundido_final.s`. */
export const FundidoNegro = ({estilo, fin_s}: PropsFundidoNegro) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps;
  const {s} = (estilo.animacion as unknown as TokensAnim).fundido_final;

  if (t < fin_s - s) {
    return null;
  }
  // ponytail: `freno` y no una recta: el último cuadro del video queda 1/30 s antes de
  // `fin_s`, y con recta todavía estaría al 92 % (gris). El contrato no fija la curva.
  return <AbsoluteFill style={{backgroundColor: NEGRO, opacity: freno(avance(t, fin_s - s, s))}} />;
};
