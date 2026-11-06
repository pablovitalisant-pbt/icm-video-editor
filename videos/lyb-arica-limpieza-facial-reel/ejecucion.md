# Ejecución — lyb-arica-limpieza-facial-reel

## B01 — ingesta (2026-11-04)

- Identificador: `lyb-arica-limpieza-facial-reel` (no existía).
- Estilo de edición `limpieza-facial`: está en `estilos/edicion/limpieza-facial/` completo y aprobado (`estilo.md`, `EDITING_STYLE.md`, `medidas.json`, `style-system.json`; `estilos.py --estado` dice "nada, el estilo está listo"), pero `estilos.py --lista` no lo muestra en la lista de edición. Se sigue con el estilo igual; el `--lista` no se toca (A-032).
- Estilo de gráficos `tipografia-cinetica` (el 9 de la lista, es el que pidió Pablo como "tipografía cinética").
- Marca: `ninguna` y sin logo (Pablo no la nombró al responder la parada de inicio; A-044).
- B-roll: 0 IA (Pablo dijo "sin b-roll") y 0 propio (el material no trae más clips que el video principal).
- Video principal: `WhatsApp Video 2026-11-04 at 1.17.45 PM.mp4` (único video; 82,8 s, 576 × 1024 vertical, VFR, audio stereo).
- Material de apoyo: `WhatsApp Image 2026-11-04 at 1.17.44 PM.jpeg` (1080 × 1080).
- Decisión por defecto: se edita todo el video (el pedido no dijo un tramo).

## B02 — transcripción (2026-11-04)

- WhisperX no encontró habla ("No active speech found in audio", 22 s) y la pista de audio del clip está en silencio digital (`volumedetect`: media y pico −91,0 dB). El video es sin voz: `narracion: texto` en `video.md` (A-052), el texto en pantalla narra.
- Clip único para "Sin voz": el video de 82,8 s (vertical 576 × 1024, con pista de audio vacía).
- Música: obligatoria y el material no trae pista; `sonidos/musica/pistas.json` está vacío. Parada B01 pidiendo la pista. Pablo la hizo con Suno: `Glowing Skin.mp3` (213,3 s, 48 kHz stereo, −14,9 LUFS, LRA 6,3; ficha en `ingesta/musica-tecnico.json`). El tramo que se usa es el que arranca en el segundo 70 (`musica_desde: 70` en `video.md`; elegido con la onda y ventanas de 10 s: desde ahí la energía es pareja y sostenida).

## B03 — visual (2026-11-04)

- Clip único de 82,8 s con 34 cortes internos (una sesión real, cámara en mano). El detalle por segundos está en `video.md` ("Visual (B03)").
- Fuera de la edición: 0,0–1,0 s (pasillo, sin la esteticista) y 80,5–82,8 s (outro negro de CapCut con marca de agua).
- La lámina del servicio es la fuente del texto que narra y de los datos del cierre (1 h 30, $40.000, evaluación gratuita).

## B06 — momentos y gráficos (2026-11-04)

- 14 gráficos, uno por bloque, anclados a los golpes de texto (`visual-moments.json`). `adelanto: 0` y cada momento termina 0,35 s antes del bloque siguiente (`momentos_graficos.py --revisar`: "OK 14 gráficos"; con −0,30 avisaba del mínimo de 0,3 s).

## B08 — corte (2026-11-04)

