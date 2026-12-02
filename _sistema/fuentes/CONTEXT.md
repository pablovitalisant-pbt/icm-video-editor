# Letras de los estilos (`_sistema/fuentes/`)

Las letras que usan los estilos del ICM, de cualquier dueño (A-043). Un estilo nombra sus letras por familia y las toma de aquí; la marca de un video puede reemplazarlas por las suyas (`marcas/<dueño>/fuentes/`).

| Familia | Archivo | Pesos (eje `wght`) | Licencia |
|---|---|---|---|
| Anton | `Anton-Regular.ttf` | fija (400) | `OFL-Anton.txt` |
| Archivo Narrow | `ArchivoNarrow-wght.ttf` | 400-700 | `OFL-ArchivoNarrow.txt` |
| Caveat | `Caveat-wght.ttf` | 400-700 | `OFL-Caveat.txt` |
| Archivo SemiCondensed | `ArchivoSemiCondensed-wght.ttf` | — | `OFL-Archivo.txt` |
| Hanken Grotesk | `HankenGrotesk-wght.ttf` | 100-900 | `OFL-HankenGrotesk.txt` |
| Playfair Display | `PlayfairDisplay-wght.ttf` | 400-900 | `OFL-PlayfairDisplay.txt` |
| Playfair Display Italic | `PlayfairDisplay-Italic-wght.ttf` | 400-900 | `OFL-PlayfairDisplay.txt` |
| Great Vibes | `GreatVibes-Regular.ttf` | fija (400) | `OFL-GreatVibes.txt` |
| Inter | `Inter-wght.ttf` | 100-900 (y opsz 14-32) | `OFL-Inter.txt` |
| DM Sans | `DMSans-wght.ttf` | 100-1000 (y opsz 9-40) | `OFL-DMSans.txt` |
| Pinyon Script | `PinyonScript-Regular.ttf` | fija (400); bajada para comparar, no la usa ningun estilo | `OFL-PinyonScript.txt` |

## Agregar una letra

Solo letras con licencia libre para uso comercial (OFL de Google Fonts).
1. Listado: `https://api.github.com/repos/google/fonts/contents/ofl/<familia en minúsculas sin espacios>`.
2. Archivo: `Invoke-WebRequest -UseBasicParsing -Uri https://raw.githubusercontent.com/google/fonts/main/ofl/<familia>/<Archivo>%5Bwght%5D.ttf -OutFile _sistema\fuentes\<Familia>-wght.ttf` (sin corchetes en el nombre; si la familia no es variable, el archivo del peso que se use, por ejemplo `<Familia>-Bold.ttf`). La licencia al lado: `OFL-<Familia>.txt` (el `OFL.txt` de la misma carpeta de google/fonts).
3. Pesos: `_sistema\herramientas\.venv\Scripts\python.exe -c "from fontTools.ttLib import TTFont; f = TTFont(r'_sistema\fuentes\<archivo>'); print([(a.axisTag, a.minValue, a.maxValue) for a in f['fvar'].axes] if 'fvar' in f else 'fija')"`.
4. Una fila en la tabla de arriba.

## Usarla

- En la página del motor: `@font-face{font-family:'<Familia>';src:url('../../../_sistema/fuentes/<archivo>');font-weight:<pesos>;font-display:block}`.
- En `Montaje` (Remotion): B10 copia esta carpeta a `render/publico/fuentes/`; `style-system.json` → `tipografias.*.archivo` = `fuentes/<archivo>`.

