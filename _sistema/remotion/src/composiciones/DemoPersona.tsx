import {AbsoluteFill} from 'remotion';
import {type Estilo, usarFuentes} from '../estilo';
import {Encuadre, type Corte} from '../componentes/persona/Encuadre';
import {ZoomEnfasis} from '../componentes/persona/ZoomEnfasis';

export type PropsPersona = {
  estilo: Estilo;
  /** Cortes de encuadre; en el reel, 0 s -> 1,0 | 1,5 s -> 1,2 | 3 s -> 1,0. */
  cortes: Corte[];
};

const BLANCO = '#FFFFFF';
const CENTRO_X = 540;
const CENTRO_Y = 672; // 0,35 del alto (1920): la altura de los ojos en reel
const LADO_PX = 100;
const ZOOM_INICIO_S = 3.5;

/** Sustituto de la capa de video: rectángulo con un cuadrado blanco donde estarían los ojos. */
const Persona = ({estilo}: {estilo: Estilo}) => (
  <AbsoluteFill style={{backgroundColor: estilo.colores.acento_secundario}}>
    <div
      style={{
        position: 'absolute',
        left: CENTRO_X - LADO_PX / 2,
        top: CENTRO_Y - LADO_PX / 2,
        width: LADO_PX,
        height: LADO_PX,
        backgroundColor: BLANCO,
      }}
    />
  </AbsoluteFill>
);

/**
 * Demo de los movimientos de la persona (S-022): jump cut de encuadre y zoom de énfasis.
 * 1080 x 1920, 30 fps, 150 cuadros. El negro de fondo no se ve nunca: si aparece, el
 * escalado dejó un borde vacío.
 */
export const DemoPersona = ({estilo, cortes}: PropsPersona) => {
  usarFuentes(estilo);
  return (
    <AbsoluteFill style={{backgroundColor: '#000000'}}>
      <Encuadre
        estilo={estilo}
        cortes={cortes}
        hijos={
          <ZoomEnfasis
            estilo={estilo}
            inicio_s={ZOOM_INICIO_S}
            hijos={<Persona estilo={estilo} />}
          />
        }
      />
    </AbsoluteFill>
  );
};
