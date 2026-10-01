import {type Estilo, usarFuentes} from '../estilo';
import {Brillo} from '../componentes/graficos/Brillo';
import {Escalonado} from '../componentes/graficos/Escalonado';
import {Lienzo} from '../componentes/graficos/Lienzo';
import {MaquinaEscribir} from '../componentes/graficos/MaquinaEscribir';
import {Pop} from '../componentes/graficos/Pop';

export type PropsGraficos = {estilo: Estilo; formato: 'reel'};

// ponytail: los tokens que esta composición usa, declarados acá (mismo criterio que los componentes).
type Tokens = {grafico: {centro_y: number[]}};

const TITULO = 'CAMBIO DE PARADIGMA';
const RENGLONES = ['Tú', 'Director Técnico IA', 'Programador IA'];
const ALTO_RENGLON = 56;
const Y_CIRCULO = 850;

/** Composición de prueba de las primitivas de gráficos (S-013): título, círculo, lista y brillo. */
export const DemoGraficos = ({estilo, formato}: PropsGraficos) => {
  usarFuentes(estilo);
  const [y_titulo, y_lista] = (estilo.formatos[formato] as unknown as Tokens).grafico.centro_y;
  // Centrado vertical en la y dada (el renglón 2, el que señala el brillo, es el del medio).
  const centrado = {position: 'absolute' as const, left: 0, width: '100%', transform: 'translateY(-50%)'};
  const circulo = {width: 240, height: 240, borderRadius: '50%', backgroundColor: estilo.colores.acento_secundario};
  const renglon = {
    height: ALTO_RENGLON,
    lineHeight: `${ALTO_RENGLON}px`,
    textAlign: 'center' as const,
    fontFamily: estilo.tipografias.texto.familia,
    fontSize: ALTO_RENGLON,
    color: estilo.colores.texto_sobre_oscuro,
  };

  return (
    <Lienzo
      estilo={estilo}
      fondo="oscuro"
      inicio_s={0}
      hijos={
        <>
          <div style={{...centrado, top: y_titulo, textAlign: 'center'}}>
            <MaquinaEscribir
              estilo={estilo}
              inicio_s={0.2}
              texto={TITULO}
              familia="titulos"
              tamano_px={100}
              color="acento_principal"
            />
          </div>

          <div style={{...centrado, top: Y_CIRCULO, display: 'flex', justifyContent: 'center'}}>
            <Pop estilo={estilo} inicio_s={0.5} hijos={<div style={circulo} />} />
          </div>

          <div style={{...centrado, top: y_lista}}>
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

          <Brillo
            estilo={estilo}
            inicio_s={2.6}
            x={0}
            y={y_lista - ALTO_RENGLON / 2}
            ancho={estilo.formatos[formato].ancho}
            alto={ALTO_RENGLON}
          />
        </>
      }
    />
  );
};
