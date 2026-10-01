# B11_revision — mirar el candidato, medirlo y corregirlo; parada de Pablo

Un solo trabajo: comprobar que el candidato cumple el estilo, el formato y el script, corregir lo que no, y que Pablo lo apruebe (v2 §22-§25, §40-§42).

## Entradas

- `videos/<id>/render/candidato.mp4` (B10), `videos/<id>/plan/plan.json` y `montaje/cortes.json`.
- `estilos/<slug>/GRAPHICS_GUIDE.md` y `EDITING_STYLE.md` §18 ("Qué NO hacer").

## Proceso

1. Control automático: `_sistema\herramientas\.venv\Scripts\python.exe _sistema\herramientas\qa_final.py videos\<id>\render\candidato.mp4 estilos\<slug>\style-system.json <formato> videos\<id>\render\qa-candidato.json --plan videos\<id>\plan\plan.json --cortes videos\<id>\montaje\cortes.json`: formato, sonoridad, sincronía de cada palabra de las frases clave y legibilidad de cada texto. Todo en verde: imprime solo `OK <ruta>`; el resultado es `ok` en el JSON (`(Get-Content videos\<id>\render\qa-candidato.json -Raw | ConvertFrom-Json).ok`) y, si es `false`, los `controles` con `ok` en `false`.
2. Mirar: hoja de 32 cuadros repartidos en el video (crear `videos\<id>\render\cuadros\` con `New-Item -ItemType Directory -Force`; por cada t, de 01 a 32 sin huecos, `ffmpeg -v error -y -ss <t> -i videos\<id>\render\candidato.mp4 -frames:v 1 -vf scale=216:-2 videos\<id>\render\cuadros\cNN.png`, y `ffmpeg -v error -y -i videos\<id>\render\cuadros\c%02d.png -vf tile=8x4 -frames:v 1 videos\<id>\render\hoja.png`), elegidos en los cambios del `EDIT_PLAN.md`. Revisar contra la GRAPHICS_GUIDE: textos dentro de la zona segura y centrados donde corresponde, un solo color de énfasis, nada tapando la cara, gráficos que se arman con la voz, saltos de la persona cubiertos, CTA y cierre.
3. Lo que falle se corrige en `visual-moments.json` (y se vuelve a B07 y B10) o, si es un componente, con un slice. El texto no se toca sin volver a B05.
4. Parada de Pablo: se le da la ruta del candidato (si pesa más de 30 MB, una vista previa en 720p: `ffmpeg -v error -y -i videos\<id>\render\candidato.mp4 -vf scale=720:-2 -c:v libx264 -crf 26 -c:a aac -b:a 128k -movflags +faststart videos\<id>\render\vista-previa.mp4`) con lo que hay que escuchar con atención (oclusivas si la voz subió mucho). Aprueba o pide cambios.
5. Si Pablo pide cambiar el DISEÑO de los gráficos (no un ajuste de un momento):
   - (a) Cuadros reales de la persona del corte (crear `videos\<id>\propuestas\` con `New-Item -ItemType Directory -Force`; `ffmpeg -v error -ss <t> -i videos\<id>\montaje\corte.mp4 -frames:v 1 -q:v 3 videos\<id>\propuestas\persona-<t>.jpg`), 3-4 de momentos distintos.
   - (b) Con Google Stitch (A-019), si está conectado (`claude mcp list` muestra `stitch`; si no, `pwsh -NoProfile -File _construccion\conectar-stitch.ps1`, con la clave en `.env`): `create_project`, y por cada dirección y pantalla `generate_screen_from_text` (`deviceType` MOBILE) con un pedido que diga: cuadro vertical 1080 × 1920 para un gráfico de Reel (no una pantalla de app: sin barras ni botones), zona segura x 65-1015 / y 270-1250, los textos exactos del plan, los colores de la marca (el acento solo como relleno detrás de letra oscura), las fuentes del estilo y TAMAÑOS EN PX (títulos ≥ 90 px, textos ≥ 52 px; sin tamaños el primer intento sale con letra chica). De la respuesta: bajar `htmlCode.downloadUrl` con `Invoke-WebRequest` a `videos\<id>\propuestas\stitch\<dirección>-<pantalla>.html`, y seguir con (c). Lo que salga mal en la foto (texto que se sale o toca el borde, espacio vacío, letra chica) se corrige con `edit_screens` sobre esa pantalla, con medidas concretas. Sin Stitch: las maquetas las escribe el agente, como sigue.
   - (b') 2-3 direcciones como maquetas HTML en `videos\<id>\propuestas\<dirección>-<pantalla>.html`: una página de 1080 × 1920 por pantalla (gancho, lista, comparación, CTA, lo que el video use), con el cuadro real de fondo, los textos reales del plan, los colores de la marca y las fuentes del estilo por `@font-face` apuntando a `estilos\<slug>\marca\fuentes\`. Antes de escribirlas, medir el ancho de cada texto con Pillow y las fuentes reales: nada fuera de la zona segura. Cada dirección distinta de verdad (por ejemplo: subtítulo con la palabra clave en bloque; tarjetas sólidas; tipografía gigante con franjas). Letra gruesa y nunca el color de acento como letra sobre el video (B11, 2026-10-01).
   - (c) Foto de cada maqueta con el Chrome de Remotion (~1 s cada una): `_sistema\remotion\node_modules\.remotion\chrome-headless-shell\win64\chrome-headless-shell-win64\chrome-headless-shell.exe --headless --disable-gpu --hide-scrollbars --allow-file-access-from-files --window-size=1080,1920 --virtual-time-budget=3000 --screenshot=<png> file:///<ruta del html con barras />`.
   - (d) Una hoja por dirección (Pillow, las fotos lado a lado) en `videos\<id>\propuestas\hoja-<dirección>.png`; mirarla y corregir lo que se vea mal.
   - (e) Parada de Pablo: se le dan las rutas de las hojas (y de los HTML, que abre con doble clic) y elige.
   - (f) La dirección elegida entra al estilo como tokens (`style-system.json`, y `tratamiento_graficos` si cambia la forma de dibujar) y a los componentes con slices, uno por componente, con tests contra un estilo fijo (`_sistema/remotion/tests/estilos/`); se ajusta `visual-moments.json` y se vuelve a B07-B10. Vale para cualquier estilo.
6. Si pide otros efectos de sonido: buscar versiones con licencia verificada que permita uso comercial en video (por ejemplo la Pixabay Content License) y evidencia de que son conocidas (WebFetch de la página: descargas y reproducciones). Parada de Pablo: se le dan las páginas para que escuche y elija. Lo que elige lo BAJA ÉL con el botón Descargar de la página (Pixabay corta las descargas por script: Cloudflare, verificado el 2026-10-01) a `estilos\<slug>\sonidos\originales\`; el agente lo carga con `sonidos/fuentes.json` (título, autor, página, licencia) y `_sistema\herramientas\sfx_kit.py` (S-039). Volver a B09 y B10.

## Salidas

- `videos/<id>/render/qa-candidato.json`, el candidato aprobado.
- Sigue B12 (entrega).

## Revisión

Parada de Pablo (punto 4).

## Medido

- 2026-10-01, piloto (render provisorio, misma estructura): la hoja de cuadros encontró títulos sin posición (resuelto con `caja`, S-038), listas chicas (72-76 px) y un gráfico corrido arriba (`y0` 420); el control automático encontró `yuvj420p` (resuelto con `--color-space bt709`).
- 2026-10-01, piloto, ronda 1 con Pablo: voz y volumen bien; pidió letra más gruesa y legible (el naranja como letra sobre el video no se leía), gráficos menos aburridos y otros whoosh/ping. Ronda 2: lienzo de Claude Design con 3 direcciones, eligió la B (tarjetas); S-039 a S-044; candidato nuevo con QA 76/76. La hoja de cuadros encontró una lista que se salía del panel (bajada a 64 px y `y0` 230), un título que el componente achicaba al 70 % (partido en dos líneas: "EL CAMBIO DE" / "PARADIGMA") y la "x" tapando la línea chica (más chica y sobre la tarjeta).
- 2026-10-01 (A-019): claude-deep conectó Stitch solo (`_construccion\conectar-stitch.ps1`, `claude mcp list` → `stitch ... Connected`) y lo usó solo (`list_projects`, `list_screens`). Ojo: `list_screens` devolvió vacío para un proyecto con pantallas ya generadas, y `list_projects` trae todos los proyectos de la cuenta (169 mil caracteres): guardar la respuesta de `generate_screen_from_text` / `edit_screens`, que trae el `htmlCode` y el `screenshot` de cada pantalla.
- 2026-10-01 (A-019): Google Stitch con el ANTES/AHORA del piloto: 34 s el primer intento (letra chica), 46 s la corrección con tamaños en px (grande y gruesa, dos textos al borde de la tarjeta). Fotos en `videos/pbravo-cambio-paradigma-reel/propuestas/stitch/`.
- 2026-10-01, prueba de punta a punta (auditoría): `_sistema\herramientas\qa_final.py` 76/76 (imprime solo `OK <ruta>`: el resultado es `ok` en el JSON); la hoja de cuadros con la carpeta `cuadros` creada antes, bien.
