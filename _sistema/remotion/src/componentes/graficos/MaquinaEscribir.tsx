import {useCurrentFrame, useVideoConfig} from 'remotion';
import {type Estilo} from '../../estilo';
import {caracteresVisibles} from '../../logica/animacion';
import {caber} from '../../logica/caber';

export type PropsMaquinaEscribir = {
  estilo: Estilo;
  /** Segundo en que empieza a escribirse. */
  inicio_s: number;
  texto: string;
  familia: 'titulos' | 'texto';
  tamano_px: number;
  /** Nombre de un color del estilo (ej. "texto_sobre_oscuro"). */
  color: string;
};

type TokensAnim = {maquina_de_escribir: {caracteres_por_s: number}};

// ponytail: el ancho de la zona segura, declarado acá (mismo criterio que los otros componentes).
type TokensReel = {zona_segura: {x0: number; x1: number}};

/** Ancho de un texto en px, con la fuente del estilo ya cargada en el navegador. */
const medir = (texto: string, familia: string, peso: number, tamano: number): number => {
  const ctx = document.createElement('canvas').getContext('2d')!;
  ctx.font = `${peso} ${tamano}px ${familia}`;
  return ctx.measureText(texto).width;
};

/** Máquina de escribir (EDITING_STYLE.md §7): letra por letra, sin correr lo ya escrito. */
export const MaquinaEscribir = ({
  estilo,
  inicio_s,
  texto,
  familia,
  tamano_px,
  color,
}: PropsMaquinaEscribir) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const cps = (estilo.animacion as unknown as TokensAnim).maquina_de_escribir.caracteres_por_s;
  const visibles = caracteresVisibles(frame / fps, inicio_s, cps, texto.length);
  const tipografia = estilo.tipografias[familia];
  const peso = 'peso' in tipografia ? tipografia.peso : tipografia.pesos[0];

  // El tamaño se decide con el texto COMPLETO (no lo escrito hasta ahora): así no cambia
  // mientras escribe. Si no entra en la zona segura, se achica con `caber`.
  const zona = (estilo.formatos.reel as unknown as TokensReel).zona_segura;
  const natural = medir(texto, tipografia.familia, peso, tamano_px);
  const tamano = caber(natural, zona.x1 - zona.x0, tamano_px);

  return (
    <span
      style={{
        display: 'inline-block',
        position: 'relative',
        whiteSpace: 'pre',
        fontFamily: tipografia.familia,
        fontWeight: peso,
        fontSize: tamano,
        lineHeight: `${tamano}px`,
        color: estilo.colores[color],
        textTransform: 'mayusculas' in tipografia && tipografia.mayusculas ? 'uppercase' : 'none',
      }}
    >
      {/* El texto completo reserva el ancho de la línea: lo escrito no corre al resto. */}
      <span style={{visibility: 'hidden'}}>{texto}</span>
      <span style={{position: 'absolute', left: 0, top: 0}}>{texto.slice(0, visibles)}</span>
    </span>
  );
};
