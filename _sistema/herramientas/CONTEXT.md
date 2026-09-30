# _sistema/herramientas — herramientas del ICM (S00)

Todo vive dentro de la carpeta del ICM (A-009). Se instala por partes: cada etapa agrega aquí lo que necesita, con su versión y su prueba.

## Qué hay y dónde

| Herramienta | Versión | Para qué (etapa) | Cómo se llama |
|---|---|---|---|
| Python, entorno propio | 3.13.8 | base de las herramientas Python | `_sistema\herramientas\.venv\Scripts\python.exe` |
| yt-dlp | 2026.08.19 | bajar referencias (A01) | `_sistema\herramientas\.venv\Scripts\yt-dlp.exe --js-runtimes node ...` |
| WhisperX (+ faster-whisper 1.2.1, torch 2.8.0 CPU) | 3.8.6 | transcripción con tiempo por palabra (A03, B02) | `_sistema\herramientas\.venv\Scripts\whisperx.exe <video> --model small --language <idioma: en, es...> --device cpu --compute_type int8 --output_format json --output_dir <carpeta>` |
| PySceneDetect | 0.7.1 | cortes de plano (A04) | `_sistema\herramientas\.venv\Scripts\scenedetect.exe` |
| OpenCV | 5.0.0 | medir cuadros: movimiento, encuadre (A04) | `import cv2` con el Python del entorno |
| praat-parselmouth, soundfile | 0.4.7, 0.14.0 | medir la voz: tono, ritmo, pausas (A05) | `import parselmouth, soundfile` |
| FFmpeg / ffprobe | 8.1.1 | medir, extraer, convertir | `ffmpeg`, `ffprobe` (ya estaban en el PC: `C:\ffmpeg\bin`) |
| Node | 22.20.0 | runtime de JavaScript para yt-dlp; más adelante Remotion y HyperFrames | `node` (ya estaba en el PC) |
| uv | 0.11.0 | crear el entorno e instalar paquetes | `uv` (ya estaba en el PC) |
| `tecnico.py` | S-002 | ficha técnica de un video: pistas, dimensiones con rotación, fps, CFR/VFR, cuadros, sonoridad (A02, B01) | `...\.venv\Scripts\python.exe _sistema\herramientas\tecnico.py <video> <salida.json> [--frames]` |
| Python del sistema | 3.14.5 | solo `_construccion/verificar.py` (biblioteca estándar) | `python` |

## tecnico.py (S-002)

Solo biblioteca estándar + `ffprobe`/`ffmpeg`. Corre con el Python del entorno o el del sistema. Tests: `python -m unittest discover -s _sistema/herramientas/tests` (9, medios sintéticos).
Escribe `<salida.json>`: `archivo`, `ruta`, `tamano_bytes`, `contenedor` {`formato`, `duracion_s`, `bitrate_bps`, `n_pistas`}, `pistas` [{`index`, `tipo`, `codec`, `duracion_s`}], `video` {`index`, `codec`, `perfil`, `pix_fmt`, `ancho_guardado`, `alto_guardado`, `rotacion`, `ancho`, `alto` (como se ve), `relacion_aspecto`, `fps_nominal`, `fps_promedio`, `fps`, `cfr`, `n_frames`, `duracion_s`, `bitrate_bps`} o `null`, `audio` {`index`, `codec`, `sample_rate`, `canales`, `layout`, `bitrate_bps`, `duracion_s`, `loudness` {`integrado_lufs`, `rango_lra`, `pico_verdadero_dbtp`}} o `null`, `tiempo` {`base` cfr|vfr, `fps`, `regla`, `archivo_frames`}.
- `video`/`audio` = la primera pista de cada tipo, esté en el índice que esté. `cfr` = true solo si r_frame_rate y avg_frame_rate son la misma fracción.
- Si es VFR (o con `--frames`) escribe además `<salida>.frames.csv` (`cuadro,t_s`, en orden de presentación).
- Error (archivo inexistente, sin pistas, falta ffprobe): mensaje a stderr, código 1, no escribe el JSON. Éxito: imprime `OK <salida.json>`.

## Instalar desde cero

```powershell
uv venv _sistema\herramientas\.venv --python 3.13
uv pip install --python _sistema\herramientas\.venv\Scripts\python.exe yt-dlp
uv pip install --python _sistema\herramientas\.venv\Scripts\python.exe "whisperx==3.8.6" scenedetect opencv-python praat-parselmouth soundfile
```
La segunda línea tarda ~2 min (baja torch): lanzarla en segundo plano.

Python 3.13 y no 3.14: WhisperX 3.8.6 no soporta 3.14 (medido en icm-remedios-caseros).

## Medido

- 2026-09-30: `uv venv` tomó el Python 3.13.8 ya instalado (`C:\Users\pablo\AppData\Local\Programs\Python\Python313`); yt-dlp instalado en ~3 s.
- 2026-09-30: yt-dlp necesita `--js-runtimes node` para YouTube (detalle en `etapas/A01_ingesta-referencia/CONTEXT.md`).
- 2026-09-30 (S-002): `ffprobe -show_entries packet=pts_time` no devuelve los tiempos en orden de presentación; `tecnico.py` los ordena.
- 2026-09-30: WhisperX y compañía instalados con uv en ~2 min (torch 2.8.0+cpu). `scenedetect[opencv]` ya no existe como extra en 0.7.1: OpenCV se instala aparte (`opencv-python`).
