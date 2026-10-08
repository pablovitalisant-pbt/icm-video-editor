# HyperFrames — motor de los gráficos (A-022, A-023)

> Motor de los gráficos hasta el 2026-10-08. Desde A-039 las etapas usan `_sistema/motor/` (`_sistema/motor/CONTEXT.md`); esta carpeta queda para reproducir los videos hechos antes y su Chrome sin pantalla lo usa el motor nuevo.

Convierte páginas HTML animadas con GSAP en video, cuadro a cuadro, con Chrome sin pantalla y FFmpeg. En este ICM renderiza los gráficos de un video como UNA capa transparente que después se pone sobre el video de la persona. Los gráficos de las demos de un estilo de gráficos se renderizan igual.

Quién lo usa: las etapas que escriben gráficos (el catálogo de un estilo y los gráficos de un video). Este archivo es la referencia común: cómo es un proyecto, cómo se escribe un gráfico y con qué comandos se controla y se renderiza.

Documentación del motor en disco, sin red: `_sistema/hyperframes/node_modules/hyperframes/dist/docs/` (se lee como texto si hace falta algo que aquí no está).

## Comandos

Todos desde la raíz del ICM, con el lanzador (usa la versión instalada aquí, sin actualizarse y sin telemetría):

`pwsh -NoProfile -File _sistema\hyperframes\hf.ps1 <comando> <carpeta del proyecto> [opciones]`

(Sin PowerShell: `node _sistema/hyperframes/node_modules/hyperframes/bin/hyperframes.mjs <comando> ...` con las variables `HYPERFRAMES_NO_UPDATE_CHECK=1` y `HYPERFRAMES_NO_TELEMETRY=1`.)

| Comando | Para qué | Tiempo medido |
|---|---|---|
| `lint <proyecto>` | errores de estructura antes de abrir el navegador | 2 s |
| `check <proyecto> --json --at <segundos>` | abre la página y controla, en esos segundos del video: errores de la página, texto que se sale o se pisa, contraste, y que cada golpe aparezca a tiempo (`index.motion.json`). `--at` lleva los segundos donde cada gráfico está completo (en un video, el `check_at` de `paquetes.json`): sin `--at` mira 9 instantes repartidos y casi ningún gráfico se revisa completo. Largo: en segundo plano con `_sistema\herramientas\fondo.ps1` (el log es el JSON) | 11 instantes en 74 s |
| `snapshot <proyecto> --at 1.5,4.5 --no-end --output <carpeta>` | cuadros sueltos en PNG más `contact-sheet.jpg` (para mirar el gráfico). Los tiempos son del proyecto entero. Sin `--no-end` agrega además el último cuadro del proyecto | 7 s |
| `render <proyecto> --format webm --output <archivo.webm>` | la capa transparente (VP9 con alfa), a 30 cuadros por segundo. Con `--fps 240`, la capa para `_sistema\herramientas\desenfoque.py` (el render final con desenfoque de movimiento). Largo: en segundo plano con `_sistema\herramientas\fondo.ps1` | 8 s de video en 31 s; un reel de 60 s en unos 4 min |

Fuera del motor: `_sistema\herramientas\.venv\Scripts\python.exe _sistema\herramientas\revisar_kit.py <carpeta del proyecto> [--check <salida de check>] [--salida <archivo.json>]` (al instante). Dice, por archivo, qué variable `var(--...)`, clase `k-...` o pictograma no existe, qué colores están escritos a mano (con la variable del kit que vale lo mismo) y, con `--check`, cada hallazgo de disposición de `check`. Es el que decide si el proyecto está bien: `check` informa un texto desbordado con severidad `info` y `"ok": true` (medido el 2026-10-03: así pasaron tres letreros con las letras fuera de su bloque), y una variable que no existe no da ningún error.

