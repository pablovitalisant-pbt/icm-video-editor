# ejecucion.md — pbravo-cambio-paradigma-reel-7

Decisiones por defecto y problemas resueltos, por etapa. Lo que el pedido no dijo se decidió con la tabla de `CLAUDE.md`; lo que falló se resolvió acá.

## Pedido

"Edita el video `videos\pbravo-cambio-paradigma-reel-7`. B01 a B05 ya están hechas y aprobadas (el script está bloqueado). Sigue desde B06 hasta la parada de B11. No mires ni copies nada de otros videos de la carpeta `videos\`."

- Estilo de edición: `servicios-digitales-pbt` (el de la referencia, dice `video.md`). No hay bloque A.
- Estilo de gráficos: `stickers-pastel` (dice `video.md`). No hay parada de G02.
- Marca: `marcas/servicios-digitales-pbt`.
- Formato: `reel`.
- Solo se leyeron archivos del propio video, del ICM (`_sistema/`, `etapas/`, `estilos/`, `marcas/`) y del estilo de edición. Nada de `videos/*` ajenos.

## B06 — momentos visuales

Salidas: `montaje/cortes.json` (por `cortes.py`) y `visual-moments.json`. `armar_graficos.py --revisar` → `OK 8 gráficos`.

Decisiones y problemas resueltos:

- **El hook no muestra "LA CAMBIA".** El golpe de la frase fuerte (`LA CAMBIA`) caería en 5,62 s y la ventana tendría que seguir 1,5 s más, pero a los 6,22 s hay un salto de la persona: no entra. La frase muestra el renglón chico (`LA IA NO ELIMINA`) y deja `LA DIRECCIÓN` como renglón fuerte; "sino que la cambia" lo dice la voz mientras la frase sale. Costo: la línea más filosa queda solo en audio.
- **`LA DIRECCIÓN` es el renglón fuerte**, no `LA CAMBIA`: es el sustantivo del video y entra en su palabra (3,68 s), dentro de la ventana.
- **La revelación lleva un solo golpe.** El tramo 2 dura 1,62 s y `paradigma` cae a 0,62 s del final: ninguna ventana cumple "1,5 s después del último golpe" sin pisar el contexto. La tarjeta entra en `paradigma` (7,12 s) con los dos dibujos juntos y sale a 8,75 s, bajo el salto de 7,84 s.
- **El momento 2 abarca 6,22–10,37 s** (revelación + arranque del contexto) para que no quede hueco entre un momento sin panel (ventana propia) y uno con panel (ventana = la del momento).
- **Los golpes de un panel no se anclan por reloj.** Las ventanas de g03, g05, g07 y g09 son las de su momento, que empieza en la palabra del primer golpe (la herramienta falla si no).
- **El hueco entre el golpe 1 y el golpe 2 del contexto (10,37 → 13,42 s) lo cubre el corte de pausa de 11,87 s**, que cae bajo el panel (permitido) y es un cambio visible. Es el único tramo del video con más de 2,5 s entre cambios, junto con 3,68→6,22 (el hook) y 22,02→24,60 (puente al proceso).
- **Momentos 4 y 6 sin gráfico** (el puente al proceso y el giro "Hoy"): la densidad la sostienen dos cortes de encuadre en el 4 (20,08 y 22,02) y el zoom de énfasis en el 6. Se anotan acá para que la decisión no parezca un olvido.
- **El único zoom de énfasis del reel va en 32,45–34,60 s** ("una posibilidad completamente diferente"), con `origen_y` 0,4 = la altura de los ojos (769/1920), así la cara no se mueve. Cae en la persona sola, sin franja ocupada; si cayera en el hook la cara subiría a la banda del gráfico.
- **La transición de luz va en 31,01 s** ("tienes"), justo cuando se levanta el panel del proceso: marca el paso al bloque del contraste.
- **"TU APP" en g07 y g09, no "TU PRODUCTO"**: `producto` se dice en 53,57 s y un rótulo con esa palabra puesto más de 0,6 s antes es problema. `TU APP` no se dice en la ventana.
- **"EL TRABAJO" y no "EL TRABAJO TÉCNICO"** en g07: `técnico` se dice 0,68 s después del golpe y el chequeo del rótulo lo marcaría.
- **El CTA lleva dos golpes** (rótulo del enlace, después el logo) porque un solo golpe dejaba 4,8 s sin ningún cambio.
- Cortes de encuadre: se anclaron a segundos exactos los que tienen que caer sobre un salto de la persona (6,22, 9,23, 41,92) y a palabra los de densidad (20,08, 22,02, 43,56). Alternan 1,0 ↔ 1,25 sin dos seguidos en el mismo sentido; durante los paneles el encuadre va en 1,0.
- Se revisó golpe por golpe que lo que aparece ya se está diciendo (tabla de `--revisar`): los 8 gráficos pasan.