- Montaje de 14 segmentos, 48,5 s, 1080 × 1920, 30 fps; `corte.mp4.json` dice 1455 cuadros y diferencia 0,0 s con `cortes.json`.
- Color del estilo aplicado con `color.py --igualar/--aplicar` (fuerza 0,8). El filtro mide de arranque luma 0,490 → 0,506 (objetivo 0,483), contraste 0,734 → 0,776 (0,837), saturación 0,206 → 0,312 (0,329): el corte quedó dentro del margen del estilo. `corte-sin-color.mp4` queda al lado (se sobrescribe, no se borra).
- Control de planos (sin voz, A-052): la primera hoja `qa-narrativo/planos.png` mostró tres bloques con la imagen equivocada — 6 y 7 («Extracción de impurezas», «una por una») caían sobre el secado previo, sin la pinza; 10 y 11 («Martillo frío», «Spray de oxígeno») mostraban el frasco y el martillo en vez del martillo y el spray. Se movieron los rangos del `script-lock.json` a la toma correcta **sin cambiar el texto, el orden ni la duración de ningún bloque** (6: 28,8–32,2; 7: 32,2–35,8; 10: 53,6–57,1; 11: 57,1–60,6), se regeneró `cortes.json` (48,5 s, mismos tiempos), se volvió a montar y a aplicar color, y la hoja nueva muestra en cada bloque lo que dice su texto.
- Densidad del estilo (corte cada ~1,1 s) cubierta con los 34 cortes internos del material (~1,5 s entre ellos) más los 27 golpes de texto; no hizo falta recortar más ni re-bloquear el guion.

## B09 — voz y mezcla (2026-11-04)

- Sin voz (A-052): `corte-voz.mp4` es una copia de `corte.mp4` (su audio no entra) y la música es la base de la pista.
- `mezclar.py --sin-voz` con el MP3 entero y `--musica-desde 70` dejó la mezcla en −19,4 LUFS (objetivo del estilo −20,3 ±0,5): la medición de la pista que hace la herramienta no coincide con el tramo que suena. Se recortó el tramo antes (FFmpeg, 48,5 s desde el segundo 70 → `montaje/musica-tramo.wav`) y la mezcla con ese archivo quedó en **−20,2 LUFS, LRA 2,8, pico −6,4 dBTP** (`mezcla.wav.json`: `modo: sin_voz`, sin efectos —el estilo no lleva—). `mezcla.wav` es la pista final.

## B10b — gráficos (2026-11-04)

- Programa único `graficos/index.html` (`window.seek(t)` sobre el motor de A-039), 14 bloques anclados a los golpes de `paquetes.json`. El texto de `textos.json` está tal cual en pantalla (sin voz, A-052).
- La composición se rediseñó tres veces, cada una medida con el control de la persona y `variedad.py`:
  1. franjas negras por bloque: la persona quedaba en un recuadro y la variedad daba `MONOTONO` (11 de 14 con la franja de arriba) → se sacaron las franjas.
  2. persona recortada (`persona(t)`) sobre negro pleno con el cuadro escalado: la máscara de `render/recorte/alfa.mp4` deja bordes de estampa y cuerpos fantasma en los primeros planos (medido: 13 % de cobertura con borde suave a 44,6 s; 26 % a 34,8 s; a 28,4 s el recorte del barbijo y la redecilla da una mancha) y en 4 bloques la persona desaparecía → se descartó el recorte para dibujar.
  3. cuadro real a pantalla completa (`fondo(t)`, que ya trae a la persona) ampliado y corrido, con todo lo que queda arriba de la última línea de texto deshecho en negro (fundido de 420 px) y, en la mitad de los bloques, los costados fundidos también. Es la que quedó: la persona se ve siempre, grande, cortada por los bordes del cuadro, y ningún texto cae sobre ella (guía, punto 2; A-045).
- Variedad (A-048): el alto del negro (`fb`, atado a la última línea de cada bloque), el corrimiento del cuadro (`dx0`: 8 bloques a la izquierda/centro, 6 a la derecha) y los costados fundidos o no alternan bloque a bloque.
- Control de la persona: `OK control: 76 cuadros con persona, 0 tapadas, 0 cortes` (código 0). `variedad.py`: `OK 14 momentos, 0 repiten` (código 0). Las dos vueltas anteriores daban `REPITE` (16,9 s y 20,3 s) y `MONOTONO` (media-abajo en 8 de 14).
- Revisión propia en `graficos/revision.md` (3 vueltas; la última sin notas bajo 8). Los 3 peores de la última vuelta: el borde de arriba del cuadro se ve recto en los segundos de mucho brillo (2,0 s; 44,6 s) — el fundido se estiró a 420 px y en 44,6 s la toalla clara sigue cortando contra el negro; «CAPA POR CAPA» cae sobre un primer plano desenfocado (12,4 s, bloque de 1,65 s); el cierre muestra la mano con el frasco y el rostro entra recién en 47,6 s. Los dos últimos son del material y de los tiempos bloqueados en B05: no hay otra toma para esos segundos sin cambiar el corte.
- `tomas.md` actualizado a la composición final (columna «Composición» y la línea de variedad).

