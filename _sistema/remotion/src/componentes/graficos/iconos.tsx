import type {ReactNode} from 'react';

/**
 * Íconos de línea de las tarjetas (S-042). Trazos propios, simples, en una caja de 24 x 24
 * sin relleno: los dibuja `Icono` con el color y el grosor que le pasen.
 */
export const ICONOS: Record<string, ReactNode> = {
  // Globo de diálogo.
  charla: <path d="M4 5a2 2 0 0 1 2-2h12a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2H9l-5 4V5z" />,
  // Reloj de arena.
  reloj: (
    <>
      <path d="M6 3h12M6 21h12" />
      <path d="M8 3v3l4 6 4-6V3M8 21v-3l4-6 4 6v3" />
    </>
  ),
  // Billete.
  billete: (
    <>
      <rect x="2" y="6" width="20" height="12" rx="2" />
      <circle cx="12" cy="12" r="2.5" />
      <path d="M6 10v4M18 10v4" />
    </>
  ),
  // Dos flechas en círculo.
  ciclo: (
    <>
      <path d="M20 12a8 8 0 1 1-2.3-5.6" />
      <path d="M20 4v4h-4" />
    </>
  ),
  // Los signos < y >.
  codigo: <path d="M9 8l-4 4 4 4M15 8l4 4-4 4" />,
  // Cabeza y hombros.
  persona: (
    <>
      <circle cx="12" cy="8" r="3.5" />
      <path d="M5 20a7 7 0 0 1 14 0" />
    </>
  ),
  check: <path d="M4 12l5 5L20 6" />,
  x: <path d="M6 6l12 12M18 6L6 18" />,
};

export type PropsIcono = {
  /** Nombre en `ICONOS`; si no existe, el error lo nombra y lista los que hay. */
  nombre: string;
  tamano_px: number;
  color: string;
  grosor?: number;
};

export const Icono = ({nombre, tamano_px, color, grosor = 2}: PropsIcono) => {
  const trazo = ICONOS[nombre];
  if (trazo === undefined) {
    throw new Error(`icono "${nombre}" no existe; hay: ${Object.keys(ICONOS).join(', ')}`);
  }
  return (
    <svg
      viewBox="0 0 24 24"
      width={tamano_px}
      height={tamano_px}
      fill="none"
      stroke={color}
      strokeWidth={grosor}
      strokeLinecap="round"
      strokeLinejoin="round"
    >
      {trazo}
    </svg>
  );
};
