# B01_ingesta-video — abrir un video: material, estilos y formato

Un solo trabajo: dejar armada la carpeta de un video nuevo con su identificador, sus dos estilos (edición y gráficos, A-022) y el formato elegidos y el inventario técnico de su material, sin tocar los originales (v2 §10 pasos 25-26; C-2, C-5; A-011, A-013). Sale `videos/<id>/`.

## Entradas

- Lo que pide Pablo: carpeta (o archivos) del material, el b-roll (cuántos IA; propio: cuántos o `todos`, y su carpeta si no está con el material; A-050) y, si los dice, estilo de edición, estilo de gráficos, formato (`reel` o `largo`) y qué parte se edita (todo, un tramo descrito o un tramo del guion). Lo que no diga: valores por defecto (modo de ejecución de CLAUDE.md, A-020).
- El estilo de edición: `estilos/edicion/<edicion>/`, uno de la lista de edición de `_sistema\herramientas\.venv\Scripts\python.exe _sistema\herramientas\estilos.py --lista` (A08 hecho). Editar un video no crea ni termina estilos (A-040): si no está en la lista, es el bloqueo de inicio de `CONTEXT.md`.
- El estilo de gráficos: `estilos/graficos/<graficos>/`, uno de la lista de gráficos de `_sistema\herramientas\.venv\Scripts\python.exe _sistema\herramientas\estilos.py --lista` (`guia.md`, `motor: seek` y G02 hecho). Si no está en la lista, es el bloqueo de inicio de `CONTEXT.md`.
- El perfil del formato: `_sistema/formatos/<formato>.md`. Si no existe, se escribe antes (como en A07 paso 4).

## Proceso

1. Identificador (C-2): `<proyecto>-<tema corto>-<formato>`, minúsculas sin tildes y con guiones (ej. `pbravo-cambio-paradigma-reel`). Si `videos/<id>/` ya existe, agregar `-2`, `-3`... El tema corto sale del pedido o del material (el nombre del guion o de la carpeta); si la parte que se edita se elige después (B02), el id no se cambia. Con el id, en una llamada (A-049): `_sistema\herramientas\.venv\Scripts\python.exe _sistema\herramientas\tiempos.py videos\<id> pedido --en <hora de la primera instrucción, del paso 1 de "Inicio">` (con `--parada` al final si hubo parada de inicio) y después `_sistema\herramientas\.venv\Scripts\python.exe _sistema\herramientas\tiempos.py videos\<id> inicio B01`. Si el video ya tiene `tiempos.tsv` (se sigue un video a medias), no se anota `pedido`.
2. Inventario, desde la raíz del ICM: `_sistema\herramientas\.venv\Scripts\python.exe _sistema\herramientas\inventario.py "<carpeta del material>" videos\<id>\ingesta\inventario.json`. Imprime solo el resumen; los avisos se leen aparte, sin volcar el JSON entero: `(Get-Content videos\<id>\ingesta\inventario.json -Raw | ConvertFrom-Json).avisos`.
3. Elegir el video principal (el raw): el que nombró Pablo; si no lo nombró y hay más de uno, sin preguntar: el que se llama `raw` (o empieza así); si ninguno, el más largo con audio que no sea otra edición del mismo contenido (mirar duración y orientación en el inventario). Anotar la elección en `ejecucion.md` y en el "Decidí yo" de la parada de B05. Los demás videos, imágenes y documentos quedan anotados como material de apoyo (b-roll, láminas, guion). Si Pablo nombró una carpeta de b-roll propio, también se inventaría (`_sistema\herramientas\.venv\Scripts\python.exe _sistema\herramientas\inventario.py "<carpeta del b-roll>" videos\<id>\ingesta\inventario-broll.json`).
4. Ficha del video principal con tabla de cuadros: `_sistema\herramientas\.venv\Scripts\python.exe _sistema\herramientas\tecnico.py "<raw>" videos\<id>\ingesta\raw-tecnico.json` (escribe además `raw-tecnico.frames.csv` si es VFR; ese CSV no va a git).
5. Varias cámaras o audio grabado aparte (avisos del inventario, C-5): se sincronizan antes de transcribir. Todavía no hay herramienta que lo haga: es un bloqueo (modo de ejecución de CLAUDE.md, A-020). No es este caso, y no bloquea, cuando el otro video es otra edición del mismo contenido (otra duración u orientación, ya montado): se anota como material de apoyo.
6. Escribir `videos/<id>/video.md`: id, fecha, idioma (lo usa B02), `estilo_edicion` (slug), `estilo_graficos` (slug), `marca` (A-043, A-044: la que dijo Pablo en el pedido o en la parada de inicio, `marcas/<dueño>`; si no la nombró, `ninguna`; nunca se supone), `logo` (`si` solo si Pablo lo pidió; si no, `no`), formato, carpeta del material (ruta absoluta), video principal, material de apoyo con su uso posible, `musica` (la ruta de un archivo de música si el material lo trae: un audio que no es la voz del video, por su nombre o porque no dura lo que el video principal; si no, `ninguna`), qué parte se edita, lo que los avisos obligan a tener en cuenta (VFR, rotación, sonoridad baja) `broll_ia` (el número que dio Pablo; 0 si no lo dijo; A-050), `broll_propio` (un número o `todos`; si Pablo no lo dijo, `todos`), `broll_ia_modo` (`texto`, `imagen` o `mixto`, A-051; sin decir: `imagen` si hay carpeta de fotos de referencia, si no `texto`), `broll_referencias` (la carpeta de fotos reales de referencia con sus archivos, uno por renglón con ruta absoluta; `ninguna` si no hay; con `ninguna`, `broll_ia_modo` es `texto`), `broll_clips` (los videos de b-roll propio, uno por renglón con ruta absoluta y duración: los del material de apoyo que no son otra edición del contenido y los de la carpeta de b-roll; `ninguno` si no hay; si `broll_propio` es `todos` y no hay clips, queda en 0) y, si el pedido dijo el % semanal del límite del plan (`CONTEXT.md`, "Inicio" paso 1), `limite_inicio: <n>` (A-049).

