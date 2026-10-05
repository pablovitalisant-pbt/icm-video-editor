# _sistema/herramientas — herramientas del ICM (S00)

Todo vive dentro de la carpeta del ICM (A-009). En la columna Versión, `S-NNN` identifica el cambio que dejó una herramienta propia como está; no es un archivo.

## Qué hay y dónde

| Herramienta | Versión | Para qué (etapa) | Cómo se llama |
|---|---|---|---|
| Python, entorno propio | 3.13.8 | base de las herramientas Python | `_sistema\herramientas\.venv\Scripts\python.exe` |
| yt-dlp | 2026.08.19 | bajar referencias (A01) | `_sistema\herramientas\.venv\Scripts\yt-dlp.exe --js-runtimes node ...` |
| WhisperX (+ faster-whisper 1.2.1, torch 2.8.0 CPU) | 3.8.6 | transcripción con tiempo por palabra (A03, B02) | `_sistema\herramientas\.venv\Scripts\whisperx.exe <video> --model small --language <idioma: en, es...> --device cpu --compute_type int8 --output_format json --output_dir <carpeta>` |
| PySceneDetect | 0.7.1 | cortes de plano (A04) | `_sistema\herramientas\.venv\Scripts\scenedetect.exe` |
| OpenCV | 5.0.0 | medir cuadros: movimiento, encuadre (A04) | `import cv2` con el Python del entorno |
| praat-parselmouth, soundfile | 0.4.7, 0.14.0 | medir la voz: tono, ritmo, pausas (A05) | `import parselmouth, soundfile` |
| Pillow | 12.3.0 | hojas de miniaturas, medir píxeles y anchos de texto con las fuentes reales (A04, A07, A08, B03, B11) | `from PIL import Image, ImageFont` con el Python del entorno |
| fontTools | 4.66.1 | fijar el ancho de una fuente variable (A08) | `_sistema\herramientas\.venv\Scripts\python.exe -m fontTools.varLib.instancer ...` (el `python` del sistema no la tiene) |
| FFmpeg / ffprobe | 8.1.1 | medir, extraer, convertir | `ffmpeg`, `ffprobe` (ya estaban en el PC: `C:\ffmpeg\bin`) |
| Node | 22.20.0 | runtime de JavaScript para yt-dlp; más adelante Remotion y HyperFrames | `node` (ya estaba en el PC) |
| uv | 0.11.0 | crear el entorno e instalar paquetes | `uv` (ya estaba en el PC) |
| `tecnico.py` | S-002 | ficha técnica de un video: pistas, dimensiones con rotación, fps, CFR/VFR, cuadros, sonoridad (A02, B01) | `...\.venv\Scripts\python.exe _sistema\herramientas\tecnico.py <video> <salida.json> [--frames]` |
| `inventario.py` | S-019 | inventario de la carpeta del material de un video: tipo de cada archivo, ficha técnica de videos y audios (la de `tecnico.py`), tamaño de imágenes, avisos (VFR, rotación, sin audio, varias cámaras o tomas, audio aparte) (B01) | `...\.venv\Scripts\python.exe _sistema\herramientas\inventario.py <carpeta> <salida.json>` |
| `segmentos.py` | S-020 | en una transcripción de WhisperX: pausas, repeticiones (tomas repetidas), falsos arranques y palabras dudosas, con tiempos; no corta nada (B02) | `...\.venv\Scripts\python.exe _sistema\herramientas\segmentos.py <whisperx.json> <salida.json> [--desde S] [--hasta S] [--pausa 0.3] [--confianza 0.5] [--ventana 30]` |
| `ubicar.py` | S-021 | dónde se dice cada línea de un texto (guion) en una transcripción de WhisperX: todas las tomas, la cadena en orden y el tramo que cubre (B02-B05) | `...\.venv\Scripts\python.exe _sistema\herramientas\ubicar.py <whisperx.json> <texto.txt> <salida.json> [--umbral 0.6] [--ventana 120]` |
| `rostro.py` | S-024 | dónde está la cara de la persona en un video (caja, ojos, nariz, boca) cada N s, y su mediana y movimiento, en coordenadas del video como se ve (B03) | `...\.venv\Scripts\python.exe _sistema\herramientas\rostro.py <video> <salida.json> [--desde S] [--hasta S] [--cada 0.5] [--ancho 540]` |
| `unidades.py` | S-025 | un tramo de una transcripción de WhisperX partido en oraciones, con el tiempo de su primera y última palabra, pausas y velocidad (B04) | `...\.venv\Scripts\python.exe _sistema\herramientas\unidades.py <whisperx.json> <salida.json> [--desde S] [--hasta S] [--pausa_corte 0.7]` |
| `cortes.py` | S-027 | lista de cortes del montaje: ajusta cada tramo del script al habla real (energía del audio, umbral relativo al piso de ruido), recorta las pausas internas y da los tiempos raw → montaje de cada palabra (B08) | `...\.venv\Scripts\python.exe _sistema\herramientas\cortes.py <video_o_audio> <script-lock.json> <whisperx.json> <salida.json> [--pausa_max 0.3] [--pausa_deja 0.15] [--margen_db 10] [--pre 0.05] [--post 0.08] [--silencio_min 0.12]` |
| `montar.py` | S-028 | arma `corte.mp4` con los segmentos de `cortes.py`: orientación aplicada, 30 fps constantes, audio sin clics en los cortes, y verifica duración y sincronía (B08) | `...\.venv\Scripts\python.exe _sistema\herramientas\montar.py <raw> <cortes.json> <salida.mp4> [--fps 30] [--crf 16] [--fundido_ms 8]` |
| `master_voz.py` | S-030 | la voz del corte a la sonoridad del estilo (paso alto, compresor solo si hace falta, ganancia fija con limitador de picos) sin tocar el video, y verifica el objetivo (B11) | `...\.venv\Scripts\python.exe _sistema\herramientas\master_voz.py <entrada> <salida> --lufs -16.7 --lra 4 --tp -1.0` |
| `sfx_kit.py` | S-031, S-039, S-069 | arma la biblioteca de efectos, `sonidos/efectos/`: golpe grave, drop, ping, click, tics, whoosh, cierre y los que agregue `fuentes.json`, + `kit.json` (`sonidos/CONTEXT.md`); por síntesis (semilla fija) o, los que nombra `fuentes.json`, desde un archivo real | `...\.venv\Scripts\python.exe _sistema\herramientas\sfx_kit.py sonidos\efectos --semilla 7` |
| `mezclar.py` | S-035, S-069, S-071 | la pista final: voz masterizada + efectos del kit en su segundo, con el nivel del efecto, del estilo o del catálogo del kit respecto de la voz; con `--musica`, una cama de música bajo la voz (ninguna etapa la usa todavía); estéreo 48 kHz y verificación de sonoridad y pico (B09) | `...\.venv\Scripts\python.exe _sistema\herramientas\mezclar.py <voz> <efectos.json> <kit_carpeta> <style-system.json> <salida.wav> [--musica <pista>]` |
| `qa_final.py` | S-036 | control del video final: técnico del formato (tamaño sin rotación, fps, códecs, estéreo, faststart, duración), sonoridad y pico, primer cuadro, sincronía de las frases clave con la voz y legibilidad de cada texto del plan (B12-B13) | `...\.venv\Scripts\python.exe _sistema\herramientas\qa_final.py <final.mp4> <style-system.json> reel <salida.json> [--plan <plan.json> --cortes <cortes.json>]` |
| `qa_cara.py` | S-046 | que ningún gráfico tape la cara: renderiza el plan sin gráficos (`solo_persona`) a escala chica, detecta la cara con YuNet y mide cuánto de los rasgos (ojos, nariz, boca) cambia en el candidato, cada 0,5 s; tramos con las capas que tapan (B11) | `...\.venv\Scripts\python.exe _sistema\herramientas\qa_cara.py <candidato.mp4> <plan.json> <carpeta_publica> <salida.json> [--cada 0.5] [--umbral 0.03] [--escala 0.25]` |
| `armar_plan.py` | S-037 | de `visual-moments.json` (anclas a palabras dichas) al plan de la composición `Montaje`, la lista de efectos para `mezclar.py` y `EDIT_PLAN.md`, con los tiempos reales de `cortes.json` (B06-B07) | `...\.venv\Scripts\python.exe _sistema\herramientas\armar_plan.py <visual-moments.json> <cortes.json> <style-system.json> <carpeta_salida>` |
| `armar_graficos.py` | S-048, S-053 a S-059, S-077 | de la clave `grafico` de `visual-moments.json` al proyecto HyperFrames de los gráficos de un video: `index.html` (cada gráfico en su tiempo), `paquetes.json` (por gráfico: idea, golpes con su segundo, palabras, dónde está la cara y qué zona queda libre), `index.motion.json` (qué controla `check`), copia del kit del estilo y un esqueleto por gráfico (B10b) | `...\.venv\Scripts\python.exe _sistema\herramientas\armar_graficos.py <visual-moments.json> <cortes.json> <rostro-persona.json> <style-system.json> <carpeta del kit: estilos\graficos\<slug>\kit> <carpeta de salida>`; para revisar el plan en B06, sin render: `... armar_graficos.py --revisar <visual-moments.json> <cortes.json> <style-system.json>` |
| `qa_graficos.py` | S-050 | control con números de la capa de gráficos, por gráfico: se ve, no tapa ojos ni boca, tiene fondo si es a pantalla completa o con panel, no se sale de la zona segura y aprovecha el lugar que tiene (B10b) | `...\.venv\Scripts\python.exe _sistema\herramientas\qa_graficos.py <capa.webm> <paquetes.json> <salida.json> [--cada 0.5]` |
| `revisar_kit.py` | S-051, S-052, S-060, S-078 | el control de un proyecto HyperFrames antes de renderizar (los gráficos de un video o los ejemplos de un estilo): variables, clases y pictogramas que no existen, colores escritos a mano, marcas que tapan un texto desbordado, lo que el render cuadro a cuadro no puede reproducir (`prohibido`) y, con `--check`, cada hallazgo de disposición de `check` (G02, U02, B10b) | `...\.venv\Scripts\python.exe _sistema\herramientas\revisar_kit.py <carpeta del proyecto> [--check <salida de check>] [--salida <archivo.json>]` |
| `movimiento.py` | S-073, S-074, S-083, S-084 | ver y medir el movimiento de un video (la capa de gráficos, un candidato, un video de referencia): tiras de 12 cuadros seguidos en los momentos de más movimiento, hoja de cuadros, eventos y tramos quietos; con `--paquetes`, por cada golpe de cada gráfico: si cambia algo, cuándo se lee, si entra con movimiento o solo con opacidad, y su tira; por gráfico, cuánto queda quieto y cómo sale (B10c, G01, G02) | `...\.venv\Scripts\python.exe _sistema\herramientas\movimiento.py <video> <carpeta de salida> [--rapidos 2] [--hoja-max 120] [--paquetes <paquetes.json>] [--telefono <candidato.mp4>]` |
| `critica.py` | S-075, S-085 | la compuerta de las vueltas de crítica de los gráficos: comprueba la forma de `critica.json` y del `lector.json` de cada vuelta, baja las notas del lector a los topes (fallas vistas y hallazgos medidos) y da el veredicto (`OTRA VUELTA`, `SIGUE`, `TOPE`) (B10c) | `...\.venv\Scripts\python.exe _sistema\herramientas\critica.py <critica.json> [--min 3] [--max 5]` |
| `capa_final.py` | S-082 | la capa final de gráficos con desenfoque de movimiento: renderiza cada gráfico por separado a 240 cuadros por segundo, promedia sus subcuadros y lo escribe en su lugar de una capa del largo del video (B10c) | `...\.venv\Scripts\python.exe _sistema\herramientas\capa_final.py <carpeta del proyecto> <salida.webm> [--fps 30] [--subcuadros 8] [--obturador 180] [--temporal <carpeta>]` |
| `desenfoque.py` | S-081 | desenfoque de movimiento de una capa renderizada a un múltiplo de los cuadros por segundo finales (el promedio lo usa `capa_final.py`; suelta sirve para una capa corta) | `...\.venv\Scripts\python.exe _sistema\herramientas\desenfoque.py <capa rápida.webm> <salida.webm> [--fps 30] [--obturador 180]` |
| `armar_iconos.py` | S-057 | arma los pictogramas del motor desde Phosphor Icons: `_sistema/hyperframes/iconos/iconos.svg` (un `<symbol>` por pictograma, con línea y relleno por variables) y `CATALOGO.txt` (para buscar). Solo se corre al cambiar la versión del paquete | `...\.venv\Scripts\python.exe _sistema\herramientas\armar_iconos.py` |
| `fondo.ps1` | S-045, S-068 | lanzar en segundo plano, sin abrir ninguna ventana, un comando que puede pasar del tiempo máximo de una llamada a la consola, con toda su salida a un log que termina en `FIN <código> <s> s`, y esperarlo (todas las etapas que dicen "en segundo plano") | `pwsh -NoProfile -File _sistema\herramientas\fondo.ps1 -Log <ruta.log> -Comando '<comando>'` y `... -Log <ruta.log> -Esperar 100` |
| `eventos.py` | S-003, S-004 | eventos visuales (cortes, animaciones), tramos quietos y hojas antes/después para clasificar mirando (A04) | `...\.venv\Scripts\python.exe _sistema\herramientas\eventos.py <video> <carpeta> [--transcript <json>] [--umbral 4.0] [--desde S] [--hasta S]` |
| `suaves.py` | S-005 | cambios visuales bajo el umbral de eventos.py (jump cuts, frases, paneles, brillos) + hojas (A04) | `...\.venv\Scripts\python.exe _sistema\herramientas\suaves.py <video> <carpeta_eventos> [--transcript <json>]` |
| `voz.py` | S-007 | voz y fondo: sonoridad de cada pista, voz sobre fondo, palabras/s, pausas, tono (A05, B) | `...\.venv\Scripts\python.exe _sistema\herramientas\voz.py <voz.wav> <resto.wav> <whisperx.json> <salida.json>` |
| `sfx.py` | S-006 | efectos en la pista "resto": candidatos por banda, relación con cambios de imagen y palabras, hojas de espectrogramas (A05) | `...\.venv\Scripts\python.exe _sistema\herramientas\sfx.py <resto.wav> <carpeta> [--eventos <carpeta_eventos>] [--transcript <json>] [--umbral 18]` |
| `musica.py` | S-070 | en las dos pistas que deja Demucs de una referencia: en qué tramos hay música, a qué nivel bajo la voz y con qué tempo (ninguna etapa la usa todavía) | `...\.venv\Scripts\python.exe _sistema\herramientas\musica.py <resto.wav> <voz.wav> <salida.json> [--ventana 1.0] [--min_tramo 5.0]` |
| `narrativa.py` | S-008, S-009 | densidad por sección narrativa: palabras/s, cambios de imagen y efectos por sección, cambios entre/dentro de oraciones y en palabras enfatizadas (A06, B) | `...\.venv\Scripts\python.exe _sistema\herramientas\narrativa.py <secciones.json> <whisperx.json> <salida.json> [--eventos <carpeta>] [--suaves-tsv <tsv>] [--sfx <sfx.json>] [--sfx-tsv <tsv>] [--voz <voz.wav>]` |
| Remotion (+ @remotion/cli, @remotion/fonts; React 19.2.3, TypeScript 5.9.3) | 4.0.531 | composición y render de los videos (A08, B08-B13) | proyecto en `_sistema/remotion/`; desde ahí: `npx remotion render <Composicion> out/<archivo>.mp4 --props=<props.json>` o `npx remotion still <Composicion> out/<archivo>.png --frame=<n> --props=<props.json>` |
| YuNet (modelo de detección de caras para `cv2.FaceDetectorYN`) | `face_detection_yunet_2026may.onnx` | encuadre de la persona en el raw (B03) | `_sistema\herramientas\modelos\face_detection_yunet_2026may.onnx` (no va a git; se baja con el comando de "Instalar desde cero") |
| Demucs | 4.1.0 | separar la voz del resto (música, efectos) (A05, B11) | `_sistema\herramientas\.venv\Scripts\demucs.exe --two-stems=vocals -n htdemucs -o <carpeta> <audio.wav>` |
| Python del sistema | 3.14.5 | ninguna etapa lo usa: las herramientas corren con el Python del entorno (primera fila) | `python` |

