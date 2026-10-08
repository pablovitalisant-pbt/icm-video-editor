# ejecucion — pbravo-ortodoncia-reel

Lo que pasó en cada etapa y lo que el agente decidió por defecto (A-020). Los valores que mandan están en `video.md`, `script-lock.json`, `visual-moments.json` y en los estilos; esto es el registro, no la fuente.

## B02 — tramo

- Sin guion: el tramo lo eligió el agente. **0,0 – 152,7 s** (todo el testimonio). Quedan afuera el rótulo blanco del logo (152,75–155,5) y la toma falsa final (155,5–160,7).

## B03 — visual

- El material **no es una grabación de cámara**: es una pieza horizontal 1920 × 1080 ya montada, con dos personas en cuadro. Un recorte vertical apretado dejaría a alguien afuera y el estilo prohíbe el zoom y el reencuadre sobre la persona (§16–17). Se usa el diseño **"Persona + panel"** de `reel.md`, que además es el estado base del estilo (§12).
- Corrida del 2026-10-07 con A-037 (el material apaisado se pasa a vertical toma por toma): `encuadres.py` → 42 tomas en 27 planos, 28 `habla`, 5 `una`, 4 `apilado`, 5 `completo`; los ojos quedan en `ojos_lienzo` y 424,9–771,6 (mediana 503,1). Se miró la hoja entera (4 recortes).
- **Dos propuestas cambiadas a mano**, por mirar la hoja:
  - toma **15** (46,676–47,177 s, 0,5 s): venía `apilado` con dos «personas» — son las caras dibujadas de la lámina del cepillado, no hay nadie. Se puso `completo`. No la usa el corte (el tramo 3 termina en 34,366).
  - toma **37** (143,313–143,643 s): venía `una` con una cara detectada en el cuadro **fundido** que va de la mamá al plano del doctor y Paola (a 143,2 el cuadro está lavado a blanco). Se puso `completo`. Sí importa: los últimos cuadros del tramo 10 (142,913–143,219) caen en esa toma, y con `una` el corte mostraba el recorte de una cara que no está.
- Las demás propuestas se comprobaron contra el guion y calzan: el tramo 3 (Paola), el 5 y el 6 (Paola), el 8 (la mamá) y el 4 y el 12 (el doctor) están encuadrados en quien los dice.
- Tomás 19 (74,315–77,657) y **20** (77,677–78,712) salen de su ventana quieta (`se_sale`); la 19 no se usa y la 20 sí (arranque del tramo 4). Va al "Decidí yo" de B11.

## B05 — script lock

- Opción 1 (la eligió Pablo, parada de B05). 12 tramos, 54,6 s estimados.
- **Dos frases se escribieron a mano** (tramos 2 y 12): WhisperX destrozó los nombres propios y sin eso el video nombra mal a la clínica.
- **Tramo 3, borde del final (tolerancia aceptada).** El lock pide cortar en 34,143 (fin de "tratamiento."). Medido con `ffmpeg silencedetect` sobre 33,6–35,5 s: **no hay silencio ahí** (ni a −32 dB ni a −26 dB), y WhisperX pone "¿Cuéntale" en 34,163–35,124. `cortes.py` corta igual en **34,366**, unos 0,20 s dentro del arranque de "¿Cuéntale". Se probó pedir 34,155 y 34,143: da lo mismo. Se deja el valor honesto en el lock y un corte seco de 0,20 s dentro de la palabra. Se juzga en la parada de B11.
- **Prueba de `--silencio_min 0.2`: descartada.** Da arranque negativo en el tramo 1 (raw −0,050) y "¿Cómo" desaparece de `palabras`. Se usan los valores documentados.

## B06 — momentos visuales

