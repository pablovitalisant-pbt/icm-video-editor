# G02_kit-y-catalogo — el look puesto en código: kit, ejemplos y catálogo

Un solo trabajo: volver usable el `DESIGN.md` de G01. Salen el kit del estilo (variables, fuentes, GSAP), unos ejemplos del look aplicado a gráficos distintos y el catálogo que muestra el look (Pablo lo mira cuando quiera; no se le pide aprobación: A-027).

## Entradas

- `estilos/graficos/<slug>/DESIGN.md` y `estilo.md` (G01).
- `_sistema/hyperframes/CONTEXT.md`: comandos del motor y reglas para escribir un gráfico. Leerlo entero antes del paso 3.
- `_sistema/graficos/REVISAR.md`: cuándo un gráfico está bien hecho.
- `_sistema/hyperframes/TECNICAS.md` y las demos de `_sistema/hyperframes/tecnicas/compositions/` que use cada ejemplo: cómo se arma y se anima un dibujo grande (se toma la técnica, no el dibujo ni el look).
- Modelo de proyecto: `_sistema/hyperframes/medicion/` (`index.html`, `index.motion.json`, `compositions/m03.html`).
- NO cargar: videos, estilos de edición.

## Proceso

1. Kit, en `estilos/graficos/<slug>/kit/` (crear las carpetas antes: `New-Item -ItemType Directory -Force estilos\graficos\<slug>\kit\fuentes, estilos\graficos\<slug>\kit\vendor`):
   - `Copy-Item _sistema\hyperframes\node_modules\gsap\dist\gsap.min.js estilos\graficos\<slug>\kit\vendor\` y `Copy-Item _sistema\hyperframes\movimiento\resortes.js estilos\graficos\<slug>\kit\vendor\` (los resortes: `_sistema/hyperframes/CONTEXT.md`, "Resortes").
   - Fuentes: el archivo de cada tipografía de `DESIGN.md` §3 y su licencia. De Google Fonts: listado `https://api.github.com/repos/google/fonts/contents/ofl/<familia>` y archivo `https://raw.githubusercontent.com/google/fonts/main/ofl/<familia>/<Archivo>` con `Invoke-WebRequest -UseBasicParsing -Uri <url> -OutFile <ruta>`. Guardarlas sin corchetes en el nombre (`<Familia>-wght.ttf` si es variable; si la familia tiene un solo peso, su nombre tal cual, por ejemplo `<Familia>-Regular.ttf`).
   - `base.css`: `@font-face` de cada fuente (`url("fuentes/<archivo>")`, sin `../`), las variables del estilo en `:root` (un `--color-<rol>` por color de §2, familias, radios, bordes y, si el look las usa, sombras) `--fondo-panel` y `--fondo-pantalla` (los fondos de §6, con cualquier valor de `background` de CSS: un color, un degradado; el esqueleto de cada gráfico los toma) y, solo si el look dibuja con pictogramas, `--icono-linea`, `--icono-relleno` (su vestido por defecto según §5) y `--dibujo-min` (su lado mínimo en px: los controles lo usan); una regla `body { font-family: var(--<la familia de texto>); color: var(--<el color del texto>); }` (un texto sin familia propia cae en la fuente con serifas del navegador) y las clases de las formas base de §4 (bloque, píldora, etiqueta...) con el prefijo `k-`. Nada de animaciones aquí.
