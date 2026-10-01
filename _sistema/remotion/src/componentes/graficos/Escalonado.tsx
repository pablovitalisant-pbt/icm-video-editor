import type {ReactNode} from 'react';
import {interpolate, useCurrentFrame, useVideoConfig} from 'remotion';
import {type Estilo} from '../../estilo';

export type PropsEscalonado = {
  estilo: Estilo;
  /** Segundo en que entra el primer ítem. */
  inicio_s: number;
  hijos: ReactNode[];
  /** Por dónde entran los ítems; vertical por defecto. */
  direccion?: 'vertical' | 'horizontal';
};

type TokensAnim = {escalonado: {entre_items_s: number; item_s: number}};

const DESPLAZAMIENTO_PX = 20;

/** Lista escalonada (EDITING_STYLE.md §7): los ítems entran de a uno, de abajo hacia arriba. */
export const Escalonado = ({estilo, inicio_s, hijos, direccion = 'vertical'}: PropsEscalonado) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const {entre_items_s, item_s} = (estilo.animacion as unknown as TokensAnim).escalonado;
  const eje = direccion === 'vertical' ? 'Y' : 'X';

  return (
    <div>
      {hijos.map((hijo, i) => {
        const inicio = (inicio_s + i * entre_items_s) * fps;
        const aparece = interpolate(frame, [inicio, inicio + item_s * fps], [0, 1], {
          extrapolateLeft: 'clamp',
          extrapolateRight: 'clamp',
        });
        return (
          <div
            key={i}
            style={{
              opacity: aparece,
              transform: `translate${eje}(${(1 - aparece) * DESPLAZAMIENTO_PX}px)`,
            }}
          >
            {hijo}
          </div>
        );
      })}
    </div>
  );
};
