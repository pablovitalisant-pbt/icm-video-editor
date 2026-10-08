# G02_kit-y-catalogo — la muestra del estilo de gráficos

Un solo trabajo: comprobar que la guía de un estilo de gráficos se puede dibujar con el motor y se parece a su referencia: una muestra de tres piezas renderizada en cuadros sueltos. Cuando pasa, el estilo queda aprobado (A-027).

## Entradas

- `estilos/graficos/<slug>/guia.md`, `estilo.md` y las imágenes de `referencia/` (G01).
- `_sistema/motor/CONTEXT.md`, `_sistema/graficos/DIRIGIR.md` ("Lo único fijo") y `_sistema/muestras/CONTEXT.md` (la persona de muestra).

## Proceso

1. `estilos/graficos/<slug>/muestra/index.html` (motor de `_sistema/motor/CONTEXT.md`): la persona de muestra entera de fondo (`await fondo(t)`, `_sistema/muestras/CONTEXT.md`) y encima tres piezas del estilo en 6 s, una cada 2 s, cada una con lo que haría en un video: una palabra clave, un dato con su número y la identificación de quien habla. Textos de ejemplo neutros. Las piezas se componen como en un video de verdad (`_sistema/graficos/DIRIGIR.md`): no tapan ojos ni boca, respetan la zona segura, el texto principal de 56 px o más y ninguno de menos de 36 px, y no dejan media pantalla vacía. Si la guía dice que el estilo cubre la pantalla (un fondo propio), la persona igual se ve: recortada, en una ventana o en una parte del cuadro.
2. Cuadros sueltos sobre la persona: `node _sistema\motor\render.mjs estilos\graficos\<slug>\muestra --fondo _sistema\muestras\persona.mp4 --cuadros 1,3,5 --hoja estilos\graficos\<slug>\muestra\hoja.png`.
3. Mirar la hoja junto a las fuentes de `referencia/`: ¿es el mismo look?, ¿cada texto se lee sobre la persona y el librero de fondo, desde un teléfono?, ¿cumple "Lo único fijo" de `DIRIGIR.md`?, ¿la persona se ve? Lo que no, se arregla en `guia.md` (si la regla está mal: por ejemplo, texto oscuro sin una base que lo separe del fondo) o en la muestra, y se vuelve al paso 2. Tres vueltas como máximo.
4. Con la hoja bien: `aprobado: <fecha> (muestra de G02, sin parada: A-027)` en `estilo.md` (si ya tenía una fecha, se reemplaza).
## Salidas

- `estilos/graficos/<slug>/muestra/index.html` y `muestra/hoja.png`; `estilo.md` con `aprobado`.
- Si el pedido era solo crear el estilo: mensaje `FIN` con las rutas de `guia.md` y `muestra/hoja.png`.

## Revisión

Sin parada (A-027). Chequeo propio: la hoja existe, está dibujada sobre la persona de muestra, cada texto se lee sobre ella, se parece a la referencia y no tiene nada de lo prohibido en `_sistema/graficos/DIRIGIR.md`.

## Medido

- Hasta el 2026-10-08 esta etapa trabajaba con el motor HyperFrames (kit, ejemplos, catálogo); el texto está en la historia de git. Desde A-039 los estilos se escriben para `_sistema/motor/`.

- 2026-10-03, `stickers-pastel` (un agente solo, G01 + G02 en 15 min, 105 turnos): kit con Bowlby One e Inter bajadas de google/fonts, `base.css` de 3,7 KB; cinco ejemplos de 3,7 a 6,3 KB cada uno; mirar cada uno con `snapshot` antes del siguiente lo hizo (dos vueltas en `e4` y `e5`); `lint` sin errores; capa de 27 s (1,9 MB) y catálogo.
- 2026-10-03: el primer catálogo se puso sobre un video de una persona y los ejemplos, que van en zonas fijas, le taparon la boca y los ojos. Por eso el catálogo va sobre fondo liso (paso 5).
- 2026-10-03: los primeros ejemplos salieron como láminas de presentación: renglones de texto con íconos de ~90 px y rótulos como "COMPARACIÓN" y "TRES PASOS". De ahí los tamaños mínimos de dibujo de `DESIGN.md` §5 y los puntos 3 y 11 de `_sistema/graficos/REVISAR.md`.
- 2026-10-08, siete estilos (los seis creados ese dia y `liquid-glass`) con la muestra hecha de nuevo sobre la persona de muestra, un agente por estilo, 3 a 5 min cada uno: el collage dejo de tapar a la persona (la pone en recortes de papel), el isometrico la pone en una ventana arriba y las piezas abajo, la cinetica corre a la persona a un lado para el rotulo. Sin persona detras, las seis muestras de antes se habian aprobado con texto chico y un papel que tapaba todo.
