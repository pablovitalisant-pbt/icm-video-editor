# ejecucion — tipografia-cinetica

Registro de lo que pasó en esta corrida. Los valores del estilo se leen del estilo (`estilo.md`, `guia.md`), no de acá.

## 2026-10-08 — crear el estilo (G01 + G02, sin parada: A-027)

Pedido: crear un estilo de gráficos llamado "Tipografia Cinetica" desde una descripción y seis enlaces.

Decisiones por defecto (el pedido no las decía):
- Nombre para mostrar: "Tipografía Cinética" (con tildes); slug `tipografia-cinetica`, como lo escribió Pablo.
- Cada enlace es una fuente aparte: `referencia/f2` a `referencia/f7`, en el orden en que los dio Pablo. `referencia/f1` es la descripción.
- Letra nueva: no había ninguna en `_sistema/fuentes/` con el peso y el ancho de las referencias (una display muy pesada y condensada), así que se agregó **Anton** de Google Fonts (OFL) como dice `_sistema/fuentes/CONTEXT.md`; para etiquetas y números se usa Archivo Narrow, que ya estaba.
- Paleta: de la tarjeta "GOLDEN HOUR" de `referencia/f6` (hex leídos allí): Gold `#FFD700`, naranja `#FE7200`, rojo `#F64300`, borgoña `#800020`, sobre negro `#0B0B0F` y blanco `#FFFFFF`.

Problemas resueltos (sin parar):
- `referencia/f3` (Medium) devuelve 403 y Cloudflare "you have been blocked": no se pudo ver. Queda la captura y la línea "No usado" en `guia.md`.
- `referencia/f7` (Dribbble) devuelve 0 bytes y la página sale en blanco: lo mismo.
- `referencia/f4` (Antidoto 56) solo aporta texto, sin imágenes de este tipo; se usó como fuente del punto 1.
- `referencia/f5` (Jitter): las miniaturas de las plantillas cargan al pasar el mouse, así que la captura solo muestra la de "Morph: Inflating Text"; los nombres de las plantillas de este tipo (Snappy Text Stretch, Morph: Inflating Text, Blurry Text Spin, Countdown: Bold, Stretched Type Repeater) sí quedaron y se usaron.
- `referencia/f6` (Pinterest): de la página se bajaron 24 miniaturas y, mirados uno por uno, se guardaron los ocho cuadros que muestran este tipo (ver `referencia/f6/origen.md`).
- `referencia/f2`: el póster del video de ejemplo que cita el artículo es la portada de la canción (una pintura de Van Gogh), no un cuadro del estilo; queda guardado y anotado en su `origen.md` como no usado.
- El motor: el primer render de la muestra falló con "index.html no define window.seek" porque las rutas relativas a `_sistema/` estaban a tres niveles y son a cuatro desde `muestra/`; corregidas.
- La muestra: la identificación de quien habla estaba a 1330 px de alto (dentro del 35 % de abajo, que la interfaz de la aplicación tapa); se subió a 1000 px.
- La hoja se sacó con `--columnas 3` para que no quedara con tres celdas vacías.

Salidas: `referencia/f1`..`f7`, `guia.md`, `estilo.md` (con `aprobado`), `CAMBIOS.md`, `muestra/index.html` y `muestra/hoja.png`. Se agregó `Anton-Regular.ttf` y `OFL-Anton.txt` a `_sistema/fuentes/` y su fila en el `CONTEXT.md` de esa carpeta.

## 2026-10-09 — rehacer la muestra (solo G02, desde el paso 1)

Pedido: rehacer la muestra del estilo con `etapas/G02_kit-y-catalogo/CONTEXT.md` desde su paso 1. La guía ya existía.

