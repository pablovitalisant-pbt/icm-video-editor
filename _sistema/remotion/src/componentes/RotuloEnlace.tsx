import {Img, interpolate, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {type Estilo} from '../estilo';
import {caber} from '../logica/caber';
import {estiloPildora, estiloTarjeta, tarjetasDe, tratamiento} from '../logica/tarjetas';
import {Pop} from './graficos/Pop';

export type PropsRotuloEnlace = {
  estilo: Estilo;
  formato: 'reel';
  texto: string;
  /** Segundo en que la caja empieza a crecer. */
  inicio_s: number;
  /** Segundo en que el rotulo entero se va (como la frase clave, §5). */
  salida_s: number;
  /** Si viene, el logo del estilo va arriba de la caja, centrado. */
  con_logo?: boolean;
  /** Archivo del logo dentro de la carpeta servida con `staticFile`. */
  logo?: string;
};

// ponytail: los tokens que este componente usa, declarados aca (mismo criterio que Contador/Lienzo).
type Tokens = {
  rotulo_enlace: {
    texto_px: number;
    relleno_px: number[];
    radio_px: number;
    espaciado_em: number;
    centro_y: number;
    logo_ancho_px: number;
    logo_separacion_px: number;
  };
  zona_segura: {x0: number; x1: number};
};

type TokensAnim = {salida_frase: {cuadros: number; desenfoque_px: number}; escalonado: {entre_items_s: number}};

/** Cuanto tarda la caja en crecer de izquierda a derecha (EDITING_STYLE.md §6). */
const ENTRADA_S = 0.3;

const medir = (texto: string, familia: string, peso: number, tamano: number): number => {
  const ctx = document.createElement('canvas').getContext('2d')!;
  ctx.font = `${peso} ${tamano}px ${familia}`;
  return ctx.measureText(texto).width;
};

/** Rótulo de enlace (EDITING_STYLE.md §6): el botón de la web, con el logo arriba en el CTA (§3). */
export const RotuloEnlace = ({
  estilo,
  formato,
  texto,
  inicio_s,
  salida_s,
  con_logo,
  logo,
}: PropsRotuloEnlace) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const tokens = estilo.formatos[formato] as unknown as Tokens;
  const anim = estilo.animacion as unknown as TokensAnim;
  const rotulo = tokens.rotulo_enlace;

  const visible = texto.toUpperCase();
  const familia = estilo.tipografias.texto.familia;
  const pesoTexto = estilo.tipografias.texto.pesos[1];
  const ancho = (px: number) => medir(visible, familia, pesoTexto, px) + rotulo.espaciado_em * px * visible.length;
  // Riesgo: texto largo. Si no entra en la zona segura, se achica hasta entrar.
  const disponible = tokens.zona_segura.x1 - tokens.zona_segura.x0 - 2 * rotulo.relleno_px[1];
  const texto_px =
    ancho(rotulo.texto_px) <= disponible
      ? rotulo.texto_px
      : Math.floor((rotulo.texto_px * disponible) / ancho(rotulo.texto_px));

  const t = frame / fps;
  const descubre = interpolate(t, [inicio_s, inicio_s + ENTRADA_S], [0, 1], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });
  const salidaFrame = salida_s * fps;
  const seVe = interpolate(frame, [salidaFrame, salidaFrame + anim.salida_frase.cuadros], [1, 0], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });

  // Con tratamiento "tarjetas" (S-040) el rótulo es una tarjeta de acento con el logo en
  // una píldora arriba; el texto va en la tipografía de títulos, en mayúsculas.
  if (tratamiento(estilo) === 'tarjetas') {
    const tk = tarjetasDe(estilo, formato);
    const zona = tokens.zona_segura;
    const titulos = estilo.tipografias.titulos;
    const relleno = tk.relleno_titulos_px;
    const anchoTitulo = (px: number) =>
      medir(visible, titulos.familia, titulos.peso, px) + rotulo.espaciado_em * px * visible.length;
    // No puede desbordar la zona segura contando relleno y borde; se achica hasta el 70 %.
    const disponibleTitulo = zona.x1 - zona.x0 - 2 * relleno[1] - 2 * tk.borde_px;
    const texto_tarjeta_px = Math.floor(caber(anchoTitulo(rotulo.texto_px), disponibleTitulo, rotulo.texto_px));
    // La píldora del logo tampoco: el logo se achica si la píldora no entra.
    const logo_px = Math.min(rotulo.logo_ancho_px, zona.x1 - zona.x0 - 2 * tk.pildora.relleno_px[1]);
    const entre_items_s = (estilo.animacion as unknown as TokensAnim).escalonado.entre_items_s;

    return (
      <div
        style={{
          position: 'absolute',
          left: 0,
          top: rotulo.centro_y,
          width: '100%',
          transform: 'translateY(-50%)',
          textAlign: 'center',
          opacity: seVe,
          filter: seVe < 1 ? `blur(${(1 - seVe) * anim.salida_frase.desenfoque_px}px)` : undefined,
        }}
      >
        {/* La tarjeta queda centrada en `centro_y`; la píldora se cuelga arriba, fuera del flujo. */}
        <div style={{position: 'relative', display: 'inline-block'}}>
          {con_logo && logo ? (
            <div
              style={{
                position: 'absolute',
                bottom: '100%',
                left: '50%',
                transform: 'translateX(-50%)',
                marginBottom: rotulo.logo_separacion_px,
              }}
            >
              <Pop
                estilo={estilo}
                inicio_s={inicio_s}
                hijos={
                  <div style={estiloPildora(estilo, formato)}>
                    <Img src={staticFile(logo)} style={{display: 'block', width: logo_px}} />
                  </div>
                }
              />
            </div>
          ) : null}
          <Pop
            estilo={estilo}
            inicio_s={inicio_s + entre_items_s}
            hijos={
              <div
                style={{
                  ...estiloTarjeta(estilo, formato, {acento: true, nivel: 'titulos', i: 0}),
                  display: 'inline-block',
                  fontFamily: titulos.familia,
                  fontWeight: titulos.peso,
                  fontSize: texto_tarjeta_px,
                  lineHeight: 1,
                  letterSpacing: `${rotulo.espaciado_em}em`,
                  textTransform: 'uppercase',
                  whiteSpace: 'nowrap',
                }}
              >
                {visible}
              </div>
            }
          />
        </div>
      </div>
    );
  }

  return (
    <div
      style={{
        position: 'absolute',
        left: 0,
        top: rotulo.centro_y,
        width: '100%',
        transform: 'translateY(-50%)',
        textAlign: 'center',
        opacity: seVe,
        filter: seVe < 1 ? `blur(${(1 - seVe) * anim.salida_frase.desenfoque_px}px)` : undefined,
      }}
    >
      <Pop
        estilo={estilo}
        inicio_s={inicio_s}
        hijos={
          <div style={{position: 'relative', display: 'inline-block', width: ancho(texto_px) + 2 * rotulo.relleno_px[1]}}>
            {con_logo && logo ? (
              <Img
                src={staticFile(logo)}
                style={{
                  position: 'absolute',
                  bottom: '100%',
                  left: '50%',
                  transform: 'translateX(-50%)',
                  marginBottom: rotulo.logo_separacion_px,
                  width: rotulo.logo_ancho_px,
                }}
              />
            ) : null}
            <div
              style={{
                clipPath: `inset(0 ${(1 - descubre) * 100}% 0 0)`,
                backgroundColor: estilo.colores.acento_principal,
                borderRadius: rotulo.radio_px,
                padding: `${rotulo.relleno_px[0]}px ${rotulo.relleno_px[1]}px`,
                fontFamily: familia,
                fontWeight: pesoTexto,
                fontSize: texto_px,
                lineHeight: 1,
                letterSpacing: `${rotulo.espaciado_em}em`,
                color: estilo.colores.texto_sobre_oscuro,
                textTransform: 'uppercase',
                whiteSpace: 'nowrap',
              }}
            >
              {visible}
            </div>
          </div>
        }
      />
    </div>
  );
};
