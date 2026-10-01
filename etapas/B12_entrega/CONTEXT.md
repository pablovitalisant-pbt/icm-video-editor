# B12_entrega — el video final y su reporte

Un solo trabajo: dejar el video aprobado como entregable, con su QA técnico y un reporte corto (v2 §26-§27; C-6).

## Entradas

- El candidato aprobado por Pablo (B11) y su `qa-candidato.json`.

## Proceso

1. Si el candidato aprobado es el último render, se copia a `videos\<id>\final\FINAL.mp4` y se comprueba que es el mismo archivo (`(Get-FileHash <candidato>).Hash -eq (Get-FileHash <FINAL>).Hash`). Si hubo cambios después de la aprobación, se vuelve a B10.
2. `_sistema\herramientas\.venv\Scripts\python.exe _sistema\herramientas\qa_final.py videos\<id>\final\FINAL.mp4 estilos\<slug>\style-system.json <formato> videos\<id>\final\qa-final.json --plan videos\<id>\plan\plan.json --cortes videos\<id>\montaje\cortes.json`: todo en verde (9:16 sin rotación, metadata, captions sincronizados, sonoridad).
3. `videos/<id>/final/REPORTE.md`: el video (archivo, formato técnico medido con ffprobe, duración, peso), estilo y tratamiento, material, estructura (de `SCRIPT_LOCK.md`), resultado del QA (B12 y QA narrativo de B08), lo que se corrigió en B11 y lo que quedó pendiente. Modelo: `videos/pbravo-cambio-paradigma-reel/final/REPORTE.md`.
4. Avisar a Pablo con la ruta de `FINAL.mp4` y de `REPORTE.md`.

## Salidas

- `videos/<id>/final/FINAL.mp4` (no va a git), `qa-final.json`, `REPORTE.md`.
- Opcional: B13 (portada y textos de publicación), solo si Pablo lo pide.

## Revisión

Sin parada nueva (Pablo ya aprobó en B11).

## Medido

- 2026-10-01, `pbravo-cambio-paradigma-reel`: FINAL.mp4 = candidato de la ronda 2 de B11 (mismo hash), 59,9 s, 75 MB; `_sistema\herramientas\qa_final.py` 76/76 en ~10 s.
