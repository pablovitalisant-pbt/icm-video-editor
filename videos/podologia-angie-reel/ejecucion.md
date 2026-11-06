# ejecucion — podologia-angie-reel

## B01

- Video principal: único video del material (WhatsApp Video 2026-11-04 at 1.19.34 PM.mp4), 17,5 s, 478 x 850, VFR.
- Estilo de edición: `podologia` (ya existía y estaba listo, referencia green-eye-nails-DYX1hWsSyS4; no se creó nada).
- Estilo de gráficos: `tipografia-cinetica` (dicho por Pablo).
- Marca: ninguna (dicho por Pablo en la parada de inicio); sin logo.
- B-roll: 0 IA y 0 propio (Pablo dijo "sin b-roll").
- Música: ninguna (el material no trae pista aparte de la voz).
- Narración: voz (no se pidió video sin voz).
- Nota: `estilos.py --lista` no muestra `podologia` (no aparece con fecha en `aprobado`), pero `estilos.py --estado podologia` dice "el estilo está listo"; se usa igual.

## B02

- Sin voz: WhisperX small dio solo "y y y y" (repetido con audio amplificado 12 dB: "¡Suscríbete!", que es un invento típico del modelo). El espectrograma no muestra líneas armónicas ni bombo: es ruido de ambiente/máquina, no música. No hay habla de nadie del material.
- Se aplica A-052: `narracion: texto`, `video_principal: ninguno`, un solo clip de 17,5 s vertical (478 x 850) con audio.
- Falta la pista de música (el material no trae ninguna): parada de B01.
- Pablo hizo la pista con Suno: `Clinical Precision.mp3` (20,01 s, 48 kHz estéreo, -15 LUFS). Ficha en `ingesta/musica-tecnico.json`. Al estar sin voz, B02 no transcribe nada más: sigue B03.

## B06

- Sin voz: cada bloque es un momento con su gráfico (el texto en pantalla). 6 momentos, 10 golpes, todos con `refuerzo de guion` salvo el cierre (`contextualización rápida`).
- `adelanto: 0` (con el -0,1 por defecto los golpes del inicio de cada bloque caían fuera de su ventana).
- Cada ventana termina 0,4 s antes del corte del bloque para dejar los 0,3 s mínimos entre gráficos; el texto desaparece antes del corte.
- Sin zoom, sin luz, sin transiciones y sin efectos: el estilo es corte seco y cámara fija (EDITING_STYLE §8, §9, §17). `encuadre` queda con una sola escala 1,0 (su `jump_cut` no cambia escala).
- Densidad: 10 golpes + 5 cortes en 15,5 s. El tramo de 6,9 a 10,0 s (texto «queda limpio») pasa de 2,5 s sin cambio; no se fuerza un corte invisible sobre la toma continua.

## B08

- `montar.py` salió con código 1: el audio del último segmento termina 0,05 s antes que el video (el clip tiene 17,498 s de imagen y 17,451 s de audio). La imagen y los cuadros están bien (15,5 s, 465 cuadros); como el video va sin voz y B09 no usa el audio de `corte.mp4`, se sigue con el archivo tal como quedó.
- Color (A-041, fuerza 0,8): luma 0,556 → 0,351 (objetivo 0,125), contraste 0,672 → 0,504 (0,439), saturación 0,177 → 0,247 (0,259), temperatura −0,018 → 0,039 (0,044), tinte −0,017 → −0,011 (−0,014). `en_limite` vacío; la lámpara blanca y el camisolín azul del material no dejan bajar más la luma sin quemar el pie.
- QA de planos: `montaje/qa-narrativo/planos.png`, un cuadro en el medio de cada bloque; los 6 bloques muestran lo que dice su plano.

## B10b

