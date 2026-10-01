import {useCurrentFrame, useVideoConfig} from 'remotion';
import {type Estilo, usarFuentes} from '../estilo';
import {Lienzo} from '../componentes/graficos/Lienzo';
import {Lista, type ItemLista} from '../componentes/graficos/Lista';
import {Marca} from '../componentes/graficos/Marca';

export type PropsFuncionales = {
  estilo: Estilo;
  formato: 'reel';
  /** La lista de PASOS a dibujar; sin ella, la de S-016 (la que mide test_funcionales). */
  items?: ItemLista[];
  x0?: number;
  y0?: number;
  tamano_px?: number;
};

const CENTRO_X = 540;
const Y_TEXTO = 500;
const Y_FLECHA = 800;
const TEXTO_PX = 64;
const FIN_CONTRASTE_S = 2.5;

const ITEMS: ItemLista[] = [
  {texto: 'Idea', aparece_s: 2.6},
  {texto: 'Prueba con *usuarios* reales', aparece_s: 3.2},
  {texto: 'Pablo revisa cada resultado antes de publicar nada en ningún lado', aparece_s: 3.8},
];

/** Composición de prueba de Marca y Lista (S-016): CONTRASTE (0-2,4 s) y PASOS (2,5-5 s). */
export const DemoFuncionales = ({estilo, items = ITEMS, x0 = 65, y0 = 700, tamano_px}: PropsFuncionales) => {
  usarFuentes(estilo);
  const t = useCurrentFrame() / useVideoConfig().fps;
  const centrado = {position: 'absolute' as const, left: 0, width: '100%', textAlign: 'center' as const};

  return (
    <Lienzo
      estilo={estilo}
      fondo="oscuro"
      inicio_s={0}
      hijos={
        <>
          <div
            style={{
              ...centrado,
              top: Y_TEXTO,
              transform: 'translateY(-50%)',
              opacity: t < 0.1 ? 0 : 1,
              fontFamily: estilo.tipografias.texto.familia,
              fontWeight: 700,
              fontSize: TEXTO_PX,
              color: estilo.colores.texto_sobre_oscuro,
            }}
          >
            Escribir código
          </div>

          <div style={{display: t < FIN_CONTRASTE_S ? 'block' : 'none'}}>
            <Marca estilo={estilo} tipo="x" x={CENTRO_X} y={Y_TEXTO} tamano_px={200} inicio_s={1.2} />
            <Marca estilo={estilo} tipo="flecha_arriba" x={CENTRO_X} y={Y_FLECHA} tamano_px={160} inicio_s={1.5} />
          </div>

          <Lista estilo={estilo} items={items} x0={x0} y0={y0} tamano_px={tamano_px} />
        </>
      }
    />
  );
};
