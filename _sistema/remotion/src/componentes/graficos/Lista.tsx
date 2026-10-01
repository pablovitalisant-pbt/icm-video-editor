import {useCurrentFrame, useVideoConfig} from 'remotion';
import {type Estilo} from '../../estilo';
import {estiloTarjeta, tarjetasDe, tratamiento} from '../../logica/tarjetas';
import {Escalonado} from './Escalonado';
import {Icono} from './iconos';

export type ItemLista = {
  texto: string;
  /** Segundo en que el renglón aparece (lo pone el bloque B: cuando la voz lo dice). */
  aparece_s: number;
  /** Nombre en `ICONOS` (S-042); si viene, la tarjeta lo dibuja a la derecha. */
  icono?: string;
};

export type PropsLista = {
  estilo: Estilo;
  items: ItemLista[];
  /** Esquina superior izquierda de la lista, en px de la composición. */
  x0: number;
  y0: number;
  ancho?: number;
  tamano_px?: number;
  interlineado?: number;
};

const PROPORCION_VINETA = 0.35;

// S-042: la Lista no recibe `formato`; el único perfil de hoy es reel (A-013).
const FORMATO = 'reel';
const PROPORCION_NUMERO = 0.6;
const PROPORCION_HUECO = 0.3;

/** Parte el renglón en tramos: los impares van entre *asteriscos* (palabras clave, §6). */
const partes = (texto: string): string[] => texto.split(/\*([^*]+)\*/g);

type PropsTarjetas = {
  estilo: Estilo;
  items: ItemLista[];
  x0: number;
  y0: number;
  ancho: number;
  tamano_px: number;
};

/** Los PASOS en tarjetas apiladas en escalera: número, texto e ícono (S-042, opción B de B11). */
const Tarjetas = ({estilo, items, x0, y0, ancho, tamano_px}: PropsTarjetas) => {
  const t = useCurrentFrame() / useVideoConfig().fps;
  const tok = tarjetasDe(estilo, FORMATO);
  // La tarjeta que se está diciendo: la última que ya apareció. Sin ninguna, sin acento.
  const activo = items.reduce((ultimo, item, i) => (item.aparece_s <= t ? i : ultimo), -1);
  const hueco = PROPORCION_HUECO * tok.circulo_px;

  return (
    <div style={{position: 'absolute', left: x0, top: y0, width: ancho}}>
      {items.map((item, i) => {
        const acento = i === activo;
        return (
          <Escalonado
            key={i}
            estilo={estilo}
            inicio_s={item.aparece_s}
            hijos={[
              <div key={i} style={{marginBottom: tok.separacion_px, marginLeft: i % 2 ? tok.escalon_px : 0}}>
                <div
                  style={{
                    ...estiloTarjeta(estilo, FORMATO, {acento, nivel: 'texto', i}),
                    width: ancho - tok.escalon_px,
                    display: 'flex',
                    alignItems: 'center',
                    gap: hueco,
                  }}
                >
                  <div
                    style={{
                      flexShrink: 0,
                      width: tok.circulo_px,
                      height: tok.circulo_px,
                      borderRadius: '50%',
                      backgroundColor: estilo.colores.fondo_oscuro,
                      color: estilo.colores[acento ? 'acento_principal' : 'texto_sobre_oscuro'],
                      display: 'flex',
                      alignItems: 'center',
                      justifyContent: 'center',
                      fontFamily: estilo.tipografias.titulos.familia,
                      fontWeight: estilo.tipografias.titulos.peso,
                      fontSize: PROPORCION_NUMERO * tok.circulo_px,
                    }}
                  >
                    {i + 1}
                  </div>
                  <div
                    style={{
                      flex: 1,
                      fontFamily: estilo.tipografias.texto.familia,
                      fontWeight: estilo.tipografias.texto.pesos[1],
                      fontSize: tamano_px,
                    }}
                  >
                    {item.texto.replace(/\*/g, '')}
                  </div>
                  {item.icono === undefined ? null : (
                    <Icono
                      nombre={item.icono}
                      tamano_px={tok.icono_px}
                      color={estilo.colores[acento ? 'texto_sobre_acento' : 'texto_sobre_claro']}
                    />
                  )}
                </div>
              </div>,
            ]}
          />
        );
      })}
    </div>
  );
};

/** Lista de PASOS (EDITING_STYLE.md §3): viñetas que entran renglón por renglón con la voz. */
export const Lista = ({estilo, items, x0, y0, ancho = 950, tamano_px = 56, interlineado = 1.5}: PropsLista) => {
  if (tratamiento(estilo) === 'tarjetas') {
    return <Tarjetas estilo={estilo} items={items} x0={x0} y0={y0} ancho={ancho} tamano_px={tamano_px} />;
  }

  const linea = tamano_px * interlineado;
  const vineta = tamano_px * PROPORCION_VINETA;

  return (
    <div style={{position: 'absolute', left: x0, top: y0, width: ancho}}>
      {items.map((item, i) => (
        <Escalonado
          key={i}
          estilo={estilo}
          inicio_s={item.aparece_s}
          hijos={[
            <div
              key={i}
              style={{
                display: 'flex',
                alignItems: 'flex-start',
                fontFamily: estilo.tipografias.texto.familia,
                fontSize: tamano_px,
                lineHeight: `${linea}px`,
              }}
            >
              <div
                style={{
                  flexShrink: 0,
                  width: vineta,
                  height: vineta,
                  marginTop: (linea - vineta) / 2,
                  marginRight: vineta,
                  backgroundColor: estilo.colores.acento_principal,
                }}
              />
              <div style={{flex: 1, color: estilo.colores.texto_sobre_oscuro}}>
                {partes(item.texto).map((parte, j) =>
                  j % 2 ? (
                    <span key={j} style={{color: estilo.colores.acento_principal, fontWeight: estilo.tipografias.texto.pesos[1]}}>
                      {parte}
                    </span>
                  ) : (
                    parte
                  )
                )}
              </div>
            </div>,
          ]}
        />
      ))}
    </div>
  );
};
