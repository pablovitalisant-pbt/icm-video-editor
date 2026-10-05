# B11_revision — mirar el candidato, medirlo y corregirlo; parada de Pablo

Un solo trabajo: comprobar que el candidato cumple los dos estilos, el formato y el script, corregir lo que no, y que Pablo lo apruebe (v2 §22-§25, §40-§42).

## Entradas

- `videos/<id>/render/candidato.mp4` (B10c) y, de la crítica, el `lector.json` de la última vuelta (`videos/<id>/graficos/critica/r<N>/lector.json`: sus notas y sus problemas), `videos/<id>/plan/plan.json`, `montaje/cortes.json` y `graficos/paquetes.json` (qué gráfico hay en cada segundo).
- `estilos/edicion/<edicion>/EDITING_STYLE.md` §18 ("Qué NO hacer") y `estilos/edicion/<edicion>/style-system.json`.
- `_sistema/graficos/REVISAR.md` y `estilos/graficos/<graficos>/DESIGN.md` §8 (qué sí y qué no).

## Proceso

1. Control automático: `_sistema\herramientas\.venv\Scripts\python.exe _sistema\herramientas\qa_final.py videos\<id>\render\candidato.mp4 estilos\edicion\<edicion>\style-system.json <formato> videos\<id>\render\qa-candidato.json --plan videos\<id>\plan\plan.json --cortes videos\<id>\montaje\cortes.json`: formato y sonoridad. Todo en verde: imprime solo `OK <ruta>`; el resultado es `ok` en el JSON (`(Get-Content videos\<id>\render\qa-candidato.json -Raw | ConvertFrom-Json).ok`) y, si es `false`, los `controles` con `ok` en `false`. (La sincronía y la legibilidad de los gráficos ya las controló `check` en B10b.)
   Y la cara (S-046), en segundo plano con `_sistema\herramientas\fondo.ps1` (~2,5 min con 50 s de reel): `_sistema\herramientas\.venv\Scripts\python.exe _sistema\herramientas\qa_cara.py videos\<id>\render\candidato.mp4 videos\<id>\plan\plan.json videos\<id>\render\publico videos\<id>\render\qa-cara.json`. Ningún tramo `TAPA LA CARA`: ojos, nariz y boca a la vista (frente, barbilla y barba pueden quedar bajo un gráfico; un gráfico a pantalla completa no cuenta). Un tramo marcado se busca por su tiempo en `graficos/paquetes.json`: ese gráfico se corre o se achica en su archivo (B10b pasos 4 a 9).
