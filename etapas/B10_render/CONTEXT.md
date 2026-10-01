# B10_render — el candidato con la composición Montaje

Un solo trabajo: renderizar el video con el plan (frases clave, encuadres, paneles, gráficos, transición, fundido y la mezcla) (v2 §18-§20; A-017).

## Entradas

- `videos/<id>/plan/plan.json` (B07), `videos/<id>/montaje/corte-voz.mp4` y `mezcla.wav` (B09), `estilos/<slug>/marca/`.

## Proceso

1. Carpeta pública del render (no va a git): `videos\<id>\render\publico\` con copia de `estilos\<slug>\marca\*` (fuentes, logo, foto) y de `corte-voz.mp4` y `mezcla.wav` (el plan los nombra así).
2. Desde `_sistema\remotion`, en segundo plano: `npx remotion render Montaje ..\..\videos\<id>\render\candidato.mp4 --props=..\..\videos\<id>\plan\plan.json --public-dir=..\..\videos\<id>\render\publico --pixel-format yuv420p --color-space bt709` (sin `--color-space bt709` sale `yuvj420p`). 60 s de reel ≈ 2 min.

## Salidas

- `videos/<id>/render/candidato.mp4`.
- Sigue B11 (revisión).

## Revisión

Sin parada de Pablo (la parada es B11).

## Medido

- 2026-10-01, `pbravo-cambio-paradigma-reel`: 1.797 cuadros en ~130 s; `candidato.mp4` de 80,9 MB, idéntico en bytes al render provisorio con el mismo plan (el render es determinista).
