import type {ReactNode} from 'react';
import {AbsoluteFill, useCurrentFrame, useVideoConfig} from 'remotion';
import {type Transicion as TransicionPlan} from '../../logica/plan';

/** El barrido mueve el cuadro 0,35 del ancho en el centro de la ventana (v2 §17). */
const BARRIDO_PX = 0.35 * 1080;

type Props = {
  /** Las transiciones del plan; sin ninguna, el cuadro se dibuja tal cual. */
  transiciones?: TransicionPlan[];
  children: ReactNode;
};

/**
 * Las transiciones entre bloques (S-120): destello, fundido a negro, desenfoque, zoom de
 * paso y barrido. Con `d = dur_s/2` y `x = (t − centro_s)/d` (de -1 a 1 dentro de la
 * ventana), `p = 1 − |x|` (0 en los bordes, 1 en el centro). Fuera de toda ventana no
 * envuelve nada: el cuadro es el de siempre (planes viejos incluidos).
 */
export const Transicion = ({transiciones, children}: Props) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps;
  const activa = (transiciones ?? []).find((tr) => Math.abs(t - tr.centro_s) < tr.dur_s / 2);
  if (!activa) {
    return <>{children}</>;
  }
  const d = activa.dur_s / 2;
  const x = (t - activa.centro_s) / d;
  const p = 1 - Math.abs(x);
  const envolver = (estilo: React.CSSProperties): ReactNode => (
    <div style={{width: '100%', height: '100%', ...estilo}}>{children}</div>
  );

  let capa: ReactNode = children;
  let velo: string | null = null;
  let opacidad = 0;
  switch (activa.tipo) {
    case 'destello':
      velo = '#FFFFFF';
      opacidad = 0.85 * p;
      break;
    case 'fundido_negro':
      velo = '#000000';
      opacidad = p;
      break;
    case 'desenfoque':
      capa = envolver({filter: `blur(${24 * p}px)`});
      break;
    case 'zoom':
      capa = envolver({transform: `scale(${1 + 0.15 * p})`, filter: `blur(${6 * p}px)`});
      break;
    case 'barrido': {
      // Antes del centro la imagen se va hacia `direccion`; después entra del otro lado.
      const s = activa.direccion === 'izquierda' ? -1 : 1;
      const px = (x <= 0 ? s : -s) * BARRIDO_PX * p;
      capa = envolver({transform: `translateX(${px}px)`, filter: `blur(${16 * p}px)`});
      break;
    }
  }

  return (
    <AbsoluteFill>
      {capa}
      {velo ? <AbsoluteFill style={{backgroundColor: velo, opacity: opacidad}} /> : null}
    </AbsoluteFill>
  );
};
