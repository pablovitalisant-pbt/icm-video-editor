import {Composition} from 'remotion';
import demoComparacion from '../props/demo-comparacion.json';
import demoComposicion from '../props/demo-composicion.json';
import demoContador from '../props/demo-contador.json';
import demoFrase from '../props/demo-frase.json';
import demoFuentes from '../props/demo-fuentes.json';
import demoFuncionales from '../props/demo-funcionales.json';
import demoGraficos from '../props/demo-graficos.json';
import demoMontaje from '../props/demo-montaje.json';
import demoPersona from '../props/demo-persona.json';
import demoTransiciones from '../props/demo-transiciones.json';
import prueba from '../props/prueba.json';
import {DemoComparacion, type PropsComparacion} from './composiciones/DemoComparacion';
import {DemoComposicion, type PropsComposicion} from './composiciones/DemoComposicion';
import {DemoContador, type PropsContador} from './composiciones/DemoContador';
import {DemoFrase, type PropsFraseClave} from './composiciones/DemoFrase';
import {DemoFuentes, type PropsFuentes} from './composiciones/DemoFuentes';
import {DemoFuncionales, type PropsFuncionales} from './composiciones/DemoFuncionales';
import {DemoGraficos, type PropsGraficos} from './composiciones/DemoGraficos';
import {Montaje, type Plan} from './composiciones/Montaje';
import {DemoPersona, type PropsPersona} from './composiciones/DemoPersona';
import {Prueba, type PropsPrueba} from './composiciones/Prueba';
import {DemoTransiciones, type PropsTransiciones} from './composiciones/DemoTransiciones';

const PROPS = prueba as PropsPrueba;
const PROPS_FRASE = demoFrase as unknown as PropsFraseClave;
const PROPS_CONTADOR = demoContador as unknown as PropsContador;
const PROPS_GRAFICOS = demoGraficos as unknown as PropsGraficos;
const PROPS_FUNCIONALES = demoFuncionales as unknown as PropsFuncionales;
const PROPS_FUENTES = demoFuentes as unknown as PropsFuentes;
const PROPS_COMPOSICION = demoComposicion as unknown as PropsComposicion;
const PROPS_COMPARACION = demoComparacion as unknown as PropsComparacion;
const PROPS_TRANSICIONES = demoTransiciones as unknown as PropsTransiciones;
const PROPS_PERSONA = demoPersona as unknown as PropsPersona;
const PROPS_MONTAJE = demoMontaje as unknown as Plan;

/** La duracion del Montaje sale del plan: `video.duracion_s` a los fps del estilo. */
const METADATA_MONTAJE = ({props}: {props: Plan}) => {
  const reel = props.estilo.formatos.reel;
  return {
    fps: reel.fps,
    width: reel.ancho,
    height: reel.alto,
    durationInFrames: Math.max(1, Math.round(props.video.duracion_s * reel.fps)),
  };
};

export const RemotionRoot = () => {
  const reel = PROPS.estilo.formatos.reel;

  return (
    <>
      <Composition
        id="DemoFuentes"
        component={DemoFuentes}
        durationInFrames={30}
        fps={reel.fps}
        width={reel.ancho}
        height={reel.alto}
        defaultProps={PROPS_FUENTES}
      />
      <Composition
        id="Prueba"
        component={Prueba}
        durationInFrames={60}
        fps={reel.fps}
        width={reel.ancho}
        height={reel.alto}
        defaultProps={PROPS}
      />
      <Composition
        id="DemoFrase"
        component={DemoFrase}
        // S-041: la demo de tarjetas dura hasta salida_s = 4,641 s + la salida de la frase.
        durationInFrames={150}
        fps={reel.fps}
        width={reel.ancho}
        height={reel.alto}
        defaultProps={PROPS_FRASE}
      />
      <Composition
        id="DemoContador"
        component={DemoContador}
        durationInFrames={75}
        fps={reel.fps}
        width={reel.ancho}
        height={reel.alto}
        defaultProps={PROPS_CONTADOR}
      />
      <Composition
        id="DemoGraficos"
        component={DemoGraficos}
        durationInFrames={120}
        fps={reel.fps}
        width={reel.ancho}
        height={reel.alto}
        defaultProps={PROPS_GRAFICOS}
      />
      <Composition
        id="DemoFuncionales"
        component={DemoFuncionales}
        durationInFrames={150}
        fps={reel.fps}
        width={reel.ancho}
        height={reel.alto}
        defaultProps={PROPS_FUNCIONALES}
      />
      <Composition
        id="DemoComposicion"
        component={DemoComposicion}
        durationInFrames={150}
        fps={reel.fps}
        width={reel.ancho}
        height={reel.alto}
        defaultProps={PROPS_COMPOSICION}
      />
      <Composition
        id="DemoComparacion"
        component={DemoComparacion}
        durationInFrames={180}
        fps={reel.fps}
        width={reel.ancho}
        height={reel.alto}
        defaultProps={PROPS_COMPARACION}
      />
      <Composition
        id="DemoTransiciones"
        component={DemoTransiciones}
        durationInFrames={180}
        fps={reel.fps}
        width={reel.ancho}
        height={reel.alto}
        defaultProps={PROPS_TRANSICIONES}
      />
      <Composition
        id="DemoPersona"
        component={DemoPersona}
        durationInFrames={150}
        fps={reel.fps}
        width={reel.ancho}
        height={reel.alto}
        defaultProps={PROPS_PERSONA}
      />
      <Composition
        id="Montaje"
        component={Montaje}
        durationInFrames={180}
        fps={reel.fps}
        width={reel.ancho}
        height={reel.alto}
        defaultProps={PROPS_MONTAJE}
        calculateMetadata={METADATA_MONTAJE}
      />
    </>
  );
};