## B07 — plan

Salidas: `plan/plan.json`, `plan/EDIT_PLAN.md`. Sin decisiones fuera de lo que ya traía B06.

## B08 — corte

Salidas: `montaje/corte.mp4` y `montaje/cortes.json` aplicados.

- El corte salió con la voz del raw sin masterizar: la sonoridad se arregla en B09 (ahí se midió el problema).

## B09 — voz y mezcla

Salidas: `montaje/corte-voz.mp4`, `montaje/mezcla.wav`. `audio.musica = null` en el estilo: no hay música.

- **La voz quedó 1,4 LU fuera del objetivo del estilo.** El paso 1 se había corrido sin los parámetros del estilo, así que `master_voz.py` usó sus valores por defecto (`--lufs -16.7`, `--lra 4.0`, `--lra_min 3.0`) y `corte-voz.mp4.json` quedó con `objetivo.lufs = -16.7`. El estilo pide `lufs -18.2`, `lra_max 4.2`, `lra_min 3.2`, `tp_max -1.0`. Se volvió a correr el paso 1 con esos cuatro valores (medido -18.2 LUFS, -1.5 dBTP) y después `mezclar.py` (medido -18.1 LUFS, -4.0 dBTP). El video se volvió a renderizar y el candidato se rehízo (ver B10 y B10b).
- Nota para la próxima: el paso 1 de B09 siempre lleva los cuatro parámetros leídos de `style-system.json`; los valores por defecto de la herramienta no son los del estilo.

## B10 — render de la persona

Salidas: `render/persona.mp4` (96,9 MB, 160 s), `render/publico/`.

- Se copió `marcas/servicios-digitales-pbt/*` a `render/publico` y después `corte-voz.mp4` y `mezcla.wav`. El render se rehízo una vez, después de arreglar la voz (B09).

## B10b — gráficos

Salidas: `graficos/capa.webm`, `graficos/check.json` (`ok: true`), `graficos/kit.json` (OK), `graficos/qa-graficos.json` (`OK 8 gráficos`), `graficos/sobre-video/gNN-{1,2}.png` y el candidato (`render/candidato.mp4`).

- Se copió `logo-pbt.png` de la marca a `graficos/assets/` para el cierre (g10).
- **El control de tamaño de `qa_graficos.py` pide que los gráficos a pantalla llenen al menos el 75 % de la zona segura a la altura del último golpe + 0,6 s**, y mide justo ese cuadro. Los tres gráficos a pantalla (g02 61 %, g08 69 %, g10 58 %) estaban armados arriba y chicos. Se agrandaron los dibujos y los renglones y se repartieron en toda la zona segura:
  - g02: stickers de 470 px (gear en `left: 105px`, sparkle en `left: 510px`, svg de 410), renglón a `top: 880px` en 100 px.
  - g08: pantalla de código 430 px (svg 380) en `top: 300px`, prohibido 390 px (svg 350) en `top: 420px`, renglón a `top: 900px`.
  - g10: logo de 950×284 en `top: 300px`, rótulo del enlace a `top: 920px`.
- **En g02 el renglón no se contaba en la medición**: entraba en 0,85 s y la herramienta mide en `desde_s + último_golpe + 0,6`. Se comprimieron todas las entradas para que estén completas a los 0,52 s.
- **La rotación de los stickers de g02 (-8°) agranda su caja y los sacaba de la zona segura por 14 px** (tolerancia 12). Se bajaron a `top: 315px` y el gear a `left: 105px`.
- **El control `fundido final` de `qa_final.py` daba 223,3 (negro)**: `persona.mp4` termina en negro, pero g10 lleva fondo a pantalla completa (`#g10-fondo`) y la salida no lo apagaba; su ventana terminaba justo en el fin del video. Se agregó `#g10-fondo` a la salida y la salida se movió a 4,125 local (todo apagado a 59,51 s, cuando arranca el fundido de 0,4 s).
- La capa se renderizó tres veces (una por vuelta de correcciones) y el `overlay` de FFmpeg se rehízo las mismas veces. Los `sobre-video/` que quedaron de las vueltas anteriores se sobrescribieron; no sobra nada.
- Detalles menores del armado: tilde de `LA DIRECCIÓN` corregido; pastillas del kit a fondo blanco; `box-sizing: border-box` en los renglones con `max-width`; pictogramas de g07 y g09 de 180 a 200 px; la X de g08 retimada; y las vueltas de disposición de g02.

## B10c — crítica de los gráficos

Salidas: `graficos/critica/critica.json` (4 vueltas) y, por vuelta, `graficos/critica/rN/` con las tiras (`gNN-gM.jpg`), `hoja.jpg`, `telefono.jpg`, `tira_rapido_*.jpg` y `metricas.json`. Veredicto: `SIGUE` (4 vueltas, las 8 notas en 8 o más).