Y `_sistema\herramientas\.venv\Scripts\python.exe _sistema\herramientas\franjas.py <carpeta del proyecto> [--salida <archivo.json>]` (2 s con 8 gráficos): abre cada gráfico solo, en el segundo en que ya está completo, con el navegador del motor (las cajas las saca `_sistema/hyperframes/cajas.mjs`), y dice qué bloque está medio vacío (regla 18).

Leer los hallazgos de `check` (cada uno trae el archivo, el elemento y el segundo):

- `motion_appears_late`: el elemento de un golpe no se ve a tiempo. Se corrige el segundo de su `fromTo`. Si dice `never reaches visible opacity` y el elemento sí se ve en el cuadro, es que no tiene caja propia (mide 0 × 0 porque sus hijos van con `position: absolute`): regla 4.
- `text_box_overflow`, `container_overflow`, `text_occluded`, `content_overlap` y parecidos: un texto se sale de su bloque, un bloque se sale de su contenedor, algo tapa un texto o dos elementos se pisan. Son reales aunque digan `info`: se corrigen con lo que dice su `fixHint` (agrandar el bloque, achicar la letra, mover). No se tapan con `data-layout-allow-overflow` ni `data-layout-allow-occlusion` (`revisar_kit.py` los rechaza).
- `contrast_aa_failure` con el mismo color de letra y de fondo (por ejemplo "1:1", `rgb(0,0,0)` sobre `rgb(0,0,0)`): el control mide el fondo en las esquinas del rectángulo del texto; en un texto angosto y girado esas esquinas caen fuera de su bloque, sobre lo transparente. No se cambia el color: se agranda el bloque que lleva el texto para que las esquinas caigan adentro, o el giro se pone en el bloque y no en el texto (medido el 2026-10-03).
- Lo que se superpone a propósito (un sticker sobre otro) se marca en el elemento con `data-layout-allow-overlap`.
- Aviso de `lint` `gsap_undefined_css_variable` con una variable que sí está en `estilo/base.css` (por ejemplo `tl.to(el, { fill: "var(--color-acento-1)" })`): es falso, `lint` no lee el kit. Se deja. Si la variable existe lo dice `revisar_kit.py`.

Poner la capa sobre un video (FFmpeg):

`ffmpeg -v error -y -i <video.mp4> -c:v libvpx-vp9 -i <capa.webm> -filter_complex "[0:v][1:v]overlay=0:0:format=auto:shortest=1[v]" -map "[v]" -map 0:a? -c:v libx264 -crf 16 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a copy <salida.mp4>`

El `-c:v libvpx-vp9` delante de la capa es obligatorio: el decodificador `vp9` por defecto pierde la transparencia y la capa tapa todo el video.

## Un proyecto

```
<proyecto>/
  index.html            monta cada gráfico en su tiempo (fondo transparente)
  index.motion.json     qué tiene que estar visible y cuándo (lo controla check)
  estilo/               copia del kit del estilo de gráficos: base.css, fuentes/, vendor/gsap.min.js, vendor/resortes.js
  compositions/<id>.html  un archivo por gráfico
  iconos/iconos.svg     los pictogramas (copia de `_sistema/hyperframes/iconos/iconos.svg`)
  assets/               imágenes que no se dibujan (logo, capturas), copiadas aquí
```

En el proyecto de gráficos de un video, `index.html`, `index.motion.json`, `estilo/`, `iconos/` y el esqueleto de cada `compositions/<id>.html` los genera `_sistema\herramientas\armar_graficos.py`: no se escriben a mano. A mano se escribe solo el contenido de cada `compositions/<id>.html`.

## Cómo se escribe un gráfico (`compositions/<id>.html`)

Estructura (la del esqueleto; no se cambia):

```html
<template id="g03-template">
  <div id="root" data-composition-id="g03" data-width="1080" data-height="1920" data-duration="5.64">
    <!-- elementos del gráfico -->
    <style> /* estilos de este gráfico */ </style>
    <script src="estilo/vendor/gsap.min.js"></script>
    <script src="estilo/vendor/resortes.js"></script>
    <script>
      (function () {
        var tl = gsap.timeline({ paused: true });
        /* animación */
        window.__timelines = window.__timelines || {};
        window.__timelines["g03"] = tl;
      })();
    </script>
  </div>
</template>
```

