# Motor de gráficos (`_sistema/motor/`)

Un video de gráficos es un programa: una página `index.html` con un canvas y una función `window.seek(t)` que dibuja el cuadro exacto del segundo `t`. El render la abre en el Chrome sin pantalla, la llama cuadro a cuadro y le pasa los cuadros a FFmpeg. Como cada cuadro es función del tiempo, el render da siempre lo mismo y un arreglo es editar el archivo y volver a renderizar (A-039). Qué dibujar y cómo se decide en `_sistema/graficos/DIRIGIR.md`; esto es cómo se escribe y se renderiza.

## Archivos

| Qué | Dónde |
|---|---|
| Resortes y ruido | `_sistema/motor/anima.mjs` (módulo ES, sin dependencias) |
| Render | `_sistema/motor/render.mjs` (Node; usa `puppeteer-core` y el Chrome sin pantalla de `_sistema/hyperframes`) |
| Subtítulos del estilo de edición | `_sistema/motor/subtitulos.mjs` (lee `graficos/subtitulos.json` de `_sistema/herramientas/subtitulos.py`) |
| Pictogramas (dibujos de las cosas) | `_sistema/motor/pictogramas.mjs` (S-139, S-141) con los dibujos de `_sistema/hyperframes/iconos/` |
| Texto que cabe en su marco | `_sistema/motor/texto.mjs` (módulo ES, sin dependencias; S-131) |
| Tests | `_sistema/motor/tests/*.test.mjs` (`node --test _sistema/motor/tests/*.test.mjs`) |

## Cómo se escribe `index.html` (en `videos/<id>/graficos/`)

```html
<!doctype html><meta charset="utf-8">
<style>
  @font-face{font-family:'Hanken';src:url('../../../_sistema/fuentes/HankenGrotesk-wght.ttf');font-weight:100 900;font-display:block}
  html,body{margin:0;background:transparent}
</style>
<canvas id="c" width="1080" height="1920"></canvas>
<script type="module">
import { spring, springDe, track, swapAlpha, rng, clamp } from '../../../_sistema/motor/anima.mjs';
const g = document.getElementById('c').getContext('2d');
const letras = Promise.all([400, 700].map(w => document.fonts.load(`${w} 64px "Hanken"`)));
window.seek = async (t) => {
  await letras;                       // sin esto, el primer cuadro sale con otra letra
  const persona = await fondo(t);     // el cuadro de la persona de ese segundo
  g.clearRect(0, 0, 1080, 1920);
  g.drawImage(persona, 0, 0, 1080, 1920);
  // ... lo que corresponda a t
};
</script>
```

