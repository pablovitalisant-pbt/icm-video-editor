import {interpolate, useCurrentFrame, useVideoConfig} from 'remotion';
import {type Estilo} from '../estilo';
import {caber} from '../logica/caber';
import {armarGolpes, type Golpe, type Linea as LineaGolpe, type Palabra} from '../logica/golpes';
import {estiloPildora, estiloTarjeta, tarjetasDe, tratamiento} from '../logica/tarjetas';
import {Pop} from './graficos/Pop';

/** Una palabra de la frase, con el segundo en que se dice (desde el inicio de la composición). */
export type {Palabra};

export type PropsFraseClave = {
  estilo: Estilo;
  formato: 'reel';
  /** Línea chica de contexto; puede venir vacía. */
  chica: Palabra[];
  /** Palabras fuertes en acento; al menos 1. */
  fuerte: Palabra[];
  /** Segundo en que la frase entera se va. */
  salida_s: number;
};

// ponytail: los tokens que este componente usa, declarados acá porque estilo.ts (S-010)
// solo nombra los que usaba Prueba; si un tercer componente los necesita, subirlos a Estilo.
type Tokens = {
  banda_y: number[];
  ancho_max: number;
  linea_chica_px: number;
  linea_fuerte_px: number;
  max_palabras_por_linea: number;
  max_lineas_fuertes: number;
  sombra: {color: string; desenfoque_px: number};
};

type TokensAnim = {
  palabra: {entrada_cuadros: number; desenfoque_px: number};
  salida_frase: {cuadros: number; desenfoque_px: number};
};

/** Los tokens de `formatos.<formato>.tarjetas` (S-040) que usa esta rama. */
type TokensTarjetas = {
  borde_px: number;
  relleno_titulos_px: number[];
  separacion_px: number;
  pildora: {relleno_px: number[]};
};

/** Ancho de un texto en px, con la fuente del estilo ya cargada en el navegador. */
const medir = (texto: string, familia: string, peso: number, tamano: number): number => {
  const ctx = document.createElement('canvas').getContext('2d')!;
  ctx.font = `${peso} ${tamano}px ${familia}`;
  return ctx.measureText(texto).width;
};

/** Trocea en líneas de a `tamano` palabras. */
const trocear = <T,>(items: T[], tamano: number): T[][] => {
  const lineas: T[][] = [];
  for (let i = 0; i < items.length; i += tamano) {
    lineas.push(items.slice(i, i + tamano));
  }
  return lineas;
};

type LineaProps = {
  palabras: string[];
  inicios: number[];
  familia: string;
  peso: number;
  tamano: number;
  color: string;
  mayusculas: boolean;
  tokens: Tokens;
  entrada: {entrada_cuadros: number; desenfoque_px: number};
  frame: number;
  fps: number;
};

/** Una línea: se compone entera y cada palabra aparece en su `inicio_s`, sin mover a las demás. */
const Linea = ({
  palabras,
  inicios,
  familia,
  peso,
  tamano,
  color,
  mayusculas,
  tokens,
  entrada,
  frame,
  fps,
}: LineaProps) => {
  const texto = (i: number) => (mayusculas ? palabras[i].toUpperCase() : palabras[i]);
  const ancho = (t: number) =>
    palabras.reduce((suma, _, i) => suma + medir(texto(i), familia, peso, t), 0) +
    medir(' ', familia, peso, t) * (palabras.length - 1);

  // Si no entra en ancho_max, se achica el tamaño de esta línea; nunca por debajo del 70 %.
  const natural = ancho(tamano);
  const px =
    natural <= tokens.ancho_max
      ? tamano
      : Math.max(Math.floor((tamano * tokens.ancho_max) / natural), Math.floor(tamano * 0.7));

  return (
    <div
      style={{
        display: 'flex',
        gap: medir(' ', familia, peso, px),
        fontFamily: familia,
        fontWeight: peso,
        fontSize: px,
        lineHeight: `${px}px`,
        color,
        textTransform: mayusculas ? 'uppercase' : 'none',
        textShadow: `${tokens.sombra.color} 0 0 ${tokens.sombra.desenfoque_px}px`,
      }}
    >
      {palabras.map((_, i) => {
        const inicio = inicios[i] * fps;
        const aparece = interpolate(frame, [inicio, inicio + entrada.entrada_cuadros], [0, 1], {
          extrapolateLeft: 'clamp',
          extrapolateRight: 'clamp',
        });
        return (
          <span
            key={i}
            style={{
              display: 'inline-block',
              opacity: aparece,
              filter: `blur(${(1 - aparece) * entrada.desenfoque_px}px)`,
            }}
          >
            {texto(i)}
          </span>
        );
      })}
    </div>
  );
};