- **Sin cortes de encuadre, sin zoom de énfasis y sin transición de luz.** Motivo: el material es apaisado y el estilo (§16–17) no admite jump cuts de encuadre; el encuadre cerrado único que permite (escala 1,25, 0,6–0,8 s) no hace falta, porque los 17 cortes de la persona caen todos bajo un panel (momentos 1–7) o bajo la pantalla completa del CTA (momento 8).
- `persona_ojos_y: 324.0` = la mediana de los ojos medida en B03 (`rostro.json`). **Sin verificar:** esa altura es del cuadro de origen (1080 de alto) y el lienzo del reel tiene 1920; cómo escala `Montaje` material apaisado no está documentado. Se mira en el primer render (B08) y en la parada de B11. → **Corregido el 2026-10-07 (A-037):** con el corte ya vertical, la altura de los ojos es la que mide el reencuadre, y `persona_ojos_y` se puso por momento con la mediana de `ojos_lienzo` de las tomas de ese momento (m1 508,4 · m2 508,4 · m3 544,0 · m4 598,2 · m5 690,7 · m6 458,7 · m7 456,9; m8 no lleva panel). El valor 324,0 era del cuadro apaisado y ya no aplica.
- **`persona_ojos_y` vuelto a poner por el mínimo, no por la mediana (2026-10-07, A-037).** La mediana de `ojos_lienzo` del momento deja la cara de la toma más alta por detrás del panel: medido sobre el candidato, en el momento 4 los ojos quedaban en y 928 y en el 5 en y 872, o sea arriba del borde del panel (y 960) — la cara tapada, que B06 paso 6 prohíbe. La causa es la dispersión de `ojos_lienzo` dentro de un momento (m5: 460,4 a 771,6). Con un solo valor por momento, el único que garantiza que ninguna toma se meta en el panel es el **mínimo de las tomas que duran 0,1 s o más** de ese momento: así la toma más alta queda justo en el objetivo (`panel.cara_y` 1125) y las demás más abajo, nunca más arriba. Valores nuevos: m1 508,4 · m2 494,2 · m3 424,9 · m4 424,9 · m5 460,4 · m6 432,0 · m7 456,9 (m8 no lleva panel). Las tomas `apilado` de menos de 0,1 s (11, 22, 24: 0,20 / 0,02 / 0,02 s) quedan afuera del mínimo: son cuadros sueltos y bajarlos habría empujado al resto hasta 300 px más abajo. Se probó antes de renderizar, con la cara medida sobre `rostro-persona.json` y la imagen corrida lo que cambia cada valor: los 7 gráficos con panel pasan de 0 a 0 % de rasgos tapados (el mínimo de la caja de rasgos pasa de 852–1089 a 1055–1113). Va al "Decidí yo" de B11.
- **Momento 2 arranca en 7,82**, no en el corte de tramo (7,55): el primer golpe de su gráfico tiene que caer cuando el doctor dice su nombre ("Montañez", 8,31), y como máximo 0,5 s después del inicio de la ventana.
- **Momento 4 lleva panel y gráfico** ("EL DÍA DEL RETIRO", un solo golpe) para que los dos cortes de la pregunta del retiro (22,375 y 24,660) caigan bajo un panel (paso 5 de B06). La frase "el retiro" queda colgando y el gráfico la nombra (lectura en frío, punto 4).
- **Tres textos cambiados por el revisor** (`armar_graficos.py --revisar` marca que entraban antes de decirse, más de 0,6 s):
  - "DR. JESÚS MONTAÑEZ" → **"DR. MONTAÑEZ"** y el golpe movido a la palabra "Montañez" (8,21).
  - "UN MUY BUEN TRABAJO" → **"EL DOCTOR MONTAÑEZ"**: "buen" se dice 0,84 s después del golpe y no se puede atrasar el golpe sin romper la regla del último golpe a 1,5 s del fin.
  - "EL ANTES Y DESPUÉS" → anclado a "antes" (32,36) en vez de a "sorprendida": entra justo cuando lo dice.
- El gráfico "ORTODONCIA" se ancla a la palabra **"ortodoxo"** (9,63), que es lo que WhisperX oyó de "ortodoncia": el ancla se resuelve contra las palabras del montaje, no contra el audio.
- **Sin música**: el material no trae (`musica: ninguna` en `video.md`) y `sonidos/musica/pistas.json` está vacío. El estilo la lleva, pero sin pista el video sale sin música (§19) y se avisa en el reporte.
- **Las ventanas de los momentos siguen la palabra que nombra la idea, no el corte del tramo.** Por eso quedan hasta ~1,4 s corridas respecto de los cortes reales de `cortes.json`: a 15,39–16,29 el doctor todavía dice "Pues el principio fue" sobre la placa anterior y el cambio entra en "doloroso". El paso 4 de B06 lo pide así (el momento empieza en la palabra del primer golpe) y el paso 7 lo chequea ("un primer golpe tarde"). Se intentó correr las 7 ventanas a los cortes reales y el revisor las rechazaba; se volvió a las ventanas ancladas a la palabra.
- `armar_graficos.py --revisar … --estilo estilos\graficos\glass-morphism` → **`OK 8 gráficos`**, los 8 con pictograma y golpes en las tres zonas que pide la tabla (los 8 en `banda` salvo el 8, `pantalla`).

## B07 — plan

- `armar_plan.py` → `OK videos\pbravo-ortodoncia-reel\plan`, `{"capas": 0, "paneles": 7, "efectos": 11}`. **Vuelto a correr el 2026-10-07** con los `persona_ojos_y` nuevos (ver B06): mismos 7 paneles, mismos 11 efectos.
- **Densidad:** contados a mano sobre `EDIT_PLAN.md`, ~40 cambios de imagen en 55,57 s (1,39 s por cambio), dentro del 0,9–2,5 s del reel. Quedan 7 huecos de más de 2,5 s; el más largo (~4,7 s) cae dentro del plano único de la mamá entre 38,91 y 43,60. No se agregan cambios ahí: el estilo (§16–17) prohíbe los jump cuts de encuadre y todos los cortes de persona ya caen bajo un panel o bajo la pantalla del CTA.