## B10c — revisión (2026-11-04)

- Pasada 1: `autoeval.py --pasada 1` y un crítico aparte (`autoeval/p1/critico.json`, `quien: aparte`) sobre 14 bordes y 5 muestras. El crítico puso 5 problemas; el veredicto propio de la pasada 1 quedó en `LISTO pasada 1` y el aparte dijo «Todavía no».
  1. 4,0 s: medio segundo casi negro con una mancha blanca, la esteticista entra recién a 4,7 s y «TODO EMPIEZA» entraba en gris → **arreglado** en el corte: el tramo 2 arranca en 6,05 s del material en vez de 6,40 (recorte s1 `2.35/6.05`), el texto entra en blanco desde el primer cuadro y el borde 02 ya no tiene el hueco negro.
  2. 11,7 s: «CAPA POR CAPA» sobre un primer plano desenfocado de piel sin producto → **mejorado**: el bloque pasa a cuadro casi entero (z 1,05, `dx0` 0,15, costados fundidos) y en el recorte se ven las manos enguantadas aplicando el producto; el tramo sigue durando 1,65 s porque el corte está bloqueado en B05 y no hay otra toma continua para esos segundos.
  3. Tildes faltantes en «ULTRASÓNICA» y «OXÍGENO» → **falso**: las dos estaban escritas con tilde y la fuente Anton tiene los glifos (verificado con `fontTools` y con recortes ampliados); lo que pasaba es que la tilde quedaba enterrada bajo la línea de arriba. Se bajaron «Y EXFOLIACIÓN» (y 560→590), «ULTRASÓNICA» (560→600) y «DE OXÍGENO» (560→620) y se revalidó a 15,42 s y 36,0 s: tildes limpias.
  4. 30,4 s: el corte a «MARTILLO FRÍO» caía sobre 0,4 s de la caja del producto girada (marca «Eniks») y el martillo entraba a 30,8 s → **arreglado** moviendo el corte (s9 `54.0/57.5`, s10 `57.5/61.0`); el borde 10 quedó sobre el martillo azul en la cara.
  5. Primer cuadro del feed oscuro y sin rótulo → **arreglado** con `entra: -0.35` en «LIMPIEZA FACIAL»: el resorte arranca 0,35 s antes del 0 y la palabra ya está puesta en el cuadro 1.
