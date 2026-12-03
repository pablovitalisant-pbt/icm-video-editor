# U02_actualizar-graficos — cambiar el look de un estilo de gráficos sin editar ningún video

Un solo trabajo: aplicar al estilo de gráficos el cambio que pide Pablo (colores, letras, formas, movimiento), mostrárselo en la muestra y anotarlo (A-022).

## Entradas

- El pedido de Pablo.
- `estilos/graficos/<slug>/guia.md`, `estilo.md`, `CAMBIOS.md`, `referencia/` y `muestra/clips/01-muestra.html` (si la muestra es anterior a A-057, `muestra/index.html`: se rehace con G02).
- `_sistema/motor/CONTEXT.md`.

## Proceso

1. Cambiar `guia.md` para que diga lo que pide Pablo, sin tocar lo que no pidió, con "(ajuste de Pablo, <fecha>)" en el punto cambiado. Si Pablo trae una fuente nueva (una imagen, un video, un enlace), no es de aquí: `etapas/G01_look/CONTEXT.md`, "Agregar fuentes".
2. Ajustar la muestra al cambio y sacar la hoja: los pasos 2 a 5 de `etapas/G02_kit-y-catalogo/CONTEXT.md`.
3. Parada de Pablo (mensaje de parada de `CLAUDE.md`): "Mirar" la hoja de la muestra y `guia.md`; pregunta si queda así.
4. Con su sí: una línea en `ajustes.md` (A-040; si no existe, se crea con el encabezado `# Ajustes de Pablo — <nombre del estilo>` y la línea `Mandan sobre lo que digan las fuentes. G01 los vuelve a aplicar cuando se agregan fuentes.`): `AAAA-MM-DD · punto <n> de guia.md · <lo que dice ahora>`; si reemplaza a un ajuste anterior sobre lo mismo, se reemplaza esa línea. Y una línea en `CAMBIOS.md` (fecha, qué, por qué) y `aprobado` con la fecha en `estilo.md`.

## Salidas

- `estilos/graficos/<slug>/guia.md`, `muestra/`, `ajustes.md`, `CAMBIOS.md`, `estilo.md`.
- Los videos ya hechos no cambian; el siguiente video usa el estilo nuevo.

## Revisión

Parada de Pablo en el paso 3.

## Medido

- Hasta el 2026-10-08 esta etapa trabajaba con el motor HyperFrames (kit, ejemplos, catálogo); el texto está en la historia de git. Desde A-039 los estilos se escriben para `_sistema/motor/`.

- 2026-10-03, `stickers-pastel` (un agente solo, entrando por CLAUDE.md con el pedido en palabras: "parece una presentación de diapositivas... que los dibujos sean los protagonistas... saca los rótulos..."): 12,6 min, 89 turnos. Cambió primero `DESIGN.md` (§4 a §8: giros de −12° a +12°, superposición de 20 px, dibujo de 300 px si va solo y 200 si va en serie, 1 a 3 palabras por gráfico), después los cinco ejemplos, y volvió a controlar y renderizar; dejó `antes-despues.jpg` y la línea en `CAMBIOS.md`. El cambio se ve: de renglones con íconos de ~90 px a calcomanías torcidas y superpuestas con el dibujo al centro. No ejecutó ninguna otra etapa.
- 2026-10-03: `check` encontró dos cosas en esa vuelta: un número que se pisaba con una píldora (real) y un contraste 1:1 en un texto angosto y girado (falso: ver "Leer los hallazgos de check" en `_sistema/hyperframes/CONTEXT.md`).
- 2026-10-03: el pedido de esa prueba se escribió con las palabras del reclamo de Pablo sobre los gráficos (A-023); Pablo no vio todavía ese catálogo.
- 2026-10-04, pedido de movimiento ("sus ejemplos y su catálogo siguen con el movimiento anterior; rehazlos con el movimiento de la sección 7") sobre `stickers-pastel` y `producto-celeste`, un agente cada uno y los dos a la vez: 15 y 14 min hasta la parada, con los controles del paso 4 en verde, los cinco ejemplos de cada estilo con resortes, opacidad en 2 cuadros y reposo. La hoja de cuadros fijos no mostraba el cambio: un agente armó por su cuenta el video lado a lado y el otro no; por eso los pasos 2 y 5 ahora lo piden. Pablo no vio todavía esos catálogos.
