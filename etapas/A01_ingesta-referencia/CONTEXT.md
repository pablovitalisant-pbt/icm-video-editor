# A01_ingesta-referencia — traer la referencia y abrir el estilo

Un solo trabajo: dejar una copia de trabajo del video de referencia en `referencias/<id>/reference.mp4`, registrar de dónde salió y anotarla en el estilo (v2 §4 pasos 1-2; C-2; A-011, A-040). Un estilo puede tener varias referencias: esta etapa se hace una vez por cada una. El original nunca se modifica. Es la entrada del bloque A (crear un estilo).

## Entradas

- Del pedido de Pablo: la referencia (URL o ruta de un archivo local) y, si los dice, nombre del estilo, dueño y su marca (URL o archivos). Lo que no diga: valores por defecto (modo de ejecución de CLAUDE.md, A-020).
- Si la referencia lleva música de fondo: sí o no, dicho por Pablo en el pedido o en la parada de inicio de `CONTEXT.md` (A-030). Es lo único de esta etapa que no tiene valor por defecto.
- Referencia: `_sistema/herramientas/CONTEXT.md` (yt-dlp y FFmpeg).
- No cargar: nada más. Esta etapa no mira el contenido del video.

## Proceso

Todo desde la raíz del ICM, en PowerShell. `$Y` = `_sistema\herramientas\.venv\Scripts\yt-dlp.exe`.

1. Nombres (C-2):
   - Estilo: `<slug>` = nombre en minúsculas, sin tildes, espacios → `-` (ej. "Servicios Digitales PBT" → `servicios-digitales-pbt`).
   - Referencia por URL: `<id>` = `<slug-del-canal>-<id-del-video>` (ej. `alex-hormozi-21flGkcZO3A`). Archivo local: `<slug-del-nombre-del-archivo>-<primeros 8 caracteres del sha256>`.
   - Si `referencias/<id>/ingesta.json` ya existe, la referencia ya está: no se baja de nuevo (un estilo nuevo puede reutilizar una referencia, A-011).
2. El estilo:
   - Estilo nuevo (no existe `estilos/edicion/<slug>/estilo.md`): crearlo con frontmatter `nombre`, `slug`, `dueño`, `marca`, `referencias` (lista, una línea `- referencias/<id>` por referencia, sin sangría), `creado`, y una línea que diga de dónde sale la gramática y de dónde la marca. Modelo: `estilos/edicion/servicios-digitales-pbt/estilo.md`.
   - Agregar a un estilo (ya existe): agregar la línea `- referencias/<id>` a `referencias` si no está (si el estilo trae `referencia:` sola, pasa a la lista con las dos). `aprobado` no se toca: el estilo se sigue usando como estaba hasta que A08 lo apruebe de nuevo con todas sus referencias. Nada más del estilo se toca aquí.
3. Referencia por URL:
   - Datos: `& $Y --js-runtimes node --skip-download --print "%(id)s|%(title)s|%(channel)s|%(upload_date)s|%(duration)s|%(width)sx%(height)s|%(view_count)s" <URL>`
   - Descarga, en segundo plano con `_sistema\herramientas\fondo.ps1` (`_sistema/herramientas/CONTEXT.md`) y log `referencias\<id>\descarga.log`, con este comando dentro de `-Comando` (la ruta de yt-dlp escrita: el proceso desprendido no conoce `$Y`): `_sistema\herramientas\.venv\Scripts\yt-dlp.exe --js-runtimes node -f "bv*[height<=1080][vcodec^=avc1]+ba[ext=m4a]/b[height<=1080][vcodec^=avc1]" --merge-output-format mp4 -o "referencias\<id>\reference.%(ext)s" <URL>`. Terminó cuando `-Esperar` sale con 0 y el log trae `[Merger] Merging formats`.
   Referencia en archivo local: `New-Item -ItemType Directory -Force referencias\<id>` y `Copy-Item <ruta> referencias\<id>\reference.<ext>`; si no es H.264 + AAC, se convierte: `ffmpeg -i referencias\<id>\reference.<ext> -c:v libx264 -crf 18 -preset veryfast -pix_fmt yuv420p -c:a aac -b:a 192k referencias\<id>\reference.mp4`.
4. Validar: `ffprobe -v error -show_entries format=duration,size:stream=index,codec_type,codec_name,width,height,r_frame_rate,avg_frame_rate,sample_rate,channels -of compact=p=0 referencias\<id>\reference.mp4`. Tiene que ser H.264 + AAC y la duración tiene que quedar a menos de 1 s de la informada (archivo local: de la del archivo original); si no, se bajó otra cosa: repetir.
5. Hash: `(Get-FileHash referencias\<id>\reference.mp4 -Algorithm SHA256).Hash`.
6. Escribir `referencias/<id>/ingesta.json` (formato abajo), con `musica_declarada` = `si` o `no` (lo que dijo Pablo). Si la referencia ya estaba (paso 1) y su `ingesta.json` no trae ese campo, se agrega ahora con lo que dijo Pablo; no se baja nada de nuevo.

## Salidas

- `referencias/<id>/reference.mp4` (H.264 + AAC; no va a git).
- `referencias/<id>/ingesta.json`: `id`, `origen` {`tipo` url|archivo, `url` o `ruta`, `titulo`, `canal`, `fecha_publicacion`, `vistas_al_ingresar`, `duracion_informada_s`}, `fecha_ingesta`, `archivo`, `formato_descargado`, `tamano_bytes`, `sha256`, `duracion_medida_s`, `video` {`codec`, `ancho`, `alto`, `fps`}, `audio` {`codec`, `sample_rate`, `canales`}, `validacion`, `musica_declarada` (`si` | `no`: lo que dijo Pablo; lo lee A05). Ejemplo: `referencias/alex-hormozi-21flGkcZO3A/ingesta.json`.
- `estilos/edicion/<slug>/estilo.md` con la referencia en su lista `referencias`.
- Sigue A02.

## Revisión

Sin parada de Pablo. Chequeo automático del paso 4 (códecs y duración).

## Medido

- 2026-09-30, `alex-hormozi-21flGkcZO3A` (621 s informados): sin filtro de códec, yt-dlp bajó el formato 616 (VP9 dentro de mp4, 232 MB). Con `vcodec^=avc1` baja 137+140: H.264 1920×1080 a 29,97 fps constantes + AAC 44,1 kHz estéreo, 150 MB, 620,90 s. Bajada completa en ~1 min.
- 2026-09-30: sin `--js-runtimes node`, yt-dlp avisa que falta un runtime de JavaScript y que pueden faltar formatos (YouTube). Con Node 22 no avisa.
- 2026-09-30: la referencia del piloto es horizontal 16:9 y el Reel es vertical 9:16. La gramática (ritmo, cortes, movimientos, captions, gráficos, sonido) se toma igual; la composición se traduce al perfil `reel` en A07.
- 2026-10-01, prueba de punta a punta (auditoría), referencia en archivo local de 90 s con espacio y ñ en el nombre: copia, validación y hash sin problemas; id `referencia-prueba-nandu-d674161b`. La validación de duración de un archivo local se hace contra el original (no hay duración informada).