## tecnico.py (S-002)

Solo biblioteca estándar + `ffprobe`/`ffmpeg`. Corre con el Python del entorno o el del sistema. Tests: `python -m unittest discover -s _sistema/herramientas/tests` (9, medios sintéticos).
Escribe `<salida.json>`: `archivo`, `ruta`, `tamano_bytes`, `contenedor` {`formato`, `duracion_s`, `bitrate_bps`, `n_pistas`}, `pistas` [{`index`, `tipo`, `codec`, `duracion_s`}], `video` {`index`, `codec`, `perfil`, `pix_fmt`, `ancho_guardado`, `alto_guardado`, `rotacion`, `ancho`, `alto` (como se ve), `relacion_aspecto`, `fps_nominal`, `fps_promedio`, `fps`, `cfr`, `n_frames`, `duracion_s`, `bitrate_bps`} o `null`, `audio` {`index`, `codec`, `sample_rate`, `canales`, `layout`, `bitrate_bps`, `duracion_s`, `loudness` {`integrado_lufs`, `rango_lra`, `pico_verdadero_dbtp`}} o `null`, `tiempo` {`base` cfr|vfr, `fps`, `regla`, `archivo_frames`}.
- `video`/`audio` = la primera pista de cada tipo, esté en el índice que esté. `cfr` = true solo si r_frame_rate y avg_frame_rate son la misma fracción.
- Si es VFR (o con `--frames`) escribe además `<salida>.frames.csv` (`cuadro,t_s`, en orden de presentación).
- Error (archivo inexistente, sin pistas, falta ffprobe): mensaje a stderr, código 1, no escribe el JSON. Éxito: imprime `OK <salida.json>`.

## inventario.py (S-019)

