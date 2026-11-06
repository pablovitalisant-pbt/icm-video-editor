# ejecución — amalia-luna-barra-reel

## B01 — ingesta (2026-10-28)

- id `amalia-luna-barra-reel`: proyecto `amalia-luna`, tema corto `barra` (guion "4 ejercicios de barra"), formato `reel`.
- Pedido completo en la primera instrucción: carpeta del material, estilo de edición `amalia-ballet`, estilo de gráficos `amalia-ballet`, sin marca, sin logo, 0 b-roll IA, sin b-roll propio, sin voz (`narracion: texto`, A-052), pista `Brass_and_Bounce.mp3`.
- Sin video principal (A-052): 4 clips, todos verticales (576 × 1024). `rough-cut-amalia-v1.mp4` no es material: es otra edición del mismo contenido.
- Sin sincronización (C-5): los 4 videos son tomas de ejercicios distintos, no varias cámaras del mismo contenido; el mp3 es la música nombrada por Pablo.
- Los clips traen audio AAC de ambiente, no voz; el audio del video es la música.
- Avisos: los 4 clips son VFR; WA0001, WA0002 y WA0004 con rotación 270 en metadata (dimensiones ya corregidas en la ficha).

## B10b — gráficos (2026-10-28)

- `graficos/paquetes.json`: 7 momentos (g01–g07), 18 golpes de texto, duración 54,5 s, fps 30, sin ventanas de b-roll.
- Un solo programa `graficos/index.html` (`window.seek(t)`): `fondo(t)` + `persona(t)` recortada, textos medidos con `texto.mjs`, y los 18 textos también en `graficos/textos.json`.
- Decisión: toda la caligráfica va en rosa neón `C.neon` con resplandor; el rosa bebé queda para la portada y el paso de pantalla, porque sobre la pared clara no se lee (`guia.md` §2).
- Decisión: el tercer bloque (25,4) entra con un **paso de pantalla** en rosa bebé, el recurso que `guia.md` §7 nombra junto con la portada. Se puso porque `variedad.py` marcaba g04 `REPITE` contra g03 (dos partes de la misma toma de arabesque: iou 0,90, diferencia 5,7). Con el paso: diferencia 27,2 y `variedad.py` en 0.
- Problema resuelto: en los bloques numerados la primera letra blanca caía sobre el papel blanco del recorte y desaparecía; «arabesque», «plié en» y «relevés» pasaron de x 250 a x 305.
- Problema resuelto: las tiras de 12 cuadros con `-ss` antes de `-i` salían corridas hasta 0,5 s hacia atrás (la búsqueda cae al cuadro clave anterior); se rehicieron con `-ss` después de `-i`.
- Control de la persona: `OK control: 110 cuadros con persona, 0 tapadas, 0 cortes`. Variedad: `OK 7 momentos, 0 repiten`.
- Candidato: `render/candidato.mp4`, 1635 cuadros (54,5 s), sin `AVISO:`.
- Revisado: hojas 1 a 7 y las 18 tiras; las notas y las cuatro vueltas están en `graficos/revision.md`.
- Nota: este archivo solo tenía la sección de B01 al empezar esta etapa; las decisiones de B02–B10 no quedaron anotadas acá (sus salidas están en `ingesta/`, `analisis/`, `plan/`, `montaje/` y `render/`).

## B10c — crítica del candidato (2026-10-28)