2. Mirar: hoja de 32 cuadros repartidos en el video (crear `videos\<id>\render\cuadros\` con `New-Item -ItemType Directory -Force`; por cada t, de 01 a 32 sin huecos, `ffmpeg -v error -y -ss <t> -i videos\<id>\render\candidato.mp4 -frames:v 1 -vf scale=216:-2 videos\<id>\render\cuadros\cNN.png`, y `ffmpeg -v error -y -i videos\<id>\render\cuadros\c%02d.png -vf tile=8x4 -frames:v 1 videos\<id>\render\hoja.png`), elegidos en los golpes de los gráficos y en los cambios del `EDIT_PLAN.md`. Revisar: cada gráfico contra `_sistema/graficos/REVISAR.md` (se entiende la idea, es específico, se lee, no tapa la cara, no repite al anterior); saltos de la persona cubiertos; CTA y cierre.
3. Lo que falle se corrige sin avisar, cada cosa en su lugar: un gráfico → su archivo (B10b pasos 4 a 9) y, al terminar, el render final de la capa (B10c paso 6); qué gráfico lleva una idea, o un encuadre, un panel o un efecto → `visual-moments.json` (B06) y de ahí B07 en adelante; la sonoridad → B09 desde su paso 1 con los valores de `audio` del `style-system.json` del estilo del video, después B10 y el paso 8 de B10b. El texto dicho no se toca sin volver a B05.
4. Parada de Pablo, con el mensaje de parada de CLAUDE.md: en "Decidí yo", si la crítica de B10c terminó en `TOPE`, cada criterio que quedó bajo 8 con su nota y el gráfico, y si alguna vuelta la juzgó el mismo que corrige (la línea `AVISO` del veredicto de B10c), eso (si no cabe en las tres líneas, va el resumen y la lista entera queda en `ejecucion.md`); en "Mirar", la ruta del candidato (si pesa más de 30 MB, una vista previa en 720p: `ffmpeg -v error -y -i videos\<id>\render\candidato.mp4 -vf scale=720:-2 -c:v libx264 -crf 26 -c:a aac -b:a 128k -movflags +faststart videos\<id>\render\vista-previa.mp4`) con lo que hay que escuchar con atención (oclusivas si la voz subió mucho). Aprueba o pide cambios.
5. Los cambios que pide Pablo, que pueden venir como notas por tiempo ("0:42 — el título tapa la cara"): cada nota se ubica por su segundo en `graficos/paquetes.json` y en `plan/EDIT_PLAN.md`, y se decide de qué es:
   - de este video (ese gráfico, ese momento, ese corte) → se corrige como en el paso 3 y se cambia solo lo anotado;
   - del look de los gráficos en general ("la letra más gruesa", "que entren más rápido") → `etapas/U02_actualizar-graficos/CONTEXT.md`, y al volver se rehacen los gráficos de este video (B10b desde el paso 2);
   - del montaje en general o de los sonidos ("otros whoosh", "menos zoom") → `etapas/U01_actualizar-edicion/CONTEXT.md`, y al volver se sigue desde la etapa que corresponda (B06, B07 o B09).
   Después de cada vuelta se repiten los pasos 1 y 2 antes de volver a mostrar.

## Salidas

- `videos/<id>/render/qa-candidato.json`, `qa-cara.json`, el candidato aprobado.
- Sigue B12 (entrega).

## Revisión

Parada de Pablo (punto 4).

## Medido

- 2026-10-01, piloto (render provisorio, misma estructura): la hoja de cuadros encontró títulos sin posición (resuelto con `caja`, S-038), listas chicas (72-76 px) y un gráfico corrido arriba (`y0` 420); el control automático encontró `yuvj420p` (resuelto con `--color-space bt709`).
- 2026-10-01, piloto, ronda 1 con Pablo: voz y volumen bien; pidió letra más gruesa y legible (el naranja como letra sobre el video no se leía), gráficos menos aburridos y otros whoosh/ping. Ronda 2: lienzo de propuestas con 3 direcciones, eligió la B (tarjetas); S-039 a S-044; candidato nuevo con QA 76/76. La hoja de cuadros encontró una lista que se salía del panel (bajada a 64 px y `y0` 230), un título que el componente achicaba al 70 % (partido en dos líneas: "EL CAMBIO DE" / "PARADIGMA") y la "x" tapando la línea chica (más chica y sobre la tarjeta).
- 2026-10-01 (A-019): un agente conectó Stitch por su servidor MCP y lo usó solo (`list_projects`, `list_screens`). Ojo: `list_screens` devolvió vacío para un proyecto con pantallas ya generadas, y `list_projects` trae todos los proyectos de la cuenta (169 mil caracteres): guardar la respuesta de `generate_screen_from_text` / `edit_screens`, que trae el `htmlCode` y el `screenshot` de cada pantalla.
- 2026-10-01 (A-019): Google Stitch con el ANTES/AHORA del piloto: 34 s el primer intento (letra chica), 46 s la corrección con tamaños en px (grande y gruesa, dos textos al borde de la tarjeta). Fotos en `videos/pbravo-cambio-paradigma-reel/propuestas/stitch/`.
- 2026-10-01, prueba de punta a punta (auditoría): `_sistema\herramientas\qa_final.py` 76/76 (imprime solo `OK <ruta>`: el resultado es `ok` en el JSON); la hoja de cuadros con la carpeta `cuadros` creada antes, bien.
- 2026-10-03 (A-022, A-023): los pasos para cambiar el diseño de los gráficos y los sonidos salieron de esta etapa (ahora U02 y U01). Las líneas de arriba sobre Stitch, maquetas y componentes son historia de los dos primeros videos.
- 2026-10-03, `pbravo-cambio-paradigma-reel-2` (candidato = `persona.mp4` + capa de HyperFrames): `_sistema\herramientas\qa_final.py` 15 de 15 controles (formato y sonoridad; sin frases clave de Remotion no hay controles de sincronía aquí); `_sistema\herramientas\qa_cara.py` sin cambios, `OK`, 0 tramos; vista previa en 720p de 9 MB; paró con el mensaje de parada.
- 2026-10-03, `pbravo-cambio-paradigma-reel-2`, segunda vuelta (un agente solo, retomando la misma conversación, con cinco notas por tiempo escritas en lugar de Pablo: "0:07 el título se ve chico en una pantalla casi vacía...", "0:14 la bifurcación es muy chica: baja a la persona y dale más lugar"...): 44 min, 204 turnos. Ubicó cada nota en su gráfico por el segundo, las trató como "de este video", cambió solo esos cinco gráficos (uno pasó a panel, con la persona abajo; otro a pantalla completa) y rehízo plan, video de la persona, capa y candidato; `_sistema\herramientas\qa_graficos.py`, `_sistema\herramientas\qa_final.py` y `_sistema\herramientas\qa_cara.py` en verde; paró otra vez con el mensaje de parada.
- 2026-10-03, `pbravo-cambio-paradigma-reel-3` y `-reel-4` (tercera y cuarta corrida, un agente solo): `_sistema\herramientas\qa_final.py` y `_sistema\herramientas\qa_cara.py` en verde a la primera en las dos (119 muestras con cara, ningún tramo tapado; el control de la cara en segundo plano, 109 s); hoja de 32 cuadros y vista previa de 720p (8,6 a 9,6 MB) porque el candidato pesa 85 a 95 MB. En la tercera, la hoja le mostró al agente un panel vacío de 1,6 s y lo corrigió volviendo a B10b.
- 2026-10-03, sexta corrida (`pbravo-cambio-paradigma-reel-7`): `_sistema\herramientas\qa_final.py` y `_sistema\herramientas\qa_cara.py` en verde; al revisar, el agente encontró que B09 había masterizado la voz con el valor por defecto de la herramienta (−16,7 LUFS) y no con el del estilo (−18,2), la rehízo y volvió a armar el candidato.