- Reglas del render (no se discuten): nada de transiciones de CSS, `setTimeout`, `requestAnimationFrame`, estado que pase de un cuadro al otro ni `Math.random` (para azar, `rng(semilla)`). Todo lo que se mueve es un resorte de `anima.mjs`, nunca una curva a mano.
- `anima.mjs`: `spring(t, k, d)` (de 0 a 1; `t` ≤ 0 da 0), `springDe(t, tipo)` con `tipo` `'ui'` (interfaz, rápido), `'normal'`, `'pesado'` (títulos y números grandes) o `'jugueton'` (con sobrepaso visible); `track(t, [[t0, v0], [t1, v1], ...])` para un valor que cambia de destino varias veces sin cortarse; `swapAlpha(t, tEntra, tSale)` para el texto dentro de una caja que cambia; `rng(semilla)`; `clamp`.
- La persona recortada (A-044): con `--recorte` (la carpeta de `recorte.py`), `await persona(t)` da un canvas con la persona de ese segundo y transparente alrededor, y `await contorno(t, color)` uno con su silueta engordada pintada de `color` (el borde tipo sticker: se dibuja `contorno` y encima `persona`). Cada uno vale hasta la siguiente llamada a esa función. Nunca se recorta a la persona en la página ni se le hace un borde con filtros.
- Prohibido en `seek`: un filtro (`blur`, `drop-shadow`) sobre el lienzo entero o sobre una imagen del tamaño del lienzo en cada cuadro. Medido el 2026-10-08: el contorno con 6 `drop-shadow` llevaba el cuadro de 82 a 999 ms. Si hace falta un desenfoque grande, se dibuja a un cuarto del tamaño y se agranda. El render avisa (`AVISO: <ms> ms por cuadro`) cuando una página pasa de 200 ms por cuadro: se arregla antes de seguir.
- La persona: `await fondo(t)` da el cuadro de `render/persona.mp4` de ese segundo; `fondoInfo` = `{ancho, alto, fps}`. Se dibuja donde y como se quiera: a pantalla completa, achicada, recortada, en dos ventanas, desenfocada (`g.filter = 'blur(28px)'` antes de `drawImage`, y `g.filter = 'none'` después). El vidrio esmerilado es eso: la persona desenfocada recortada a la forma del panel (`g.save(); g.clip(forma); g.filter = ...; g.drawImage(...); g.restore()`).
- Letras: `@font-face` con las del estilo (`_sistema/fuentes/`) o, si el video tiene marca, las de `marcas/<dueño>/fuentes/` (A-043); se esperan con `document.fonts.load` antes de dibujar texto.
- Texto en un marco (A-044): primero se mide y después se dibuja el marco a su medida, nunca al revés. `import { medidor, ajustarTexto, cajaTexto, dibujarTexto } from '../../../_sistema/motor/texto.mjs'`; `const a = ajustarTexto(medidor(g, '<familia>', 700), texto, { ancho_max, alto_max, letra_max, letra_min, lineas_max })` da `{cabe, letra_px, lineas, ancho, alto}` (prueba de `letra_max` hacia abajo, partiendo en renglones); `cajaTexto(a, x, y, { relleno_x, relleno_y, alinear: 'centro'|'izq' })` da la caja `{x, y, w, h}` donde se dibuja el marco; `dibujarTexto(g, a, caja, { fuente, peso, color, alinear, relleno_x, relleno_y })` escribe los renglones dentro. Si `cabe` es `false`, el texto es demasiado largo para ese lugar: se acorta o se le da más lugar; nunca se dibuja así.
- Textos de los gráficos (A-044): cada texto que se escribe en pantalla va también a `graficos/textos.json` (`{"textos": [{"desde_s", "hasta_s", "texto", "grafico"}]}`) para el control de B10b. Con subtítulos, ninguno repite las palabras del subtítulo de ese momento.
- Imágenes que no se dibujan (el logo): se cargan con `new Image()` + `await img.decode()` una sola vez, fuera de `seek`, desde una ruta relativa.

## Pictogramas (A-047)

Las cosas que un gráfico muestra (objetos, personas, lugares, símbolos: un reloj, una jeringa, un hospital, un ojo) se dibujan con los 1.512 pictogramas de Phosphor Icons 2.1.1 (MIT), no con trazos a mano: un dibujo hecho punto por punto con `lineTo` sale como garabato (medido en `pbravo-medicina-reel-3`). A mano solo va la geometría simple: flechas, líneas, subrayados, marcos, cifras, formas del material del estilo. Los gráficos de datos (barras, tortas, líneas de tiempo, diagramas) se siguen dibujando con código: no son cosas.

- Buscar: `_sistema/hyperframes/iconos/CATALOGO.txt` con Grep, por lo que es la cosa en inglés (`nombre | categorías | tags`); no se lee entero.
- Pesos: un archivo por peso en `_sistema/hyperframes/iconos/`: `iconos-thin.svg`, `iconos-light.svg`, `iconos-regular.svg`, `iconos-bold.svg`, `iconos-fill.svg` (siluetas llenas), `iconos-duotone.svg` (línea y relleno). El peso y el tratamiento los dice la guía del estilo (su punto de pictogramas).
- Uso, fuera de `seek` una vez: `import { cargarPictogramas } from '../../../_sistema/motor/pictogramas.mjs'; const pics = await cargarPictogramas('../../../_sistema/hyperframes/iconos/iconos-<peso>.svg');`. En `seek`: `g.drawImage(pics.imagen('<nombre>', { px, linea, relleno, silueta, temblor, parte, recorte }), x, y)`.
  - `px` (lado, 200), `linea` y `relleno` (colores del estilo o de la marca; `relleno` solo existe en duotone).
  - `silueta: '<color>'`: la forma llena en un solo color (figura recortada).
  - `temblor: {amplitud, onda, semilla}`: el trazo deformado como hecho a mano.
  - `parte: {x, y, w, h}` (fracciones): solo un pedazo del dibujo.
  - `recorte: {borde, color, sombra}`: borde de papel alrededor de la silueta, con sombra (`sombra: null` la quita).
  - Dos pictogramas se combinan dibujando dos imágenes. Cada combinación de opciones se calcula una vez y se reutiliza: no suma tiempo por cuadro.