Reglas (cada una evita una falla comprobada o documentada por el motor):

1. Todo el archivo es un solo `<template>`. Los `<style>` y `<script>` van adentro del `<template>`: el motor solo copia lo que está adentro.
2. Ids y clases propios llevan el prefijo del gráfico (`g03-...`); los selectores de CSS empiezan con `[data-composition-id="g03"]`. Así dos gráficos no se pisan.
3. Una sola línea de tiempo: `gsap.timeline({ paused: true })`, armada de corrido (sin esperar nada) y registrada en `window.__timelines["<id>"]`. Los tiempos son segundos desde el inicio DEL GRÁFICO (los `t` de `paquetes.json`), como tercer argumento: `tl.fromTo(el, {...}, {...}, 1.79)`.
4. Cada golpe tiene un elemento con el id de su `selector` (`g03-g1`, `g03-g2`...). Ese elemento tiene que verse (opacidad 0,5 o más) antes de 0,25 s después de su `t`: `check` lo controla. Y lo que entra con él se tiene que leer en su palabra, a más tardar 0,15 s después de su `t`: lo mide `_sistema\herramientas\movimiento.py` sobre la capa renderizada (hallazgo `tarde`). Y tiene que tener caja propia (ancho y alto mayores que 0): si es un contenedor que agrupa hijos con `position: absolute`, se le da `position: absolute; left: 0; top: 0; width: 1080px; height: 1920px` (el lienzo entero; los hijos conservan sus medidas). A ese contenedor se le anima solo la opacidad o un desplazamiento; la escala y el giro van en sus hijos.
5. Las entradas se escriben con `fromTo` (estado inicial y final en la línea de tiempo). No dejar elementos ocultos por CSS para mostrarlos después con `to`.
6. Prohibido, porque el render salta de cuadro en cuadro y no "reproduce": transiciones y animaciones de CSS (`transition`, `@keyframes`), `setTimeout`, `setInterval`, `requestAnimationFrame`, `Date`, `Math.random()`, repeticiones infinitas (`repeat: -1`). Y lo que hace que el mismo cuadro se pinte distinto según el anterior: `will-change`, `translate3d`, `translateZ` (solo transformaciones 2D). Lo controla `revisar_kit.py` (problema `prohibido`).
7. Sin red: nada de URLs externas (fuentes, imágenes, scripts). Solo archivos del proyecto, con ruta desde la carpeta del proyecto (`estilo/...`), nunca con `../`.
8. No poner `transform` por CSS en un elemento al que GSAP le anima `x`, `y`, `scale` o `rotation` (GSAP pisa el transform entero y el elemento salta). Para centrar: `left`/`top` con medidas, márgenes, o `xPercent`/`yPercent` dentro del `fromTo`.
9. El elemento raíz no lleva fondo ni clases. Un fondo a pantalla completa (zona `pantalla`) es un elemento propio, el primero adentro de la raíz: `<div id="g03-fondo">` con `position: absolute; inset: 0`.
10. Medidas en px del lienzo (reel: 1080 × 1920). El gráfico se queda dentro del rectángulo `libre` que eligió (zona `banda`) o de `zona_segura` (zona `pantalla`), y nunca encima de `rasgos`.
11. Con qué se muestra cada cosa lo dice la sección 5 del `DESIGN.md` del estilo: piezas de interfaz (HTML y CSS), dibujos (SVG en el archivo), pictogramas del motor (sección "Pictogramas") o imágenes de `assets/`. Los textos son texto HTML (no texto dentro del SVG ni imágenes de texto): así `check` mide si se salen o si no contrastan.
12. Colores, tipografías, radios y sombras salen de las variables y clases de `estilo/base.css`, también en los dibujos SVG (`fill="var(--color-acento-1)"`, `stroke="var(--color-borde)"`) y en lo que anima GSAP (`{ fill: "var(--color-fondo-sol)" }`). En el gráfico no se escribe ningún color a mano (`#FB4903`, `rgb(...)`, `white`): así, cuando el estilo cambia un color, el gráfico cambia solo. Un color que no está en el kit no es del estilo. Lo controla `revisar_kit.py`.
13. El gráfico termina de salir antes de que termine su ventana: la salida empieza a más tardar 0,35 s antes de `duracion_s`. Excepción: el fondo de un gráfico con panel no entra ni sale; está entero del primer cuadro al último (sin `fromTo` de opacidad ni de posición) y lo que entra y sale es lo que va encima.
14. Un bloque con texto (píldora, tarjeta, etiqueta) toma su tamaño del texto: lleva el relleno de su clase del kit y, si hace falta, `max-width`, pero no `width` ni `height` fijos. Si no entra en su lugar, se achica la letra (sin bajar del mínimo del estilo) o se parte en dos líneas; las letras nunca tocan ni pasan el borde del bloque. Una palabra sola, una dirección web o un nombre propio no se parten en dos líneas: se achica la letra hasta que entren en una.
15. Una entrada o una salida nunca es solo opacidad (A-033). La opacidad puede acompañar, en 2 cuadros (`duration: 0.066`), a algo que se mueve; un fundido de 0,15 s o más lo marca `movimiento.py` (hallazgo `fundido`). Las maneras de entrar y de salir están en "Entrar, salir y quedarse".
16. Lo que entra, sale o cambia de destino se mueve con un resorte (`Resortes.hacia`, sección "Resortes"), con la dureza que el `DESIGN.md` §7 del estilo le da a ese tipo de elemento. Las curvas con nombre de GSAP quedan para lo que no es una entrada ni una salida: un trazo que se dibuja, un número que cuenta, un empuje lento, la salida empujada (`power2.in`).
17. Lo que se queda en pantalla más de 2 s no queda muerto: hace el reposo que dice el `DESIGN.md` §7 (por ejemplo crecer muy lento de 1,00 a 1,03, una sola vez). `movimiento.py` marca el gráfico en el que no cambia nada a la vista durante más de 2 s (hallazgo `quieto`); un empuje lento y continuo no es quieto, aunque en una tira de 12 cuadros seguidos no se note (S-084): no se cambia por un pulso si el estilo no lo pide.
18. Un bloque (una tarjeta, una ventana, una banda: todo lo que lleva fondo o contorno) mide lo que mide lo que tiene adentro más su aire, también cuando los dibujos y las letras no son sus hijos y van puestos encima. No se dibuja un bloque para llenar el lugar: el lugar se llena con dibujos y letras más grandes y mejor repartidos; si aun así sobra lugar, el gráfico no era para ese lugar (`visual-moments.json`, B06: otra `zona`, o más `contenido`). Lo controla `_sistema\herramientas\franjas.py` (paso 4 de `vuelta_graficos.py`): en el cuadro donde el gráfico ya está completo, las franjas de lado a lado sin nada adentro de un bloque no llegan al 15 % del lienzo. Ese control no se pasa agregando otro bloque, una banda o una línea de relleno. En un gráfico de zona `pantalla`, lo que queda arriba y abajo de `zona_segura` lleva solo el fondo, a propósito (regla 10; en un reel, ahí pone su texto y sus botones la aplicación donde se publica): no es un vacío que haya que llenar.

