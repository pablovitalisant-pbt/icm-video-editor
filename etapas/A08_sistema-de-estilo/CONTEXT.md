# A08_sistema-de-estilo — del EDITING_STYLE a tokens, fuentes, sonidos y guía de gráficos

Un solo trabajo: volver ejecutable el estilo aprobado en A07 (v2 §35, §36, §39, §43). Salen `estilos/<slug>/style-system.json` (tokens), las fuentes y el kit de efectos del estilo, y `estilos/<slug>/GRAPHICS_GUIDE.md` (qué componente usa cada función). Los componentes son de la fábrica (`_sistema/remotion/`) y sirven a todos los estilos: un estilo nuevo casi siempre reutiliza los que hay; solo se construye uno nuevo si el estilo usa algo que ninguno hace.

## Entradas

- `estilos/<slug>/EDITING_STYLE.md` aprobado (A07) y `estilos/<slug>/marca/marca.json`.
- Perfil de cada formato: `_sistema/formatos/<formato>.md`.
- Catálogo de componentes: `_sistema/remotion/COMPONENTES.md`.
- Modelo: `estilos/servicios-digitales-pbt/` (`style-system.json`, `GRAPHICS_GUIDE.md`, `marca/fuentes/`, `estilo.md` sección Sonidos).

## Proceso

1. Fuentes como archivos: bajar a `estilos/<slug>/marca/fuentes/` el archivo de cada tipografía de `marca.json`, con su licencia al lado. Si es de Google Fonts: del repositorio google/fonts (listado: `https://api.github.com/repos/google/fonts/contents/ofl/<familia en minúsculas sin espacios>`; archivo: `https://raw.githubusercontent.com/google/fonts/main/ofl/<familia>/<Archivo>%5Bwght%5D.ttf`). Si el dueño entrega sus fuentes, esas. Renombrar sin corchetes (`<Familia>-wght.ttf`: PowerShell y las URL los tratan como especiales). Medir el rango de peso de cada archivo con Pillow (`ImageFont.truetype(archivo, 20).get_variation_axes()`; una fuente estática lleva su único peso).
2. Escribir `estilos/<slug>/style-system.json` copiando la forma del modelo: `colores` por rol (de `marca.json`); `tipografias` (familia, pesos, mayúsculas, `archivo` relativo a `marca/`, `rango_peso`); `formatos.<formato>` (zona segura, bandas, tamaños y posiciones del perfil y de EDITING_STYLE: frase clave, contador, panel con `cara_y`, persona con `ojos_y`, tarjeta, rótulo de enlace con logo); `animacion` (tiempos medidos en el referente, EDITING_STYLE §7, §8, §17; si da un rango, el valor del medio; `jump_cut` con mínimo, máximo y escala cerrada); `numeros` (separadores del público del dueño); `audio` (`voz` con `lufs`, `lra_min`, `lra_max`, `tp_max` de EDITING_STYLE §11; `sfx.niveles_db` por tipo respecto de la voz, §9). Ningún valor inventado: cada uno sale de EDITING_STYLE, `marca.json` o el perfil; los que son iniciales se marcan "ajustar al ver/oír el primer render". Elegir `tratamiento_graficos`: "texto" (texto sobre el video, con sombra) o "tarjetas" (cada texto en píldora o tarjeta sólida con borde y sombra dura; tokens `formatos.<formato>.tarjetas` y colores `texto_sobre_acento` y `apagado_*`, ver el modelo y `_sistema/remotion/COMPONENTES.md`). Con video sobre fondos cargados, "tarjetas" (es lo que pidió Pablo en B11 el 2026-10-01: la letra delgada y el acento como color de letra no se leían).
   - Si la familia de títulos es variable en ancho (eje `wdth`) y se quiere un ancho fijo: instanciarla con fontTools (`python -m fontTools.varLib.instancer <archivo con wdth y wght> wdth=<valor> --update-name-table -o <Familia>-wght.ttf`), que deja solo el eje `wght`; anotar el origen y el valor en `tipografias.nota`. Así `usarFuentes` la carga igual que cualquier otra (un solo eje) y el canvas mide bien los anchos.
