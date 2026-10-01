import type {ReactNode} from 'react';
import {AbsoluteFill, useCurrentFrame, useVideoConfig} from 'remotion';
import {type Estilo} from '../../estilo';
import {avance} from '../../logica/animacion';

export type PropsEntradaDesenfoque = {
  estilo: Estilo;
  /** Lo que entra con desenfoque: la capa de video o la imagen completa. Va como prop, no como children (como en `Lienzo`). */
  hijos: ReactNode;
};

// ponytail: los tokens que este componente usa, declarados acá porque estilo.ts
// solo nombra los de los componentes anteriores; si otro los necesita, subirlos a Estilo.
type TokensAnim = {entrada_video: {desenfoque_s: number}};

/** Desenfoque de entrada (EDITING_STYLE.md §3, HOOK): 20 px -> nítido desde el cuadro 0. */
const DESENFOQUE_PX = 20;

export const EntradaDesenfoque = ({estilo, hijos}: PropsEntradaDesenfoque) => {
  const frame = useCurrentFrame();
  const {fps, width} = useVideoConfig();
  const {desenfoque_s} = (estilo.animacion as unknown as TokensAnim).entrada_video;
  const desenfoque = DESENFOQUE_PX * (1 - avance(frame / fps, 0, desenfoque_s));
  // Mientras está borrosa, la capa se agranda lo justo para que el borde no se oscurezca:
  // el desenfoque tira del fondo oscuro hacia adentro. (En Chromium `blur(Npx)` usa
  // desviación = N, así que el borde oscuro llega a ~2×N: hace falta 2×N por lado.)
  const escala = 1 + (4 * desenfoque) / width;

  return (
    <AbsoluteFill style={{filter: `blur(${desenfoque}px)`, transform: `scale(${escala})`}}>{hijos}</AbsoluteFill>
  );
};
