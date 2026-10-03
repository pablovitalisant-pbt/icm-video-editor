# B10b_graficos — escribir el gráfico de cada idea y ponerlo sobre el video

Un solo trabajo: por cada `grafico` planificado en B06, escribir en código un gráfico hecho para esa idea, con el look del estilo de gráficos del video; renderizarlos juntos como una capa transparente y ponerla sobre el video de la persona (A-023). Sale `videos/<id>/render/candidato.mp4`.

Cada gráfico se dibuja para su idea. No se reutiliza un gráfico cambiándole el texto, ni se copia la composición de los ejemplos del estilo ni la de otro gráfico del mismo video.

## Entradas

- `videos/<id>/visual-moments.json` (B06: la clave `grafico` de cada momento) y `videos/<id>/montaje/cortes.json`.
- `videos/<id>/render/persona.mp4` (B10: el video sin gráficos).
- `videos/<id>/video.md`: `estilo_edicion` y `estilo_graficos`.
- Del estilo de gráficos, `estilos/graficos/<graficos>/`: `DESIGN.md` (entero), `kit/base.css` (las variables y clases que existen) y UNO o dos archivos de `ejemplos/compositions/` para ver cómo se escribe el look en código.
- `_sistema/hyperframes/CONTEXT.md` (comandos y reglas para escribir un gráfico; leerlo entero) y `_sistema/graficos/REVISAR.md`.
- `_sistema/hyperframes/TECNICAS.md` y, de `_sistema/hyperframes/tecnicas/compositions/`, las demos de las técnicas que cada gráfico vaya a usar (cómo se arma y se anima un dibujo; no se copian).
- `estilos/edicion/<edicion>/style-system.json` (solo lo pasa al comando del paso 2).
- NO cargar: `EDITING_STYLE.md`, `referencias/`, `_sistema/remotion/COMPONENTES.md`, gráficos de otros videos.

## Proceso

