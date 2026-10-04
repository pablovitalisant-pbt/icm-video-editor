# B10c_critica — mirar los gráficos en movimiento, ponerles nota y corregirlos, en vueltas

Un solo trabajo: que los gráficos del candidato lleguen a nota 8 en los ocho criterios de `_sistema/graficos/CRITICA.md`, mirándolos en movimiento y corrigiendo lo peor en cada vuelta (A-033). Sale el candidato con los gráficos corregidos y la capa renderizada con desenfoque de movimiento.

## Entradas

- `videos/<id>/graficos/capa.webm`, `videos/<id>/graficos/paquetes.json` y `videos/<id>/render/candidato.mp4` (B10b).
- `_sistema/graficos/CRITICA.md` (entero: los criterios, los topes, las fallas conocidas y la forma de `critica.json`) y `_sistema/graficos/REVISAR.md`.
- `estilos/graficos/<graficos>/DESIGN.md` §7 (movimiento) y §8 (qué sí y qué no).
- Solo para corregir (paso 5): el `videos/<id>/graficos/compositions/<grafico>.html` que se corrige y `_sistema/hyperframes/CONTEXT.md`.
- NO cargar mientras se pone nota (pasos 2 y 3): el código de los gráficos. Se juzga lo que se ve en las imágenes y en los números.

## Proceso

Una vuelta es del paso 1 al 4. La primera es la vuelta 1 (`r1`).

1. Lo que se va a mirar en esta vuelta: `_sistema\herramientas\.venv\Scripts\python.exe _sistema\herramientas\movimiento.py videos\<id>\graficos\capa.webm videos\<id>\graficos\critica\r<N> --paquetes videos\<id>\graficos\paquetes.json --telefono videos\<id>\render\candidato.mp4`. La herramienta crea la carpeta. Imprime los hallazgos y sale con 1 si hay alguno grave: no es una falla de la herramienta, es lo que hay que corregir.
2. Mirar, en `videos/<id>/graficos/critica/r<N>/`:
   - `telefono.jpg`: cada golpe sobre la persona, al ancho de un teléfono;
   - la tira de cada golpe, `<grafico>-g<n>.jpg`: 12 cuadros seguidos, cómo entra;
   - `tira_rapido_1.jpg` y `tira_rapido_2.jpg`: los dos momentos más rápidos del video;
   - `metricas.json`: `hallazgos`; por golpe, `lee_ms` y `entrada`; por gráfico, `quieto_max_s` y `salida`.
   Recorrer las fallas conocidas de `CRITICA.md` una por una.
3. Escribir la vuelta en `videos/<id>/graficos/critica/critica.json` (`CRITICA.md`, "Qué se escribe en cada vuelta").
4. Veredicto: `_sistema\herramientas\.venv\Scripts\python.exe _sistema\herramientas\critica.py videos\<id>\graficos\critica\critica.json`.
   - Errores de forma (código 2): se corrige `critica.json` como dice cada línea y se repite este paso. Una nota por encima de su tope se baja; no se discute.
   - `OTRA VUELTA` (código 1): paso 5.
   - `SIGUE` o `TOPE` (código 0): paso 6.
5. Corregir: todos los hallazgos graves de `metricas.json` y los problemas anotados en la vuelta, cada uno en el archivo de su gráfico, con las reglas del paso 4 de `etapas/B10b_graficos/CONTEXT.md`. Si para corregir algo hay que mover un golpe a otra palabra o cambiar qué gráfico lleva una idea, eso no se arregla en el gráfico: `visual-moments.json` (B06) y de ahí B07 en adelante, como dice el paso 3 de `etapas/B11_revision/CONTEXT.md`; al volver a esta etapa se sigue con la vuelta siguiente. Después de corregir, los controles y el render de B10b (sus pasos 5 a 8: `check`, `revisar_kit.py`, la capa, `qa_graficos.py` y el candidato; su paso 9 no se repite: lo cubre `telefono.jpg` de la vuelta siguiente). Volver al paso 1 con N + 1.
6. Render final de la capa, con desenfoque de movimiento (una sola vez, cuando ya no hay más vueltas). En segundo plano con `_sistema\herramientas\fondo.ps1` (log `videos\<id>\graficos\capa-final.log`): `_sistema\herramientas\.venv\Scripts\python.exe _sistema\herramientas\capa_final.py videos\<id>\graficos videos\<id>\graficos\capa.webm`. Renderiza cada gráfico por separado a 240 cuadros por segundo y deja la capa de siempre, a 30, con la estela de lo que se mueve rápido; lo que está quieto queda igual. Tarda: unos 25 min para un video de 60 s con 8 gráficos; el log trae una línea por gráfico terminado y al final `OK <N> cuadros: <salida>`. Después, `qa_graficos.py` y el candidato, con los comandos de los pasos 7 y 8 de `etapas/B10b_graficos/CONTEXT.md`. Si `capa_final.py` falla (código 1 o 2), el candidato queda con la capa sin desenfoque de la última vuelta y se dice en "Decidí yo" de B11.

