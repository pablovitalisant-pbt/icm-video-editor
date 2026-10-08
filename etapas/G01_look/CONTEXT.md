# G01_look — de una referencia a la gramática de un estilo de gráficos

Un solo trabajo: con la fuente del look que da Pablo (una imagen, un video, un enlace o una descripción), dejar el estilo de gráficos escrito para el motor de A-039: la referencia guardada y su gramática en `guia.md`. Se toma la gramática de la fuente, nunca su contenido.

## Entradas

- La fuente del pedido (imagen, video, enlace de Refero Styles o descripción de Pablo).
- `marcas/<dueño>/marca.json` y `marcas/<dueño>/fuentes/` (letras disponibles).
- `estilos/graficos/liquid-glass/guia.md`: cómo se escribe una guía (forma, no contenido).
- `_sistema/motor/CONTEXT.md`: qué puede dibujar el motor (la persona entera, desenfocada, recortada; texto, formas, imágenes).

## Proceso

1. Nombre y carpeta: slug en minúsculas con guiones; `New-Item -ItemType Directory -Force estilos\graficos\<slug>\referencia`.
2. La referencia, en `referencia/`: una imagen se copia; de un video, un cuadro cada 0,5 s en una hoja (`ffmpeg -v error -y -i <video> -vf "fps=2,scale=270:-2,tile=6x5" -frames:v 1 estilos\graficos\<slug>\referencia\hoja.png`) y los cuadros que mejor muestran el look; de un enlace, la imagen o la captura de la página (`Invoke-WebRequest -UseBasicParsing -Uri <url> -OutFile ...`); de una descripción, el texto en `referencia/pedido.md`.
3. Mirar la referencia entera.
4. `estilos/graficos/<slug>/guia.md`: la gramática en 8 puntos como máximo (la forma de la de `liquid-glass`): el material de las piezas, el fondo, el acento con sus colores en hex sacados de la referencia, las letras (de la marca si la referencia no dice otras), cómo se arma una pieza, los íconos, el aire y el movimiento con resortes.
5. `estilos/graficos/<slug>/estilo.md` (la forma del de `liquid-glass`: `nombre`, `slug`, `origen`, `motor: seek`, `fuentes`, `creado`; `aprobado` lo pone G02) y `CAMBIOS.md` con la línea de creación.

## Salidas

- `estilos/graficos/<slug>/`: `referencia/`, `guia.md`, `estilo.md`, `CAMBIOS.md`.
- Sigue G02 (muestra).

## Revisión

Sin parada (A-027). Chequeo propio: `guia.md` tiene colores en hex, letras que existen en la carpeta de fuentes y nada copiado del contenido de la referencia.

## Medido

- Hasta el 2026-10-08 esta etapa trabajaba con el motor HyperFrames (kit, ejemplos, catálogo); el texto está en la historia de git. Desde A-039 los estilos se escriben para `_sistema/motor/`.

- 2026-10-03, `stickers-pastel` (un agente solo, desde un enlace de Refero Styles): WebFetch devolvió el sistema completo como relevamiento, no textual ("I can't reproduce the page verbatim..."), con los 11 colores, las 2 tipografías con sus reemplazos, radios, componentes y reglas; agregar `.md` a la URL no sirve (devuelve la navegación). `DESIGN.md` de 12,6 KB con las 9 secciones: adaptó solo, y bien, lo que la web no trae para video (bordes de 1 px a 5-8 px, mínimos de letra, máximo de 3 colores por pantalla, movimiento de rebote). Las dos tipografías de la fuente eran de pago: quedaron Bowlby One e Inter, las que la propia fuente nombra como reemplazo.