Biblioteca estándar + Pillow + `tecnico.py`; corre con el Python del entorno. No toca la carpeta (ni se inventaría a sí mismo si la salida cae adentro).
- Escribe `<salida.json>`: `carpeta`, `archivos` [{`ruta` relativa con `/`, `tipo` (video, audio, imagen, documento, otro, por extensión), `tamano_bytes`, y `ficha` (= `tecnico.describir`) en videos y audios, `ancho`/`alto` en imágenes, `error` si no se pudo leer}], orden alfabético; `resumen` (cantidad por tipo, `duracion_video_s`); `avisos` (textos en español que nombran el archivo).
- La ficha de un VFR no trae la tabla de cuadros: para eso, `tecnico.py` sobre ese video.
- Carpeta inexistente o vacía: código 1, sin JSON. Éxito: `OK <salida.json>` y el resumen.
- `tecnico.py` expone `describir(ruta) -> dict` (la ficha sin escribir nada); `ficha()` la usa.

## segmentos.py (S-020)

Solo biblioteca estándar. Escribe `<salida.json>`: `archivo`; `palabras` [{`i`, `texto`, `inicio`, `fin`, `score`, `sin_tiempo`?}] (sin tiempo: toma el `fin` de la anterior); `pausas` [{`desde`, `hasta`, `duracion_s`, `antes`}] mayores que `--pausa`; `dudosas` (score < `--confianza`); `repeticiones` [{`primera`, `segunda` ({`desde_i`, `hasta_i` inclusive, `desde`, `hasta`, `texto` normalizado}), `palabras`, `separacion_s` (hueco entre las dos)}] de 3 o más palabras dentro de `--ventana` s, solo la más larga; `falsos_arranques` [{`desde`, `hasta`, ...}]; `resumen`.
- Índices sobre la lista ya filtrada por `--desde`/`--hasta`; una repetición con una parte fuera del tramo no sale.
- Las repeticiones cortas también marcan frases repetidas a propósito: son candidatas, las decide B05.

## ubicar.py (S-021)

Solo biblioteca estándar (`difflib`). `texto.txt`: una línea dicha por renglón (el agente la arma desde el guion). Escribe `<salida.json>`: `lineas` [{`numero`, `texto`, `tomas` [{`desde`, `hasta`, `desde_i`, `hasta_i`, `similitud`, `dicho`}]}]; `cadena` (una toma por línea o `null`, en el orden del texto, con no más de `--ventana` s entre tomas; a igual similitud, la última toma); `tramo` {`desde`, `hasta`, `duracion_s`, `lineas_cubiertas`, `lineas_total`, `sin_ubicar`}.
- Compara palabras normalizadas (minúsculas, sin tildes ni puntuación). Ventanas de largo de la línea ± 4 palabras.
- Las líneas de 1-2 palabras dan muchas tomas falsas: leer la `cadena`, no todas las tomas. Una toma puede empezar después del comienzo real de la oración (si se dijo distinto): los cortes se ajustan con las palabras de la transcripción.

## rostro.py (S-024)

OpenCV (`cv2.FaceDetectorYN` con el modelo YuNet de `modelos/`, ver "Instalar desde cero") + FFmpeg en una sola pasada por tramo. Escribe `<salida.json>`: `video` {`ancho`, `alto`} como se ve; `muestras` [{`t`, `cara`: null o {`x`, `y`, `ancho`, `alto`, `ojo_izq`, `ojo_der`, `nariz`, `boca_izq`, `boca_der`, `confianza`, `caras_extra`}}] a tamaño completo (si hay varias caras, la más grande); `resumen` {`muestras`, `con_cara`, `sin_cara`, `ojos_y_mediana`, `ojos_x_mediana`, `ojos_y_p10_p90`, `alto_cara_mediana`, `movimiento_px` {`x`, `y`} (desviación estándar)}.
- OpenCV 5 imprime un aviso `Targets are not supported by the new graph engine` en cada corrida: no afecta.
- La muestra con `t` = T se mide sobre el cuadro que el video muestra en el segundo T (S-053; `fps=1/<cada>:round=up:start_time=0`). Hasta el 2026-10-03 el filtro `fps=1/<cada>` a secas entregaba un cuadro de hasta `cada`/2 s después: con `--cada 0.5`, la cara del segundo 17,73 con la etiqueta 17,5 (medido contra cuadros sacados con `ffmpeg -i ... -ss`). `qa_cara.py` tenía el mismo corrimiento y se arregló igual. Los `rostro*.json` escritos antes de esa fecha tienen ese corrimiento.

## unidades.py (S-025)

Solo biblioteca estándar; importa `segmentos.py` (misma regla para palabras sin tiempo y tramos). Una oración termina en `.`, `?`, `!` o `…` o en una pausa mayor que `--pausa_corte`. Escribe `<salida.json>`: `unidades` [{`n`, `texto`, `desde`, `hasta`, `duracion_s`, `palabras`, `desde_i`, `hasta_i`, `pausa_antes_s`, `pausa_despues_s`, `palabras_por_s`, `pausas_internas`}]; `resumen` {`unidades`, `duracion_tramo_s`, `duracion_hablada_s`, `pausas_entre_s`}.

## cortes.py (S-027)

Biblioteca estándar + numpy + FFmpeg (una pasada por tramo, mono 16 kHz, ventanas de 10 ms); importa `segmentos.py`. Piso de ruido = percentil 10 de todas las ventanas; habla = piso + `--margen_db`. Escribe `<salida.json>`: `segmentos` [{`raw_desde`, `raw_hasta`, `montaje_desde`, `montaje_hasta`, `tramo`, `corte_antes` ("inicio" | "entre_tramos" | "pausa_interna")}] contiguos; `palabras` [{`texto`, `raw_inicio`, `raw_fin`, `montaje_inicio`, `montaje_fin`, `tramo`}] (una palabra estirada sobre un silencio se recorta a su segmento); `resumen`; `avisos` (tramo sin habla en el borde pedido: usa los tiempos pedidos).
- De cada pausa interna mayor que `--pausa_max` quedan `--pausa_deja` s (la mitad pegada a cada lado del habla): cada quite es un corte (jump cut) que el plan de montaje tiene que cubrir.
- WhisperX a veces estira una palabra sobre un silencio (en el piloto, "usar" dura 8,4 s): por eso los bordes salen del audio, no de la transcripción.
- Silencio = al menos `--silencio_min` (0,12 s) bajo el umbral: los huecos de las consonantes (la /t/ de "hasta", ~60 ms) no cuentan (S-033). Si el borde pedido cae en habla continua, corta en el límite de palabra de la transcripción, en el mínimo de energía a ±40 ms, y lo anota en `avisos` ("corte en habla continua"). En `palabras` entra toda palabra con al menos la mitad de su audio adentro.

## montar.py (S-028)

Biblioteca estándar + FFmpeg (una corrida; con más de ~150 segmentos, el filtro va a un archivo). `fps` al principio (el raw VFR pasa a una rejilla) y otra vez después del `concat`; los bordes de cada segmento se pegan a la rejilla de cuadros (hasta medio cuadro de diferencia con `cortes.py`). Fundido de `--fundido_ms` en cada borde de audio. H.264 CRF 16, AAC 48 kHz 256 kbps (los canales del raw). Escribe `<salida>.json` (duraciones de video y audio, cuadros, fps, tamaño, esperada, diferencia) y sale con código 1 si video y audio difieren en más de 1 cuadro o la duración en más de 2.
- Tarda más que el puente de PowerShell (~64 s para 60 s de reel desde un raw de 4,4 GB): lanzarlo en segundo plano.

## master_voz.py (S-030)

Biblioteca estándar + FFmpeg. mp4 (video copiado) o wav. Escribe `<salida>.json` (entrada, salida, objetivo, `cumple`); código 1 si no cumple (la salida queda para mirar). `atrim` a la duración de entrada: `loudnorm` corre el último paquete de AAC ~90 ms y descuadraba el video.
- `--lra_min`/`--lra`: tres ramas según el LRA de la entrada (sin compresor, compresor con el margen más chico que entra en el rango, o entrada ya bajo el piso); el `.json` dice `rama` y `margen_db` (S-032).
- La voz sube con ganancia fija y un limitador de picos rápido (`alimiter` a 192 kHz) delante, no con `loudnorm` (para subir mucho, `loudnorm` cae a modo dinámico y comprime: `ffmpeg -h filter=loudnorm`, "normalize linearly if possible"). El `.json` suma `ganancia_db` y `bajada_limitador_db` (S-034). Con el piloto: +14,3 dB, picos bajados hasta 7,5 dB.

## sfx_kit.py (S-031)