- El pictograma es materia prima, no el dibujo final: se trata como dice la guía del estilo y se compone para la idea de ese momento. Un nombre que no existe lanza `pictograma desconocido: ... (parecidos: ...)`.
- Los archivos de los pesos no van a git; si faltan, se arman con `_sistema\herramientas\.venv\Scripts\python.exe _sistema\herramientas\armar_iconos.py` (unos 60 s).

## Subtítulos

Si el video tiene `graficos/subtitulos.json` (B10b paso 1), la página los dibuja siempre igual con el módulo común, después de todo lo demás:

```js
import { cargarSubtitulos, dibujarSubtitulo } from '../../../_sistema/motor/subtitulos.mjs';
const subs = await cargarSubtitulos('subtitulos.json');   // fuera de seek, una vez
// al final de seek:
dibujarSubtitulo(g, t, subs, { y: <la altura de esta toma> });
```

- La letra es `subs.estilo.fuente` con `subs.estilo.peso`: se declara con `@font-face` con ese mismo nombre de familia (el archivo, de `_sistema/fuentes/` o de la marca del video) y se espera con `document.fonts.load` como las demás.
- Tamaño, color, palabra activa, palabras fuertes, si aparecen palabra por palabra, caja, contorno o sombra, animación y ancho máximo vienen del estilo dentro de `subtitulos.json`: no se cambian en la página. Lo único que decide la página es la altura (`y`) de cada momento; sin `y`, `centro_y_completa` del estilo.
- `dibujarSubtitulo` devuelve la caja que ocupó (`{x, y, ancho, alto}`) o `null`: sirve para que ningún gráfico se dibuje encima.
## Comandos (desde la raíz del ICM)

