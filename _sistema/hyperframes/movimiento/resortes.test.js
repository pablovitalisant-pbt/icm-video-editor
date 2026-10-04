"use strict";
// S-076: resortes de forma cerrada para animar con GSAP.
// Se escriben antes que la biblioteca: tienen que fallar hasta que resortes.js exista.

const test = require("node:test");
const assert = require("node:assert");
const fs = require("node:fs");
const path = require("node:path");

const RUTA = path.join(__dirname, "resortes.js");
const NOMBRES = ["seco", "medio", "pesado", "jugueton"];

let cache = null;
function resortes() {
  if (cache === null) cache = require("./resortes.js");
  return cache;
}

test("1. require da un objeto con todas las funciones y las cuatro durezas", () => {
  const R = resortes();
  ["paso", "asienta", "mitad", "sobrepaso", "curva", "dura", "hacia"].forEach((f) => {
    assert.strictEqual(typeof R[f], "function", "falta la funcion " + f);
  });
  assert.deepStrictEqual(Object.keys(R.PRESETS).sort(), ["jugueton", "medio", "pesado", "seco"]);
  NOMBRES.forEach((n) => {
    assert.strictEqual(typeof R.PRESETS[n].respuesta, "number", n);
    assert.strictEqual(typeof R.PRESETS[n].amortiguacion, "number", n);
  });
});

test("2. paso vale 0 en tau = 0 y en tau negativo, y tiende a 1 a los 5 s", () => {
  const R = resortes();
  NOMBRES.forEach((n) => {
    assert.strictEqual(R.paso(0, n), 0, n + " en tau = 0");
    assert.strictEqual(R.paso(-0.5, n), 0, n + " en tau negativo");
    assert.ok(Math.abs(1 - R.paso(5, n)) < 1e-6, n + " a los 5 s: " + R.paso(5, n));
  });
});

test("3. pesado nunca pasa de 1 (muestreado cada 1 ms durante 3 s)", () => {
  const R = resortes();
  let maximo = -Infinity;
  for (let i = 0; i <= 3000; i++) {
    const v = R.paso(i / 1000, "pesado");
    assert.ok(Number.isFinite(v), "no finito en " + i / 1000);
    if (v > maximo) maximo = v;
  }
  assert.ok(maximo <= 1 + 1e-9, "maximo " + maximo);
});

test("4. sobrepaso medido por muestreo coincide con la tabla y con sobrepaso()", () => {
  const R = resortes();
  const rangos = { seco: [0.01, 0.02], medio: [0.002, 0.01], jugueton: [0.18, 0.22] };
  Object.keys(rangos).forEach((n) => {
    let maximo = -Infinity;
    for (let i = 0; i <= 300000; i++) {
      const v = R.paso(i * 1e-5, n);
      if (v > maximo) maximo = v;
    }
    const medido = maximo - 1;
    assert.ok(medido >= rangos[n][0] && medido <= rangos[n][1], n + " medido " + medido);
    assert.ok(Math.abs(medido - R.sobrepaso(n)) < 0.002, n + " formula " + R.sobrepaso(n));
  });
  assert.strictEqual(R.sobrepaso("pesado"), 0);
});

test("5. asienta: desde ahi |1 - paso| < eps y 5 ms antes todavia no", () => {
  const R = resortes();
  const eps = 1e-3;
  NOMBRES.forEach((n) => {
    const a = R.asienta(n);
    assert.ok(a > 0 && a < 5, n + " asienta " + a);
    for (let k = 0; k <= 4000; k++) {
      const t = a + 1e-6 + k / 1000;
      if (t > 5) break;
      assert.ok(Math.abs(1 - R.paso(t, n)) < eps, n + " en " + t);
    }
    assert.ok(!(Math.abs(1 - R.paso(a - 0.005, n)) < eps), n + " 5 ms antes ya cumplia");
  });
  assert.ok(R.asienta("medio", 1e-6) > R.asienta("medio"), "eps propio");
});

test("6. mitad: paso(mitad) = 0,5 +- 0,01 en las cuatro", () => {
  const R = resortes();
  NOMBRES.forEach((n) => {
    const m = R.mitad(n);
    assert.ok(Math.abs(R.paso(m, n) - 0.5) <= 0.01, n + " paso(mitad) = " + R.paso(m, n));
  });
});

