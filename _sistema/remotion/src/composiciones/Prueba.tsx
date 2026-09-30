import {AbsoluteFill} from 'remotion';
import {cargarFuentes, type Estilo} from '../estilo';

export type PropsPrueba = {estilo: Estilo; texto: string};

const FUENTES = cargarFuentes();

/** Composición de prueba: fondo del estilo + una frase clave en la banda del estilo. */
export const Prueba = ({estilo, texto}: PropsPrueba) => {
  const reel = estilo.formatos.reel;
  const [bandaY0, bandaY1] = reel.frase_clave.banda_y;
  const alto = reel.frase_clave.linea_fuerte_px;

  return (
    <AbsoluteFill style={{backgroundColor: estilo.colores.fondo_oscuro}}>
      <div
        style={{
          position: 'absolute',
          top: bandaY0,
          left: 0,
          width: reel.ancho,
          height: bandaY1 - bandaY0,
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          fontFamily: FUENTES.titulos,
          fontWeight: 700,
          fontSize: alto,
          lineHeight: `${alto}px`,
          color: estilo.colores.acento_principal,
          textTransform: 'uppercase',
        }}
      >
        {texto}
      </div>
    </AbsoluteFill>
  );
};