type PropsTarjetas = {
  estilo: Estilo;
  formato: 'reel';
  chica: Palabra[];
  fuerte: Palabra[];
  salida_s: number;
  tokens: Tokens;
  anim: TokensAnim;
  frame: number;
  fps: number;
  visible: number;
};

/**
 * La frase en tarjetas (S-041, opción B de B11): cada línea fuerte es una tarjeta (la que
 * lleva la idea, en acento), la línea chica una píldora oscura, y la frase se muestra por
 * golpes, al ritmo de la voz. El bloque crece hacia arriba desde el borde de la banda.
 */
const FraseTarjetas = ({
  estilo,
  formato,
  chica,
  fuerte,
  salida_s,
  tokens,
  anim,
  frame,
  fps,
  visible,
}: PropsTarjetas) => {
  const tarjetas = tarjetasDe(estilo, formato) as unknown as TokensTarjetas;
  const titulos = estilo.tipografias.titulos;
  const fuente = estilo.tipografias.texto;

  const golpes = armarGolpes(
    fuerte,
    {
      ancho_max: tokens.ancho_max,
      linea_fuerte_px: tokens.linea_fuerte_px,
      max_palabras_por_linea: tokens.max_palabras_por_linea,
      max_lineas_fuertes: tokens.max_lineas_fuertes,
      relleno_horizontal_px: tarjetas.relleno_titulos_px[1] + tarjetas.relleno_titulos_px[3],
      borde_px: tarjetas.borde_px,
    },
    (texto) => medir(texto.toUpperCase(), titulos.familia, titulos.peso, tokens.linea_fuerte_px),
    salida_s
  );

  // La píldora: UNA, en la tipografía de texto y el peso fuerte; achica si no entra.
  const chicaTexto = chica.map((p) => p.texto).join(' ');
  const chicaPx = Math.floor(
    caber(
      medir(chicaTexto, fuente.familia, fuente.pesos[1], tokens.linea_chica_px),
      tokens.ancho_max - 2 * tarjetas.pildora.relleno_px[1],
      tokens.linea_chica_px
    )
  );

  // ponytail: la altura del bloque cuenta texto + relleno, no el borde (4 px por lado): con el
  // borde el demo queda 16 px justo por encima de banda_y[0], que está lejos de la zona segura.
  const altoLinea = (l: LineaGolpe) => l.tamano_px + tarjetas.relleno_titulos_px[0] + tarjetas.relleno_titulos_px[2];
  const altoGolpe = (g: Golpe) =>
    g.lineas.reduce((suma, l) => suma + altoLinea(l), 0) + tarjetas.separacion_px * (g.lineas.length - 1);
  const altoPildora = chica.length > 0 ? tokens.linea_chica_px + 2 * tarjetas.pildora.relleno_px[0] : 0;
  const bloque = altoPildora + (chica.length > 0 ? tarjetas.separacion_px : 0) + Math.max(...golpes.map(altoGolpe));
  const banda = tokens.banda_y[1] - tokens.banda_y[0];
  if (bloque > banda) {
    const frase = [...chica, ...fuerte].map((p) => p.texto).join(' ');
    throw new Error(
      `FraseClave: "${frase}" no entra en la banda: el bloque mide ${bloque}px, la banda ${banda}px ` +
        `(faltan ${bloque - banda}px). Acortar la frase, bajar linea_fuerte_px o subir banda_y.`
    );
  }

  // El golpe k se ve desde su primera palabra hasta la primera del siguiente (cambio seco).
  const t = frame / fps;
  let actual: Golpe | null = null;
  for (const g of golpes) {
    if (t >= g.inicio_s) actual = g;
  }

  return (
    <div
      style={{
        position: 'absolute',
        left: 0,
        top: tokens.banda_y[0],
        width: '100%',
        height: banda,
        opacity: visible,
        filter: visible < 1 ? `blur(${(1 - visible) * anim.salida_frase.desenfoque_px}px)` : undefined,
      }}
    >
      {/* Columna centrada en x, anclada abajo: el bloque crece hacia arriba. */}
      <div
        style={{
          position: 'absolute',
          left: 0,
          bottom: 0,
          width: '100%',
          display: 'flex',
          flexDirection: 'column',
          alignItems: 'center',
          gap: tarjetas.separacion_px,
        }}
      >
        {chica.length > 0 ? (
          <Pop
            estilo={estilo}
            inicio_s={chica[0].inicio_s}
            hijos={
              <div
                style={{
                  ...estiloPildora(estilo, formato),
                  fontFamily: fuente.familia,
                  fontWeight: fuente.pesos[1],
                  fontSize: chicaPx,
                  lineHeight: 1,
                  whiteSpace: 'nowrap',
                }}
              >
                {chicaTexto}
              </div>
            }
          />
        ) : null}
        {actual
          ? actual.lineas.map((linea, k) => (
              <Pop
                key={linea.i}
                estilo={estilo}
                inicio_s={linea.palabras[0].inicio_s}
                hijos={
                  <div
                    style={{
                      ...estiloTarjeta(estilo, formato, {
                        acento: k === actual!.acento,
                        nivel: 'titulos',
                        i: linea.i,
                      }),
                      display: 'flex',
                      gap: medir(' ', titulos.familia, titulos.peso, linea.tamano_px),
                      fontFamily: titulos.familia,
                      fontWeight: titulos.peso,
                      fontSize: linea.tamano_px,
                      lineHeight: 1,
                      textTransform: 'uppercase',
                      whiteSpace: 'nowrap',
                    }}
                  >
                    {linea.palabras.map((p, j) => {
                      const inicio = p.inicio_s * fps;
                      const aparece = interpolate(frame, [inicio, inicio + anim.palabra.entrada_cuadros], [0, 1], {
                        extrapolateLeft: 'clamp',
                        extrapolateRight: 'clamp',
                      });
                      return (
                        <span
                          key={j}
                          style={{
                            display: 'inline-block',
                            opacity: aparece,
                            filter: `blur(${(1 - aparece) * anim.palabra.desenfoque_px}px)`,
                          }}
                        >
                          {p.texto.toUpperCase()}
                        </span>
                      );
                    })}
                  </div>
                }
              />
            ))
          : null}
      </div>
    </div>
  );
};