Recetas comprobadas (2026-10-03, `_sistema/hyperframes/medicion/compositions/m03.html`):

- Entrar (S-077, lo que trae el esqueleto): el contenedor del golpe aparece en 2 cuadros y lo de adentro sube con un resorte: `tl.fromTo(S + "#g03-g1", { opacity: 0 }, { opacity: 1, duration: 0.066 }, t)` y `tl.fromTo(S + "#g03-g1 > *", { y: 60 }, Resortes.hacia("medio", { y: 0 }), t)`.
- Dibujar un trazo de SVG: `var largo = el.getTotalLength(); tl.fromTo(el, { opacity: 0, strokeDasharray: largo, strokeDashoffset: largo }, { opacity: 1, strokeDashoffset: 0, duration: 0.8, ease: "power2.inOut" }, t)`.
- Contar un número: `var n = { v: 0 }; tl.to(n, { v: 87, duration: 0.9, ease: "power1.out", onUpdate: function () { el.textContent = Math.round(n.v) + "%"; } }, t)`.
- Varios en fila: `tl.fromTo(".g03-item", { opacity: 0, x: -40 }, { opacity: 1, x: 0, duration: 0.25, stagger: 0.15 }, t)`.
- Aparecer desde el centro de un SVG: `tl.fromTo(el, { scale: 0, transformOrigin: "50% 50%" }, Resortes.hacia("seco", { scale: 1 }), t)` (con `"jugueton"` si el estilo rebota).
- Cambiar de color: `tl.to(".g03-apagar", { fill: "var(--color-neutro)", duration: 0.15, stagger: 0.08 }, t)`.
- Salir: empujado y apagado recién al final: `tl.to(S + ".g03-golpe", { y: 80, duration: 0.25, ease: "power2.in" }, duracion_s - 0.35)` y `tl.to(S + ".g03-golpe", { opacity: 0, duration: 0.066 }, duracion_s - 0.15)`; o un barrido `{ clipPath: "inset(0 100% 0 0)" }`.