2. Proyecto de ejemplos, en `estilos/graficos/<slug>/ejemplos/`: `Copy-Item estilos\graficos\<slug>\kit estilos\graficos\<slug>\ejemplos\estilo -Recurse -Force`; `Copy-Item _sistema\hyperframes\iconos estilos\graficos\<slug>\ejemplos\iconos -Recurse -Force` (los pictogramas); `index.html` como el del modelo (lienzo 1080 × 1920, fondo transparente, `estilo/base.css` y, de `estilo/vendor/`, GSAP y después los resortes enlazados (los dos también dentro de cada ejemplo), un elemento por ejemplo con su `data-start` y `data-duration`, uno después del otro con 0,5 s entre ellos) e `index.motion.json` con un `appearsBy` por golpe.
3. Cinco ejemplos, cada uno un gráfico de 4 a 6 s en `ejemplos/compositions/e<n>.html`, de formas y técnicas distintas, para ver el look en situaciones distintas: `e1` una comparación (transformar), `e2` un proceso de tres pasos (conectar), `e3` una cantidad (medir), `e4` una lista de tres cosas, cada una con su dibujo (pegar), `e5` una frase con cierre (CTA). Contenido inventado y neutro, pero concreto (cosas con nombre y dibujo propio, no "ítem 1"). Cada uno:
   - cumple las reglas de `_sistema/hyperframes/CONTEXT.md` y el `DESIGN.md` (colores y formas solo por las variables y clases del kit, también dentro de los dibujos SVG: ningún color escrito a mano);
   - se arma por golpes (3 o más elementos que entran en momentos distintos, con ids `e1-g1`, `e1-g2`...) y sale antes de terminar;
   - se mueve como dice `DESIGN.md` §7: cada tipo de elemento con su dureza (`Resortes.hacia`), ninguna entrada ni salida solo con opacidad, entradas distintas entre un ejemplo y otro, y el reposo del estilo en lo que se queda;
   - muestra cada cosa con los recursos de `DESIGN.md` §5, grandes (sus tamaños mínimos) y armados como en la fuente (si la fuente muestra pantallas, el ejemplo arma pantallas; si dibuja con íconos, pictogramas vestidos como dice §5), con sus pocas palabras al lado o debajo; no es un renglón de texto con un ícono; sin rótulos que nombren el tipo de gráfico;
   - cada bloque con texto toma su tamaño del texto (regla 14 del motor): ninguna letra toca el borde;
   - muestra la personalidad del look (lo que su `DESIGN.md` §1 dice que lo distingue), no solo sus colores;
   - tamaños como los de un video: todo dentro de la zona segura del formato (reel: x de 65 a 1015, y de 270 a 1250); `e1`, `e3` y `e5` chicos (caben en una franja de 240 a 420 px de alto) y `e2` y `e4` grandes (hasta 690 de alto). Si llevan fondo o no, lo dice el `DESIGN.md` §6.
   Se escribe uno, se controla y se mira antes de escribir el siguiente: `pwsh -NoProfile -File _sistema\hyperframes\hf.ps1 lint estilos\graficos\<slug>\ejemplos`, `_sistema\herramientas\.venv\Scripts\python.exe _sistema\herramientas\revisar_kit.py estilos\graficos\<slug>\ejemplos` (tiene que decir `OK`: cada línea nombra el archivo, lo que no existe en el kit o el color escrito a mano, y qué variable usar) y `pwsh -NoProfile -File _sistema\hyperframes\hf.ps1 snapshot estilos\graficos\<slug>\ejemplos --at <3 tiempos dentro del ejemplo, separados por coma: 0.5,1.5,4> --no-end --output estilos\graficos\<slug>\catalogo\cuadros-e<n>`; mirar `contact-sheet.jpg` contra `REVISAR.md` (puntos 3, 4, 5, 7, 8 y 9) y corregir.
4. Control de todo el proyecto: `pwsh -NoProfile -File _sistema\hyperframes\hf.ps1 check estilos\graficos\<slug>\ejemplos --json --at <un segundo por ejemplo, 0,6 s antes de que termine>` en segundo plano con `_sistema\herramientas\fondo.ps1` (log `estilos\graficos\<slug>\catalogo\check.json`) y después `_sistema\herramientas\.venv\Scripts\python.exe _sistema\herramientas\revisar_kit.py estilos\graficos\<slug>\ejemplos --check estilos\graficos\<slug>\catalogo\check.json`: tiene que decir `OK`, y `check.json` traer `"ok": true` (cada golpe a tiempo, contraste). Los hallazgos que `check` marca como `info` (un texto que se sale de su bloque) también se corrigen (`_sistema/hyperframes/CONTEXT.md`, "Leer los hallazgos de check").
5. Catálogo: crear `estilos\graficos\<slug>\catalogo` y renderizar en segundo plano con `_sistema\herramientas\fondo.ps1` (log `estilos\graficos\<slug>\catalogo\render.log`): `pwsh -NoProfile -File _sistema\hyperframes\hf.ps1 render estilos\graficos\<slug>\ejemplos --format webm --output estilos\graficos\<slug>\catalogo\capa.webm`. Después, ponerlo sobre un fondo liso gris oscuro, con la duración del proyecto de ejemplos: `ffmpeg -v error -y -f lavfi -t <segundos> -i color=c=0x2b2b2b:s=1080x1920:r=30 -c:v libvpx-vp9 -i estilos\graficos\<slug>\catalogo\capa.webm -filter_complex "[0:v][1:v]overlay=0:0:format=auto:shortest=1[v]" -map "[v]" -c:v libx264 -crf 18 -pix_fmt yuv420p -an estilos\graficos\<slug>\catalogo\catalogo.mp4`. El catálogo muestra el look; no se pone sobre una persona porque los ejemplos van en zonas fijas y le taparían la cara (en un video cada gráfico se ubica según dónde está la cara: B10b).
6. Hoja del catálogo: 3 cuadros por ejemplo, del `catalogo.mp4` (por cada t, `ffmpeg -v error -y -ss <t> -i estilos\graficos\<slug>\catalogo\catalogo.mp4 -frames:v 1 -vf scale=360:-2 estilos\graficos\<slug>\catalogo\cNN.png`, de 01 a 15, y `ffmpeg -v error -y -i estilos\graficos\<slug>\catalogo\c%02d.png -vf tile=5x3 -frames:v 1 estilos\graficos\<slug>\catalogo\hoja.jpg`). Mirarla: lo que no pasa `REVISAR.md` o no parece el `DESIGN.md` se corrige y se repiten los pasos 4 a 6.

