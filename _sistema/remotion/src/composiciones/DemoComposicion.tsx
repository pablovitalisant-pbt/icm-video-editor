import {useCurrentFrame} from 'remotion';
import {type Estilo, usarFuentes} from '../estilo';
import {DisenoPanel} from '../componentes/DisenoPanel';
import {RotuloEnlace} from '../componentes/RotuloEnlace';
import {TarjetaTitulo} from '../componentes/TarjetaTitulo';
import {Escalonado} from '../componentes/graficos/Escalonado';

export type PropsComposicion = {estilo: Estilo; formato: 'reel'};

const RENGLONES = ['Capturas', 'Listas', 'Cifras'];
const ALTO_RENGLON = 72;

/** Demo de las piezas de composicion (S-014): persona + panel, tarjeta de titulo y rotulo de enlace. */
export const DemoComposicion = ({estilo, formato}: PropsComposicion) => {
  usarFuentes(estilo);
  const frame = useCurrentFrame();
  const renglon = {
    height: ALTO_RENGLON,
    lineHeight: `${ALTO_RENGLON}px`,
    textAlign: 'center' as const,
    fontFamily: estilo.tipografias.texto.familia,
    fontSize: 56,
    color: estilo.colores.texto_sobre_oscuro,
  };

  return (
    <>
      <DisenoPanel
        estilo={estilo}
        formato={formato}
        inicio_s={1}
        // Sustituto de la capa de video: un rectangulo de color a tamano de pantalla, con un
        // cuadrado blanco de 100 px en x 540, y 660 que hace de ojos para medir el desplazamiento.
        persona={
          <div style={{position: 'relative', width: '100%', height: '100%', backgroundColor: estilo.colores.acento_secundario}}>
            <div
              style={{
                position: 'absolute',
                left: 490,
                top: 610,
                width: 100,
                height: 100,
                backgroundColor: estilo.colores.texto_sobre_oscuro,
              }}
            />
          </div>
        }
        panel={
          // El panel (y la persona) quedan; los renglones viven 1-3 s, que es el lugar
          // que despues ocupa la tarjeta de titulo.
          frame < 90 ? (
            <div style={{display: 'flex', flexDirection: 'column', justifyContent: 'center', height: '100%'}}>
              <Escalonado
                estilo={estilo}
                inicio_s={1.2}
                hijos={RENGLONES.map((texto) => (
                  <div key={texto} style={renglon}>
                    {texto}
                  </div>
                ))}
              />
            </div>
          ) : null
        }
      />
      <TarjetaTitulo
        estilo={estilo}
        formato={formato}
        titulo="MÉTODO PBRAVO"
        subtitulo="De idea a producto con IA"
        foto="yo.png"
        inicio_s={3.2}
        salida_s={4.5}
      />
      <RotuloEnlace
        estilo={estilo}
        formato={formato}
        texto="SERVICIOSDIGITALESPBT.SITE"
        inicio_s={4}
        salida_s={5}
        con_logo
        logo="logo-pbt-white.png"
      />
    </>
  );
};
