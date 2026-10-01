# A03_transcripcion-referencia — qué se dice y en qué milisegundo

Un solo trabajo: transcribir la referencia con el tiempo de cada palabra (v2 §8 paso 21; C-7; A-014). Va antes del análisis visual y del de audio porque ambos relacionan cada corte, zoom o sonido con la palabra dicha.

## Entradas

- `referencias/<id>/reference.mp4` (A01) y el idioma del video (del título/canal en `referencias/<id>/ingesta.json`; si hay duda, escuchar los primeros segundos).
- Referencia: `_sistema/herramientas/CONTEXT.md` (WhisperX).
- No cargar: el análisis técnico completo ni nada del estilo.

## Proceso

Desde la raíz del ICM, en PowerShell. El paso 1 va en segundo plano con `_sistema\herramientas\fondo.ps1` (10 min de video ≈ 6 min de proceso; `_sistema/herramientas/CONTEXT.md`):

1. `_sistema\herramientas\.venv\Scripts\whisperx.exe referencias\<id>\reference.mp4 --model small --language <idioma> --device cpu --compute_type int8 --output_format json --output_dir referencias\<id>\analisis` con log `referencias\<id>\analisis\whisperx.log`. Terminó cuando `-Esperar` sale con 0 (`FIN 0`); el JSON sale con el nombre del video (`reference.json`).
2. Renombrar `referencias\<id>\analisis\reference.json` → `reference-transcript.json`.
3. Chequear con el Python del entorno: cantidad de segmentos y palabras, palabras sin `start` (WhisperX a veces deja números sin tiempo: si hay, se anotan), primera y última palabra, palabras por segundo.
4. Varias voces (entrevista, podcast): WhisperX necesita diarización (pyannote, pide un token de Hugging Face). No se ha necesitado todavía: la primera vez que haga falta, se instala y se anota aquí.

## Salidas

- `referencias/<id>/analisis/reference-transcript.json`: JSON de WhisperX. `language`; `segments` [{`start`, `end`, `text`, `words` [{`word`, `start`, `end`, `score`}]}]. Tiempos en segundos del video.
- Sigue A04.

## Revisión

Sin parada de Pablo. Chequeo automático del paso 3: 0 palabras sin tiempo, o las que haya anotadas en "Medido".

## Medido

- 2026-09-30, `alex-hormozi-21flGkcZO3A` (inglés, 621 s): 356 s en total (transcripción ~3,5 min, alineación ~2 min, incluye bajar el modelo de alineación en inglés la primera vez). 136 segmentos, 2.358 palabras, todas con tiempo; 3,8 palabras por segundo; 189 pausas de más de 0,3 s y 44 de más de 0,6 s; score medio de alineación 0,745.
- 2026-09-30: el log trae un aviso de `torchcodec` que no se puede cargar; no afecta: la transcripción y la alineación terminan bien (WhisperX lee el audio con FFmpeg).
- 2026-10-01, prueba de punta a punta (auditoría), 90 s en inglés: 73 s; 19 segmentos, 296 palabras, 0 sin tiempo.