numpy + soundfile. WAV 48 kHz 24 bits mono con pico en −3 dBFS, sin corriente continua, con fundido de salida (salvo click y tics). Los tipos y sus formas salen de lo medido en el referente (A05). Los WAV no van a git: misma semilla, mismos bytes. Los efectos del referente no se usan (son de otro).
- Sonidos de archivo (S-039): `<carpeta>/fuentes.json` = {`<nombre del kit>`: {`archivo` (relativo a la carpeta), `max_s`?, `descripcion`, `fuente` {`titulo`, `autor`, `pagina`, `url`, `licencia`, ...}}}. FFmpeg decodifica a mono 48 kHz; se quita el silencio inicial (umbral −40 dB del pico), se resta la media, se corta en `max_s` con fundido, fundido final de 5 ms y pico a −3 dBFS. `kit.json` copia `fuente`. Los sintetizados no cambian (el generador se consume igual). Si falta el archivo: código 1 con la ruta y la `url` para bajarlo, sin escribir nada.
- Los originales bajados van en `<carpeta>/originales/` y no van a git (licencias que no permiten redistribuirlos sueltos); `fuentes.json` sí.
- Cualquier nombre (S-069): `fuentes.json` acepta nombres fuera de los 7, con la forma `^[a-z][a-z0-9_]*$`; cada uno es un sonido más del kit. Campos opcionales nuevos de cada entrada: `desde_s` (segundos que se saltan después de quitar el silencio inicial), `quitar_silencio` (por defecto `true`) y `nivel_db` (nivel por defecto del sonido respecto de la voz). `kit.json` trae de cada sonido, también de los 7, `mas_fuerte_en_s` (dónde está su ventana de 50 ms más fuerte) y `nivel_db` (−14 si no se dio). Medido el 2026-10-04: los kits de dos estilos se regeneran byte a byte iguales a los que había.
- `pico_en_golpe` (S-079): una entrada de `fuentes.json` puede traer `"pico_en_golpe": true` (el sonido sube hacia un momento: un riser); `kit.json` lo lleva en cada sonido (`false` si no lo dice o si es sintetizado). Los WAV no cambian.

## mezclar.py (S-035)

numpy + soundfile + FFmpeg; usa el medidor y el limitador de `master_voz.py`. `efectos.json`: {`efectos`: [{`tipo` (archivo del kit sin `.wav`), `t` (s del montaje), `nivel_db`?}]}. Ganancia de cada efecto = sonoridad de la voz + `audio.sfx.niveles_db[tipo]` − sonoridad del efecto (máximo de ventanas de 400 ms, ponderación K propia: `ebur128` no mide sonidos de menos de 400 ms). Cada efecto entra en su muestra exacta (`adelay`); el que pasa el final se corta con fundido; limitador solo si el pico pasa `audio.voz.tp_max`. Escribe `<salida>.json` (cada efecto con su ganancia; voz y mezcla con integrado, LRA y pico).
- Nivel de un efecto (S-069), por este orden: `nivel_db` del efecto en `efectos.json`; `audio.sfx.niveles_db[tipo]` del estilo; `nivel_db` del sonido en `<kit_carpeta>/kit.json`. Así un video puede usar un sonido que su estilo no nombra. El `.json` de salida dice de dónde salió cada uno (`nivel_de`: `efecto`, `estilo` o `catalogo`). Si ninguno lo da o falta el WAV: código 1.
- Música (S-071): `--musica <pista>` pide que el estilo traiga `audio.musica` = {`nivel_db` (de la música respecto de la voz mientras hay habla), `ducking_db` (cuánto sube en las pausas de la voz de 0,6 s o más; 0 por defecto), `entra_s`, `fundido_entrada_s`, `fundido_salida_s`}. La pista se pasa a estéreo 48 kHz; si es más corta que la voz se repite con un cruce de 50 ms, y si es más larga se corta. Con `--musica` y `audio.musica` en `null`: código 1. Sin `--musica` y con `audio.musica`: mezcla sin música y avisa. El `.json` de salida agrega `musica` (`archivo`, `duracion_pista_s`, `vueltas`, `ganancia_db`, `con_voz_lufs`, `en_pausas_lufs`, `entra_s`, `fundidos_s`), o `null`.
- Medido el 2026-10-04: un video real sin música da los mismos números que antes del cambio (22 efectos, misma ganancia cada uno). Con una voz real y una pista de prueba (`nivel_db` −20, `ducking_db` 6): la música quedó 20,0 dB bajo la voz y subió 6,0 dB en las pausas, sin saltos en las vueltas.
- Sonidos que suben hacia su golpe (S-079): un efecto cuyo sonido tiene `pico_en_golpe` en `kit.json` se pone para que su punto más fuerte (`mas_fuerte_en_s`) caiga en `t`: empieza en `t − mas_fuerte_en_s` (`inicio_s` en el `.json` de salida); si eso da menos de 0, se recorta por delante. Los demás empiezan en `t`. Más de dos efectos con su `t` dentro de 0,05 s: se mezcla igual y avisa (`AVISO: 3 efectos en el mismo instante (t = 12.00 s): pop, ding, click`; `apilados` en el `.json`).

## qa_final.py (S-036)

Biblioteca estándar + FFmpeg; usa `tecnico.py` y el medidor de `master_voz.py`. Escribe `<salida.json>` con un control por punto (`nombre`, `ok`, `medido`, `esperado`, `detalle`) y `ok` total; código 1 si algo falla (el JSON se escribe igual). Con `--plan` y `--cortes` (los dos): cada palabra de cada `FraseClave` tiene que decirse a ±0,15 s de su entrada (una palabra en pantalla que no se dice es error), y cada texto del plan tiene que estar en pantalla al menos palabras ÷ velocidad del hablante (palabras de `cortes.palabras` ÷ suma de sus duraciones): si se puede decir en voz alta en ese tiempo, se puede leer (v2 §40).

## qa_cara.py (S-046)

Python del entorno + FFmpeg + OpenCV (YuNet, el modelo de `rostro.py`) + `npx remotion`. Escribe `<salida>.solo-persona.json` (el plan con `"solo_persona": true`) y lo renderiza a `--escala` (0,25: 270 × 480) con la carpeta pública del candidato; lee los dos videos cada `--cada` s por tubería. Zona medida = los rasgos: de los ojos − 0,12 × alto de la cara a las comisuras + 0,06 × alto, y de ojos y comisuras ± 0,15 × ancho; `tapado` = fracción de esa zona que difiere en más de 40 (por canal) del render sin gráficos; falla si pasa `--umbral` (3 %). Un cuadro con más del 60 % cambiado es `pantalla_completa` y no cuenta, igual que uno `sin_cara`. `<salida.json>`: `ok`, `muestras` [{`t`, `cara`, `rasgos`, `tapado`, `ok`, `pantalla_completa`?}] y `tramos` [{`desde`, `hasta`, `max_tapado`, `capas`}]. Imprime una línea `TAPA LA CARA <desde>-<hasta> s (max N %): <capas>` por tramo, o `OK ...`; código 0 / 1 (2 si falla el render).
- Medido (2026-10-01, calibración): en el piloto aprobado marca píldoras chicas y el rótulo sobre la boca (2-4 s, 32,5-34 s, 48,5-51 s, 56-59 s, mirados en los cuadros: es cierto) y ya no el panel sobre la frente ni el Lienzo a pantalla completa; una frase clave subida a la boca da `TAPA LA CARA` en su ventana. ~2,5 min para 51 s de reel. El `t` de cada muestra queda ~0,23 s antes del cuadro que mide (el filtro `fps` de FFmpeg): no cambia el diagnóstico.
- `--cara-fija x,y,ancho,alto` es solo para los tests (salta el detector).

## armar_plan.py (S-037)

Biblioteca estándar. Ancla = {`palabra`, `desde_s`?} → la palabra dicha más temprana con ese texto normalizado cuyo `montaje_inicio` ≥ `desde_s` − 0,2, más el `adelanto` (−0,1 s por defecto, nunca menos que 0). Las palabras de una `FraseClave` escrita como texto se buscan en orden y entran exactas (sin adelanto). `fundido: true` → `{fin_s: duración}`. Si algo no cierra (ancla no encontrada, `hasta` ≤ `desde`, capa fuera del video, momentos que se pisan), código 1 con todos los errores y no escribe nada. Forma de `visual-moments.json` (no hace falta leer el código):
```
{ "video": <id>, "estilo": <slug del estilo de edición; solo va al título de EDIT_PLAN.md>, "formato": "reel", "video_archivo": "corte-voz.mp4", "audio_archivo": "mezcla.wav",
  "adelanto": -0.1, "solo_persona": true,
  "encuadre": { "origen_y": 1.0, "cortes": [ { "en": 0, "escala": 1.08 }, { "en": <ancla>, "escala": 1.25 } ] },
  "zoom": { "en": <ancla>, "hasta": <ancla>, "origen_y": 0.4 },      (opcional; uno solo)
  "luz": { "en": <ancla> },                                          (opcional; una sola)
  "fundido": true, "entrada_desenfoque": true,
  "momentos": [ { "n": 1, "desde": <ancla o segundos>, "hasta": <ancla o segundos>,
      "funcion": "HOOK", "texto_hablado": "...", "motivo": "...",
      "capas": [], "paneles": [ { "capas": [], "persona_ojos_y": 1125 } ],   (paneles: opcional)
      "efectos": [ { "tipo": "ping", "en": <ancla> } ],
      "grafico": { ... }                                              (opcional; _sistema/graficos/DECIDIR.md §7)
  } ] }
```
`<ancla>` = `{ "palabra": "dos", "desde_s": 13.0 }` (la palabra dicha y desde qué segundo del montaje buscarla) o un número de segundos. `hasta` de un momento es opcional: por defecto, el `desde` del siguiente (o el final). `tipo` de un efecto = un nombre de `sonidos/efectos/kit.json`. `capas` con componentes de Remotion solo en los videos anteriores al 2026-10-03.
Qué hace cada clave en el video (para no leer el código de `Montaje`):
- `encuadre.cortes`: desde `en`, la persona pasa a esa `escala` con corte seco (antes del primer corte, 1). `origen_y` (0 a 1) es el punto que queda fijo al escalar, como fracción del alto: con 1 queda fijo el borde de abajo y, al agrandar, la cara sube. Las escalas del estilo están en `animacion.jump_cut` de `style-system.json`.
- `zoom`: desde `en` la persona se agranda de 1 a `animacion.zoom_enfasis.escala_final` en `s` segundos y queda así; en `hasta` vuelve de golpe (por eso `hasta` se pone en un corte). Se multiplica con la escala del encuadre.
- `paneles`: durante el momento, y con corte seco al empezar y al terminar, la persona baja para dejar libre el panel (`formatos.<formato>.panel.y` del estilo; en un reel, de y 270 a y 960). `persona_ojos_y` es la altura de los ojos a pantalla completa con escala 1 (la de `video.md`, B03): la persona baja lo necesario para que esos ojos queden en el medio de `panel.cara_y` (en un reel, y 1125). Durante un panel el encuadre va en escala 1.
- `efectos[].tipo`: uno de los nombres de `sonidos/efectos/kit.json`; su volumen lo pone el estilo (`audio.sfx.niveles_db`) y, si el estilo no lo nombra, el `nivel_db` del catálogo.
- `adelanto`: cuánto antes de la palabra entra lo que está anclado a ella (−0,1 s).
- El orden de `palabras` en `cortes.json` no importa: un ancla busca por texto y por segundo.
- `"solo_persona": true` arriba en `visual-moments.json` pasa al plan (S-049): `Montaje` renderiza solo a la persona y los gráficos los pone B10b. Sin la clave o con `false`, el plan no la lleva y sale idéntico al de antes. La clave `grafico` de cada momento se ignora aquí (la lee `armar_graficos.py`).
- El resumen de `EDIT_PLAN.md` cuenta como cambios solo capas y paneles (falta sumar cortes de encuadre, renglones y pasos): la densidad se revisa a mano.

