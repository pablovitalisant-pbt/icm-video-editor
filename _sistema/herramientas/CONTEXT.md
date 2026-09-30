# _sistema/herramientas — herramientas del ICM (S00)

Todo vive dentro de la carpeta del ICM (A-009). Se instala por partes: cada etapa agrega aquí lo que necesita, con su versión y su prueba.

## Qué hay y dónde

| Herramienta | Versión | Para qué (etapa) | Cómo se llama |
|---|---|---|---|
| Python, entorno propio | 3.13.8 | base de las herramientas Python | `_sistema\herramientas\.venv\Scripts\python.exe` |
| yt-dlp | 2026.08.19 | bajar referencias (A01) | `_sistema\herramientas\.venv\Scripts\yt-dlp.exe --js-runtimes node ...` |
| FFmpeg / ffprobe | 8.1.1 | medir, extraer, convertir | `ffmpeg`, `ffprobe` (ya estaban en el PC: `C:\ffmpeg\bin`) |
| Node | 22.20.0 | runtime de JavaScript para yt-dlp; más adelante Remotion y HyperFrames | `node` (ya estaba en el PC) |
| uv | 0.11.0 | crear el entorno e instalar paquetes | `uv` (ya estaba en el PC) |
| Python del sistema | 3.14.5 | solo `_construccion/verificar.py` (biblioteca estándar) | `python` |

## Instalar desde cero

```powershell
uv venv _sistema\herramientas\.venv --python 3.13
uv pip install --python _sistema\herramientas\.venv\Scripts\python.exe yt-dlp
```

Python 3.13 y no 3.14: WhisperX 3.8.6 no soporta 3.14 (medido en icm-remedios-caseros).

## Medido

- 2026-09-30: `uv venv` tomó el Python 3.13.8 ya instalado (`C:\Users\pablo\AppData\Local\Programs\Python\Python313`); yt-dlp instalado en ~3 s.
- 2026-09-30: yt-dlp necesita `--js-runtimes node` para YouTube (detalle en `etapas/A01_ingesta-referencia/CONTEXT.md`).