Más que recetas sueltas: siete técnicas completas para animar un dibujo (construir, transformar, conectar, medir, pegar, demostrar, bifurcar) y una demo de cómo entrar, salir y quedarse, en `_sistema/hyperframes/TECNICAS.md`.

## Resortes

`estilo/vendor/resortes.js` (S-076; la fuente es `_sistema/hyperframes/movimiento/resortes.js`, y `armar_graficos.py` la copia a cada proyecto). Un resorte arranca rápido, frena con peso y se asienta; es una función pura del tiempo, así que funciona bajo el salto de cuadros (medido: la posición de cada cuadro coincide con la fórmula con 0,5 px de error).

| Dureza | Sobrepaso | Se lee en (llega a la mitad) | Termina de asentarse | Para |
|---|---|---|---|---|
| `seco` | 1,5 % | 0,05 s | 0,30 s | botones, píldoras, etiquetas, indicadores |
| `medio` | 0,5 % | 0,10 s | 0,56 s | tarjetas, paneles, bloques |
| `pesado` | ninguno | 0,13 s | 0,74 s | texto grande, logos |
| `jugueton` | 20,5 % | 0,10 s | 1,21 s | stickers y personajes; nunca texto |

- `Resortes.hacia(dureza, vars)` devuelve `vars` con su `duration` y su `ease`: `tl.fromTo(el, { y: 60 }, Resortes.hacia("medio", { y: 0 }), t)`. No se le agrega `duration` ni `ease` a mano.
- Lo que tarda en "leerse" (llegar a la mitad): `Resortes.mitad(dureza)`; lo que tarda en asentarse: `Resortes.dura(dureza)`. Sirven para encadenar: lo siguiente entra cuando lo anterior ya se leyó, no cuando terminó de asentarse.
- Una dureza propia: `Resortes.hacia({ respuesta: 0.3, amortiguacion: 0.9 }, { scale: 1 })` (`respuesta`: segundos; `amortiguacion`: 1 no rebota, menos rebota).
- Cuál va con cada tipo de elemento lo dice el `DESIGN.md` §7 del estilo.
- Un proyecto armado antes de que existieran los resortes no los tiene (falta `estilo/vendor/resortes.js` y sus gráficos no lo cargan): se vuelve a correr el paso 2 de `etapas/B10b_graficos/CONTEXT.md` (copia la biblioteca y rehace `index.html`; no pisa los gráficos ya escritos) y, en cada gráfico que use resortes, se agrega `<script src="estilo/vendor/resortes.js"></script>` después del de GSAP.

