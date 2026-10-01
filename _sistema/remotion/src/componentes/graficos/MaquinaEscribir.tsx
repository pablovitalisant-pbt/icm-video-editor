import {useCurrentFrame, useVideoConfig} from 'remotion';
import {cargarFuentes, type Estilo} from '../../estilo';
import {caracteresVisibles} from '../../logica/animacion';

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

const FUENTES = cargarFuentes();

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

  return (
    <span
      style={{
        display: 'inline-block',
        position: 'relative',
        whiteSpace: 'pre',
        fontFamily: FUENTES[familia],
        fontWeight: 'peso' in tipografia ? tipografia.peso : tipografia.pesos[0],
        fontSize: tamano_px,
        lineHeight: `${tamano_px}px`,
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