## armar_graficos.py (S-048)

Biblioteca estándar; importa el `Resolutor` de `armar_plan.py` (mismas anclas, mismo `adelanto`). Los momentos sin `grafico` se saltan. Por gráfico: `id` (por defecto `g` + número del momento), ventana (`desde`/`hasta` propios o los del momento), `golpes` con `t` relativo al inicio del gráfico y `selector` `#<id>-g<n>`, `palabras` de la ventana, `cara` y `rasgos` (unión de las muestras de `rostro-persona.json` con `desde` ≤ t < `hasta`; `rasgos` = la zona que mide `qa_cara.py`), `libre` (rectángulos de la zona segura arriba y abajo de los rasgos, con 40 px de margen y al menos 120 px de alto; sin cara, `todo`) y `panel` (si el momento tiene `paneles`: el rectángulo de `formatos.<formato>.panel`). Si algo no cierra (falta `idea`, `forma` o golpes; ancla no encontrada; gráfico de menos de 0,8 s; golpe fuera de su ventana; primer golpe más de 0,5 s después del inicio de la ventana; último golpe a menos de 1 s del fin; gráfico con panel cuya ventana no es la del momento; dos gráficos que se pisan; falta `base.css` o `vendor/gsap.min.js` en la carpeta del kit, que es el quinto argumento), código 1 con todos los problemas y no escribe nada.
- Un golpe puede llevar `pictograma` (un nombre del catálogo `_sistema/hyperframes/iconos/CATALOGO.txt`, una lista o `""`): los nombres tienen que existir. Cuántos golpes tienen que llevar uno lo pide el estilo de gráficos, no la herramienta: la línea `pictogramas_min: 0.5` del encabezado de su `estilo.md` (sin esa línea, ninguno; S-066); no vale para las formas `frase`, `cta` y `pregunta`. Un gráfico tiene como máximo 4 golpes en una franja o en un panel y 5 a pantalla completa (S-061).
- Cada golpe lleva `texto` (lo que se lee en pantalla en ese golpe, o `""`). Si alguna palabra de 4 letras o más de ese texto se dice dentro de la ventana y el golpe cae más de 0,6 s antes: problema (entra antes de nombrarse). Último golpe: a 1,5 s o más del fin. Ortografía: una palabra del `texto` que se dice en el video se escribe con las tildes con que se dice (S-064).
- `--revisar <visual-moments.json> <cortes.json> <style-system.json> [--estilo <carpeta del estilo de gráficos>]` (B06): las mismas validaciones del plan, sin cara ni kit y sin escribir nada; imprime por gráfico un renglón por golpe (segundo, palabra del ancla, texto, qué aparece) y `OK <n> gráficos` o `FALLA <n> problemas`.
- En `paquetes.json`: `texto` en cada golpe; `panel_fondo` en los gráficos con panel (x 0 al ancho, y 0 al fin del panel: lo que cubre el fondo); `check_at` arriba (los segundos para `hyperframes check --at`: cada golpe + 0,45 s y el fin − 0,45 s de cada gráfico). El esqueleto de un gráfico con panel o de zona `pantalla` trae su elemento `<id>-fondo` ya medido, con `--fondo-panel` o `--fondo-pantalla` si el kit las declara; y, por cada golpe, un contenedor `<id>-g<n>` del tamaño del lienzo con sus pictogramas (al `--dibujo-min` del kit) y su texto adentro, una entrada de base en su segundo y la salida (S-063): pasa `lint` y los controles de `motion` de `check` tal como sale. Copia `_sistema/hyperframes/iconos/iconos.svg` a `iconos/` del proyecto.
- `index.html`, `paquetes.json`, `index.motion.json` y `estilo/` se regeneran en cada corrida. También `iconos/`. `compositions/<id>.html` se crea como esqueleto solo si no existe; si existe y cambió la ventana, cambia solo su `data-duration` y avisa. Los archivos de gráficos que ya no están en el plan se listan como aviso y no se tocan.
- Esqueleto con movimiento (S-077): cada golpe trae de base su contenedor apareciendo en 2 cuadros (`duration: 0.066`) y, si lleva pictogramas o texto, lo de adentro subiendo con un resorte (`Resortes.hacia("medio", { y: 0 })`); la salida de base baja los golpes (`y: 80`, `power2.in`) y los apaga recién al final. `_sistema/hyperframes/movimiento/resortes.js` se copia a `estilo/vendor/resortes.js` del proyecto en cada corrida (si falta la fuente: `AVISO sin resortes`), e `index.html` y cada esqueleto la cargan después de GSAP. `index.motion.json` pide cada golpe visible a 0,25 s de su `t` (antes 0,4).
- 346 líneas (el contrato fijaba dos plantillas HTML literales): excepción aceptada al límite de 200.

## qa_graficos.py (S-050)

Python del entorno + numpy + FFmpeg (lee la capa con transparencia por tubería, con `-c:v libvpx-vp9` delante de `-i`; mide a media escala e informa en px del lienzo). Por gráfico, en `t_lleno` (el menor entre `hasta_s − 0,45` y el último golpe + 0,6 s): `visible` (algo dibujado), `fondo` (zona `pantalla`: 98 % del lienzo opaco), `fondo_panel` (con panel: 95 % del panel opaco en cada cuadro medido de la ventana, desde `desde_s + 0,05` hasta `hasta_s − 0,1`, uno cada `--cada` s: el fondo del panel no entra ni sale), `zona_segura` (la caja del contenido adentro, con 12 px de tolerancia) y `tamano` (la caja del contenido mide al menos 70 % × 75 % de la zona segura en `pantalla` (S-065; antes 50 % de alto), 70 % × 55 % del panel, o 50 % × 50 % de cada franja libre que usa); y `cara` (zona `banda`): cada `--cada` s de la ventana, lo dibujado sobre `rasgos` no pasa del 3 %. "Contenido" = en un gráfico con fondo, los bordes (donde la imagen cambia de golpe): así se mide igual sobre un fondo liso, degradado o con resplandor (S-067; antes, lo que difería del color de las esquinas). Imprime una línea por control que falla, con lo medido y qué hacer, o `OK <n> gráficos`; código 0, 1 (algo falla) o 2 (la capa no se puede leer). Escribe `<salida.json>` con todos los controles.
- Medido (2026-10-03, calibración con la primera capa del piloto rehecho): 14,5 s para 8 gráficos; marcó un gráfico que se salía 34 px de la zona segura y uno a pantalla completa que usaba el 64 % del ancho; los otros seis pasaron. El `fondo` se mide solo en `t_lleno`: un fondo que falta solo durante la entrada no lo ve (lo ve `_sistema\herramientas\qa_cara.py` en B11 si tapa la cara).
- 220 líneas de código: excepción aceptada al límite de 200.

## revisar_kit.py (S-051, S-052, S-060)