## Entrar, salir y quedarse

Demo de todo esto: `_sistema/hyperframes/tecnicas/compositions/t8.html` (`TECNICAS.md`).

El lugar no queda vacío mientras el gráfico se arma: si el primer golpe trae una sola cosa y lo siguiente llega segundos después, esa cosa entra grande y al medio de su lugar y se corre y se achica cuando llega lo siguiente (un cambio de lugar con resorte), o el lugar ya trae dibujada su estructura (los caminos, los casilleros, la línea que después se llena). Una pieza chica sola en un rincón de un panel durante más de 1 s es la falla 9 de `_sistema/graficos/CRITICA.md`.

Entrar (se elige la que cuenta la idea, no siempre la misma). En el segundo del golpe tiene que verse algo: lo primero que entra arranca en su `t` ya con cuerpo (un rótulo que aparece, una pieza que entra desde 0,8 de su tamaño, no desde 0). Lo que tarda en verse (un trazo que se dibuja, algo que crece desde un punto) va encadenado después de eso, nunca primero; `movimiento.py` mide cuándo se ve lo primero (`lee_ms`), no cuándo entra lo más grande:

- subir tras una máscara: el texto sube desde abajo de un borde que lo tapa (contenedor con `overflow: hidden`); sin opacidad;
- crecer desde algo: sale de la pieza de la que nace (escala de 0,85 a 1 con el punto de apoyo en esa pieza), con la opacidad en 2 cuadros;
- construirse: primero el contorno, después el relleno, después lo de adentro;
- escribirse o dibujarse: letra por letra, o el trazo en su dirección;
- caer y pegarse (`TECNICAS.md`, `t5`).

Salir:

- levantarse tras su máscara;
- quedar tapado por lo que lo reemplaza;
- achicarse hacia lo que lo reemplaza;
- irse empujado, con la opacidad recién al final (la salida de base del esqueleto);
- corte seco (el fondo de un panel: regla 13).

Cambiar: el texto de una caja que cambia de forma se va antes de que la caja empiece a cambiar y el nuevo entra cuando ya casi llegó. En un cambio de texto, el que se va ya no se ve cuando llega el que entra.

Quedarse: regla 17.

## Pictogramas

`_sistema/hyperframes/iconos/`: 1.512 pictogramas (Phosphor Icons 2.1.1, licencia MIT, peso `duotone`) para dibujar las cosas que un gráfico nombra: una persona, un programador, un robot, una idea, dinero, un reloj, un documento. Se reconocen al instante y toman el look del estilo, porque su línea y su relleno salen de variables de CSS. Son un recurso disponible, no una obligación: los usa el estilo cuyo `DESIGN.md` dibuja con ellos (o como íconos dentro de sus piezas).

