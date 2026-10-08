import type {ReactNode} from 'react';
import {AbsoluteFill, useCurrentFrame, useVideoConfig} from 'remotion';
import {type Estilo} from '../../estilo';
import {avance, freno} from '../../logica/animacion';
import {ORIGEN_Y_POR_DEFECTO, origenSeguro} from './Encuadre';
import type {Camara, ZoomN} from '../../logica/plan';

type TokensAnim = {zoom_enfasis: {escala_final: number; s: number}};

// S-119: las constantes del contrato (px de la composición de 1080 de ancho).
const EMPUJE = 0.08;
const PANEO_PX = 40;
const TEMBLOR_PX = 6;
const TEMBLOR_GRADOS = 0.3;
const LIENZO_ANCHO = 1080;

/** Un seno de `hz` Hz con su fase (0..1), función de `t`: temblor sin azar ni estado. */
const seno = (hz: number, fase: number, t: number): number => Math.sin(2 * Math.PI * (hz * t + fase));

/**
 * Los movimientos de la persona (S-119): los zooms repetidos (secos como un corte, o de 1 a
 * `escala` con la curva del énfasis) y la cámara (empuje, paneo, temblor). Todo es función de
 * `t`: el mismo cuadro da siempre la misma imagen. Va debajo de `Encuadre`, así que las
 * escalas se multiplican. Nunca baja de 1 y la escala cubre el desplazamiento, así que no
 * deja bordes vacíos.
 */
export const Movimiento = ({estilo, zooms = [], camara = [], hijos}: {
  estilo: Estilo;
  zooms?: ZoomN[];
  camara?: Camara[];
  hijos: ReactNode;
}) => {
  const t = useCurrentFrame() / useVideoConfig().fps;
  const {s} = (estilo.animacion as unknown as TokensAnim).zoom_enfasis;

  const zoom = zooms.find((z) => t >= z.inicio_s && t < z.hasta_s);
  const mov = camara.find((c) => t >= c.desde_s && t < c.hasta_s);
  // El zoom manda su origen (los ojos); sin zoom, el del movimiento.
  const origen_y = zoom ? zoom.origen_y : mov?.origen_y ?? ORIGEN_Y_POR_DEFECTO;
  if (zoom || mov) origenSeguro(origen_y, 'Movimiento');

  let escala = 1;
  if (zoom) {
    escala = zoom.tipo === 'golpe' ? zoom.escala
      : 1 + (zoom.escala - 1) * freno(avance(t, zoom.inicio_s, s));
  }

  let x = 0;
  let y = 0;
  let giro = 0;
  if (mov) {
    const u = (t - mov.desde_s) / (mov.hasta_s - mov.desde_s);
    if (mov.tipo === 'empuje') {
      escala *= 1 + EMPUJE * mov.intensidad * u;
    } else if (mov.tipo === 'paneo') {
      const a = PANEO_PX * mov.intensidad;
      x = (u - 0.5) * 2 * a * (mov.direccion === 'izquierda' ? -1 : 1);
      escala *= 1 + (2 * a) / LIENZO_ANCHO;
    } else {
      const a = TEMBLOR_PX * mov.intensidad;
      x = a * (seno(1.3, 0, t) + seno(2.9, 0.31, t));
      y = a * (seno(1.3, 0.17, t) + seno(2.9, 0.61, t));
      giro = TEMBLOR_GRADOS * mov.intensidad * seno(0.7, 0.23, t);
      escala *= 1 + (2.5 * a) / LIENZO_ANCHO;
    }
  }

  return (
    <AbsoluteFill
      style={{
        transform: `translate(${x}px, ${y}px) scale(${escala}) rotate(${giro}deg)`,
        transformOrigin: `50% ${origen_y * 100}%`,
      }}
    >
      {hijos}
    </AbsoluteFill>
  );
};