Biblioteca estándar. Lee todos los `estilo/*.css` del proyecto (lo que existe: cada `--variable:` declarada y cada clase `.k-...`) y revisa `index.html` y `compositions/*.html`, sin contar los comentarios. Sus controles, una línea por archivo y nombre:
- `variable`: `var(--x)` que no está en el kit ni se declara en el mismo archivo (en `<style>`, en un `style="..."`, con GSAP o con `setProperty`). Dice el nombre más parecido: `g04.html: var(--fuente-titulo) no existe en el kit (¿--fuente-titulos?)`.
- `clase`: clase `k-...` que no está en el kit.
- `color`: color escrito a mano (`#RGB`, `#RRGGBB`, con o sin alfa; `rgb(`, `rgba(`, `hsl(`, `hsla(`; y `white`, `black`, `red`... como valor de `fill`, `stroke`, `color`, `background`...). Dice cuántas veces y qué variable del kit vale lo mismo: `g08.html: color escrito a mano #000000 (20 veces): usar var(--color-tinta) o var(--color-borde)`; o `no es un color del kit`. No cuentan `none`, `transparent`, `currentColor` ni los `#` de selectores y entidades.
- `icono`: `<use href="iconos/iconos.svg#i-<nombre>"/>` con un nombre que no está en `iconos/iconos.svg` del proyecto; dice los parecidos.
- `prohibido` (S-078): lo que el render no puede reproducir porque pinta cada cuadro por separado: `transition` y `animation` como propiedad de CSS, `@keyframes`, `setTimeout(`, `setInterval(`, `requestAnimationFrame(`, `Math.random(`, `Date.now(`, `new Date(`, `repeat: -1`, `will-change`, `translate3d(`, `translateZ(`. Dice qué usar en su lugar: `g04.html: transition no se permite (1 vez): animar con la línea de tiempo de GSAP`. La palabra en un comentario o en un texto visible no cuenta.
- `marca`: `data-layout-allow-overflow` o `data-layout-allow-occlusion` en un gráfico (tapan un texto desbordado en vez de arreglarlo). `data-layout-allow-overlap` sí se permite.
- `dibujo` (solo si el proyecto tiene `paquetes.json`): cada pictograma que el plan pide en un golpe está en el gráfico, con `width` y `height`, y al menos un uso mide el `--dibujo-min` del kit o más (S-062).
- `disposicion` y `pagina` (con `--check <salida de hyperframes check --json>`, aunque traiga líneas de `fondo.ps1` alrededor): cada hallazgo de `layout` y de `runtime`, de cualquier severidad, con su archivo, el texto o el elemento, el segundo y el `fixHint`.
- Termina con `OK <n> archivos: usan <v> variables y <c> clases del kit, <p> pictogramas` (código 0) o `FALLA <n> problemas en <m> archivos` (código 1). Código 2 si la carpeta no es un proyecto (falta `estilo/base.css` o no hay `compositions/*.html`). `--salida` escribe `{"proyecto", "ok", "archivos", "problemas": [{"archivo", "tipo", "nombre", "sugerencia", "veces"}]}`.
- Medido (2026-10-03): al instante. Los gráficos de la tercera corrida del piloto: 21 problemas de color en 6 archivos; los ejemplos de `stickers-pastel` y las demos de `_sistema/hyperframes/tecnicas`, ya pasados a variables: `OK`.

## movimiento.py (S-073, S-074)

numpy + Pillow + FFmpeg. Lee el video por tubería, de a un cuadro, a tamaño de medición (lado corto en 180 px); un VP9 (la capa de gráficos) lo decodifica con `-c:v libvpx-vp9` delante de `-i` para no perder la transparencia. Las imágenes las saca en una segunda pasada que pide solo esos cuadros.
- Energía de un cuadro: cuánto cambió respecto del anterior (media del cambio de luminancia, pesada por el alfa, más media del cambio de alfa). `umbral`: el mayor entre 0,02 y 2,5 veces la mediana (una capa transparente da mediana 0; un video de una persona, no). Evento: cuadros seguidos sobre el umbral (los separados por menos de 3 cuadros son uno).
- Siempre escribe, en la carpeta de salida: `metricas.json` (`fps`, `duracion_s`, `cuadros`, `con_alfa`, `umbral`, `eventos` [{`t`, `dura_ms`, `energia`}], `quieto_max`, `hueco_max`, `rapidos`, `tiras`, `hoja`), `tira_rapido_<n>.jpg` (12 cuadros seguidos desde 3 antes de cada uno de los `--rapidos` momentos de más movimiento; un corte seco de un cuadro cuenta poco, para que gane un movimiento de varios) y `hoja.jpg` (un cuadro cada medio segundo, o más separados si el video es largo: `--hoja-max` miniaturas). La transparencia se ve sobre gris.
- Con `--paquetes <paquetes.json>` (los gráficos de un video), por golpe (T = `desde_s` + `t`): `cambio` (¿cambió algo en pantalla?), `lee_ms` (cuándo se ve lo primero del golpe: el primer cuadro después de T en que lo que cambió contra el cuadro de antes de T ocupa el 0,3 % del cuadro, o la mitad de lo que llega a cambiar si es menos; S-083), `inicio_ms` y `pico_ms` (cuándo el movimiento llega al 10 % y al 50 % de su máximo: `pico_ms` dice cuándo entra lo más fuerte y no da hallazgos), `dura_ms`, `entrada` (`corte`: 2 cuadros o menos; `fundido`: 0,15 s o más de cuadros seguidos en que el 60 % de los píxeles que cambian está a medio camino entre el antes y el después; si no, `movimiento`) y `tira` (`<id>-g<n>.jpg`: 12 cuadros seguidos desde 2 antes de T). Por gráfico: `quieto_max_s` (su tramo más largo sin cambiar), `quieto_desde_s` (en qué segundo del video empieza) y `salida` {`tipo`, `dura_ms`}.
- Hallazgos (`hallazgos` en `metricas.json` y una línea cada uno, con el gráfico, el golpe, el segundo y qué hacer): `sin_cambio` (el golpe no cambia nada), `tarde` (`lee_ms` mayor que 150) y `fundido` (una entrada o una salida solo con opacidad), graves; `quieto` (un gráfico más de 2 s sin que cambie nada a la vista), no grave. Quieto (S-084) es que ningún cuadro se aparte del último que cambió en 0,1 % del cuadro o más: un empuje lento y continuo (el reposo de un estilo) no es quieto, aunque de un cuadro al siguiente casi no cambie; `quieto_max` del video se mide igual. Código 1 si hay alguno grave, 0 si no, 2 si el video o `paquetes.json` no se pueden leer.
- `--telefono <candidato.mp4>` (con `--paquetes`): `telefono.jpg`, el cuadro de cada golpe + 0,5 s de ESE video a 360 px de ancho, 6 por fila.
- Medido el 2026-10-04 sobre una capa real (60 s, 8 gráficos, 22 golpes): 35 s con todo; 20 golpes se leen entre 9 y 101 ms; marcó `tarde` en los dos que se veían tarde (245 y 516 ms con la medida de entonces; 211 y 416 ms con la de S-083) y que ningún control anterior marcaba, ningún `fundido` y tres gráficos quietos más de 2 s. El fondo de un panel entra y sale en un cuadro (`corte`): está bien. Un proyecto recién armado por `armar_graficos.py` (los esqueletos, sin tocar): ningún hallazgo grave.
- Medido el 2026-10-04 en la primera corrida de B10c: con la medida anterior (`lee_ms` = llegada del movimiento más fuerte) un golpe cuyo rótulo aparecía a los 50 ms y cuyo dibujo entraba después salía `tarde` con 283 ms, y encadenar lo chico antes que lo grande empeoraba el número. Con S-083, esa entrada en dos tiempos se lee a tiempo y los dos golpes que de verdad llegan tarde siguen marcados; sobre la capa corregida de esa corrida: `OK 8 gráficos, 22 golpes`. Límite: si lo que entró en el golpe anterior todavía se mueve después de T, cuenta como cambio de este golpe.
- Medido el 2026-10-04 (S-084): con la medida anterior (energía de cada cuadro contra el anterior, bajo un umbral que sale de la mediana del video) el reposo de un estilo, un grupo que crece de 1,00 a 1,03, salía quieto (3,5 s en el catálogo de `stickers-pastel`, 3,3 s en el de `producto-celeste`) y un agente lo cambió por un pulso para pasar el control. Con la medida nueva esos catálogos dan 0,6 s; sobre la capa de un video con tres tramos quietos de verdad siguen marcados los tres (2,7, 2,3 y 2,2 s).

## critica.py (S-075, S-085)

