# B10_render — el video de la persona con la composición Montaje

Un solo trabajo: renderizar el video SIN gráficos: la persona con sus encuadres, zoom, paneles (la persona corrida), transición de luz y la mezcla de audio, sin fundido final (lo pone el motor en B10b sobre el cuadro entero: con el fundido quemado, el recorte dejaba una caja negra al final; A-044) (v2 §18-§20; A-017, A-023). Los gráficos los pone B10b encima.

## Entradas

- `videos/<id>/plan/plan.json` (B07; trae `"solo_persona": true`), `videos/<id>/montaje/corte-voz.mp4` y `mezcla.wav` (B09).
- La carpeta de la marca que nombra `video.md` (`marcas/<dueño>/`): `Montaje` carga de ahí las fuentes.

## Proceso

1. Carpeta pública del render (no va a git): `New-Item -ItemType Directory -Force videos\<id>\render\publico`; `New-Item -ItemType Directory -Force videos\<id>\render\publico\fuentes`; `Copy-Item _sistema\fuentes\*.ttf videos\<id>\render\publico\fuentes\` (las letras de los estilos, A-043) y `Copy-Item marcas\<dueño>\* videos\<id>\render\publico\ -Recurse -Force` (fuentes, logo y foto de la marca del video; sin marca, este paso no va) y `Copy-Item videos\<id>\montaje\corte-voz.mp4, videos\<id>\montaje\mezcla.wav videos\<id>\render\publico\` (el plan los nombra así). Si el video lleva b-roll (`plan.json` trae `broll`): primero esperar B06b (`_sistema\herramientas\fondo.ps1 -Esperar` sobre su log, o `broll.json` escrito y con código 0); con `fallos`, ver B06b "Si falla"; después `New-Item -ItemType Directory -Force videos\<id>\render\publico\broll` y `Copy-Item videos\<id>\broll\m*.mp4 videos\<id>\render\publico\broll\` (sin los `*.kie.mp4`: `-Exclude *.kie.mp4`).
2. En segundo plano con `_sistema\herramientas\fondo.ps1`, llamado desde la raíz del ICM, log `videos\<id>\render\render.log`, con este comando (entra a `_sistema\remotion` y renderiza): `Set-Location _sistema\remotion; npx remotion render Montaje ..\..\videos\<id>\render\persona.mp4 --props=..\..\videos\<id>\plan\plan.json --public-dir=..\..\videos\<id>\render\publico --pixel-format yuv420p --color-space bt709` (sin `--color-space bt709` sale `yuvj420p`). 60 s de reel ≈ 2 min; el log trae una línea por cuadro: leerlo solo con `-Esperar` (últimas 5 líneas).

## Salidas

- `videos/<id>/render/persona.mp4` (el video sin gráficos, con su audio final).
- Sigue B10b (gráficos y candidato).

## Revisión

Sin parada de Pablo (la parada es B11).

## Medido

- 2026-10-01, `pbravo-cambio-paradigma-reel`: 1.797 cuadros en ~130 s; `candidato.mp4` de 80,9 MB, idéntico en bytes al render provisorio con el mismo plan (el render es determinista).
- 2026-10-01, prueba de punta a punta (auditoría): render con `_sistema\herramientas\fondo.ps1` (comando `Set-Location _sistema\remotion; npx remotion render ...` desde la raíz) en 149 s; `candidato.mp4` idéntico en bytes al del piloto: B01-B10 reproducen el mismo video.
- 2026-10-03, `pbravo-cambio-paradigma-reel-2`: `persona.mp4` (el plan con `solo_persona`) en 151 s, 100 MB.
