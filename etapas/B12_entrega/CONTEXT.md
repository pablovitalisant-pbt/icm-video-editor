# B12_entrega — el video final y su reporte

Un solo trabajo: dejar el video aprobado como entregable, con su QA técnico y un reporte corto (v2 §26-§27; C-6).

## Entradas

- El candidato aprobado por Pablo (B11) y su `qa-candidato.json`.

## Proceso

1. Si el candidato aprobado es el último render, se copia a `videos\<id>\final\FINAL.mp4` (antes, `New-Item -ItemType Directory -Force videos\<id>\final`: `Copy-Item` no crea carpetas) y se comprueba que es el mismo archivo (`(Get-FileHash <candidato>).Hash -eq (Get-FileHash <FINAL>).Hash`). Si hubo cambios después de la aprobación, se vuelve a la etapa que cambió y se rehace el candidato (B10, B10b).
2. `_sistema\herramientas\.venv\Scripts\python.exe _sistema\herramientas\qa_final.py videos\<id>\final\FINAL.mp4 estilos\edicion\<edicion>\style-system.json <formato> videos\<id>\final\qa-final.json --plan videos\<id>\plan\plan.json --cortes videos\<id>\montaje\cortes.json`: todo en verde (9:16 sin rotación, metadata, captions sincronizados, sonoridad): imprime solo `OK <ruta>`; el resultado es `ok` en el JSON (`(Get-Content videos\<id>\final\qa-final.json -Raw | ConvertFrom-Json).ok`) y, si es `false`, los `controles` con `ok` en `false`.
3. Tiempos (A-044): `_sistema\herramientas\.venv\Scripts\python.exe _sistema\herramientas\tiempos.py videos\<id> --resumen` (escribe `videos\<id>\tiempos.json`; la tabla de la consola va al reporte).
4. `videos/<id>/final/REPORTE.md`: la tabla de tiempos del paso 3 (trabajo y espera por etapa, y el total),  el video (archivo, formato técnico medido con ffprobe, duración, peso), estilo de edición y estilo de gráficos, material, estructura (de `SCRIPT_LOCK.md`), resultado del QA (B12 y QA narrativo de B08), lo que se corrigió en B11, la música (qué pista se usó, o que el estilo la pide y el video salió sin ella) y lo que quedó pendiente. Modelo: `videos/pbravo-cambio-paradigma-reel/final/REPORTE.md`.
5. Mensaje de fin (CLAUDE.md, modo de ejecución): las rutas de `FINAL.mp4` y de `REPORTE.md`, y nada más.

## Salidas

- `videos/<id>/final/FINAL.mp4` (no va a git), `qa-final.json`, `REPORTE.md`.
- Opcional: B13 (portada y textos de publicación), solo si Pablo lo pide.
- Después, y solo cuando Pablo lo pide: `etapas/B14_limpieza/CONTEXT.md` (liberar el espacio del video entregado).

## Revisión

Sin parada nueva (Pablo ya aprobó en B11).

## Medido

- 2026-10-01, `pbravo-cambio-paradigma-reel`: FINAL.mp4 = candidato de la ronda 2 de B11 (mismo hash), 59,9 s, 75 MB; `_sistema\herramientas\qa_final.py` 76/76 en ~10 s.
- 2026-10-01, prueba de punta a punta (auditoría): `Copy-Item` a `final\FINAL.mp4` falla si no existe la carpeta `final`; creada, mismo hash y `qa-final.json` con `ok` en `true`.
