/**
 * Curvas y tiempos puros de las primitivas de gráficos (S-013), sin React: se pueden correr con `node`.
 * Todos los tiempos son segundos desde el inicio de la composición.
 */

/** Curva con freno: arranca rápido y termina suave (la familia de `Easing.out` de Remotion). */
export const freno = (t: number): number => 1 - (1 - t) ** 3;

/** Avance 0..1 de una animación que dura `s` desde `inicio_s`; 0 antes y 1 después. */
export const avance = (t: number, inicio_s: number, s: number): number =>
  s <= 0 ? (t < inicio_s ? 0 : 1) : Math.min(1, Math.max(0, (t - inicio_s) / s));

/** Asentamiento (EDITING_STYLE.md §7): de `escala_inicial` a 1 con freno; nunca por debajo de 1. */
export const escalaAsentamiento = (t: number, inicio_s: number, s: number, escala_inicial: number): number =>
  Math.max(1, escala_inicial + (1 - escala_inicial) * freno(avance(t, inicio_s, s)));

/** Pop con rebote: 0 → `escala_max` (al 60 % del tiempo) → 1. */
export const escalaPop = (t: number, inicio_s: number, s: number, escala_max: number): number => {
  const x = avance(t, inicio_s, s);
  return x <= 0.6 ? escala_max * freno(x / 0.6) : escala_max + (1 - escala_max) * freno((x - 0.6) / 0.4);
};

/** Opacidad del pop: 0 → 1 en el primer tercio. */
export const opacidadPop = (t: number, inicio_s: number, s: number): number =>
  Math.min(1, avance(t, inicio_s, s) * 3);

/** Máquina de escribir: caracteres visibles de un texto de `total` a `cps` por segundo. */
export const caracteresVisibles = (t: number, inicio_s: number, cps: number, total: number): number =>
  Math.min(total, Math.max(0, Math.floor((t - inicio_s) * cps + 1e-9)));
