# G02_kit-y-catalogo — la muestra del estilo de gráficos

Un solo trabajo: comprobar que la guía de un estilo de gráficos se puede dibujar con el motor y se parece a su referencia: una muestra de tres piezas renderizada en cuadros sueltos. Cuando pasa, el estilo queda aprobado (A-027).

## Entradas

- `estilos/graficos/<slug>/guia.md`, `estilo.md` y las imágenes de `referencia/` (G01).
- `_sistema/motor/CONTEXT.md` y `_sistema/graficos/DIRIGIR.md` ("Lo único fijo").

## Proceso

1. `estilos/graficos/<slug>/muestra/index.html` (motor de `_sistema/motor/CONTEXT.md`, sin persona: fondo transparente): tres piezas del estilo en 6 s, una cada 2 s, cada una con lo que haría en un video: una palabra clave, un dato con su número y la identificación de quien habla. Textos de ejemplo neutros.
2. Cuadros sueltos sin persona: `node _sistema\motor\render.mjs estilos\graficos\<slug>\muestra --cuadros 1,3,5 --hoja estilos\graficos\<slug>\muestra\hoja.png`.
3. Mirar la hoja junto a la referencia: ¿es el mismo look?, ¿se lee?, ¿cumple "Lo único fijo"? Lo que no, se arregla en `guia.md` (si la regla está mal) o en la muestra, y se vuelve al paso 2. Tres vueltas como máximo.
4. Con la hoja bien: `aprobado: <fecha> (muestra de G02, sin parada: A-027)` en `estilo.md` (si ya tenía una fecha, porque se agregaron fuentes, se reemplaza).

## Salidas

- `estilos/graficos/<slug>/muestra/index.html` y `muestra/hoja.png`; `estilo.md` con `aprobado`.
- Si el pedido era solo crear el estilo: mensaje `FIN` con las rutas de `guia.md` y `muestra/hoja.png`.

## Revisión

Sin parada (A-027). Chequeo propio: la hoja existe, se parece a la referencia y no tiene nada de lo prohibido en `_sistema/graficos/DIRIGIR.md`.

## Medido

- Hasta el 2026-10-08 esta etapa trabajaba con el motor HyperFrames (kit, ejemplos, catálogo); el texto está en la historia de git. Desde A-039 los estilos se escriben para `_sistema/motor/`.

- 2026-10-03, `stickers-pastel` (un agente solo, G01 + G02 en 15 min, 105 turnos): kit con Bowlby One e Inter bajadas de google/fonts, `base.css` de 3,7 KB; cinco ejemplos de 3,7 a 6,3 KB cada uno; mirar cada uno con `snapshot` antes del siguiente lo hizo (dos vueltas en `e4` y `e5`); `lint` sin errores; capa de 27 s (1,9 MB) y catálogo.
- 2026-10-03: el primer catálogo se puso sobre un video de una persona y los ejemplos, que van en zonas fijas, le taparon la boca y los ojos. Por eso el catálogo va sobre fondo liso (paso 5).
- 2026-10-03: los primeros ejemplos salieron como láminas de presentación: renglones de texto con íconos de ~90 px y rótulos como "COMPARACIÓN" y "TRES PASOS". De ahí los tamaños mínimos de dibujo de `DESIGN.md` §5 y los puntos 3 y 11 de `_sistema/graficos/REVISAR.md`.
