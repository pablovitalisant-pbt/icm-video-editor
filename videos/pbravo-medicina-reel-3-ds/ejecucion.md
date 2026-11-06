# ejecucion — pbravo-medicina-reel-3

Registro de lo que pasó en esta corrida. No es una fuente: los valores se leen del estilo.

## B01 ingesta (2026-10-09)

- Pedido: reel de 60 s, sin música y sin marca; material en `videos\pbravo-medicina-reel-3`.
- Estilos: `reels-modernos-2026` (edición) y `collage-mixto` (gráficos), elegidos por Pablo.
- Marca: `ninguna`, sin logo (dicho por Pablo).
- Música: `ninguna` (dicho por Pablo). El material no trae pista de música aparte de la voz.
- id: `pbravo-medicina-reel-3`, la carpeta que dio Pablo y donde se edita (misma carpeta; el raw quedó en su raíz). `video.md` e `ingesta/` se escriben ahí.
- Video principal: el único video de la carpeta (574 s). Sin material de apoyo, sin avisos del inventario.
- El raw es 1920 × 1080 (16:9); el perfil `reel` pide 1080 × 1920, así que se reencuadra (escala y recorte, nunca estirando).

## B02 transcripción (2026-10-09)

- No hizo falta transcribir: `pbravo-medicina-reel-2` tiene el mismo raw (mismo nombre y 122 209 492 bytes) y su `transcripcion/raw-transcript.json` se copió tal cual (B02 paso 1).
- 28 segmentos, 1 209 palabras, todas con tiempo; idioma `es`. 308,4 s de habla y 195,6 s de pausas en el raw entero.
- Sin guion en el material: el tramo lo elegí yo (A-020). Elegí 292,4–544,7 s (segmentos [14]–[23]): cómo se elige el hospital del ciclo clínico y qué deja cada nivel, con la experiencia en urgencias pediatría, y el cierre sobre en qué se basa la vida del estudiante. Son 140,8 s de habla (2,3 min), dentro de 1-3 min, y dan material de sobra para armar 60 s. Descarté el arranque del raw (1,0–263,0 s, 137,6 s de habla) porque es un recorrido por toda la carrera en vez de una idea sola, y la anécdota sola ([19]–[23], 74,8 s) porque le falta el contexto de los niveles de hospital.
- En el "Decidí yo" de B05 va: el tramo, que el raw es horizontal y se reencuadra, y que la música va `ninguna` (lo pidió Pablo).

## B03 visual del raw (2026-10-09)

- `rostro.py` (505 muestras, cara en todas), hoja del tramo (16 cuadros cada 16 s), `eventos.py` (1 evento), `unidades.py` (47 unidades) y `encuadres.py` (48 tomas).
- El material es apaisado, así que corrieron los pasos 4 y 6. Hojas: `hoja-tramo.png`, `encuadres.png`, `cuadro-300.png`.
- No hubo que tocar `encuadres.json`: las 48 tomas son de una sola persona (él), y la única que "se sale" (toma 24, 413,4–422,6 s) es porque mueve más la cabeza, no porque la propuesta encuadre a otro; no hay a quién reencuadrar. Queda anotada en `video.md`.
- No hay láminas ni b-roll en el material: el paso 3 no aplica.
- Dato para el montaje: el fondo es un croma verde liso (puede servir para recortar a la persona) y hay un cambio de plano en 413,4 s.

## B04 mapa de contenido (2026-10-09)

- `content-map.json`: 47 oraciones en 7 ideas (I1 estudiar no alcanza es la más corta; I6 la anécdota de urgencias pediatría es la más larga, 17 oraciones).
- `faltan`: CTA (el del video está fuera del tramo, en 546,6-573,9 s), PRUEBA con cifras (no hay un número en el tramo), DEMOSTRACION (no hay capturas ni producto) y REVELACION con concepto propio.
- El tramo no tiene un gancho que nombre el tema al principio; los ganchos posibles son la decisión ("tú eliges el hospital") y el anuncio de la anécdota.
- La indexación `desde_i`/`hasta_i` de `unidades-tramo.json` no coincide con las palabras de `raw-transcript.json` (los tiempos por palabra se sacaron por tiempo absoluto). Queda anotado por si otra etapa lo necesita.

## B05 estructura (2026-10-09)

