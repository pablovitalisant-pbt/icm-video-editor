# B02_transcripcion-raw — qué se dice en el raw, cuándo, y dónde está lo que se edita

Un solo trabajo: transcribir el video principal con tiempo por palabra, marcar pausas, repeticiones y palabras dudosas, y, si se edita una parte, ubicar el tramo (v2 §11 pasos 27-28; C-7 Transcript Analyst). No se corta ni se descarta nada: eso es B05.

## Entradas

- `videos/<id>/video.md` (B01): video principal, idioma, qué parte se edita y si hay guion.
- El guion o el texto del tramo, si existe (en la carpeta del material).

## Proceso

Desde la raíz del ICM, en PowerShell.

1. Si otro video de `videos/` ya transcribió el mismo raw (misma ruta en su `video.md` y el mismo `tamano_bytes` en su `ingesta/raw-tecnico.json`), copiar su `transcripcion/raw-transcript.json` a `videos\<id>\transcripcion\` y seguir en el paso 2 (WhisperX da lo mismo: medido el 2026-10-01). Si no, transcribir el video principal ENTERO (sirve para otros cortes del mismo raw), en segundo plano con `_sistema\herramientas\fondo.ps1` y log `videos\<id>\transcripcion\whisperx.log` (29 min de raw ≈ 7,5 min de proceso; `_sistema/herramientas/CONTEXT.md`), con este comando: `_sistema\herramientas\.venv\Scripts\whisperx.exe "<raw>" --model small --language <idioma> --device cpu --compute_type int8 --output_format json --output_dir videos\<id>\transcripcion`. Terminó cuando `-Esperar` sale con 0; el JSON sale con el nombre del raw (`<nombre del raw>.json`): renombrarlo a `raw-transcript.json`.
2. Chequear con el Python del entorno: idioma, segmentos, palabras, palabras sin `start`, y leer los primeros segmentos para ver que el texto tiene sentido.
3. Segmentos: `_sistema\herramientas\.venv\Scripts\python.exe _sistema\herramientas\segmentos.py videos\<id>\transcripcion\raw-transcript.json videos\<id>\transcripcion\raw-segmentos.json`. Leer solo el resumen que imprime.
4. Si el pedido no dice qué parte se edita (modo de ejecución de CLAUDE.md, A-020), la elige el agente sin preguntar: si el material trae un guion dividido en bloques, el primer bloque que todavía no tiene video (mirar "Qué se edita" en el `video.md` de cada video de `videos/` con la misma carpeta de material); si no hay guion, el tramo seguido que mejor funciona solo en el formato (en reel, la idea más fuerte y completa que se entiende sin contexto, de 1-3 min de habla), leyendo los segmentos. Anotar la elección y el porqué en `video.md` y `ejecucion.md`; va en el "Decidí yo" de la parada de B05. Después, paso 5 o 6.
5. Si se edita un tramo con guion: armar `videos\<id>\guion-tramo.txt` con el texto DICHO del tramo, una línea por renglón (sin títulos, indicaciones de pantalla ni marcas de formato; en el guion del piloto, las líneas que empiezan con `>`), y ubicarlo: `_sistema\herramientas\.venv\Scripts\python.exe _sistema\herramientas\ubicar.py videos\<id>\transcripcion\raw-transcript.json videos\<id>\guion-tramo.txt videos\<id>\transcripcion\ubicacion-tramo.json`.
6. Si se edita un tramo sin guion (descrito por el dueño o elegido en el paso 4): buscarlo leyendo los segmentos de la transcripción (texto con tiempos) y anotar desde/hasta en `video.md`.
7. Revisar el tramo: leer los segmentos que caen entre el inicio del tramo menos ~60 s y el final más ~10 s. Lo dicho antes de la primera línea ubicada puede ser parte del tramo dicha con otras palabras (o una introducción que sirva de gancho): anotarlo. Anotar en `video.md`: desde/hasta del tramo, líneas no ubicadas y qué se dijo en su lugar, pausas y repeticiones del tramo (del resumen de segmentos con `--desde`/`--hasta`).

### Sin voz (A-052)

- Con `narracion: texto` en `video.md`, esta etapa no transcribe: se salta entera y sigue B03.
- Con `narracion: voz`: si la transcripción del paso 2 no trae habla de nadie del material (nada, o solo letra de canciones, que se reconoce porque no son frases dichas a cámara y suenan con música), el video es sin voz: `narracion: texto` en `video.md`, el motivo en `ejecucion.md` y en el "Decidí yo" de la parada de B05. Después se hace lo de "Sin voz" de `etapas/B01_ingesta-video/CONTEXT.md` (clips, música obligatoria) y sigue B03.

## Salidas

- `videos/<id>/transcripcion/raw-transcript.json` (WhisperX), `raw-segmentos.json`; con guion, `videos/<id>/guion-tramo.txt` y `transcripcion/ubicacion-tramo.json`.
- `video.md` con el tramo y lo que se encontró.
- Sigue B03 (análisis visual del raw).

## Revisión

Sin parada de Pablo. El agente verifica que el tramo empieza y termina en palabras reales (no a mitad de oración) y que las líneas no ubicadas están explicadas.

## Medido

- 2026-09-30, `pbravo-cambio-paradigma-reel` (español, 1741 s): WhisperX small en 447 s (transcripción ~5 min, alineación ~2 min); 243 segmentos, 2.970 palabras, todas con tiempo. segmentos: 0,2 s (673 pausas, 59 repeticiones, 8 falsos arranques, 159 dudosas en todo el raw). ubicación: 0,5 s; líneas 2-12 del guion del Bloque 1 entre 56,9 y 131,8 s (similitud 0,63-1,00); la línea 1 se dijo con otras palabras en 18,0-44,8 s ("te voy a mostrar cómo usar cualquier inteligencia artificial…") y antes de la línea 2 se agregó el objetivo del bloque (46,5 s). En 18-134 s: 49 pausas de más de 0,3 s (34 s en total, la mayor 2,3 s), ninguna toma repetida.
- 2026-09-30: el texto de WhisperX small en español sale bien en el tramo; las palabras dudosas (score < 0,5) son casi todas cortas ("a", "y", "que").
- 2026-10-01, prueba de punta a punta (auditoría): WhisperX del raw entero con `_sistema\herramientas\fondo.ps1` en 548 s (CPU compartida con otras pruebas); mismo resultado que el piloto (243 segmentos, 2.970 palabras, ubicación 56,9-131,8 s).
