import {AbsoluteFill} from 'remotion';
import {type Estilo, usarFuentes} from '../estilo';
import {Lienzo} from '../componentes/graficos/Lienzo';
import {EntradaDesenfoque} from '../componentes/transiciones/EntradaDesenfoque';
import {FundidoNegro} from '../componentes/transiciones/FundidoNegro';
import {TransicionLuz} from '../componentes/transiciones/TransicionLuz';

export type PropsTransiciones = {estilo: Estilo};

const BLANCO = '#FFFFFF';
const LADO_CUADRADO_PX = 100;
const FRANJA_Y = 670;
const FRANJA_ALTO_PX = 40;
const LADO_BLOQUE_PX = 300;

/** Cuadrado centrado en la composición. */
const centrado = (lado: number) => ({
  position: 'absolute' as const,
  left: '50%',
  top: '50%',
  width: lado,
  height: lado,
  marginLeft: -lado / 2,
  marginTop: -lado / 2,
});

/** Sustituto de la capa de video, para medir nitidez: un cuadrado blanco y una franja blanca. */
const Persona = ({estilo}: PropsTransiciones) => (
  <AbsoluteFill style={{backgroundColor: estilo.colores.acento_secundario}}>
    <div style={{...centrado(LADO_CUADRADO_PX), backgroundColor: BLANCO}} />
    <div
      style={{
        position: 'absolute',
        left: 0,
        top: FRANJA_Y - FRANJA_ALTO_PX / 2,
        width: '100%',
        height: FRANJA_ALTO_PX,
        backgroundColor: BLANCO,
      }}
    />
  </AbsoluteFill>
);

/** El bloque grande de gráficos al que entra la luz. */
const Bloque = ({estilo}: PropsTransiciones) => (
  <div style={{...centrado(LADO_BLOQUE_PX), backgroundColor: estilo.colores.acento_principal}} />
);

/**
 * Demo de las transiciones (S-015): desenfoque de entrada, transición de luz al entrar a
 * un bloque de gráficos y fundido final. 1080 x 1920, 30 fps, 180 cuadros.
 */
export const DemoTransiciones = ({estilo}: PropsTransiciones) => {
  usarFuentes(estilo);
  return (
    <AbsoluteFill style={{backgroundColor: '#000000'}}>
      <EntradaDesenfoque
        estilo={estilo}
        hijos={
          <TransicionLuz
            estilo={estilo}
            centro_s={5}
            antes={<Persona estilo={estilo} />}
            despues={
              <Lienzo estilo={estilo} inicio_s={5} fondo="oscuro" hijos={<Bloque estilo={estilo} />} />
            }
          />
        }
      />
      <FundidoNegro estilo={estilo} fin_s={6} />
    </AbsoluteFill>
  );
};
