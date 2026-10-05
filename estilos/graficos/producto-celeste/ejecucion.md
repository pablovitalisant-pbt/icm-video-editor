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

## U02 (2026-10-04): los cinco ejemplos y el catálogo, con el movimiento de §7

Pedido de Pablo: "sus ejemplos y su catálogo siguen con el movimiento anterior. Rehazlos con el movimiento que ya dice la sección 7 de su DESIGN.md". `DESIGN.md` no se tocó: §7 ya decía el movimiento (A-033). Se reescribieron los cinco ejemplos y se rehízo el catálogo.

- Decisión: el bloque A (estilo de edición) no se ejecutó. El pedido nombra el estilo de gráficos y su §7; no hay referencia nueva ni elección de estilo de edición pendiente.
- Decisión: `index.motion.json` queda como está. Sus `appearsBy` dan 0,25 s para que el golpe se vea, y con la opacidad de 2 cuadros (0,066 s) más el resorte cada golpe ya está visible mucho antes. No hizo falta mover ningún plazo (el `check` dio `"ok": true`).
- Decisión: la entrada de cada elemento son **dos** `tl.fromTo`: uno de la opacidad en 2 cuadros y otro del movimiento con `Resortes.hacia`. El motor pide que la opacidad no entre sola; el resorte solo, sin el de opacidad, dejaría al elemento apareciendo de golpe. Van en la misma posición y con propiedades distintas (opacidad / transform), así que el estado de reposo antes de la entrada queda con opacidad 0: el elemento no se ve hasta que le toca.
- Problema de herramientas: `lint` marca 12 avisos `gsap_repeated_fromto_without_baseline` (los dos `fromTo` del mismo elemento, 0 errores). Se probó poner `immediateRender: false` dentro de las variables de `Resortes.hacia(...)`, como hace la demo `t8` del motor; el aviso sigue porque el revisor lee el texto y no entra en la llamada. Se dejan: no hay error, la demo del propio motor también los lleva, y el estado de reposo resultante es el correcto (no se ve nada antes de la entrada).
- Decisión: `index.html` de los ejemplos no se tocó. Su línea de tiempo `main` no usa resortes, así que no se le agregó el enlace a `estilo/vendor/resortes.js` (cada ejemplo sí lo tiene).
- Decisión: en e5 la frase se escribe letra por letra desde la caja vacía (antes la frase ya estaba escrita y la caja aparecía después). Con el movimiento de §7 el orden correcto es: entra la caja, y adentro se escribe.
- Decisión: `antes.mp4` y `antes.jpg` se guardaron de la vuelta anterior (2026-10-03 23:27) y se conservan. El cambio de esta vuelta es de movimiento y una hoja de cuadros fijos no lo puede mostrar, así que además de `antes-despues.jpg` (el que pide el paso 5) se armó `antes-despues.mp4`, los dos catálogos uno al lado del otro, para que se vea el movimiento viejo y el nuevo al mismo tiempo.
- Lo que sobra no se borra (A-020): quedan `catalogo/cuadros-v2/`, `catalogo/cuadros-todos/`, `catalogo/check-solo.json`, las cinco `catalogo/cuadros-e<n>/` de la vuelta anterior, ya superadas por las de esta vuelta, y `catalogo/comprobar.jpg` (un cuadro del `antes-despues.mp4`, sacado para revisarlo).
- Chequeo propio, todo en verde: `lint` 0 errores (12 avisos), `revisar_kit.py` `OK` (6 archivos, 6 variables y 27 clases del kit, 8 pictogramas), `check` `"ok": true` (contraste 14/14, sin hallazgos de disposición ni de movimiento), render de 27 s en 145 s, hoja de 15 cuadros mirada y seis tiras de movimiento miradas contra §7 y `REVISAR.md` 13 y 15.
