import type {ReactNode} from 'react';
import {AbsoluteFill, useCurrentFrame, useVideoConfig} from 'remotion';
import {type Estilo} from '../../estilo';
import {escalaAsentamiento} from '../../logica/animacion';

export type PropsLienzo = {
  estilo: Estilo;
  /** Segundo en que el lienzo se asienta. */
  inicio_s: number;
  fondo: 'oscuro' | 'claro';
  hijos: ReactNode;
};

// ponytail: los tokens que este componente usa, declarados acá porque estilo.ts (S-010)
// solo nombra los que usaba Prueba; si un tercer componente los necesita, subirlos a Estilo.
type TokensAnim = {asentamiento: {escala_inicial: number; s: number}};

/** Lienzo a pantalla completa (EDITING_STYLE.md §7): el fondo está y el contenido se asienta. */
export const Lienzo = ({estilo, inicio_s, fondo, hijos}: PropsLienzo) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps;
  const asentamiento = (estilo.animacion as unknown as TokensAnim).asentamiento;

  return (
    <AbsoluteFill style={{backgroundColor: estilo.colores['fondo_' + fondo]}}>
      <AbsoluteFill
        style={{
          opacity: t < inicio_s ? 0 : 1,
          transform: `scale(${escalaAsentamiento(t, inicio_s, asentamiento.s, asentamiento.escala_inicial)})`,
        }}
      >
        {hijos}
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
