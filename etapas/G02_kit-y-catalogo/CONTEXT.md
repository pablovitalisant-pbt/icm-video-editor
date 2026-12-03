# G02_kit-y-catalogo — la muestra del estilo de gráficos

Un solo trabajo: comprobar que un estilo de gráficos se ve bien en la forma en que el ICM hace los gráficos desde A-056, cutaways de motion-broll a pantalla completa: una muestra de un clip de 6 s con los colores, las letras y el tono del estilo, mirada en cuadros sueltos. Cuando pasa, el estilo queda aprobado (A-027).

## Entradas

- `estilos/graficos/<slug>/guia.md`, `estilo.md` y las imágenes de `referencia/` (G01). Del estilo se usan los colores, las letras y el tono; la gramática de movimiento es la de motion-broll.
- La herramienta: `_sistema\herramientas\.venv\Scripts\python.exe _sistema\herramientas\kit.py --ruta motion-broll` da su carpeta (`<MB>`): su `SKILL.md` ("Style defaults", "Gotchas"), `reference/engine-api.md` y `examples/opus-aoe2/` (la vara de calidad).
- `etapas/B10b_graficos/CONTEXT.md`, paso 5 (las reglas del ICM para los clips).

## Proceso

1. `_sistema\herramientas\.venv\Scripts\python.exe _sistema\herramientas\kit.py --verificar`. Si no da `OK`: BLOQUEO G02 con lo que dice.
2. Las letras del estilo (las de `estilo.md`, en `_sistema/fuentes/`) en `estilos/graficos/<slug>/muestra/marca.css` (`@font-face` y las clases), como en el paso 4 de B10b.
3. `estilos/graficos/<slug>/muestra/clips/01-muestra.html`: un clip vertical de 1080 × 1920 y 6 s según `reference/engine-api.md`, con tres estados, uno cada 2 s, que son lo que el estilo haría en un video: una palabra clave, un dato con su número y un paso de un proceso. Textos de ejemplo neutros (sin marcas ni personas reales). Los colores y las letras del estilo; el resto, las reglas del paso 5 de B10b (márgenes, ninguna pieza chica sola en el vacío, texto principal de 90 px o más y ninguno de menos de 40).
4. Armar y mirar: `python <MB>\engine\build.py estilos\graficos\<slug>\muestra\dist estilos\graficos\<slug>\muestra\clips\01-muestra.html --css estilos\graficos\<slug>\muestra\marca.css` (con el Python del entorno del ICM) y `node <MB>\engine\beats.js estilos\graficos\<slug>\muestra\dist\01-muestra.html estilos\graficos\<slug>\muestra\hoja.png 1 3 5` (con `NODE_PATH=<MB>\node_modules`).
5. Mirar la hoja junto a las fuentes de `referencia/`: ¿son los colores y las letras del estilo?, ¿se lee desde un teléfono?, ¿cumple las reglas del paso 5 de B10b? Lo que no, se arregla en `guia.md` (si la regla de color o de letra está mal) o en el clip, y se vuelve al paso 4. Tres vueltas como máximo.
6. Con la hoja bien: `aprobado: <fecha> (muestra de G02, sin parada: A-027)` en `estilo.md` (si ya tenía una fecha, se reemplaza).

## Salidas

- `estilos/graficos/<slug>/muestra/`: `marca.css`, `clips/01-muestra.html`, `hoja.png` (`dist/` no va a git); `estilo.md` con `aprobado`.
- Si el pedido era solo crear el estilo: mensaje `FIN` con las rutas de `guia.md` y `muestra/hoja.png`.

## Revisión

Sin parada (A-027). Chequeo propio: la hoja existe, tiene los colores y las letras del estilo, se lee y cumple las reglas del paso 5 de B10b.

## Medido

- Hasta el 2026-12-03 (A-039) la muestra se dibujaba con el motor del ICM sobre una persona de muestra (`_sistema/muestras/persona.mp4`) con su recorte y el control de la persona; el texto está en la historia de git. Desde A-056/A-057 los gráficos son cutaways de motion-broll y la muestra no necesita una persona.

- Hasta el 2026-10-08 esta etapa trabajaba con el motor HyperFrames (kit, ejemplos, catálogo); el texto está en la historia de git. Desde A-039 los estilos se escriben para `_sistema/motor/`.

- 2026-10-03, `stickers-pastel` (un agente solo, G01 + G02 en 15 min, 105 turnos): kit con Bowlby One e Inter bajadas de google/fonts, `base.css` de 3,7 KB; cinco ejemplos de 3,7 a 6,3 KB cada uno; mirar cada uno con `snapshot` antes del siguiente lo hizo (dos vueltas en `e4` y `e5`); `lint` sin errores; capa de 27 s (1,9 MB) y catálogo.
- 2026-10-03: el primer catálogo se puso sobre un video de una persona y los ejemplos, que van en zonas fijas, le taparon la boca y los ojos. Por eso el catálogo va sobre fondo liso (paso 5).
- 2026-10-03: los primeros ejemplos salieron como láminas de presentación: renglones de texto con íconos de ~90 px y rótulos como "COMPARACIÓN" y "TRES PASOS". De ahí los tamaños mínimos de dibujo de `DESIGN.md` §5 y los puntos 3 y 11 de `_sistema/graficos/REVISAR.md`.
- 2026-10-08, siete estilos (los seis creados ese dia y `liquid-glass`) con la muestra hecha de nuevo sobre la persona de muestra, un agente por estilo, 3 a 5 min cada uno: el collage dejo de tapar a la persona (la pone en recortes de papel), el isometrico la pone en una ventana arriba y las piezas abajo, la cinetica corre a la persona a un lado para el rotulo. Sin persona detras, las seis muestras de antes se habian aprobado con texto chico y un papel que tapaba todo.
