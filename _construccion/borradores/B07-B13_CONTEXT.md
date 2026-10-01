# Borrador B07-B13 — del plan al video entregado (se parte en un CONTEXT por etapa al documentar con el piloto)

Probado de punta a punta con la opción 1 provisoria del piloto (2026-10-01, `_sistema/remotion/out/prueba-piloto/`). Orden real (las herramientas obligan a cortar antes de planear, porque las anclas se resuelven con los tiempos del corte):

1. B06 (ver su borrador): `cortes.py` → `montaje/cortes.json`; el agente escribe `visual-moments.json`.
2. B07 plan: `_sistema\herramientas\.venv\Scripts\python.exe _sistema\herramientas\armar_plan.py videos\<id>\visual-moments.json videos\<id>\montaje\cortes.json estilos\<slug>\style-system.json videos\<id>\plan` → `plan.json`, `efectos.json`, `EDIT_PLAN.md`. Revisar `EDIT_PLAN.md` (densidad a mano mientras el resumen no cuente encuadres, renglones ni pasos).
3. B08 corte: `_sistema\herramientas\.venv\Scripts\python.exe _sistema\herramientas\montar.py "<raw>" videos\<id>\montaje\cortes.json videos\<id>\montaje\corte.mp4` (en segundo plano: ~64 s por minuto de reel con un raw de 4,4 GB). QA narrativo: transcribir el corte y ubicar el script con `ubicar.py` (todas las líneas con similitud ≥ 0,9) — pendiente de probar.
4. B11 voz y mezcla: `master_voz.py` (corte → `corte-voz.mp4`, valores de `audio.voz`), `mezclar.py` (`corte-voz.mp4` + `plan/efectos.json` + `estilos\<slug>\sonidos` → `mezcla.wav`). El kit se genera con `sfx_kit.py` si no están los WAV.
5. B09-B10 render: carpeta pública del video = copia de `estilos/<slug>/marca/` + `corte-voz.mp4` + `mezcla.wav`; desde `_sistema/remotion`: `npx remotion render Montaje <salida.mp4> --props=<plan.json> --public-dir <carpeta pública> --pixel-format yuv420p` (60 s de reel ≈ 2 min).
6. B12 revisión: hoja de 32 cuadros (`ffmpeg -ss t -frames:v 1` + `tile=8x4`) y mirarla contra la GRAPHICS_GUIDE; `qa_final.py --plan --cortes`; corregir `visual-moments.json` y volver al paso 2. Parada de Pablo: mira el candidato.
7. B13 final: `qa_final.py` todo en verde, `FINAL.mp4` en `videos/<id>/final/`, reporte.

Hallazgos del primer render provisorio: `MaquinaEscribir` sin `caja` sale arriba a la izquierda (S-038); listas de 60-64 px se ven chicas en el celular (usar 72-76); `DosColumnas` con `y0` 300 deja medio cuadro vacío abajo (usar ~420); Remotion saca `yuvj420p` si no se le pide `yuv420p`.
