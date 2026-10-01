/**
 * Lógica pura del contador (S-012), sin React: se puede correr con `node`.
 * Curva, valor en el tiempo y formato de la cifra (separadores chilenos, A-008).
 */

/** Curva con freno: arranca rápido y termina suave (la familia de `Easing.out` de Remotion). */
export const freno = (t: number): number => 1 - (1 - t) ** 3;

/** Progreso 0..1 de la cuenta: 0 hasta `inicio_s`, 1 desde `inicio_s + conteo_s`. */
export const progreso = (t: number, inicio_s: number, conteo_s: number): number => {
  if (conteo_s <= 0) {
    return t < inicio_s ? 0 : 1;
  }
  const x = (t - inicio_s) / conteo_s;
  if (x <= 0) {
    return 0;
  }
  if (x >= 1) {
    return 1;
  }
  return freno(x);
};

/**
 * Valor mostrado en el segundo `t`. Clavado a `valor` en los extremos para que
 * el último cuadro de la cuenta sea exactamente el valor final, sin redondeo.
 */
export const valorEn = (t: number, valor: number, inicio_s: number, conteo_s: number): number =>
  valor * progreso(t, inicio_s, conteo_s);

/** Texto de la cifra: `3000000` con 0 decimales y sep_miles "." → "3.000.000". */
export const formatear = (
  numero: number,
  decimales: number,
  sep_miles: string,
  sep_decimal: string
): string => {
  const [entera, decimal] = Math.abs(numero).toFixed(decimales).split('.');
  const miles = entera.replace(/\B(?=(\d{3})+(?!\d))/g, sep_miles);
  return decimal === undefined ? miles : `${miles}${sep_decimal}${decimal}`;
};
