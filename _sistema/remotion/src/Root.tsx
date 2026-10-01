import {Composition} from 'remotion';
import demoContador from '../props/demo-contador.json';
import demoFrase from '../props/demo-frase.json';
import prueba from '../props/prueba.json';
import {DemoContador, type PropsContador} from './composiciones/DemoContador';
import {DemoFrase, type PropsFraseClave} from './composiciones/DemoFrase';
import {Prueba, type PropsPrueba} from './composiciones/Prueba';

const PROPS = prueba as PropsPrueba;
const PROPS_FRASE = demoFrase as unknown as PropsFraseClave;
const PROPS_CONTADOR = demoContador as unknown as PropsContador;

export const RemotionRoot = () => {
  const reel = PROPS.estilo.formatos.reel;

  return (
    <>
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
        durationInFrames={90}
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
    </>
  );
};
