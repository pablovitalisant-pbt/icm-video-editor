# B07_plan — de los momentos visuales al plan del video y al EDIT_PLAN

Un solo trabajo: resolver cada ancla de `visual-moments.json` con los tiempos reales del corte y sacar el plan que renderiza `Montaje`, la lista de efectos para la mezcla y `EDIT_PLAN.md` para leer (v2 §15; A-017).

## Entradas

- `videos/<id>/visual-moments.json` y `videos/<id>/montaje/cortes.json` (B06).
- `estilos/<slug>/style-system.json`.

## Proceso

1. `_sistema\herramientas\.venv\Scripts\python.exe _sistema\herramientas\armar_plan.py videos\<id>\visual-moments.json videos\<id>\montaje\cortes.json estilos\<slug>\style-system.json videos\<id>\plan`. Si sale con error, trae todos los problemas juntos (ancla que no se encuentra, tiempos al revés, capas fuera del video, momentos que se pisan): corregir `visual-moments.json` y repetir.
2. Leer `videos/<id>/plan/EDIT_PLAN.md`: una fila por momento con sus capas y efectos. Contar la densidad a mano (el resumen todavía no suma los cortes de encuadre, los renglones ni los pasos que entran): en reel, un cambio cada 0,9-2,5 s.

## Salidas

- `videos/<id>/plan/plan.json` (props de `Montaje`), `efectos.json` (para B09), `EDIT_PLAN.md`.
- Sigue B08 (corte).

## Revisión

Sin parada de Pablo.

## Medido

- 2026-10-01, `pbravo-cambio-paradigma-reel`: 11 momentos → 11 capas, 2 paneles, 14 efectos, en menos de un segundo.
- 2026-10-01, prueba de punta a punta (auditoría): con el `visual-moments.json` del piloto, el mismo plan (11 capas, 2 paneles, 15 efectos; archivos del mismo tamaño).
