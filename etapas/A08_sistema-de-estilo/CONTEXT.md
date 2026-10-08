# A08_sistema-de-estilo — del EDITING_STYLE a valores de edición

Un solo trabajo: volver ejecutable el estilo de edición escrito en A07 (v2 §35, §43; A-022). Sale `estilos/edicion/<slug>/style-system.json` (los valores que leen `Montaje` y las herramientas de audio). Los sonidos no son del estilo: están en la biblioteca `sonidos/` (A-031).

Los gráficos no salen de aquí: los escribe B10b con el estilo de gráficos del video (A-023).

## Entradas

- `estilos/edicion/<slug>/EDITING_STYLE.md` y `medidas.json` (A07); `ajustes.md` si existe (cambios de Pablo con U01).
- `marcas/<dueño>/marca.json` y `marcas/<dueño>/fuentes/` (M01).
- Perfil de cada formato: `_sistema/formatos/<formato>.md`.
- `sonidos/efectos/kit.json`: solo los nombres de los efectos que existen.
- Modelo: `estilos/edicion/servicios-digitales-pbt/` (`style-system.json`, `estilo.md` sección Sonidos); con música, `audio.musica` de `estilos/edicion/servicios-digitales-pbt-jack-roberts/style-system.json`.

## Proceso

1. Escribir `estilos/edicion/<slug>/style-system.json` copiando la forma del modelo, con todas sus claves (`Montaje` las valida):
   - `colores` por rol y `tipografias` (familia, pesos, mayúsculas, `archivo` relativo a la carpeta de la marca, `rango_peso`), de `marca.json`. Si `marca.json` no trae `archivo` o `rango_peso`: el archivo es el de esa familia en `marcas/<dueño>/fuentes/` y el rango se mide (`_sistema\herramientas\.venv\Scripts\python.exe -c "from fontTools.ttLib import TTFont; f = TTFont(r'<archivo>'); print([(a.axisTag, a.minValue, a.maxValue) for a in f['fvar'].axes])"`). `Montaje` carga esas fuentes en cada render aunque el video no lleve ningún texto suyo.
   - `formatos.<formato>`: `ancho`, `alto`, `fps`, `zona_segura`, `persona` (con `ojos_y`) y `panel` (`y`, `margen_x`, `cara_y`) del perfil y de EDITING_STYLE; las demás claves del modelo se copian tal cual.
   - `animacion`: tiempos medidos en el referente (EDITING_STYLE §7, §8, §17; si da un rango, el valor del medio; `jump_cut` con mínimo, máximo y escala cerrada). Las claves del modelo que el referente no tiene (por ejemplo `palabra`, `contador`, `brillo`, `maquina_de_escribir`) se copian del modelo tal cual: las leen componentes de Remotion que el editor ya no usa, pero la forma tiene que estar completa.
   - `numeros` (separadores del público del dueño) y `audio` (`voz` con `lufs`, `lra_min`, `lra_max`, `tp_max` de EDITING_STYLE §11; `sfx.niveles_db` por tipo respecto de la voz, §9: solo los sonidos que el estilo usa, con sus nombres de `sonidos/efectos/kit.json`; `musica`: `null` si EDITING_STYLE §10 dice que el estilo no lleva música y, si la lleva, {`nivel_db`: los dB bajo la voz de §10, en negativo; `ducking_db`: lo que dice §10, o 0; `entra_s`: 0.0; `fundido_entrada_s`: 0.5; `fundido_salida_s`: 1.5}).
   - `formatos.<formato>.subtitulos` (A-041): si EDITING_STYLE §5 dice que no hay subtítulos continuos, `{"activo": false}`; si hay, todas las claves del modelo `estilos/edicion/servicios-digitales-pbt-jack-roberts/style-system.json` (`activo`, `palabras_max`, `caracteres_max`, `pausa_corte_s`, `mayusculas`, `quitar_puntuacion`, `sostener_s`, `fuente` (una familia de `tipografias`), `peso`, `letra_px`, `color`, `color_activa`, `caja` o `contorno`, `animacion` (`corte` o `pop`), `ancho_max`, `centro_y_partida`, `centro_y_completa`), con los valores de §5; los que §5 no mide quedan como en el modelo y se marcan en `nota`.
   - `color` (A-041): `{"objetivo": {luma_media, contraste, saturacion, temperatura, tinte, vineta}, "fuerza": 0.8}` con la mediana de cada `color.*` de `medidas.json`; sin ninguna, no se escribe `color` (B08 no toca el color).
   - `montaje` (A-041): `pausa_max_s` = la mediana de `habla.pausa_p90_s` de `medidas.json`, entre 0,15 y 0,8; `pausa_deja_s` = el menor entre 0,15 y `pausa_max_s`; `pps_objetivo` = la mediana de `habla.palabras_por_s`; `velocidad_max` = 1,15. Sin `medidas.json` o sin esas medidas, no se escribe `montaje` (B06 corta como antes).
   - `tratamiento_graficos`: el del modelo (lo leen los componentes de gráficos de Remotion, que el editor ya no usa).
   - Ningún valor inventado: cada uno sale de EDITING_STYLE, `medidas.json` (la mediana de su medida: `voz.lufs` y `voz.lra` para `audio.voz`, `musica.bajo_la_voz_db` en negativo para `audio.musica.nivel_db`), `marca.json` o el perfil; un valor que trae `ajustes.md` manda sobre los demás; los que son iniciales se marcan "ajustar al ver/oír el primer render".
