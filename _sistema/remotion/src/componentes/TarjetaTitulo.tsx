import {Img, interpolate, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {type Estilo} from '../estilo';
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
type Tokens = {
  zona_segura: {x0: number; x1: number};
  tarjeta: {
    centro_y: number;
    foto_px: number;
    borde_px: number;
    titulo_px: number;
    subtitulo_px: number;
    separacion_px: number;
  };
};
type TokensAnim = {salida_frase: {cuadros: number; desenfoque_px: number}};

/** Piso del achique cuando los textos no entran en la zona segura. */
const PISO_TEXTO = 0.7;

const medir = (texto: string, familia: string, peso: number, tamano: number): number => {
  const ctx = document.createElement('canvas').getContext('2d')!;
  ctx.font = `${peso} ${tamano}px ${familia}`;
  return ctx.measureText(texto).width;
};

/** Tarjeta de titulo (EDITING_STYLE.md §6): foto a la izquierda, titulo y subtitulo a la derecha. */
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
  const t = tokens.tarjeta;

  const salidaFrame = salida_s * fps;
  const visible = interpolate(frame, [salidaFrame, salidaFrame + anim.salida_frase.cuadros], [1, 0], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });

  // Riesgo: textos largos. Si el grupo no entra en la zona segura, se achican los textos (piso 70 %).
  const pesoTitulo = estilo.tipografias.titulos.peso;
  const pesoTexto = estilo.tipografias.texto.pesos[0];
  const ancho_textos = Math.max(
    medir(titulo.toUpperCase(), estilo.tipografias.titulos.familia, pesoTitulo, t.titulo_px),
    subtitulo ? medir(subtitulo.toUpperCase(), estilo.tipografias.texto.familia, pesoTexto, t.subtitulo_px) : 0
  );
  const disponible =
    tokens.zona_segura.x1 - tokens.zona_segura.x0 - (foto ? t.foto_px + t.separacion_px : 0);
  const factor = ancho_textos > disponible ? Math.max(PISO_TEXTO, disponible / ancho_textos) : 1;

  return (
    <div
      style={{
        position: 'absolute',
        left: 0,
        top: t.centro_y,
        width: '100%',
        transform: 'translateY(-50%)',
        textAlign: 'center',
        opacity: visible,
        filter: visible < 1 ? `blur(${(1 - visible) * anim.salida_frase.desenfoque_px}px)` : undefined,
      }}
    >
      <Pop
        estilo={estilo}
        inicio_s={inicio_s}
        hijos={
          <div style={{display: 'inline-flex', flexDirection: 'row', alignItems: 'center'}}>
            {foto ? (
              <div
                style={{
                  width: t.foto_px,
                  height: t.foto_px,
                  boxSizing: 'border-box',
                  border: `${t.borde_px}px solid ${estilo.colores.acento_principal}`,
                  borderRadius: '50%',
                  overflow: 'hidden',
                  flexShrink: 0,
                }}
              >
                <Img
                  src={staticFile(foto)}
                  style={{width: '100%', height: '100%', objectFit: 'cover', display: 'block'}}
                />
              </div>
            ) : null}
            <div
              style={{
                display: 'flex',
                flexDirection: 'column',
                alignItems: foto ? 'flex-start' : 'center',
                textAlign: foto ? 'left' : 'center',
                marginLeft: foto ? t.separacion_px : 0,
              }}
            >
              <div
                style={{
                  fontFamily: estilo.tipografias.titulos.familia,
                  fontWeight: pesoTitulo,
                  fontSize: t.titulo_px * factor,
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
                    marginTop: t.separacion_px,
                    fontFamily: estilo.tipografias.texto.familia,
                    fontWeight: pesoTexto,
                    fontSize: t.subtitulo_px * factor,
                    lineHeight: 1,
                    color: estilo.colores.acento_secundario,
                  }}
                >
                  {subtitulo}
                </div>
              ) : null}
            </div>
          </div>
        }
      />
    </div>
  );
};
