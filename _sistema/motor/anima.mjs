export function clamp(x, a = 0, b = 1) {
  return x < a ? a : x > b ? b : x;
}

export function spring(t, k = 170, d = 26) {
  if (t <= 0) return 0;
  const w0 = Math.sqrt(k);
  const z = d / (2 * w0);
  if (z < 1) {
    const wd = w0 * Math.sqrt(1 - z * z);
    return 1 - Math.exp(-z * w0 * t) * (Math.cos(wd * t) + (z * w0 / wd) * Math.sin(wd * t));
  }
  return 1 - Math.exp(-w0 * t) * (1 + w0 * t);
}

export const DUREZAS = {
  ui: [320, 30],
  normal: [170, 26],
  pesado: [120, 24],
  jugueton: [220, 14],
};

export function springDe(t, tipo) {
  const dureza = DUREZAS[tipo];
  if (!dureza) throw new Error(`dureza desconocida: ${tipo}`);
  return spring(t, dureza[0], dureza[1]);
}

export function track(t, keys, k = 170, d = 26) {
  let v = keys[0][1];
  for (let i = 1; i < keys.length; i++) {
    v += (keys[i][1] - keys[i - 1][1]) * spring(t - keys[i][0], k, d);
  }
  return v;
}

export function indicator(t, stops, ancho = 120) {
  const adelante = track(t, stops, 320, 30);
  const atras = track(t, stops, 140, 22);
  return { left: Math.min(adelante, atras), right: Math.max(adelante, atras) + ancho };
}

export function swapAlpha(t, tIn, tOut) {
  return Math.min(clamp((t - tIn - 0.08) / 0.12), clamp((tOut - 0.1 - t) / 0.1));
}

export function loopT(t, dur) {
  return ((t % dur) + dur) % dur;
}

export function rng(seed) {
  let a = seed >>> 0;
  return function () {
    a = (a + 0x6d2b79f5) >>> 0;
    let x = a;
    x = Math.imul(x ^ (x >>> 15), x | 1);
    x ^= x + Math.imul(x ^ (x >>> 7), x | 61);
    return ((x ^ (x >>> 14)) >>> 0) / 4294967296;
  };
}