- Paso 1: `recorte.py` sobre `_sistema/muestras/persona.mp4`, `OK ya estaba` (el recorte no se volvió a hacer).
- Decisión por defecto (el pedido no la decía): la muestra se dibuja sobre la persona **recortada** (`persona(t)`, A-044/A-045) y no sobre la persona entera de fondo (`fondo(t)`), que es lo que hacía la versión anterior. Con la persona adelante y sin nada dibujado encima (A-045), la palabra no puede ir sobre su ropa como pedía `guia.md` punto 2; se corrigió esa regla (ver abajo).
- Decisión por defecto: los textos de ejemplo quedan neutros y sin nombre real: "IDEA", "RETENCIÓN DEL MENSAJE 87 %", "DANIEL SOTO / ESPECIALISTA" (la muestra anterior decía "PAOLA REYES", que no es quien habla en la persona de muestra).
- Decisión por defecto: la barra del dato va en dorado, el mismo acento del número; antes iba en rojo, que son dos acentos en un cuadro (`guia.md` punto 4).
- Para que no quede ningún corte de la persona a la vista (A-045) se midió su mate (`alfa.mp4`): su cabeza empieza en y=400 de su cuadro, sus hombros tocan el borde de abajo en todo el video y los laterales solo desde y=1440; su cabeza va de x=236 a x=808. De ahí ESC 1.15 y DY 150 (su cuadro siempre más ancho y más alto que la pantalla) y los tres X (-162, -81, 0), que la corren a un lado sin cortarle la cabeza.
- Vuelta 1 (`ESC 1.35`): la cabeza quedaba demasiado grande al lado de la palabra. Vuelta 2: `ESC 1.15` y la palabra clave de 320 px; queda como la referencia (`f6`): la palabra manda arriba y la persona se ve entera abajo.
- Control de la persona (A-045): 13 cuadros con persona, 0 tapadas, 0 cortes, código 0.
- `guia.md` punto 2 corregido (decía que la palabra va sobre la parte oscura de la persona) y `aprobado` de `estilo.md` al 2026-10-09.

Salidas: `muestra/index.html`, `muestra/hoja.png`, `muestra/cuadros/t1.00.png`, `t3.00.png`, `t5.00.png`, `muestra/control-persona.json`, `guia.md`, `estilo.md`, `CAMBIOS.md`.

## 2026-10-08 — rehacer la muestra (solo G02)

Pedido: volver a hacer la muestra con `etapas/G02_kit-y-catalogo/CONTEXT.md` de hoy, sobre la persona de `_sistema/muestras/`, y corregir `guia.md` si la hoja muestra que la guía falla.

Decisiones por defecto (el pedido no las decía):
- La muestra anterior (de la creación del estilo) no dibujaba la persona: el paso 1 de G02 ahora la pide entera de fondo (`await fondo(t)`). Se rehízo `index.html` entero.
- Tres piezas de 2 s: palabra clave, dato con su número, identificación de quien habla. Textos de ejemplo neutros.
- La hoja, con `--columnas 3` (con las 6 por defecto quedaban tres celdas vacías).
- `aprobado` de `estilo.md` queda con la fecha de hoy: es la fecha que ya tenía.

Las tres vueltas (el máximo de G02 paso 3):
1. Texto directamente sobre el librero (guía como estaba): "IDEA" blanco y la etiqueta dorada se perdían entre los libros claros; el número, sobre el pecho, quedaba chico y su etiqueta no se leía. Falla del paso 3: "texto que no se lee".
2. Palabra sobre negro pleno, cumpliendo la guía al pie de la letra: la persona quedaba reducida a un recuadro chico en un cuadro negro. Falla del paso 3: "la persona tapada", pedida por el punto 2 de `guia.md`.
3. `guia.md` punto 2 corregido (el negro deja a la persona una parte real del cuadro; el texto no va suelto sobre un fondo cargado) y muestra rehecha: la palabra clave sobre la ropa oscura de la persona (se lee sin base), el dato en una franja negra sobre el librero con su etiqueta y su barra, y la identificación con la persona recortada en media pantalla. La hoja queda bien.

Salidas: `muestra/index.html`, `muestra/hoja.png` (y `muestra/cuadros/t1.00.png`, `t3.00.png`, `t5.00.png`), `guia.md` (puntos 1 y 2), `CAMBIOS.md`. `estilo.md` sin cambios.