- Ritmo: se agregaron quince golpes a mitad de bloque (la palabra se infla o se estira 0,12 s y vuelve en 0,35 s, con tope de escala para no salir del margen) y tres barras que crecen, buscando subir `ritmo.eventos_por_min`. **Medido que no sirve**: `eventos.py` hace `scdet` sobre el cuadro y no registra cambios solo de texto ni de gráfico —la lista de 31 eventos con `scdet` sale idéntica con y sin golpes—. El ritmo está atado a los cortes propios del material y solo se subiría cambiando el corte bloqueado en B05; queda fuera de banda y se informa en B11.
- Fidelidad (`fidelidad.py videos\lyb-arica-limpieza-facial-reel estilos\edicion\limpieza-facial\medidas.json`): color, música y efectos adentro de la banda. Quedan fuera `ritmo.eventos_por_min` 38,351 (banda 44,542–60,262), `ritmo.mediana_entre_eventos_s` 1,283 (banda 0,850–1,150) y las tres líneas `habla.*` (200,1 % hablando, pausa p90 0 s, 0 pausas por minuto), que **no aplican sin voz** (A-052).
- Pasada 2: `autoeval.py --pasada 2` con `autoeval/p2/revision.json` (14 bordes y 5 muestras en `ok: true`), control de la persona `75 cuadros con persona, 0 tapadas, 0 cortes`, `variedad.py` `OK 14 momentos, 0 repiten`, y `autoeval.py --veredicto` → `LISTO pasada 2: sin fallas`.
- Recorte: `persona.mp4` se re-renderizó tras cambiar el color y el corte. El primer `recorte.py` (pid 17432) seguía corriendo sobre el `persona.mp4` viejo y bloqueaba el archivo (`EPERM` de Remotion al renombrar); se renderizó aparte a `persona-nuevo.mp4` y se recortó a `render/recorte-nuevo`. El recorte viejo terminó solo (821 s) y entonces se copió `persona-nuevo.mp4` sobre `persona.mp4`. El motor rechazó el `recorte-nuevo` copiado («el recorte no es de este video»: `recorte.json` guarda la huella del origen), así que se volvió a correr `recorte.py` sobre el `persona.mp4` canónico hacia `render/recorte` y el control volvió a dar `OK`. Quedan en disco `render/persona-nuevo.mp4` y `render/recorte-nuevo/` (no se borran, A-020).
- `revision.md` y `tomas.md` actualizados con esta vuelta (Vuelta 4).

## U02 — actualización del estilo de gráficos (2026-11-05)

- Pedido de Pablo en la parada de B11: «corrige los textos y backgrounds que tapan la cara. El background negro debería ser claro y semi transparente. Las letras usadas deberían ser más variadas, combinar más de una fuente en cada frase (fuentes que se sepa que se ven bien juntas)» y «asegurate de que el tamaño de cada fuente utilizada tenga proporciones armónicas respecto a la otra fuente utilizada en la misma frase». Es un cambio de look general → U02 (`etapas/U02_actualizar-graficos/CONTEXT.md`), no una vuelta de B10c.
- El fondo claro ya estaba en el estilo desde el 2026-11-04 (`ajustes.md`, punto 2 de `guia.md`): lo que faltaba era que los gráficos de este video lo usaran. Se aplicó el cambio de letras: `guia.md` punto 3 — Anton manda, Playfair Display Italic acompaña, Archivo Narrow 700 en etiquetas, y los tamaños de una frase salen de una sola cifra bajando de 1,5 en 1,5 (0,67 / 0,44 / 0,30 / 0,20).
- `muestra/index.html` rehecha con la itálica y la escala, hoja y control (`13 cuadros, 0 tapadas, 0 cortes`); `estilo.md`, `ajustes.md` y `CAMBIOS.md` del estilo actualizados; `aprobado: 2026-11-05`. Pablo aprobó el cambio (`sigue U02`, 10:33).

## B10b — gráficos, vuelta por el estilo nuevo (2026-11-05)

