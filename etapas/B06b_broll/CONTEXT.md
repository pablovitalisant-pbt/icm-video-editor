# B06b_broll — el b-roll del video: generar el IA y preparar el propio

Un solo trabajo: dejar listo cada clip de b-roll que planificó B06 (clave `broll` de `visual-moments.json`), en el lienzo del formato y con la duración exacta de su ventana, y anotar lo que costó (A-050). Tres tipos: `propio` (se recorta), `ia` (texto a video) e `ia_imagen` (imagen a video con el método UGC real: la foto real se transforma en una sola pasada para que no sea un deepfake, el agente aprueba la imagen y se anima; A-051). Sale `videos/<id>/broll/` (`m<n>.mp4` por momento y `broll.json`). Si ningún momento lleva `broll`, esta etapa no va.

## Entradas

- `videos/<id>/visual-moments.json` y `videos/<id>/montaje/cortes.json` (B06).
- `videos/<id>/video.md`: `formato`, `broll_ia`, `broll_propio`.
- La clave de kie.ai: `KIE_API` en el `.env` de la raíz del ICM (la lee la herramienta; nunca se muestra ni se copia a otro archivo).
- Imágenes de `ia_imagen`: se hacen en Google Flow con la cuenta de Pablo (`_sistema/flow/CONTEXT.md`; gratis, ~1 min cada una), con una ventana de Chrome a la vista. Tu consola tiene que correr en la sesión de Windows de Pablo (medido: lanzado por otra vía, Chrome no ve la sesión de Google). kie (`--motor-imagen kie`, 18 créditos por imagen) queda solo de respaldo.
- NO cargar: el código de `_sistema/herramientas/broll.py`, `_sistema/herramientas/kie.py` ni `_sistema/herramientas/gasto.py` (lo que piden y lo que hacen está en `_sistema/herramientas/CONTEXT.md`, secciones de esas herramientas).

## Proceso

1. Si hay momentos `ia_imagen`, primero las imágenes, en segundo plano con `_sistema\herramientas\fondo.ps1` **con `-Sesion`** (sin él, Chrome no ve la sesión de Google: medido, `SIN SESION` en 5 s; log `videos\<id>\broll\imagenes.log`): `_sistema\herramientas\.venv\Scripts\python.exe _sistema\herramientas\broll.py videos\<id>\visual-moments.json videos\<id>\montaje\cortes.json videos\<id>\broll --formato <formato> --max-ia <broll_ia> --max-propio <broll_propio> --imagenes`. Mientras corre, B07 (una imagen de Flow tarda ~1 min; no abrir otra ventana de Chrome con el mismo perfil mientras tanto). Si el log dice `SIN SESION`: `BLOQUEO B06b` (Pablo corre `node _sistema\flow\flow_imagen.mjs --login`, inicia sesión y cierra la ventana) o, si Pablo lo autoriza en esa parada, `--motor-imagen kie`. Con `FIN`, mirar cada `m<n>.img<k>-comparacion.jpg` (la foto real a la izquierda, la generada a la derecha; las de personas, también la imagen a tamaño completo) y aprobar solo la que cumple todo: se ve como foto real de teléfono (grano, textura de piel con poros, luz pareja; sin piel de cera ni brillo de plástico), mismo encuadre y luz que la foto, sin objetos inventados, manos y dedos bien (ni uno de más), la persona NO es la de la foto, nada de texto ni logos. La aprobada: su `k` en `elegida` de `videos\<id>\broll\imagenes.json`. La que falla: `--regenerar <n>` (mismo comando que arriba, cambiando `--imagenes` por `--regenerar <n>`), que vuelve a partir de la foto real, nunca de la imagen generada; máximo 3 intentos por momento. Si los 3 fallan: otra foto de `broll_referencias` en `visual-moments.json` (y `--imagenes` de nuevo), o el momento pasa a `ia` (texto a video) si queda tope; se anota en `ejecucion.md` y va al "Decidí yo" de B11.
2. Apenas B06 da `OK` en la revisión del b-roll (su paso 7) y, si hay `ia_imagen`, todas tienen `elegida`, en segundo plano con `_sistema\herramientas\fondo.ps1` (log `videos\<id>\broll\broll.log`), desde la raíz del ICM: `_sistema\herramientas\.venv\Scripts\python.exe _sistema\herramientas\broll.py videos\<id>\visual-moments.json videos\<id>\montaje\cortes.json videos\<id>\broll --formato <formato> --max-ia <broll_ia> --max-propio <broll_propio>`. Gasta créditos solo en los b-roll IA, hasta el tope que da `broll_ia` (aprobado en la parada de B05); los propios no cuestan. Sin esperar, se sigue con B07, B08 y B09: el resultado hace falta recién en B10.
3. En B10, antes de copiar los clips: `pwsh -NoProfile -File _sistema\herramientas\fondo.ps1 -Log videos\<id>\broll\broll.log -Esperar 100` hasta `FIN`. La tabla del gasto y el resultado de cada clip están en el log; el detalle, en `broll.json`.

