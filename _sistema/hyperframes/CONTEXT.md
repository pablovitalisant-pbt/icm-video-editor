# HyperFrames — motor de las piezas de los estilos de gráficos (A-022)

Convierte una página HTML (con animación GSAP) en video, cuadro a cuadro, con Chrome sin pantalla y FFmpeg. Aquí se usa para renderizar los gráficos como una capa transparente que después se pone sobre el video.

Por ahora este archivo solo tiene lo medido. El contrato completo (entradas, proceso, salidas) se escribe con la reestructura de A-022; hasta entonces ninguna etapa lo usa.

Documentación en disco, sin red: `_sistema/hyperframes/node_modules/hyperframes/dist/docs/` (composiciones, atributos, GSAP, render) y `dist/skills/` (guías de trabajo; se leen como texto, no hace falta instalarlas como skills).

## Medido

- 2026-10-03, instalación: `Set-Location _sistema\hyperframes; npm install` (deja `hyperframes` 0.8.114, licencia Apache-2.0, y `gsap` 3.15.0, licencia estándar sin costo de gsap.com; 8 s). `npx hyperframes doctor`: Node 22.20.0, FFmpeg 8.1.1 y Chrome sin pantalla, bien; fallan solo los opcionales que no se usan (whisper-cpp, voz, música, Docker). Antes de cada comando, `$env:HYPERFRAMES_NO_UPDATE_CHECK = "1"` para que no se actualice solo.
- 2026-10-03, prueba `_sistema/hyperframes/medicion/` (1080 × 1920, 8 s, dos tarjetas): desde esa carpeta, `npx hyperframes lint` (0 errores), `npx hyperframes render --format webm --output renders\overlay.webm` → WebM VP9 con transparencia real (`ALPHA_MODE=1`), 240 cuadros, 234 KB, 30,6 s (preparar 7,6; capturar 12,8; codificar 8,9). Lanzado con `_sistema\herramientas\fondo.ps1`.
- Exacto al cuadro: una pieza con `data-start="1"` y `data-duration="2.5"` aparece en el cuadro 30 (el 29 está vacío) y su último cuadro es el 104; otra con `data-start="4"`, en el 120.
- Una pieza es un archivo `compositions/<id>.html`: todo dentro de `<template>`, raíz con `data-composition-id="<id>"`, una línea de tiempo GSAP en pausa registrada en `window.__timelines["<id>"]`. El contenido le llega por `data-variable-values` del elemento que la monta en `index.html` y lo lee con `window.__hyperframes.getVariables()`: probado (texto y colores).
- Sin red al renderizar: GSAP copiado a `vendor/gsap.min.js` y la tipografía de la marca como archivo local con `@font-face`; las rutas dentro de una pieza se escriben respecto de `index.html`.
- Poner la capa sobre el video: `ffmpeg -i <video.mp4> -c:v libvpx-vp9 -i <overlay.webm> -filter_complex "[0:v]fps=30[b];[b][1:v]overlay=0:0:format=auto:shortest=1[v]" -map "[v]" -map 0:a? -c:v libx264 -crf 18 -pix_fmt yuv420p -c:a aac <salida.mp4>`. El `-c:v libvpx-vp9` antes de la capa es obligatorio: el decodificador `vp9` por defecto pierde la transparencia. 8 s en 5 s.
- Controles: `npx hyperframes check --json` (errores de la página, texto que se sale o se pisa, contraste; 12 s) y `npx hyperframes snapshot . --at 1.5,4.5 --output renders\snapshots` (cuadros sueltos más `contact-sheet.jpg`; 7 s).
- Sin medir todavía: un reel entero (por los tiempos de arriba, unos 3 min por 60 s), piezas con SVG, canvas o WebGL, y el control de la cara contra la transparencia de la capa.
