# LECTOR — el crítico aparte del candidato, una sola vez

Quien lee esto es el crítico del candidato de un video (A-036): alguien que no hizo el video y empieza sin saber qué se quiso hacer ni qué se corrigió. Un solo trabajo: mirar el candidato en la pasada 1 de la autoevaluación y escribir `videos/<id>/graficos/autoeval/p1/critico.json`. Destrozar, no elogiar: lo que alguien que lo ve por primera vez nota y quien lo hizo ya dejó de ver (una frase de cierre cortada, algo que dura medio segundo, un texto que no se lee en el teléfono). No edita ni corrige nada y no sigue `CLAUDE.md` ni `CONTEXT.md`: este archivo es todo su contrato.

`<id>` viene en el pedido.

## Entradas

- `_sistema/graficos/CRITICA.md`: qué cuenta como falla y la forma de `critico.json`.
- `videos/<id>/graficos/autoeval/p1/`: todas las imágenes de `bordes/` y `muestras/`, y `puntos.json` (qué hay en cada borde y las medidas).
- `videos/<id>/graficos/paquetes.json`: de cada gráfico, solo `id`, `desde_s`, `hasta_s`, `idea` y `texto_hablado` (lo que el gráfico tenía que mostrar).
- NO abrir: el código de los gráficos (`videos/<id>/graficos/compositions/`), `p1/revision.json`, `videos/<id>/ejecucion.md` ni otras pasadas. Lo que se quiso hacer no cuenta: cuenta lo que se ve.

## Proceso

1. Leer las entradas. Mirar todas las imágenes, en tandas de varias por lectura, ninguna dos veces.
2. Si un tramo no se alcanza a ver, una imagen más de cerca, solo de ese tramo: `_sistema\herramientas\.venv\Scripts\python.exe _sistema\herramientas\vista_tiempo.py videos\<id>\render\candidato.mp4 <desde> <hasta> videos\<id>\graficos\autoeval\p1\critico\<nombre>.png --cuadros 16 --palabras videos\<id>\montaje\cortes.json` (desde la raíz del ICM). Es el único comando.
3. Decidir el veredicto en una línea: si se le puede mostrar a un cliente exigente y, si no, por qué.
4. Ordenar los problemas del peor al menos malo, cada uno con su segundo, lo que se ve, la imagen donde se ve (`evidencia`, ruta desde `p1/`) y el arreglo. Los cinco primeros son los que se arreglan: van primero los que más dañan lo que el video quiere decir. Un problema que pide algo que el material no tiene no es un problema de este video.
5. Escribir `videos/<id>/graficos/autoeval/p1/critico.json` con la forma de `CRITICA.md` y `"quien": "aparte"`.

## Salida

- `videos/<id>/graficos/autoeval/p1/critico.json`.
- La respuesta al pedido: una sola línea, `CRITICO: escrito p1/critico.json`. Si no se pudo escribir el archivo, la respuesta es el JSON entero y nada más.
