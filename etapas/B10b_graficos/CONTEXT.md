# B10b_graficos — los gráficos del video: cutaways de motion-broll (A-056)

Un solo trabajo: con las ideas, funciones y golpes que planificó B06, hacer los gráficos del video como clips de motion-broll a pantalla completa (cutaways) que reemplazan a la persona en los momentos con gráfico, ponerlos en el video con su entrada y su salida, y sobre eso los subtítulos y el fundido final. Sale `videos/<id>/render/candidato.mp4`.

## Entradas

- `videos/<id>/visual-moments.json` (B06: la clave `grafico` de cada momento) y `videos/<id>/montaje/cortes.json` (las palabras con su segundo).
- `videos/<id>/render/persona.mp4` (B10; en las ventanas de b-roll ya trae el b-roll, A-050).
- `videos/<id>/video.md`: `estilo_graficos`, `marca`, `logo`, `formato`, `narracion`.
- Con marca: `marcas/<dueño>/marca.json` y sus letras: los colores y las letras de los clips son los de la marca. Sin marca: los de `estilos/graficos/<graficos>/estilo.md` y `guia.md` (solo colores, letras y tono; la gramática de movimiento es la de motion-broll).
- La herramienta: `_sistema\herramientas\.venv\Scripts\python.exe _sistema\herramientas\kit.py --ruta motion-broll` da su carpeta (`<MB>`): su `SKILL.md` (pasos 4 a 7 y "Style defaults", "Gotchas"), `reference/engine-api.md` y `examples/opus-aoe2/` (la vara de calidad), enteros.
- `_sistema/graficos/FUNCIONES.md` (para qué está cada gráfico).
- NO cargar: `_sistema/graficos/DIRIGIR.md` (era del motor anterior), `_sistema/hyperframes/`, gráficos de otros videos, la muestra del estilo.

## Proceso

1. `_sistema\herramientas\.venv\Scripts\python.exe _sistema\herramientas\kit.py --verificar`. Si no da `OK`: BLOQUEO B10b con lo que dice ("corre el instalador del ICM": `INSTALAR.cmd`).
2. Los momentos con gráfico en segundos del video: `_sistema\herramientas\.venv\Scripts\python.exe _sistema\herramientas\momentos_graficos.py videos\<id>\visual-moments.json videos\<id>\montaje\cortes.json videos\<id>\graficos\paquetes.json`. Con subtítulos en el estilo de edición, sus bloques con `_sistema/herramientas/subtitulos.py` (como antes).
3. El plan, `videos\<id>\graficos\clips.md`: la tabla del paso 4 de la SKILL.md de motion-broll, una fila por momento con gráfico (no se pide aprobación: la parada es B11). Reglas del ICM encima de las de la SKILL.md:
   - Cada cutaway cubre la ventana de su momento; de 2 a 8 s (uno más largo se parte en dos ideas o se deja una parte a la persona); al menos 1,5 s de persona entre dos; ninguno en el primer segundo del video ni sobre una ventana de b-roll.
   - Cada momento con gráfico de B06 tiene su cutaway, o una línea en `clips.md` que dice por qué no (y va al "Decidí yo" de B11).
   - Un cambio de estado por golpe, en la palabra (tiempo del clip = segundo de la palabra − entrada del clip).
   - Entrada y salida: una de `zoom`, `fundido`, `barrido`, `desenfoque` (las de `_sistema/herramientas/cutaways.py`), elegida por clip; `zoom` si no hay razón para otra.