- El recorte de persona (`recorte.py`, RVM) no sirve con este material: es un plano en primera persona de unas manos y un pie, sin persona entera en cuadro; la silueta sale con la lámpara (t = 1 s) o vacía (t = 8 s). No se usa `persona(t)` ni `contorno(t)`: el material se muestra dentro de una ventana grande (43 % a 57 % del cuadro) que toca el borde de la pantalla y la palabra ocupa el negro libre, que es lo que pide la guía del estilo (punto 2: negro pleno detrás de la palabra, nunca sobre fondo cargado).
- `textos-control.json` no se genera: es la salida de `textos_graficos.py`, que compara con `subtitulos.json` y este video no lleva subtítulos (sin voz, A-052).
- La ventana del material cambia en los cortes del montaje (0 / 3 / 6 / 10 / 12 / 14,4 s), no entre dos: visto en la primera hoja, un cambio de encuadre a mitad de un plano continuo se lee como error.
- Correcciones de la crítica propia (3 vueltas, `graficos/revision.md`): el tracking negativo metía la I dentro de la G del cierre («ANGE»), se ajustó el aire entre renglones («UNA»/«UÑA», «PODOLOGÍA»/«ANGIE») y la medida del ancho ahora cuenta el tracking.
- Controles: `control-persona.json` OK (29 cuadros, 0 tapadas, 0 cortes); `variedad.json` OK (6 momentos, 0 repiten).

## B10c

- Pasada 1 `ARREGLAR` con 8 fallas: dos bordes y una muestra propias y los cinco problemas del crítico aparte (`quien: aparte`). Todas nacían en `index.html` y se arreglaron ahí:
  - la entrada `infla` crecía hasta 1,6× el tamaño final y el texto se salía de su banda sobre la imagen y del cuadro («TALÓN» cortado, «PODOLOGÍA» recortada a «ODOLOGÍA» en el cierre). Ahora crece de 0,70 a 1,0: el texto nunca pasa de su caja;
  - «UNA» se apoyaba en la tilde de «UÑA»: 150 px de aire (antes 92);
  - la primera pieza no anima la escala: el gancho se lee a tamaño final desde el primer cuadro;
  - después de cada corte quedaban 0,38 s de tarjeta negra vacía: las últimas piezas de g01 a g04 aguantan hasta 0,15 s antes de su corte (2,85 · 5,85 · 9,85 · 11,85 s), así el texto sale con el corte y no antes. `textos.json` quedó con los mismos tiempos.
- El crítico aparte no podía saber qué se quiso hacer y acertó en las cinco; la 5 (el cierre dentro de la franja de la interfaz) era consecuencia del desborde de la entrada, no de la caja.
- Pasada 2 `LISTO`: 6 bordes y 5 muestras mirados, 0 fallas, 0 medidas. El candidato que va a B11 es el de esta pasada.
- Fidelidad (`FUERA 3`) en las dos pasadas; no se puede arreglar ninguna de las tres sin romper algo, y queda para "Decidí yo" de B11:
  - `ritmo.eventos_por_min` 19,4 (banda 40,2–54,4) y `ritmo.mediana_entre_eventos_s` 2,7 (banda 1,03–1,40): el material es una toma continua de 17,5 s y el estilo de edición (`EDITING_STYLE` §8, §9, §17) es corte seco y cámara fija, sin zoom ni efectos. Subir los cambios de imagen pediría jump cuts y zooms que el estilo prohíbe; el estilo tampoco es del propio material (la referencia `green-eye-nails` es un reel de uñas con muchos planos).
  - `color.luma_media` 0,316 (banda 0,095–0,155): medido, no se puede bajar sin salirse del contraste. Con `--fuerza 0,8` (el de B08) la luma queda en 0,316 y el contraste en 0,462 (dentro de 0,373–0,505); con 0,95 la luma baja a 0,050 y el contraste a 0,237; con 1,0, luma 0,044 y contraste 0,217. La lámpara blanca y el camisolín ocupan el cuadro, y al oscurecerlos el pie se apaga: ninguna fuerza deja las dos medidas dentro a la vez (la herramienta promete 0,128 a 0,95 y mide 0,050).
- `habla.*` y `--estilo` no se usaron: sin voz (A-052).

## U02 · vuelta 2 (fondo de los gráficos)