/** La frase clave del estilo (EDITING_STYLE.md §5) en su banda. */
export const FraseClave = ({estilo, formato, chica, fuerte, salida_s}: PropsFraseClave) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const tokens = estilo.formatos[formato].frase_clave as unknown as Tokens;
  const anim = estilo.animacion as unknown as TokensAnim;

  const salidaFrame = salida_s * fps;
  const visible = interpolate(frame, [salidaFrame, salidaFrame + anim.salida_frase.cuadros], [1, 0], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });

  // Con tratamiento "tarjetas" (S-040/S-041) la frase va por golpes, en tarjetas.
  if (tratamiento(estilo) === 'tarjetas') {
    return (
      <FraseTarjetas
        estilo={estilo}
        formato={formato}
        chica={chica}
        fuerte={fuerte}
        salida_s={salida_s}
        tokens={tokens}
        anim={anim}
        frame={frame}
        fps={fps}
        visible={visible}
      />
    );
  }

  const lineasFuertes = trocear(fuerte, tokens.max_palabras_por_linea);
  if (lineasFuertes.length > tokens.max_lineas_fuertes) {
    throw new Error(
      `FraseClave: ${fuerte.length} palabras fuertes dan ${lineasFuertes.length} líneas y max_lineas_fuertes es ` +
        `${tokens.max_lineas_fuertes} (max_palabras_por_linea = ${tokens.max_palabras_por_linea}). ` +
        'Acortar la frase o subir el token del estilo.'
    );
  }

  const comun = {tokens, entrada: anim.palabra, frame, fps};

  return (
    <div
      style={{
        position: 'absolute',
        left: 0,
        top: tokens.banda_y[0],
        width: '100%',
        height: tokens.banda_y[1] - tokens.banda_y[0],
        display: 'flex',
        flexDirection: 'column',
        alignItems: 'center',
        justifyContent: 'center',
        opacity: visible,
        filter: visible < 1 ? `blur(${(1 - visible) * anim.salida_frase.desenfoque_px}px)` : undefined,
      }}
    >
      {chica.length > 0 ? (
        <Linea
          {...comun}
          palabras={chica.map((p) => p.texto)}
          inicios={chica.map((p) => p.inicio_s)}
          familia={estilo.tipografias.texto.familia}
          peso={estilo.tipografias.texto.pesos[0]}
          tamano={tokens.linea_chica_px}
          color={estilo.colores.texto_sobre_oscuro}
          mayusculas={false}
        />
      ) : null}
      {lineasFuertes.map((linea, i) => (
        <Linea
          {...comun}
          key={i}
          palabras={linea.map((p) => p.texto)}
          inicios={linea.map((p) => p.inicio_s)}
          familia={estilo.tipografias.titulos.familia}
          peso={estilo.tipografias.titulos.peso}
          tamano={tokens.linea_fuerte_px}
          color={estilo.colores.acento_principal}
          mayusculas
        />
      ))}
    </div>
  );
};
