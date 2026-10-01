// Puente para probar `src/logica/contador.ts` (TypeScript puro) desde los tests de Python.
// Node 22 corre el .ts tal cual (type stripping). Imprime un JSON por stdout; las
// aserciones viven en test_contador.py.
import {formatear, progreso, valorEn} from '../src/logica/contador.ts';

const VALOR = 3000000;
const INICIO = 0.2;
const CONTEO = 1.0;

const muestras = [];
for (let i = 0; i <= 200; i++) {
  const t = i / 100;
  muestras.push([t, valorEn(t, VALOR, INICIO, CONTEO)]);
}

console.log(
  JSON.stringify({
    formatear: {
      millones: formatear(3000000, 0, '.', ','),
      decimal: formatear(1234.5, 1, '.', ','),
      cero: formatear(0, 0, '.', ','),
      miles_de_millones: formatear(1234567890123, 0, '.', ','),
      separadores_al_reves: formatear(1234567.89, 2, ',', '.'),
    },
    progreso: {
      antes: progreso(0.19, INICIO, CONTEO),
      justo_en_inicio: progreso(INICIO, INICIO, CONTEO),
      mitad: progreso(0.7, INICIO, CONTEO),
      justo_en_fin: progreso(1.2, INICIO, CONTEO),
      despues: progreso(5, INICIO, CONTEO),
    },
    valor: {
      antes: valorEn(0.19, VALOR, INICIO, CONTEO),
      final: valorEn(1.2, VALOR, INICIO, CONTEO),
      muy_despues: valorEn(9, VALOR, INICIO, CONTEO),
      texto_final: formatear(valorEn(1.2, VALOR, INICIO, CONTEO), 0, '.', ','),
      texto_despues: formatear(valorEn(9, VALOR, INICIO, CONTEO), 0, '.', ','),
    },
    muestras,
  })
);