3. Kit de efectos del estilo: `_sistema\herramientas\.venv\Scripts\python.exe _sistema\herramientas\sfx_kit.py estilos\<slug>\sonidos --semilla 7` (los tipos son los de EDITING_STYLE §9; si el estilo usa uno que el kit no tiene, slice para agregarlo). Anotar el comando en `estilo.md` (los WAV no van a git).
4. Mapear cada fila de EDITING_STYLE §3 (y §6, §7, §8, §12, §17) a componentes de `COMPONENTES.md`. Si un tratamiento no tiene componente: contrato de slice PBT-IA para un componente GENÉRICO (todo valor sale de los tokens, nunca del estilo escrito en el código), con demo y tests; al quedar verde, su entrada en `COMPONENTES.md`.
5. Escribir `estilos/<slug>/GRAPHICS_GUIDE.md` con la forma del modelo: reglas comunes (entrada, salida, color de énfasis, zona segura, legibilidad, efectos, densidad, saltos de la persona, límites de la frase clave) y una fila por función: componentes, cuándo sí, cuándo no, parámetros y posición, relación con voz, frase clave y efectos. Al final, lo que el estilo usa y todavía no tiene componente.
6. Mirar el estilo puesto: copiar los tokens a los props de las demos (`_sistema\herramientas\.venv\Scripts\python.exe _sistema\remotion\props\sincronizar.py <slug>`), renderizar cada demo (`npx remotion render <Demo> out/catalogo/<Demo>.mp4 --props=props/<demo>.json --public-dir ../../estilos/<slug>/marca`, desde `_sistema/remotion`, en segundo plano), unirlas con `ffmpeg -f concat` en `out/catalogo/catalogo.mp4`, sacar una hoja de cuadros y compararla con las secuencias de A04 (`referencias/<id>/analisis/secuencias/`): jerarquías (línea chica y fuerte), un solo color de énfasis, gráficos que se arman por partes, colores y letras de la marca. Volver a sincronizar los props con el estilo del piloto al terminar (el mismo comando con `servicios-digitales-pbt`), porque los tests usan ese.

## Salidas

- `estilos/<slug>/marca/fuentes/` (fuentes y licencias), `estilos/<slug>/style-system.json`, `estilos/<slug>/sonidos/` (kit, WAV fuera de git, `kit.json` en git), `estilos/<slug>/GRAPHICS_GUIDE.md`.
- Componentes nuevos en `_sistema/remotion/`, si hicieron falta (con su entrada en `COMPONENTES.md`).
- El estilo queda listo para editar videos (bloque B).

## Revisión

El agente compara el catálogo con las secuencias de A04 y corrige tokens si algo no calza. No es parada de Pablo: el estilo ya lo aprobó en A07; se le muestra el catálogo como aviso.

## Medido

- 2026-10-01, `servicios-digitales-pbt`: 13 componentes genéricos construidos y verificados en 14 slices (S-010 a S-018, S-022, S-023, S-026; catálogo en `_sistema/remotion/COMPONENTES.md`); fuentes Archivo Narrow (wght 400-700) y Hanken Grotesk (100-900) de google/fonts; kit de 7 efectos generado; catálogo de 8 demos (36,5 s) renderizado en ~3 min. Comparado con las secuencias de A04: misma jerarquía de la frase clave (línea chica + línea fuerte que entra palabra por palabra en su lugar), contador que cuenta, gráficos que se arman por partes, un solo color de énfasis; diferencias buscadas (A07 §20): colores y letras de la marca, frase clave en la banda del reel.
- 2026-10-01: los componentes que miden texto (frase clave, contador, rótulo, tarjeta) tienen que medir con la fuente ya cargada: `usarFuentes` retiene un render más (S-017).
- 2026-10-01: en Chromium `filter: blur(N px)` usa desviación estándar N: el borde de una capa borrosa se oscurece hasta ~2N px hacia adentro (S-023).