- Se rehízo `graficos/index.html` con el fondo del estilo (`fondoClaro(t)`: crema `#F4F1EA`, dos luces y un brillo que se corren en ciclos de 9 y 13 s, más el adorno de línea fina del 10–20 %) y la persona en una **ventana**: su cuadro real recortado a un rectángulo pegado al borde de abajo de la pantalla, con el punto del cuadro que se muestra elegido en cada bloque (`cy`) para dejar la cara, las manos o el aparato adentro. La frase va arriba, en la zona 270–1250, nunca encima de ella.
- El recorte (`persona(t)`) se había descartado en la vuelta anterior para dibujar (los primeros planos daban bordes de estampa y cuerpos fantasma): no se volvió a usar. La ventana muestra el cuadro real, así que la cara nunca queda tapada y no hay borde de estampa.
- Por qué la ventana y no el recorte contra el crema: en los bloques 5, 6 y 7 (13,7–23,55 s) la piel ocupa el 93–96 % del cuadro y el recorte deja 4 a 7 % de crema, sin lugar para la frase; la ventana deja siempre una franja de crema arriba para el texto.
- Letras y tamaños: cada frase lleva dos letras (Anton + Playfair Display Italic; etiquetas en Archivo Narrow 700) y los tamaños bajan de 1,5 en 1,5 desde el alto de la palabra. El acento rota naranja → rojo → borgoña; el oro y el blanco del look anterior no se usan sobre claro.
- Un error propio corregido: `rotulo()` tomaba `tx.x` y no lo tenía para los textos centrados; `translate(NaN, …)` no mueve el lienzo (la especificación de canvas ignora la llamada) y el texto salía en la esquina. Ahora el centro es 540 por defecto, y `ventana()` centra en `cx` 540 y `cy` del bloque cuando no se dicen.
- `textos.json` reescrito con lo que se ve de verdad (cada texto desde su golpe hasta el fin de su bloque) y `tomas.md` con la composición de cada bloque.
- Control de la persona: `OK control: 90 cuadros con persona, 0 tapadas, 0 cortes`. `variedad.py`: `OK 14 momentos, 0 repiten` (antes dio `REPITE g07` y `MONOTONO media-abajo en 8 de 14`; se cambiaron los anchos y altos de ventana hasta que ningún tipo de composición pasó de la mitad).

## B10c — revisión, vuelta por el estilo nuevo (2026-11-05)

- Pasada 3 (`autoeval.py --pasada 3`): `14 bordes, 5 muestras, 0 fallas medidas`; `heredados: 0 de 19` (todo cambió respecto de la pasada 2, porque cambió el look entero), así que las 19 imágenes se miraron a mano y quedaron en `ok: true` en `autoeval/p3/revision.json`. Lo más flojo que se vio: el bloque de «UNA POR UNA» (20,3–23,55 s) cae sobre la frente y la ceja y la pinza entra al final, y el cierre (47,3 s) muestra la oreja; los dos son del material y de los tiempos bloqueados en B05.
- Fidelidad (`fidelidad.py … estilos\edicion\limpieza-facial\medidas.json`): color, música y efectos dentro de la banda. Fuera: `ritmo.eventos_por_min` 38,351 (banda 44,542–60,262), `ritmo.mediana_entre_eventos_s` 1,283 (0,850–1,150) y las tres líneas `habla.*` que no aplican sin voz (A-052) — `tiempo_hablando_pct` 200,1 %, `pausa_p90_s` 0 y `pausas_mas_03_por_min` 0. Es lo mismo que en la vuelta anterior: el ritmo está atado a los 31 cortes propios del material y el corte quedó bloqueado en B05.
- Crítico aparte (A-036, `autoeval/p3/critico.json`, `quien: aparte`), sobre las mismas 19 imágenes. Puso cinco problemas:
  1. 44–45,4 s: la ficha del cierre arranca casi vacía y «1 H 30» se ve gris hasta 45,4 → **no es falla**: es la entrada por resorte del texto (0,43 s) y el gris es el antialias de una etiqueta de 42 px visto en la tira, que va a 216 px de ancho por cuadro. A tamaño real el texto entra en tinta plena.
  2. «evaluación gratuita» en sans de sistema y no en Archivo Narrow → **falso**: el cuadro a tamaño real (46,8 s, recorte `crop-cierre.png`) la muestra en Archivo Narrow, y «PROTECCIÓN SOLAR» también.
  3. «LIMPIEZA FACIAL» (g01), «CAPA» (g04), «UNA» (g07) y «MARTILLO FRÍO» (g10) subían sobre la zona legible (y < 270) → **cierto y medido**: se midió con Pillow la primera fila con tinta en cada cuadro y daba 265 (g01), 253 (g04), 245 (g07) y 259 (g10). Se bajaron las líneas de esos cuatro bloques (g01 346/485/625; g04 360/470/580; g07 375/505/640; g10 370/500) y se volvió a medir: 276 (g01), 286 (g04), 288 (g07) y 274 (g10), todas adentro. Las palabras que golpean a mitad de bloque quedaron lejos del borde, así que el golpe de escala no las saca de la zona.
  4. «por» y «deluxe» repiten el acento de la frase → la guía permite un acento por cuadro y en esas dos frases el acompañamiento va del mismo color que la palabra (un solo acento); no se cambió.
  5. Entradas con fundido gris («MASCARILLA» 24,0 s; «TODO EMPIEZA» 4,05 s) → es la entrada por resorte de todos los rótulos, no un fundido; en el cuadro siguiente el texto está en tinta plena. No se cambió.
