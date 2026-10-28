# B03_visual-raw — qué se ve en el raw y qué material visual hay

Un solo trabajo: medir dónde está la persona en el cuadro y cuánto se mueve, mirar el tramo y el material de apoyo, y anotar qué sirve para la edición (v2 §12 pasos 29-30). No se decide el montaje: eso es B05-B07.

## Entradas

- `videos/<id>/video.md` (B01-B02): video principal, tramo, material de apoyo.
- `videos/<id>/transcripcion/raw-transcript.json` (B02).
- El perfil del formato (`_sistema/formatos/<formato>.md`): dónde tienen que quedar los ojos y la cara en cada diseño.

## Proceso

Desde la raíz del ICM, en PowerShell.

1. Cara de la persona en el tramo: `_sistema\herramientas\.venv\Scripts\python.exe _sistema\herramientas\rostro.py "<raw>" videos\<id>\analisis\rostro.json --desde <inicio del tramo> --hasta <fin> --cada 0.5`. Leer solo el resumen que imprime.
2. Hoja del tramo, para mirarla: `ffmpeg -v error -y -ss <inicio> -to <fin> -i "<raw>" -vf "fps=1/8,scale=216:-2,tile=8x2" -frames:v 1 videos\<id>\analisis\hoja-tramo.png` (con un tramo de más de 2 min, subir el intervalo para que entre en 16 cuadros). Mirarla: encuadre, fondo, luz, gestos y manos, objetos que muestra, cambios de plano.
3. Si el material trae imágenes (láminas, capturas, fotos): hoja de miniaturas con su nombre (Pillow, 6 por fila, 320 px de ancho) en `videos\<id>\analisis\laminas-hoja.png`, mirarla y anotar cuáles corresponden al tramo. Si trae otros videos que sirven de b-roll, una hoja de cada uno (paso 2).
4. Si hay varias cámaras o cambios de plano en el tramo, o si el material es apaisado (más ancho que alto como se ve, `video.md`), `_sistema\herramientas\.venv\Scripts\python.exe _sistema\herramientas\eventos.py "<raw>" videos\<id>\analisis\eventos --desde <inicio> --hasta <fin>` (A04) para ubicarlos.
5. Oraciones del tramo con sus tiempos: `_sistema\herramientas\.venv\Scripts\python.exe _sistema\herramientas\unidades.py videos\<id>\transcripcion\raw-transcript.json videos\<id>\transcripcion\unidades-tramo.json --desde <inicio del tramo − 1> --hasta <fin + 1>`.
6. Solo con material apaisado, el encuadre vertical de cada toma (A-037; 1 a 2 min por minuto de tramo): `_sistema\herramientas\.venv\Scripts\python.exe _sistema\herramientas\encuadres.py "<raw>" videos\<id>\transcripcion\unidades-tramo.json videos\<id>\analisis\encuadres.json --eventos videos\<id>\analisis\eventos\eventos.json --hoja videos\<id>\analisis\encuadres.png`. Una toma es una oración partida en los cortes de plano; la herramienta propone su `modo`: `una` (una persona), `habla` (de dos o tres, la que mueve la boca en dos tercios del tiempo), `apilado` (dos o tres, sin saber quién habla: una arriba de la otra) o `completo` (nadie en cuadro: el cuadro entero sobre un fondo desenfocado). Mirar la hoja: cada toma con su ventana dibujada y su motivo. Si una propuesta está mal (encuadra a quien escucha, deja a alguien afuera, una toma sin persona que sí la tiene), se cambian `modo` y `persona` (`p1`, `p2`, `p3`, de izquierda a derecha) de esa toma en `encuadres.json` y se rehace la hoja sin medir: el mismo comando con `--solo-hoja`. Cada cambio, con su motivo, en `ejecucion.md`. Las tomas en rojo en la hoja son las que dejan a la persona fuera de una ventana quieta: se anotan.
7. Anotar en `video.md` ("Visual (B03)"): dónde están los ojos a pantalla completa (con material apaisado: los `ojos_lienzo` de `encuadres.json`, en el lienzo vertical) contra lo que pide el perfil y cuánto hay que mover o escalar; cuánto se mueve la persona (si la escala de un jump cut tiene que seguirla); luz y fondo; gestos útiles para cortes; material de apoyo que corresponde al tramo y para qué función serviría.

### Sin voz (A-052)

Con `narracion: texto` no hay tramo ni oraciones: se mira cada clip de `clips` en `video.md` (el material es vertical: B01). Por cada clip `<n>`:

1. Planos y momentos: `_sistema\herramientas\.venv\Scripts\python.exe _sistema\herramientas\eventos.py "<clip>" videos\<id>\analisis\eventos-<n>` (cortes, movimiento, tramos quietos y hojas antes/después).
2. Hoja del clip entero para mirarla: la del paso 2 de arriba con `-ss 0` y sin `-to`, y el intervalo que haga entrar el clip en 16 cuadros (duración / 16). Si un tramo promete, otra hoja de ese tramo con 1 cuadro por segundo para ubicar el inicio y el fin exactos.
3. Cara de la persona, si se ve: el paso 1 de arriba sobre el clip (`rostro-<n>.json`), sin `--desde`/`--hasta`.

No se corren los pasos 5 y 6. En `video.md` ("Visual (B03)"), por clip: qué se ve y en qué segundos (cada acción o ejercicio con su inicio y fin, de las hojas), los mejores momentos para abrir (el más llamativo) y para cerrar, dónde queda la persona en el cuadro y qué zona queda libre para el texto.

## Salidas

- `videos/<id>/analisis/rostro.json`, `videos/<id>/transcripcion/unidades-tramo.json` y, con material apaisado, `videos/<id>/analisis/encuadres.json`; hojas para mirar (`encuadres.png`, `hoja-tramo.png`, `laminas-hoja.png`; no van a git).
- `video.md` con la sección "Visual (B03)".
- Sigue B04 (mapa de contenido).

## Revisión

Sin parada de Pablo.

## Medido

- 2026-09-30, `pbravo-cambio-paradigma-reel`, 18-132 s: cara cada 0,5 s en 9,6 s, cara en las 228 muestras; hoja del tramo en 5,7 s; hoja de las 21 láminas con Pillow (FFmpeg con `%d.png` leyó solo la primera: usar Pillow).
- 2026-10-01, prueba de punta a punta (auditoría): rostro.py 10 s, mismo resultado que el piloto; hoja del tramo, bien.
- 2026-10-07, paso 6 sobre un testimonio apaisado de 163 s (`pbravo-ortodoncia-reel`, planos de una y de dos personas): 42 tomas en 1 min 12 s; en la hoja, el encuadre de quien habla calza con lo que se ve; en B08 el vertical sale con las caras enteras (antes: una banda de 463 px con las cabezas cortadas). Los nombres quemados abajo en el material quedan cortados.