4. Los clips: un fragmento por momento en `videos\<id>\graficos\motion\clips\NN-nombre.html`, según `reference/engine-api.md` y los ejemplos, en el tamaño y los fps del video. Las letras de la marca o del estilo, en un `videos\<id>\graficos\motion\marca.css` (`@font-face` con las letras de `_sistema/fuentes/` o de la marca, y las clases); se arman con `python <MB>\engine\build.py videos\<id>\graficos\motion\dist videos\<id>\graficos\motion\clips\*.html --css videos\<id>\graficos\motion\marca.css` (con el Python del entorno del ICM).
5. Stills y crítica propia: `node <MB>\engine\beats.js <clip.html> <hoja.png> <t1> <t2> ...` (con `NODE_PATH=<MB>\node_modules`), en cada golpe ya asentado y a mitad de cada transformación. Se mira cada hoja y se arregla, además de lo que pide la SKILL.md:
   - nada a menos de 80 px de los bordes ni en los 300 px de abajo (la interfaz de los reels);
   - ningún cuadro con una sola pieza chica en medio de un fondo vacío: la cámara acerca (zoom del motor) para que cada estado llene el cuadro;
   - letras del texto principal de 90 px o más y ninguna de menos de 40;
   - la escritura exacta (tildes, ñ, mayúsculas) de las palabras dichas.
   Las notas y arreglos, en `videos\<id>\graficos\revision.md`.
6. Render de cada clip: `node <MB>\engine\render.js <clip.html> videos\<id>\graficos\motion\out\NN-nombre.mp4 <fps del video>` (dos a la vez; con `_sistema/herramientas/fondo.ps1` si tu consola corta antes).
7. Los clips en el video: `videos\<id>\graficos\cutaways.json` (archivo, desde, hasta, entrada, salida de cada clip) y `_sistema\herramientas\.venv\Scripts\python.exe _sistema\herramientas\cutaways.py videos\<id>\render\persona.mp4 videos\<id>\graficos\cutaways.json videos\<id>\render\persona-graficos.mp4`.
8. Subtítulos y fundido: un programa del motor reducido, `videos\<id>\graficos\index.html`, que dibuja `await fondo(t)` a pantalla completa y, si el estilo lleva subtítulos, los subtítulos con `_sistema/motor/subtitulos.mjs`, nunca dentro de una ventana de cutaway (el clip ya dice la idea). Render con el comando del candidato de `_sistema/motor/CONTEXT.md` con `--fondo videos\<id>\render\persona-graficos.mp4`, sin `--recorte`, con `--dur` y `--fundido` como antes. Sin subtítulos ni fundido: `candidato.mp4` = copia de `persona-graficos.mp4`.
9. Una hoja de 12 cuadros del candidato y una tira en cada entrada y salida de cutaway; lo que salta se arregla.

### Sin voz (A-052)

Igual que antes: sin subtítulos; los golpes de texto del script bloqueado se escriben tal cual en los clips, en su segundo.

## Salidas

- `videos/<id>/graficos/`: `paquetes.json`, `clips.md`, `motion/` (clips, dist, out; `out` y `dist` no van a git), `revision.md`, `cutaways.json`, `index.html`.
- `videos/<id>/render/persona-graficos.mp4`, `videos/<id>/render/candidato.mp4`.
- Sigue B10c.

## Revisión

Sin parada de Pablo. Chequeo propio: `_sistema/herramientas/kit.py --verificar` con `OK`; cada momento con gráfico con su cutaway o su razón en `clips.md`; `_sistema/herramientas/cutaways.py` código 0; el candidato dura lo que `duracion_s`.

## Medido

- 2026-12-02, prueba A-056 (38 s de un video real, sin el ICM alrededor): cinco cutaways de motion-broll, render de 52-59 s por clip con 4 subcuadros, unos 10 min y 1,58 USD de agente. Fallas vistas en esa prueba que son las reglas del paso 5: una píldora a 13 px del borde, cuadros con una sola píldora en mucho blanco, entrada y salida secas, un momento sin gráfico.
- Hasta el 2026-12-02 (A-039) esta etapa escribía un solo programa del motor que dibujaba cada cuadro con la persona recortada (el texto está en la historia de git). Lo medido con ese motor sigue debajo; desde A-056 no aplica.

