/**
 * Regla de achique (S-023), pura (sin React ni DOM) para poder probarla con `node`.
 * La usan Contador y MaquinaEscribir.
 */

/**
 * Tamaño con que un texto de `natural_px` entra en `disponible_px` a `tamano_px`:
 * si entra, el tamaño; si no, el proporcional que entra, nunca menos que `piso × tamano_px`.
 */
export const caber = (
  natural_px: number,
  disponible_px: number,
  tamano_px: number,
  piso = 0.7
): number =>
  natural_px <= disponible_px
    ? tamano_px
    : Math.max(piso * tamano_px, (tamano_px * disponible_px) / natural_px);