Biblioteca estándar. No pone notas ni escribe nada. Lee `critica.json` (lo escribe quien corrige, en B10c), el `lector.json` de la carpeta `revisado` de cada vuelta (lo escribe el lector: A-034) y el `metricas.json` de esa carpeta. La forma de los dos archivos y la tabla de las veinte fallas con su tope están en `_sistema/graficos/CRITICA.md`: es la fuente.
- La nota que vale de cada criterio en cada vuelta: la del lector, bajada al tope de cada falla que marcó como vista, al tope de cada tipo de hallazgo de `metricas.json` (`fundido`: `movimiento` 6; `tarde` y `sin_cambio`: `sincronia` 6; `quieto`: `ritmo` 7) y, si un problema de la vuelta anterior `sigue`, a la nota que su criterio valió en esa vuelta. Una nota por encima de un tope no es un error: la baja y lo dice (`  idea: 9 → 6 (falla 8)`).
- Errores de forma (código 2, una línea cada uno, con la vuelta y el archivo: `critica.json` o `r<N>/lector.json`): vueltas mal numeradas; carpeta `revisado` sin `metricas.json` o sin `lector.json`; `quien` que no es `aparte` ni `mismo`; en `fallas`, una clave que falta o sobra (son `"1"` a `"20"`), un `se_ve` que no es `true` o `false`, una falla vista sin `donde`; en `notas`, un criterio que falta o sobra, nota que no es un entero de 1 a 10, evidencia de menos de 20 caracteres o que no nombra un gráfico, un segundo o un archivo; más de 3 problemas, uno sin `grafico`, `que`, `causa` o `criterio`, o ninguno habiendo una nota que vale menos de 8 o una falla vista; desde la vuelta 2, `anteriores` (del lector) o `arreglos` (de quien corrige) que no cubren uno por uno los problemas de la vuelta anterior, o un `donde` que no existe; notas o problemas escritos dentro de `critica.json` (la forma anterior).
- Consola: una línea por vuelta con las ocho notas que valen y, debajo, una por cada nota bajada; `AVISO: la vuelta <n> la juzgó el mismo que corrige` si `quien` es `mismo`; y el veredicto con la última vuelta: `SIGUE` (código 0: `--min` vueltas o más y las ocho en 8 o más), `TOPE` (código 0: `--max` vueltas y alguna bajo 8; dice cuáles) u `OTRA VUELTA` (código 1, con el motivo: `van 1 de 3 vueltas; bajo 8: idea 6`).

## capa_final.py (S-082) y desenfoque.py (S-081)

numpy + FFmpeg + el motor de `_sistema/hyperframes`. El desenfoque de movimiento sale de promediar subcuadros: la capa se renderiza a `fps × subcuadros` (240 con los valores por defecto) y cada cuadro final es el promedio de los primeros `usados` = `subcuadros × obturador / 360` de su grupo (4 de 8 con obturador de 180°), con el color multiplicado por el alfa (un borde que se mueve conserva su color). Lo que está quieto queda igual de nítido.
- Por qué gráfico por gráfico: con transparencia el motor guarda cada cuadro en disco, y un reel de 60 s a 240 cuadros por segundo pide 119 GB de espacio temporal (medido el 2026-10-04: el render se corta antes de empezar). Un gráfico solo sí entra (el de 8 s, 1.914 cuadros).
- `capa_final.py`: por cada gráfico de `paquetes.json` arma un proyecto chico en una carpeta temporal (copia de `estilo/`, `iconos/`, `assets/`, su composición y un `index.html` con ese gráfico solo, empezando en la fracción de cuadro que le toca), lo renderiza, promedia y lo escribe desde su `cuadro_inicio`; entre gráficos, cuadros transparentes. El principio y el final de un gráfico son cortes: el desenfoque no los cruza (un fondo de panel no aparece ni se va a medias). `<salida>.json`: `fps`, `subcuadros`, `usados`, `obturador`, `cuadros`, `graficos` [{`id`, `cuadro_inicio`, `cuadros`, `render_s`}], `total_s`. Código 1 si el render de un gráfico falla (con las últimas líneas del motor); 2 si falta `index.html` o `paquetes.json` o dos gráficos se pisan. No deja una capa a medias. Con `--subcuadros 1` da la misma capa que el render entero, sin desenfoque.
- `desenfoque.py`: lo mismo para una capa ya renderizada entera a un múltiplo exacto de `--fps` (si no es un múltiplo: código 2). `<salida>.json`: `fps_entrada`, `fps`, `subcuadros`, `usados`, `obturador`, `cuadros`.
- Largo: siempre en segundo plano con `fondo.ps1`. Medido el 2026-10-04 sobre un video de 60 s con 8 gráficos (`videos/pbravo-cambio-paradigma-reel-7`): 25 min 12 s (18 min 30 s de render a 240 cuadros por segundo; el resto, leer, promediar y escribir); con `--subcuadros 1`, la misma capa que el render entero (diferencia media 0,06 de 255). Imprime una línea por gráfico terminado.

## fondo.ps1 (S-045)

Para todo comando que pueda pasar del tiempo máximo de una llamada a la consola (cada agente tiene el suyo: entre ~1 y 10 min). Lo lanza desprendido de la consola (sigue aunque la llamada termine), con toda su salida (stdout y stderr) a un log, y vuelve enseguida. Se llama desde la carpeta donde tiene que correr el comando (la raíz del ICM, salvo que la etapa diga otra):

```
pwsh -NoProfile -File _sistema\herramientas\fondo.ps1 -Log <ruta.log> -Comando '<el comando de la etapa, tal cual>'
pwsh -NoProfile -File _sistema\herramientas\fondo.ps1 -Log <ruta.log> -Esperar 100
```

- `-Comando` entre comillas simples; las comillas dobles de adentro (rutas con espacios) quedan como están; una comilla simple de adentro se escribe doble (`''`); si el programa va entre comillas, el comando empieza con `&`. Dentro de `-Comando` no sirven las variables de la consola (`$Y`, `$R`, `$raw`): el proceso desprendido no las conoce, van las rutas escritas. Varios comandos seguidos: separados con `;` (el `FIN` trae el código del último).
- Lanzar imprime `EN MARCHA pid <pid> log <ruta>`. El log empieza con `INICIO <fecha> <comando>` (lanzar lo reescribe: un `FIN` viejo no se confunde) y termina con `FIN <código> <segundos> s`.
- `-Esperar <s>` mira el log hasta `<s>` segundos, imprime sus últimas 5 líneas y sale con 0 (`FIN 0`), 1 (terminó con error: leer el log), 2 (`SIGUE`: volver a llamar) o 3 (`NO HAY LOG`: no se lanzó). El número de `-Esperar` tiene que caber en el tiempo máximo de una llamada de la consola del agente: 100 si ese máximo es de 2 min o más; 50 si es de ~1 min.
- La salida de Python, FFmpeg y Node queda en UTF-8 en el log (tildes y ñ bien).
- No abre ninguna ventana (S-068): el proceso se lanza oculto, y los programas que llama tampoco abren una. Medido el 2026-10-04 con un comando que llama a Python y a FFmpeg: 0 ventanas nuevas.

## eventos.py (S-003, S-004)

Biblioteca estándar + Pillow + FFmpeg; corre con el Python del entorno. Tests: `_sistema\herramientas\.venv\Scripts\python.exe -m unittest discover -s _sistema/herramientas/tests` (18 en total con tecnico.py).
- Puntaje de cambio por cuadro con el filtro `scdet` de FFmpeg (a 320 px de ancho) → `<carpeta>/puntajes.csv`. Evento = cuadros con puntaje ≥ umbral (4,0), agrupados si están a ≤ 0,25 s: `clase` "corte" (1 cuadro) o "animacion" (varios). Tramo quieto = puntaje < 0,01 durante ≥ 0,5 s (gráfico fijo o imagen congelada).
- Con `--transcript` (WhisperX) agrega por evento `palabra_antes`, `palabra_despues` y `delta_palabra_ms`.
- Hojas `<carpeta>/hojas/eventos_NN.png`: 24 eventos por hoja, 3 pares antes|después por fila, etiqueta `#n t p=pico "palabra"`. Cuadros en `<carpeta>/cuadros/`.
- `<carpeta>/eventos.json`: `eventos`, `quietos`, `resumen` {`n_eventos`, `n_cortes`, `n_animaciones`, `eventos_por_minuto`, `mediana_entre_eventos_s`, `n_quietos`, `s_quietos`}, `hojas`.
- Nunca imprime datos por cuadro; al terminar: `OK <n> eventos, <m> tramos quietos -> <eventos.json>`.

## suaves.py (S-005)

Lee `puntajes.csv` y `eventos.json` de eventos.py (no los toca). Picos aislados: 1,5 ≤ puntaje < umbral, con los 2 vecinos de cada lado < 35 % del pico, a más de 0,5 s de un evento. Graduales: ventanas de 0,5 s con suma ≥ 6 y ningún cuadro ≥ umbral, a más de 0,6 s de eventos y picos, sin solaparse. Escribe `suaves.json` y `hojas/suaves_NN.png` (mismo formato que las de eventos).

## musica.py (S-070)

numpy + soundfile. Entran las dos pistas que deja Demucs del mismo audio (el resto y la voz). Por ventanas de 1 s con salto de medio: el nivel del resto contra el de la voz (`voz_ref_dbfs` = percentil 75 del nivel de la voz), `tonal` (1 − planitud del espectro, medida por bandas de una octava entre 150 y 4000 Hz y pesada por la energía de cada banda) y `pulso` (autocorrelación de la envolvente de ataques, para 60 a 180 pulsos por minuto). Hay música en una ventana si el resto tiene nivel (más de `voz_ref_dbfs − 26` y más que la voz de esa ventana − 22 dB) y además tono (`tonal` ≥ 0,45) o pulso (`pulso` ≥ 0,5). Las ventanas seguidas (se unen huecos de hasta 1 s) que duran 5 s o más forman un tramo. Escribe `<salida.json>`: `voz_ref_dbfs`, `tramos` [{`desde_s`, `hasta_s`, `nivel_dbfs`, `bajo_la_voz_db`, `tonal`, `pulso`}], `cobertura`, `hay_musica` (los tramos cubren el 25 % o más), `tempo_bpm`, `bajo_la_voz` {`con_voz_dbfs`, `en_pausas_dbfs`, `ducking_db`} o `null`, y `constantes`. Código 1 si falta una pista o duran distinto.
- El nivel se mide contra la voz porque lo que queda de la voz en la pista del resto también es tonal: en la parte sin música de una referencia el resto es tonal (0,67) pero queda 31 dB bajo la voz.
- Medido el 2026-10-04 sobre las tres referencias, 5 s las tres: `alex-hormozi-21flGkcZO3A` (sin música), ningún tramo; `ali-abdaal-gtRqbbiWU30` (música solo en el gancho y en el cierre), tramos 0-6 s y 625-633,5 s, cobertura 2 %; `jack-roberts-wSZOGKzo3qE` (música de punta a punta, con efectos encima), un tramo de 0,5 a 29,5 s, 11,2 dB bajo la voz.
- Un tramo se mide con ±0,5 s (por las ventanas).