- Buscar: `CATALOGO.txt`, una línea por pictograma (`nombre | categorías | tags`), en inglés. Se busca por lo que es la cosa, con varias palabras: programador → `code`, `laptop`, `terminal-window`; dinero → `money`, `coins`, `currency-dollar`; equipo → `users-three`; inteligencia artificial → `robot`, `brain`, `sparkle`. Con Grep sobre ese archivo (no leerlo entero: son 1.512 líneas).
- Usar: `<svg id="g03-prog" width="300" height="300"><use href="iconos/iconos.svg#i-code"/></svg>`. No se copian sus trazos al gráfico.
- Vestir: dos variables, que el kit del estilo ya trae con un valor por defecto y que cada pictograma puede cambiar en su CSS: `--icono-linea` (el trazo) e `--icono-relleno` (la zona de color; `none` deja solo el trazo). Ejemplo: `[data-composition-id="g03"] #g03-prog { --icono-relleno: var(--color-acento-1); }`. Cómo se visten en cada look lo dice la sección 5 de su `DESIGN.md`.
- El trazo mide 1/16 del lado del pictograma (a 300 px, 19 px): el tamaño se elige con `width` y `height`, siempre cuadrado.
- Animar: el `<svg>` entero se mueve, gira y escala como cualquier elemento; el color cambia animando la variable: `tl.to("#g03-prog", { "--icono-relleno": "var(--color-fondo-sol)", duration: 0.2 }, t)`. Un pictograma no se dibuja por trazo (`strokeDashoffset` no aplica: sus líneas son rellenos).
- Componer: una idea casi nunca es un pictograma solo. Dos o tres, con lo que los une dibujado a mano (una flecha que va de uno a otro, un camino que se abre, un signo), cuentan la idea. Para una figura más precisa se superponen dos (una persona + `code` chico arriba a la derecha = programador).
- Si la cosa no existe en el catálogo, se dibuja a mano con el mismo vestido (línea del grosor de los pictogramas vecinos y relleno plano).
- Se regenera con `_sistema\herramientas\.venv\Scripts\python.exe _sistema\herramientas\armar_iconos.py` (solo si cambia la versión del paquete en `package.json`).

## El kit de un estilo de gráficos

`estilos/graficos/<slug>/kit/`: `base.css` (las variables del estilo: colores, tipografías con `@font-face`, radios, sombras, el vestido de los pictogramas `--icono-linea` e `--icono-relleno`; y sus clases de formas), `fuentes/` (archivos de fuente con su licencia), `vendor/gsap.min.js` (copia de `_sistema/hyperframes/node_modules/gsap/dist/gsap.min.js`) y `vendor/resortes.js` (copia de `_sistema/hyperframes/movimiento/resortes.js`). En `base.css` las fuentes se nombran con ruta relativa al propio archivo (`url("fuentes/X.ttf")`), sin `../`.

## Instalar desde cero

`Set-Location _sistema\hyperframes; npm install` (instala las versiones fijas de `package.json`: `hyperframes` 0.8.114, Apache-2.0, y `gsap` 3.15.0, licencia estándar sin costo de gsap.com). Control: `pwsh -NoProfile -File _sistema\hyperframes\hf.ps1 doctor` (tienen que estar bien Node, FFmpeg, FFprobe y Chrome; whisper, voz, música y Docker no se usan).

## Medido

