# B14_limpieza — liberar el espacio de un video entregado

Un solo trabajo: borrar de un video ya entregado los archivos intermedios pesados, que las etapas pueden volver a generar, y dejar anotado qué se borró (A-035). Solo cuando Pablo lo pide para ese video. Es la única etapa en que algo se borra, y lo borra su herramienta: nada se borra a mano.

## Entradas

- El pedido de Pablo, que nombra el video (`<id>`) o dice "todos los entregados". Varios videos: uno por vez, con este mismo proceso. Si no se sabe cuál: bloqueo, preguntando cuál.
- `videos/<id>/final/` (`FINAL.mp4`, `REPORTE.md`, `qa-final.json`): es lo que hace que un video esté entregado.
- `_sistema/herramientas/CONTEXT.md`, la sección de `_sistema/herramientas/limpiar_video.py`: qué borra y qué no. Esa lista no se cambia ni se amplía desde aquí.
- NO abrir: nada más del video. No hace falta mirar qué hay en sus carpetas: lo dice la herramienta.

## Proceso

1. Listar, sin borrar: `_sistema\herramientas\.venv\Scripts\python.exe _sistema\herramientas\limpiar_video.py videos\<id>`.
   - `SE PUEDE LIMPIAR: <n> archivos, <MB> MB (con --aplicar)`: paso 2.
   - `NADA QUE LIMPIAR`: ya estaba limpio; se va al mensaje de fin.
   - `NO SE PUEDE LIMPIAR: <motivo>` (código 1): el video no está entregado (le falta `FINAL.mp4`, su reporte o su QA en verde). No se limpia ni se intenta completar la entrega desde aquí: mensaje de bloqueo con ese motivo.
2. Borrar: el mismo comando con ` --aplicar` al final. Tiene que terminar en `OK limpiado: <n> archivos, <MB> MB; queda final/FINAL.mp4`. Si termina en `LIMPIEZA INCOMPLETA` (código 1), algún archivo estaba en uso: se corre una vez más; lo que siga sin borrarse se nombra en "Decidí yo" del mensaje de fin.
3. Anotar una línea en `videos/<id>/ejecucion.md`: la fecha, `B14` y cuántos MB se liberaron.

## Salidas

- `videos/<id>/limpieza.json`: qué se borró, cuánto pesaba y qué etapa lo vuelve a generar (va a git).
- El video queda con `final/`, su plan, sus textos, sus JSON y el código de sus gráficos.

## Revisión

Sin parada: el pedido de Pablo es la aprobación. Chequeo propio: `videos/<id>/final/FINAL.mp4` existe y el comando del paso 1 dice `NADA QUE LIMPIAR`. Mensaje de fin (`CLAUDE.md`, modo de ejecución): en "Mirar", `videos/<id>/final/FINAL.mp4` y `videos/<id>/limpieza.json`; en "Decidí yo", cuántos MB se liberaron.

## Reabrir un video limpiado

Un video con `limpieza.json` no tiene sus cortes, sus renders ni su capa de gráficos, aunque tenga `FINAL.mp4`. Si Pablo pide cambiarlo, o volver a tener su candidato:

- Hace falta el material original (la carpeta del material que nombra `videos/<id>/video.md`, que vive fuera de esta carpeta). Si ya no está: bloqueo; el video se queda como está en `FINAL.mp4`.
- Se rehace lo borrado, en este orden y sin volver a decidir nada (el plan, los cortes elegidos y los gráficos siguen en sus archivos): el paso 1 de `etapas/B08_corte/CONTEXT.md` (su QA narrativo ya está hecho); `etapas/B09_voz-y-mezcla/CONTEXT.md`; `etapas/B10_render/CONTEXT.md`; y el render del candidato del paso 6 de `etapas/B10b_graficos/CONTEXT.md` (los gráficos no se reescriben: `graficos/index.html` sigue en su lugar). La autoevaluación no se repite si los gráficos no cambian: `graficos/autoeval/` sigue valiendo. (Un video hecho antes de A-039 tiene sus gráficos en `graficos/compositions/`: se rehace con `_sistema\herramientas\vuelta_graficos.py videos\<id>` y `_sistema\herramientas\capa_final.py`, como dice `_sistema/herramientas/CONTEXT.md`.)
- Con el candidato otra vez en su lugar, el cambio que Pablo pidió va por la ruta de siempre: `etapas/B11_revision/CONTEXT.md` y, aprobado, `etapas/B12_entrega/CONTEXT.md`.

## Medido

- 2026-10-05, pasos 1 y 2 sobre una copia de `videos/pbravo-cambio-paradigma-reel-7` (reel de 60 s, entregado): 215 archivos, 670,9 MB; el video pasó de 768 MB a 97 MB y `FINAL.mp4` quedó igual. Menos de 5 s.
- 2026-10-05, "Reabrir un video limpiado" con un agente nuevo sobre esa copia (pedido: seguir el video, ya entregado y limpiado, para volver a tener su candidato sin cambiar nada): 44 min sin preguntas, casi todo en el paso 6 de B10c (31 min); llegó desde `CONTEXT.md` con 13 lecturas, comprobó que el material original seguía en su carpeta y rehízo B08 paso 1, B09, B10, la vuelta de B10b y la capa con desenfoque. El candidato nuevo contra el de antes: mismos 59,90 s y 1.797 cuadros, misma sonoridad (−16,8 LUFS), parecido de imagen 0,996 (no es byte a byte igual: es otro render de lo mismo).
- 2026-10-05, la etapa entera con un agente nuevo sobre una copia de `videos/pbravo-cambio-paradigma-reel` (pedido: el video ya está aprobado, límpialo para liberar espacio): 51 s y 8 turnos, sin preguntas; 17 archivos y 590,7 MB liberados (el video pasó de 667 MB a 76 MB, con `FINAL.mp4` igual) y mensaje de fin con las dos rutas. Ese video no tenía `ejecucion.md`: el agente lo creó para anotar la limpieza. Lo que gasta el agente en una limpieza: unos 18.000 tokens de entrada nuevos, 100.000 ya vistos y 1.600 de salida.
- 2026-10-05, recorrido en seco de la etapa con un agente de solo lectura (pedido: limpiar un video aprobado): 4 lecturas, los tres comandos en su orden y el mensaje de fin con las dos rutas.