## voz.py (S-007)

Sonoridad (ebur128, vía tecnico.py) de voz y resto; `fondo` = RMS del resto en pausas de más de 0,6 s y con voz, y la voz sobre el fondo en dB; `habla` (palabras/s, % del tiempo hablando); `pausas` entre palabras; `tono` (parselmouth: mediana Hz, rango p10-p90 en semitonos, movimiento en st/s). ~7 s para 10 min.

## sfx.py (S-006)

Ventanas de 50 ms; energía total y por banda (`sub` 20-150 Hz, `medio` 150-3000, `agudo` 3000-16000); candidato = máximo local más de `umbral` dB sobre la mediana del archivo, separados 0,3 s; `inicio_s` = comienzo de la subida; `dur_s` hasta que baja a 10 dB sobre la mediana. Con `--eventos` agrega el cambio de imagen más cercano (≤ 1 s) y su delta. Hojas de espectrogramas `hojas/sfx_NN.png` (24 por hoja, 1,5 s cada una, línea en el inicio; colores normalizados por celda).

## narrativa.py (S-008, S-009)

Cambios de imagen = eventos + suaves que no sean SIN_EDICION, MOV_3D ni DESCARTE_VOZ. Efectos = sonidos clasificados como GOLPE_GRAVE, DROP_BOOM, PING, CLICK, TICS_CONTADOR, WHOOSH, RISER o CIERRE. Por sección y global: `duracion_s`, `palabras`, `palabras_por_s`, `oraciones`, `cambios`, `cambios_por_min`, `s_por_cambio`, `palabras_por_plano`, `cambios_por_oracion`, `efectos`, `efectos_por_min`; global además `cambios_entre_oraciones_pct` y `cambios_en_enfasis_pct` (palabra enfatizada = nivel ≥ percentil 80, ventana −0,2/+0,4 s). `criterios` guarda estas reglas.

## Remotion (S-010, S-017)

- Proyecto en `_sistema/remotion/` (`src/Root.tsx` registra las composiciones; `src/estilo.ts` tipa los tokens de `style-system.json` y carga las fuentes del estilo con `usarFuentes(estilo)`). Los colores, tamaños y tiempos NUNCA van en el código: llegan en los props (`estilo` = contenido de `estilos/edicion/<slug>/style-system.json`).
- Componentes (frase clave, contador, gráficos, paneles, transiciones): qué hace cada uno y qué recibe en `_sistema/remotion/COMPONENTES.md`.
- Instalar: `cd _sistema/remotion; npm ci`. Tests: `_sistema\herramientas\.venv\Scripts\python.exe -m unittest discover -s _sistema/remotion/tests`.
- Fuentes (S-017): son archivos del estilo (`marcas/<dueño>/fuentes/`, nombrados en `tipografias.<rol>.archivo`). Todo still o render se corre desde `_sistema/remotion` con `--public-dir` apuntando a la carpeta `marca/` del estilo (para un video, a su carpeta de render, que trae copia de esa carpeta y el `corte.mp4`). Si un archivo de fuente falta, el render FALLA nombrándolo. Los componentes que miden texto esperan un render más después de cargar las fuentes (si miden con la fuente de reserva, los anchos salen mal).
- `props/sincronizar.py <slug>` copia `style-system.json` en la clave `estilo` de cada `props/*.json` (correrlo cada vez que cambia el estilo).
- Necesita red solo para `npm` y, la primera vez, para bajar el navegador de Remotion (Chrome Headless Shell, 270 MB, en `node_modules/.remotion/`). El render ya no usa la red.

## Instalar desde cero

```powershell
uv venv _sistema\herramientas\.venv --python 3.13
uv pip install --python _sistema\herramientas\.venv\Scripts\python.exe yt-dlp
uv pip install --python _sistema\herramientas\.venv\Scripts\python.exe "whisperx==3.8.6" scenedetect opencv-python praat-parselmouth soundfile
uv pip install --python _sistema\herramientas\.venv\Scripts\python.exe demucs
```
La segunda línea tarda ~2 min (baja torch): lanzarla en segundo plano.

Modelo de caras (OpenCV 5 ya no trae los clasificadores Haar; YuNet sí funciona con `cv2.FaceDetectorYN`). Es la versión 2026may, de entrada de tamaño libre, la que pide OpenCV 5; la de 2023mar es de tamaño fijo. Detecta caras de ~10 a ~300 px: achicar el cuadro antes.

```powershell
$m = '_sistema\herramientas\modelos'; New-Item -ItemType Directory -Force $m | Out-Null
Invoke-WebRequest 'https://media.githubusercontent.com/media/opencv/opencv_zoo/main/models/face_detection_yunet/face_detection_yunet_2026may.onnx' -OutFile "$m\face_detection_yunet_2026may.onnx" -UseBasicParsing
```
Tiene que pesar 229.738 bytes (si pesa 131, se bajó el puntero de Git LFS: usar la URL de media.githubusercontent.com, no la de raw.githubusercontent.com). Licencia: `modelos/LICENSE-yunet.txt`.

Python 3.13 y no 3.14: WhisperX 3.8.6 no soporta 3.14 (medido en icm-remedios-caseros).

## Medido

- 2026-09-30: `uv venv` tomó el Python 3.13.8 ya instalado (`C:\Users\pablo\AppData\Local\Programs\Python\Python313`); yt-dlp instalado en ~3 s.
- 2026-09-30: yt-dlp necesita `--js-runtimes node` para YouTube (detalle en `etapas/A01_ingesta-referencia/CONTEXT.md`).
- 2026-09-30 (S-002): `ffprobe -show_entries packet=pts_time` no devuelve los tiempos en orden de presentación; `tecnico.py` los ordena.
- 2026-09-30: WhisperX y compañía instalados con uv en ~2 min (torch 2.8.0+cpu). `scenedetect[opencv]` ya no existe como extra en 0.7.1: OpenCV se instala aparte (`opencv-python`).
- 2026-09-30 (S-004): FFmpeg no da cuadro si se le pide un instante después del último cuadro de la pista de video, aunque el contenedor dure más (la pista de audio puede ser más larga). `eventos.py` limita al último instante medido.
- 2026-09-30: Demucs 4.1.0 se instaló sin cambiar torch (3 paquetes). `htdemucs` con 2 pistas (voz / resto) sobre 10:26 de audio estéreo 44,1 kHz: 276 s en CPU, incluye bajar el modelo la primera vez.
- 2026-09-30 (S-010): render de prueba de 60 cuadros 1080 × 1920 + 3 cuadros sueltos: 28,8 s en total; la primera vez +30 s por bajar el navegador de Remotion.
- 2026-09-30 (S-011): la suite de Remotion (11 tests con renders) tarda ~86 s: se corre en segundo plano.
- 2026-09-30 (S-019): `inventario.py` sobre la carpeta del piloto (2 videos de 29 y 28 min, 21 imágenes, 4 documentos): ~35 s, casi todo la sonoridad de los dos videos.
- 2026-09-30 (S-020): `segmentos.py` sobre 2.970 palabras (29 min de raw): 0,2 s.
- 2026-09-30 (S-021): `ubicar.py` con 2.970 palabras y 12 líneas: 0,5 s.
- 2026-09-30 (S-024): `rostro.py` sobre 114 s del raw del piloto (4,4 GB, 1080 × 1920) cada 0,5 s: 228 muestras en 9,6 s.
- 2026-09-30 (S-025): `unidades.py` sobre 114 s de tramo: 21 oraciones, al instante.
- 2026-09-30 (S-027/S-028): con el raw del piloto, `cortes.py` (8 tramos) al instante y `montar.py` de 60 s de reel en 64 s.
- 2026-09-30 (S-030): `master_voz.py` sobre 59,5 s de corte: 4,4 s.
- 2026-10-01 (S-035): `mezclar.py` con 59,5 s de voz y 6 efectos: al instante; mezcla −16,7 LUFS / −2,6 dBTP.
- 2026-10-01 (S-045, prueba de punta a punta): `_sistema\herramientas\fondo.ps1` corrió WhisperX del raw entero (548 s), `montar.py` (64 s), la transcripción del corte (33 s) y el render de Montaje (149 s, con `Set-Location _sistema\remotion; npx ...` dentro de `-Comando`); un agente lo usó solo leyendo esta sección (lanzar + `-Esperar 100`, 72 s en total). Con `Invoke-Expression` el stderr de los programas se perdía; arreglado después.
