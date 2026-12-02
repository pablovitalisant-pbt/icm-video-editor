# B12_entrega — el video final y su reporte

Un solo trabajo: dejar el video aprobado como entregable, con su QA técnico y un reporte corto (v2 §26-§27; C-6).

## Entradas

- El candidato aprobado por Pablo (B11) y su `qa-candidato.json`.

## Proceso

1. Si el candidato aprobado es el último render, se copia a `videos\<id>\final\FINAL.mp4` (antes, `New-Item -ItemType Directory -Force videos\<id>\final`: `Copy-Item` no crea carpetas) y se comprueba que es el mismo archivo (`(Get-FileHash <candidato>).Hash -eq (Get-FileHash <FINAL>).Hash`). Si hubo cambios después de la aprobación, se vuelve a la etapa que cambió y se rehace el candidato (B10, B10b). Si `FINAL.mp4` ya existe (una tanda de correcciones del cliente, A-053), antes de copiar se guarda: `Move-Item videos\<id>\final\FINAL.mp4 videos\<id>\final\FINAL-v<N>.mp4`, con `<N>` el primer número libre.
2. `_sistema\herramientas\.venv\Scripts\python.exe _sistema\herramientas\qa_final.py videos\<id>\final\FINAL.mp4 estilos\edicion\<edicion>\style-system.json <formato> videos\<id>\final\qa-final.json --plan videos\<id>\plan\plan.json --cortes videos\<id>\montaje\cortes.json`: todo en verde (9:16 sin rotación, metadata, captions sincronizados, sonoridad): imprime solo `OK <ruta>`; el resultado es `ok` en el JSON (`(Get-Content videos\<id>\final\qa-final.json -Raw | ConvertFrom-Json).ok`) y, si es `false`, los `controles` con `ok` en `false`.
2b. Entrega al cliente (A-054): si `video.md` tiene `entrega_andres` con una carpeta (no `ninguna`) y `qa-final.json` dio `ok` en `true`, se copia el video con un nombre que no se repite: `Copy-Item videos\<id>\final\FINAL.mp4 "<entrega_andres>\<id>-$(Get-Date -Format yyyyMMdd-HHmm).mp4"`, y se comprueba que es el mismo archivo (`Get-FileHash`, como en el paso 1). Desde ahí el agente de ventas lo detecta y se lo envía al cliente por WhatsApp: no se copia a mano en otro lugar ni se avisa por otro lado. Si la carpeta no existe, o el QA no dio `ok`, no se copia y va en "lo que quedó pendiente" del reporte. Vale también para cada nueva entrega con correcciones del cliente (A-053). Si `video.md` tiene `pedido` (A-055), después de copiar se marca el pedido como `entregado`: `etapas/B01_ingesta-video/CONTEXT.md`, "Pedido del agente de ventas", paso 5, con `<estado>` = `entregado`.
3. Tiempos y costo (A-044, A-049), en una llamada: `_sistema\herramientas\.venv\Scripts\python.exe _sistema\herramientas\tiempos.py videos\<id> --resumen` (escribe `videos\<id>\tiempos.json`) y después `_sistema\herramientas\.venv\Scripts\python.exe _sistema\herramientas\costo.py videos\<id>` (escribe `videos\<id>\costo.json`; lee el registro de sesión del programa que te corre, si lo hay). Si `video.md` tiene `limite_inicio` y `limite_fin` (el % semanal que dio Pablo), se agrega `--limite plan=<p> antes=<limite_inicio> despues=<limite_fin>`, con `<p>` el plan que `_sistema/costos/costos.json` → `cuentas` da para tu modelo. Si la fuente sale `sin_dato` (tu programa no deja registro en la PC) y ves lo que gastaste, vuelve a correrlo con `--declarar modelo=<m> entrada=<n> cache_lectura=<n> cache_escritura=<n> salida=<n>`; si no lo ves, con `--modelo <tu modelo>` sale una estimación a precio de API marcada como tal. No se inventa un número.
4. `videos/<id>/final/REPORTE.md`: una sección "Tiempo y costo" con lo que imprimieron las dos herramientas del paso 3, tal cual (la tabla con la hora de inicio y fin de cada etapa, el total, la línea `Pedido -> aprobado`, el costo con su fuente, por modelo y por etapa, y cada `AVISO`); el video (archivo, formato técnico medido con ffprobe, duración, peso), estilo de edición y estilo de gráficos, material, estructura (de `SCRIPT_LOCK.md`), resultado del QA (B12 y QA narrativo de B08), lo que se corrigió en B11, las tandas de correcciones del cliente si las hubo (A-053: cada `correcciones/cliente-<N>.md`, qué se cambió y de qué versión a cuál; si `video.md` tiene `correcciones_cliente`, cuántas quedan), la música (qué pista se usó, o que el estilo la pide y el video salió sin ella), el b-roll (A-050: de `videos/<id>/broll/broll.json`, cuántos IA de cuántos pedidos y cuántos propios, con el segundo y lo que muestra cada uno, y los créditos de kie.ai gastados con su USD, diciendo si alguno es estimado; sin b-roll: "sin b-roll") y lo que quedó pendiente.
5. Mensaje de fin (CLAUDE.md, modo de ejecución): las rutas de `FINAL.mp4` y de `REPORTE.md` y, si se copió en el paso 2b, la ruta de la copia en la carpeta de entrega del cliente, y nada más.

## Salidas

- `videos/<id>/final/FINAL.mp4` (no va a git), `qa-final.json`, `REPORTE.md`.
- Si `entrega_andres` tiene carpeta: `<entrega_andres>/<id>-<AAAAMMDD-HHMM>.mp4` (A-054).
- Opcional: B13 (portada y textos de publicación), solo si Pablo lo pide.
- Después, y solo cuando Pablo lo pide: `etapas/B14_limpieza/CONTEXT.md` (liberar el espacio del video entregado).

## Revisión

Sin parada nueva (Pablo ya aprobó en B11).

## Medido

- 2026-10-01, `pbravo-cambio-paradigma-reel`: FINAL.mp4 = candidato de la ronda 2 de B11 (mismo hash), 59,9 s, 75 MB; `_sistema\herramientas\qa_final.py` 76/76 en ~10 s.
- 2026-11-05, A-054: la búsqueda por hash de B01 paso 8, corrida en la PC con tres materiales reales bajados de WhatsApp: Jeison Quintana → `p56926311008`, Centro Integral LyB Arica → `p56942643629`, Amalia Luna → `p56961450908` (Pilates + Ballet + Barré; por nombre no aparecía). Los 3 clips de Jeison tienen el mismo MD5 que sus archivos en `material/`. La copia del paso 2b, con un video real (`podologia-angie-reel`, corrección del cliente): quedó `podologia-angie-reel-20261105-2325.mp4` en su carpeta de entrega y el agente de ventas se lo envió 2 minutos después.
- 2026-10-01, prueba de punta a punta (auditoría): `Copy-Item` a `final\FINAL.mp4` falla si no existe la carpeta `final`; creada, mismo hash y `qa-final.json` con `ok` en `true`.
