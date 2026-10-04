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

## B11 — revisión

Salidas: `render/qa-candidato.json` (`ok: true`, todos los controles en verde), `render/qa-cara.json` (`OK`, 118 muestras con cara, ningún tramo tapado), `render/cuadros/` + `render/hoja.png` y `render/vista-previa.mp4` (7,8 MB, 720p).

- La primera corrida de `qa_final.py` dio en rojo `sonoridad` (medido -16,8 contra -18,2 ±1,0) y `fundido final` (223,3). Las dos causas y sus arreglos están en B09 y B10b. Después de los arreglos, `qa_final.py` imprime `OK` a la primera.
- `qa_cara.py`: 119 s en segundo plano, `OK`. La corrida anterior (sobre el candidato viejo) se descartó y se volvió a correr sobre el candidato final.
- La hoja de 32 cuadros se armó con 34 cuadros extraídos (los dos últimos se miraron aparte, para ver el cierre y el negro final); el `tile=8x4` usó los primeros 32. Se revisaron los 8 gráficos contra `_sistema/graficos/REVISAR.md`: la idea se entiende, no tapan la cara, el cierre muestra el logo y el enlace, y el video termina en negro.
- El candidato pesa 80 MB (más de 30), así que va con vista previa de 720p.
