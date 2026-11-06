# Ejecución — pbravo-roles-reel

Pedido de Pablo (2026-10-03): material `...\Método pBRAVO\raw.mp4`; estilo de edición y de animaciones de https://www.youtube.com/shorts/wSZOGKzo3qE; reel de 30 a 90 s sobre los roles con los que trabaja el Método pBRAVO.

## B01

- Decisión por defecto: id `pbravo-roles-reel` (ya existe `pbravo-tres-roles-reel`, de otra corrida con otro estilo: no se retoma). Dueño y marca por defecto; formato reel (lo dijo Pablo).
- Inventario 31 s (con la ficha del raw), lanzado con `fondo.ps1`.

## B02

- Transcripción copiada de `videos/pbravo-tres-roles-reel` (mismo raw, mismo tamaño). `guion-tramo.txt` copiado del mismo video (son las 13 líneas dichas del Bloque 2 del guion) y vuelto a ubicar con `ubicar.py`: 136,7-216,5 s.
- Qué parte se edita: la dijo Pablo ("los roles"): Bloque 2 del guion.

## B03

- La hoja de láminas no se armó: la única lámina del tramo es `Slides PNG/3.png` y su contenido es el de las líneas 11-13 del guion; los gráficos se dibujan con el estilo, no con la captura.

## B05

- Decisión: el reel abre en "tienes que olvidarte..." (138,1 s), sin "Para entender mi método" (sin contexto, "mi método" no dice nada en el primer segundo).
- Decisión: el tramo no trae CTA hablado y el estilo no deja voz en silencio: el CTA va escrito en el último gráfico (la dirección del sitio), sin tiempo extra.
- Decisión: sin música (Pablo no dio archivo) y sin efectos de sonido (EDITING_STYLE §9 y §10).

## B06-B09

- B06: `cortes.json` de 61,29 s (23 segmentos). 16 momentos, 14 con gráfico: alternan pantalla partida (8, con panel) y pantalla completa (6). Dos momentos con la persona a pantalla completa (escala 1,25): el arranque (0-2,6 s: todavía no se nombró nada que mostrar, A-024) y la frase de enlace antes del remate (52,8-54,2 s). El estilo pedía una sola vez y 0,6-0,8 s: manda A-024.
- B06: los gráficos van pegados uno al otro (sin los 0,3 s de separación de B06 paso 5): el estilo de edición no deja ver a la persona sola entre un estado y otro; cortes secos.
- B06: `pausa_final` 2,0 en el tramo 14 (1,15 s de cola sin voz bajo el último gráfico) para que el cierre escrito alcance a leerse (regla del último golpe).
- B06: `armar_graficos.py --revisar` marcó 3 problemas (primer golpe tarde en g09, 'Claude Code' 0,66 s antes de decirse, último golpe a 0,85 s del fin): corregidos; `OK 14 gráficos`. El estilo de gráficos no declara `pictogramas_min`: la herramienta no exige pictogramas.
- B09: la voz no llega al rango del estilo: el raw está a −29,4 LUFS y subirlo 17,5 dB con limitador la deja en −14,2 LUFS, LRA 1,9 (el estilo pide −13,5 ± 1 y 2,5-3,5 LU), pico −1,4 dBTP. Con el compresor (rama por defecto) quedaba peor: LRA 1,4 y pico +1,3 dBTP. Se usó `--lra 4.1` para saltar el compresor. Mezcla: −14,2 LUFS, −4,4 dBTP, sin efectos ni música.

## B10, B10b, B11

- B10: `persona.mp4` en 159 s (97,6 MB).
- B10b: 14 gráficos escritos a mano sobre el esqueleto. Sin animación de salida: el estilo de edición corta en seco entre estados y los gráficos van pegados (regla 13 del motor no aplicada, a propósito). `lint` 0 errores, `revisar_kit.py` OK, `check` con `"ok": true` (un hallazgo corregido: el número 1 quedaba tapado por la ficha encendida en g04), `qa_graficos.py` `OK 14 gráficos` a la primera: los fondos con degradado no dieron fallas falsas. Capa de 61,3 s en 334-417 s.
- B10b: las cajas con `width` + relleno se salían por la derecha (el proyecto no usa `box-sizing: border-box` dentro de los gráficos): se cambiaron a `left` + `right`.
- Subtítulos continuos (EDITING_STYLE §5): el ICM no tiene etapa ni herramienta para ellos. Se hicieron con `videos/pbravo-roles-reel/armar_subtitulos.py`: un proyecto HyperFrames aparte (`subtitulos/`) con la clase `k-subtitulo` del kit, 70 grupos de 1 a 3 palabras (85 apariciones: un grupo que cruza un cambio de estado se parte), con la ortografía de SCRIPT_LOCK (Claude, ChatGPT, se ha). Se pone como tercera capa al armar el candidato.
- B11: `qa_cara.py` marcó 5 tramos en la primera vuelta: subtítulos que quedaban abajo (y 1190) cuando la pantalla ya estaba partida, y el subtítulo de la costura (y 960) tocando la zona de los ojos cuando Pablo se inclina. Corregido: cada aparición va en el lugar de su estado, y la costura sube a y 932. Segunda vuelta: `OK ningun grafico tapa la cara (123 muestras)`. `qa_final.py` ok.
- B11: las tarjetas "Rol 2" y "Rol 3" quedaban vacías 0,8 y 1,9 s hasta el nombre: ahora muestran el número grande mientras tanto.
- B08: QA narrativo 14/14 líneas ubicadas en orden; tres con similitud 0,84-0,89 por variantes de la transcripción ("Cloud Code", "sea definido").
- Sin resolver: en pantalla partida el subtítulo pisa unos 20 px del borde de abajo de dos gráficos (g09, g13).

## B14 — limpieza (2026-10-05)

- Pablo pidió limpiar los videos entregados (A-035). `limpiar_video.py --aplicar`: 64 archivos, 625,2 MB; el video quedó en 63 MB y `final/FINAL.mp4` igual. Lo borrado y la etapa que lo vuelve a generar: `limpieza.json`.
