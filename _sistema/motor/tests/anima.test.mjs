// S-104: pruebas de la biblioteca de animación (resortes de forma cerrada, track, ruido con semilla).
import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import {
  clamp, spring, springDe, DUREZAS, track, indicator, swapAlpha, loopT, rng,
} from "../anima.mjs";

test("spring: arranque, medio, reposo y sobrepaso", () => {
  assert.equal(spring(0), 0);
  assert.equal(spring(-1), 0);
  assert.equal(spring(-0.001), 0);

  const medio = spring(0.05);
  assert.ok(medio > 0 && medio < 0.5, `spring(0.05)=${medio} fuera de (0, 0.5)`);

  assert.ok(Math.abs(spring(3) - 1) < 0.001, `spring(3)=${spring(3)}`);

  let sobrepaso = false;
  for (let t = 0; t <= 1; t += 0.001) {
    if (spring(t, 220, 14) > 1) sobrepaso = true;
  }
  assert.ok(sobrepaso, "con k=220 d=14 nunca pasó de 1");
});

test("spring: caso crítico (d = 2·√k) nunca pasa de 1", () => {
  const d = 2 * Math.sqrt(170);
  for (let t = 0; t <= 3; t += 0.01) {
    const v = spring(t, 170, d);
    assert.ok(v <= 1, `spring(${t}, 170, ${d})=${v} pasó de 1`);
    assert.ok(v >= 0, `spring(${t}, 170, ${d})=${v} bajó de 0`);
  }
});

test("springDe: usa la dureza de su tipo; tipo desconocido lanza", () => {
  for (let t = 0; t <= 2; t += 0.01) {
    assert.equal(springDe(t, "ui"), spring(t, ...DUREZAS.ui));
    assert.equal(springDe(t, "normal"), spring(t, ...DUREZAS.normal));
    assert.equal(springDe(t, "pesado"), spring(t, ...DUREZAS.pesado));
    assert.equal(springDe(t, "jugueton"), spring(t, ...DUREZAS.jugueton));
  }
  assert.throws(() => springDe(0.5, "otro"));
});

test("track: antes del primer tiempo, cerca del valor, en reposo y continuo", () => {
  const keys = [[0, 0], [1, 100], [2, 50]];
  assert.equal(track(-1, keys), 0);

  const cerca = track(1.99, keys);
  assert.ok(Math.abs(cerca - 100) <= 2, `track(1.99)=${cerca}, esperaba 100 ±2`);

  const reposo = track(5, keys);
  assert.ok(Math.abs(reposo - 50) < 0.1, `track(5)=${reposo}, esperaba 50 ±0.1`);

  let prev = track(0, keys);
  for (let t = 0; t <= 5; t += 0.01) {
    const v = track(t, keys);
    assert.ok(Math.abs(v - prev) <= 5, `salto de ${Math.abs(v - prev)} en t=${t}`);
    prev = v;
  }
});

test("indicator: nunca más angosto que el ancho; mientras se mueve, más ancho", () => {
  const stops = [[0, 0], [1, 300]];
  const ancho = 120;

  let prev = null;
  for (let t = -0.5; t <= 4; t += 0.01) {
    const { left, right } = indicator(t, stops, ancho);
    assert.ok(right - left >= ancho, `t=${t}: ancho ${right - left} < ${ancho}`);
    prev = t;
  }
  assert.ok(prev !== null);

  // en pleno movimiento (apenas pasado el stop en t = 1) el borde de adelante va más rápido
  const enMovimiento = indicator(1.1, stops, ancho);
  assert.ok(enMovimiento.right - enMovimiento.left > ancho,
    `en movimiento el ancho fue ${enMovimiento.right - enMovimiento.left}`);
});

test("swapAlpha", () => {
  assert.equal(swapAlpha(0.5, 0, 1), 1);
  assert.equal(swapAlpha(0.05, 0, 1), 0);
  assert.equal(swapAlpha(0.95, 0, 1), 0);
});

test("loopT: da la vuelta en los dos sentidos", () => {
  assert.equal(loopT(-1, 10), 9);
  assert.equal(loopT(25, 10), 5);
});

test("rng: misma semilla, misma serie; semilla distinta, otra serie", () => {
  const serie = (seed) => {
    const r = rng(seed);
    return Array.from({ length: 100 }, () => r());
  };
  const a = serie(7);
  const b = serie(7);
  assert.deepEqual(a, b);
  for (const v of a) assert.ok(v >= 0 && v < 1, `${v} fuera de [0, 1)`);
  assert.notDeepEqual(a, serie(8));
});

test("determinismo: el módulo no usa Math.random ni Date", () => {
  const fuente = readFileSync(new URL("../anima.mjs", import.meta.url), "utf8");
  assert.ok(!fuente.includes("Math.random"), "el fuente usa Math.random");
  assert.ok(!fuente.includes("Date"), "el fuente usa Date");
});