- Opción 1 (~60 s): gancho "tú eliges el hospital", contraste tercer/primer nivel, la vuelta de tuerca "en primer nivel te dejan hacer más", la prueba (notas de evolución, muestras, gasometrías), la anécdota, el parteaguas y el cierre "en qué se basa la vida de un estudiante de medicina".
- Opción 2 (~46 s): la anécdota primero, sin el consejo de los niveles.
- Se agregó un tramo ("mi última rotación fue urgencias pediatría", 452,9-459,0) porque en el habla la frase "eso fue un parteaguas" quedaba sin antecedente al reordenar.
- CTA propuesto: solo visual, sin voz (el tramo no trae uno hablado, mismo criterio que el piloto).
- Sin música: el estilo sí la lleva en 4 de 7 referencias, pero `video.md` dice `musica: ninguna` (lo pidió Pablo) y no hay pista elegida.
- Parada: Pablo elige opción 1 u opción 2.

## B06 momentos visuales (2026-10-09)

- `visual-moments.json`: 18 momentos (los 12 tramos del `script-lock.json`, con los tramos largos partidos en la frase de enlace + la lista, y el gancho partido en apertura + tarjeta).
- Gráficos: 10 (`g01`-`g10`), todos del motor de A-039 (`collage-mixto`). Funciones: `contextualización rápida` en el gancho y en urgencias pediatría; `sustitución de lo invisible` en los niveles, el permiso para hacer procedimientos, la prueba del día, el parteaguas, la exigencia día con día; `simplificación de datos` en los cuatro pasos del día del estudiante.
- **Sin gráfico** (y por qué): la apertura (0-1,83 s, la tarjeta entra recién con «elegir»); las dos frases de enlace que abren una lista («elegí un hospital de primer nivel y allí nos dejaban», «la vida de un estudiante de medicina se basa en»), porque adelantar la lista mostraría los ítems antes de decirlos; la bisagra del contraste (13,40-14,09); el anuncio de la anécdota («una anécdota que me gustaría compartirles»), porque el propio texto anuncia el bloque y una tarjeta solo lo repetiría (A-044); y el cierre («salir con los amigos»), porque una palabra grande repetiría el subtítulo que está en pantalla en ese mismo momento (A-044 y el control de `textos_graficos.py`). 10 de 18 momentos llevan gráfico.
- No hay un momento para el CTA final: no tiene palabras habladas a las que anclar golpes. Viaja en `script-lock.json` → `sin_voz` y lo pone B10b.
- La ventana de cada momento que tiene gráfico **es** la ventana del gráfico (`momentos_graficos.py` ignora `grafico.desde`/`grafico.hasta`; la herramienta solo lee `idea`, `funcion_grafico` y `golpes`): por eso cada uno arranca en (primera palabra del primer golpe − 0,1) y los gráficos consecutivos quedan separados ≥ 0,33 s.
- Función `refuerzo de guion` no se usó: es solo para videos sin subtítulos, y este video lleva subtítulos (FUNCIONES.md).
- Montaje: sin `zoom` ni `camara` ni `transiciones` de cuadro completo (el estilo §17 los prohíbe; la energía es la cantidad de cambios). Un solo `luz` (§8: una sola), en «anécdota» (31,3 s), que es el cambio de bloque.
- `encuadre`: `origen_y` 1.0 y un corte duro por cada salto de la persona (33 cambios de escala alternando 1,25 ↔ 1,0, más la escala inicial 1,25 en 0), para que ningún salto quede sin cambio de encuadre (§4). Los cortes de 34,387 y 34,470 s están a 0,083 s uno del otro (un tramo de 83 ms que dejó el corte de pausas): se puso un solo cambio en el segundo, porque dos escalas en 83 ms se verían como un salto roto.
- Efectos (`sonidos\efectos\kit.json`): un `golpe_grave` al abrir el gancho («elegir»), tres `click` en la racha de la prueba (notas / muestras / gasometrías), cuatro `click` en la racha del día del estudiante (llegar / recibir / regresas / estudias) y un `pop` en el cierre («amigos»), todos anclados a la misma palabra que el golpe que acompañan.
- `fundido: false` (el cierre no se funde; A-044: el cierre lo pone el motor en B10b) y `entrada_desenfoque: true`.
- Chequeo de la etapa: `momentos_graficos.py --revisar` → **`OK 10 gráficos`**.
- Densidad: 33 cambios de encuadre + 10 entradas de gráfico = 43 cambios en 56,4 s ≈ 45,7 por minuto, dentro del rango del estilo (§2: 20,0-55,6; mediana 46,4).

