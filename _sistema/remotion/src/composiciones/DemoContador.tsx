import {AbsoluteFill} from 'remotion';
import {Contador, type PropsContador} from '../componentes/Contador';

export type {PropsContador};

/** Composición de prueba del contador (S-012): fondo del estilo + el contador. */
export const DemoContador = ({estilo, ...contador}: PropsContador) => (
  <AbsoluteFill style={{backgroundColor: estilo.colores.fondo_oscuro}}>
    <Contador {...contador} estilo={estilo} />
  </AbsoluteFill>
);
