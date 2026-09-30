import {Composition} from 'remotion';
import prueba from '../props/prueba.json';
import {Prueba, type PropsPrueba} from './composiciones/Prueba';

const PROPS = prueba as PropsPrueba;

export const RemotionRoot = () => {
  const reel = PROPS.estilo.formatos.reel;

  return (
    <Composition
      id="Prueba"
      component={Prueba}
      durationInFrames={60}
      fps={reel.fps}
      width={reel.ancho}
      height={reel.alto}
      defaultProps={PROPS}
    />
  );
};
