# M01_marca — la marca de un dueño: colores, tipografías, logos

Un solo trabajo: dejar la identidad de marca de un dueño (Pablo o un cliente) en `marcas/<dueño>/`, una sola vez, para que la usen sus videos (A-022, A-043). La marca no vive dentro de ningún estilo: cada video elige la suya y sus colores y letras van sobre los del estilo.

## Entradas

- La URL de la web del dueño, su manual de marca o los archivos que entregue.
- Modelo: `marcas/servicios-digitales-pbt/` (`marca.json`, logos, `fuentes/`).

## Proceso

1. Si `marcas/<dueño>/marca.json` ya existe, la marca está hecha: no se rehace (para cambiarla, Pablo lo pide).
2. Carpeta: `New-Item -ItemType Directory -Force marcas\<dueño>\fuentes`.
3. Desde la web del dueño:
   - Captura con el Chrome de Remotion: `_sistema\remotion\node_modules\.remotion\chrome-headless-shell\win64\chrome-headless-shell-win64\chrome-headless-shell.exe --headless --disable-gpu --hide-scrollbars --window-size=1280,2400 --virtual-time-budget=8000 --screenshot=marcas\<dueño>\web.png <URL>`. Mirarla a media escala (tono visual, botón, logo) y medir con Pillow el color exacto de los píxeles del botón, del fondo y de los títulos.
   - HTML y CSS con `Invoke-WebRequest -UseBasicParsing -UserAgent <navegador> -Uri <URL>` (y cada `.css` enlazado): familias de Google Fonts (`family=` en los enlaces), colores con nombre (configuración de Tailwind o variables CSS `--<nombre>: #rrggbb`) y cuántas veces se usa cada clase de color: el color con nombre más usado en botones y títulos es el acento.
   - Lo que la captura y el CSS no confirman, se pregunta a Pablo en la parada.
4. Bajar los logos y la foto del dueño a `marcas/<dueño>/` (`Invoke-WebRequest -Uri <url> -OutFile marcas\<dueño>\<archivo> -UseBasicParsing`).
5. Fuentes como archivos, en `marcas/<dueño>/fuentes/`, con su licencia al lado. De Google Fonts: listado `https://api.github.com/repos/google/fonts/contents/ofl/<familia en minúsculas sin espacios>` y archivo `https://raw.githubusercontent.com/google/fonts/main/ofl/<familia>/<Archivo>%5Bwght%5D.ttf`. Renombrar sin corchetes (`<Familia>-wght.ttf`). Medir el rango de peso con Pillow (`ImageFont.truetype(archivo, 20).get_variation_axes()`). En `marca.json`, cada tipografía lleva `archivo` (`fuentes/<archivo>`) y `rango_peso` (A-043: con eso el video la pone sobre la del estilo).
6. Escribir `marcas/<dueño>/marca.json` con la forma del modelo: cada color con su ROL (acento_principal, fondo_oscuro, fondo_claro, textos, acento_secundario, linea, positivo, negativo) y qué es en la web; tipografías con su archivo, pesos y uso; el botón de la web; logos. Si a un rol no le corresponde ningún color de la marca, se elige uno que combine y se dice en el archivo.

## Salidas

- `marcas/<dueño>/marca.json`, logos, foto, `fuentes/`.

## Revisión

Parada de Pablo, solo si la marca es nueva: lee `marcas/<dueño>/marca.json` y aprueba o corrige. Mensaje de parada con el formato de CLAUDE.md.

## Medido

- 2026-09-30, `servicios-digitales-pbt` (medido en A07, cuando la marca vivía dentro del estilo): la web usa Archivo Narrow 700 (títulos) y Hanken Grotesk 400/700 (texto) de Google Fonts, naranja #F26522 como énfasis y botón, texto #1A1C1C y #594138, fondo #F9F9F9, secciones #111111, bordes #E1BFB3. Logos `logo-pbt.png` y `logo-pbt-white.png` (864 × 258). La web no tiene rojo: el negativo #D7263D se eligió por delegación de Pablo (A-008).
- 2026-09-30: WebFetch no sirve para sacar colores ni fuentes (devuelve el texto de la página, no el CSS).
- 2026-10-01: `Invoke-WebRequest` del HTML dio las dos familias y la configuración de Tailwind con los colores con nombre; la captura con el Chrome de Remotion (1280 × 2400) salió bien en ~8 s. Sin la carpeta de destino el Chrome no guarda la captura ("Failed to write file") y no da error de salida.
- 2026-10-01: `Invoke-WebRequest -OutFile` falla sin la carpeta `fuentes`; fuentes Archivo Narrow (wght 400-700) y Hanken Grotesk (100-900) bajadas de google/fonts.
- 2026-10-03 (A-022): la marca salió de `estilos/servicios-digitales-pbt/marca/` a `marcas/servicios-digitales-pbt/` con `git mv`; los tests de la fábrica la leen desde ahí (S-047).
