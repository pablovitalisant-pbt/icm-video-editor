import {useCurrentFrame, useVideoConfig} from 'remotion';
import {type Estilo} from '../../estilo';
import {avance} from '../../logica/animacion';

export type PropsBrillo = {
  estilo: Estilo;
  /** Segundo en que arranca el barrido. */
  inicio_s: number;
  /** Rectángulo a señalar, en px de la composición. */
  x: number;
  y: number;
  ancho: number;
  alto: number;
};

type TokensAnim = {brillo: {s: number}};

/** Franja diagonal de luz que cruza un rectángulo para señalarlo (EDITING_STYLE.md §7). */
export const Brillo = ({estilo, inicio_s, x, y, ancho, alto}: PropsBrillo) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const s = (estilo.animacion as unknown as TokensAnim).brillo.s;
  const cruce = avance(frame / fps, inicio_s, s);
  const franja = ancho * 0.3;
  // De fuera del rectángulo a fuera del rectángulo (el skew inclina la franja ~20° de la vertical).
  const desde = -(franja + alto);

  return (
    <div style={{position: 'absolute', left: x, top: y, width: ancho, height: alto, overflow: 'hidden'}}>
      <div
        style={{
          position: 'absolute',
          top: 0,
          bottom: 0,
          width: franja,
          transform: `translateX(${desde + cruce * (ancho + franja - desde)}px) skewX(-20deg)`,
          // `overlay` aclara lo que hay debajo (la tarjeta) sin pintar de gris el fondo oscuro.
          mixBlendMode: 'overlay',
          background:
            'linear-gradient(90deg, rgba(255,255,255,0), rgba(255,255,255,0.55), rgba(255,255,255,0))',
        }}
      />
    </div>
  );
};
