import {type Estilo, usarFuentes} from '../estilo';
import {DosColumnas, type Columna} from '../componentes/graficos/DosColumnas';
import {type Tono} from '../componentes/graficos/Flujo';
import {Lienzo} from '../componentes/graficos/Lienzo';

// S-043: `fondo` y el `tono` de cada columna entran por props (el props de demo en tarjetas
// pide lienzo claro y la izquierda apagada); sin ellos, la composicion dibuja lo de S-026.
export type PropsComparacion = {
  estilo: Estilo;
  formato: 'reel';
  fondo?: 'oscuro' | 'claro';
  izquierda?: {tono?: Tono};
  derecha?: {tono?: Tono};
};

const ANTES: Columna = {
  titulo: 'Antes',
  titulo_aparece_s: 0.2,
  forma: 'flujo',
  items: [
    {texto: 'Tú', aparece_s: 0.5},
    {texto: 'Programador', aparece_s: 0.9},
    {texto: 'Software', aparece_s: 1.3},
  ],
};

const AHORA: Columna = {
  titulo: 'Ahora',
  titulo_aparece_s: 2.0,
  forma: 'flujo',
  items: [
    {texto: 'Tú, dueño del producto', aparece_s: 2.3},
    {texto: 'Director Técnico IA', aparece_s: 2.8, destacado: true},
    {texto: 'Programador IA', aparece_s: 3.3},
    {texto: 'Producto', aparece_s: 3.8},
  ],
};

/** Demo del grafico ANTES/AHORA del Bloque 1 del piloto (S-026). 1080 x 1920, 30 fps, 180 cuadros. */
export const DemoComparacion = ({estilo, fondo = 'oscuro', izquierda, derecha}: PropsComparacion) => {
  usarFuentes(estilo);
  return (
    <Lienzo
      estilo={estilo}
      fondo={fondo}
      inicio_s={0}
      hijos={
        <DosColumnas estilo={estilo} izquierda={{...ANTES, ...izquierda}} derecha={{...AHORA, ...derecha}} />
      }
    />
  );
};