2. Sonidos del estilo: no se genera nada (la biblioteca ya los tiene). Comprobar que cada sonido de EDITING_STYLE §9 existe: `(Get-Content sonidos\efectos\kit.json -Raw | ConvertFrom-Json).archivos.PSObject.Properties.Name`. Si el estilo pide uno que no está, se usa el más cercano y se anota en `ejecucion.md` (agregar uno es de `etapas/U01_actualizar-edicion/CONTEXT.md`). En `estilo.md`, sección Sonidos: qué sonidos de la biblioteca usa el estilo y si lleva música.
3. Crear `estilos/edicion/<slug>/CAMBIOS.md` con el encabezado `# CAMBIOS — <nombre del estilo>` y la línea `Un renglón por cambio: fecha · qué pidió Pablo · qué se cambió · por qué.`
4. Con el chequeo de "Revisión" en verde, escribir en el frontmatter de `estilos/edicion/<slug>/estilo.md`: `aprobado: <AAAA-MM-DD> (chequeo de A08, sin parada: A-027)`. Esa fecha es la que hace elegible al estilo (`_sistema\herramientas\.venv\Scripts\python.exe _sistema\herramientas\estilos.py --lista`). Al ampliar un estilo con referencias nuevas, la fecha se reemplaza por la nueva y `CAMBIOS.md` lleva una línea con las referencias agregadas; si `CAMBIOS.md` ya existe, no se vuelve a crear (paso 3).

## Salidas

- `estilos/edicion/<slug>/style-system.json`, `CAMBIOS.md`.
- El estilo de edición queda listo para editar videos (bloque B), combinado con cualquier estilo de gráficos.

## Revisión

Sin parada de Pablo (A-027). Chequeo propio, antes del paso 4: cada nombre de `audio.sfx.niveles_db` existe en `sonidos/efectos/kit.json`; `audio.musica` dice lo mismo que EDITING_STYLE §10; cada valor de `style-system.json` se puede rastrear a EDITING_STYLE, `marca.json` o el perfil, y el JSON tiene las mismas claves que el modelo en el primer nivel, en `formatos.<formato>` y en `animacion`. `Montaje` recién lo valida al renderizar el primer video (B10). Si el pedido era solo crear el estilo: mensaje `FIN` (formato de CLAUDE.md) con las rutas de `EDITING_STYLE.md` y `style-system.json` y, en "Decidí yo", lo que se decidió en la sección 21 de `EDITING_STYLE.md` donde las referencias no coincidían (máximo 3 líneas). Si era editar un video, se sigue con B01 sin parar.

## Medido

- 2026-10-01, `servicios-digitales-pbt`: 13 componentes genéricos construidos y verificados (S-010 a S-018, S-022, S-023, S-026; catálogo en `_sistema/remotion/COMPONENTES.md`); fuentes Archivo Narrow (wght 400-700) y Hanken Grotesk (100-900) de google/fonts; kit de 7 efectos generado; catálogo de 8 demos (36,5 s) renderizado en ~3 min. Comparado con las secuencias de A04: misma jerarquía de la frase clave (línea chica + línea fuerte que entra palabra por palabra en su lugar), contador que cuenta, gráficos que se arman por partes, un solo color de énfasis; diferencias buscadas (A07 §20): colores y letras de la marca, frase clave en la banda del reel.
- 2026-10-01: los componentes que miden texto (frase clave, contador, rótulo, tarjeta) tienen que medir con la fuente ya cargada: `usarFuentes` retiene un render más (S-017).
- 2026-10-01: en Chromium `filter: blur(N px)` usa desviación estándar N: el borde de una capa borrosa se oscurece hasta ~2N px hacia adentro (S-023).
- 2026-10-01, prueba de punta a punta (auditoría): `Invoke-WebRequest -OutFile` falla sin la carpeta `fuentes`; el `python` del sistema no tiene fontTools (`ModuleNotFoundError`), el del entorno sí (instancer de Archivo a `wdth=87.5` en 4 s); sfx_kit 1 s (7 sonidos por síntesis); sincronizar + 2 demos con `_sistema\herramientas\fondo.ps1` 56 s; concat y vuelta al estilo del piloto, bien (props sin cambios en git).
- 2026-10-01, prueba de punta a punta (un agente solo, estilo `servicios-digitales-pbt-ali-abdaal`): la demo de persona falló porque el estilo nuevo no permite jump cut con escala distinta de 1 y la demo usa 1,2 ("Encuadre: escala 1.2 fuera del rango permitido"). Una demo que choca con un límite del estilo se deja fuera del catálogo y se anota; no es un error del estilo.
- 2026-10-03 (A-022, A-023): esta etapa ya no baja fuentes (M01), no mapea componentes ni escribe `GRAPHICS_GUIDE.md` ni renderiza el catálogo de demos de Remotion: los gráficos son del estilo de gráficos (bloque G). Las líneas de arriba sobre componentes y catálogo quedan como historia de los dos primeros videos.
- 2026-10-03, prueba de A07 + A08 con las etapas nuevas (un agente solo, estilo de prueba sobre la referencia ya analizada `referencias/ali-abdaal-gtRqbbiWU30`): 2,3 min, 32 turnos; `EDITING_STYLE.md` de 17 KB con las 20 secciones, `style-system.json` con las claves del modelo, kit de 7 efectos, `CAMBIOS.md` y `ejecucion.md`. `marca.json` de Pablo no trae `archivo` ni `rango_peso`: los midió con fontTools (Archivo Narrow 400-700, Hanken Grotesk 100-900).
- 2026-10-04 (A-031, A-030): esta etapa ya no genera un kit de sonidos por estilo (la biblioteca es `sonidos/`) y escribe `audio.musica` cuando el estilo lleva música. Comprobado con `servicios-digitales-pbt-jack-roberts`: su §10 dice música continua ~13 dB bajo la voz y sin ducking → `audio.musica` = {`nivel_db`: −13, `ducking_db`: 0, ...}; los 15 nombres de su `audio.sfx.niveles_db` están en `sonidos/efectos/kit.json`.
