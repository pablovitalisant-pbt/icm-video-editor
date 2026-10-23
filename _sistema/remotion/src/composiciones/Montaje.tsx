import type {ReactNode} from 'react';
import {AbsoluteFill, Audio, OffthreadVideo, Sequence, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {type Estilo, usarFuentes} from '../estilo';
import {Encuadre} from '../componentes/persona/Encuadre';
import {ZoomEnfasis} from '../componentes/persona/ZoomEnfasis';
import {Movimiento} from '../componentes/persona/Movimiento';
import {DisenoPanel} from '../componentes/DisenoPanel';
import {FraseClave} from '../componentes/FraseClave';
import {Contador} from '../componentes/Contador';
import {TarjetaTitulo} from '../componentes/TarjetaTitulo';
import {RotuloEnlace} from '../componentes/RotuloEnlace';
import {EntradaDesenfoque} from '../componentes/transiciones/EntradaDesenfoque';
import {FundidoNegro} from '../componentes/transiciones/FundidoNegro';
import {TransicionLuz} from '../componentes/transiciones/TransicionLuz';
import {Transicion} from '../componentes/transiciones/Transicion';
import {Lienzo} from '../componentes/graficos/Lienzo';
import {MaquinaEscribir} from '../componentes/graficos/MaquinaEscribir';
import {Pop} from '../componentes/graficos/Pop';
import {Escalonado} from '../componentes/graficos/Escalonado';
import {Brillo} from '../componentes/graficos/Brillo';
import {Marca} from '../componentes/graficos/Marca';
import {Lista} from '../componentes/graficos/Lista';
import {Flujo} from '../componentes/graficos/Flujo';
import {DosColumnas} from '../componentes/graficos/DosColumnas';
import {type Caja, type Capa, type Plan, validar} from '../logica/plan';

const JUSTIFICAR = {centro: 'center', izquierda: 'flex-start', derecha: 'flex-end'} as const;
const ALINEAR_VERTICAL = {centro: 'center', arriba: 'flex-start', abajo: 'flex-end'} as const;

/** La caja de una capa (S-038): un div absoluto de ese tamaño con el contenido alineado adentro. */
const ConCaja = ({caja, children}: {caja: Caja; children: ReactNode}) => (
  <div
    style={{
      position: 'absolute',
      left: caja.x,
      top: caja.y,
      width: caja.ancho,
      height: caja.alto,
      display: 'flex',
      justifyContent: JUSTIFICAR[caja.alinear ?? 'centro'],
      alignItems: ALINEAR_VERTICAL[caja.vertical ?? 'centro'],
    }}
  >
    {children}
  </div>
);

export type {Plan} from '../logica/plan';

/** Lo que el Montaje le completa a cada capa: `estilo` y `formato` son del plan, no de la capa. */
type Ctx = {estilo: Estilo; formato: 'reel'};

// ponytail: las props de cada componente vienen del JSON sin tipo (el plan es la unica
// fuente); se pasan tal cual. El registro de nombres validos vive en logica/plan.ts.
type Props = Record<string, any>;

/** La ventana de una capa: existe entre `desde_s` y `hasta_s`, sin tocar el reloj. */
const Ventana = ({desde_s, hasta_s, children}: {desde_s: number; hasta_s: number; children: ReactNode}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps;
  return t >= desde_s && t < hasta_s ? <>{children}</> : null;
};

/** Una capa: con `caja` va dentro de un div absoluto alineado; sin ella, como siempre. */
const dibujarCapa = (capa: Capa, ctx: Ctx): ReactNode => {
  const contenido = dibujarContenido(capa, ctx);
  return capa.caja ? <ConCaja caja={capa.caja}>{contenido}</ConCaja> : contenido;
};

/** El componente del registro, con `estilo`/`formato` del plan y el resto de `props`. */
const dibujarContenido = (capa: Capa, ctx: Ctx): ReactNode => {
  const p = (capa.props ?? {}) as Props;
  const hijos = (): ReactNode[] => dibujarCapas((p.hijos ?? []) as Capa[], ctx);

  switch (capa.componente) {
    case 'FraseClave':
      return <FraseClave estilo={ctx.estilo} formato={ctx.formato} {...p} />;
    case 'Contador':
      return <Contador estilo={ctx.estilo} formato={ctx.formato} {...p} />;
    case 'TarjetaTitulo':
      return <TarjetaTitulo estilo={ctx.estilo} formato={ctx.formato} {...p} />;
    case 'RotuloEnlace':
      return <RotuloEnlace estilo={ctx.estilo} formato={ctx.formato} {...p} />;
    case 'Lienzo':
      return <Lienzo estilo={ctx.estilo} inicio_s={p.inicio_s} fondo={p.fondo} hijos={hijos()} />;
    case 'MaquinaEscribir':
      return <MaquinaEscribir estilo={ctx.estilo} {...p} />;
    case 'Pop':
      return <Pop estilo={ctx.estilo} inicio_s={p.inicio_s} hijos={hijos()} />;
    case 'Escalonado':
      return <Escalonado estilo={ctx.estilo} inicio_s={p.inicio_s} direccion={p.direccion} hijos={hijos()} />;
    case 'Brillo':
      return <Brillo estilo={ctx.estilo} {...p} />;
    case 'Marca':
      return <Marca estilo={ctx.estilo} {...p} />;
    case 'Lista':
      return <Lista estilo={ctx.estilo} {...p} />;
    case 'Flujo':
      return <Flujo estilo={ctx.estilo} {...p} />;
    case 'DosColumnas':
      return <DosColumnas estilo={ctx.estilo} {...p} />;
    default:
      // plan.ts ya lo rechazo antes de dibujar; aca no se llega.
      throw new Error(`plan: capa (${capa.componente}): componente desconocido`);
  }
};

/** Las capas en el orden del plan: la ultima queda arriba. */
const dibujarCapas = (capas: Capa[], ctx: Ctx): ReactNode[] =>
  capas.map((capa, i) => (
    <Ventana key={i} desde_s={capa.desde_s} hasta_s={capa.hasta_s}>
      {dibujarCapa(capa, ctx)}
    </Ventana>
  ));

/** La persona: el video base, con el encuadre y (si hay) el zoom de enfasis y el desenfoque de entrada. */
const Persona = ({plan, ctx}: {plan: Plan; ctx: Ctx}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps;
  const zoom = plan.zoom as {inicio_s: number; hasta_s: number; origen_y: number} | null;
  const video = (
    <OffthreadVideo
      src={staticFile(plan.video.archivo)}
      muted={!!plan.audio}
      style={{width: '100%', height: '100%'}}
    />
  );
  const conZoom =
    zoom && t < zoom.hasta_s ? (
      <ZoomEnfasis estilo={ctx.estilo} inicio_s={zoom.inicio_s} origen_y={zoom.origen_y} hijos={video} />
    ) : (
      video
    );
  const capa = (
    <Encuadre
      estilo={ctx.estilo}
      cortes={plan.encuadre.cortes}
      origen_y={plan.encuadre.origen_y}
      hijos={
        <Movimiento estilo={ctx.estilo} zooms={plan.zooms} camara={plan.camara} hijos={conZoom} />
      }
    />
  );
  return plan.entrada_desenfoque ? <EntradaDesenfoque estilo={ctx.estilo} hijos={capa} /> : capa;
};

/**
 * S-154: las ventanas de b-roll (A-050) a pantalla completa sobre la persona y los paneles.
 * Cada clip arranca en su cuadro 0 al comienzo de la ventana (el `Sequence` reinicia el
 * reloj) y se corta en `hasta_s`; si el clip es mas corto, Remotion sostiene su ultimo cuadro.
 */
const Broll = ({plan}: {plan: Plan}) => {
  const {fps} = useVideoConfig();
  return (
    <>
      {(plan.broll ?? []).map((b, i) => {
        const desde = Math.round(b.desde_s * fps);
        const hasta = Math.round(b.hasta_s * fps);
        return (
          <Sequence key={i} from={desde} durationInFrames={Math.max(1, hasta - desde)} layout="none">
            <AbsoluteFill>
              <OffthreadVideo
                src={staticFile(b.src)}
                muted
                style={{width: '100%', height: '100%', objectFit: 'cover'}}
              />
            </AbsoluteFill>
          </Sequence>
        );
      })}
    </>
  );
};

/**
 * El video entero desde un plan en JSON (B09-B10): la persona (video + encuadre + zoom),
 * los paneles con sus capas, las capas del plan, la luz y el fundido. Ningun video tiene
 * codigo propio: cambia solo el JSON.
 */
export const Montaje = (plan: Plan) => {
  validar(plan);
  usarFuentes(plan.estilo);
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps;
  const ctx: Ctx = {estilo: plan.estilo, formato: plan.formato};
  const panel = plan.paneles.find((p) => t >= p.desde_s && t < p.hasta_s);
  // S-046: control sin graficos. La persona (encuadre, zoom, desenfoque, luz, fundido) es
  // la misma; solo se saltan las capas del plan y las del panel.
  const solo = !!plan.solo_persona;

  return (
    <AbsoluteFill style={{backgroundColor: plan.estilo.colores.fondo_oscuro}}>
      {/* S-120: las transiciones envuelven el cuadro (persona, paneles y capas); la luz
          y el fundido final van aparte, por encima y sin cambiar. */}
      <Transicion transiciones={plan.transiciones}>
        {panel ? (
          <DisenoPanel
            estilo={plan.estilo}
            formato={plan.formato}
            inicio_s={panel.desde_s}
            persona={<Persona plan={plan} ctx={ctx} />}
            panel={solo ? null : dibujarCapas(panel.capas, ctx)}
            persona_ojos_y={panel.persona_ojos_y}
            solo_persona={solo}
          />
        ) : (
          <Persona plan={plan} ctx={ctx} />
        )}
        {/* S-154: el b-roll va sobre la persona y los paneles; `solo_persona` no lo saca. */}
        <Broll plan={plan} />
        {solo ? null : dibujarCapas(plan.capas, ctx)}
      </Transicion>
      {plan.luz ? (
        // Solo la luz: sin `antes`/`despues` (la pila del plan no corta imagen, la pone el montaje).
        <TransicionLuz estilo={plan.estilo} centro_s={plan.luz.centro_s} antes={null} despues={null} />
      ) : null}
      {plan.fundido ? <FundidoNegro estilo={plan.estilo} fin_s={plan.fundido.fin_s} /> : null}
      {plan.audio ? <Audio src={staticFile(plan.audio.archivo)} /> : null}
    </AbsoluteFill>
  );
};