1. Dónde está la cara en el video sin gráficos: `New-Item -ItemType Directory -Force videos\<id>\graficos`; `_sistema\herramientas\.venv\Scripts\python.exe _sistema\herramientas\rostro.py videos\<id>\render\persona.mp4 videos\<id>\graficos\rostro-persona.json --cada 0.5`.
2. Armar el proyecto: `_sistema\herramientas\.venv\Scripts\python.exe _sistema\herramientas\armar_graficos.py videos\<id>\visual-moments.json videos\<id>\montaje\cortes.json videos\<id>\graficos\rostro-persona.json estilos\edicion\<edicion>\style-system.json estilos\graficos\<graficos>\kit videos\<id>\graficos` (el quinto argumento es la carpeta `kit` del estilo, no la del estilo). Si sale con problemas (ancla que no se encuentra, gráficos que se pisan, un golpe fuera de su ventana), se corrige `visual-moments.json` (B06) y se repite. Deja en `videos/<id>/graficos/`: `index.html`, `index.motion.json`, `estilo/` (copia del kit), `paquetes.json` y un esqueleto por gráfico en `compositions/`. Esos archivos no se editan a mano, salvo el contenido de cada `compositions/<id>.html`.
3. Leer `paquetes.json`. Por cada gráfico trae: `idea`, `forma`, `contenido`, `texto_hablado`, `duracion_s`, los `golpes` (cada uno con su `t` en segundos desde el inicio del gráfico, la palabra que se dice y el `selector` que tiene que llevar el elemento que aparece), las `palabras` con sus tiempos, y dónde se puede dibujar: `rasgos` (ojos y boca de la persona: no se tapan), `libre` (rectángulos libres arriba y abajo de la cara), `panel` (si la persona está corrida hacia abajo: el rectángulo que queda para el gráfico) y `zona_segura`.
4. Escribir los gráficos, de a uno, en su `compositions/<id>.html`:
   - Antes de escribir, decidir en una línea qué se dibuja para ESTA idea: qué figura representa cada elemento de `contenido`, dónde va cada una y qué hace en cada golpe. Si la respuesta es "un bloque con el texto", volver a pensar: el gráfico tiene que mostrar el contenido (`_sistema/graficos/REVISAR.md` puntos 1 a 3).
   - Dónde: zona `banda` sin `panel` → dentro de un rectángulo de `libre`; con `panel` → dentro de `panel`, con un fondo propio que lo cubra entero (ahí el video no tiene nada detrás); zona `pantalla` → un fondo a todo el lienzo y el contenido dentro de `zona_segura`.
   - Con qué técnica se mueve: elegir de `_sistema/hyperframes/TECNICAS.md` la que cuenta esta idea (construir, transformar, conectar, medir, pegar, demostrar, bifurcar) y leer su demo.
   - Cómo: las reglas de `_sistema/hyperframes/CONTEXT.md` y el `DESIGN.md` del estilo (colores, letras y formas solo por las variables y clases de `estilo/base.css`, con el nombre exacto que tienen ahí; en los dibujos SVG también: `fill="var(--...)"`, nunca un color escrito a mano; dibujos como dice su sección 5; movimiento como dice su sección 7).
   - Imágenes que no se dibujan (el logo de la marca, una captura o una lámina del material): se copian al proyecto (`New-Item -ItemType Directory -Force videos\<id>\graficos\assets`; `Copy-Item <archivo> videos\<id>\graficos\assets\`) y se nombran en el gráfico como `assets/<archivo>`. Nunca con una ruta de afuera del proyecto.
   - Cada golpe mueve algo: su elemento (el `selector` del paquete) entra en su `t`. El último golpe no es el final: el gráfico sale antes de `duracion_s`.
   - Después de escribir cada uno: `pwsh -NoProfile -File _sistema\hyperframes\hf.ps1 lint videos\<id>\graficos` (0 errores), `_sistema\herramientas\.venv\Scripts\python.exe _sistema\herramientas\revisar_kit.py videos\<id>\graficos` (ninguna línea de ese archivo: cada una dice qué nombre no existe en el kit o qué color está escrito a mano, y qué variable usar) y mirarlo: `pwsh -NoProfile -File _sistema\hyperframes\hf.ps1 snapshot videos\<id>\graficos --at <tiempos del video: desde_s + cada t de golpe + 0.5, y uno antes de la salida> --no-end --output videos\<id>\graficos\cuadros\<id>` y abrir `contact-sheet.jpg`. Corregir lo que no pase `REVISAR.md` antes de seguir con el próximo.
5. Control de todos juntos: `_sistema\herramientas\.venv\Scripts\python.exe _sistema\herramientas\revisar_kit.py videos\<id>\graficos --salida videos\<id>\graficos\kit.json` tiene que decir `OK`. Después `pwsh -NoProfile -File _sistema\hyperframes\hf.ps1 check videos\<id>\graficos --json` (guardar la salida en `videos\<id>\graficos\check.json`): tiene que dar `"ok": true`: cada golpe aparece a tiempo, ningún texto se sale ni se pisa, contraste suficiente. Cada hallazgo nombra el archivo y el elemento: se corrige ahí (cómo leerlos: `_sistema/hyperframes/CONTEXT.md`, "Leer los hallazgos de check").
6. La capa: en segundo plano con `_sistema\herramientas\fondo.ps1`, log `videos\<id>\graficos\render.log`, comando `pwsh -NoProfile -File _sistema\hyperframes\hf.ps1 render videos\<id>\graficos --format webm --output videos\<id>\graficos\capa.webm`.
7. Control con números de la capa: `_sistema\herramientas\.venv\Scripts\python.exe _sistema\herramientas\qa_graficos.py videos\<id>\graficos\capa.webm videos\<id>\graficos\paquetes.json videos\<id>\graficos\qa-graficos.json`. Por cada gráfico mide: que se vea, que no tape ojos ni boca (`cara`), que un gráfico de zona `pantalla` tenga fondo a todo el lienzo (`fondo`) y uno con panel lo cubra (`fondo_panel`), que no se salga de la zona segura y que aproveche el lugar que tiene (`tamano`). Cada línea que imprime dice el gráfico, lo medido y qué hacer: se corrige ese archivo y se repiten los pasos 5 a 7 hasta que diga `OK`.
8. Sobre el video: `ffmpeg -v error -y -i videos\<id>\render\persona.mp4 -c:v libvpx-vp9 -i videos\<id>\graficos\capa.webm -filter_complex "[0:v][1:v]overlay=0:0:format=auto:shortest=1[v]" -map "[v]" -map 0:a? -c:v libx264 -crf 16 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a copy -movflags +faststart videos\<id>\render\candidato.mp4`.
9. Mirar los gráficos sobre la persona: por cada gráfico, dos cuadros del candidato (uno en su último golpe + 0,5 s y otro a mitad de la ventana): `New-Item -ItemType Directory -Force videos\<id>\graficos\sobre-video`; `ffmpeg -v error -y -ss <t> -i videos\<id>\render\candidato.mp4 -frames:v 1 -vf scale=360:-2 videos\<id>\graficos\sobre-video\<id>-<n>.png`, y mirarlos. Contra `REVISAR.md`, sobre todo: se entiende la idea, se lee sobre el video, no se parece al gráfico anterior. Lo que falle se corrige en su archivo y se repiten los pasos 4 (solo ese gráfico) a 9.

## Salidas

- `videos/<id>/graficos/` (el proyecto: `compositions/<id>.html` de cada gráfico, `paquetes.json`, `kit.json`, `check.json`, `qa-graficos.json`, cuadros). `capa.webm` y los PNG no van a git.
- `videos/<id>/render/candidato.mp4`.
- Sigue B11 (revisión).

## Revisión

Sin parada de Pablo (la parada es B11). Chequeo propio antes de seguir: `lint` sin errores, `_sistema\herramientas\revisar_kit.py` con `OK`, `check` con `"ok": true`, `_sistema\herramientas\qa_graficos.py` con `OK`, y cada gráfico mirado sobre el video contra `_sistema/graficos/REVISAR.md`.

## Medido

- 2026-10-03, `pbravo-cambio-paradigma-reel-2` (claude-deep solo, con `icm.ps1`, de B06 a la parada de B11: 54 min y 222 turnos en total, sin ninguna pregunta): `_sistema\herramientas\rostro.py` y `_sistema\herramientas\armar_graficos.py` a la primera (8 paquetes, con la cara y las zonas libres de cada ventana); 8 gráficos de 2,8 a 8,7 KB cada uno, escritos a ~1 por minuto; `lint` 0 errores; `check` terminó en `"ok": true` después de cuatro vueltas de corrección; el logo de la marca lo copió a `graficos/assets/`.
- 2026-10-03, mismo video: la capa lanzada con `_sistema\herramientas\fondo.ps1` se cortó dos veces a los 90 s (`render_cancelled_parent_exited`); el agente la renderizó en primer plano (unos 4 min). Arreglado en `_sistema\hyperframes\hf.ps1` (ver `_sistema/hyperframes/CONTEXT.md`, Medido): con eso, 239 s en segundo plano.
- 2026-10-03, mismo video: al mirar los cuadros sobre el video el agente encontró solo que un gráfico de zona `pantalla` había quedado sin fondo, encima de la cara, y lo corrigió. No vio que los gráficos a pantalla completa usaban una parte chica del lienzo ni que los de la franja eran muy chicos. Por eso el paso 7 (`_sistema\herramientas\qa_graficos.py`, S-050) y el punto 11 de `_sistema/graficos/REVISAR.md`.
- 2026-10-03, mismo video: candidato de 59,9 s, H.264 yuv420p, 89,6 MB, puesto con FFmpeg sobre `persona.mp4`.
- 2026-10-03, `pbravo-cambio-paradigma-reel-2`, segunda vuelta: con un momento con panel, el paquete trae el rectángulo `panel` y el gráfico lo llenó con su fondo; `_sistema\herramientas\qa_graficos.py` terminó en `OK`.
