import {Fragment} from 'react';
import {type Estilo} from '../../estilo';
import {tratamiento} from '../../logica/tarjetas';
import {Pop} from './Pop';

export type TipoMarca = 'x' | 'check' | 'flecha_arriba' | 'flecha_abajo';

export type PropsMarca = {
  estilo: Estilo;
  tipo: TipoMarca;
  /** Centro de la marca, en px de la composición. */
  x: number;
  y: number;
  /** Lado del cuadro que ocupa la marca. */
  tamano_px?: number;
  inicio_s: number;
};

// VIEWBOX = 100: el grosor de trazo es 12/100 = 0,12 x tamano_px.
const VIEWBOX = 100;
const GROSOR = 12;
// S-043: el contorno de las tarjetas sobresale 0,04 x tamano_px de cada lado del trazo,
// asi que el trazo de abajo mide 0,12 + 2 x 0,04 = 0,20 x tamano_px (20/100).
const CONTORNO = 0.04 * VIEWBOX;

const TRAZOS: Record<TipoMarca, string[]> = {
  x: ['M20 20 L80 80', 'M80 20 L20 80'],
  check: ['M15 55 L40 80 L85 20'],
  flecha_arriba: ['M50 85 L50 25', 'M25 50 L50 25 L75 50'],
  flecha_abajo: ['M50 15 L50 75', 'M25 50 L50 75 L75 50'],
};

const COLOR: Record<TipoMarca, string> = {
  x: 'negativo',
  check: 'positivo',
  flecha_arriba: 'positivo',
  flecha_abajo: 'negativo',
};

/** Marca de CONTRASTE (EDITING_STYLE.md §3): X sobre lo que se descarta, flecha hacia lo que suma. */
export const Marca = ({estilo, tipo, x, y, tamano_px = 160, inicio_s}: PropsMarca) => {
  // Con tratamiento "tarjetas" el trazo va sobre una tarjeta de color: un contorno
  // fondo_oscuro por debajo lo despega (S-043, contrato 6).
  const contorno = tratamiento(estilo) === 'tarjetas';

  return (
    <div
      style={{
        position: 'absolute',
        left: x - tamano_px / 2,
        top: y - tamano_px / 2,
        width: tamano_px,
        height: tamano_px,
        zIndex: 1,
      }}
    >
      <Pop
        estilo={estilo}
        inicio_s={inicio_s}
        hijos={
          <svg viewBox={`0 0 ${VIEWBOX} ${VIEWBOX}`} width={tamano_px} height={tamano_px}>
            {TRAZOS[tipo].map((d) => (
              <Fragment key={d}>
                {contorno ? (
                  <path
                    d={d}
                    fill="none"
                    stroke={estilo.colores.fondo_oscuro}
                    strokeWidth={GROSOR + 2 * CONTORNO}
                    strokeLinecap="round"
                    strokeLinejoin="round"
                  />
                ) : null}
                <path
                  d={d}
                  fill="none"
                  stroke={estilo.colores[COLOR[tipo]]}
                  strokeWidth={GROSOR}
                  strokeLinecap="round"
                  strokeLinejoin="round"
                />
              </Fragment>
            ))}
          </svg>
        }
      />
    </div>
  );
};