## B07 plan (2026-10-09)

- `armar_plan.py` sin `--marca` (el video no lleva marca). Sin errores de anclas: ninguna ancla se resolvió distinto de lo previsto.
- `plan/plan.json` (props de `Montaje`), `plan/efectos.json` (9 efectos, para B09) y `plan/EDIT_PLAN.md`, 18 filas.
- Resumen del plan: 34 cambios de imagen (1,66 s por cambio, dentro del 0,9-2,5 s que pide la etapa), 0 capas y 0 paneles (el reel va sobre la persona: los gráficos son de B10b), 9 efectos.
- Contando también las 10 entradas de gráfico: 44 cambios en 56,4 s = 1,28 s por cambio, todavía dentro del rango.

## B08 corte (2026-10-09)

- El raw es apaisado, así que el corte se montó con el camino de A-037: `montar.py` → `montaje\corte-apaisado.mp4` (56,6 s, 1698 cuadros, 1920 × 1080, `diferencia_s` 0,0493) y `reencuadre.py` → `montaje\corte.mp4` (1080 × 1920, 1698 cuadros, 56,6 s). El reencuadre no avisó de ninguna toma en la que la persona se salga de su ventana.
- Color (A-041, el `style-system.json` de `reels-modernos-2026` tiene `color` con `fuerza` 0,8): `color.py --igualar` dejó `color-filtro.json` (luma 0,476 → 0,461; contraste 0,834 → 0,794; saturación 0,406 → 0,287; temperatura 0,075 → 0,054; tinte 0,088 → 0,022) y `color.py --aplicar` dio `corte-color.mp4` (56,619 s). Quedó como `corte.mp4`; el anterior se guardó como `corte-sin-color.mp4`.
- QA narrativo: `guion-corte.txt` con los 22 textos del `script-lock.json`; `whisperx.exe` sobre `corte.mp4` (env `small`, `es`, cpu, int8) → `qa-narrativo\corte.json` (164 palabras, 56,478 s de audio) y `ubicar.py` → `qa-narrativo\ubicacion.json`: **21 de 22 líneas ubicadas, todas en orden** (la cadena va de 0,291 s a 56,198 s).
- La línea que falta es la 12, «hacer notas de evolución,»: WhisperX oyó «hacer nuestras devolución» (27,09-28,23 s). Leída palabra por palabra en `corte.json`, el audio **sí** dice esa frase y en su lugar, entre la 11 (26,37-26,79) y la 13 (28,25): es un error de la transcripción del control, no del montaje. No se toca el corte por eso.
- Quedan en `montaje\` los intermedios (`corte-apaisado.mp4`, `corte-sin-color.mp4`, `qa-narrativo\`); no se borran (A-020).

## B09 voz y mezcla (2026-10-09)

- Voz: `master_voz.py` con los valores del estilo (`audio.voz` de `reels-modernos-2026`: lufs −15,7, lra 1,6-3,3, tp −1,0) → `montaje\corte-voz.mp4` en **−15,7 LUFS, LRA 2,0, −4,2 dBTP**: cumple.
- Música: el estilo sí la lleva (`audio.musica` no es `null`), pero `video.md` dice `musica: ninguna` (lo pidió Pablo) y no hay pista en el material. Se mezcló sin música; `mezclar.py` avisó «el estilo lleva música y no se dio pista» y `mezcla.wav.json` deja `musica: null`. **Va en el "Decidí yo" de B11**: el video sale sin la música que su estilo pide, porque Pablo lo pidió así.
- Mezcla: `mezclar.py` con `plan\efectos.json` y `sonidos\efectos` → `montaje\mezcla.wav`, **−15,7 LUFS, LRA 1,9, −4,3 dBTP**, estéreo. Los 9 efectos del plan están, ninguno apilado (`apilados: []`), todos al nivel del estilo (`nivel_de: estilo`): golpe_grave −8,57 dB, cada click −18,96 dB, pop −4,9 dB. Sin limitador (no hizo falta: el pico quedó 3,3 dB bajo el techo).

## B10 render (2026-10-09)

- `render\publico\` con las fuentes del estilo (`_sistema\fuentes\*.ttf`), `corte-voz.mp4` y `mezcla.wav`. Sin marca, así que no se copió ninguna carpeta de `marcas\` (paso 1).
- `npx remotion render Montaje` sobre `plan\plan.json` (`solo_persona: true`) → `render\persona.mp4`, **51,4 MB, 1693 cuadros, 165 s** (`FIN 0 165 s`).

## B10b gráficos (2026-10-09)

- Entrada: `graficos\paquetes.json` (10 gráficos + CTA, 56,417 s) del plan de B06, `graficos\subtitulos.json` (61 bloques) y la persona recortada (`render\recorte\`: `recorte.py`, 1693 cuadros en 436,6 s). El programa de gráficos es `graficos\index.html` (motor nuevo, A-039).
- **Ventana y recorte de origen.** La persona va en una ventana de papel con borde quebrado (regla 2 del estilo). Para que el subtítulo del estilo (y 1190) caiga sobre ella y no sobre papel liso, las ventanas crecieron a **600 × 1250 en y 190** (terminan en 1440; g05 520 × 1250, g08 470 × 900, g10 400 × 690, CTA 400 × 640). `ventana()` no escala por cobertura: recibe `z` (0,72 por defecto), `cx` y `sy`, y recorta el origen de `persona.mp4` explícitamente.
- **A-045, el borde cortado de su cuadro.** El control de la persona (`--control`) encontró 8 cuadros con el borde a la vista (50 px en t 36-37,5 y 49 px en t 40,5-42): el recorte de origen llegaba a y 0, y la máscara de la persona toca el borde del cuadro en esos momentos. Se agregó `SEGURO = {x0: 4, x1: 1076, y0: 4, y1: 1915}` y el recorte se limita a esa zona en las 12 ventanas. Control después: **114 cuadros con persona, 0 tapadas, 0 cortes, código 0**.
- **La piecería y la persona.** Se revisó la geometría de cada toma contra el ancho de su ventana y la puerta de g05 quedaba ~120 px encima de la persona: la ventana de g05 pasó a x 60 con 520 de ancho y **todas sus piezas se fueron a la columna derecha** (placa 720, puerta 680, jeringa 700 a 0,68 de escala). `--control` da 0 tapadas.
- **Subtítulos.** `subtitulos.py` con `formatos.reel.subtitulos` del estilo → `graficos\subtitulos.json` (61 bloques, 174 palabras, 2,9 palabras por bloque, 48 con énfasis; el primero a 0,145 s, el último «amigos.» 55,63-56,295). El motor los dibuja; la página solo decide la altura de cada toma.
- **Textos.** Los 19 textos en pantalla están en `graficos\textos.json`. `textos_graficos.py` → `textos-control.json`: **OK 19 textos, 0 repiten**, código 0.
- **Crítica propia (A-036, `_sistema/graficos/DIRIGIR.md`).** 3 rondas sobre 9 hojas (`hoja-1.png` a `hoja-9.png`), notas en `graficos\revision.md`. Ronda 1: pantalla medio vacía, piezas finas y manchas de tinta como suciedad. Ronda 2: placas de papel invisibles (`PLACA` a `#E4DAC6`, sombra 0,26 a 12/16), g07 y g08 sin peso. Ronda 3: la puerta de g05 sobre la persona y el paso 1 de g10 como bloque oscuro (`k === 0` rehecho como edificio vertical con cornisa, franja de letrero, puerta y dos ventanas). En la última ronda **ninguna toma queda por debajo de 8**.
- **El cierre.** B06 dejó `fundido: false` y la fundida final al motor (A-044): el candidato se renderiza con `--fundido 0,4` (`animacion.fundido_final.s` del estilo).
- **`tomas.md` vs lo implementado.** Se reconcilió `graficos\tomas.md` con la geometría real (ventanas, columnas de piecería de cada toma, alturas de subtítulo, la zona segura del recorte): describía la disposición de la ronda 1.