## Salidas

- `estilos/graficos/<slug>/kit/` (`base.css`, `fuentes/`, `vendor/`).
- `estilos/graficos/<slug>/ejemplos/` (proyecto con los cinco ejemplos). Los ejemplos muestran el look; no son plantillas: en un video no se copia su composición.
- `estilos/graficos/<slug>/catalogo/catalogo.mp4` y `hoja.jpg` (no van a git).
- `estilos/graficos/<slug>/CAMBIOS.md` con su encabezado y, si hubo rondas con Pablo, una línea por cambio (fecha, qué pidió, qué se cambió, por qué).
- El estilo queda listo para usarse en un video.

## Revisión

Sin parada de Pablo (A-027): el agente no se detiene a pedir la aprobación del look. Chequeo propio, todo en verde antes de dar el estilo por listo:
- `lint` sin errores y `_sistema\herramientas\revisar_kit.py` con `OK` (paso 3);
- `check.json` con `"ok": true` y `_sistema\herramientas\revisar_kit.py --check` con `OK` (paso 4);
- la hoja del catálogo (paso 6) mirada contra `_sistema/graficos/REVISAR.md` y contra `DESIGN.md` §1: se reconoce lo que distingue al look, no solo sus colores;
- el movimiento, mirado en tiras de cuadros seguidos: `_sistema\herramientas\.venv\Scripts\python.exe _sistema\herramientas\movimiento.py estilos\graficos\<slug>\catalogo\capa.webm estilos\graficos\<slug>\catalogo\movimiento --rapidos 6`, y las seis `tira_rapido_<n>.jpg` contra `DESIGN.md` §7 y `REVISAR.md` 13 y 15 (nada entra solo apareciendo; lo que rebota es lo que el estilo dice que rebota).

Cuando pasa: la fecha en `aprobado` de `estilo.md` (`aprobado: <AAAA-MM-DD> (chequeo de G02, sin parada: A-027)`) y, en `estilos/graficos/<slug>/ejecucion.md`, el nombre del estilo, las tipografías reemplazadas y el movimiento si la fuente no lo traía. Si el pedido era solo crear el estilo: mensaje `FIN` (formato de CLAUDE.md) con las rutas de `catalogo/catalogo.mp4` y `catalogo/hoja.jpg`. Si era editar un video, se sigue sin parar: Pablo ve el look en la parada de B05 (en "Mirar", `catalogo/hoja.jpg`) y en el candidato de B11, y lo cambia cuando quiera con `etapas/U02_actualizar-graficos/CONTEXT.md`.

## Medido

- 2026-10-03, `stickers-pastel` (un agente solo, G01 + G02 en 15 min, 105 turnos): kit con Bowlby One e Inter bajadas de google/fonts, `base.css` de 3,7 KB; cinco ejemplos de 3,7 a 6,3 KB cada uno; mirar cada uno con `snapshot` antes del siguiente lo hizo (dos vueltas en `e4` y `e5`); `lint` sin errores; capa de 27 s (1,9 MB) y catálogo.
- 2026-10-03: el primer catálogo se puso sobre un video de una persona y los ejemplos, que van en zonas fijas, le taparon la boca y los ojos. Por eso el catálogo va sobre fondo liso (paso 5).
- 2026-10-03: los primeros ejemplos salieron como láminas de presentación: renglones de texto con íconos de ~90 px y rótulos como "COMPARACIÓN" y "TRES PASOS". De ahí los tamaños mínimos de dibujo de `DESIGN.md` §5 y los puntos 3 y 11 de `_sistema/graficos/REVISAR.md`.