Vuelta 1 (notas: idea 8, legibilidad 7, movimiento 8, ritmo 7, look 8, sincronía 6, composición 8, terminación 8). Tres problemas:

- **g07, 36,1 s: el golpe 2 se leía 516 ms tarde.** Era el peor del video: el rótulo y la flecha entraban encadenados y el trazo, que es lo que se ve, arrancaba después. Arreglo: el rótulo entra en su segundo (es lo que se lee) y la flecha se dibuja 0,12 s después → 116 ms.
- **g03, 13,4 s: el golpe 2 se leía 245 ms tarde**, por lo mismo. Arreglo: rótulo en su segundo, trazos a 0,14 s y 0,32 s → 111 ms.
- **g10, 56,9 s: la dirección web se partía en dos renglones.** Arreglo: `white-space: nowrap` en `#g10-enlace`, letra en `--etiqueta-min` y `max-width` 920 px.

Se corrigieron además los tres tramos `quieto` (g03 2,7 s y los de g10 y g05): `quieto` más de 2 s topa `ritmo` en 7, y el estilo pide 8.

- **La ampolleta de g03 llevaba el latido de reposo de DESIGN.md 7** (una respiración suave). A 180 px de lado corto (lo que mide `movimiento.py`) ese latido no pasa el umbral de cambio: el tramo 10,9–13,4 s quedaba `quieto`. Se cambió por **un solo destacado** (escala 1 → 1,06 → 1 en 0,3 s, una vez, a 1,85 s), que sí se ve y es del estilo. Lo mismo en `#g05-c2` y en el bloque del cierre de g10.

Vuelta 2: los tres arreglos entraron y bajaron los tiempos, pero quedaron **cuatro golpes `tarde`** (g03 15,1 s 165 ms; g03 16,7 s 183 ms; g07 38,1 s 168 ms; g07 40,2 s 161 ms). Causa real, medida comparando las vueltas: **el pico de energía de la ventana de un golpe lo fija el dibujo grande, así que un rótulo chico que entra primero nunca llega a la mitad de ese pico**, y el golpe se lee tarde. Por eso se probó lo contrario en la vuelta 3.

Vuelta 3: **el rótulo primero y el dibujo después desde `scale: 0`** en los cuatro golpes. Salió peor (268, 283 y 294 ms): el dibujo desde cero tarda todavía más en dar área.

Vuelta 4 (limpia, `hallazgos: []`): **el dibujo entra primero, y no desde cero sino con la receta de bloque grande de DESIGN.md 7** (`scale 0.8`, `y 60`, `rotation giro−14/−24/−26`, resorte `jugueton` o `medio`), que arranca con área visible desde el primer cuadro. Los 22 golpes del video quedan entre 9 y 132 ms de lectura (el peor: g03 golpe 3, 132 ms) y ningún tramo queda quieto 2 s.

- Los 4 cambios de animación están en `compositions/g03.html` y `g07.html` (golpes 3 y 4 de cada uno), más el destacado único en `g03`, `g05` y `g10`.
- `check`, `revisar_kit.py` y `qa_graficos.py` (`OK 8 gráficos`) se volvieron a correr después de cada vuelta; el `overlay` también. `sobre-video/` quedó con la última.
- **Dos hallazgos `text_occluded` de `check` en g07** (el engranaje tapaba `PUEDE ASUMIR` un 22 %, la ventana del software tapaba `LA IA` un 67 %): se corrigieron moviendo los rótulos fuera de la columna del dibujo (`#g07-rot1` a 400/300, `#g07-rot2` a `top: 720`, `#g07-rot3` a `top: 820`) y achicando la caja de `#g07-app` de 240 a 200 px (el svg ya medía 200 y va arriba a la izquierda, así que el dibujo se ve igual y la caja que tapa es más chica). Después: `lint` en 0, `check` con `"ok": true`.
- La salida de la vuelta 1 no se borró (A-020): `critica/r1/` quedó y las vueltas siguientes van en `r2/`, `r3/` y `r4/`.

Paso 6 (una sola vez, sin más vueltas): `capa_final.py` sobre `graficos/capa.webm` — la capa con desenfoque de movimiento.

### B10c otra vez, desde la vuelta 1 y con el lector aparte (2026-10-04, lo pidió Pablo)

El bloque de arriba es el registro de la corrida anterior (4 vueltas, la vuelta 1 escrita a mano). En esta corrida se rehízo la etapa entera desde la vuelta 1, ahora con el lector aparte de A-034 (el pedido: "la crítica de los gráficos (B10c) se hace de nuevo desde la vuelta 1, ahora con el lector aparte. Después, la parada de B11").