- Pasada 1 (`graficos/autoeval/p1/`): 7 bordes y 5 muestras mirados; ninguna falla de gráfico a ojo propio. Una falla medida: `pico verdadero -0.6 dBTP, sobre -1.0`.
- El crítico aparte marcó cinco problemas de legibilidad (están en `p1/critico.json`): «equilibrio en» detrás de la tarjeta del «1», el nombre de cada ejercicio y la caligráfica en blanco/neón muy claros sobre la pared, la línea que tacha mal colocada y «sin gimnasio» roto al entrar.
- **Pico resuelto.** La mezcla de B09 quedaba en −1,0 dBTP, justo en el techo de `audio.voz.tp_max`, sin aire: el AAC del render de la persona (318 kbps) la subía a −0,9 y el del candidato (131 kbps) a −0,6, y `qa_final.py` la marcaba en rojo. `mezclar.py` no tiene opción de pico y volver a correrlo da lo mismo, así que se aplicó un limitador de pico verdadero a `montaje/mezcla.wav` (`ffmpeg -af alimiter=limit=-2.0dB:attack=5:release=50:level=disabled`, 24 bits 48 kHz): queda en −14,3 LUFS (igual que antes, dentro de `audio.voz.lufs` ±0,5) y −1,8 dBTP. `mezcla.wav.json` sigue diciendo −1,0 porque es la medición de `mezclar.py`, antes del limitador. Se rehízo B10 (`persona.mp4`, 133 s) y el candidato.
- **Gráficos arreglados** (`index.html`): sombra de ciruela de 0,45 a 0,62 y de 18 a 26 px en toda la tipografía; el resplandor del neón pasa a ser el defecto de toda caligráfica (regla 2 de `guia.md`: el neón siempre con su resplandor); «equilibrio en» de (615, 545) a (560, 610) y de 62 a 74 px para salir de la tarjeta del «1»; «inclinado» y «segunda» de x 250 a 295 para salir de las tarjetas «2» y «3»; «arabesque» 88, «plié en» 80, «relevés» 96, «desde la espalda» 74 con la línea a y 378 de 272 a 800, «las pantorrillas» 78, «Sígueme» 84 y «para más» 132; los recortes de diario entran con menos desfase (0,03 s por letra) y menos caída (40 px) para que «sin gimnasio» cierre antes del segundo.
- **Fidelidad (`fidelidad/fidelidad.json`): `FUERA 4`.** `ritmo.eventos_por_min` 5,505 contra la banda 10,992–21,837 (BAJO) y `ritmo.mediana_entre_eventos_s` 7,700 contra 2,337–4,097 (SOBRE): el material son cuatro tomas largas de ejercicios distintos, el estilo prohíbe jump cuts y zooms sobre la persona, y Pablo pidió 0 b-roll, así que el ritmo no se puede subir sin romper una regla del estilo o el pedido. No se intenta y va a «Decidí yo» de B11. Las dos líneas `habla.*` no aplican: el video es sin voz (A-052). La sonoridad queda dentro (−14,3 LUFS).
- **Pasada 2:** miradas las 12 imágenes de `autoeval/p2/` (7 bordes y 5 muestras): cada gráfico se lee a tamaño de teléfono, ninguno tapa la cara y las composiciones cambian de bloque; las cinco quejas del crítico quedaron resueltas. `autoeval.py videos\amalia-luna-barra-reel --veredicto` → `LISTO pasada 2: sin fallas`. La fidelidad sigue en `FUERA 4` (ritmo y `habla.*`), lo ya explicado arriba.
- Nota: `autoeval.py --pasada 2` reportó "heredados: 0 de 12 (miran: 12)".

## B11 — revisión (2026-10-28)

- `qa_final.py` sobre el candidato: 1 control en rojo, `faststart` (el motor no lo escribe). Se rehízo `render/candidato.mp4` copiando los streams sin recodificar y `-movflags +faststart` (`ffmpeg -c copy`, archivo temporal en `%TEMP%` y `Copy-Item -Force`): mismos paquetes de audio y video, la sonoridad y el pico no cambian. `qa_final.py` después: `OK`, `ok: true`.
- Hoja de 32 cuadros (`render/hoja.png`): todos los gráficos se leen, ninguno tapa la cara, la CTA y el cierre están completos.


## Vuelta 2 — cambios pedidos en B11 (2026-10-28)

Pablo pidió tres cosas sobre el candidato: (1) subir el contraste de las letras rosadas y agrandar todas las letras; (2) rehacer los elementos gráficos (flechas, líneas, pelota) porque parecían de alguien que no maneja la herramienta; (3) que el gancho empiece con «Cómo tener…». Aprobó después el cambio de estilo de gráficos (U02) y la estructura de B05 con una corrección: quitar «sin gimnasio» del gancho.

- **U02 (estilo de gráficos `amalia-ballet`).** `guia.md` §3: mínimo de letra 90 px, serif 96–130, caligráfica 170–240, cajas de Inter 76–96, recortes 280–340; si el texto no entra, más renglones, nunca achicar. §2: el rosa sobre pared clara es el magenta #C83070 con el halo neón. §8: flechas, líneas y el balancín son trazo de pincel; la pelota lleva degradé de dos rosas y luz blanca. La muestra del estilo y sus `CAMBIOS.md`/`ajustes.md` quedaron del lado del estilo, no de este video.
- **B05 vuelta 2.** Gancho «Cómo tener piernas fuertes y mejor postura.» sin «sin gimnasio»; el resto del guion aprobado no cambia.
- **B06 vuelta 2.** `visual-moments.json`, momento 1: nuevo `texto_hablado` y golpes anclados a «Cómo» (0,0), «Solo» (2,5) y «respaldo» (4,0, recalculado a 2,433 / 3,933 por `momentos_graficos.py`). Los otros seis momentos no cambian. `--revisar` → `OK 7 gráficos`.
- **B07 vuelta 2.** `armar_plan.py` de nuevo: `plan/` con el gancho nuevo. `EDIT_PLAN.md` sigue con 0 cambios de imagen y 0 efectos (el estilo no lleva zoom ni jump cut).
- **B08, B09 y B10 no se rehicieron.** La comprobación fue que el gancho nuevo solo cambia el texto y los tiempos de los golpes del primer bloque: los cortes (13:50), `corte-voz.mp4`, `mezcla.wav` y `persona.mp4` no dependen del texto en pantalla, la duración sigue en 54,5 s y la pista es la misma. `recorte/` tampoco se rehízo porque `persona.mp4` no cambió.
- **B10b vuelta 2.** `paquetes.json` regenerado (`momentos_graficos.py`) con los golpes nuevos; `index.html` reescrito con el look de la guía ajustada; `textos.json` con los 18 textos; `tomas.md` al día con las composiciones nuevas. Los detalles de cada arreglo y las dos pasadas de cuadros están en `graficos/revision.md` (Vuelta 5).
  - Decisión: la paleta fuerte de las cajas pasó de neón a magenta, porque el neón sobre papel blanco no se lee; es la misma regla de §2 aplicada al papel.
  - Decisión: `cajas` acepta `filas` y `derecha` para apilar renglones alineados a la derecha; se usó en g02 golpe 2 y golpe 3, que son los dos huecos que deja la pose con las letras nuevas.
  - Decisión: el fundido final del estilo no se aplica (`animacion.fundido_final.s` 0,4 quedó copiado en `plan/plan.json`, pero `EDITING_STYLE.md` §8 dice que no hay fundidos a negro y §7 permite salir con el corte). El candidato sale sin `--fundido`, igual que en la vuelta 1.
  - Control de la persona: `OK control: 110 cuadros con persona, 0 tapadas, 0 cortes`. Variedad: `OK 7 momentos, 0 repiten`. Candidato nuevo: 1.635 cuadros en 201,8 s, sin `AVISO:`.
