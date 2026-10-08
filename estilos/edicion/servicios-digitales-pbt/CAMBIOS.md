# CAMBIOS — Servicios Digitales PBT

Un renglón por cambio: fecha · qué pidió Pablo · qué se cambió · por qué.
- 2026-10-04 · Pablo: 'que la biblioteca de efectos de sonido sea global, es decir, que cualquier estilo de video pueda usar los sonidos de cualquier otro estilo' · la carpeta `sonidos/` de este estilo pasó a la biblioteca `sonidos/efectos/` de la raíz (A-031); `estilo.md`, sección Sonidos · los sonidos son los mismos, byte a byte; ni `EDITING_STYLE.md` ni `style-system.json` cambian.
2026-10-08 · A-041 (Pablo: pausas segun el estilo y cambios de velocidad) · `style-system.json`: bloque `montaje` (pausa_max_s, pausa_deja_s, pps_objetivo, velocidad_max) sacado de `medidas.json` · B06 corta las pausas y acelera el habla como las referencias.
2026-10-08 · A-041 (Pablo: subtitulos palabra por palabra) · `formatos.reel.subtitulos` con las claves que leen `subtitulos.py` y `_sistema/motor/subtitulos.mjs`, tomadas de EDITING_STYLE §5 · los subtitulos que el estilo describe ahora se dibujan.
2026-10-08 · A-041 (Pablo: color del video) · `style-system.json`: bloque `color` (objetivo de la mediana de `color.*` de `medidas.json`, fuerza 0,8); la referencia se midio con `color.py --medir` · B08 lleva el corte a ese color.