- `critica.json` se reescribió con las vueltas 1 y 2. Las carpetas `critica/r1/` y `critica/r2/` se sobrescribieron con las mediciones nuevas (A-020: rehacer una salida es sobrescribirla); las viejas `r3/` y `r4/` quedaron como estaban y ya no las lista `critica.json`. El lector de la vuelta 1 escribió `"quien": "aparte"`.
- La vuelta 1 midió `hallazgos: []` (los dos `tarde` y los tres `quieto` de la corrida anterior ya no están: el paso 5 de aquella corrida los arregló), y el lector aparte marcó las fallas 9, 17 y 18 y puso composición 6, ritmo 7 y legibilidad 7 → `OTRA VUELTA`.
- **Paso 5 de la vuelta 1, problema 1 y 2 del lector (g10, composición y legibilidad)**: la llamada a la acción era una píldora de 44 px sola en un fondo celeste casi vacío, más chica que el logo. Se le agregó un globo terráqueo de 460 px, el rótulo del enlace subió a 52 px ocupando los 930 px del panel y el logo bajó a la fila del enlace con 620×185. **Desvío anotado**: ese globo (`i-globe`) no está en el `contenido` de B06 para g10 y por eso `armar_graficos.py` no lo trazó; no lo marca `revisar_kit.py` (solo mide los pictogramas que el plan declara por golpe). Va dicho en "Decidí yo" de B11.
- **Problema 3 del lector (ritmo)**: los cuatro paneles (g03, g05, g07 y g09) eran la misma banda con la misma fila de tarjetas y píldoras. Se cambió el armado, no el color (cambiar el color del panel haría fallar el `fondo_panel` de `qa_graficos.py`): g03 → una Y (ampolleta arriba, dos caminos que bajan a los resultados); g05 → escalera que baja de izquierda a derecha con tarjetas de 340×400; g07 → relación (robot arriba a la derecha, engranaje abajo a la izquierda, flecha cruzándolo de punta a punta); g09 → jerarquía (persona arriba, equipo de tres robots abajo, app al costado). Cada pieza de cada panel entró con una receta de resorte distinta (falla 17 cubre también las entradas iguales).
- **Falla 9 (composición, tope 7) la marcó el lector para g10, g02 y g08 a la vez**: los tres a pantalla completa tenían los dibujos chicos y todo el contenido arriba. Se agrandaron los dibujos (g02 stickers 470→500, svg 410→440; g08 código 480 y prohibido 440, svg 420/380) y se bajaron o ensancharon los renglones (g02 `top: 920`, g08 `top: 990`) para que la caja del contenido pase el 70 % × 75 % de la zona segura.
- `revisar_kit.py` marcó tres pictogramas de 180 px (mínimo 200 del kit) en g07 y g09: se subieron a 200.
- Después de las correcciones: `lint` 0 errores; `revisar_kit.py` `OK 9 archivos: usan 15 variables y 3 clases del kit, 12 pictogramas`; `check` `"ok": true` y 0 hallazgos; `revisar_kit.py --check` `OK`; capa renderizada en 192 s (4,8 MB); `qa_graficos.py` `OK 8 gráficos`; candidato rehecho con `overlay`. El paso 9 de B10b no se repite: lo cubre `telefono.jpg` de la vuelta 2.
- Vuelta 2: el lector aparte (`"quien": "aparte"`) marcó las fallas 9, 17 y 18 otra vez, con el problema del globo repetido (el globo y la píldora dejaban el tercio de abajo del lienzo vacío más de un segundo). Paso 5: el globo bajó y se achicó a 600 px (left 240, top 300), el logo quedó en 268×80 (left 406, top 975) y el enlace bajó a `top: 1085` (termina en 1213); el contenido pasó a ir de 274 a 1213. Los tres paneles volvieron a cambiar de silueta: g05 quedó en una fila de tres tarjetas paradas sobre una vía, g07 con la app en el medio, debajo de la flecha, y g09 con los tres robots pisándose de a 80 px; g03 conservó su Y (es el único con trazos curvos y una pieza grande arriba, y cualquier otro armado bajaba el ancho del contenido por debajo del 70 % que exige `qa_graficos.py` o empujaba los rótulos fuera del panel).
- Vuelta 3: el lector volvió a marcar las fallas 7, 9 y 17 (`"quien": "aparte"`; composición 7, idea 7, ritmo 7). El problema 2 (g03 golpe 3, `idea`) no venía de la vuelta 2: era nuevo, del pictograma. Los tres se corrigieron en el paso 5 de la vuelta 3 que sigue.

### B10c vuelta 3 → vuelta 4 (paso 5)

Los tres problemas del `r3/lector.json`, cada uno en el archivo de su gráfico:

- **g10 (composición, t 55,1 s)**: el globo y la píldora del enlace seguían dejando el tercio de abajo del lienzo vacío. La causa es estructural: la `zona_segura` (65,270 - 1015,1250, tolerancia 12 px) prohíbe poner contenido debajo de 1250, así que en un gráfico de zona `pantalla` el ~35 % de abajo del lienzo (1262-1920) no se puede llenar con dibujos. Se resolvió llenándolo con masa: `g10.html` se reescribió como **una sola tarjeta blanca con contorno negro que ocupa la zona segura entera (65,278 - 1015,1240)**, con el rótulo del enlace en su medio (65, `top: 760`, 950 de ancho, 52 px, `white-space: nowrap`) y el logo de la marca arriba (340×102 en left 370, `top: 610`). **El globo salió**: el `contenido` de g10 en `paquetes.json` nunca lo pidió (solo el rótulo del enlace y el logo), así que el desvío que se había anotado en la vuelta 1 quedó resuelto. El destacado del enlace es ahora una capa (`#g10-brillo`, del color del sol) que se prende y se apaga, en vez de animar `background-color` con un `#FFD731` a mano (lo marcaba `revisar_kit.py`). La tarjeta y el rótulo van **derechos**, sin el giro del estilo: una caja de 950×962 girada 5° pasaría de x 25 a 1055 y se saldría de la zona segura.
- **g03 golpe 3 y g08 golpe 1 (idea, t 15,1 y 44,9 s)**: el dibujo violeta "no se reconoce como pantalla de código; solo el rótulo lo dice". Se miró el SVG del kit: `i-code` de Phosphor dibuja dos flechas encontradas con una barra encima (un tachado), no una pantalla. Se cambió por **`i-terminal-window`** (una ventana con borde, un signo `>` y un guion: se lee como pantalla de código sin el rótulo), en `g03.html` a 200 px y en `g08.html` a 420 px. `paquetes.json` se actualizó de `code` a `terminal-window` en los dos golpes (si no, `revisar_kit.py` dice "falta el pictograma i-code que el plan pide").
- **g09 (ritmo, t 10,4 s)**: los cuatro paneles seguían leyéndose como "la banda celeste con la misma fila de tarjetas blancas y píldoras". g09 dejó de ser una fila: ahora es una **pirámide** — la persona arriba en el medio (220 px en 430,285), la flecha que baja, el robot que dirige en el medio (200 px en 430,580) y abajo, en fila, el robot de la izquierda (215,750), la ventana de software saliendo del medio del equipo (430,750) y el robot de la derecha (645,750); los rótulos van al costado de lo que nombran (`TU` a la derecha de la persona, `TU EQUIPO` a la izquierda de la base, `TU APP` a la derecha de la ventana). Los pictogramas quedaron en el mínimo del kit (`--dibujo-min`: 200 px) y el contenido entra en el panel (65,270 - 1015,960).

- Controles después de las tres correcciones: `lint` 0 errores; `revisar_kit.py` `OK 9 archivos: usan 16 variables y 3 clases del kit, 11 pictogramas`; `check` (los 30 segundos de `check_at` de `paquetes.json`) `"ok": true`, sin hallazgos, en 74 s; `revisar_kit.py --check` `OK`; capa renderizada en segundo plano en 168 s (4,5 MB); `qa_graficos.py` `OK 8 gráficos`; candidato rehecho con `overlay` (79,9 MB, 2026-10-04 21:26).
- La vuelta 4 sobre esa capa: `movimiento.py` imprimió `OK 8 gráficos, 22 golpes` (sin hallazgos graves: ningún `tarde`, ningún `quieto`). El lector aparte de la vuelta 4 dejó `critica/r4/lector.json`.
- Archivos de prueba que quedaron en la raíz (`A-020`: no se borran): `_tmp_iconos.py`, `_tmp_paq.py`, `_tmp_check.py`.

### B10c vuelta 4 → vuelta 5 (paso 5)

El lector aparte de la vuelta 4 (`"quien": "aparte"`, `critica/r4/lector.json`) bajó las fallas 7, 9 y 18 (idea, composición y legibilidad ya en 8) y dejó **una sola**: la falla 17, con ritmo 7. El problema: "g03, g05, g07 y g09 vuelven a armarse igual: banda celeste arriba y una fila de tarjetas blancas de contorno negro con píldoras". `critica.py` dio `OTRA VUELTA: bajo 8: ritmo 7`.

