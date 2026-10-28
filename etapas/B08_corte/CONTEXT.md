# B08_corte — el video base del montaje y su QA narrativo

Un solo trabajo: armar `corte.mp4` con los segmentos de `cortes.json` (orientación aplicada, 30 fps constantes, audio sin clics) y comprobar que se dice exactamente el script bloqueado (v2 §16-17; A-017).

## Entradas

- El raw (de `video.md`), `videos/<id>/montaje/cortes.json` (B06), `videos/<id>/script-lock.json` (B05).

## Proceso

Desde la raíz del ICM. Los pasos 1 y 2 pueden pasar del tiempo máximo de una llamada: en segundo plano con `_sistema\herramientas\fondo.ps1` (`_sistema/herramientas/CONTEXT.md`; logs `videos\<id>\montaje\montar.log` y `videos\<id>\montaje\qa-narrativo.log`). ~64 s por minuto de reel con un raw de 4,4 GB.

1. `_sistema\herramientas\.venv\Scripts\python.exe _sistema\herramientas\montar.py "<raw>" videos\<id>\montaje\cortes.json videos\<id>\montaje\corte.mp4`. Sale con código 1 si video y audio no calzan (mirar `corte.mp4.json`).
   Con material apaisado (B03 dejó `analisis\encuadres.json`), el corte se monta con otro nombre y después se pasa a vertical toma por toma (A-037): `_sistema\herramientas\montar.py` con salida `videos\<id>\montaje\corte-apaisado.mp4` y, en segundo plano con `_sistema\herramientas\fondo.ps1` (log `videos\<id>\montaje\reencuadre.log`), `_sistema\herramientas\.venv\Scripts\python.exe _sistema\herramientas\reencuadre.py videos\<id>\montaje\corte-apaisado.mp4 videos\<id>\montaje\cortes.json videos\<id>\analisis\encuadres.json videos\<id>\montaje\corte.mp4`. Sale `corte.mp4` de 1080 × 1920 con el audio del corte; si avisa que la persona se sale de su ventana en alguna toma, se anota en `ejecucion.md` y va al "Decidí yo" de B11. Lo que sigue usa `corte.mp4` igual que con material vertical.
   Color (A-041), si `style-system.json` del estilo de edición tiene `color`: con `corte.mp4` ya armado (y ya vertical), `_sistema\herramientas\.venv\Scripts\python.exe _sistema\herramientas\color.py --igualar videos\<id>\montaje\corte.mp4 estilos\edicion\<edicion>\style-system.json videos\<id>\montaje\color-filtro.json --fuerza <color.fuerza>` (~30 s) y `_sistema\herramientas\.venv\Scripts\python.exe _sistema\herramientas\color.py --aplicar videos\<id>\montaje\corte.mp4 videos\<id>\montaje\color-filtro.json videos\<id>\montaje\corte-color.mp4`; después `Move-Item -Force videos\<id>\montaje\corte.mp4 videos\<id>\montaje\corte-sin-color.mp4` y `Move-Item -Force videos\<id>\montaje\corte-color.mp4 videos\<id>\montaje\corte.mp4`. Las etapas siguientes usan `corte.mp4` como siempre. `en_limite` no vacío se anota en `ejecucion.md` (la luz del material no da para más).
2. QA narrativo: escribir `videos\<id>\montaje\guion-corte.txt` con el `texto` de cada tramo de `script-lock.json` (uno por renglón); transcribir `videos\<id>\montaje\corte.mp4` (`_sistema\herramientas\.venv\Scripts\whisperx.exe` con los mismos parámetros de B02 y `--output_dir videos\<id>\montaje\qa-narrativo`: sale `corte.json`, con el nombre del video) y ubicar el texto: `_sistema\herramientas\.venv\Scripts\python.exe _sistema\herramientas\ubicar.py videos\<id>\montaje\qa-narrativo\corte.json videos\<id>\montaje\guion-corte.txt videos\<id>\montaje\qa-narrativo\ubicacion.json`. Todas las líneas tienen que aparecer, en orden, con similitud ≥ 0,9; si una baja de eso, mirar sus palabras en la transcripción del corte (puede ser una palabra cortada o solo una variante de la transcripción).

### Sin voz (A-052)

Con `narracion: texto`:

- Paso 1: cada segmento de `cortes.json` dice de qué clip sale (`archivo`), así que en lugar del raw va `-` y se fija el tamaño vertical del formato: `_sistema\herramientas\.venv\Scripts\python.exe _sistema\herramientas\montar.py - videos\<id>\montaje\cortes.json videos\<id>\montaje\corte.mp4 --tamano 1080x1920`. Un clip de otro tamaño entra escalado sin deformar (relleno negro si no es 9:16: se anota en `ejecucion.md`); un clip sin audio entra con silencio. El color, igual que arriba.
- Paso 2: no hay nada dicho que transcribir. El control es de planos: en `corte.mp4.json` la duración es la de `cortes.json` (±1 cuadro), y una hoja con un cuadro en el medio de cada segmento (`ffmpeg -ss <medio>` por segmento, unidos con Pillow, el número de bloque en cada uno) se mira contra `SCRIPT_LOCK.md`: cada bloque muestra lo que dice su plano. Sale `montaje/qa-narrativo/planos.png` en lugar de `ubicacion.json`.

## Salidas

- `videos/<id>/montaje/corte.mp4` (+ `.json`), `montaje/qa-narrativo/ubicacion.json`.
- Sigue B09 (voz y mezcla).

## Revisión

Sin parada de Pablo.

## Medido

- 2026-10-01, `pbravo-cambio-paradigma-reel`: `corte.mp4` de 59,9 s (1.797 cuadros, 30 fps, 1080 × 1920) en ~53 s desde el raw de 4,4 GB. QA narrativo: 8/8 tramos ubicados en orden, similitud 0,909-1,0 (el 0,909 es "esperara" por "esperar a", variante de la transcripción); transcripción del corte ~35 s.
- 2026-10-01, prueba de punta a punta (auditoría): montar.py con `_sistema\herramientas\fondo.ps1` en 64 s. El paso 2 nombraba `corte-voz.json` (el piloto transcribió `corte-voz.mp4`, que es de B09): corregido a transcribir `corte.mp4` → `corte.json`. WhisperX crea la carpeta de salida; transcripción del corte 33 s; 8/8 líneas con similitud 1,0.
- 2026-10-08, color (A-041): corte de `pbravo-ortodoncia-reel` hacia el estilo `servicios-digitales-pbt-jack-roberts`: `--igualar` en 9 s y 5 vueltas; con fuerza 1, luma 0,482 → 0,389 (objetivo 0,393), contraste 0,691 → 0,871 (0,890, en el límite de 1,5), saturación 0,276 → 0,445 (0,433), temperatura 0,028 → 0,019 (0,016). La viñeta de esa referencia (1,21) es su fondo claro, no un efecto: no se busca.
