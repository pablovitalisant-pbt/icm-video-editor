# B09_voz-y-mezcla — la voz a la sonoridad del estilo y los efectos en su lugar

Un solo trabajo: dejar la voz del corte en el objetivo del estilo y armar la pista final con los efectos del plan (v2 §21; EDITING_STYLE §9-§11).

## Entradas

- `videos/<id>/montaje/corte.mp4` (B08), `videos/<id>/plan/efectos.json` (B07).
- `estilos/edicion/<edicion>/style-system.json` (`audio`) y la biblioteca de sonidos: `sonidos/efectos/` (si faltan los WAV: `sonidos/CONTEXT.md`, "Regenerar los efectos") y, si el estilo lleva música, `sonidos/musica/pistas.json` y `musica:` de `videos/<id>/video.md`.

## Proceso

1. Voz: `_sistema\herramientas\.venv\Scripts\python.exe _sistema\herramientas\master_voz.py videos\<id>\montaje\corte.mp4 videos\<id>\montaje\corte-voz.mp4 --lufs <audio.voz.lufs> --lra <audio.voz.lra_max> --lra_min <audio.voz.lra_min> --tp <audio.voz.tp_max>`. Tiene que decir que cumple; si no, mirar `corte-voz.mp4.json`.
2. Pista de música, solo si el estilo la lleva (`audio.musica` distinto de `null` en `style-system.json`; EDITING_STYLE §10): la de `musica:` en `videos/<id>/video.md` (B01 la anota si el material trae una; B05, si Pablo la da en su parada); si no hay, la de `sonidos/musica/pistas.json` cuyo `caracter` se parece más al que pide EDITING_STYLE §10; si tampoco hay, se genera con IA, local (A-057): `_sistema\herramientas\.venv\Scripts\python.exe _sistema\herramientas\musica_ia.py videos\<id>\audio\musica-ia.wav --duracion <duración de corte-voz.mp4 en s, redondeada hacia arriba> --prompt "<el carácter de EDITING_STYLE §10, en inglés, instrumental, sin voz>"`, en segundo plano con `_sistema\herramientas\fondo.ps1` (log `videos\<id>\audio\musica-ia.log`; unos 5 min por pista de 60 s; la primera vez en un PC, unos 30 min porque baja los modelos). Esa es la pista; se anota `musica: videos/<id>/audio/musica-ia.wav (generada)` en `video.md` y va al "Decidí yo" de B11. Si la herramienta falla (código 1), no es un bloqueo: se mezcla sin música y se anota en `ejecucion.md` y en el "Decidí yo" de B11 con el motivo.
   - Perfil `ligero` (S-174): si `_sistema/kit/perfil.json` dice `musica_ia: false`, esta PC no genera música con IA: no se corre `musica_ia.py` (es como si no existiera). Sin pista y con estilo que lleva música: se usa una pista de `sonidos/musica` si hay; si no, se anota en `ejecucion.md` y el video sale sin música.
3. Mezcla: `_sistema\herramientas\.venv\Scripts\python.exe _sistema\herramientas\mezclar.py videos\<id>\montaje\corte-voz.mp4 videos\<id>\plan\efectos.json sonidos\efectos estilos\edicion\<edicion>\style-system.json videos\<id>\montaje\mezcla.wav` y, si hay pista, ` --musica "<pista>"` al final. Tiene que terminar en `OK`.

### Sin voz (A-052)

Con `narracion: texto` no hay voz que masterizar y la música es obligatoria (B01):

1. En lugar del paso 1: `Copy-Item -Force videos\<id>\montaje\corte.mp4 videos\<id>\montaje\corte-voz.mp4` (las etapas siguientes lo leen con ese nombre; su audio no se usa).
2. Paso 3: `_sistema\herramientas\.venv\Scripts\python.exe _sistema\herramientas\mezclar.py videos\<id>\montaje\corte-voz.mp4 videos\<id>\plan\efectos.json sonidos\efectos estilos\edicion\<edicion>\style-system.json videos\<id>\montaje\mezcla.wav --sin-voz --musica "<pista>" --musica-desde <musica_desde de video.md, 0 si no hay>`. La música queda a `audio.voz.lufs` del estilo (la sonoridad final), los efectos referidos a ella, y el sonido propio de los clips no entra.
3. Revisión: en `mezcla.wav.json`, `modo` es `sin_voz` y la mezcla está en `audio.voz.lufs` (±0,5 LU) con el pico bajo `audio.voz.tp_max`.

## Salidas

- `videos/<id>/montaje/corte-voz.mp4`, `mezcla.wav` (+ sus `.json`).
- Sigue B10 (render).

## Revisión

Sin parada de Pablo. Chequeo propio en `mezcla.wav.json`: ningún efecto falta; con música, `musica.con_voz_lufs` queda a `audio.musica.nivel_db` (±1,5 dB) de la sonoridad de la voz, y sin pista `musica` es `null`. Oído: la revisión de B11 incluye escuchar las oclusivas (la voz del piloto sube 14 dB con limitador).

## Medido

- 2026-10-01, `pbravo-cambio-paradigma-reel`: voz −30,4 → −16,9 LUFS, LRA 2,8, −1,5 dBTP (+14,3 dB con limitador, ~5 s); mezcla con 14 efectos −16,8 LUFS, −2,3 dBTP, estéreo, ~2 s.
- 2026-10-01, prueba de punta a punta (auditoría): mismos valores que el piloto (voz −16,9 LUFS, mezcla −16,8 LUFS) en 5 s + 2 s.
- 2026-10-04 (A-031): el kit es la biblioteca `sonidos\efectos`. `pbravo-cambio-paradigma-reel-7` vuelto a mezclar con ella: mismos números (−18,1 LUFS, −4,0 dBTP, 22 efectos con la misma ganancia). `pbravo-roles-reel` (estilo `servicios-digitales-pbt-jack-roberts`, 25 efectos): misma sonoridad, −14,2 LUFS; el `whoosh` es ahora el de la biblioteca.
- 2026-10-04 (A-030): música. Con la voz de un video real y una pista de prueba, `nivel_db` −20 y `ducking_db` 6: `musica.con_voz_lufs` −38,2 con la voz en −18,2 (20,0 dB bajo la voz); con una voz con pausas de más de 0,6 s, `en_pausas_lufs` 6,0 dB más arriba; una pista de 30 s sobre una voz de 90 s da 4 vueltas sin saltos. En un corte sin pausas (lo normal después de B08) no hay ducking.
