# B03_visual-raw — qué se ve en el raw y qué material visual hay

Un solo trabajo: medir dónde está la persona en el cuadro y cuánto se mueve, mirar el tramo y el material de apoyo, y anotar qué sirve para la edición (v2 §12 pasos 29-30). No se decide el montaje: eso es B05-B07.

## Entradas

- `videos/<id>/video.md` (B01-B02): video principal, tramo, material de apoyo.
- El perfil del formato (`_sistema/formatos/<formato>.md`): dónde tienen que quedar los ojos y la cara en cada diseño.

## Proceso

Desde la raíz del ICM, en PowerShell.

1. Cara de la persona en el tramo: `_sistema\herramientas\.venv\Scripts\python.exe _sistema\herramientas\rostro.py "<raw>" videos\<id>\analisis\rostro.json --desde <inicio del tramo> --hasta <fin> --cada 0.5`. Leer solo el resumen que imprime.
2. Hoja del tramo, para mirarla: `ffmpeg -v error -y -ss <inicio> -to <fin> -i "<raw>" -vf "fps=1/8,scale=216:-2,tile=8x2" -frames:v 1 videos\<id>\analisis\hoja-tramo.png` (con un tramo de más de 2 min, subir el intervalo para que entre en 16 cuadros). Mirarla: encuadre, fondo, luz, gestos y manos, objetos que muestra, cambios de plano.
3. Si el material trae imágenes (láminas, capturas, fotos): hoja de miniaturas con su nombre (Pillow, 6 por fila, 320 px de ancho) en `videos\<id>\analisis\laminas-hoja.png`, mirarla y anotar cuáles corresponden al tramo. Si trae otros videos que sirven de b-roll, una hoja de cada uno (paso 2).
4. Si hay varias cámaras o cambios de plano en el tramo, `_sistema\herramientas\.venv\Scripts\python.exe _sistema\herramientas\eventos.py "<raw>" videos\<id>\analisis\eventos --desde <inicio> --hasta <fin>` (A04) para ubicarlos.
5. Anotar en `video.md` ("Visual (B03)"): dónde están los ojos a pantalla completa contra lo que pide el perfil y cuánto hay que mover o escalar; cuánto se mueve la persona (si la escala de un jump cut tiene que seguirla); luz y fondo; gestos útiles para cortes; material de apoyo que corresponde al tramo y para qué función serviría.

## Salidas

- `videos/<id>/analisis/rostro.json`; hojas para mirar (`hoja-tramo.png`, `laminas-hoja.png`; no van a git).
- `video.md` con la sección "Visual (B03)".
- Sigue B04 (mapa de contenido).

## Revisión

Sin parada de Pablo.

## Medido

- 2026-09-30, `pbravo-cambio-paradigma-reel`, 18-132 s: cara cada 0,5 s en 9,6 s, cara en las 228 muestras; hoja del tramo en 5,7 s; hoja de las 21 láminas con Pillow (FFmpeg con `%d.png` leyó solo la primera: usar Pillow).
- 2026-10-01, prueba de punta a punta (auditoría): rostro.py 10 s, mismo resultado que el piloto; hoja del tramo, bien.
