# A02_analisis-tecnico — ficha técnica de la referencia

Un solo trabajo: medir el video de referencia (contenedor, pistas, dimensiones como se ven, fps, cuadros, sonoridad) y fijar la regla tiempo → cuadro que usan todas las etapas siguientes (v2 §5 pasos 3-4; C-1).

## Entradas

- `referencias/<id>/reference.mp4` (de A01).
- Referencia: `_sistema/herramientas/CONTEXT.md`, sección tecnico.py (formato de la ficha).
- No cargar: nada del estilo ni de otras referencias.

## Proceso

Desde la raíz del ICM, en PowerShell:

1. `_sistema\herramientas\.venv\Scripts\python.exe _sistema\herramientas\tecnico.py referencias\<id>\reference.mp4 referencias\<id>\analisis\reference-technical.json`
   Un video de 10 min tarda ~5 s; uno de 30 min con frame rate variable, ~40 s: si puede pasar del tiempo máximo de una llamada a la consola, en segundo plano con `_sistema\herramientas\fondo.ps1` (`_sistema/herramientas/CONTEXT.md`).
2. Leer `tiempo` en la ficha: con `base` "cfr", las etapas siguientes pasan de segundos a cuadro con `cuadro = floor(t * fps)`; con "vfr", usan `reference-technical.frames.csv`.
3. El color de la imagen de la persona (A-041; ~20 s): `_sistema\herramientas\.venv\Scripts\python.exe _sistema\herramientas\color.py --medir referencias\<id>\reference.mp4 referencias\<id>\analisis\color.json`. Si dice `SIN PERSONA`, el estilo no tendrá objetivo de color (se anota en `ejecucion.md`).

## Salidas

- `referencias/<id>/analisis/reference-technical.json` (formato: `_sistema/herramientas/CONTEXT.md` → tecnico.py).
- Si el video es VFR: `referencias/<id>/analisis/reference-technical.frames.csv` (`cuadro,t_s`).
- `referencias/<id>/analisis/color.json` (paso 3).
- Sigue A03.

## Revisión

Sin parada de Pablo. Chequeo automático: el script termina con `OK <ruta>` y `video` y `audio` no son `null` (una referencia sin audio no sirve para extraer un estilo completo: es un bloqueo (modo de ejecución de CLAUDE.md, A-020)).

## Medido

- 2026-09-30, `alex-hormozi-21flGkcZO3A`: 4,5 s. H.264 1920×1080 (16:9), 29,97 fps constantes, 18.607 cuadros; AAC 44,1 kHz estéreo. Sonoridad: −16,6 LUFS integrada, rango 3,4 LU, pico verdadero +0,1 dBTP (el pico puede salir positivo).
- 2026-09-30, prueba de `_sistema/herramientas/tecnico.py` con el raw del piloto (1741 s, 4,4 GB): ~40 s. Rotación 90 → 1080×1920 (9:16); audio en la pista 0 y video en la 1; frame rate variable (30/1 nominal, 2109145967/70295759 promedio) → csv de 52.248 cuadros. Sonoridad −29,1 LUFS: el raw está muy bajo (dato para B11).
- 2026-10-01, prueba de punta a punta (auditoría), referencia de 90 s: ficha en 1 s, CFR 29,97.
