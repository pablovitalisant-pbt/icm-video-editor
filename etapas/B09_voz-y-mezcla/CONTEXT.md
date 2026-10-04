# B09_voz-y-mezcla — la voz a la sonoridad del estilo y los efectos en su lugar

Un solo trabajo: dejar la voz del corte en el objetivo del estilo y armar la pista final con los efectos del plan (v2 §21; EDITING_STYLE §9-§11).

## Entradas

- `videos/<id>/montaje/corte.mp4` (B08), `videos/<id>/plan/efectos.json` (B07).
- `estilos/edicion/<edicion>/style-system.json` (`audio`) y el kit `estilos/edicion/<edicion>/sonidos/` (si faltan los WAV: `_sistema\herramientas\.venv\Scripts\python.exe _sistema\herramientas\sfx_kit.py estilos\edicion\<edicion>\sonidos --semilla 7`).

## Proceso

1. Voz: `_sistema\herramientas\.venv\Scripts\python.exe _sistema\herramientas\master_voz.py videos\<id>\montaje\corte.mp4 videos\<id>\montaje\corte-voz.mp4 --lufs <audio.voz.lufs> --lra <audio.voz.lra_max> --lra_min <audio.voz.lra_min> --tp <audio.voz.tp_max>`. Tiene que decir que cumple; si no, mirar `corte-voz.mp4.json`.
2. Mezcla: `_sistema\herramientas\.venv\Scripts\python.exe _sistema\herramientas\mezclar.py videos\<id>\montaje\corte-voz.mp4 videos\<id>\plan\efectos.json estilos\edicion\<edicion>\sonidos estilos\edicion\<edicion>\style-system.json videos\<id>\montaje\mezcla.wav`.
3. Música: si el estilo no la lleva (`audio.musica` en `null` en `style-system.json`; EDITING_STYLE §10), no hay paso. Si el estilo la lleva: `_sistema\herramientas\mezclar.py` ya sabe mezclarla (`--musica`; `_sistema/herramientas/CONTEXT.md`), pero ningún estilo trae todavía `audio.musica` ni está definido de dónde sale la pista (A-030). Hasta entonces no es un bloqueo: se sigue sin música y se anota en `ejecucion.md` y en el "Decidí yo" de la parada de B11, para que Pablo sepa que el video va sin la música que su estilo pide.

## Salidas

- `videos/<id>/montaje/corte-voz.mp4`, `mezcla.wav` (+ sus `.json`).
- Sigue B10 (render).

## Revisión

Sin parada de Pablo. Oído: la revisión de B11 incluye escuchar las oclusivas (la voz del piloto sube 14 dB con limitador).

## Medido

- 2026-10-01, `pbravo-cambio-paradigma-reel`: voz −30,4 → −16,9 LUFS, LRA 2,8, −1,5 dBTP (+14,3 dB con limitador, ~5 s); mezcla con 14 efectos −16,8 LUFS, −2,3 dBTP, estéreo, ~2 s.
- 2026-10-01, prueba de punta a punta (auditoría): mismos valores que el piloto (voz −16,9 LUFS, mezcla −16,8 LUFS) en 5 s + 2 s.