## Si falla

- Código 1 (el plan no cierra): se corrige en `visual-moments.json` (B06) y se vuelve a lanzar.
- Código 3 (algún clip no salió; `broll.json` → `fallos`): se vuelve a lanzar el mismo comando una vez. La herramienta nunca relanza sola una tarea que kie.ai ya cobró: consulta su estado y la baja si terminó; los clips listos no se rehacen. Si sigue fallando, ese momento va sin b-roll: se le quita la clave `broll` en `visual-moments.json`, se corre B07 de nuevo, y se anota en `ejecucion.md` y en el "Decidí yo" de B11. Si el motivo es el tope o un costo real mayor que el estimado, no se gasta más: el momento va sin b-roll y Pablo lo ve en B11.
- Sin créditos o sin clave (el log lo dice): es un bloqueo (CLAUDE.md, modo de ejecución): `BLOQUEO B06b`, qué falta, y la pregunta de si sigue sin b-roll IA.

## Salidas

- Con `ia_imagen`: `videos/<id>/broll/imagenes.json` (los intentos de cada momento, con `motor`, y la `elegida`), `m<n>.img<k>.png` (+ `.json` y `.prompt.txt` si es de Flow) y `m<n>.img<k>-comparacion.jpg`.
- `videos/<id>/broll/m<n>.mp4` (no van a git), `broll.json` (los clips con su ventana, tipo, lo que muestran, sus créditos, y el gasto total en créditos y USD), y por cada b-roll IA `m<n>.tarea.json` (la tarea de kie.ai) y `m<n>.kie.mp4` (el clip tal como vino).
- Sigue B07 (ya en marcha); B10 copia los clips al render.

## Revisión

Sin parada de Pablo (el gasto lo aprobó en B05; ve el resultado en B11 y el gasto en el reporte de B12). Chequeo propio: cada imagen `ia_imagen` animada fue aprobada mirándola (paso 1); código 0, un `m<n>.mp4` por cada momento con `broll`, y `gasto.creditos` de `broll.json` no mayor que `broll_ia` × el estimado por clip.

## Medido

- 2026-10-23: imagen en Google Flow con `_sistema/flow/flow_imagen.mjs` desde la foto real de una mano con un vaso: 60,8 s (esperar 40 s), 768 × 1376, imagen nueva (PSNR 29,7 dB contra la foto), mismo encuadre y objetos; el cambio pedido de la mano casi no se vio (lo detecta la revisión del paso 1 y se regenera). Con el MCP genérico la misma imagen había tomado 10 min y 117 pasos.

- 2026-10-23, prueba real (copia de un reel entregado, fuera del ICM): texto a video (`kling-2.6/text-to-video`, 5 s, 9:16) cobró 55 créditos (`creditsConsumed`), clip de 1080 × 1920 y 5,04 s; la tarea esperó en cola más de 5 min (la espera de la herramienta, 320 s, se cortó; la segunda corrida la recuperó sin crear otra tarea ni cobrar de nuevo). Imagen a video (`kling-2.6/image-to-video`, 5 s) desde una imagen de 768 × 1376: 55 créditos, clip de 1076 × 1924 en ~2 min, normalizado a 1080 × 1920. Gasto total de la prueba: 110 créditos (0,55 USD), todos confirmados.

- 2026-10-23: kie.ai publica 18 créditos por imagen de `nano-banana-pro` (1K y 2K) y, para `kling-2.6/image-to-video`, las mismas duraciones que texto a video (estimado 55 por clip de 5 s, SIN MEDIR).
- 2026-10-23: kie.ai publica para `kling-2.6/text-to-video` sin sonido 55 créditos por clip de 5 s (0,005 USD por crédito en el paquete de la cuenta). Lo real se mide en la primera corrida (`creditsConsumed`).
