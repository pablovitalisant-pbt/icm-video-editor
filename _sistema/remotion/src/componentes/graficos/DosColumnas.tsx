import {Fragment} from 'react';
import {type Estilo} from '../../estilo';
import {Flujo, type Paso} from './Flujo';
import {Lista, type ItemLista} from './Lista';
import {MaquinaEscribir} from './MaquinaEscribir';
import {Pop} from './Pop';

export type Columna = {titulo: string; titulo_aparece_s: number} & (
  | {forma: 'lista'; items: ItemLista[]}
  | {forma: 'flujo'; items: Paso[]}
);

export type PropsDosColumnas = {
  estilo: Estilo;
  izquierda: Columna;
  derecha: Columna;
  /** Borde de arriba de los titulos. */
  y0?: number;
};

const SEPARACION_PX = 40;
const TITULO_PX = 72;
const LISTA_PX = 48;
const BAJADA_TITULO_PX = 40;
const ANCHO_LINEA_PX = 4;
const MARGEN_CAJA_PX = 20;

// ponytail: DosColumnas se reparte la zona segura de `formatos.reel` (unico perfil, A-013);
// el dia que haya perfil `largo` entra por prop como en el resto de la fabrica.
type TokensReel = {zona_segura: {x0: number; x1: number; y0: number; y1: number}};

/** Dos opuestos en columnas (EDITING_STYLE.md §3, §7): cada una con un titulo y una lista o un flujo. */
export const DosColumnas = ({estilo, izquierda, derecha, y0 = 300}: PropsDosColumnas) => {
  const zona = (estilo.formatos.reel as unknown as TokensReel).zona_segura;
  const ancho = (zona.x1 - zona.x0 - SEPARACION_PX) / 2;
  const items_y = TITULO_PX + BAJADA_TITULO_PX;
  const alto = zona.y1 - y0;

  const columna = (col: Columna, x: number) => (
    <Fragment key={col.titulo}>
      <div style={{position: 'absolute', left: x, top: 0, width: ancho, textAlign: 'center'}}>
        <MaquinaEscribir
          estilo={estilo}
          inicio_s={col.titulo_aparece_s}
          texto={col.titulo}
          familia="titulos"
          tamano_px={TITULO_PX}
          color="acento_principal"
        />
      </div>
      {col.forma === 'lista' ? (
        <Lista estilo={estilo} items={col.items} x0={x} y0={items_y} ancho={ancho} tamano_px={LISTA_PX} />
      ) : (
        <Flujo
          estilo={estilo}
          pasos={col.items}
          x_centro={x + ancho / 2}
          y0={items_y}
          ancho={ancho - MARGEN_CAJA_PX}
        />
      )}
    </Fragment>
  );

  return (
    <div style={{position: 'absolute', left: zona.x0, top: y0, width: zona.x1 - zona.x0, height: alto}}>
      {columna(izquierda, 0)}
      {columna(derecha, ancho + SEPARACION_PX)}
      {/* ponytail: el separador baja hasta el pie de la zona segura; si molesta, hasta el pie de la columna mas larga. */}
      <div
        style={{
          position: 'absolute',
          left: ancho + SEPARACION_PX / 2 - ANCHO_LINEA_PX / 2,
          top: 0,
          width: ANCHO_LINEA_PX,
          height: alto,
        }}
      >
        <Pop
          estilo={estilo}
          inicio_s={izquierda.titulo_aparece_s}
          hijos={<div style={{width: ANCHO_LINEA_PX, height: alto, backgroundColor: estilo.colores.linea}} />}
        />
      </div>
    </div>
  );
};