- **g05 (ritmo, t 24,6 s)**: g05 dejó de ser tres tarjetas sueltas en fila. Ahora es **una sola tarjeta ancha** (`#g05-camino`, 948×400 en 66,330, con el radio de tarjeta y el contorno grueso del kit) con los tres pasos adentro, encendidos de izquierda a derecha (ESPERAR ~24,6 s, PAGAR ~26,8 s, CORREGIR ~29,4 s), y la vía del proceso debajo, de punta a punta del panel (`#g05-via`, 948×16 en 66,745). Los tres pictogramas siguen a 220 px y sus rótulos debajo; a `.g05-paso` se le sacó la clase `k-sticker` para que la fila no se lea como tres cajas y que el vestido de tarjeta lo ponga solo el camino. El plan se respeta: `paquetes.json` pide "los tres pasos en fila" para g05, y siguen siendo tres pasos en fila — lo que cambió es la masa que los contiene. Con eso los cuatro paneles tienen silueta distinta: g03 es una Y (una pieza grande arriba, dos abajo), g05 es una barra ancha con tres dibujos, g07 es un dibujo disperso (robot arriba a la derecha, engranaje abajo a la izquierda, flecha cruzándolo) y g09 es una pirámide.
- Controles después de la corrección: `lint` 0 errores; `revisar_kit.py` `OK 9 archivos: usan 16 variables y 3 clases del kit, 11 pictogramas`; `check` `"ok": true`, sin hallazgos; `revisar_kit.py --check` `OK`; capa renderizada en segundo plano en 171,6 s (4,4 MB); `qa_graficos.py` `OK 8 gráficos`; candidato rehecho con `overlay` (80,2 MB, 2026-10-04 21:38).
- La vuelta 5 sobre esa capa: `movimiento.py` imprimió `OK 8 gráficos, 22 golpes`, sin hallazgos graves (ningún `tarde`, ningún `quieto`, ningún `fundido`). El lector aparte de la vuelta 5 (`"quien": "aparte"`, `critica/r5/lector.json`) bajó todas las fallas menos la 17: idea 8, legibilidad 8, movimiento 8, **ritmo 7**, look 8, sincronía 9, composición 8, terminación 8. El problema 1 de la vuelta anterior sigue `true`: "g05 y g07 arman la misma fila de tarjetas blancas de contorno negro sobre la banda celeste, con sus píldoras de rótulo; g03 y g09 repiten ese panel y esas mismas piezas".
- `critica.py` dio **`TOPE: 5 vueltas; quedan bajo 8: ritmo 7. Van a la parada de revisión.`** (exit 0). La vuelta 5 es la última que permite `--max 5`, así que la etapa cierra con ese 7 y va dicho en "Decidí yo" de B11: el lector aparte sigue viendo la misma fila de tarjetas en g05 y g07 sobre la banda celeste (y el mismo panel y las mismas piezas en g03 y g09).
- El paso 6 (una sola vez, sin más vueltas) se corrió sobre `graficos/capa.webm`: `capa_final.py` en segundo plano (log `graficos/capa-final.log`), `OK 1798 cuadros` en 1632 s (27 min). El desenfoque de movimiento salió bien a la primera, así que el candidato lleva la capa con desenfoque y no la lisa. `qa_graficos.py` sobre la capa final: `OK 8 gráficos` (el desenfoque no baja ninguna medición por debajo de los mínimos). Después `overlay` sobre `render/persona.mp4` → `render/candidato.mp4` (80,6 MB, 2026-10-04 22:21).

## B11 — revisión (2026-10-04, sobre el candidato de la corrida de B10c con el lector aparte)

- Paso 1, formato y sonoridad: `qa_final.py` imprimió `OK videos\...\render\qa-candidato.json` (todo en verde: la sonoridad sigue en −16,7 LUFS, que es lo que ya se había corregido en la corrida anterior de B11).
- Paso 1, la cara: `qa_cara.py` en segundo plano, `OK ningun grafico tapa la cara (118 muestras con cara)` en 110 s.
- Paso 2, la hoja: `render/cuadros/` (32 cuadros en los golpes de los gráficos, `t` 0,50 a 59,46 s) y `render/hoja.png`. Mirada contra `REVISAR.md`: los 8 gráficos se entienden solos, el cierre muestra el logo y `SERVICIOSDIGITALESPBT.SITE` en una línea dentro de la tarjeta blanca, el video termina en negro y ningún gráfico tapa la cara.
- Paso 4, la parada: el candidato pesa 80,6 MB, así que se armó la vista previa en 720p (`render/vista-previa.mp4`, 7,9 MB).
- **Lo que va dicho en "Decidí yo"**: `critica.py` cerró en `TOPE` con **ritmo 7** (la falla 17: el lector aparte sigue viendo la misma fila de tarjetas blancas de contorno negro sobre la banda celeste en g05 y g07, y el mismo panel y las mismas piezas en g03 y g09). Las otras siete notas quedaron en 8 o más. Todas las vueltas de esta corrida las juzgó un lector aparte (`"quien": "aparte"`), nunca el mismo que corrige. El desvío del globo que se había anotado en la vuelta 1 (un pictograma que el plan no pedía) quedó resuelto en la vuelta 3 → 4.

