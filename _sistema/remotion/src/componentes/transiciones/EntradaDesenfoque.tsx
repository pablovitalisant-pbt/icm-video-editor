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
  const {fps} = useVideoConfig();
  const {desenfoque_s} = (estilo.animacion as unknown as TokensAnim).entrada_video;
  const desenfoque = DESENFOQUE_PX * (1 - avance(frame / fps, 0, desenfoque_s));

  return <AbsoluteFill style={{filter: `blur(${desenfoque}px)`}}>{hijos}</AbsoluteFill>;
};
