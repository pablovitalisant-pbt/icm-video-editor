# A07_estilo — escribir el estilo: gramática del referente + marca del dueño

Un solo trabajo: convertir el análisis de la referencia (A04-A06) en reglas generales de edición, con la identidad de marca del dueño del estilo y traducidas a cada formato (v2 §9 paso 24, §32; C-4; A-011, A-013, A-015). Sale `estilos/<slug>/EDITING_STYLE.md`.

## Entradas

- `estilos/<slug>/estilo.md` (A01: nombre, dueño, marca, referencia).
- `referencias/<id>/analisis/reference-visual.json`, `reference-audio.json`, `reference-narrative.json` y `reference-technical.json` (A02-A06). No hace falta volver a mirar hojas ni espectrogramas: si una regla necesita un dato que no está en esos JSON, se vuelve a la etapa que lo mide.
- La marca del dueño: URL de su web, manual de marca o archivos que entregue.
- Perfil de cada formato que se vaya a usar: `_sistema/formatos/reel.md` (el de largo, cuando exista).
- Modelo: `estilos/servicios-digitales-pbt/` (EDITING_STYLE.md, marca/marca.json, estilo.md).

## Proceso

1. Marca, desde la web del dueño en el navegador integrado (herramienta Claude_Browser): con JavaScript en la página, contar los colores de texto, fondos y bordes calculados (`getComputedStyle`), las familias tipográficas con peso, los enlaces de fuentes (Google Fonts), el estilo de los botones y las imágenes de logo. Mirar una captura a media escala para entender el tono visual.
2. Bajar los logos y la foto del dueño a `estilos/<slug>/marca/` (`Invoke-WebRequest -Uri <url> -OutFile estilos\<slug>\marca\<archivo> -UseBasicParsing`).
3. Escribir `estilos/<slug>/marca/marca.json`: cada color con su ROL (acento_principal, fondo_oscuro, fondo_claro, textos, acento_secundario, linea, positivo, negativo), qué es en la web y qué color del referente reemplaza (roles de `colores_observados` en reference-visual.json); tipografías con su uso en video; el botón de la web (modelo del rótulo de enlace); logos. Si a un rol no le corresponde ningún color de la marca, Claude elige uno que combine y lo dice en el archivo.
4. Si el formato no tiene perfil en `_sistema/formatos/`, escribirlo (técnico, zonas seguras verificadas en la web con fuente, composición, ritmo, entregables). Datos de plataformas: buscarlos, citarlos y fecharlos.
5. Escribir `estilos/<slug>/EDITING_STYLE.md` con estas 20 secciones: identidad visual, ritmo, tratamiento por función narrativa, reglas de edición, frases clave, texto en pantalla, motion graphics y animación, transiciones, diseño sonoro, música, voz, paneles y pantalla dividida, quitar el fondo, b-roll, color, composición, zoom y punch-in, qué NO hacer, excepciones, traducción del referente a cada formato. Cada regla: general y condicional ("cuando pasa X, se hace Y"), con el ejemplo del referente en segundos entre corchetes. La estructura narrativa del referente no pasa al estilo (A-015). Los tamaños en píxeles que no se midieron se marcan "(ajustar en el primer render)".
6. Completar `estilos/<slug>/estilo.md` con cómo reutilizar el estilo (copiar la carpeta y cambiar la marca).

## Salidas

- `estilos/<slug>/marca/` (`marca.json`, logos, foto).
- `estilos/<slug>/EDITING_STYLE.md`.
- `_sistema/formatos/<formato>.md`, si no existía.
- Sigue A08 (Style System y gráficos).

## Revisión

Parada de Pablo: lee `EDITING_STYLE.md` y `marca/marca.json` y aprueba o corrige (el estilo va a mandar en todos los videos de ese dueño). El agente le manda: la tabla de la sección 20 y los colores y tipografías elegidos.

## Medido

- 2026-09-30, `servicios-digitales-pbt`: la web usa Archivo Narrow 700 (títulos) y Hanken Grotesk 400/700 (texto) de Google Fonts, naranja #F26522 como énfasis y botón, texto #1A1C1C y #594138, fondo #F9F9F9, secciones #111111, bordes #E1BFB3, WhatsApp #25D366. Logos `logo-pbt.png` y `logo-pbt-white.png` (864 × 258). La web no tiene rojo: el negativo #D7263D lo eligió Claude.
- 2026-09-30: WebFetch no sirve para sacar colores ni fuentes (devuelve el texto de la página, no el CSS); el navegador integrado con JavaScript sí.
- 2026-09-30: zonas seguras de Reels (14 % arriba, 35 % abajo, 21 % × 40 % abajo a la derecha, 6 % a los costados) tomadas de Hopper HQ, que las atribuye a Meta; no se encontró la página de Meta con esos números.
