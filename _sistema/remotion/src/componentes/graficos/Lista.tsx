import {type Estilo} from '../../estilo';
import {Escalonado} from './Escalonado';

export type ItemLista = {
  texto: string;
  /** Segundo en que el renglón aparece (lo pone el bloque B: cuando la voz lo dice). */
  aparece_s: number;
};

export type PropsLista = {
  estilo: Estilo;
  items: ItemLista[];
  /** Esquina superior izquierda de la lista, en px de la composición. */
  x0: number;
  y0: number;
  ancho?: number;
  tamano_px?: number;
  interlineado?: number;
};

const PROPORCION_VINETA = 0.35;

/** Parte el renglón en tramos: los impares van entre *asteriscos* (palabras clave, §6). */
const partes = (texto: string): string[] => texto.split(/\*([^*]+)\*/g);

/** Lista de PASOS (EDITING_STYLE.md §3): viñetas que entran renglón por renglón con la voz. */
export const Lista = ({estilo, items, x0, y0, ancho = 950, tamano_px = 56, interlineado = 1.5}: PropsLista) => {
  const linea = tamano_px * interlineado;
  const vineta = tamano_px * PROPORCION_VINETA;

  return (
    <div style={{position: 'absolute', left: x0, top: y0, width: ancho}}>
      {items.map((item, i) => (
        <Escalonado
          key={i}
          estilo={estilo}
          inicio_s={item.aparece_s}
          hijos={[
            <div
              key={i}
              style={{
                display: 'flex',
                alignItems: 'flex-start',
                fontFamily: estilo.tipografias.texto.familia,
                fontSize: tamano_px,
                lineHeight: `${linea}px`,
              }}
            >
              <div
                style={{
                  flexShrink: 0,
                  width: vineta,
                  height: vineta,
                  marginTop: (linea - vineta) / 2,
                  marginRight: vineta,
                  backgroundColor: estilo.colores.acento_principal,
                }}
              />
              <div style={{flex: 1, color: estilo.colores.texto_sobre_oscuro}}>
                {partes(item.texto).map((parte, j) =>
                  j % 2 ? (
                    <span key={j} style={{color: estilo.colores.acento_principal, fontWeight: estilo.tipografias.texto.pesos[1]}}>
                      {parte}
                    </span>
                  ) : (
                    parte
                  )
                )}
              </div>
            </div>,
          ]}
        />
      ))}
    </div>
  );
};
