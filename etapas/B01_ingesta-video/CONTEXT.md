# B01_ingesta-video — abrir un video: material, estilos y formato

Un solo trabajo: dejar armada la carpeta de un video nuevo con su identificador, sus dos estilos (edición y gráficos, A-022) y el formato elegidos y el inventario técnico de su material, sin tocar los originales (v2 §10 pasos 25-26; C-2, C-5; A-011, A-013). Sale `videos/<id>/`.

## Entradas

- Lo que pide Pablo: carpeta (o archivos) del material y, si los dice, estilo de edición, estilo de gráficos, formato (`reel` o `largo`) y qué parte se edita (todo, un tramo descrito o un tramo del guion). Lo que no diga: valores por defecto (modo de ejecución de CLAUDE.md, A-020).
- El estilo de edición: `estilos/edicion/<edicion>/` con `style-system.json` (A08 hecho). Si no existe o le falta A08, se crea o se termina primero (bloque A).
- El estilo de gráficos: `estilos/graficos/<graficos>/` con `DESIGN.md`, `kit/` y fecha en `aprobado` de su `estilo.md` (G02 hecho). Si no existe, se crea primero (bloque G).
- El perfil del formato: `_sistema/formatos/<formato>.md`. Si no existe, se escribe antes (como en A07 paso 4).

## Proceso

1. Identificador (C-2): `<proyecto>-<tema corto>-<formato>`, minúsculas sin tildes y con guiones (ej. `pbravo-cambio-paradigma-reel`). Si `videos/<id>/` ya existe, agregar `-2`, `-3`...
2. Inventario, desde la raíz del ICM: `_sistema\herramientas\.venv\Scripts\python.exe _sistema\herramientas\inventario.py "<carpeta del material>" videos\<id>\ingesta\inventario.json`. Imprime solo el resumen; los avisos se leen aparte, sin volcar el JSON entero: `(Get-Content videos\<id>\ingesta\inventario.json -Raw | ConvertFrom-Json).avisos`.
3. Elegir el video principal (el raw): el que nombró Pablo; si no lo nombró y hay más de uno, sin preguntar: el que se llama `raw` (o empieza así); si ninguno, el más largo con audio que no sea otra edición del mismo contenido (mirar duración y orientación en el inventario). Anotar la elección en `ejecucion.md` y en el "Decidí yo" de la parada de B05. Los demás videos, imágenes y documentos quedan anotados como material de apoyo (b-roll, láminas, guion).
4. Ficha del video principal con tabla de cuadros: `_sistema\herramientas\.venv\Scripts\python.exe _sistema\herramientas\tecnico.py "<raw>" videos\<id>\ingesta\raw-tecnico.json` (escribe además `raw-tecnico.frames.csv` si es VFR; ese CSV no va a git).
5. Varias cámaras o audio grabado aparte (avisos del inventario, C-5): se sincronizan antes de transcribir. Todavía no hay herramienta: dentro de un pedido de edición es un bloqueo (modo de ejecución de CLAUDE.md, A-020); construyendo el ICM, slice PBT-IA (correlación del audio) y su línea aquí.
6. Escribir `videos/<id>/video.md`: id, fecha, idioma (lo usa B02), `estilo_edicion` (slug), `estilo_graficos` (slug), `marca` (la de `estilo.md` del estilo de edición: `marcas/<dueño>`), formato, carpeta del material (ruta absoluta), video principal, material de apoyo con su uso posible, qué parte se edita, y lo que los avisos obligan a tener en cuenta (VFR, rotación, sonoridad baja).

## Salidas

- `videos/<id>/video.md`.
- `videos/<id>/ingesta/inventario.json`, `raw-tecnico.json` (y `raw-tecnico.frames.csv` si es VFR).
- Sigue B02 (transcripción del raw).

## Revisión

Sin parada de Pablo. El agente chequea que los dos estilos y el perfil existen y que la ficha del video principal coincide con lo que se ve (orientación, duración).

## Medido

- 2026-09-30, `pbravo-cambio-paradigma-reel`: inventario de la carpeta del piloto en ~35 s (2 videos, 21 láminas PNG 1920 × 1080, 4 documentos); `raw.mp4` 1741 s, 1080 × 1920 por rotación 90, VFR (52.248 cuadros, 30,004 fps de promedio), audio AAC mono 48 kHz, −29,1 LUFS; la ficha con tabla de cuadros (`_sistema\herramientas\tecnico.py`): 11 s.
- 2026-10-01, prueba de punta a punta (auditoría), mismo material que el piloto con otro id: inventario 19 s, ficha 14 s. `_sistema\herramientas\inventario.py` imprime solo el resumen: los 3 avisos (VFR, rotación, dos videos) estaban solo en el JSON.
