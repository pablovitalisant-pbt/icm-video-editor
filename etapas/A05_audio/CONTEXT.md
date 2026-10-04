# A05_audio — cómo suena la referencia

Un solo trabajo: medir la voz, la música y los efectos de la referencia, y cómo se sincronizan con la imagen y con las palabras (v2 §7 pasos 17-20). No se decide nada del estilo nuevo: eso es A07.

## Entradas

- `referencias/<id>/reference.mp4`, `referencias/<id>/analisis/reference-transcript.json` (A03) y `referencias/<id>/analisis/eventos/` (`eventos.json`, `suaves.json`; A04).
- `referencias/<id>/ingesta.json`: solo el campo `musica_declarada` (`si` | `no`: lo que dijo Pablo, A01). Si el campo no está (referencias anteriores al 2026-10-04), vale lo que muestre el paso 4.
- Referencia: `_sistema/herramientas/CONTEXT.md` (Demucs, voz.py, sfx.py).
- No cargar: las hojas visuales ni `reference-visual.json` completo (solo buscar un evento puntual si hace falta).

## Proceso

Todo desde la raíz del ICM, en PowerShell. `R` = `referencias\<id>` y `PY` = `_sistema\herramientas\.venv\Scripts\python.exe` (marcadores: en cada comando va la ruta real). Antes del paso 1: `New-Item -ItemType Directory -Force R\analisis\audio\_exploracion` (FFmpeg no crea carpetas; medido el 2026-10-01).

1. Audio: `ffmpeg -v error -y -i R\reference.mp4 -vn -ac 2 -ar 44100 R\analisis\audio\reference.wav`.
2. Separar voz y resto, en segundo plano con `_sistema\herramientas\fondo.ps1` y log `R\analisis\audio\demucs.log` (10 min de audio ≈ 4,6 min): `_sistema\herramientas\.venv\Scripts\demucs.exe --two-stems=vocals -n htdemucs -o R\analisis\audio\demucs R\analisis\audio\reference.wav` → `R\analisis\audio\demucs\htdemucs\reference\vocals.wav` y `no_vocals.wav`.
3. Voz y fondo (~7 s): `PY _sistema\herramientas\voz.py <vocals.wav> <no_vocals.wav> R\analisis\reference-transcript.json R\analisis\audio\voz.json`.
4. Espectrogramas del resto para mirar, completo y del gancho (primeros 30-40 s): `ffmpeg -v error -y [-t 30] -i <no_vocals.wav> -lavfi "showspectrumpic=s=1800x360:legend=1:scale=log:fscale=log:color=intensity" R\analisis\audio\_exploracion\resto_espectro_<completo|0-30s>.png`. Mirar: ¿hay música (notas o armónicos horizontales, pulso que se repite) o solo una cama grave o ruido? ¿Dónde se juntan los efectos? Los sonidos suaves que el paso 5 no alcanza (tics de contador, pings bajos) se anotan desde aquí. Lo que dijo Pablo manda sobre lo que se ve (A-030): con `musica_declarada: si` hay música aunque el espectrograma no la muestre clara; el resto es entonces una mezcla de música y efectos, y se separan así: lo sostenido (dura varios segundos, vuelve con un pulso, sigue debajo de la voz) es música; lo suelto (un golpe aislado de menos de ~1,5 s pegado a un cambio de imagen o a una palabra) es efecto. Con `musica_declarada: no`, lo sostenido es cama o ruido de fondo, no música.
5. Efectos (~40 s): `PY _sistema\herramientas\sfx.py <no_vocals.wav> R\analisis\audio\sfx --eventos R\analisis\eventos --transcript R\analisis\reference-transcript.json`. Mirar TODAS las hojas `R\analisis\audio\sfx\hojas\sfx_NN.png` y clasificar cada candidato con: GOLPE_GRAVE, DROP_BOOM, PING, CLICK, TICS_CONTADOR, WHOOSH, RISER, CIERRE, FOLEY (sonido real de la escena), COLA (cola del sonido anterior), DESCARTE_VOZ (restos de voz que dejó Demucs: consonantes, sibilantes), MUSICA (un acento de la pista de música, no un efecto aparte: se repite con el pulso y no acompaña a ningún cambio de imagen; solo si hay música), INCIERTO, u otra nueva (se agrega a esta lista). Cómo se ven: golpe grave = mancha de 20-150 Hz de ~0,3 s; drop = barrido que baja de agudo a grave y queda retumbando; ping = línea horizontal fina (un tono); click = raya vertical finísima arriba; whoosh = ráfaga ancha y corta de ruido; foley = ráfagas irregulares mientras pasa algo en pantalla. Los colores de cada celda están normalizados por separado: comparar formas, no brillo. Escribir `R\analisis\audio\_exploracion\sfx_clasificados.tsv` (n, inicio_s, banda, clase).
6. Música, si `musica_declarada` es `si` o si el paso 4 la muestra: dónde entra y sale, cambios de intensidad, ducking bajo la voz (`fondo.resto_con_voz_dbfs` contra `resto_en_pausas_dbfs` en `voz.json`) y tempo (distancia entre golpes del pulso en el espectrograma). Si no hay, se anota que no hay y con qué medida.
7. Escribir `R\analisis\reference-audio.json` (modelo: `referencias/alex-hormozi-21flGkcZO3A/analisis/reference-audio.json`).