test("7. curva: bordes exactos y punto medio igual a paso", () => {
  const R = resortes();
  NOMBRES.forEach((n) => {
    const f = R.curva(n);
    assert.strictEqual(typeof f, "function", n);
    assert.strictEqual(f(0), 0, n + " f(0)");
    assert.strictEqual(f(1), 1, n + " f(1)");
    assert.strictEqual(f(1.5), 1, n + " f(1,5)");
    assert.strictEqual(f(0.5), R.paso(0.5 * R.asienta(n), n), n + " f(0,5)");
  });
});

test("8. hacia: agrega duration y ease sin tocar el objeto que se le paso", () => {
  const R = resortes();
  const vars = { y: 0 };
  const r = R.hacia("medio", vars);
  assert.strictEqual(r.y, 0);
  assert.strictEqual(r.duration, R.dura("medio"));
  assert.strictEqual(r.duration, R.asienta("medio"));
  assert.strictEqual(typeof r.ease, "function");
  assert.deepStrictEqual(vars, { y: 0 });
  assert.notStrictEqual(r, vars);
});

test("9. dureza como objeto: sin NaN, monotono y tiende a 1", () => {
  const R = resortes();
  const durezas = [
    { respuesta: 0.3, amortiguacion: 1.4 },
    // respuesta minima y muy amortiguado: lo que un cosh/sinh suelto desborda a NaN
    { respuesta: 0.05, amortiguacion: 3 },
  ];
  durezas.forEach((d) => {
    let previo = -Infinity;
    for (let i = 0; i <= 5000; i++) {
      const t = i / 1000;
      const v = R.paso(t, d);
      assert.ok(Number.isFinite(v), "no finito en " + t + " con " + JSON.stringify(d));
      assert.ok(v >= previo - 1e-12, "no monotono en " + t + " con " + JSON.stringify(d));
      previo = v;
    }
    assert.ok(Math.abs(1 - R.paso(5, d)) < 1e-6, "no tiende a 1 con " + JSON.stringify(d));
  });
});

test("10. un nombre que no existe lanza un Error que lo nombra", () => {
  const R = resortes();
  [
    () => R.paso(0.1, "noexiste"),
    () => R.asienta("noexiste"),
    () => R.mitad("noexiste"),
    () => R.sobrepaso("noexiste"),
    () => R.curva("noexiste"),
    () => R.dura("noexiste"),
    () => R.hacia("noexiste", {}),
  ].forEach((llamada) => {
    assert.throws(llamada, (e) => e instanceof Error && /noexiste/.test(e.message));
  });
});

test("11. sin estado: 100 valores en orden y al reves dan exactamente lo mismo", () => {
  const R = resortes();
  const tiempos = [];
  for (let i = 0; i < 100; i++) tiempos.push(i / 33);
  const directo = tiempos.map((t) => R.paso(t, "jugueton"));
  tiempos.forEach(() => {
    R.asienta("seco");
    R.curva("medio");
  });
  const alReves = [];
  for (let i = tiempos.length - 1; i >= 0; i--) alReves[i] = R.paso(tiempos[i], "jugueton");
  assert.deepStrictEqual(directo, alReves);
});

test("12. el archivo no usa window./document., Math.random, Date, temporizadores ni import/export", () => {
  const texto = fs.readFileSync(RUTA, "utf8");
  texto.split(/\r?\n/).forEach((linea, i) => {
    const n = i + 1;
    assert.ok(!/^\s*(import|export)\s/.test(linea), "import/export en la linea " + n);
    assert.ok(!/Math\.random/.test(linea), "Math.random en la linea " + n);
    assert.ok(!/\bDate\b/.test(linea), "Date en la linea " + n);
    assert.ok(
      !/\bsetTimeout\b|\bsetInterval\b|\brequestAnimationFrame\b/.test(linea),
      "temporizador en la linea " + n
    );
    if (/\bwindow\.|\bdocument\./.test(linea)) {
      assert.ok(
        /typeof window|typeof document|typeof module|module\.exports/.test(linea),
        "window./document. fuera de la deteccion de entorno, linea " + n
      );
    }
  });
});
