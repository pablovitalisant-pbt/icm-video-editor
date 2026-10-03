import {loadFont} from '@remotion/fonts';
import {useEffect, useState} from 'react';
import {continueRender, delayRender, staticFile} from 'remotion';

/**
 * Una tipografía del estilo: la familia con que se nombra en CSS, su archivo dentro
 * de `marca/` y el eje `wght` del archivo (`rango_peso`, A07; ej. "400 700").
 */
export type Tipografia = {familia: string; archivo: string; rango_peso?: string};

/**
 * Forma de `estilos/edicion/<slug>/style-system.json` (A07/A08).
 * Solo se nombran los campos que el video usa; el resto queda declarado por
 * el índice para no romper cuando el estilo traiga más.
 */
export type Estilo = {
  estilo: string;
  /** Tratamiento de los gráficos (S-040): "tarjetas" los dibuja como tarjetas; si falta, "texto". */
  tratamiento_graficos?: 'texto' | 'tarjetas';
  colores: Record<string, string>;
  tipografias: {
    titulos: Tipografia & {peso: number; mayusculas: boolean};
    texto: Tipografia & {pesos: number[]};
  };
  formatos: {
    reel: {
      ancho: number;
      alto: number;
      fps: number;
      frase_clave: {banda_y: number[]; linea_fuerte_px: number};
      [clave: string]: unknown;
    };
    [clave: string]: unknown;
  };
  animacion: Record<string, unknown>;
  /** Separadores de la cifra (A-008: formato chileno). No viene en los props viejos (S-010/S-011). */
  numeros?: {separador_miles: string; separador_decimal: string};
};

/**
 * Las fuentes del estilo son variables (un solo archivo por familia, A07): el
 * peso sale del eje `wght`, y el rango lo declara el estilo en `rango_peso`
 * (medido con Pillow). Si falta, el render falla nombrando la tipografía.
 */
const rangoDePeso = (tipografia: Tipografia): string => {
  if (!tipografia.rango_peso) {
    throw new Error(`Falta rango_peso en la tipografía "${tipografia.familia}" del estilo`);
  }
  return tipografia.rango_peso;
};

/**
 * Carga las fuentes del estilo (S-017) desde `marca/fuentes/` (servidas con
 * `--public-dir`). La llama cada composición, una sola vez.
 *
 * Si el archivo no está, `fetchFontData` de `@remotion/fonts` tira
 * `Failed to load font "<url>": 404` y `loadFont` la pasa a `cancelRender`:
 * el render FALLA nombrando el archivo, no cae en silencio a otra fuente.
 *
 * `loadFont` ya hace `delayRender` al entrar y `continueRender` cuando la
 * fuente está lista, pero eso solo no alcanza: los componentes que miden
 * (`canvas.measureText` en Contador, FraseClave y RotuloEnlace) miden durante
 * el primer render, o sea ANTES de este efecto, y con la fuente sin cargar
 * medirían con la de reserva (el cuadro saldría con un tamaño mal calculado).
 * Por eso el cuadro se suelta recién un render después: cuando las fuentes
 * terminan de cargar, el estado cambia, el árbol se vuelve a armar midiendo
 * con la fuente puesta, y ahí sí se suelta.
 */
export const usarFuentes = (estilo: Estilo): void => {
  const {titulos, texto} = estilo.tipografias;
  const [, setCargadas] = useState(0);
  // Se pide el rango acá (en el render, no en el efecto): sin él el render falla nombrando la tipografía.
  const rangos = [rangoDePeso(titulos), rangoDePeso(texto)];

  useEffect(() => {
    const handle = delayRender('Cargando las fuentes del estilo');
    let vivo = true;

    Promise.all(
      [titulos, texto].map((tipografia, i) =>
        loadFont({family: tipografia.familia, url: staticFile(tipografia.archivo), weight: rangos[i]})
      )
    ).then(() => {
      if (!vivo) {
        continueRender(handle);
        return;
      }
      setCargadas((n) => n + 1);
      // Un cuadro después: el árbol ya se volvió a armar con la fuente medida.
      requestAnimationFrame(() => continueRender(handle));
    });

    return () => {
      vivo = false;
    };
  }, [titulos.familia, titulos.archivo, texto.familia, texto.archivo]);
};