## B11 — revisión, ronda 6 (2026-10-05, con los tres cambios que pidió Pablo) y B12 — entrega

Pablo aprobó el candidato con tres cambios y pidió la entrega sin volver a preguntar. Los tres se corrigieron en el archivo de cada gráfico y la etapa se cerró con la vuelta 6 de la crítica.

Los tres cambios:

- **(1) 0:55, el cierre (g10): la dirección web se leía chica dentro de una tarjeta blanca grande; la llamada a la acción tenía que ser lo que mejor se lee.** El enlace pasó de renglón a banda de destacado del estilo (`--color-fondo-menta`, borde base, 56 px, `font-weight: 800`, `white-space: nowrap`), de punta a punta de la tarjeta (920 px de ancho, `left: 80px`, `top: 734px`, `padding: 70px 40px`); la tarjeta bajó a 920 × 900 en (80,309) y el logo a 340 × 102 arriba del enlace. Se sacó `#g10-brillo` y su regla (era un destello del sol detrás del texto, que además viola el §2 del estilo: el sol no va detrás de texto). **Un primer intento dejó la dirección cortada por el borde de la banda** (56 px ≈ 788 px de ancho contra 774 px de contenido con la banda corta): se corrigió ensanchando la banda a la tarjeta entera y se verificó con una segunda tira que la dirección entra con aire a los dos lados y sigue adentro de la tarjeta con el reposo a 1,03.
- **(2) En g03, g05 y g10 había un pulso donde el estilo pide su reposo.** Los tres destacados (escala 1 → 1,06 → 1 en 0,3 s) se habían puesto en B10c para tapar tramos `quieto`; el estilo no pide latido en esos tramos (S-084: un empuje continuo, nunca un pulso). Se reemplazaron por el reposo de DESIGN.md 7 en cada pieza (`scale: 1.03`, `ease: "none"`, en el centro de cada una): g03 `#g03-bulbo` 1,75 s desde 1,25; g05 `#g05-c1` y `#g05-c2` 2,9 s desde 3,14 y `#g05-c3` 0,92 s desde 5,13; g10 `#g10-tarjeta`, `#g10-enlace` y `#g10-logo` 1,225 s desde 2,9.
- **(3) 0:10, 0:35 y 0:49 (g03, g07, g09): el gráfico arrancaba con una pieza chica sola en su panel; el lugar no tenía que quedar vacío mientras se arma.** Lo primero que entra ahora entra con cuerpo, grande y centrado en su lugar, y recién se corre y se achica a su sitio en el golpe que llena el panel (CONTEXT, "Entrar, salir y quedarse"): g03 `#g03-bulbo` a 1,333× (centrada en 540,615) y el achique al golpe 3 (4,765 s, `Resortes.hacia("medio", { scale: 1, x: 0, y: 0 })`); g07 `#g07-robot` a 2,133× y el achique al golpe 3 (3,462 s); g09 `#g09-persona` a 2,909× y el achique al golpe 2 (1,541 s). El achique se ató al golpe que deja el panel lleno: si se movía antes, el panel quedaba vacío en el hueco del medio y `movimiento.py` lo marcaba `vacio`.

Controles, en orden:

- `lint` 0 errores; `revisar_kit.py --check` OK.
- `hf.ps1 snapshot` de los cinco gráficos tocados (tiras de contacto, antes de la corrida larga): la dirección del cierre entra con aire, el reposo deja todo adentro de la zona segura en los cinco.
- `vuelta_graficos.py --medir 6` en segundo plano, 355 s → `graficos/critica/r6/`: `metricas.json` con `hallazgos: []`, `vacio` 0 s en g03, g05, g07 y g10 y 0,167 s en g09, `quieto` entre 0,867 y 1,467 s. Es la vuelta con la que se cierra (las vueltas 1 a 5 quedan como registro).
- `capa_final.py` sobre `graficos/capa.webm` (desenfoque de movimiento, obturador 180°): en segundo plano, `OK 1798 cuadros` en 1821 s; sobrescribió `capa.webm` y `capa.webm.json`.
- `qa_graficos.py` `OK 8 gráficos` sobre la capa final; `overlay` de FFmpeg sobre `render/persona.mp4` → `render/candidato.mp4` (81,6 MB).
- `qa_cara.py` en segundo plano: `OK ningun grafico tapa la cara (118 muestras con cara)` en 148 s.

B12 — entrega:

