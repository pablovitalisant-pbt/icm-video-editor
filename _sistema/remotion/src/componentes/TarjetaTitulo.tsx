import {Img, interpolate, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {cargarFuentes, type Estilo} from '../estilo';
import {Pop} from './graficos/Pop';

export type PropsTarjetaTitulo = {
  estilo: Estilo;
  formato: 'reel';
  titulo: string;
  /** Linea chica debajo del titulo; si no viene, no se dibuja. */
  subtitulo?: string;
  /** Foto dentro del circulo, en la carpeta servida con `staticFile`; si no viene, no hay circulo. */
  foto?: string;
  /** Segundo en que la tarjeta entra con Pop (§7). */
  inicio_s: number;
  /** Segundo en que la tarjeta entera se va, como la frase clave (§5). */
  salida_s: number;
};

// ponytail: los tokens que este componente usa, declarados aca (mismo criterio que Contador/Lienzo).
type Tokens = {zona_segura: {y0: number}};
type TokensAnim = {salida_frase: {cuadros: number; desenfoque_px: number}};

// ponytail: el style-system todavia no tiene un bloque `tarjeta` (el contrato de S-014 no
// lo autoriza); estos numeros son los del contrato (EDITING_STYLE.md §6) y se mudan a los
// tokens cuando el estilo los declare (S-018).
const FOTO_PX = 220;
const BORDE_PX = 6;
const TITULO_PX = 96;
const SUBTITULO_PX = 44;
const SEPARACION_PX = 24;

const FUENTES = cargarFuentes();

/** Tarjeta de titulo (EDITING_STYLE.md §6): foto en circulo, titulo grande y subtitulo chico. */
export const TarjetaTitulo = ({
  estilo,
  formato,
  titulo,
  subtitulo,
  foto,
  inicio_s,
  salida_s,
}: PropsTarjetaTitulo) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const tokens = estilo.formatos[formato] as unknown as Tokens;
  const anim = estilo.animacion as unknown as TokensAnim;

  const salidaFrame = salida_s * fps;
  const visible = interpolate(frame, [salidaFrame, salidaFrame + anim.salida_frase.cuadros], [1, 0], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });

  return (
    // En reel va arriba al centro (zona segura, §16).
    <div
      style={{
        position: 'absolute',
        left: 0,
        top: tokens.zona_segura.y0,
        width: '100%',
        textAlign: 'center',
        opacity: visible,
        filter: visible < 1 ? `blur(${(1 - visible) * anim.salida_frase.desenfoque_px}px)` : undefined,
      }}
    >
      <Pop
        estilo={estilo}
        inicio_s={inicio_s}
        hijos={
          <div style={{display: 'flex', flexDirection: 'column', alignItems: 'center'}}>
          {foto ? (
            <div
              style={{
                width: FOTO_PX,
                height: FOTO_PX,
                boxSizing: 'border-box',
                border: `${BORDE_PX}px solid ${estilo.colores.acento_principal}`,
                borderRadius: '50%',
                overflow: 'hidden',
              }}
            >
              <Img src={staticFile(foto)} style={{width: '100%', height: '100%', objectFit: 'cover', display: 'block'}} />
            </div>
          ) : null}
          <div
            style={{
              marginTop: SEPARACION_PX,
              fontFamily: FUENTES.titulos,
              fontWeight: 700,
              fontSize: TITULO_PX,
              lineHeight: 1,
              color: estilo.colores.texto_sobre_oscuro,
              textTransform: 'uppercase',
            }}
          >
            {titulo}
          </div>
          {subtitulo ? (
            <div
              style={{
                marginTop: SEPARACION_PX,
                fontFamily: FUENTES.texto,
                fontWeight: 400,
                fontSize: SUBTITULO_PX,
                lineHeight: 1,
                color: estilo.colores.acento_secundario,
              }}
            >
              {subtitulo}
            </div>
          ) : null}
          </div>
        }
      />
    </div>
  );
};
