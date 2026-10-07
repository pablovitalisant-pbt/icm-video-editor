# ejecucion — pbravo-ortodoncia-reel

Lo que pasó en cada etapa y lo que el agente decidió por defecto (A-020). Los valores que mandan están en `video.md`, `script-lock.json`, `visual-moments.json` y en los estilos; esto es el registro, no la fuente.

## B02 — tramo

- Sin guion: el tramo lo eligió el agente. **0,0 – 152,7 s** (todo el testimonio). Quedan afuera el rótulo blanco del logo (152,75–155,5) y la toma falsa final (155,5–160,7).

## B03 — visual

- El material **no es una grabación de cámara**: es una pieza horizontal 1920 × 1080 ya montada, con dos personas en cuadro. Un recorte vertical apretado dejaría a alguien afuera y el estilo prohíbe el zoom y el reencuadre sobre la persona (§16–17). Se usa el diseño **"Persona + panel"** de `reel.md`, que además es el estado base del estilo (§12).

## B05 — script lock

- Opción 1 (la eligió Pablo, parada de B05). 12 tramos, 54,6 s estimados.
- **Dos frases se escribieron a mano** (tramos 2 y 12): WhisperX destrozó los nombres propios y sin eso el video nombra mal a la clínica.
- **Tramo 3, borde del final (tolerancia aceptada).** El lock pide cortar en 34,143 (fin de "tratamiento."). Medido con `ffmpeg silencedetect` sobre 33,6–35,5 s: **no hay silencio ahí** (ni a −32 dB ni a −26 dB), y WhisperX pone "¿Cuéntale" en 34,163–35,124. `cortes.py` corta igual en **34,366**, unos 0,20 s dentro del arranque de "¿Cuéntale". Se probó pedir 34,155 y 34,143: da lo mismo. Se deja el valor honesto en el lock y un corte seco de 0,20 s dentro de la palabra. Se juzga en la parada de B11.
- **Prueba de `--silencio_min 0.2`: descartada.** Da arranque negativo en el tramo 1 (raw −0,050) y "¿Cómo" desaparece de `palabras`. Se usan los valores documentados.

## B06 — momentos visuales

- **Sin cortes de encuadre, sin zoom de énfasis y sin transición de luz.** Motivo: el material es apaisado y el estilo (§16–17) no admite jump cuts de encuadre; el encuadre cerrado único que permite (escala 1,25, 0,6–0,8 s) no hace falta, porque los 17 cortes de la persona caen todos bajo un panel (momentos 1–7) o bajo la pantalla completa del CTA (momento 8).
- `persona_ojos_y: 324.0` = la mediana de los ojos medida en B03 (`rostro.json`). **Sin verificar:** esa altura es del cuadro de origen (1080 de alto) y el lienzo del reel tiene 1920; cómo escala `Montaje` material apaisado no está documentado. Se mira en el primer render (B08) y en la parada de B11.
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

- `armar_plan.py` → `OK videos\pbravo-ortodoncia-reel\plan`, `{"capas": 0, "paneles": 7, "efectos": 11}`.
- **Densidad:** contados a mano sobre `EDIT_PLAN.md`, ~40 cambios de imagen en 55,57 s (1,39 s por cambio), dentro del 0,9–2,5 s del reel. Quedan 7 huecos de más de 2,5 s; el más largo (~4,7 s) cae dentro del plano único de la mamá entre 38,91 y 43,60. No se agregan cambios ahí: el estilo (§16–17) prohíbe los jump cuts de encuadre y todos los cortes de persona ya caen bajo un panel o bajo la pantalla del CTA.

## B08 — corte

- `cortes.py` → `montaje\cortes.json` (18 segmentos, 11 cortes entre tramos, 6 cortes de pausa, 1,54 s de silencio quitado) y `montar.py` → `montaje\corte.mp4`: 55,6333 s, 1669 cuadros, 30 fps, **1920 × 1080**, diferencia contra el plan 0,0333 s.
- **El corte sale apaisado (1920 × 1080).** B03 decidió el diseño "Persona + panel" y en el reel la persona va en la mitad de abajo; cómo reencuadra `Montaje` material apaisado en el lienzo 1080 × 1920 no está documentado. Se mira en el render de B10 y en la parada de B11, junto con `persona_ojos_y`.
- `ubicar.py` → `montaje\qa-narrativo\ubicacion.json`: cadena en orden ascendente, 10 de 12 líneas ubicadas. Las líneas 3 y 12 no se ubican: no es que falte audio, es que WhisperX no lo transcribe bien en voz baja y con nombres propios. Comprobado antes de darlo por bueno: el corte 14,9–22,5 s re-transcrito con +22 dB devuelve "…nunca había tenido brackets pero ya después profi, apuntando tratamiento" (la línea 3 está ahí, entera), y la línea 12 sale como "Nos esperamos aquí en New York Tenta con el piste en Cancún, con las brazas abiertas". El audio está y está completo; el que falla es el transcriptor. Queda anotado para B11.
- Una comprobación por correlación de onda se descartó: `montar.py` procesa el audio (resample y filtros) y las correlaciones daban ≤0,18 incluso en tramos con habla confirmada. No sirve para verificar el montaje.

## B09 — voz y mezcla

- `master_voz.py` → `montaje\corte-voz.mp4`: **−13,5 LUFS**, LRA 2,9 LU, −1,7 dBTP (el estilo pide −13,5 / 2,5–3,5 / −1,0). Cumple.
- **Sin música.** `video.md` dice `musica: ninguna`, `sonidos/musica/pistas.json` está vacío y no hay otra fuente de pista. `mezclar.py` avisa "el estilo lleva música y no se dio pista" y termina `OK`: `montaje\mezcla.wav`, −13,5 LUFS, LRA 2,5, −1,7 dBTP, con los 11 efectos de `plan\efectos.json` (ninguno faltante). Va también en el "Decidí yo" de B11.

## B10 — render

- `Montaje` dejó `render\persona.mp4` (13,7 MB, 55,57 s): el material apaisado recortado a la banda de abajo del lienzo. La banda arranca donde termina el panel de los gráficos, **y 1457** (medido sobre el cuadro de 0,45 s del candidato: el panel se corta entre y 1440 y y 1460), o sea **463 px de los 1920, el 24 % del alto del reel**.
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

## Archivos tocados fuera de la etapa

- `SCRIPT_LOCK.md`: sus textos y rangos eran de una versión anterior del lock y contradecían a `script-lock.json`. Se pusieron los que manda el lock.
