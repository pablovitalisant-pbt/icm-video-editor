# Ejecución — minimalista-plano

Pedido de Pablo (2026-10-08): crear un estilo de gráficos "Minimalista Plano" con dos fuentes: (1) una descripción y (2) seis enlaces (sirven para los seis tipos de motion graphics).

## G01 (look)

- Las fuentes quedaron en `referencia/f1` (la descripción, en `pedido.md`) y `referencia/f2` (los enlaces).
- Decisión por defecto: de los seis enlaces se usaron los que muestran este tipo; se capturó cada página con el Chrome sin pantalla de `_sistema/hyperframes` (guion propio en la carpeta temporal del sistema, no en el ICM). Quedaron en `f2/`: `moonb.png`, `medium.png`, `antidoto56.png`, `jitter.png`, `pinterest.png` y `dribbble.png`.
- Problemas resueltos: `medium.com` bloquea la captura (pantalla "Sorry, you have been blocked"), así que esa imagen no aporta y no se usó; `jitter.video` no termina de cargar con `networkidle2` y se capturó con `domcontentloaded` y 12 s de espera; `pinterest.com` tapa la grilla con su ventana de ingreso (se ve, atenuada). Las tres quedan guardadas como registro del enlace; las que aportan la gramática son `moonb.png`, `dribbble.png` y `jitter.png`.
- Decisión por defecto: la paleta de la guía (crema #FBF6F0, coral #FF4400, ámbar #FBB931, verde #30BD6F, azul #5DADF4, tinta #1D2A4C) se midió con Pillow sobre la ilustración plana de `f2/moonb.png` (los colores más saturados y el fondo), no se eligió a ojo.
- Decisión por defecto: letras de `_sistema/fuentes/` sin agregar ninguna: Hanken Grotesk 400/700 alcanza para el look (un solo peso hace la jerarquía). No se bajó ninguna de Google Fonts.
- Decisión por defecto: la guía no copia el catálogo de pictogramas del motor viejo; el punto de íconos dice que se dibujan con las formas del motor (el motor de A-039 no tiene catálogo de íconos).

## G02 (muestra)

- `muestra/index.html` (1080 × 1920, fondo transparente, sin persona): tres piezas de 2 s, una palabra clave ("RÁPIDO"), un dato con su número ("3× MÁS RÁPIDO") y quién habla ("ANA TORRES · FUNDADORA, PULSO").
- Decisión por defecto: cada pieza cambia a la siguiente con corte seco (no hay fundido entre piezas); adentro de cada una, las formas entran escalonadas con resortes (`ui` para las formas y las barras, `pesado` para el número y la palabra).
- Error resuelto: la primera corrida del render falló con `index.html no define window.seek` porque las rutas de `anima.mjs` y de la letra llevaban tres `../` (las de `videos/<id>/graficos/`); la muestra está cuatro carpetas abajo de la raíz y quedaron con cuatro.
- Chequeo propio: la hoja existe, se lee, el look es el de las fuentes (geometría plana, paleta corta, mucho aire) y no tiene nada de lo prohibido en `_sistema/graficos/DIRIGIR.md`.

## G02 (muestra rehecha con la persona, 2026-10-08)

- Pedido de Pablo: rehacer la muestra de G02 con el `CONTEXT.md` de la etapa tal como está hoy, sobre la persona de muestra. No se ejecutó ninguna otra etapa.
- La muestra del mismo día se había hecho sin persona (tres piezas sueltas sobre un cuadro transparente). Se rehízo `muestra/index.html` con la persona entera de fondo (`await fondo(t)`) y las tres piezas encima.
- Decisión por defecto: la persona ocupa el centro del cuadro, así que las tres piezas van a las tres zonas libres y cada una con una composición distinta: (1) banda de borde a borde arriba (y 288-600) con la palabra clave; (2) banda de borde a borde abajo (y 1044-1248) con el dato; (3) columna de la izquierda (x 72-372, y 560-1248) para quién habla. Los ojos (~y 700-780) y la boca (~y 1000-1060) quedan a la vista en las tres.
- Decisión por defecto: el fondo de cada pieza es el crema #FBF6F0 o la tinta #1D2A4C (punto 2 de la guía): sin fondo propio el texto no se lee sobre el librero.
- Problema resuelto: la primera vuelta dejó la banda de arriba con la mitad derecha vacía (la palabra a 132 px ocupaba unos 500 de los 943 px de la banda). Se agrandó la palabra a 200 px y se sacó el círculo que la acompañaba; en la segunda vuelta la banda queda llena.
- Chequeo del paso 3 sobre la hoja: los tres textos se leen sobre la persona y el librero; el texto más chico es la etiqueta a 38 px (mínimo 36); en las tres piezas la persona se ve hablando y no le tapan los ojos ni la boca; el look es el de `referencia/f2` (geometría plana, paleta corta, mucho aire) y no hay nada de lo prohibido en `_sistema/graficos/DIRIGIR.md`. La guía no falla: no se tocó `guia.md` y no se agregó ninguna línea a `CAMBIOS.md`.
- Anotado: `muestra/hoja.png` sale de 1620x510 con los tres cuadros en la mitad izquierda y el resto vacío (el ancho de celda del render no se ajusta a un cuadro vertical de 1080x1920); se usó el comando del paso 2 sin cambios.
- El `aprobado` de `estilo.md` ya decía `2026-10-08 (muestra de G02, sin parada: A-027)`: es la fecha de hoy, quedó igual.

## G02 (muestra rehecha otra vez, 2026-10-09)

- Pedido de Pablo: rehacer la muestra con el `CONTEXT.md` de G02 tal como está hoy, desde su paso 1. No se ejecutó ninguna otra etapa.
- Paso 1: `recorte.py _sistema\muestras\persona.mp4 _sistema\muestras\recorte` → `OK ya estaba`.
- Cambio de fondo de la muestra: la de ayer dibujaba la persona entera con `fondo(t)` y le ponía las tres piezas encima (encima de la cara y del cuerpo). Con A-045 eso no va: la página pinta el campo liso del estilo (crema #FBF6F0, punto 2 de la guía), dibuja las piezas y por último la persona recortada (`persona(t)`), así ninguna pieza queda encima de ella.
- Decisión por defecto: fondo liso del estilo en vez del librero de la grabación (punto 2 de la guía: "casi todo el cuadro queda liso y vacío"); el texto se lee sobre el crema y la persona queda recortada sobre él.
- Decisión por defecto: la persona entra a cuadro con el ancho completo de su encuadre y se pasa por abajo (igual que en `isometrico`), así los cortes rectos de su cuadro caen fuera de la pantalla o en sus bordes. Su altura cambia en cada pieza (380, 460 y 330 px) para que dos momentos seguidos no tengan la misma composición.
- Decisión por defecto: se usó la paleta del estilo (coral, tinta, azul, ámbar sobre crema), con un máximo de tres por pieza y el coral como principal.
- Decisión por defecto: las piezas 1 y 3 van sin caja (texto y forma sobre el campo liso) y la 2 va con la banda de tinta del punto 2 de la guía, que es donde el texto no se leería sin base.
- Problema resuelto: la primera prueba de la banda de tinta quedaba con un hueco adentro entre la etiqueta y las barras, y las tres barras salían de la misma altura. Las barras pasaron a x 660 (separación clara, sin tocar la etiqueta) y a tres alturas (110, 140 y 170 px).
- Control de la persona (A-045): `muestra/control-persona.json`, 13 cuadros, 0 tapadas y 0 cortes.
- Chequeo del paso 4 sobre la hoja: los tres textos se leen sobre el crema y sobre la persona, el texto más chico es la etiqueta a 38 px (mínimo 36), el principal va de 130 a 200 px; la persona se ve hablando en las tres piezas y ninguna pieza la tapa; nada se dibuja en el 14 % de arriba ni en el 35 % de abajo, ni a menos de 65 px de los lados; el look es el de `referencia/f2` (geometría plana, paleta corta, aire) y no hay nada de lo prohibido en `DIRIGIR.md`. La regla de la guía no falló: no se tocó `guia.md` ni `CAMBIOS.md`.
- `aprobado` de `estilo.md`: se reemplazó la fecha por la de hoy.

## G01 (punto "Pictogramas") + G02, 2026-10-09

- Pedido de Pablo: agregar a `guia.md` el punto de Pictogramas que pide el paso 4 de G01 (A-047), mirando las fuentes de `referencia/`, sin cambiar los demás puntos salvo para que no contradigan al nuevo, y una línea en `CAMBIOS.md`; después rehacer la muestra con G02 desde su paso 1. Ninguna otra etapa.
- Fuentes miradas enteras (paso 3): `f1/pedido.md` (la descripción) y las seis capturas de `f2/`. La única que muestra figuras planas es `moonb.png` (su ilustración: cuadro, círculo, triángulo y cápsula de relleno liso y un solo color cada uno, sin trazo ni borde); `medium.png` sigue siendo la pantalla de bloqueo de Cloudflare. La gramática del pictograma sale de ahí y del punto 1 de la guía (relleno liso, sin volumen).
- Decisión por defecto: peso `fill` (la figura entera en un solo color liso), no `bold` ni `regular`: las figuras de `moonb.png` son masas lisas de un color, sin trazo, y `fill` es el único peso del motor que dibuja así. `duotone` queda descartado por el punto de íconos (nunca relleno y borde a la vez).
- Decisión por defecto: color único del pictograma: tinta #1D2A4C cuando acompaña a un texto o a un número, y uno de los acentos cuando el pictograma manda; sin `temblor` (la geometría del estilo es limpia), sin `recorte` (nada de papel ni sombra) y sin `parte`; `silueta` no se pide porque con `fill` da el mismo dibujo.
- Cambio obligado en otro punto (lo pedía el pedido): el punto de íconos decía que los íconos se dibujan con las formas del motor, que contradice al nuevo punto de pictogramas; pasa a ser el punto 7 y queda para lo que no es una cosa (flecha, subrayado, marco, cifra). Los puntos de aire y movimiento pasan a 8 y 9 (la guía queda en 9, el máximo). Se corrigió en el código de la muestra la referencia al punto de movimiento (`§8` → `§9`).
- Chequeo de G01: `estilos.py --estado minimalista-plano` nombra las dos fuentes y dice `SIGUIENTE: nada, el estilo está listo` (estaba aprobado de antes); `guia.md` sigue con los colores en hex y con Hanken Grotesk de `_sistema/fuentes/`.
- G02 paso 1: `recorte.py _sistema\muestras\persona.mp4 _sistema\muestras\recorte` → `OK ya estaba`.
- G02 paso 2: a la pieza 1 (la palabra clave) se le agregó el pictograma `lightning` (del `CATALOGO.txt`) en coral a 170 px, arriba de la palabra, con el resorte `ui`; es la pieza que pide la etapa ("al menos una con un pictograma"). Las piezas 2 y 3 quedaron como estaban, así que siguen valiendo las decisiones de la corrida de ayer (fondo crema liso, persona recortada adelante, 0 tapadas y 0 cortes).
- Anotado: el pictograma va detrás de la persona (se dibuja antes que ella, como todas las piezas), así que el control de A-045 no cambia.
- Chequeo del paso 4 sobre la hoja: el pictograma sale liso y de un solo color, sin borde ni detalle adentro, como pide el punto nuevo; los tres textos se leen sobre el crema y sobre la persona; el look es el de las fuentes; nada en el 14 % de arriba ni en el 35 % de abajo. No hizo falta tocar `guia.md` ni la muestra en una segunda vuelta: la regla nueva se dibuja tal como quedó escrita.
- Control de la persona (A-045): 13 cuadros, 0 tapadas y 0 cortes; código 0.
- `aprobado` de `estilo.md`: se reemplazó por la fecha de hoy, que es la misma que ya tenía (2026-10-09).
- Anotado (no se resolvió: es del ICM, no de este pedido): las etapas, `DIRIGIR.md` y el motor nombran A-047, pero `ACUERDOS.md` no tiene esa entrada (la última es A-046).

## Estado

Estilo aprobado por G02 el 2026-10-09 (muestra rehecha sobre la persona de muestra, con la pieza 1 con pictograma del punto nuevo; control de la persona en 0 tapadas y 0 cortes). No hay parada de Pablo (A-027).