- 2026-10-03, instalación: 8 s. `doctor`: Node 22.20.0, FFmpeg 8.1.1 y Chrome sin pantalla, bien.
- 2026-10-03, prueba `_sistema/hyperframes/medicion/` (1080 × 1920): `render --format webm` de 8 s → WebM VP9 con transparencia real (`ALPHA_MODE=1`), 240 cuadros, 234 KB, en 30,6 s (preparar 7,6; capturar 12,8; codificar 8,9).
- Exacto al cuadro: un gráfico con `data-start="1"` y `data-duration="2.5"` aparece en el cuadro 30 (el 29 está vacío) y su último cuadro es el 104.
- El contenido también puede llegar por `data-variable-values` del elemento que monta el gráfico y leerse con `window.__hyperframes.getVariables()` (probado con texto y colores). No se usa en los gráficos de un video: cada uno se escribe para su idea.
- `base.css` enlazado en `index.html` vale dentro de los gráficos (clases y variables). Una fuente nombrada desde `base.css` con `../` hace fallar `lint` (`invalid_parent_traversal_in_asset_path`); con ruta relativa al archivo, bien.
- `index.motion.json` usa segundos del video entero: `appearsBy` falla con "appears at 4.1s but should be visible by 3s" cuando el elemento llega tarde.
- Funcionan bajo el salto de cuadros: trazo de SVG (`strokeDashoffset`), contador con `onUpdate`, `stagger`, `back.out`, barrido con `clipPath`. Un trazo con punta redonda deja un punto visible antes de empezar si no se le anima también la opacidad.
- Poner la capa sobre 8 s de video con FFmpeg: 5 s.
- 2026-10-03, piloto rehecho (60 s, 8 gráficos, 1.798 cuadros, 6 procesos de Chrome): un `render` lanzado con `fondo.ps1` se cortó dos veces a los 90 s con `render_cancelled_parent_exited`: HyperFrames vigila a los procesos que lo lanzaron y cancela si alguno termina. Con `HYPERFRAMES_RENDER_DETACHED=1` no los vigila: `hf.ps1` ya lo pone. Comprobado: la misma capa lanzada con `fondo.ps1` terminó en 239 s (capturar 116 s, codificar 115 s), con otros trabajos corriendo a la vez.
- 2026-10-03, tercera corrida del piloto: una variable que no existe (`var(--fuente-titulo)` por `--fuente-titulos`) no da error en `lint` ni en `check`: el texto sale con la fuente por defecto del navegador (Times) y el borde o el color no se aplican. Lo mismo un texto sin `font-family`. Probado con el mismo cuadro antes y después: con `body { font-family: ...; color: ... }` en `base.css` (lo pone G02), el texto sin familia sale con la del estilo. Los nombres que no existen los encuentra `_sistema\herramientas\revisar_kit.py` (S-051).
- 2026-10-03: `var(--...)` funciona como valor de un atributo de SVG (`fill`, `stroke`), en `style` y animado con GSAP; al cambiar la variable en `estilo/base.css` el dibujo cambia sin tocar el gráfico (probado con un cuadro antes y después). Los gráficos de las tres corridas del piloto y los ejemplos de `stickers-pastel` tenían los colores de los dibujos escritos a mano (de 15 a 56 por archivo): un cambio de color del estilo no les llegaba. Los ejemplos de `stickers-pastel` y las siete demos de `tecnicas/` se pasaron a variables: 24 cuadros comparados antes y después, idénticos. Desde S-052 `revisar_kit.py` lo controla.
- Sin medir todavía: gráficos con canvas o WebGL.
- 2026-10-04 (A-033): una curva de GSAP escrita como función (`ease: function (p) {...}`) funciona bajo el salto de cuadros y pasa `lint` sin avisos. Tres cajas movidas con `Resortes.hacia` (`seco`, `jugueton`, `pesado`), renderizadas a 30 fps: la posición en cada cuadro coincide con la fórmula del resorte con 0,5 px de error máximo; sobrepaso medido 1,3 %, 20,2 % y 0 %. A 30 fps, la caja con `seco` avanza hasta 225 px entre un cuadro y el siguiente.
- 2026-10-05: con `--format webm` (transparencia) el motor guarda cada cuadro como imagen en la carpeta temporal del sistema antes de codificar: unos 8,3 MB por cuadro de 1080 × 1920 (un reel de 60 s a 30 cuadros por segundo pide unos 15 GB libres; si no los hay, corta antes de empezar con `Disk capture may need ... of temporary frame storage`). Con `--format mov --workers 1` codifica mientras captura, sin ese espacio, y deja un ProRes 4444 con transparencia (0,33 MB por cuadro) con los colores exactos; así renderiza `_sistema\herramientas\capa_final.py`.
- 2026-10-05: una línea de tiempo envuelta en otra con `timeScale` se respeta bajo el salto de cuadros: un gráfico con su línea de tiempo al 50 % y sus duraciones al doble da, cuadro por cuadro, lo mismo que a velocidad normal (así saca `capa_final.py` 16 subcuadros por cuadro con un motor que llega a 240 cuadros por segundo).
- 2026-10-04: `render --fps` acepta 60, 120 y 240 (la documentación del motor nombra 24, 30 y 60): 3 s de video dan 180, 360 y 720 cuadros, en 31, 42 y 65 s.