- Se re-renderizó solo lo que cambió (`--anterior … --tramos 0-3.65,11.6-13.45,20.2-23.65,30.3-33.65`): `375 de 1455 cuadros nuevos en 96 s; verificados 150 cuadros de afuera`, sin `AVISO` de cambios afuera. Después: `faststart` rehecho, `OK control: 90 cuadros con persona, 0 tapadas, 0 cortes`, `OK 14 momentos, 0 repiten`, `qa_final.py` en `OK`, hoja de 32 cuadros rehecha y vista previa de 720p (7,8 MB) rehecha.
- Un arreglo propio después de la pasada 3, al revisar el primer cuadro del feed: el resorte de «LIMPIEZA FACIAL» arrancaba en 0, así que el cuadro 1 salía sin palabra. Se puso `entra: -0.35` (como en la vuelta anterior) y se rehizo solo el tramo afectado con `--anterior … --tramos 0-0.8`: `25 de 1455 cuadros nuevos en 69 s; verificados 191 cuadros de afuera` y ningún `AVISO: fuera de los tramos cambió`, o sea que solo cambiaron los cuadros de los primeros 0,8 s. Comprobado con `hoja-gancho.png` (0,03 s; 0,20 s; 0,50 s): la palabra ya está puesta en el cuadro 1. Control y variedad se volvieron a correr sobre el candidato nuevo: `OK control: 90 cuadros con persona, 0 tapadas, 0 cortes` y `OK 14 momentos, 0 repiten`. La autoevaluación no admite una cuarta pasada («la autoevaluación tiene máximo 3 pasadas»), así que las 19 imágenes de la pasada 3 son las que valen: fuera de esos 0,8 s el candidato es idéntico (lo verificó el motor cuadro a cuadro).
- `autoeval.py --veredicto`: `LISTO pasada 3: sin fallas`.
- El re-render parcial dejó el mp4 sin `faststart` y `qa_final.py` lo marcó en rojo (`el moov va después del mdat`); se rehizo el empaquetado sin recodificar (`ffmpeg -c copy -movflags +faststart`, pasando por un archivo en la carpeta temporal) y el control quedó en `OK`.
- `revision.md` y `tomas.md` actualizados (Vuelta 5).
## B12 — entrega (2026-11-05)

- Aprobado el candidato en B11 (`aprobado B11 22:22:23`). `final\FINAL.mp4` es copia de `render\candidato.mp4` con `Copy-Item`; hash igual (True), sin recodificar. Medido: h264 1080x1920, 30/1 fps, aac, 48,5 s, 38.687.916 bytes.
- `qa_final.py` sobre el FINAL: `OK final\qa-final.json`, `ok: true`, 14 controles, 0 en rojo (incluye `faststart`, que se habia arreglado en B11 sin recodificar).
- `REPORTE.md` escrito con el resumen de `tiempos.py --resumen` y de `costo.py` copiado tal cual: 192,5 min de trabajo + 1768,2 min de espera; pedido -> aprobado 1960,7 min; 0,74 USD (deepseek-flash, 754 mensajes).
- Sin correcciones del cliente en este pedido: la unica vuelta extra fue el look nuevo pedido en U02 y se aprobo ahi.
- Nada se borro (A-020). Los intermedios de la corrida quedan en `render\`; se liberan con B14 cuando Pablo lo pida.