- `qa_final.py` sobre el candidato (`render/qa-candidato.json`): `ok: true`, todo en verde (la sonoridad no se movió: −16,8 LUFS).
- Se creó `final/` y se copió el candidato a `final/FINAL.mp4`: **mismo hash, True** (81.632.236 bytes).
- `qa_final.py` sobre `final/FINAL.mp4` → `final/qa-final.json`: `OK`, `ok: true`, 15 de 15 controles en verde, ninguno sin verde.
- `final/REPORTE.md` escrito.
- El pedido era "haz la entrega (B12) sin volver a preguntarme", así que la parada de B11 quedó respondida con estos tres cambios y el FIN cierra el video.

Problemas resueltos y decisiones por defecto:

- **La dirección cortada en el primer armado de la banda** (arriba): se resolvió en la misma etapa, sin preguntar, y quedó verificada con una tira de contacto.
- La entrega se hizo por defecto a `final/`, como dice B12.
- **Sobrantes que quedan y no se borran (A-020)**: `_tmp_medir.py` en la raíz del ICM (guion de medición de las vueltas de disposición; reemplazado por `movimiento.py`), y `render/cuadros/c33.png` y `c34.png`, que quedaron de la tira de 34 cuadros de una corrida anterior de B11 (la tira nueva de 32 los tapó de c01 a c32 y no los usa).

## B11 — revisión (corrida anterior, antes de la última B10c — queda como registro)

La corrida de B11 que sigue es anterior a B10c: los gráficos cambiaron después, así que se volvió a correr entera sobre el candidato nuevo.

Salidas (esta última corrida): `render/qa-candidato.json` (`ok: true`), `render/qa-cara.json` (`OK`, 118 muestras con cara, ningún tramo tapado), `render/hoja.png` (32 cuadros), `render/vista-previa.mp4` (7,9 MB, 720p) y `render/candidato.mp4` (80,8 MB).

- **El control de sonoridad volvió a dar en rojo, y esta vez el arreglo fue al revés que la vez anterior.** `qa_final.py` pedía `-16.7 ±1.0` (lo que dicen `style-system.json` y EDITING_STYLE §11: −16,7 LUFS ±1, rango 3-4 LU, pico ≤ −1 dBTP) y el candidato medía −18,1. La nota de B09 de la corrida anterior ("el estilo pide −18,2") estaba equivocada: se había masterizado la voz 1,4 LU por debajo del estilo. Se volvió a correr B09 completo con los valores del estilo (voz −16,9 LUFS, LRA 2,8, −1,5 dBTP; mezcla −16,8 LUFS, −3,2 dBTP, 22 efectos), se rehízo `persona.mp4` (136 s) y el `overlay` con la capa final, y `qa_final.py` imprime `OK`.
- `qa_cara.py`: 114 s en segundo plano, `OK`, 118 muestras con cara, 0 tramos tapados.
- La hoja de 32 cuadros (un cuadro por golpe de cada gráfico más los cambios del plan) se miró contra `_sistema/graficos/REVISAR.md`: los 8 gráficos se entienden solos, no tapan la cara, el cierre muestra el logo y `SERVICIOSDIGITALESPBT.SITE` en una línea, y el video termina en negro.
- Mirar con atención en `vista-previa.mp4`: las oclusivas, porque la voz subió 14 dB desde el raw y el limitador está en −1 dBTP.

---

## B11 — revisión (corrida anterior, antes de B10c — queda como registro)

Salidas: `render/qa-candidato.json` (`ok: true`, todos los controles en verde), `render/qa-cara.json` (`OK`, 118 muestras con cara, ningún tramo tapado), `render/cuadros/` + `render/hoja.png` y `render/vista-previa.mp4` (7,8 MB, 720p).

- La primera corrida de `qa_final.py` dio en rojo `sonoridad` (medido -16,8 contra -18,2 ±1,0) y `fundido final` (223,3). Las dos causas y sus arreglos están en B09 y B10b. Después de los arreglos, `qa_final.py` imprime `OK` a la primera.
- `qa_cara.py`: 119 s en segundo plano, `OK`. La corrida anterior (sobre el candidato viejo) se descartó y se volvió a correr sobre el candidato final.
- La hoja de 32 cuadros se armó con 34 cuadros extraídos (los dos últimos se miraron aparte, para ver el cierre y el negro final); el `tile=8x4` usó los primeros 32. Se revisaron los 8 gráficos contra `_sistema/graficos/REVISAR.md`: la idea se entiende, no tapan la cara, el cierre muestra el logo y el enlace, y el video termina en negro.
- El candidato pesa 80 MB (más de 30), así que va con vista previa de 720p.

## B14 — limpieza (2026-10-05)

- Pablo pidió liberar el espacio de los videos entregados (A-035). `limpiar_video.py --aplicar`: 215 archivos, 670,9 MB; el video quedó en 97 MB y `final/FINAL.mp4` igual. Lo borrado y la etapa que lo vuelve a generar: `limpieza.json`.
