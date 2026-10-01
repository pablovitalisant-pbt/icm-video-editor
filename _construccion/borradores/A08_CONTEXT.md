# A08_sistema-de-estilo — del EDITING_STYLE a tokens, componentes y guía de gráficos

Un solo trabajo: volver ejecutable el estilo aprobado en A07 (v2 §35, §36, §39, §43). Salen `estilos/<slug>/style-system.json` (tokens), los archivos de fuente del estilo y `estilos/<slug>/GRAPHICS_GUIDE.md` (qué componente usa cada función). Los componentes son de la fábrica (`_sistema/remotion/`) y sirven a todos los estilos: un estilo nuevo casi siempre reutiliza los que hay; solo se construye uno nuevo si el estilo usa algo que ninguno hace.

## Entradas

- `estilos/<slug>/EDITING_STYLE.md` aprobado (A07) y `estilos/<slug>/marca/marca.json`.
- Perfil de cada formato: `_sistema/formatos/<formato>.md`.
- Catálogo de componentes: `_sistema/remotion/COMPONENTES.md`.
- Modelo: `estilos/servicios-digitales-pbt/` (`style-system.json`, `GRAPHICS_GUIDE.md`, `marca/fuentes/`).

## Proceso

1. Fuentes como archivos: bajar a `estilos/<slug>/marca/fuentes/` el archivo de cada tipografía de `marca.json`, con su licencia al lado. Si es de Google Fonts: de github.com/google/fonts (`https://raw.githubusercontent.com/google/fonts/main/ofl/<familia en minúsculas sin espacios>/<Archivo>%5Bwght%5D.ttf`; el listado de la carpeta está en `https://api.github.com/repos/google/fonts/contents/ofl/<familia>`). Si el dueño entrega sus fuentes, esas. Renombrar sin corchetes (`<Familia>-wght.ttf`): PowerShell y las URL los tratan como especiales.
2. Escribir `estilos/<slug>/style-system.json` copiando la forma del modelo: `colores` por rol (de `marca.json`), `tipografias` (familia, pesos, mayúsculas, `archivo` relativo a `marca/`), `formatos.<formato>` (zona segura, bandas y tamaños del perfil y de EDITING_STYLE), `animacion` (tiempos medidos en el referente, de EDITING_STYLE §7, §8, §17; si da un rango, el valor del medio), `numeros` (separadores del público del dueño). Ningún valor inventado: cada uno sale de EDITING_STYLE, `marca.json` o el perfil.
3. Mapear cada fila de EDITING_STYLE §3 (y §6, §7, §8, §12, §17) a componentes de `COMPONENTES.md`. Si un tratamiento no tiene componente: contrato de slice PBT-IA para un componente GENÉRICO (todo valor sale de los tokens, nunca del estilo escrito en el código), con demo y tests; al quedar verde, su entrada en `COMPONENTES.md`.
4. Escribir `estilos/<slug>/GRAPHICS_GUIDE.md` con la forma del modelo: reglas comunes (entrada, salida, un acento por pantalla, zona segura, legibilidad, efectos) y una fila por función: componentes, cuándo sí, cuándo no, parámetros y posición, relación con voz, frase clave y efectos. Al final, lo que el estilo usa y todavía no tiene componente.
5. Mirar el estilo puesto: renders de las demos (`npx remotion render <Demo> out/<demo>.mp4 --props=props/<demo>.json --public-dir <ruta a estilos/<slug>/marca>`, desde `_sistema/remotion`) con los tokens del estilo nuevo (copiarlos a la clave `estilo` de los props con `props/sincronizar.py` cambiando el estilo), unidos con FFmpeg en un catálogo, y compararlo con las secuencias de A04 (`referencias/<id>/analisis/secuencias/`): mismo ritmo de entrada, mismas jerarquías, colores de la marca.

## Salidas

- `estilos/<slug>/marca/fuentes/` (fuentes y licencias).
- `estilos/<slug>/style-system.json`.
- `estilos/<slug>/GRAPHICS_GUIDE.md`.
- Componentes nuevos en `_sistema/remotion/`, si hicieron falta (con su entrada en `COMPONENTES.md`).
- El estilo queda listo para editar videos (bloque B).

## Revisión

El agente compara el catálogo con las secuencias de A04 y corrige tokens si algo no calza (los valores "ajustar en el primer render" de EDITING_STYLE se corrigen aquí, en `style-system.json`). No es parada de Pablo: el estilo ya lo aprobó en A07; se le muestra el catálogo como aviso.

## Medido

