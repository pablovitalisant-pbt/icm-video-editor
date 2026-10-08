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

## Estado

Estilo aprobado por G02 el 2026-10-08 (muestra rehecha sobre la persona de muestra el mismo día). No hay parada de Pablo (A-027).
