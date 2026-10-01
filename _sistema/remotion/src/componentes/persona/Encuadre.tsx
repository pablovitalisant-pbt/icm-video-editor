import type {ReactNode} from 'react';
import {AbsoluteFill, useCurrentFrame, useVideoConfig} from 'remotion';
import {type Estilo} from '../../estilo';

/** Corte seco de encuadre (jump cut): a partir de `desde_s`, la escala pasa a `escala`. */
export type Corte = {desde_s: number; escala: number};

export type PropsEncuadre = {
  estilo: Estilo;
  /** Cortes en segundos desde el inicio de la composición; antes del primero, escala 1. */
  cortes: Corte[];
  /** Fracción del alto donde se centra la escala (0,35 = la altura de los ojos en reel). */
  origen_y?: number;
  hijos: ReactNode;
};

type TokensAnim = {jump_cut: {escala_min: number; escala_max: number}};

export const ORIGEN_Y_POR_DEFECTO = 0.35;

/** Escala vigente en `t`: la del último corte ya pasado, 1 antes del primero. */
export const escalaVigente = (t: number, cortes: Corte[]): number =>
  cortes.reduce((escala, corte) => (t >= corte.desde_s ? corte.escala : escala), 1);

/** El origen de la escala tiene que caer dentro del cuadro, o el escalado deja un borde vacío. */
export const origenSeguro = (origen_y: number, quien: string): number => {
  if (!(origen_y >= 0 && origen_y <= 1)) {
    throw new Error(
      `${quien}: origen_y ${origen_y} fuera de [0, 1]: el escalado dejaría un borde vacío`
    );
  }
  return origen_y;
};

/**
 * Jump cut de encuadre (EDITING_STYLE.md §4): reemplaza a la segunda cámara.
 * La escala cambia SECA en cada corte, nunca animada, y se centra en `origen_y`
 * para que los ojos no se muevan. Nunca baja de `escala_min`, así que no deja bordes vacíos.
 */
export const Encuadre = ({estilo, cortes, origen_y = ORIGEN_Y_POR_DEFECTO, hijos}: PropsEncuadre) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const {escala_min, escala_max} = (estilo.animacion as unknown as TokensAnim).jump_cut;

  const escala = escalaVigente(frame / fps, cortes);
  if (escala < escala_min || escala > escala_max) {
    throw new Error(
      `Encuadre: escala ${escala} fuera del rango permitido [${escala_min}, ${escala_max}] (animacion.jump_cut)`
    );
  }
  origenSeguro(origen_y, 'Encuadre');

  return (
    <AbsoluteFill style={{transform: `scale(${escala})`, transformOrigin: `50% ${origen_y * 100}%`}}>
      {hijos}
    </AbsoluteFill>
  );
};
