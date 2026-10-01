import {interpolate, useCurrentFrame, useVideoConfig} from 'remotion';
import {type Estilo} from '../estilo';

/** Una palabra de la frase, con el segundo en que se dice (desde el inicio de la composición). */
export type Palabra = {texto: string; inicio_s: number};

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

/** La frase clave del estilo (EDITING_STYLE.md §5) en su banda. */
export const FraseClave = ({estilo, formato, chica, fuerte, salida_s}: PropsFraseClave) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const tokens = estilo.formatos[formato].frase_clave as unknown as Tokens;
  const anim = estilo.animacion as unknown as TokensAnim;

  const lineasFuertes = trocear(fuerte, tokens.max_palabras_por_linea);
  if (lineasFuertes.length > tokens.max_lineas_fuertes) {
    throw new Error(
      `FraseClave: ${fuerte.length} palabras fuertes dan ${lineasFuertes.length} líneas y max_lineas_fuertes es ` +
        `${tokens.max_lineas_fuertes} (max_palabras_por_linea = ${tokens.max_palabras_por_linea}). ` +
        'Acortar la frase o subir el token del estilo.'
    );
  }

  const salidaFrame = salida_s * fps;
  const visible = interpolate(frame, [salidaFrame, salidaFrame + anim.salida_frase.cuadros], [1, 0], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });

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