## B10c crítica (2026-10-09)

- **Pasada 1** (`autoeval.py videos\pbravo-medicina-reel-3 --pasada 1`): 35 bordes y 5 muestras (`graficos\autoeval\p1\`), medidas en `puntos.json`: 56,433 s contra 56,417 esperados, **−15,7 LUFS**, pico **−4,2 dBTP**, 25 tramos medidos, sin fallas. Juicio propio de cada imagen en `p1\revision.json`: **ninguna falla** (0 `salto`, `pico_audio`, `tapado`, `desfasado`, `color`, `legibilidad`, `coherencia`).
- **Crítico aparte** (A-036): `p1\critico.json`, `quien: aparte` (no hizo falta la línea `AVISO` de B11). Veredicto: se le puede mostrar a un cliente exigente; dos problemas: (1) t 14,09 — el gráfico del primer nivel entra con la pestaña «1» sola y la columna queda vacía 1,5 s, incluso cuando la voz ya dice «o segundo nivel»; (2) t 30,92 — 3,4 s sin ningún gráfico hasta g07 (el hueco más largo del video). Descartó dos que no eran falla: el doble corte 34,387/34,47 (83 ms, mismos cuadros del mismo plano) y la placa del CTA a 54,5 (se lee, incluso a 1/10 de ancho).
- **Fidelidad** (`fidelidad.py … estilos\edicion\reels-modernos-2026\medidas.json --estilo …style-system.json`): **FUERA 3**, las tres del escape del paso 6, con lo medido en B09 y aquí: (a) `habla.pausa_p90_s` 0,400 sobre el rango, (b) `habla.pausas_mas_03_por_min` 23,397 sobre el rango, (c) `musica`: el estilo la lleva y el video va sin música. Las 22 pausas de más de 0,3 s (9,9 s) no tienen silencio acústico que sacar: quitarlas agregaría 22 cortes y pasaría el tope de densidad del estilo (55,6 cambios/min). Los otros 13 valores y los subtítulos (61 bloques) quedan `dentro`/`FIEL`.
- **Veredicto**: `ARREGLAR pasada 1: 2 fallas` (código 1) → paso 6.
- **Paso 6, falla 1 (arreglada).** Nace en el gráfico: el golpe «primer» (14,09) traía la placa «1.º» de 170 × 170 en (65, 250), una pestaña chica en la esquina con la columna de piezas vacía hasta 15,656 — el `DIRIGIR.md` línea 16 pide que la pantalla no quede medio vacía. La placa pasa a **320 × 300 en (65, 200)**: ocupa el ancho entero de la columna (65-390) hasta y 500, justo arriba del trazo de los ojos (520). No se movió ningún golpe a otra palabra (eso habría pedido B06 → B07 en adelante) y no se adelantó nada de lo que se dice después (línea 12: nunca antes de su palabra).
- **Paso 6, falla 2 (no se intenta, escape).** El hueco 30,92-34,67 está en «Momentos sin gráfico» de `tomas.md` por decisión de B06, con su razón escrita (el propio texto anuncia la anécdota y una tarjeta lo repetiría, A-044), y `g07` no puede entrar antes porque su palabra «última» es a 34,56-34,77 (línea 12). Arreglarlo pide un gráfico nuevo o mover un golpe: no se intenta, va al «Decidí yo» de B11. Lo mismo las dos medidas de `habla` y la de `musica`: la música la pidió Pablo sin música (ya anotado en B09) y las pausas no se pueden sacar sin romper el tope de densidad del estilo.
- **Render.** Parcial, solo el tramo del gráfico tocado (A-046): `--anterior videos\…\render\candidato.mp4 --tramos 13.59-19.30 --fundido 0.4` (13,59 = 14,09 − 0,5; 19,30 = 18,80 + 0,5). El motor, al recontrolar fuera de los tramos, encontró una diferencia en t=56,27 s (el tramo de la fundida final) y por su cuenta hizo el **render completo** (S-138): `AVISO: fuera de los tramos cambió t=56.27 s: render completo`, `FIN 0 353 s`. El candidato quedó entero y con la fundida (`candidato.mp4.json`: 1693 cuadros, 56,417 s, `fundido_s` 0,4, `verificacion.completo true`). Ninguna parte quedó vieja.
- **Pasada 2** (`--pasada 2`): 35 bordes, 5 muestras, 0 fallas medidas; **33 de 40 heredados** de la pasada 1 (A-046) y miré las 7 imágenes que cubren lo que cambió (bordes 10 a 15 y la muestra `medio-1`, 13,11-15,11 s): la placa «1.º» ahora se lee como placa (no como pestaña), la columna izquierda no queda vacía, el «1» no toca el trazo de los ojos ni la ventana de la persona, y los bordes de la salida de g04 y la entrada de g05 siguen limpios. `p2\revision.json` sin fallas. Fidelidad otra vez: **FUERA 3**, los mismos tres valores (nada de esto cambió).
- **Veredicto**: `LISTO pasada 2: sin fallas` (código 0) → B11. La falla 2 del crítico no cuenta en la pasada 2 (solo la pasada 1 la mira el crítico) y va al «Decidí yo» de B11.

## B11 revisión (2026-10-09)

- **Paso 1, control automático.** `qa_final.py` sobre el candidato: a la primera, 1 control en rojo, **`faststart`** («el moov va después del mdat»): el motor no adelanta el moov (S-138 no lo escribe), y es la primera vez que se le corre `qa_final` al candidato. Se corrigió sin recodificar: `ffmpeg -c copy -movflags +faststart` a la carpeta temporal y `Copy-Item -Force` encima del candidato. Vuelto a correr: `OK videos\…\render\qa-candidato.json`, `ok: true`, código 0. Los cuadros no cambian (copia, mismo tamaño de archivo).
- **Paso 2, hoja de 32 cuadros.** Tiempos elegidos en los golpes, las entradas y las salidas de `paquetes.json` (g01 a g10) más el cierre: `render\cuadros\c01-c32.png` y `render\hoja.png`. Revisada: cada gráfico cumple su función, se lee, no tapa la cara de la persona y no repite la composición del anterior; los saltos de la persona van cubiertos (cada tramo abre con su entrada y la ventana se reencuadra dentro del tramo); el CTA se lee y el cierre entra con la fundida (`c32`). El candidato pesa 25,4 MB (menos de 30 MB): no hace falta la vista previa en 720p.
- **Paso 3.** Nada que corregir.
- **Paso 4.** Parada de Pablo.
- **Paso 5.** Pendiente de su respuesta.

---

# Registro de `pbravo-medicina-reel-3-ds` (2026-10-09)

El archivo llegó con el registro de la corrida `pbravo-medicina-reel-3` (todo lo de arriba). Lo de
esta corrida va de aquí abajo. Pedido de Pablo: el video ya tenía B01 a B10 hechas (con
`render\persona.mp4` y su recorte en `render\recorte\`); ejecutar solo B10b y B10c y terminar con
la parada de B11. Nada de antes de B10b se tocó.

## B10b gráficos — `pbravo-medicina-reel-3-ds` (2026-10-09)

- Estilos del video (`video.md`): `reels-modernos-2026` (edición) y `collage-mixto` (gráficos);
  `marca: ninguna`, `logo: no`, `formato: reel`, `musica: ninguna`.
- Programa: `graficos\index.html` (motor de A-039). Cada toma arma la ventana de papel
  (14 a 20 lados, girada −2,5° a +2,5°, filo de tinta de 32 px por fuera de un borde de papel de
  20 px, trama de imprenta) y dentro recorta el cuadro de la persona (`contorno` + `persona` con
  `clip`); la piecería va fuera de la ventana; el orden del cuadro es papel → ventana → piecería →
  persona → subtítulos (A-045). El recorte de origen es croma, así que nunca se ve el fondo del
  material.
- Tomas: 14 (`g01` a `g10` y el CTA), con las alturas de subtítulo en 1190 y 930 en el CTA.
- `textos.json` (14 textos con su ventana) y `textos_graficos.py` → **OK 14 textos, 0 repiten**
  (código 0).
- Control de la persona: **OK 114 cuadros con persona, 0 tapadas, 0 cortes** (código 0).
- Candidato: `--dur 56.417 --compuesto render\candidato.mp4 --fundido 0.4` → 1693 cuadros en
  350,6 s (205 ms por cuadro), sin `AVISO`. Después se rehízo solo el tramo del CTA
  (`--anterior … --tramos 53.0-56.417`: 103 cuadros nuevos, 213 de afuera verificados).
- Crítica propia (2 vueltas, `graficos\revision.md` sobre `hoja-1.png` y `hoja-2.png`): el cierre
  no se leía (la placa quedaba detrás de la persona) → el CTA pasó a tener su propia composición
  (placa arriba, persona más chica abajo, subtítulo en 930); la ventana no se leía como recorte de
  papel → filo de tinta, trama y grano del fondo al 5,5 %; piezas de 250 px dentro de la zona
  segura (x 70-1010).
- **Defecto propio que salió al mirar el borde 01**: la ventana cambiaba de lugar y de tamaño
  cuando entraba o salía cada gráfico, y esas ventanas caen casi todas a mitad de plano (peor:
  g08 a 1,76 s del corte y g04 a 0,82 s). Las 14 tomas se reanclaron a los cortes de
  `montaje\cortes.json`, así que la ventana solo cambia donde hay corte (el arreglo se verificó en
  la pasada 2 de B10c).

## B10c crítica — `pbravo-medicina-reel-3-ds` (2026-10-09)

- **Pasada 1**: 35 bordes y 5 muestras (`graficos\autoeval\p1\`); medidas de `puntos.json`
  (56,433 s contra 56,417 esperados, −15,7 LUFS, pico −4,2 dBTP, 25 tramos) sin fallas. Juicio
  propio de las 40 imágenes: 17 bordes con `salto` (la ventana se movía en medio del plano, en
  cada entrada o salida de gráfico que no caía en un corte) y las muestras `inicio`, `fin`,
  `medio-1` y `medio-3`.
- **Crítico aparte** (A-036): `p1\critico.json`, `quien: aparte` (no hay línea `AVISO`). Veredicto:
  se puede mostrar; tres problemas: (1) t 36,3 — el pictograma del bebé se lee como calabaza de
  Halloween sobre «urgencias pediatría»; (2) t 0,0 — el primer cuadro entra barrido y la cara no
  se lee; (3) t 44,9 — el calendario muestra «12» sobre «día con día», un dato que nadie dijo.
- **Fidelidad**: **FUERA 3** — `habla.pausa_p90_s` (0,400), `habla.pausas_mas_03_por_min` (23,397)
  y `musica` (el estilo la lleva y el video va sin música, como lo pidió Pablo).
- **Veredicto**: `ARREGLAR pasada 1: 24 fallas` (código 1) → paso 6.
- **Paso 6, lo arreglado** (todo nacía en el programa de gráficos):
  - el `salto` → `TOMAS` reanclado a los cortes (`montaje\cortes.json`); los 14 límites de toma
    son cortes, así que la ventana no puede cambiar en medio de un plano;
  - la «calabaza» → el pictograma `baby` de g07 pasó a `ambulance` (urgencias, inequívoco; el
    estilo no tiene pictograma de pediatría, así que esa parte la dice el subtítulo);
  - el «12» → el pictograma `calendar` de g09 pasó a `calendar-dots` (calendario sin número);
  - `tomas.md` y `textos.json` se pusieron al día con las ventanas nuevas.
- **Paso 6, lo que no se intenta** (escape del paso 6: va al «Decidí yo» de B11):
  - el primer cuadro barrido no nace en los gráficos: viene del material (`entrada_desenfoque` en
    B06) y se arregla recortando ese cuadro en el montaje (B08), fuera del pedido de esta corrida;
  - las dos medidas de `habla` nacen en B06/B08 (cortes de pausa) y sacarlas pasaría el tope de
    densidad del estilo (55,6 cambios por minuto);
  - la música: el estilo la lleva y el video va sin ella porque Pablo lo pidió así (ya anotado en
    B09 de la corrida anterior).
- **Render.** El mapa de tomas cambió a lo largo de todo el video, así que el candidato se rehízo
  entero: `FIN 0 315,3 s` (185 ms por cuadro), sin `AVISO`.
- **Pasada 2**: 35 bordes, 5 muestras, 0 fallas medidas; **6 de 40 heredados** (A-046) y miré los
  34 que faltaban: la ventana cambia solo en los cortes, la ambulancia se lee como vehículo de
  urgencias, el calendario no trae número, el CTA se lee entero y funde a negro, y ningún gráfico
  tapa la cara. `p2\revision.json` deja una sola falla: la muestra `inicio` (el primer cuadro
  barrido, del material).
- **Fidelidad (pasada 2)**: **FUERA 3**, los mismos tres valores.
- **Veredicto**: `ARREGLAR pasada 2: 1 falla` (código 1). No hay nada arreglable en esta etapa
  (la falla viene del material) → **paso 7 sin otro render**: el candidato de la pasada 2 es el
  que va a B11.