- Hasta el 2026-10-08 esta etapa escribía un archivo HyperFrames por gráfico sobre un esqueleto, con controles de kit, bloques y capa (el texto está en la historia de git). Lo que se midió con ese motor sigue debajo; desde A-039 no aplica.

- 2026-10-03, `pbravo-cambio-paradigma-reel-2` (un agente solo, de B06 a la parada de B11: 54 min y 222 turnos en total, sin ninguna pregunta): `_sistema\herramientas\rostro.py` y `_sistema\herramientas\armar_graficos.py` a la primera (8 paquetes, con la cara y las zonas libres de cada ventana); 8 gráficos de 2,8 a 8,7 KB cada uno, escritos a ~1 por minuto; `lint` 0 errores; `check` terminó en `"ok": true` después de cuatro vueltas de corrección; el logo de la marca lo copió a `graficos/assets/`.
- 2026-10-03, mismo video: la capa lanzada con `_sistema\herramientas\fondo.ps1` se cortó dos veces a los 90 s (`render_cancelled_parent_exited`); el agente la renderizó en primer plano (unos 4 min). Arreglado en `_sistema\hyperframes\hf.ps1` (ver `_sistema/hyperframes/CONTEXT.md`, Medido): con eso, 239 s en segundo plano.
- 2026-10-03, mismo video: al mirar los cuadros sobre el video el agente encontró solo que un gráfico de zona `pantalla` había quedado sin fondo, encima de la cara, y lo corrigió. No vio que los gráficos a pantalla completa usaban una parte chica del lienzo ni que los de la franja eran muy chicos. Por eso el paso 7 (`_sistema\herramientas\qa_graficos.py`, S-050) y el punto 11 de `_sistema/graficos/REVISAR.md`.
- 2026-10-03, mismo video: candidato de 59,9 s, H.264 yuv420p, 89,6 MB, puesto con FFmpeg sobre `persona.mp4`.
- 2026-10-03, `pbravo-cambio-paradigma-reel-2`, segunda vuelta: con un momento con panel, el paquete trae el rectángulo `panel` y el gráfico lo llenó con su fondo; `_sistema\herramientas\qa_graficos.py` terminó en `OK`.
- 2026-10-03, `pbravo-cambio-paradigma-reel-3` (tercera corrida, agente nuevo): 9 gráficos, capa en segundo plano con `_sistema\herramientas\fondo.ps1` en 2 min 46 s, `check` y `_sistema\herramientas\qa_graficos.py` en `OK`. Cuatro fallas del contrato, corregidas ese día: (1) el comando del paso 2 pasaba la carpeta del estilo y la herramienta quiere la del kit; (2) cinco gráficos salieron con letra con serifas o sin borde por nombres de variables que no existen en el kit (`--fuente-titulo`, `--color-texto`, `--borde-medio`) y textos sin familia: el agente lo vio recién en la hoja, después del render (ahora `_sistema\herramientas\revisar_kit.py` antes de `check`, y el kit le pone familia a `body`); (3) los dibujos tenían los colores escritos a mano, 21 casos en 6 archivos (regla 12 de `_sistema/hyperframes/CONTEXT.md`, controlada por `_sistema\herramientas\revisar_kit.py`); (4) `_sistema\herramientas\rostro.py` medía la cara hasta 0,25 s tarde y el agente acortó a mano la ventana de dos gráficos con panel (S-053).
- 2026-10-03, `pbravo-cambio-paradigma-reel-4` (cuarta corrida): 11 gráficos; `_sistema\herramientas\revisar_kit.py` `OK 12 archivos: usan 20 variables y 1 clases del kit` (ningún color escrito a mano desde el primer intento); `lint` 0 errores; `check` `"ok": true`; capa en segundo plano en 148 s (3,5 MB); `_sistema\herramientas\qa_graficos.py` `OK 11 gráficos`, con el panel cubierto en toda la ventana de los tres gráficos con panel. Una vuelta de corrección propia (una tarjeta que tapaba el final de un texto, vista en los cuadros sobre el video).
- 2026-10-03, prueba del cambio de estilo sobre esos mismos gráficos (copia del proyecto en `_sistema/remotion/out/prueba-estilo/`): cambiando tres variables de color en `estilo/base.css`, los 5 gráficos mirados cambiaron de color (fondos de panel, figuras, acentos) sin tocar ningún `compositions/<id>.html`.
- 2026-10-03, prueba del paso 2 con un plan que no cumplía la regla del último golpe (el de la cuarta corrida, 6 gráficos marcados; un agente solo, 2 min 12 s, 22 turnos): corrigió los seis en `visual-moments.json` (dos alargando el `hasta` del gráfico, cuatro anclando el golpe a una palabra anterior de la misma frase) y las dos herramientas terminaron en `OK`. Lo que le faltó quedó escrito: el orden de los remedios y dónde están los segundos reales (`_sistema/graficos/DECIDIR.md` §7) y un mensaje de error con la palabra, los segundos y hasta dónde se puede alargar (S-056).
- 2026-10-03, sexta corrida (`pbravo-cambio-paradigma-reel-7`, con el esqueleto de S-063 y los controles de S-060 a S-065; de B06 a la parada de B11: 81,6 min y 350 turnos, sin preguntas): 8 gráficos con 11 pictogramas, todos los del plan presentes y de 200 px o más (`_sistema\herramientas\revisar_kit.py`: `OK 9 archivos: usan 16 variables y 3 clases del kit, 11 pictogramas`); ningún texto fuera de su bloque; los tres paneles con fondo desde el borde de arriba; `_sistema\herramientas\armar_graficos.py` marcó "DIRECCION" sin tilde y el agente lo corrigió; `_sistema\herramientas\qa_graficos.py` marcó los tres gráficos a pantalla completa por debajo del 75 % del alto (S-065, que entró durante la corrida) y el agente los agrandó y volvió a renderizar. En la quinta corrida (`-reel-6`), sin esos controles, el agente gastó una vuelta de 21 errores de `check` en descubrir que el elemento de un golpe necesita caja propia (regla 4 del motor; ahora viene en el esqueleto) y resolvió la falta de lugar sacando los dibujos.
- Sin control todavía (visto en la sexta corrida): un rótulo "TU" donde va "TÚ" (las dos formas se dicen en el video, la herramienta no puede saber cuál es), y una dirección web partida en dos renglones (regla 14 del motor, escrita después de esa corrida).
- 2026-10-05, el control de bloques (`_sistema\herramientas\franjas.py`, regla 18 del motor) sobre una copia de un reel ya entregado, 8 gráficos: marcó solo el cierre, una tarjeta de 920 × 900 px con 582 px de alto sin nada (25,8 % del lienzo), que había pasado todos los controles: para los que miden píxeles, una tarjeta vacía con contorno cuenta como contenido. La vuelta se detuvo en ese paso a los 80 s, antes del render. Un agente nuevo, con el pedido de revisión "la tarjeta blanca del cierre está medio vacía", lo corrigió a la primera en 9 min (el logo de 340 a 840 px de ancho, la tarjeta de 900 a 800 px de alto: 12,1 %) y la vuelta siguiente dio los 8 pasos en `OK` (377 s; el control de bloques, 1,8 s). Otro video entregado (14 gráficos; el bloque más vacío, 10,9 %) y los ejemplos de los dos estilos pasan sin cambios.
- Sin control (visto en esa corrección): el bloque mientras se arma. La tarjeta del cierre entra con el enlace y espera 1,7 s al logo con su parte de arriba en blanco. Medirlo en cada golpe marcaría también lo que está bien (una ventana donde después se escribe da 25 % en su primer golpe): queda para quien mira (`_sistema/hyperframes/CONTEXT.md`, "Entrar, salir y quedarse").
