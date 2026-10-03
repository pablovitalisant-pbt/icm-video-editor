# ejecucion.md — pbravo-cambio-paradigma-reel-3

Decisiones por defecto y problemas resueltos de este video (A-020). Lo que el
pedido no decía se decidió con la tabla de CLAUDE.md; cada decisión y cada
arreglo queda acá, no en el chat.

## Pedido

Editar `videos/pbravo-cambio-paradigma-reel-3` desde B06 hasta la parada de B11
(B01 a B05 ya estaban hechas y aprobadas; el script está bloqueado). No mirar
ni copiar nada de otros videos de `videos\`, salvo los modelos que nombren las
etapas.

## Decisiones por defecto

- Estilo de edición, estilo de gráficos, marca y formato: los que dice
  `video.md` (B06). No se eligió nada por tabla.
- Las 32 tomas de la hoja de B11 se eligieron a mano: dos por gráfico (en su
  último golpe y a mitad de ventana) y el resto repartido en los huecos sin
  gráfico, de los 0,9 s a los 58,0 s.

## Problemas resueltos

### B06 (momentos visuales)

- `visual-moments.json` no tenía la clave `grafico` en la raíz cuando se armó
  el primer gráfico: se agregó la clave `estilo` que el archivo necesita para
  que B10b sepa de qué estilo de gráficos son las piezas.
- La ventana de g03 se acortó a 17,2 s y la de g08 a 51,4 s. Motivo: el
  rectángulo `rasgos` que devuelve `rostro.py` es la unión de las muestras de
  toda la ventana, y con la ventana larga entraba la muestra del momento en
  que la persona vuelve a subir y la cara se mete en el panel. Acortada la
  ventana, `rasgos` queda entera por debajo del borde del panel (y = 960) y
  los controles `cara` y `fondo_panel` de `qa_graficos.py` dejan de
  contradecirse.
- El tercer golpe de g08 pasó de la palabra "artificiales" (50,8 s) a
  "inteligencias" (50,1 s), las dos de la misma frase ("un equipo de
  inteligencias artificiales"). Motivo: `armar_graficos.py` escribe la
  aserción `appearsBy` como `desde_s + t_del_golpe + 0,4`, así que todo golpe
  tiene que cumplir `t + 0,4 ≤ duración`; con la ventana nueva el golpe
  anterior caía fuera y `check` daba `motion_appears_late` (el elemento no se
  veía nunca). Anclarlo a una palabra real anterior de la misma frase
  mantiene el ritmo del habla y deja lugar para la entrada y para la salida.

### B10b (gráficos)

- El quinto argumento de `armar_graficos.py` es la carpeta del **kit** del
  estilo (`estilos\graficos\stickers-pastel\kit`), no la del estilo.
- Los gráficos de zona `banda` con `panel` llevan fondo propio (una tarjeta
  opaca del color de panel que cubre los 950×690) con entrada y salida
  propias: ahí el video no tiene nada detrás. Se le puso a g03, g04 y g08.
- g01: el cartel de "prohibido" se dejó visible hasta el final de la ventana
  (no sale antes), porque es el remate de la idea.
- g02: la composición se abrió (g1 arriba, g2 más alto) para pasar el control
  `tamano` de `qa_graficos.py`, que pedía aprovechar más alto de la pantalla.
- g06: `#g06-hueco` y `.g06-suelto` bajaron a `top: 840px` para entrar en la
  zona segura, conservando las distancias internas y el destino del movimiento
  de g3.
- g07: se le dio tamaño al texto y la salida se hace deslizando sin bajar la
  opacidad, para no perder contraste en el cuadro de salida.
- g08: la tarjeta del panel entra en 1,30 s en vez de 0. Motivo: el primer
  golpe es a 1,621 s, así que la tarjeta quedaba vacía sobre la persona 1,6 s
  (se ve en un cuadro de control a 47,6 s). Con la entrada corrida la tarjeta
  aparece cuando ya hay algo que mostrar.

### Tipografía: tres variables que no existen en el kit

Los `compositions/*.html` usaban tres variables que **no define**
`estilos/graficos/stickers-pastel/kit/base.css` (y `index.html` no le pone
tipografía a `html`, `body` ni `#root`, así que sin `font-family` el navegador
cae en su serif por defecto):

- `--borde-medio` (g04, la barra azul): no existe. La declaración `border`
  entera quedaba inválida y la barra salía **sin contorno negro**. Cambiada a
  `--borde-base`.
- `--fuente-titulo` (singular; g04 `.g04-num` y g06 `.g06-cabeza`): la que
  existe es `--fuente-titulos` (plural). Los números "1 2 3" y "ANTES/AHORA"
  salían en serif. Cambiada.
- `--color-texto`: la que existe es `--color-tinta`. Hoy el color heredado ya
  era negro, así que no se veía; se corrigió igual por ser el mismo error
  (g04, g05, g06, g08, g09).

Además, `.g04-texto`, `.g05-frase`, `.g06-rotulo`, `#g08-rotulo` y `#g09-url`
no traían `font-family` y también caían en el serif: se les puso
`font-family: var(--fuente-texto)` (Inter). Verificado con tres ampliaciones
del candidato (`sobre-video\zoom-g04-num.png`, `zoom-g06-cabeza.png`,
`zoom-g09-url.png`).

### B11 (revisión)

- Con la hoja de 32 cuadros salió una tarjeta de panel vacía de g08 sobre la
  persona durante 1,6 s (cuadro de control a 47,6 s). Corregido en B10b (la
  entrada del panel de g08) y rehecha la capa, el candidato y la hoja. Es el
  único hallazgo de la revisión.
- `qa_final.py` en verde a la primera; `qa_cara.py` `OK`, ningún tramo tapa la
  cara (119 muestras con cara). El candidato pesa 95,1 MB, así que se dejó una
  vista previa en 720p (9,6 MB) para que Pablo lo mire.

## Restos que se dejan (no se puede borrar, A-020)

- `graficos\mirar\` — cuadros de control que se extrajeron para comprobar que
  el panel estaba libre de la persona antes de dibujarlo.
- `graficos\sobre-video\` — los 18 cuadros del paso 9, las dos hojas de
  contacto y las ampliaciones.
- `render\cuadros\` y `render\hoja.png` — la hoja de 32 cuadros de B11.
- `render\vista-previa.mp4` — la vista previa en 720p, porque el candidato pasa
  de 30 MB.
- `render\qa-cara.json.solo-persona.*` — restos de una comprobación anterior
  sobre `persona.mp4` sin gráficos.
- `graficos\.capa.hf-transaction-zqjn3m\` — carpeta de transacción que dejó
  HyperFrames en un render.
- `graficos\capa.webm` y los PNG de `graficos\` no van a git.

## Comandos que se corrieron

Todos con PowerShell desde la raíz del ICM y cada llamada empezando con
`Set-Location C:\Users\pablo\Documents\icm-video-editor`. Lo largo, con
`_sistema\herramientas\fondo.ps1` (el render de la capa: 2 m 45,6 s la
primera, ~2 m 30 s la segunda).
