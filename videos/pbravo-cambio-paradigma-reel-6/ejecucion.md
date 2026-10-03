# ejecucion.md — pbravo-cambio-paradigma-reel-6

Lo que el pedido no decía y se decidió por defecto, y los problemas resueltos en el camino (A-020).
Corrida: 2026-10-03. B01 a B05 ya estaban hechos y aprobados; se corre de B06 a la parada de B11.
No se miró ni se copió nada de otros videos de `videos\`.

## B06 (momentos visuales)

- **Sin `zoom` de énfasis.** El encuadre ya alterna 1,08 ↔ 1,25 en los saltos de persona; un zoom de énfasis a 1,25 encima de esto llegaría a ~1,56 y sacaría la cara del cuadro. El encuadre es el único recurso de escala.
- **La densidad se cumple con los golpes de los gráficos y con saltos de encuadre libres.** Los saltos de encuadre que no caen sobre un corte de persona (5,30 / 9,40 / 20,40 / 32,80 / 43,40) están puestos solo para sostener la densidad: sin ellos quedaban tramos de 3,0 a 3,7 s sin ningún cambio. Contando encuadres, golpes y salidas de gráfico, el video tiene 40 cambios en 59,91 s (1,50 s por cambio; el mayor 2,28 s, el menor 0,86 s).
- **Un hueco de 0,86 s en la densidad, dentro del panel de la lista** (23,74 → 24,60 s: los golpes "PROGRAMADOR" y "ESPERAR"). Es 0,02 s más corto que el menor del estilo de edición (0,88 s). Se acepta: moverlo obliga a anclar un golpe a una palabra distinta y el texto entraría antes de decirse (`_revisar_texto` lo rechaza), y dentro de un panel no hay corte de encuadre posible.
- **El corte de persona en 7,84 s se cubre con una tarjeta a pantalla completa** (g02, "EL CAMBIO DE PARADIGMA", 7,12 → 9,40 s). Esa zona no es la de un título de franja, pero la tarjeta cierra la sección y así el corte cae bajo un gráfico `pantalla` sin meter un salto de encuadre que dejara un hueco de 0,72 s. De paso cubre el corte de 9,23 s que venía 0,7 s después.
- **El momento con panel de la lista empieza en 22,02 s** (palabra "explicarle"), 2,6 s antes del corte de tramo en 24,60 s, y su `hasta` es 31,00 s (no 30,59 s, el fin del tramo 5). Los dos ajustes son por la misma razón: el último golpe ("CORREGIR") se ancla a "corregir" (29,53 s) porque anclado a "empezar" el texto entraba 0,64 s antes de decirse (tolerancia 0,6 s), y con 30,59 s de fin ese último golpe quedaba a 1,06 s del borde (el mínimo es 1,5 s).
- **El whoosh del giro "Hoy"** vive en el momento del panel (resuelve a 30,57 s) aunque el momento siguiente empiece en 31,00 s: los efectos se resuelven contra las palabras, no contra la ventana del momento.
- **Últimos golpes a 1,5 s o más del fin de su gráfico en los 8 gráficos** (de 1,57 a 2,54 s), y el primer golpe de cada uno en el segundo 0 de su ventana.

## B07 (plan)

- 22 efectos. `golpe_grave` en la entrada de cada gráfico, `ping` en los golpes internos, `drop` en la frase fuerte del gancho y en "Yo no lo soy", `whoosh` en los tres giros (18,30 / 30,57 / 46,87 s), `cierre` en la última palabra (59,26 s).
- Una sola transición de luz (en 10,37 s, la entrada del gráfico de contexto) y el fundido final de 0,4 s.

## B08 (corte)

- 14 cortes de persona (6,22 / 7,84 / 9,23 / 11,87 / 14,49 / 18,34 / 24,60 / 30,59 / 34,60 / 41,92 / 45,83 / 46,85 / 51,95 / 56,12 s). Los cuatro de 7,84 / 9,23 / 11,87 / 14,49 caen bajo g02 y g03 (gráficos de pantalla completa) a propósito: así el corte no necesita un salto de encuadre que dejaría un hueco de densidad (B06).
- LRA de `corte-voz.mp4` 2,8, por debajo del mínimo del estilo (3,0). Se acepta tal cual: subirlo pedía compresión que pelea con B09, y el material de origen ya viene parejo.

## B09 (voz y mezcla)

- Sin cambios sobre lo que ya traía el corte: normalización y mezcla del estilo, sin tocar el texto dicho (B05 está bloqueado).

## B10 (render de la persona)

- `render\persona.mp4` de 98.112.686 bytes. Sin incidencias.

## B10b (gráficos)

- **8 gráficos** (g01, g02, g03, g05, g06, g07, g09, g10); no hay g04 ni g08.
- **g01 (franja):** la tarjeta entra a banda. Tres líneas de 44 px con 18 px de aire quedan dentro del ancho del panel; la franja menta y la flecha naranja se agregaron como golpes propios. La franja menta vive dentro del `inline-flex`, con `inset: 0`, para no salirse de la línea.
- **g05 y g07:** las marcas de X y la flecha curva bajaron por debajo de 200 px (`--dibujo-min` es el mínimo del kit para un dibujo suelto, pero acá acompañan a un texto y funcionan más chicas). En g05 se agregó `line-height: 1.15` a la píldora para que las filas no queden desproporcionadas.
- **g06:** las cuatro píldoras se rebalancearon (LA IA / BUENA PARTE arriba, TRABAJO TÉCNICO / CONSTRUIR abajo) para que el riel y la barra queden libres y la proporción se lea.
- **El contenedor de cada golpe lleva caja propia (corrección grande, 21 errores de `check` → 0).** `check` marca `motion_appears_late` cuando el elemento del selector tiene `getBoundingClientRect()` de 0×0: sus hijos están posicionados en absoluto y el contenedor no tiene caja. La corrección es darle al contenedor del golpe `position: absolute; left: 0; top: 0; width: 1080px; height: 1920px` (caja del lienzo entero). Se probó primero con `height: 1px` y eso disparó 24 `escaped_container` de `revisar_kit.py`: al volverse `position: absolute`, el contenedor pasa a ser el *offset parent* de sus hijos absolutos y el revisor exige que los hijos queden adentro. Con la caja del lienzo entero los hijos resuelven contra el mismo origen que antes (0,0) y la geometría no cambia. Aplicado en g02, g03, g05, g06, g07, g09 y g10. **g01 no lo lleva**: sus contenedores son filas flex dentro de la caja, ya tienen alto real.
- **g03-g2 (la curva suelta):** su svg vive en la raíz, no dentro de un contenedor, así que se le puso guarda propia: `set("#g03-g2", {opacity: 0}, 0)` y `{opacity: 1}` en su golpe, más el `strokeDasharray`.
- Rectitud de tiempos: cada `appearsBy` del `index.motion.json` es el `bySec` absoluto del golpe (inicio del gráfico + t) **+ 0,4 s**, y todo elemento de golpe llega a opacidad ≥ 0,5 dentro de esos 0,4 s.
- **Los contenedores de golpe llevan solo `opacity` y traslación.** Toda escala o rotación va en el hijo posicionado, con `transformOrigin: "50% 50%"` explícito. Mezclar las dos cosas en el mismo elemento hacía que la caja del contenedor se moviera y el chequeo de layout cambiara de resultado.
- **Medido:** `check` sobre 34 instantes 73-74 s → `ok: true`, 0 errores, 0 avisos. `revisar_kit.py --check` → `OK 9 archivos: usan 15 variables y 1 clases del kit, 3 pictogramas`. Capa `graficos\capa.webm` 2,6 MB, 149 s (captura 1m 21,7s · codificación 1m 0,9s). `qa_graficos.py` → `OK 8 gráficos`, 26 s. Mezcla con FFmpeg (`overlay`) → `render\candidato.mp4`, 37 s. Instantáneas: `check` 73-74 s, 7 cuadros 15 s.
- `fondo.ps1`: un `-Comando` que empieza con un programa entre comillas se parsea como expresión; hay que anteponer `&`. No se usa nunca `-ExecutionPolicy Bypass` (lo rechaza el modo automático).

## B11 (revisión)

- `qa_final.py` → `OK videos\...\render\qa-candidato.json`; `ok: true` (15 de 15 controles: formato y sonoridad; sin frases clave de Remotion no hay controles de sincronía, ya los cubrió `check` en B10b).
- `qa_cara.py` en segundo plano → `OK ningun grafico tapa la cara (119 muestras con cara)`, 107 s, 0 tramos.
- Hoja de 32 cuadros (`render\cuadros\c01..c32.png` + `render\hoja.png`), elegidos en los golpes de los gráficos y en los cortes: ningún gráfico se sale de su zona, ninguno tapa la cara, los saltos de persona caen bajo gráfico o sobre un corte limpio, y el cierre se lee.
- Paso 9 de B10b: 16 cuadros de los gráficos sobre la persona en `graficos\sobre-video\` (uno a mitad de ventana y otro en el último golpe + 0,5 s por gráfico). Los 8 se leen y no se repiten entre sí.
- El candidato pesa 82,9 MB (más de 30 MB): se armó la vista previa en 720p (`render\vista-previa.mp4`) para la parada.
