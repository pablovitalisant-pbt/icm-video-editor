import {AbsoluteFill} from 'remotion';
import {type Estilo, usarFuentes} from '../estilo';

export type PropsFuentes = {estilo: Estilo};

const TITULO = 'CAMBIO DE PARADIGMA';
const TEXTO = 'Escribir código ya no es el trabajo';
const TITULO_PX = 100;
const TEXTO_PX = 56;
const Y_TITULO = 600;
const Y_TEXTO = 900;

/** Demo de las fuentes del estilo (S-017): el título y la línea de texto, nada más. */
export const DemoFuentes = ({estilo}: PropsFuentes) => {
  usarFuentes(estilo);
  const centrado = {position: 'absolute' as const, left: 0, width: '100%', transform: 'translateY(-50%)', textAlign: 'center' as const};

  return (
    <AbsoluteFill style={{backgroundColor: estilo.colores.fondo_oscuro}}>
      <div
        style={{
          ...centrado,
          top: Y_TITULO,
          fontFamily: estilo.tipografias.titulos.familia,
          fontWeight: estilo.tipografias.titulos.peso,
          fontSize: TITULO_PX,
          lineHeight: `${TITULO_PX}px`,
          color: estilo.colores.texto_sobre_oscuro,
          textTransform: estilo.tipografias.titulos.mayusculas ? 'uppercase' : 'none',
        }}
      >
        {TITULO}
      </div>
      <div
        style={{
          ...centrado,
          top: Y_TEXTO,
          fontFamily: estilo.tipografias.texto.familia,
          fontWeight: 400,
          fontSize: TEXTO_PX,
          lineHeight: `${TEXTO_PX}px`,
          color: estilo.colores.texto_sobre_oscuro,
        }}
      >
        {TEXTO}
      </div>
    </AbsoluteFill>
  );
};
