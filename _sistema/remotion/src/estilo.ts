import {loadFont as loadArchivoNarrow} from '@remotion/google-fonts/ArchivoNarrow';
import {loadFont as loadHankenGrotesk} from '@remotion/google-fonts/HankenGrotesk';

/**
 * Forma de `estilos/<slug>/style-system.json` (A07/A08).
 * Solo se nombran los campos que el video usa; el resto queda declarado por
 * el índice para no romper cuando el estilo traiga más.
 */
export type Estilo = {
  estilo: string;
  colores: Record<string, string>;
  tipografias: {
    titulos: {familia: string; peso: number; mayusculas: boolean};
    texto: {familia: string; pesos: number[]};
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

/** Familia CSS de cada tipografía, ya cargada desde Google Fonts. */
export type Fuentes = {titulos: string; texto: string};

/** Carga las fuentes del estilo (A07: Archivo Narrow 700; Hanken Grotesk 400 y 700). */
export const cargarFuentes = (): Fuentes => {
  const titulos = loadArchivoNarrow('normal', {weights: ['700']});
  const texto = loadHankenGrotesk('normal', {weights: ['400', '700']});
  return {titulos: titulos.fontFamily, texto: texto.fontFamily};
};
