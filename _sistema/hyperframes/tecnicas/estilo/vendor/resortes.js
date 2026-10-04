"use strict";
// S-076: resortes de forma cerrada para animar con GSAP.
// Una funcion pura del tiempo: cualquier cuadro se puede pintar en cualquier orden.
// Sirve de las dos maneras: <script src="..."> deja un global Resortes; require() lo exporta.

(function (raiz) {
  "use strict";

  // Durezas: respuesta = segundos de un periodo sin amortiguar; amortiguacion = razon zeta.
  var PRESETS = {
    seco: { respuesta: 0.22, amortiguacion: 0.8 },
    medio: { respuesta: 0.4, amortiguacion: 0.86 },
    pesado: { respuesta: 0.5, amortiguacion: 1.0 },
    jugueton: { respuesta: 0.5, amortiguacion: 0.45 }
  };

  function params(dureza) {
    if (typeof dureza === "string") {
      if (Object.prototype.hasOwnProperty.call(PRESETS, dureza)) return PRESETS[dureza];
      throw new Error("dureza desconocida: " + dureza);
    }
    if (dureza && typeof dureza.respuesta === "number" && typeof dureza.amortiguacion === "number") {
      return dureza;
    }
    throw new Error("dureza desconocida: " + dureza);
  }

  // Valor del resorte en tau segundos desde que se solto.
  function paso(tau, dureza) {
    var p = params(dureza);
    if (tau <= 0) return 0;
    var w = (2 * Math.PI) / p.respuesta;
    var z = p.amortiguacion;
    if (z < 1) {
      var u = w * Math.sqrt(1 - z * z);
      return 1 - Math.exp(-z * w * tau) * (Math.cos(u * tau) + ((z * w) / u) * Math.sin(u * tau));
    }
    if (z === 1) return 1 - Math.exp(-w * tau) * (1 + w * tau);
    // Sobreamortiguado en dos exponenciales que decaen: cosh/sinh sueltos desbordan a NaN.
    var d = Math.sqrt(z * z - 1);
    var c = z / d;
    return 1 - 0.5 * ((1 + c) * Math.exp(-(z - d) * w * tau) + (1 - c) * Math.exp(-(z + d) * w * tau));
  }

  // Cuanto le falta para llegar (1 - paso), para el caso z >= 1: decrece sin oscilar.
  function resta(tau, w, z) {
    if (z === 1) return Math.exp(-w * tau) * (1 + w * tau);
    var d = Math.sqrt(z * z - 1);
    var c = z / d;
    return 0.5 * ((1 + c) * Math.exp(-(z - d) * w * tau) + (1 - c) * Math.exp(-(z + d) * w * tau));
  }

  // Segundos a partir de los cuales |1 - paso| queda por debajo de eps para siempre.
  function asienta(dureza, eps) {
    var p = params(dureza);
    if (eps === undefined) eps = 0.001;
    var w = (2 * Math.PI) / p.respuesta;
    var z = p.amortiguacion;
    var i;
    var lo;
    var hi;
    if (z >= 1) {
      lo = 0;
      hi = 1;
      while (resta(hi, w, z) >= eps && hi < 1e6) hi *= 2;
      for (i = 0; i < 60; i++) {
        var m = 0.5 * (lo + hi);
        if (resta(m, w, z) >= eps) lo = m;
        else hi = m;
      }
      return hi;
    }
    // Subamortiguado: |1 - paso| tiene picos en k*pi/u, con valor e^(-z*w*k*pi/u).
    var u = w * Math.sqrt(1 - z * z);
    var k = Math.floor((Math.log(1 / eps) * u) / (z * w * Math.PI));
    if (k < 0) k = 0;
    while (Math.exp((-z * w * (k + 1) * Math.PI) / u) >= eps) k++;
    while (k > 0 && Math.exp((-z * w * k * Math.PI) / u) < eps) k--;
    lo = (k * Math.PI) / u;
    var phi = Math.atan2((z * w) / u, 1);
    hi = lo + (Math.PI / 2 + phi) / u;
    for (i = 0; i < 60; i++) {
      var mm = 0.5 * (lo + hi);
      if (Math.abs(1 - paso(mm, p)) >= eps) lo = mm;
      else hi = mm;
    }
    return hi;
  }

  // Segundos hasta que paso llega a 0,5.
  function mitad(dureza) {
    var p = params(dureza);
    var lo = 0;
    var hi = asienta(dureza);
    for (var i = 0; i < 80; i++) {
      var m = 0.5 * (lo + hi);
      if (paso(m, p) < 0.5) lo = m;
      else hi = m;
    }
    return 0.5 * (lo + hi);
  }

  // Fraccion que se pasa del destino (0 si no rebota).
  function sobrepaso(dureza) {
    var z = params(dureza).amortiguacion;
    if (z >= 1) return 0;
    return Math.exp((-Math.PI * z) / Math.sqrt(1 - z * z));
  }

  // Funcion f(p) de 0 a 1 para el ease de GSAP.
  function curva(dureza) {
    var a = asienta(dureza);
    return function (p) {
      if (p <= 0) return 0;
      if (p >= 1) return 1;
      return paso(p * a, dureza);
    };
  }

  // La duration que le corresponde a esa curva.
  function dura(dureza) {
    return asienta(dureza);
  }

  // vars mas duration y ease, sin tocar el objeto que se paso.
  function hacia(dureza, vars) {
    var salida = {};
    for (var clave in vars) {
      if (Object.prototype.hasOwnProperty.call(vars, clave)) salida[clave] = vars[clave];
    }
    salida.duration = dura(dureza);
    salida.ease = curva(dureza);
    return salida;
  }

  var Resortes = {
    PRESETS: PRESETS,
    paso: paso,
    asienta: asienta,
    mitad: mitad,
    sobrepaso: sobrepaso,
    curva: curva,
    dura: dura,
    hacia: hacia
  };

  if (typeof module !== "undefined" && module.exports) {
    module.exports = Resortes;
  } else {
    raiz.Resortes = Resortes;
  }
})(typeof window !== "undefined" ? window : globalThis);