- En B11 Pablo pidió que el fondo de los gráficos animados no sea negro sino claro, limpio y moderno, con algo de movimiento a modo de adorno sutil. Eso es el look del estilo de gráficos, no de este video: se hizo U02 sobre `tipografia-cinetica` (no se abrió otro video ni otra referencia, A-045).
- `guia.md`: punto 2 reescrito (crema cálido #F4F1EA con dos luces y un brillo que se corren despacio y un adorno de línea fina —aros punteados y una raya— al 10–20 %; la letra va en tinta #0B0B0F), punto 4 (acento naranja/rojo/borgoña sobre el claro; el oro y el blanco se retiran porque sobre claro no se leen) y los puntos 1, 7 y 9 alineados. Ajustes en `ajustes.md`, línea en `CAMBIOS.md`, `aprobado` al 2026-11-04.
- `muestra/index.html`: `fondoClaro(t)` y `adorno(t)`; hoja nueva de 5 cuadros; control de la persona en código 0 (13 cuadros, 0 tapadas, 0 cortes). Pablo aprobó el cambio y pidió el adorno, que es el que quedó.

## B10b · vuelta 2

- `index.html`: el lienzo ya no se pinta de negro; se pinta con `fondoClaro(t)` y `adorno(t)` (las mismas dos funciones que la muestra del estilo). La letra que acompañaba pasó de blanco a tinta #0B0B0F y el oro se retiró (no se lee sobre claro): el acento de cada cuadro queda en naranja o rojo. La ventana del material y sus tiempos no cambiaron.
- «UNA / UÑA»: con el fondo claro quedaba el mismo choque de la pasada 1 (la tilde de «UÑA» pegada al renglón de arriba). «UNA» pasa a etiqueta en Archivo Narrow 700, 90 px, corrida 260 px a la izquierda (campo `dx` nuevo por renglón), y «UÑA» queda en Anton 280. La caja del golpe es [65, 269, 950, 601].
- Leídos 18 cuadros sueltos (`graficos/hoja-claro.png`) antes de renderizar; no se leyó el programa entero. Control de la persona del candidato: 29 cuadros, 0 tapadas, 0 cortes.

## B10c · vuelta 2

- Pasada 1 `ARREGLAR` con 3 problemas del crítico aparte (`quien: aparte`) y ninguna falla propia en los 6 bordes y las 5 muestras. De las tres, dos se arreglaron en `index.html` y una en el mismo programa:
  - la tarjeta quedaba vacía 0,13 a 0,25 s antes de cada corte: las piezas de g01 a g04 ahora aguantan hasta el corte exacto (3,0 · 6,0 · 10,0 · 12,0 s) y salen con la animación de salida, así el texto se va cuando entra el plano nuevo. `textos.json` con los mismos tiempos;
  - el primer cuadro abría desenfocado (enfoque del propio material): el cuadro del material se congela en t=0,35 s hasta 0,35 s (`fondo(Math.max(t, 0.35))`), sin salto al soltar porque es el mismo cuadro;
  - «BORDE POR BORDE», «SE APAGA LA FRESA» y «PODOLOGÍA ANGIE» entraban a un tercio de su tamaño y se leían recién a los 0,1 s del golpe: las entradas arrancan en 0,78–0,80 de su tamaño final en vez de 0,55–0,70.
- Pasada 2 `LISTO`: 6 bordes y 5 muestras mirados (los 6 bordes y `muestras/inicio` son los que cambian; los demás están iguales a la pasada 1), 0 fallas. El candidato de 15,5 s quedó en `render/candidato.mp4` (8,8 MB), `qa_final` 14/14 en verde y la hoja de 32 cuadros en `render/hoja.png`.
- Fidelidad: los mismos `FUERA 3` de la vuelta 1 y por las mismas razones medidas (`ritmo.eventos_por_min` 19,4 y `ritmo.mediana_entre_eventos_s` 2,7: toma continua y estilo de corte seco; `color.luma_media` 0,316: con la fuerza que deja el contraste en banda no baja). No aplican `habla.*` ni `--estilo` (sin voz, A-052). Va a "Decidí yo" de B11.

## U01 + B08/B09/B10 · color claro y vivo (2026-11-05)

- Pablo en B11: "casi, lo unico que quedaria seria corregir el color grading para que los clips de video se vean mas vibrantes e iluminados". Va como U01 del estilo `podologia` (§15 y §18) y despues se vuelve a montar este video, como dice U01 paso 5; aprobado en la parada U01.
- El color nuevo se aplico desde `corte-sin-color.mp4` (el corte limpio, que se conserva) y no moviendo `corte.mp4` encima como dice B08: asi la fuente sin color no se pierde. Salida `corte-color.mp4` -> `corte.mp4`. `color-filtro.json` reescrito (mismo que arroja `--igualar` en la prueba: `eq=brightness=-0.0736:contrast=0.8304:saturation=1.7200,colorchannelmixer=rr=1.0455:gg=1.0011:bb=0.9545`).
- `color.py --medir` sobre el `corte.mp4` nuevo: luma 0,432, contraste 0,536, saturacion 0,355, piel 0,434 (antes 0,316 / 0,462 / 0,286 / 0,348). La temperatura medida sale -0,013 aunque el filtro apunta a +0,020: diferencia de definicion entre `--igualar` y `--medir`.
- B09 sin voz: `corte-voz.mp4` copiado del corte nuevo y `mezclar.py --sin-voz` con `Clinical Precision.mp3` desde 2,6 s: -14,4 LUFS, LRA 10,2, -1,2 dBTP.
- B10 `persona.mp4` vuelto a renderizar (465 cuadros, 55 s). El recorte de la persona se rehace porque `persona.mp4` cambio (si no, el motor sale con codigo 2).
- Mirar de la parada U01: `montaje/color-prueba/hoja.png` (izquierda el color anterior, derecha el nuevo, en 1 / 7 / 13,5 s).
- B10c pasada 1 (color nuevo): `autoeval.py --pasada 1` 6 bordes y 5 muestras, 0 fallas medidas; las 11 imagenes miradas, todas ok (texto legible sobre los clips mas claros, vidrio y crema sin cambios). `fidelidad.py` (sin `--estilo`, sin voz): `FUERA 6` — `ritmo.eventos_por_min` 19,4 (banda 40,2-54,4), `ritmo.mediana_entre_eventos_s` 2,7 (1,03-1,40), `color.luma_media` 0,432 / `contraste` 0,536 / `saturacion` 0,355 (bandas 0,095-0,155 / 0,373-0,505 / 0,220-0,298; las tres SOBRE por el ajuste de Pablo), `color.temperatura` -0,013 (banda 0,014-0,074, BAJO). `habla.*` "no aplica sin voz"; `subtitulos` SIN_COMPARAR (el estilo no lleva). Las de color mandan `EDITING_STYLE.md` §15 por el ajuste de Pablo (2026-11-05) y van al "Decidi yo" de B11.
- B10c pasada 1, critico aparte (`quien: aparte`), 3 problemas, ninguno se toco:
  1. Salto de nivel a 6,9 s: es la propia pista de Pablo (`Clinical Precision.mp3`): nivel medio -21,3 dB en su 2,6 s y -24,2 en el 5 s contra -13,2 dB desde su 9,3 s (el video entra a 2,6 s de la pista). La mezcla ya esta en -14,4 LUFS. Igualar eso pediria comprimir o cambiar su musica: no se hace; va al "Decidi yo" de B11.
  2. Primer cuadro blando: el material mide 478 x 850 y las ventanas lo agrandan a 1080; el congelado en 0,35 s ya usa un cuadro enfocado (comparado 0,35 contra 0,60 sin diferencia de foco). Lo que queda es la resolucion del material: no se puede recuperar.
  3. Cierre: la caida de nivel es el fundido final de la pista (0,5 y 1,5 s) y el plano abierto es el ultimo corte aprobado en B05; encuadrar mas cerrado seria cambiar el diseno de B10b que Pablo no pidio. Va al "Decidi yo" de B11.
- Pasada 2 sobre el mismo candidato: 11 de 11 heredados (`heredado: p1`), 0 fallas medidas; `--veredicto` LISTO pasada 2. (El veredicto lee la pasada mas alta y el critico solo de la 1: por eso la 2 se corrio igual.)
- B11 paso 1: `qa_final.py` dio `faststart` en rojo (el moov quedaba despues del mdat en el candidato de `render.mjs`). Se rehizo el envase sin recodificar (`ffmpeg -c copy -movflags +faststart`) y el control paso: `ok: true`, 14 controles.
- B11 paso 2: hoja de 32 cuadros en `render/hoja.png` (cuadros c01-c32 en `render/cuadros/`): los 10 golpes de los graficos, los 6 cortes y los huecos; los graficos se leen, la persona se ve en cada ventana y el color nuevo se mantiene en todo el video.