## Salidas

- `R/analisis/audio/`: `reference.wav` y `demucs/` (no van a git), `voz.json`, `sfx/` (`sfx.json`, hojas), `_exploracion/` (espectrogramas, `sfx_clasificados.tsv`).
- `R/analisis/reference-audio.json`: `voz` (medidas de voz.json + lectura), `musica` (hay, `declarada` (lo que dijo Pablo, o `no dicho`), medida, lectura), `efectos` (candidatos, clasificados, diseñados, en el gancho y después, sincronía, bajo el umbral, tipos con ejemplos en segundos), `reglas_sincronia`, `mezcla`.
- Sigue A06.

## Revisión

Sin parada de Pablo (A-008). Chequeo: todos los candidatos de sfx.json clasificados; cada regla de sincronía con su cifra medida; `musica.hay` no contradice a `musica_declarada` (si Pablo dijo que sí, `hay` es verdadero y lleva su medida).

## Medido

- 2026-09-30, `alex-hormozi-21flGkcZO3A`: Demucs 276 s; voz.py 7 s; sfx.py ~40 s; 4 imágenes en total (2 hojas + 2 espectrogramas).
- Voz: −16,7 LUFS, rango 3,5 LU (muy comprimida), pico −0,1 dBTP; 3,8 palabras/s; solo 44 pausas de más de 0,6 s en 10 min (máximo 2,1 s); tono 126 Hz de mediana, rango 10,6 semitonos.
- Música: no hay audible. El resto queda 35,6 dB bajo la voz y es una cama grave sin notas.
- Efectos: 31 candidatos → 15 diseñados (6 golpes graves, 1 drop, 2 pings, 3 clicks, 2 whooshes, 1 cierre), 7 foley real, 4 colas, 5 restos de voz o dudosos. 11 de los 15 en los primeros 40 s. Arrancan junto con el cambio de imagen (mediana −9 ms).
- sfx.py con umbral 18 también agarra restos de voz (por eso DESCARTE_VOZ) y no alcanza los sonidos suaves (tics del contador a 5,6-6,6 s, ping a ~9,4 s): por eso el paso 4 se mira siempre.
- 2026-10-01, prueba de punta a punta (auditoría), 90 s: el paso 1 falló sin la carpeta `audio` y el espectrograma sin `audio\_exploracion` (FFmpeg no crea carpetas); Demucs 48 s, voz.py 3 s, sfx.py 4 s (16 sonidos).
