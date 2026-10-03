// Puente para probar `src/logica/tarjetas.ts` (TypeScript puro, S-040) desde los tests de
// Python. Node 22 corre el .ts tal cual (type stripping). Imprime un JSON por stdout; las
// aserciones viven en test_tarjetas_base.py.
// Los tokens salen del style-system.json real del estilo: si el estilo cambia, el puente lo ve.
import {readFileSync} from 'node:fs';
import {estiloApagado, estiloPildora, estiloTarjeta, tratamiento} from '../src/logica/tarjetas.ts';

const estilo = JSON.parse(
  readFileSync(new URL('../../../estilos/edicion/servicios-digitales-pbt/style-system.json', import.meta.url), 'utf8')
);

const clon = () => JSON.parse(JSON.stringify(estilo));
const error = (f) => {
  try {
    f();
    return null;
  } catch (e) {
    return String(e.message);
  }
};

const sinAcento = clon();
delete sinAcento.colores.texto_sobre_acento;

const sinTarjetas = clon();
delete sinTarjetas.formatos.reel.tarjetas;

const sinTratamiento = clon();
delete sinTratamiento.tratamiento_graficos;

console.log(
  JSON.stringify({
    tratamiento: {
      tarjetas: tratamiento(estilo),
      texto: tratamiento({...estilo, tratamiento_graficos: 'texto'}),
      sin_clave: tratamiento(sinTratamiento),
    },
    tarjeta_titulos: estiloTarjeta(estilo, 'reel', {nivel: 'titulos', i: 0}),
    tarjeta_texto: estiloTarjeta(estilo, 'reel', {nivel: 'texto'}),
    tarjeta_acento: estiloTarjeta(estilo, 'reel', {acento: true, nivel: 'titulos', i: 0}),
    tarjeta_giros: [0, 1, 4].map((i) => estiloTarjeta(estilo, 'reel', {nivel: 'texto', i}).transform),
    pildora: estiloPildora(estilo, 'reel'),
    apagado: estiloApagado(estilo, 'reel', 'texto'),
    error_texto_sobre_acento: error(() => estiloTarjeta(sinAcento, 'reel', {acento: true, nivel: 'titulos', i: 0})),
    error_tarjetas: error(() => estiloTarjeta(sinTarjetas, 'reel', {nivel: 'texto'})),
  })
);