## B08 — corte

- `cortes.py` → `montaje\cortes.json` (18 segmentos, 11 cortes entre tramos, 6 cortes de pausa, 1,54 s de silencio quitado). **Corrida del 2026-10-07 (A-037):** `montar.py` → `montaje\corte-apaisado.mp4` (55,6333 s, 1669 cuadros, 30 fps, 1920 × 1080, diferencia contra el plan 0,0333 s) y `reencuadre.py` → `montaje\corte.mp4`: **1080 × 1920**, 1669 cuadros, 55,6 s (12,9 s `una`, 42,3 s `habla`, 0,3 s `apilado`, 0,1 s `completo`), 31 s de render. El corte es **vertical desde acá**: B10 ya no reencuadra nada.
- `reencuadre.py` avisa `AVISO: la persona se sale de su ventana en las tomas 20`. Es la misma toma 20 que B03 marcó `se_sale` (77,677–78,712 s, el arranque del tramo del retiro) y que sí usa el corte: la ventana sigue a la persona y se mira en la parada de B11. Va al "Decidí yo".
- Los rótulos quemados en el material (nombres abajo a la izquierda) quedan cortados por el recorte; es del material y no se puede arreglar acá.
- Nota vieja, ya no aplica: la corrida anterior dejó `corte.mp4` apaisado (1920 × 1080) y `Montaje` lo recortaba a una banda fija de 463 px (24 % del alto). Con A-037 ese camino se abandonó.
- `ubicar.py` → `montaje\qa-narrativo\ubicacion.json`: cadena en orden ascendente, 10 de 12 líneas ubicadas. Las líneas 3 y 12 no se ubican: no es que falte audio, es que WhisperX no lo transcribe bien en voz baja y con nombres propios. Comprobado antes de darlo por bueno: el corte 14,9–22,5 s re-transcrito con +22 dB devuelve "…nunca había tenido brackets pero ya después profi, apuntando tratamiento" (la línea 3 está ahí, entera), y la línea 12 sale como "Nos esperamos aquí en New York Tenta con el piste en Cancún, con las brazas abiertas". El audio está y está completo; el que falla es el transcriptor. Queda anotado para B11.
- Una comprobación por correlación de onda se descartó: `montar.py` procesa el audio (resample y filtros) y las correlaciones daban ≤0,18 incluso en tramos con habla confirmada. No sirve para verificar el montaje.

## B09 — voz y mezcla

- `master_voz.py` → `montaje\corte-voz.mp4`: **−13,5 LUFS**, LRA 2,9 LU, −1,7 dBTP (el estilo pide −13,5 / 2,5–3,5 / −1,0). Cumple.
- **Sin música.** `video.md` dice `musica: ninguna`, `sonidos/musica/pistas.json` está vacío y no hay otra fuente de pista. `mezclar.py` avisa "el estilo lleva música y no se dio pista" y termina `OK`: `montaje\mezcla.wav`, −13,5 LUFS, LRA 2,5, −1,7 dBTP, con los 11 efectos de `plan\efectos.json` (ninguno faltante). Va también en el "Decidí yo" de B11.

## B10 — render (corrida del 2026-10-07, A-037)