- Cuadros sueltos y hoja, sin render completo: `node _sistema\motor\render.mjs videos\<id>\graficos --fondo videos\<id>\render\persona.mp4 --recorte videos\<id>\render\recorte --cuadros <t1,t2,...> --hoja videos\<id>\graficos\hoja-<n>.png [--columnas 6]`. Deja cada cuadro en `graficos\cuadros\` y la hoja con el segundo debajo de cada uno.
- Render del candidato: `node _sistema\motor\render.mjs videos\<id>\graficos --fondo videos\<id>\render\persona.mp4 --recorte videos\<id>\render\recorte --dur <duracion_s de paquetes.json> --compuesto videos\<id>\render\candidato.mp4 [--fundido <s>]`. Cada cuadro del canvas es el cuadro final; el audio es el de `persona.mp4`. `--fundido <s>`: el cuadro entero va a negro en los últimos `s` segundos (el último cuadro, negro del todo); es el cierre del video cuando el estilo lo lleva (A-044: la persona ya no lo trae). Al lado deja `candidato.mp4.json` (`cuadros`, `ms_por_cuadro`, `segundos`, `segundos_fondo`, `fundido_s`). Un recorte de otro render de la persona sale con código 2: se vuelve a correr `recorte.py`.
- Volver a renderizar solo lo que cambió (A-046): el mismo comando del candidato con `--anterior videos\<id>\render\candidato.mp4 --tramos <a-b,c-d,...>` (segundos). Renderiza solo los cuadros de esos tramos y deja los demás del candidato anterior, con el mismo audio y el mismo `--fundido`; la salida puede ser el mismo archivo. Sirve cuando solo cambió `index.html`; si cambió `persona.mp4` o la duración, código 2: render completo. Después de armar la salida, el motor dibuja de nuevo un cuadro de afuera cada 0,25 s (y los vecinos de cada tramo) y lo compara con la salida: si algo de afuera cambió, hace solo el render completo y lo dice (`AVISO: fuera de los tramos cambió t=...`), así que no queda ninguna parte vieja (S-138). Lo único que no ve es un cambio de menos de 0,25 s que caiga entero entre dos cuadros comparados. Medido el 2026-10-09 en `pbravo-medicina-reel-2`: 137 cuadros nuevos y 200 comparados en 104 s, contra unos 220 s del candidato entero. Los cuadros de la persona quedan en `graficos\.fondo\<fps>\` y no se vuelven a sacar si el video no cambió.
- Control de la persona (A-045): `node _sistema\motor\render.mjs videos\<id>\graficos --fondo videos\<id>\render\persona.mp4 --recorte videos\<id>\render\recorte --control videos\<id>\graficos\control-persona.json --dur <duracion_s> [--paso 0.5]`. Cada medio segundo dibuja el cuadro dos veces con la persona marcada y mide cuánto de ella queda tapado por lo que se dibuja después (los subtítulos no cuentan) y si el borde cortado de su cuadro queda a la vista dentro de la pantalla. `TAPADA t=...` (más del 10 % tapado) y `CORTE t=...` (más de 20 px del borde a la vista) por cada cuadro; código 1 si hay alguno. Los cuadros dentro de una ventana de `broll` de `paquetes.json` (A-050) no se miden: van con `"broll": true` (S-155). Cada cuadro del json trae además `caja` (dónde quedó la persona, `[x, y, w, h]` en fracciones) y `firma` (el cuadro reducido a 6 × 10 colores, sin subtítulos), que usa `variedad.py` (S-143).
- Una tira de 12 cuadros seguidos, para ver cómo entra algo: `ffmpeg -v error -y -ss <t − 0,2> -i videos\<id>\render\candidato.mp4 -vf "scale=270:-2,tile=12x1" -frames:v 1 videos\<id>\graficos\tira-<t>.png`.
- El render tiene además un modo de capa transparente (`--dur` sin `--fondo`, con `--sobre` y `--candidato`, y un canvas `#vidrio` para el esmerilado): las etapas usan el de `--fondo`.

## Medido

- 2026-10-09, control de la persona sobre el candidato de `pbravo-medicina-reel-2` (53,8 s, 109 cuadros con persona): 109 tapadas (28 a 68 % del cuerpo bajo una franja negra y un panel crema que además dejaban vacía la mitad de abajo) y 93 cortes (la línea recta del encuadre sobre la cabeza); en unos 50 s.

- 2026-10-08, `pbravo-medicina-reel` (60 cuadros, 1080 × 1920): la página con croma propio y contorno de 6 `drop-shadow`, 999 ms por cuadro; sin el contorno, 82; sin contorno ni croma, 73; solo la persona, 64. El candidato de 59 s había tardado 29 min. Con `persona(t)` y `contorno(t)` de `--recorte`: 167 ms por cuadro; el candidato entero, 6,5 min (218 ms por cuadro con otros procesos a la vez).

- 2026-10-08, PC de Pablo (sin GPU): leer un cuadro del canvas, 12 a 14 ms; con la persona dibujada y vidrio, 77 a 155 ms por cuadro según lo que se dibuje: un reel de 55 s, entre 1 y 4,5 min de render. Sacar los cuadros de la persona: unos 2 s por cada 23 s de video.
- 2026-10-08, cuatro pruebas sobre los primeros 23,4 s de un testimonio: un agente hizo el tratamiento gráfico entero (plan, código, hojas, crítica, render) en 6 a 11 min.
- 2026-10-08: sin `await document.fonts.load(...)` en `seek`, el primer cuadro salía con otra letra.
- 2026-10-08, subtítulos (A-041) sobre la persona de `pbravo-ortodoncia-reel` con el estilo `servicios-digitales-pbt-jack-roberts`: 61 bloques de 2,6 palabras de promedio; se dibujan con la letra y la caja del estilo. Con `y` = 1190 (`centro_y_completa`) el subtítulo cae sobre la boca en esa toma: la altura se elige mirando `hoja-persona.jpg`.
