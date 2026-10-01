import {AbsoluteFill} from 'remotion';
import {FraseClave, type PropsFraseClave} from '../componentes/FraseClave';

export type {PropsFraseClave};

/** Composición de prueba de la frase clave (S-011): fondo del estilo + la frase entera. */
export const DemoFrase = ({estilo, ...frase}: PropsFraseClave) => (
  <AbsoluteFill style={{backgroundColor: estilo.colores.fondo_oscuro}}>
    <FraseClave {...frase} estilo={estilo} />
  </AbsoluteFill>
);