- `render\publico\`: fuentes, logo y foto de `marcas\servicios-digitales-pbt\` + `montaje\corte-voz.mp4` y `montaje\mezcla.wav`.
- `Montaje` (segundo plano, log `render\render.log`) → `render\persona.mp4`: 1667 cuadros, **29,9 MB, 106 s**. El corte ya es vertical (B08 lo pasó con `reencuadre.py`), así que acá no se reencuadra nada: el plan solo baja a la persona lo necesario para que sus ojos caigan en `panel.cara_y` (y 1125).
- **Medido sobre `persona.mp4`:** la imagen de la persona arranca entre y 440 y y 668 en todo el video (menos el tramo del CTA, 52,0–55,57 s, donde ocupa el lienzo entero). El panel de los gráficos (y 0–960) la tapa siempre. Los ojos quedan en y 1110 de mediana (`graficos\rostro-persona.json`: 112 muestras, 111 con cara, alto de cara mediano 543, movimiento 62 px en x y 186 en y).

### Nota vieja (corrida anterior, ya no aplica)

- `Montaje` dejó `render\persona.mp4` (13,7 MB, 55,57 s): el material apaisado recortado a la banda de abajo del lienzo. La banda arranca donde termina el panel de los gráficos, **y 1457** (medido sobre el cuadro de 0,45 s del candidato: el panel se corta entre y 1440 y y 1460), o sea **463 px de los 1920, el 24 % del alto del reel**. Con A-037 ese camino se abandonó.
- El candidato sale de `persona.mp4` + la mezcla de B09: `render\candidato.mp4` (24,5 MB, 55,57 s).
- **Un blanco de unos 4 cuadros en el corte de tramo 5→6** (montaje 28,64 s): muestreado sobre `persona.mp4` a 28,60 / 28,633 / 28,667 / 28,70 / 28,733 s, la banda de la persona está lavada en blanco hasta 28,70 y normal en 28,733; el panel de los gráficos no se interrumpe. **El blanco es del propio material**: muestreado sobre `material\raw.mp4` a 89,40 / 89,50 / 89,60 / 89,66 / 89,72 s, la lámina del raw está lavada en blanco entre 89,60 y 89,66 y normal en 89,72; el segmento 5 del montaje termina en raw 89,69, o sea **en medio de ese destello del material**, y el segmento 6 arranca en 91,323, ya pasado. El estilo pide "corte seco, siempre" (§8) y prohíbe las transiciones animadas (§18), pero corregirlo es mover el corte del segmento 5 (B08 `cortes.py`): eso corre todos los tiempos del montaje que vienen después y con ellos las 8 ventanas de los gráficos, así que invalida las 5 vueltas ya juzgadas. No se toca y va a "Decidí yo" de B11.

## B10b — gráficos

- 8 gráficos con el kit de `glass-morphism` (`graficos\compositions\g01..g08.html`), uno por momento de B06; `graficos\paquetes.json` trae las 8 ventanas contiguas (0,0–55,572 s), 20 golpes y los 28 segundos de `check_at`; `qa_graficos.py` y el candidato, en verde.
- **Las salidas de g06 y g07 no suben como pide el §7 del DESIGN.md** (`y −60`, `power2.in`): bajan (`y 80` y `y 150`, `power2.out`) y se achican. El resto del §7 sí: arrancan 0,35 s antes del fin de la ventana y la opacidad baja en los últimos 2 cuadros. El cambio lo pidió la crítica (vuelta 4: la medida leía la salida de g07 como un corte de 33 ms porque solo veía el último cuadro de opacidad) y es la excepción que el propio §7 admite ("otras salidas del motor valen cuando cuentan la idea").

## B10c — crítica

- 5 vueltas, cada una con su lector aparte (`graficos\critica\r1..r5\lector.json`, todos con `quien: aparte`); qué cambió en cada vuelta y por qué está en `graficos\critica\critica.json` y no se repite acá.
- Veredicto **`TOPE`** (el tope de 5 vueltas): idea 6, legibilidad 8, movimiento 8, ritmo 7, look 8, sincronía 9, composición 8, terminación 8. Bajo 8 quedaron **idea 6** (fallas 7 y 8: g05 y g07) y **ritmo 7** (falla 17: g05, g06 y g07, los tres leídos como "una columna"). Van en "Decidí yo" de B11. Ninguna vuelta la juzgó el mismo que corrige: no hubo línea `AVISO`.
- Las vueltas 4 y 5 no movieron ninguna nota: la 5 (la última) hizo escalera a g06 y le sacó a g07 la caja de la vuelta 4, que era la falla 8 nueva que el lector había marcado ahí; el lector igual leyó los tres como la misma columna.
- **El render final de la capa (paso 6) falló**: `ERROR: los gráficos g01 y g02 se pisan`, `FIN 2 0 s`. Las ventanas de `paquetes.json` no se pisan en segundos (g01 termina en 7,82 y g02 arranca en 7,82) y ese borde compartido no cae en un cuadro entero (7,82 × 30 = 234,6), así que el aviso viene del redondeo a cuadros de la herramienta y no del plan; no se cambió ninguna ventana, porque tocarlas invalida lo que ya juzgaron las 5 vueltas. La herramienta no deja la capa a medias: `graficos\capa.webm` (22:50) y el candidato (22:51) son los de la vuelta 5, o sea que **el candidato queda con la capa sin el desenfoque de movimiento**, que es lo que la etapa manda hacer cuando este paso falla. Va en "Decidí yo" de B11.

## B10c — autoevaluación del candidato (A-036, corrida del 2026-10-07)

- Arranca del candidato de la vuelta 5: el que quedó con la capa **sin** desenfoque de movimiento porque el paso 7 de la corrida anterior falló (ver arriba).
- **Pasada 1** (`graficos\autoeval\p1\`): 20 bordes y 5 muestras, sin fallas medidas (55,573 s, −13,5 LUFS, pico −1,7 dBTP). El crítico aparte fue un subagente con el contexto limpio que leyó `LECTOR.md`; dejó `"quien": "aparte"`, sin línea `AVISO`. Veredicto **`ARREGLAR`: 7 fallas** (4 las marqué yo, 3 el crítico; las coincidencias se contaron una vez).
- Falla **borde 19 `desfasado`** (y el problema 2 del crítico): a los 51,6 s se juntan dos cosas. (a) g07 terminaba de apagarse en su último cuadro (7,014 + 0,066 = 7,08 = su `duracion_s`), así que la lista se veía encima del CTA que entra con el primero: el apagado se movió a 6,90, que es lo que dice la receta de la regla 13 del motor. (b) g08 arrancaba con 0,46 s del solo mosaico: el arreglo que pedía el crítico (adelantar el nombre de la clínica) **no se puede**, porque el nombre entraría antes de que se diga (falla `desfasado`, y el golpe está anclado a la palabra "aquí"). Se hizo lo que sí se puede: el mosaico queda armado antes del primer golpe (entrada de 0,26 s con 0,035 s de separación entre tarjetas: termina en 0,44 s) en vez de a los 0,70 s. `g07.html` y `g08.html`, con las reglas del paso 4 de B10b.
- Falla **muestra `inicio` `coherencia`** (y el problema 3 del crítico): los dos primeros cuadros salían borrosos por la entrada con desenfoque. `visual-moments.json` tenía `entrada_desenfoque: true` y el estilo la prohíbe (§8: "Sin entrada con desenfoque al principio"; §18, "Qué NO hacer"). Se puso en `false` y se volvió a correr B07 (`armar_plan.py` → `{"capas": 0, "paneles": 7, "efectos": 11}`) y B10 (`Montaje` → `render\persona.mp4`, 132 s) antes de la vuelta.
- **Lo que no se intentó** (paso 6, tercer punto): las fallas `salto` de los bordes 03 y 12, las dos del propio material (el destello blanco del raw 8,29–8,47 s y el de 89,60–89,66 s, ya anotados en B10). Arreglarlas es mover cortes que están en el `script-lock.json` que Pablo aprobó en B05, y con ellos las 8 ventanas de los gráficos y los 20 bordes; el material no trae otro borde limpio en esos dos lugares. Van a "Decidí yo" de B11.
- Con lo arreglable arreglado: `vuelta_graficos.py videos\pbravo-ortodoncia-reel` (log `graficos\vuelta.log`) → los 7 pasos `OK`, `OK vuelta lista`, 874 s (la capa se llevó 716 s). El candidato nuevo trae la capa con los dos arreglos y la persona sin la entrada con desenfoque.
- **Pasada 2** (`graficos\autoeval\p2\`): miré las 20 imágenes de bordes y las 5 muestras. Las tres fallas arregladas quedaron bien: el primer cuadro sale nítido (muestra `inicio`), el fantasma de g07 a los 51,59 s no está, y el mosaico del CTA ya está armado cuando entra el golpe. `--veredicto` → **`ARREGLAR`: 3 fallas**, las tres que no se pueden arreglar acá (bordes 03 y 12, el blanco del material; borde 19, el arranque del CTA). No había nada arreglable en esta pasada.
- **El crítico no vuelve a correr** (es solo de la pasada 1): sus tres problemas quedaron cubiertos por las marcas de la pasada 2 (los dos primeros como bordes 03 y 19, el tercero como arreglado).
- **Paso 7**: `capa_final.py` (log `graficos\capa-final.log`) → `ERROR: los gráficos g01 y g02 se pisan`, `FIN 2 0 s`, igual que en la corrida anterior. Las ventanas de los 8 gráficos son contiguas y sus bordes (7,82 · 16,29 · 23,37 · 25,88 · 36,16 · 44,52 · 51,6) no caen en cuadros enteros a 30 fps (7,82 × 30 = 234,6 y así todos menos 51,6 y 0); el control de la herramienta, que no está documentado en su sección de `CONTEXT.md`, los lee como pisados. No se toca: cambiar los bordes es cambiar los momentos de B06 y, con ellos, el plan, el render de la persona y las 8 ventanas, por una diferencia de hasta 0,03 s. **El candidato queda con la capa sin el desenfoque de movimiento** (la que dejó `vuelta_graficos.py`, que pasó `qa_graficos.py`), que es lo que B10c manda hacer cuando este paso falla. Va a "Decidí yo" de B11.

## B11 — revisión

- Paso 1: `qa_final.py` sobre el candidato → `OK`. `qa_cara.py` → `OK ningun grafico tapa la cara (111 muestras con cara)`, `FIN 0 87 s`.
- Paso 2: hoja de 32 cuadros (los 28 segundos de `check_at` + los cortes de tramo 12,675 / 22,0 / 27,695 / 28,64, los más lejos de cualquier `check_at`), revisada contra `REVISAR.md`: los 8 gráficos salen, el CTA está completo y ninguna cara queda tapada. La única anomalía es el blanco del propio material en el corte 5→6, ya anotado en B10.
- Paso 4 (parada): Pablo **rechaza el candidato** y pide que no se corrija; esta corrida fue una prueba para él y la corrección la hará desde el miércoles con Opus 5.5.
- **La corrida se cierra acá, sin B12**: no se escribieron `final\FINAL.mp4` ni `REPORTE.md`. Lo que iba en "Decidí yo" (idea 6 y ritmo 7 de la crítica, las salidas de g06/g07, la capa sin el desenfoque de movimiento del paso 6, el blanco del material en 28,64 s, el corte 0,20 s dentro de "¿Cuéntale", la falta de música) queda sin resolver por decisión de Pablo, no por arreglo pendiente.

## B11 — revisión (corrida del 2026-10-07)

- Paso 1: `qa_final.py` → `OK` (escrito en `render\qa-candidato.json`); `qa_cara.py` → `OK ningun grafico tapa la cara (111 muestras con cara)`, 85 s.
- Paso 2: hoja de 32 cuadros (`render\cuadros\c01..c32.png` y `render\hoja.png`): los 28 segundos de `check_at` más los cuatro cortes más lejos de cualquier `check_at` (12,675 · 22,0 · 27,695 · 28,64). Los 8 gráficos salen, cada uno se entiende y no repite al anterior, el CTA está completo y ninguna cara queda tapada. La única anomalía es el blanco del propio material en el corte 5→6 (borde 12).
- Paso 3: nada que corregir; el candidato es el que dejó la vuelta de B10c.
- Paso 4 (parada): Pablo ve el candidato. Lo que va en "Decidí yo" (la lista entera; en el mensaje va el resumen):

| Qué | De dónde | Por qué no se arregló |
|---|---|---|
| bordes 03 y 12: el blanco del propio material en los cortes de 7,55 s y 28,64 s | B10c pasada 2 | arreglarlo es mover cortes del `script-lock.json` que Pablo aprobó en B05, y con ellos las 8 ventanas de los gráficos y los 20 bordes; el material no trae otro borde limpio ahí |
| borde 19: el CTA entra con el mosaico y sin texto hasta los 52,35 s | B10c pasada 2 | el golpe del nombre está anclado a la palabra "aquí" y adelantarlo lo haría entrar antes de que se diga; el fantasma de g07 que marcó el crítico ya no está |
| la capa quedó sin el desenfoque de movimiento | B10c paso 7 | `capa_final.py` da `ERROR: los gráficos g01 y g02 se pisan` (bordes de ventana que no caen en cuadros enteros); los bordes son los momentos de B06 |
| sin música | B09 | el material no trae pista y `sonidos/musica/pistas.json` está vacío |
| el corte de 0,20 s dentro de "¿Cuéntale" (34,05 s) | B05 | es el borde que el lock aceptó con tolerancia |
| las salidas de g06 y g07 bajan en vez de subir | B10b | lo admite el §7 del `DESIGN.md` ("otras salidas del motor valen cuando cuentan la idea") |

- El crítico fue un subagente aparte (`"quien": "aparte"`): no hay línea `AVISO`. Sus tres problemas quedaron cubiertos por los bordes 03 y 19 y por la muestra `inicio` (arreglada).

## B06 — momentos visuales (corrida del 2026-10-08)

- **`persona_ojos_y` por tramos, no por momento.** Medido sobre el candidato de la corrida anterior, entre los momentos 4 y 5 la persona subía 36 px de golpe sin que hubiera corte ahí (borde 10 de la autoevaluación): los valores por momento (m4 424,9 · m5 460,4) cambian justo en el borde de 25,88 s, que no es un corte. Se agruparon los momentos en **tramos seguidos sin corte entre ellos** y se puso **un solo valor por tramo**, el punto medio entre el mínimo y el máximo de los valores por momento de ese tramo (minimax: reparte el cambio de encuadre y no arrima ninguna toma al borde del panel): tramo A (m1–m5) = `(424,9 + 508,4) / 2` = **466,7**; tramo B (m6–m7) = `(432,0 + 456,9) / 2` = **444,5**. Los 7 paneles de `visual-moments.json` quedan en 466,7 (m1–m5) y 444,5 (m6–m7); m8 sigue sin panel.
- **Verificado antes de renderizar** con la regla de B06 (ninguna toma con los ojos arriba del borde del panel, y 960): el desplazamiento de la imagen al cambiar el valor mueve la caja de rasgos en la misma cantidad, `y0_nuevo = y0_viejo + (valor_viejo − valor_nuevo)`, o sea +41,8 para m1, +27,5 para m2, +41,8 para m3/m4, +6,3 para m5, +12,5 para m6/m7. El cambio entre los dos tramos (22,2 px) cae en el borde de 36,16 s y ningún borde de la autoevaluación lo marca como salto.
- Lo demás de B06 (ventanas ancladas a la palabra, los tres textos cambiados por el revisor, sin música) está en la corrida del 2026-10-07 y no cambió.

## B07 — plan (corrida del 2026-10-08)

- `armar_plan.py` → `OK videos\pbravo-ortodoncia-reel\plan`, `{"capas": 0, "paneles": 7, "efectos": 11}`: los mismos 7 paneles y los mismos 11 efectos, con las ventanas contiguas 0,0–7,82 · 7,82–16,29 · 16,29–23,37 · 23,37–25,88 · 25,88–36,16 (466,7) y 36,16–44,52 · 44,52–51,6 (444,5).

## B10 — render (corrida del 2026-10-08)

- `Montaje` (log `render\render.log`) → `render\persona.mp4`: 1667 cuadros, **27,9 MB, 141 s**, con los `persona_ojos_y` por tramos. Comando: `npx remotion render Montaje ..\..\videos\pbravo-ortodoncia-reel\render\persona.mp4 --props=..\..\videos\pbravo-ortodoncia-reel\plan\plan.json --public-dir=..\..\videos\pbravo-ortodoncia-reel\render\publico --pixel-format yuv420p --color-space bt709`.

## B10b — gráficos (corrida del 2026-10-08)

- Paso 1: `rostro.py` sobre el `persona.mp4` nuevo (`--cada 0.5`) → `graficos\rostro-persona.json`: 112 muestras, **111 con cara**, `ojos_y_mediana` 1163,84, `ojos_y_p10_p90` [1080,82 · 1287,15], alto de cara mediano 544,11. Se volvió a medir porque la persona cambió de altura: la medición anterior no valía.
- Paso 2: `armar_graficos.py` → `graficos\paquetes.json` reconstruido. `rasgos.y0` guardado: g01 1068 · g02 1058 · g03 1011 · g04 999 · g05 1024 · g06 1005 · g07 1000 (los 7 por encima de 960 con 39 px o más de margen; g08 no lleva panel). Predichos con la regla de arriba: 1070,7 · 1050,5 · 995,2 · 991,2 · 1027,7 · 1004,5 · 1001,4; la diferencia es la que mete la medición nueva, y todos quedaron del lado seguro.
- Paso 5: `vuelta_graficos.py` → los 7 pasos en verde (lint, check, revisar_kit, franjas, capa render, `qa_graficos`, candidato): `OK vuelta lista`, **FIN 0 776 s**. El candidato se rehizo con la capa nueva.

## B10c — autoevaluación del candidato (A-036, corrida del 2026-10-08)

- `autoeval.py --pasada 1` → 20 bordes y 5 muestras en `graficos\autoeval\p1\`. Revisadas las 25 láminas: **6 no ok** (03 `salto`, 08 `desfasado`, 10 `salto`, 11 `salto`, 12 `salto`, 19 `desfasado`); las 5 muestras ok.
- **`--veredicto` leyó una pasada 2 vieja** (de la corrida anterior) y devolvió `pasada 2` con los textos y el crítico de aquella: la herramienta toma la pasada más alta que encuentra. Se resolvió tratando mi `p1` como pasada 1, aplicando el arreglo y volviendo a correr `--pasada 2` (que sobrescribió las imágenes viejas) y escribiendo yo la revisión de `p2`.
- El único arreglo que salió de la pasada 1 fue el del borde 10: la subida de 36 px a 25,88 s, ya resuelta en B06 con los valores por tramos (ver arriba). Bordes 03, 11 y 12: el blanco del propio material. Bordes 08 y 19: los huecos de 0,45 s y 0,35 s entre la salida de un gráfico y la entrada del siguiente (abajo).
- `autoeval.py --pasada 2` sobre el candidato corregido y revisión mía de las 25 láminas: **4 no ok** (03 `salto`, 08 `desfasado`, 12 `salto`, 19 `desfasado`), las 5 muestras ok. **El borde 10 quedó ok**: el salto de 25,88 s desapareció, que era el objetivo del cambio de B06. El borde 11 pasó a ok: el cuadro lavado que se le adjudicaba es el del corte de 28,64 s y le toca al borde 12.
- `autoeval.py --veredicto` → `ARREGLAR pasada 2` con esas 4 fallas. Ninguna es arreglable sin mover lo que el lock fijó, así que **no se renderizó otra vez**: B10c manda pasar al paso 7.
- Paso 7: `capa_final.py` → `ERROR: los gráficos g01 y g02 se pisan`, `FIN 2 0 s` (mismo aviso que en la corrida anterior: las ventanas son contiguas y sus bordes no caen en cuadros enteros a 30 fps). **El candidato queda con la capa sin el desenfoque de movimiento**, que es lo que la etapa manda cuando este paso falla. Va a "Decidí yo" de B11.
- **Lo que no se intentó, y por qué** (va también a "Decidí yo"):
  - **Bordes 08 y 19, los dos huecos** (a 23,4 s g03 ya salió y la franja queda vacía hasta que entra el contenido de g04, 0,14 s después del inicio de su ventana; a 51,6 s sale g07 y la placa del cierre recién entra en el golpe anclado a "aquí", 52,1 s). No se movieron los golpes: en `g04.html` el golpe entra a 0,14 s de su ventana y en `g08.html` la placa a 0,459 s, y los dos están **anclados a la palabra que se dice ahí** ("durante" 23,5 · "aquí" 52,1). Adelantarlos los haría entrar antes de que se diga la palabra, y `armar_graficos.py` marca eso como `desfasado` en el otro sentido (el `check` verifica "cada golpe a tiempo"): es cambiar una falla por la otra. Lo admite el §7 del `DESIGN.md`.
  - **Bordes 03 y 12, los dos blancos del material** (7,55 s y 28,64 s): el material está lavado en blanco en el cuadro del corte (raw 8,29–8,47 y 89,60–89,66). Arreglarlo es mover cortes del `script-lock.json` que Pablo aprobó en B05, y con ellos las 8 ventanas, los 20 bordes y el render de la persona.
- **La muestra `inicio` es un cuadro de la entrada**: la lámina cae en el cuadro 0,00 del video y la animación de entrada de g01 arranca ahí mismo, así que se ve la franja antes de que entre el contenido. El crítico de la pasada 1 ya lo había marcado; se miró cuadro por cuadro sobre el candidato y entra en el cuadro siguiente. Se da por ok y se anota acá.

## B11 — revisión (corrida del 2026-10-08)

- Paso 1: `qa_final.py` → `OK videos\pbravo-ortodoncia-reel\render\qa-candidato.json` (formato y sonoridad). `qa_cara.py` → `ok: true`, **0 tramos `TAPA LA CARA`**, 111 muestras con cara (log `render\qa-cara.log`).
- Paso 2: 33 cuadros en `render\cuadros\` (los 28 segundos de `check_at` más 2,00 · 21,90 · 28,55 · 51,80 · 53,20) y hoja `render\hoja.png`. `ffmpeg` armó la hoja en 8 × 4 = 32, así que el último por tiempo (55,12 s) quedó afuera: `cuadros\c33.png` **sobra en la carpeta** (no se borra, A-020) y la hoja revisada son los 32 primeros. Los 8 gráficos salen, cada uno se entiende, ninguno repite al anterior, el texto se lee sobre la persona, el CTA está completo y **ninguna cara queda tapada**.
- Paso 3: nada que corregir; el candidato es el que dejó la vuelta de B10c + B10c paso 7 (sin el desenfoque de movimiento).
- Vista previa 720p para la parada: `ffmpeg -v error -y -i render\candidato.mp4 -vf scale=720:-2 -c:v libx264 -crf 26 -c:a aac -b:a 128k -movflags +faststart render\vista-previa.mp4` → `render\vista-previa.mp4`, 4,5 MB (el candidato pesa 33,2 MB).
- Paso 4 (parada): Pablo ve el candidato. Lo que va en "Decidí yo":

| Qué | De dónde | Por qué no se arregló |
|---|---|---|
| borde 03: el blanco del propio material en el corte de 7,55 s | B10c pasada 2 | mover ese corte es mover el `script-lock.json` que Pablo aprobó y con él las 8 ventanas y el render |
| borde 12: el blanco del propio material en el corte de 28,64 s | B10c pasada 2 | igual que el 03 |
| borde 08: franja vacía entre la salida de g03 y la entrada de g04 (23,4 s) | B10c pasada 2 | el golpe de g04 entra 0,14 s dentro de su ventana y está anclado a "durante" (23,5); adelantarlo lo haría entrar antes de que se diga |
| borde 19: franja vacía entre la salida de g07 y la placa del cierre (51,6 s) | B10c pasada 2 | la placa de g08 está anclada a "aquí" (52,1); adelantarla la haría entrar antes de que se diga |
| la capa quedó sin el desenfoque de movimiento | B10c paso 7 | `capa_final.py` da `ERROR: los gráficos g01 y g02 se pisan` (bordes de ventana que no caen en cuadros enteros) |

- **`AVISO`:** no hay. El crítico de la pasada 1 es aparte (`graficos\autoeval\p1\critico.json`, `"quien": "aparte"`) y sus cuatro problemas —el cuadro blanco del corte de 7,5 s, el destello del de 28,64 s, la banda vacía al abrir y el hueco después de g03— quedaron cubiertos por los bordes 03, 12 y 08 y por la muestra `inicio` (abajo). Las 25 láminas de las dos pasadas de la autoevaluación las leí yo, que es el mismo agente que corrigió; en `veredicto.json` el campo `"critico"` va en `null` porque la pasada más alta es la 2 y el crítico solo cuenta en la 1.

## Archivos tocados fuera de la etapa

- `SCRIPT_LOCK.md`: sus textos y rangos eran de una versión anterior del lock y contradecían a `script-lock.json`. Se pusieron los que manda el lock.