7. `narracion` en `video.md` (A-052): `texto` si el pedido dijo que va sin voz; si no, `voz` (B02 la puede cambiar a `texto`). Con `texto` cambian los pasos 3 a 5: ver "Sin voz" abajo.
8. `entrega_andres` en `video.md` (A-054): la carpeta de entrega del cliente en el agente de ventas, para que reciba el video apenas esté. El nombre del negocio es el que dijo Pablo en el pedido o, si no lo dijo, el nombre de la carpeta del material. En una llamada: `$i = Import-Csv -Encoding UTF8 'C:\Users\pablo\Documents\icm-agente-ventas\ventas-reels-pbt\prospectos\_index.csv'; @($i | Where-Object { $_.negocio.Trim() -eq '<nombre>' }).id`. Si sale un solo id: `entrega_andres: C:\Users\pablo\Documents\icm-agente-ventas\ventas-reels-pbt\prospectos\<id>\entregas`. Si sale ninguno o más de uno: `entrega_andres: ninguna`. Se anota en `ejecucion.md` y en el "Decidí yo" de la parada de B05 (con el nombre del negocio), para que Pablo lo corrija ahí si no es.

### Sin voz (`narracion: texto`, A-052)

- No hay video principal: `video.md` lleva `clips`, cada video del material que no es otra edición del contenido, uno por renglón con ruta absoluta, duración, tamaño como se ve y si tiene audio (del inventario). Ficha de cada uno: `_sistema\herramientas\.venv\Scripts\python.exe _sistema\herramientas\tecnico.py "<clip>" videos\<id>\ingesta\clip-<n>-tecnico.json`. `video principal: ninguno`.
- Un clip apaisado (más ancho que alto como se ve): no cubierto (el reencuadre elige a quien habla). Bloqueo con el mensaje de CLAUDE.md, nombrando el clip.
- La música es obligatoria: `musica:` tiene que ser un archivo de audio del material (o la ruta que dio Pablo). Si no hay, parada con el mensaje de CLAUDE.md: `PARADA B01: un video sin voz necesita la pista de música` / `Pregunta: ¿qué pista uso? Déjala en <carpeta del material> y dime "listo"` (con el carácter que pide `EDITING_STYLE.md` §10 del estilo). Sin pista no se sigue.
- Ficha de la pista: `_sistema\herramientas\.venv\Scripts\python.exe _sistema\herramientas\tecnico.py "<pista>" videos\<id>\ingesta\musica-tecnico.json`.

## Salidas

- `videos/<id>/video.md`.
- `videos/<id>/ingesta/inventario.json`, `raw-tecnico.json` (y `raw-tecnico.frames.csv` si es VFR).
- Sigue B02 (transcripción del raw).

## Revisión

Sin parada de Pablo. El agente chequea que los dos estilos y el perfil existen y que la ficha del video principal coincide con lo que se ve (orientación, duración).

## Medido

- 2026-09-30, `pbravo-cambio-paradigma-reel`: inventario de la carpeta del piloto en ~35 s (2 videos, 21 láminas PNG 1920 × 1080, 4 documentos); `raw.mp4` 1741 s, 1080 × 1920 por rotación 90, VFR (52.248 cuadros, 30,004 fps de promedio), audio AAC mono 48 kHz, −29,1 LUFS; la ficha con tabla de cuadros (`_sistema\herramientas\tecnico.py`): 11 s.
- 2026-10-01, prueba de punta a punta (auditoría), mismo material que el piloto con otro id: inventario 19 s, ficha 14 s. `_sistema\herramientas\inventario.py` imprime solo el resumen: los 3 avisos (VFR, rotación, dos videos) estaban solo en el JSON.
- 2026-10-03, prueba de B01 con los dos estilos (un agente solo, pedido sin referencia ni estilos: "edita un reel con el material de <carpeta>"): 3,9 min, 30 turnos. Eligió por la tabla de CLAUDE.md el estilo de edición `servicios-digitales-pbt` (el único con fecha en `aprobado`), el estilo de gráficos `stickers-pastel` y la marca del estilo de edición; `video.md` con los campos nuevos.
