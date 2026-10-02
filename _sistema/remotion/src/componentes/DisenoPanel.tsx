import type {ReactNode} from 'react';
import {AbsoluteFill, useCurrentFrame, useVideoConfig} from 'remotion';
import {type Estilo} from '../estilo';

export type PropsDisenoPanel = {
  estilo: Estilo;
  formato: 'reel';
  /** Segundo en que el panel reemplaza a la persona a pantalla completa (corte seco, §8). */
  inicio_s: number;
  /** Capa de video de la persona; se dibuja a tamano de pantalla completa y se baja. */
  persona: ReactNode;
  /** Contenido del panel, con sus propias animaciones (ej. un Escalonado de S-013). */
  panel: ReactNode;
  /** Altura de los ojos en la capa de la persona (la mide el bloque B en el raw). */
  persona_ojos_y?: number;
  /** S-046: baja a la persona igual que un panel, pero no dibuja el panel (control sin graficos). */
  solo_persona?: boolean;
};

// ponytail: los tokens que este componente usa, declarados aca (mismo criterio que Contador/Lienzo).
type Tokens = {
  panel: {y: number[]; margen_x: number; cara_y: number[]; fondo?: string};
  persona: {ojos_y: number[]};
};

/** Persona + panel del estilo (EDITING_STYLE.md §12, perfil reel): el panel va arriba y la persona debajo. */
export const DisenoPanel = ({
  estilo,
  formato,
  inicio_s,
  persona,
  panel,
  persona_ojos_y,
  solo_persona,
}: PropsDisenoPanel) => {
  const frame = useCurrentFrame();
  const {fps, width, height} = useVideoConfig();
  const tokens = estilo.formatos[formato] as unknown as Tokens;
  const [y0, y1] = tokens.panel.y;
  const enPanel = frame >= inicio_s * fps;      // la persona se baja igual (S-046)
  const conPanel = enPanel && !solo_persona;    // pero sin `solo_persona` tambien se dibuja el panel
  // El fondo del panel puede nombrar otro color del estilo (S-040: `panel.fondo`); si no, fondo_oscuro.
  const nombreFondo = tokens.panel.fondo;
  const fondo = (nombreFondo ? estilo.colores[nombreFondo] : undefined) ?? estilo.colores.fondo_oscuro;

  // La persona no se achica: se baja entera para que sus ojos caigan en el medio de `cara_y`.
  // Lo que queda debajo del cuadro se recorta con el `overflow` del marco.
  const ojos_y = persona_ojos_y ?? (tokens.persona.ojos_y[0] + tokens.persona.ojos_y[1]) / 2;
  const desplazamiento = enPanel ? (tokens.panel.cara_y[0] + tokens.panel.cara_y[1]) / 2 - ojos_y : 0;

  return (
    <AbsoluteFill style={{backgroundColor: fondo}}>
      <div style={{position: 'absolute', left: 0, top: 0, width, height, overflow: 'hidden'}}>
        <div style={{width, height, transform: `translateY(${desplazamiento}px)`}}>{persona}</div>
      </div>
      {conPanel ? (
        // El fondo del panel tapa TODO el ancho desde y 0 hasta el pie del panel:
        // con la persona bajada, si no, se la ve a los costados.
        <div
          style={{
            position: 'absolute',
            left: 0,
            top: 0,
            width,
            height: y1,
            backgroundColor: fondo,
          }}
        />
      ) : null}
      {conPanel ? (
        <div
          style={{
            position: 'absolute',
            left: tokens.panel.margen_x,
            top: y0,
            width: width - 2 * tokens.panel.margen_x,
            height: y1 - y0,
            backgroundColor: fondo,
          }}
        >
          {panel}
        </div>
      ) : null}
    </AbsoluteFill>
  );
};
