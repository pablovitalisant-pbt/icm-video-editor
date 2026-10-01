import {AbsoluteFill} from 'remotion';
import {usarFuentes} from '../estilo';
import {FraseClave, type PropsFraseClave} from '../componentes/FraseClave';

export type {PropsFraseClave};

/** Composición de prueba de la frase clave (S-011): fondo del estilo + la frase entera. */
export const DemoFrase = ({estilo, ...frase}: PropsFraseClave) => {
  usarFuentes(estilo);
  return (
    <AbsoluteFill style={{backgroundColor: estilo.colores.fondo_oscuro}}>
      <FraseClave {...frase} estilo={estilo} />
    </AbsoluteFill>
  );
};
