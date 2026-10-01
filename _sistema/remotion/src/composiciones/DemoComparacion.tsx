import {type Estilo, usarFuentes} from '../estilo';
import {DosColumnas, type Columna} from '../componentes/graficos/DosColumnas';
import {Lienzo} from '../componentes/graficos/Lienzo';

export type PropsComparacion = {estilo: Estilo; formato: 'reel'};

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
export const DemoComparacion = ({estilo}: PropsComparacion) => {
  usarFuentes(estilo);
  return (
    <Lienzo
      estilo={estilo}
      fondo="oscuro"
      inicio_s={0}
      hijos={<DosColumnas estilo={estilo} izquierda={ANTES} derecha={AHORA} />}
    />
  );
};