- **B10c vuelta 2, pasada 1.** `autoeval.py --pasada 1`: 7 bordes y 5 muestras, 0 fallas medidas; miradas las 12 imágenes, todas `ok` (se reseteó la planilla de la pasada anterior para no heredar oks de un candidato distinto). `fidelidad.py` sin `--estilo` (sin voz): `FUERA 4` — `ritmo.eventos_por_min` y `ritmo.mediana_entre_eventos_s` (mismo motivo que en la vuelta 1: cuatro tomas largas, el estilo prohíbe jump cut y zoom, 0 b-roll) y las dos líneas `habla.*`, que no aplican sin voz (A-052). Va a «Decidí yo» de B11.
- **Material:** en las tomas de g06 (37–46 s) se ve un objeto marrón desenfocado en la esquina superior izquierda, del propio raw (alguien tapa el lente). El estilo no reencuadra ni hace zoom sobre la persona, así que no se corrige; se anota para B11.
- **Pendiente de B12:** el motor no escribe `faststart`; el candidato nuevo hay que volver a copiarlo con `-c copy -movflags +faststart` antes de `qa_final.py`, como en la vuelta 1.

### B10c vuelta 2, pasada 1 → arreglos (2026-10-28)

- El crítico aparte (`p1/critico.json`, `"quien": "aparte"`) marcó cuatro problemas. Arreglados tres en `index.html` (todos de gráficos, sin tocar cortes, audio ni persona):
  - 14,6 s: las cuatro fichas de «sin que suban los hombros» iban a 80 px y la corrección pesaba menos que el titular → 92 px (el máximo de Inter en `guia.md` §3); siguen en la columna derecha y no tocan su cuerpo.
  - 39,9 s: la pelota dibujada, arriba a la derecha, competía con el bloque «4 relevés» → bajó al piso oscuro de la izquierda, junto a sus tobillos (300, 1600), conservando los 300 px de §8.
  - 46,8 s: en el corte de 46,4 «Sígueme» entraba apenas visible → el cierre arranca a 46,05, antes del corte, así que en el corte la frase ya se lee entera; la caligráfica y los stickers conservan su ritmo.
- **No se intenta el cierre (54,1–54,5 s).** En el último cuadro la persona está doblada con la cara tapada y el audio ya plano. Arreglarlo pide cortar cerca de 53,4 s, es decir mover el final del cierre que Pablo aprobó en B05 (54,5 s) y rehacer B08, B09 y B10; se anota y va a «Decidí yo» de B11, como el otro caso de la etapa (2026-10-07).
- `tomas.md` y `graficos/revision.md` (Vuelta 6) al día. Re-render solo de los tramos de g02, g06 y g07 con `--anterior`.

## B11 — vuelta 2 y B12 (2026-10-28)

- **B10c pasada 2:** `LISTO pasada 2: sin fallas` (7 bordes y 5 muestras; heredados 8 de 12). La fidelidad siguió en `FUERA 4` (mismo motivo).
- **B11 vuelta 2:** `qa_final.py` marcó solo `faststart`; se copió el candidato con `-c copy -movflags +faststart` (mismos streams) y quedó `OK`. Hoja de 32 cuadros mirada: los gráficos se leen, ninguno tapa la cara, el cierre está completo. Pablo aprobó.
- **B12:** `final/FINAL.mp4` (mismo hash que el candidato aprobado, 28,3 MB, 54,5 s, 1080 × 1920 a 30 fps, H.264 + AAC), `qa_final.py` sobre el final: `OK`. `tiempos.json` y `costo.json`: 125,9 min de trabajo, 108,9 de espera, 233,9 min de pedido a aprobado; 0,74 USD (deepseek-flash, precio de API). `final/REPORTE.md` escrito.
- **Es la versión 1 para la revisión de la clienta (Amalia).** Puede pedir correcciones, hasta dos tandas; cada tanda reabre B11 sobre este mismo video. No se corre B14 ni se limpia nada.
