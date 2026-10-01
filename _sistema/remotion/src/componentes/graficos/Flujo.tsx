import {Fragment, type CSSProperties} from 'react';
import {type Estilo} from '../../estilo';
import {estiloApagado, estiloTarjeta, tratamiento} from '../../logica/tarjetas';
import {Pop} from './Pop';

export type Paso = {
  texto: string;
  /** Segundo en que el paso aparece (lo pone el bloque B: cuando la voz lo dice). */
  aparece_s: number;
  /** Caja llena de `acento_principal`. Como maximo un paso destacado por pantalla. */
  destacado?: boolean;
};

/** S-043: "apagado" es lo descartado (la columna ANTES de una comparación). */
export type Tono = 'normal' | 'apagado';

export type PropsFlujo = {
  estilo: Estilo;
  pasos: Paso[];
  /** Centro horizontal de las cajas, en px de la composicion. */
  x_centro: number;
  /** Borde de arriba del primer paso. */
  y0: number;
  /** Ancho de las cajas. */
  ancho: number;
  tamano_px?: number;
  tono?: Tono;
};

// El alto de la flecha deja 10 px de aire a cada lado: el hueco separa la flecha de las cajas.
const ALTO_FLECHA = 56;
const LADO_FLECHA = 30;
const GROSOR_TRAZO = 6;
const GROSOR_BORDE = 3;

// ponytail: el unico token que este componente saca de `formatos.reel`; estilo.ts solo
// nombra lo que usaba Prueba (mismo criterio que Lienzo y DemoGraficos).
type TokensReel = {rotulo_enlace: {radio_px: number}};

// S-043: unico perfil de hoy (A-013), igual que Lista.
const FORMATO = 'reel';

const Flecha = ({color}: {color: string}) => (
  <svg width={LADO_FLECHA} height={LADO_FLECHA + GROSOR_TRAZO}>
    {[
      `M${LADO_FLECHA / 2} 3 L${LADO_FLECHA / 2} 27`,
      `M4 17 L${LADO_FLECHA / 2} 30 L26 17`,
    ].map((d) => (
      <path key={d} d={d} fill="none" stroke={color} strokeWidth={GROSOR_TRAZO} strokeLinecap="round" strokeLinejoin="round" />
    ))}
  </svg>
);

/** Flujo de PASOS (EDITING_STYLE.md §3, §7): cajas encadenadas con una flecha hacia abajo. */
export const Flujo = ({estilo, pasos, x_centro, y0, ancho, tamano_px = 44, tono = 'normal'}: PropsFlujo) => {
  const radio = (estilo.formatos.reel as unknown as TokensReel).rotulo_enlace.radio_px;
  // S-043: con tratamiento "tarjetas" cada paso es una tarjeta; lo descartado va apagado.
  const tarjetas = tratamiento(estilo) === 'tarjetas';
  const apagado = tono === 'apagado';

  const colorFlecha = !tarjetas
    ? estilo.colores.acento_secundario
    : apagado
      ? estilo.colores.apagado_borde
      : estilo.colores.fondo_oscuro;

  const caja = (paso: Paso): CSSProperties => {
    if (!tarjetas) {
      return {
        boxSizing: 'border-box',
        width: ancho,
        padding: `${tamano_px * 0.4}px ${tamano_px * 0.5}px`,
        border: `${GROSOR_BORDE}px solid ${estilo.colores.acento_secundario}`,
        borderRadius: radio,
        backgroundColor: paso.destacado ? estilo.colores.acento_principal : 'transparent',
        fontFamily: estilo.tipografias.texto.familia,
        fontWeight: estilo.tipografias.texto.pesos[1],
        fontSize: tamano_px,
        lineHeight: 1.25,
        textTransform: 'uppercase',
        textAlign: 'center',
        color: estilo.colores.texto_sobre_oscuro,
        overflowWrap: 'break-word',
      };
    }
    return {
      ...(apagado
        ? estiloApagado(estilo, FORMATO, 'texto')
        : estiloTarjeta(estilo, FORMATO, paso.destacado ? {nivel: 'texto', acento: true, i: 1} : {nivel: 'texto'})),
      width: ancho,
      fontFamily: estilo.tipografias.titulos.familia,
      fontWeight: estilo.tipografias.titulos.peso,
      fontSize: tamano_px,
      lineHeight: 1.15,
      textTransform: 'uppercase',
      textAlign: 'center',
      overflowWrap: 'break-word',
    };
  };

  return (
    <div
      style={{
        position: 'absolute',
        left: x_centro - ancho / 2,
        top: y0,
        width: ancho,
        display: 'flex',
        flexDirection: 'column',
        alignItems: 'center',
      }}
    >
      {pasos.map((paso, i) => (
        <Fragment key={i}>
          {i > 0 && (
            <Pop
              estilo={estilo}
              inicio_s={paso.aparece_s}
              hijos={
                <div style={{height: ALTO_FLECHA, display: 'flex', alignItems: 'center'}}>
                  <Flecha color={colorFlecha} />
                </div>
              }
            />
          )}
          <Pop estilo={estilo} inicio_s={paso.aparece_s} hijos={<div style={caja(paso)}>{paso.texto}</div>} />
        </Fragment>
      ))}
    </div>
  );
};
