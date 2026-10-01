# B10_render — el candidato con la composición Montaje

Un solo trabajo: renderizar el video con el plan (frases clave, encuadres, paneles, gráficos, transición, fundido y la mezcla) (v2 §18-§20; A-017).

## Entradas

- `videos/<id>/plan/plan.json` (B07), `videos/<id>/montaje/corte-voz.mp4` y `mezcla.wav` (B09), `estilos/<slug>/marca/`.

## Proceso

1. Carpeta pública del render (no va a git): `New-Item -ItemType Directory -Force videos\<id>\render\publico`; `Copy-Item estilos\<slug>\marca\* videos\<id>\render\publico\ -Recurse -Force` (fuentes, logo, foto) y `Copy-Item videos\<id>\montaje\corte-voz.mp4, videos\<id>\montaje\mezcla.wav videos\<id>\render\publico\` (el plan los nombra así).
2. En segundo plano con `_sistema\herramientas\fondo.ps1`, llamado desde la raíz del ICM, log `videos\<id>\render\render.log`, con este comando (entra a `_sistema\remotion` y renderiza): `Set-Location _sistema\remotion; npx remotion render Montaje ..\..\videos\<id>\render\candidato.mp4 --props=..\..\videos\<id>\plan\plan.json --public-dir=..\..\videos\<id>\render\publico --pixel-format yuv420p --color-space bt709` (sin `--color-space bt709` sale `yuvj420p`). 60 s de reel ≈ 2 min; el log trae una línea por cuadro: leerlo solo con `-Esperar` (últimas 5 líneas).

## Salidas

- `videos/<id>/render/candidato.mp4`.
- Sigue B11 (revisión).

## Revisión

Sin parada de Pablo (la parada es B11).

## Medido

- 2026-10-01, `pbravo-cambio-paradigma-reel`: 1.797 cuadros en ~130 s; `candidato.mp4` de 80,9 MB, idéntico en bytes al render provisorio con el mismo plan (el render es determinista).
- 2026-10-01, prueba de punta a punta (auditoría): render con `_sistema\herramientas\fondo.ps1` (comando `Set-Location _sistema\remotion; npx remotion render ...` desde la raíz) en 149 s; `candidato.mp4` idéntico en bytes al del piloto: B01-B10 reproducen el mismo video.
