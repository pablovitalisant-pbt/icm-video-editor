// Puente para probar `src/logica/golpes.ts` (TypeScript puro, S-041) desde los tests de
// Python. Node 22 corre el .ts tal cual (type stripping). Imprime un JSON por stdout; las
// aserciones viven en test_frase_tarjetas.py.
// Los tokens salen del estilo FIJO de prueba (tests/estilos/tarjetas.json), no del real: la
// medida es falsa (px = 60 x letras), asi el test calcula lo esperado a mano y no depende
// de la fuente.
import {readFileSync} from 'node:fs';
import {armarGolpes} from '../src/logica/golpes.ts';

const estilo = JSON.parse(readFileSync(new URL('./estilos/tarjetas.json', import.meta.url), 'utf8'));
const fr = estilo.formatos.reel.frase_clave;
const tk = estilo.formatos.reel.tarjetas;

const tokens = {
  ancho_max: fr.ancho_max,
  linea_fuerte_px: fr.linea_fuerte_px,
  max_palabras_por_linea: fr.max_palabras_por_linea,
  max_lineas_fuertes: fr.max_lineas_fuertes,
  relleno_horizontal_px: tk.relleno_titulos_px[1] + tk.relleno_titulos_px[3],
  borde_px: tk.borde_px,
};

const medir = (texto) => 60 * texto.length; // falsa: a proposito, para poder contarlo a mano

const tiempos = [1.939, 2.139, 2.88, 3.02, 3.6, 3.78];
const texto = ['NO', 'ELIMINA', 'LA', 'NECESIDAD', 'DE', 'DIRECCIÓN'];
const gancho = texto.map((t, i) => ({texto: t, inicio_s: tiempos[i]}));
const conAcento = gancho.map((p) => (p.texto === 'NO' ? {...p, acento: true} : p));

const sin = (g) => ({
  lineas: g.lineas.map((l) => ({
    texto: l.palabras.map((p) => p.texto),
    tamano_px: l.tamano_px,
    i: l.i,
  })),
  acento: g.acento,
  inicio_s: g.inicio_s,
  salida_s: g.salida_s,
});

console.log(
  JSON.stringify({
    gancho: armarGolpes(gancho, tokens, medir, 4.641).map(sin),
    acento_no: armarGolpes(conAcento, tokens, medir, 4.641).map(sin),
    larga: armarGolpes([{texto: 'A'.repeat(30), inicio_s: 1}], tokens, medir, 4.641).map(sin),
    una_por_linea: armarGolpes(gancho, {...tokens, max_palabras_por_linea: 1}, medir, 4.641).map(sin),
  })
);
