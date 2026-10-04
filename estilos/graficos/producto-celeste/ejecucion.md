# Ejecución — estilo de gráficos "Producto Celeste"

Pedido de Pablo (2026-10-03): "Estilo de edición y de animaciones: https://www.youtube.com/shorts/wSZOGKzo3qE". El estilo de gráficos sale del mismo video (fuente tipo b: video de referencia visual).

## G01

- Decisión: nombre "Producto Celeste" (slug `producto-celeste`), por el look, no por el canal.
- Decisión: colores propios de la fuente (Pablo no pidió los de la marca).
- Decisión: fondo de gráfico liso (#D6E4FC) en vez del degradado de la fuente: `qa_graficos.py` mide el contenido contra el color del fondo.
- Decisión: tipografía Manrope (la de la fuente no se identificó; Manrope existe en google/fonts, OFL, eje wght 200-800 medido).
- Decisión: las capturas de producto de la fuente no se traen; las cosas se dibujan con pictogramas dentro de fichas tipo ícono de app.
- La hoja de contacto se sacó entera en una imagen (`fuente/hoja-01.jpg`, 15 cuadros); colores medidos con `fuente/medir.py` y `fuente/medir2.py`.

## G02

- Cinco ejemplos escritos y mirados juntos en una hoja (`catalogo/cuadros-todos/`), no uno por uno: `lint` 0 errores, `revisar_kit.py` OK, `check` con `"ok": true` (64 s), render de 27 s en 83 s.
- e2 y e4 van con panel (fondo celeste hasta y 960), como se van a usar con el estilo de edición de pantalla partida; e1, e3 y e5 son tarjetas sobre el video.

## G02, segunda vuelta (Pablo no aprobó la primera)

- Kit, DESIGN.md y ejemplos rehechos con las piezas y fondos de la fuente. `check`: una superposición chip/cifra en e1 (más aire), un golpe con el plazo mal puesto en `index.motion.json` y contraste 2,87:1 en la píldora de acento (fondo liso en vez de degradado): corregidos.
- Problema de herramientas: `String.Replace` + `Set-Content` desde la consola no cambió los archivos (tres veces); los cambios se hicieron con la herramienta de edición de archivos.
- Aviso para B10b: `qa_graficos.py` mide contra un fondo liso; con los fondos con degradado de este estilo puede dar fallas falsas en `zona_segura` y `tamano`.