## Salidas

- `videos/<id>/graficos/critica/critica.json` y una carpeta `r<N>/` por vuelta (las imágenes no van a git).
- `videos/<id>/graficos/capa.webm` (con desenfoque) y `videos/<id>/render/candidato.mp4`.
- Sigue B11 (revisión). Si el veredicto fue `TOPE`, lo que quedó bajo 8 va en "Decidí yo" del mensaje de parada de B11, con el criterio, la nota y el gráfico.

## Revisión

Sin parada de Pablo (la parada es B11). Chequeo propio antes de seguir: `critica.py` da `SIGUE` o `TOPE` (con `TOPE`, los hallazgos que queden en el `metricas.json` de la última vuelta van también en "Decidí yo" de B11); `qa_graficos.py` da `OK` con la capa final.

## Medido

- 2026-10-04, paso 1 sobre `videos/pbravo-cambio-paradigma-reel-7` (el candidato de la sexta corrida, hecho antes de que existiera esta etapa): 35 s; 22 tiras de golpe, `telefono.jpg`, dos hallazgos graves (`tarde`: el golpe 2 de `g03` se lee 245 ms después de su segundo y el golpe 2 de `g07`, 516 ms) y tres `quieto`. En las tiras se ve además lo que los cuadros sueltos no mostraban: todas las entradas son la misma caída, una flecha que se dibuja con opacidad creciente, y en `telefono.jpg` una dirección web partida en dos renglones.
- 2026-10-04, paso 4 con una vuelta escrita a mano sobre esas métricas: `OTRA VUELTA: van 1 de 3 vueltas; bajo 8: ...` (código 1); con `sincronia` en 8 habiendo hallazgos `tarde`: `vuelta 1: la nota 8 de sincronia supera el tope 6: hay 2 hallazgos tarde (g03 golpe 2, g07 golpe 2)` (código 2).
- 2026-10-04, paso 6 sobre el mismo video (60 s, 8 gráficos, a una salida de prueba): 25 min 12 s, de los cuales 18 min 30 s son el render de los ocho gráficos a 240 cuadros por segundo (entre 59 y 206 s cada uno); capa de 1.798 cuadros y 2,8 MB; `qa_graficos.py`: `OK 8 gráficos`. Contra la capa sin desenfoque: 1.621 de los 1.798 cuadros iguales (diferencia de 0,3 de 255 o menos: lo quieto y lo vacío) y 115 distintos, los de las entradas y salidas; en la tira de un golpe se ve la estela de la tarjeta que entra girando y los cuadros siguientes, quietos, idénticos. `movimiento.py` sobre la capa con desenfoque da los mismos hallazgos que sobre la capa sin él (el desenfoque no se confunde con un fundido).
- A la vista en esa prueba, para mirar en movimiento: con 4 subcuadros por cuadro, un giro muy rápido deja cuatro contornos separados en vez de una estela continua (cuadro suelto de la entrada de `g02`). Si en el video se nota, `--subcuadros 16` (el doble de tiempo de render); sin probar.
- Sin comprobar todavía: la etapa entera, con sus vueltas y el paso 6 al final, ejecutada por un agente sobre un video.
