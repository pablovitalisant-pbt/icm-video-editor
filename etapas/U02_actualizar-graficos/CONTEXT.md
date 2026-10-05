# U02_actualizar-graficos — cambiar un estilo de gráficos sin editar ningún video

Un solo trabajo: aplicar a un estilo de gráficos lo que Pablo pide (agregar, cambiar o quitar algo del look o del movimiento), mostrarle el antes y el después y dejarlo anotado (A-022). No se ejecuta ninguna otra etapa.

## Entradas

- El pedido de Pablo, en sus palabras. Puede traer notas por tiempo sobre un video ("0:42 — la tarjeta entra muy lento"): cada nota se ubica en `videos/<id>/graficos/paquetes.json` (qué gráfico está en ese segundo) para ver a qué regla del estilo se refiere.
- El estilo: `estilos/graficos/<slug>/` (`DESIGN.md`, `kit/base.css`, `ejemplos/`, `CAMBIOS.md`).
- `_sistema/hyperframes/CONTEXT.md` (comandos y reglas) y `_sistema/graficos/REVISAR.md`.
- NO cargar: estilos de edición, otras etapas.

## Proceso

1. Entender el pedido y decir a qué pertenece. Si es de un solo gráfico de un solo video (ese dibujo, ese texto, ese momento), no es del estilo: se corrige en ese video (`etapas/B10b_graficos/CONTEXT.md`). Si vale para todos los gráficos que se hagan de ahora en adelante, es del estilo y sigue aquí:

   | El pedido habla de | Se cambia en `DESIGN.md` | Y después en |
   |---|---|---|
   | colores, contraste | §2 | variables de `kit/base.css` |
   | letra: familia, grosor, tamaño | §3 | `kit/base.css` (y `kit/fuentes/` si cambia la familia) |
   | formas: bordes, radios, sombras, giros | §4 | clases de `kit/base.css` |
   | cómo son los dibujos e íconos | §5 | los ejemplos que tengan dibujos |
   | dónde va y cuánto ocupa | §6 | los ejemplos |
   | cómo entra, se destaca o sale algo; velocidad | §7 | los ejemplos |
   | algo que hay que hacer siempre o nunca | §8 | los ejemplos que lo incumplan |
   | sumar un ejemplo de otro tipo de gráfico, o quitar uno | — | `ejemplos/` |

2. Guardar el antes: `Copy-Item estilos\graficos\<slug>\catalogo\hoja.jpg estilos\graficos\<slug>\catalogo\antes.jpg -Force`; si el pedido es de movimiento (§7), también el video: `Copy-Item estilos\graficos\<slug>\catalogo\catalogo.mp4 estilos\graficos\<slug>\catalogo\antes.mp4 -Force` (si no hay `hoja.jpg`, hacer primero los pasos 5 y 6 de `etapas/G02_kit-y-catalogo/CONTEXT.md`).
3. Si el pedido no trae cantidad ("más grande", "más rápido"), se elige un paso que se note (tamaños: 30 % o más; tiempos: 20 %) y el valor de antes y el de después van en el "Decidí yo" de la parada. Aplicar el cambio, siempre en este orden: primero `DESIGN.md` (es lo que manda), después `kit/base.css`, después los ejemplos afectados. Nada se cambia en un ejemplo sin que la regla esté en `DESIGN.md`. Si se tocó el kit: `Copy-Item estilos\graficos\<slug>\kit\* estilos\graficos\<slug>\ejemplos\estilo\ -Recurse -Force`. Y siempre, antes de tocar un ejemplo, los pictogramas al día: `Copy-Item _sistema\hyperframes\iconos estilos\graficos\<slug>\ejemplos\iconos -Recurse -Force` (esa carpeta no va a git: un estilo recién clonado o anterior al 2026-10-03 no la tiene).
4. Volver a controlar y a renderizar el catálogo: pasos 4, 5 y 6 de `etapas/G02_kit-y-catalogo/CONTEXT.md`.
5. Antes y después lado a lado: `ffmpeg -v error -y -i estilos\graficos\<slug>\catalogo\antes.jpg -i estilos\graficos\<slug>\catalogo\hoja.jpg -filter_complex "[0:v]scale=1800:-2[a];[1:v]scale=1800:-2[b];[a][b]vstack" estilos\graficos\<slug>\catalogo\antes-despues.jpg`. Mirarlo: el cambio pedido se ve y nada más cambió. Un cambio de movimiento no se ve en cuadros fijos: se arma además el video lado a lado (izquierda el antes, derecha el después), `ffmpeg -v error -y -i estilos\graficos\<slug>\catalogo\antes.mp4 -i estilos\graficos\<slug>\catalogo\catalogo.mp4 -filter_complex "[0:v]scale=540:960[a];[1:v]scale=540:960[b];[a][b]hstack[v]" -map "[v]" -c:v libx264 -crf 20 -pix_fmt yuv420p -an estilos\graficos\<slug>\catalogo\antes-despues.mp4`, y es lo que va en "Mirar" de la parada.
6. Parada de Pablo (abajo). Si pide otra vuelta, se repite desde el paso 3.
7. Al aprobar, una línea en `estilos/graficos/<slug>/CAMBIOS.md`: `AAAA-MM-DD · qué pidió Pablo (con sus palabras) · qué se cambió (secciones de DESIGN.md y archivos) · por qué`.

