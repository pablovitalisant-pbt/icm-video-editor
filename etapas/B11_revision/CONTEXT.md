# B11_revision — mirar el candidato, medirlo y corregirlo; parada de Pablo

Un solo trabajo: comprobar que el candidato cumple el estilo, el formato y el script, corregir lo que no, y que Pablo lo apruebe (v2 §22-§25, §40-§42).

## Entradas

- `videos/<id>/render/candidato.mp4` (B10), `videos/<id>/plan/plan.json` y `montaje/cortes.json`.
- `estilos/<slug>/GRAPHICS_GUIDE.md` y `EDITING_STYLE.md` §18 ("Qué NO hacer").

## Proceso

1. Control automático: `_sistema\herramientas\.venv\Scripts\python.exe _sistema\herramientas\qa_final.py videos\<id>\render\candidato.mp4 estilos\<slug>\style-system.json <formato> videos\<id>\render\qa-candidato.json --plan videos\<id>\plan\plan.json --cortes videos\<id>\montaje\cortes.json`: formato, sonoridad, sincronía de cada palabra de las frases clave y legibilidad de cada texto. Todo en verde.
2. Mirar: hoja de 32 cuadros repartidos en el video (`ffmpeg -v error -y -ss <t> -i candidato.mp4 -frames:v 1 -vf scale=216:-2 cuadros\cNN.png` por cada t, y `ffmpeg -i cuadros\c%02d.png -vf tile=8x4 -frames:v 1 hoja.png`), elegidos en los cambios del `EDIT_PLAN.md`. Revisar contra la GRAPHICS_GUIDE: textos dentro de la zona segura y centrados donde corresponde, un solo color de énfasis, nada tapando la cara, gráficos que se arman con la voz, saltos de la persona cubiertos, CTA y cierre.
3. Lo que falle se corrige en `visual-moments.json` (y se vuelve a B07 y B10) o, si es un componente, con un slice. El texto no se toca sin volver a B05.
4. Parada de Pablo: se le manda el candidato (si pesa más de 30 MB, una vista previa en 720p: `ffmpeg -i candidato.mp4 -vf scale=720:-2 -c:v libx264 -crf 26 -c:a aac -b:a 128k -movflags +faststart vista-previa.mp4`) con lo que hay que escuchar con atención (oclusivas si la voz subió mucho). Aprueba o pide cambios.
5. Si Pablo pide cambiar el DISEÑO de los gráficos (no un ajuste de un momento): (a) el Director (Claude Code no tiene la herramienta) propone 2-3 direcciones en un lienzo de Claude Design (Artifact tipo Design; para el piloto: "Gráficos PBT — propuestas"), con cuadros reales del video de fondo y los textos reales del plan, anchos medidos con las fuentes reales (Pillow); (b) Pablo elige; (c) la dirección elegida entra al estilo como tokens (`style-system.json`, y `tratamiento_graficos` si cambia la forma de dibujar) y a los componentes con slices, uno por componente, con tests contra un estilo fijo (`_sistema/remotion/tests/estilos/`); (d) se ajusta `visual-moments.json` y se vuelve a B07-B10. Vale para cualquier estilo.
6. Si pide otros efectos de sonido: buscar versiones con licencia verificada que permita uso comercial en video (por ejemplo la Pixabay Content License) y evidencia de que son conocidas (descargas de la página), mostrárselas con su página, bajar solo las que apruebe a `estilos/<slug>/sonidos/originales/` y cargarlas con `sonidos/fuentes.json` y `_sistema\herramientas\sfx_kit.py` (S-039). Volver a B09 y B10.

## Salidas

- `videos/<id>/render/qa-candidato.json`, el candidato aprobado.
- Sigue B12 (entrega).

## Revisión

Parada de Pablo (punto 4).

## Medido

- 2026-10-01, piloto (render provisorio, misma estructura): la hoja de cuadros encontró títulos sin posición (resuelto con `caja`, S-038), listas chicas (72-76 px) y un gráfico corrido arriba (`y0` 420); el control automático encontró `yuvj420p` (resuelto con `--color-space bt709`).
- 2026-10-01, piloto, ronda 1 con Pablo: voz y volumen bien; pidió letra más gruesa y legible (el naranja como letra sobre el video no se leía), gráficos menos aburridos y otros whoosh/ping. Ronda 2: lienzo de Claude Design con 3 direcciones, eligió la B (tarjetas); S-039 a S-044; candidato nuevo con QA 76/76. La hoja de cuadros encontró una lista que se salía del panel (bajada a 64 px y `y0` 230), un título que el componente achicaba al 70 % (partido en dos líneas: "EL CAMBIO DE" / "PARADIGMA") y la "x" tapando la línea chica (más chica y sobre la tarjeta).
