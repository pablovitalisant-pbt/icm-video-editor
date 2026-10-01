# B12_entrega — el video final y su reporte

Un solo trabajo: dejar el video aprobado como entregable, con su QA técnico y un reporte corto (v2 §26-§27; C-6).

## Entradas

- El candidato aprobado por Pablo (B11) y su `qa-candidato.json`.

## Proceso

1. Si el candidato aprobado es el último render, se copia a `videos\<id>\final\FINAL.mp4` (si hubo cambios después de la aprobación, se vuelve a B10).
2. `_sistema\herramientas\.venv\Scripts\python.exe _sistema\herramientas\qa_final.py videos\<id>\final\FINAL.mp4 estilos\<slug>\style-system.json <formato> videos\<id>\final\qa-final.json --plan videos\<id>\plan\plan.json --cortes videos\<id>\montaje\cortes.json`: todo en verde (9:16 sin rotación, metadata, captions sincronizados, sonoridad).
3. `videos/<id>/final/REPORTE.md`: estilo, formato, duración, estructura (de `SCRIPT_LOCK.md`), resultado del QA, lo que se corrigió en B11 y lo que quedó pendiente.

## Salidas

- `videos/<id>/final/FINAL.mp4` (no va a git), `qa-final.json`, `REPORTE.md`.
- Opcional: B13 (portada y textos de publicación), solo si Pablo lo pide.

## Revisión

Sin parada nueva (Pablo ya aprobó en B11).

## Medido

