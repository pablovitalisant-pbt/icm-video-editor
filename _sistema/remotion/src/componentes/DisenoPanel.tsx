import type {ReactNode} from 'react';
import {AbsoluteFill, useCurrentFrame, useVideoConfig} from 'remotion';
import {type Estilo} from '../estilo';

export type PropsDisenoPanel = {
  estilo: Estilo;
  formato: 'reel';
  /** Segundo en que el panel reemplaza a la persona a pantalla completa (corte seco, §8). */
  inicio_s: number;
  /** Capa de video de la persona; el nodo se dibuja a tamano de pantalla completa. */
  persona: ReactNode;
  /** Contenido del panel, con sus propias animaciones (ej. un Escalonado de S-013). */
  panel: ReactNode;
};

// ponytail: los tokens que este componente usa, declarados aca (mismo criterio que Contador/Lienzo).
type Tokens = {panel: {y: number[]; margen_x: number}};

/** Persona + panel del estilo (EDITING_STYLE.md §12, perfil reel): el panel va arriba y la persona debajo. */
export const DisenoPanel = ({estilo, formato, inicio_s, persona, panel}: PropsDisenoPanel) => {
  const frame = useCurrentFrame();
  const {fps, width, height} = useVideoConfig();
  const tokens = (estilo.formatos[formato] as unknown as Tokens).panel;
  const [y0, y1] = tokens.y;
  const conPanel = frame >= inicio_s * fps;

  // La persona es un marco a pantalla completa; con panel se escala para llenar y1-alto
  // sin deformar (centrada en x, recortando a los lados) y se ancla arriba.
  const marco = conPanel ? {top: y1, height: height - y1} : {top: 0, height};
  const escala = conPanel ? `scale(${(height - y1) / height})` : 'none';

  return (
    <AbsoluteFill style={{backgroundColor: estilo.colores.fondo_oscuro}}>
      <div style={{position: 'absolute', left: 0, width, overflow: 'hidden', ...marco}}>
        <div style={{width, height, transform: escala, transformOrigin: 'center top'}}>{persona}</div>
      </div>
      {conPanel ? (
        <div
          style={{
            position: 'absolute',
            left: tokens.margen_x,
            top: y0,
            width: width - 2 * tokens.margen_x,
            height: y1 - y0,
            backgroundColor: estilo.colores.fondo_oscuro,
          }}
        >
          {panel}
        </div>
      ) : null}
    </AbsoluteFill>
  );
};