Los videos ya entregados no cambian. Para rehacer los gráficos de un video con el estilo actualizado: `etapas/B10b_graficos/CONTEXT.md` desde el paso 2 (vuelve a copiar el kit; los gráficos toman los colores, letras y formas nuevos porque usan las variables del kit) y los pasos 5 a 9.

## Salidas

- `DESIGN.md`, `kit/` y `ejemplos/` actualizados; `catalogo/antes-despues.jpg`, `catalogo/catalogo.mp4`; la línea en `CAMBIOS.md` (se escribe después de que Pablo aprueba; si la conversación termina en la parada, es lo primero que se hace al retomarla). `ejecucion.md` del estilo: lo que se decidió sin que el pedido lo dijera.

## Revisión

Parada de Pablo: mira `catalogo/antes-despues.jpg` (arriba el antes, abajo el después) y `catalogo/catalogo.mp4`, y aprueba o corrige. Mensaje de parada con el formato de CLAUDE.md, con `PARADA U02`.

## Medido

- 2026-10-03, `stickers-pastel` (un agente solo, entrando por CLAUDE.md con el pedido en palabras: "parece una presentación de diapositivas... que los dibujos sean los protagonistas... saca los rótulos..."): 12,6 min, 89 turnos. Cambió primero `DESIGN.md` (§4 a §8: giros de −12° a +12°, superposición de 20 px, dibujo de 300 px si va solo y 200 si va en serie, 1 a 3 palabras por gráfico), después los cinco ejemplos, y volvió a controlar y renderizar; dejó `antes-despues.jpg` y la línea en `CAMBIOS.md`. El cambio se ve: de renglones con íconos de ~90 px a calcomanías torcidas y superpuestas con el dibujo al centro. No ejecutó ninguna otra etapa.
- 2026-10-03: `check` encontró dos cosas en esa vuelta: un número que se pisaba con una píldora (real) y un contraste 1:1 en un texto angosto y girado (falso: ver "Leer los hallazgos de check" en `_sistema/hyperframes/CONTEXT.md`).
- 2026-10-03: el pedido de esa prueba se escribió con las palabras del reclamo de Pablo sobre los gráficos (A-023); Pablo no vio todavía ese catálogo.
- 2026-10-04, pedido de movimiento ("sus ejemplos y su catálogo siguen con el movimiento anterior; rehazlos con el movimiento de la sección 7") sobre `stickers-pastel` y `producto-celeste`, un agente cada uno y los dos a la vez: 15 y 14 min hasta la parada, con los controles del paso 4 en verde, los cinco ejemplos de cada estilo con resortes, opacidad en 2 cuadros y reposo. La hoja de cuadros fijos no mostraba el cambio: un agente armó por su cuenta el video lado a lado y el otro no; por eso los pasos 2 y 5 ahora lo piden. Pablo no vio todavía esos catálogos.
