# ejecucion — jeison-quintana-corte-reel

## B01
- Pedido: reel para Jeison Quintana con el material nuevo (3 videos de WhatsApp). Estilo de edición y de gráficos: maccim-pr (el mismo de la vez pasada para Jeison). Sin marca, sin logo, 0 b-roll IA.
- Pablo pidió en un audio: el reel cuenta un solo corte (precisión, detalles, ritual de toalla caliente, ritual de barba, asesoramiento), no "cómo llegó y cómo se fue" con dos clientes. Después aclaró que "es solo una idea" (no es obligatorio).
- Entrega: pidió FINAL en HD por WhatsApp (lo envía Pablo).
- Video principal: `WhatsApp Video 2026-11-04 at 1.20.51 PM.mp4` (19 min 8 s), el más largo con audio. Los otros dos (11 min 50 s y 12,8 s) no son cámaras simultáneas: quedan como material de apoyo.
- b-roll propio: no se dijo, por defecto `todos`; el material no trae clips de b-roll.
- Transcripción (WhisperX small, 212 s): 44 segmentos, 271 palabras, todas con tiempo, pero el texto es ruido y alucinaciones ("canal de subtítulos…", "el rey querado…"). Probado con `medium` y con las voces separadas por Demucs en 4 tramos: sale conversación suelta del local y frases repetidas, ninguna narración. El audio del material es ambiente del local (voz ~5 dB bajo la música): no hay habla usable de nadie del material.
- Por eso `narracion: texto` (A-052): el texto en pantalla narra y la música es el audio. No hay video principal: los 3 clips quedan como `clips`. Ninguno es apaisado.
- Los videos no son cámaras simultáneas: son tomas de la misma sesión desde ángulos distintos, grabadas una tras otra (no hay que sincronizar).
- Parada B01: falta la pista de música. El estilo pide urbano, beat marcado, hip-hop/trap ~120 bpm.

## B06
- `adelanto: 0`: sin voz no hay palabra hablada a la que adelantarse; con −0,1 los golpes anclados al inicio de cada bloque caían fuera de su momento (`momentos_graficos.py`).
- Los bloques van seguidos en el tiempo. Para que entre un gráfico y el siguiente queden más de 0,3 s, el `hasta` de cada momento es el inicio del siguiente menos 0,4 s (el gráfico dura lo que su momento; la herramienta no toma `hasta` propio del gráfico).
- `funcion_grafico` en los 9: "refuerzo de guion". Sin voz el texto en pantalla es la narración (A-052), así que cada bloque lleva su frase completa; los 9 son forma `frase` (DECIDIR §3, último recurso, pero aquí la oración es la idea y no hay otra cosa que dibujar). El estilo no lleva paneles, y el catálogo de íconos no tiene toalla ni navaja: no se usan pictogramas (un ícono equivocado se lee peor que ninguno).
- Cortes de encuadre: 31 cambios, el mayor a 2,47 s (regla del reel: uno cada 0,9–2,5 s). Escalas 1,10 ↔ 1,28 con `origen_y: 1` (los ojos quedan en ~36 % del alto, dentro de 29–40 %). Hasta 1,30 por el material: los clips son de 360 × 640, más zoom se ve blando.
- `luz` en 44,0 (la revelación, EDITING_STYLE §8) y efecto `magia` en la misma palabra. `fundido: false` (el cierre a negro lo pone el motor en B10b).
- `momentos_graficos.py --revisar`: OK 9 gráficos. `armar_graficos.py --revisar`: OK 9 gráficos. `broll.py --revisar`: OK 0 IA, 0 propio (el material no trae clips de b-roll: los tres clips son el material principal).
- Cambio de dos planos después de mirar la hoja de QA de `corte.mp4` (`qa-narrativo/planos.png`): el bloque 3 mostraba la espalda roja del barbero (clip 1, 220–226 s: el cuerpo tapa el cuadro) y el bloque 7 no se veía el consejo (clip 1, 915–922 s). Se cambiaron en `script-lock.json` a clip 2, 28–34 s (el barbero recorta la barba, se ven las dos caras) y clip 1, 936–943 s (el barbero habla con el cliente y otro hombre). Se regeneraron `cortes.json` y `visual-moments.json`, se validó otra vez (`OK 9` en las tres herramientas) y se rehizo `corte.mp4` y la hoja: los 9 bloques ahora coinciden con su texto.

## B07
- `plan/EDIT_PLAN.md`: 9 filas, 56,00 s, 31 cambios de imagen (1,81 s por cambio), 1 efecto (`magia` en 00:44,00, la revelación).

## B10
- `persona.mp4`: 66,8 MB, 220 s de render, 1080 × 1920, con el encuadre (escala 1,10–1,30, `origen_y 1`) y sin gráficos ni fundido.
- Color: se corrigió el material antes de armar `corte.mp4` (los clips son de WhatsApp, apagados y verdosos). `montaje/color-filtro.json`: `eq=brightness=0.1194:contrast=1.0679:saturation=0.8123` + `colorchannelmixer` para sacar el verde. Se guardó `corte-sin-color.mp4` al lado.
- `mezcla.wav`: −14,1 LUFS, LRA 2,8, −1,5 dBTP, `modo: sin_voz`.
- `qa-narrativo/planos.png`: los 9 bloques con su texto, todos coinciden.

## B10b
- `momentos_graficos.py`: OK 9 gráficos. `recorte.py` en segundo plano (log `render/recorte.log`).
- Sin subtítulos aunque el estilo los lleve: `narracion: texto` (A-052). Tampoco se corre `textos_graficos.py`.
- Nota de la guía: en B06 el gráfico 3 decía «detalles» en crema y el programa lo escribe blanco. La guía (punto 4) da el crema a los rótulos Anton y el blanco a las frases en Inter; la frase no cambia de sentido por el color y una sola palabra en otro color dentro de una frase medida suma código sin mejorar la lectura.
- Los rótulos Anton van en mayúsculas (guía, punto 4); el texto de `textos.json` es el que se ve en pantalla, en mayúsculas.
- Sin entradas animadas: la guía (punto 8) dice que los textos aparecen y desaparecen secos con el corte de plano; el `pop` de 0,12 s es solo para las marcas ✓/✗, que este video no usa.

## B10b — el programa y el candidato
- Primera versión: textos arriba y abajo, la banda de abajo sobre la capa. `--control` marcó 36 cuadros tapados (hasta 47,7 % en la toalla). Se midió el alfa del recorte (`recorte/alfa.mp4` a 1 cuadro/s, en `%TEMP%`, bandas de 120 px y tercios): la banda de arriba (y 270–600) está a 0–4 % de persona. Todo el texto pasó arriba; en g02 y g06, donde el barbero ocupa la izquierda, a la columna derecha (cx 780, ancho 560).
- `variedad.py` marcó g02 igual a g01: los dos textos de g02 pasaron a la columna derecha y el plano de g02 se acerca a 1,22 en la página (el acercamiento queda como composición; lo que pasó el control fue la columna).
- `control-persona.json`: OK 113 cuadros con persona, 0 tapadas, 0 cortes. `variedad.json`: OK 9 momentos, 0 repiten.
- Candidato: 56,00 s, 1680 cuadros en 312 s (182 ms por cuadro), sin `AVISO:`. Tiras de 12 cuadros en los 9 golpes (`graficos/tira-<t>.png`), todas bien. En 44,0 s el destello del `magia` lava el cuadro ~0,1 s y el rótulo se lee igual antes y después.
- `revision.md`: tres vueltas, ninguna nota bajo 7.

## B10c — autoevaluación
- Pasada 1: 9 bordes, 5 muestras, 0 fallas medidas; miré todas las imágenes (sin fallas).
- `fidelidad.py` (sin `--estilo`: A-052 no lleva subtítulos): `FUERA 4`.
  - `habla.palabras_por_s`, `habla.tiempo_hablando_pct` (317 %, sin sentido: mide la voz cantada) y `habla.pausa_p90_s`: **no aplica sin voz** (A-052).
  - `efectos.por_min` 1,07 sobre el tope 1,0 de las referencias: es el `magia`/`luz` de las 44,0 s, que pide `EDITING_STYLE.md` §8 (la revelación). Manda el estilo; queda en "Decidí yo" de B11.
- Al ver las imágenes: el destello de 44,0 s lava el cuadro un cuadro entero (33 ms) y el rótulo se lee igual antes y después; el arranque tiene 0,4 s de imagen fuera de foco (la cámara del material enfocando) y 0,8 s de música entrando (la pista usada desde el segundo 18). Ninguno de los dos es falla de las de `CRITICA.md`; se anotan para B11.

## B10c — pasada 1: el veredicto y los arreglos
- `autoeval.py --veredicto`: `ARREGLAR pasada 1: 5 fallas` (las 5 del crítico aparte, `graficos/autoeval/p1/critico.json`).
- **1. Sonido 0–0,78 s** (el gancho en pantalla arrancaba en silencio): la pista desde el segundo 18 entraba en un tramo bajo de la música y el fundido de entrada de 0,5 s del estilo lo dejaba casi mudo. `video.md` → `musica_desde: 18.2` y `mezcla.wav` rehecha con `--musica-desde 18.2`: el tramo bajo queda debajo del fundido y el golpe de la pista cae en 0,50 s, justo en el primer corte. Medido: 0,00 s −41 dB, 0,40 s −27 dB, 0,50 s −10 dB, 1,00 s −16 dB; no hay silencio.
- **2. Destello de 44,0 s**: `visual-moments.json` solo lleva `luz.en`; la duración es `animacion.transicion_luz.s` del estilo (0,2 s) y su §8 pide la revelación. No hay ajuste por video y el estilo no se toca desde aquí (A-040): queda en "Decidí yo" de B11.
- **3. Cierre con el cliente agachado de espaldas**: el clip 2 636–642 (se saca la capa y termina de frente) pasó a ser el **bloque 8** (el resultado).
- **4. «TOALLA CALIENTE.» sobre el barbero sin toalla**: el bloque 4, clip 1 de 560–567 a **566–573**: la toalla ya está desplegada en el primer cuadro y baja a la cara.
- **5. «EL RESULTADO.» sobre el barbero cortando**: el bloque 8 (clip 2 300–306) pasó al clip 2 **636–642** y el cierre pasó al clip 2 **370–376** (el cliente de frente con el corte terminado y el barbero detrás). Así el resultado cae en el plano donde le sacan la capa y el corte se ve entero.
- La primera versión de ese cambio dejó el bloque 8 en 370–376 y el cierre en 636–642: `variedad.py` marcó `REPITE g08 se ve como g07` (iou 0,84; los dos son planos medios del cliente de frente desde cámaras distintas, y acercar el plano en la página no baja el iou porque la caja de la persona ya ocupa el cuadro). Se cambiaron de lugar los dos bloques: el resultado va en el plano abierto (636–642) y el cierre en el medio (370–376), que es distinto del consejo (V1 936–943) y del resultado. El acercamiento de la página en g08 se quitó.
- Rehecho: `cortes_texto.py` (9 bloques, 13 golpes, 56,0 s), `montar.py`, el color, `corte-voz.mp4`, `mezclar.py` (−14,2 LUFS, LRA 2,8, −1,5 dBTP), hoja de planos del corte nuevo (los 9 bloques coinciden con su texto) y `tomas.md` en los golpes 4, 8 y 9.
- Después: `persona.mp4` y el candidato otra vez, recorte otra vez, controles y pasada 2.
- **Falla del primer render de la vuelta**: `persona.mp4` salió con el corte viejo. B10 paso 1 copia `corte-voz.mp4` y `mezcla.wav` a `render\publico` y esa copia no se había rehecho: las tiras mostraron que en 18 s no había toalla. Se repitió el paso 1 de B10 (`Copy-Item` de los dos al `publico`) y se volvió a renderizar (166 s). Verificado en `persona.mp4` nuevo: 18 s con la toalla en el cuadro, 44–50 s el cliente de frente con el corte hecho y el barbero al borde, 50–56 s termina de frente sin la capa. **En cada vuelta se rehace el paso 1 de B10 antes de renderizar.**
- El primer candidato de esta vuelta rindió 466 s (273 ms por cuadro, `AVISO:` de más de 200) con el mismo `index.html` que la vuelta anterior rindió a 182 ms, y ese recorte tardó 916 s donde el anterior tardaba unos 450: no cambió nada de `seek`. El cuadro no cambia por la velocidad; se dejó terminar y se anota. Si se repite en la próxima vuelta, se mira qué proceso está comiendo la máquina.

## B10c — pasada 2
- `autoeval.py --pasada 2`: 9 bordes, 5 muestras, 0 fallas medidas (56,0 s, −14,3 LUFS, −1,6 dBTP, los 9 tramos entre −14,2 y −16,0 RMS). `heredados: 0 de 14`: el candidato cambió entero, así que miré las 14 imágenes. Todas `ok: true`; los cinco arreglos de la pasada 1 se ven bien:
  - 18,0 s: la toalla está desplegada en el cuadro desde el primer cuadro del bloque y baja a la cara.
  - 44,0 s: el destello lava el cuadro ~0,2 s (el estilo) y debajo está el cliente de frente, con la capa quitándose y el corte a la vista.
  - 50,0 s: el cierre es el cliente de frente con el corte terminado y el barbero detrás.
  - 0,5 s: el golpe de la pista cae en el primer corte; no hay silencio (0,00 s −41 dB, 0,50 s −10 dB).
- `fidelidad.py` (sin `--estilo`, A-052): `FUERA 4`, las mismas de la pasada 1 y ninguna nueva. `habla.palabras_por_s`, `habla.tiempo_hablando_pct` y `habla.pausa_p90_s`: **no aplica sin voz** (A-052; miden la voz cantada de la pista). `efectos.por_min` 1,07 sobre el tope 1,0: es la revelación que pide `EDITING_STYLE.md` §8; manda el estilo y va a "Decidí yo" de B11.
- `autoeval.py --veredicto`: `LISTO pasada 2: sin fallas`.

## B11 — cambios pedidos por Pablo
- Pedido: (1) hay textos que tapan la cara; (2) el copy de pantalla es aburrido («el ritual de la barba», «la toalla»): describir con palabras atractivas lo que se ve, que den ganas de cortarse el pelo y la barba.
- **Cara tapada**: era **g03**. En 12,0–17,6 s el barbero se ladea a la derecha y su cabeza llega a y 200–390; la frase «Los detalles / hacen el corte.» iba centrada en la banda (y 288) y le cruzaba el pelo y la frente. El resto (g01, g02, g04–g09) estaba limpio. Ahora g03 va en la **columna izquierda** (cx 300, ancho 520, Inter 800 96, dos renglones), donde el plano deja libre. Se anotó la razón en `graficos/index.html` y en `graficos/tomas.md`.
- **Copy**: se reescribieron los 13 golpes por el deseo, no por el nombre del paso. Se consultó (web, 2026-11-05) qué copy usan las barberías y las agencias para reels de corte y barba (Reelry, SocialCTL, Viterno, Booksy, Turbiner, barberiaclub): nombrar el resultado y no la técnica, vocabulario de barbería («a medida», «perfilada», «navaja»), números concretos y el antes/después como promesa. Quedó: «Tu mejor versión.» / «Empieza en el sillón.» · «A medida.» / «Cada línea, en su lugar.» · «El detalle se nota.» · «Calor que relaja.» · «Cinco minutos sin apuro.» · «Barba perfilada.» / «Navaja, pulso y temple.» · «Te asesoramos.» / «Lo que te queda a ti.» · «El cambio.» · «Ahora mírate.». Se mantienen la estructura de 9 bloques y 13 golpes y los tiempos de lectura (`cps` ≤ 17).
- Archivos rehechos: `script-lock.json` (los 13 textos), `montaje/cortes.json` (`cortes_texto.py`: OK 9 bloques, 13 golpes, 56,0 s; **los segmentos salieron idénticos** a los anteriores — el corte, el color, `persona.mp4`, el recorte y `mezcla.wav` no cambiaron), `graficos/index.html` (LINEAS nuevas y g03 en columna izquierda), `graficos/tomas.md` y `SCRIPT_LOCK.md` (versión 2).
- `visual-moments.json`: las anclas de los golpes apuntaban a las palabras viejas y `momentos_graficos.py` fallaba con 15 errores (8 «no se encontró la palabra» y 7 golpes fuera de ventana). Se actualizaron las anclas a las primeras palabras nuevas (Tu, A, El, Calor, Cinco, Barba/Navaja, Te/Lo, El, Ahora) y `--revisar`: `OK 9 gráficos`.

- **Segunda pasada (misma parada)**: la hoja a escala real mostró dos choques más con caras: g01 partía «Empieza aquí.» en dos renglones sobre el pelo del cliente (quedó en un renglón, y 450), y g07 cruzaba con el extremo derecho la cara de un hombre de pie en 40,3–41,0 s (ancho 918 → 780 en ambas líneas). g04 («CALOR QUE RELAJA.») se miró y se dejó: el texto cae por encima de la cabeza del barbero.
- **Variedad**: `variedad.py` salió en código 1 con `MONOTONO: media-centro en 5 de 9 momentos (g03, g05, g06, g08, g09)` (A-048 exige código 0). Se probaron acercamientos y desplazamientos de página en g05, g08 y g09 (`z` hasta 1,35, `pan` hasta 250): no mueven un momento de banda porque la mediana mezcla cuadros de todo el momento, y dos pruebas ponían el texto sobre la toalla o cortaban el borde (`CORTE`). Se resolvió por el material: el bloque 8 pasó del plano medio (636–642 s) al plano abierto del cliente ya sin la capa (clip 2, **644–650 s**); con ese cuadro `variedad.py` sale `OK 9 momentos, 0 repiten`.
- Rehecho con el bloque 8 nuevo: `montar.py` (56,0 s, `FIN 0 62 s`), `color.py` (56,000 s), `corte.mp4` → `corte-voz.mp4` → `render\publico\`, `persona.mp4` (1680 cuadros, `FIN 0 156 s`), `recorte` (1680 cuadros, 527,6 s). `mezcla.wav` no se volvió a mezclar: los segmentos y la música no cambiaron (el audio no depende del cuadro elegido).
- `control-persona.json`: OK 113 cuadros con persona, 0 tapadas, 0 cortes.
- `qa_final.py` (B11): 1 control en rojo, `faststart` («el moov va después del mdat»): el render del motor no escribe `-movflags +faststart`. Se rehizo el contenedor sin recodificar (`ffmpeg -i candidato.mp4 -c copy -movflags +faststart`) y quedó `OK`.
- B10c pasada 3: `autoeval.py` 9 bordes y 5 muestras, los 14 mirados uno por uno, todos `ok`; `--veredicto`: `LISTO pasada 3: sin fallas`. `fidelidad.py` (sin `--estilo`, A-052): `FUERA 4`, las mismas de las pasadas anteriores (las tres de `habla`, que no aplican sin voz, y `efectos.por_min` 1,07 por la revelación de §8).
- B11: hoja de 32 cuadros en `render\hoja.png` (0,3 a 55,6 s, en los golpes y en medio de cada gráfico) y vista previa de 720p en `render\vista-previa.mp4` (12,2 MB) porque el candidato pesa 62,9 MB.

## B12 — entrega
- `final\FINAL.mp4` copiado del candidato aprobado; mismo hash. `final\qa-final.json`: `OK`, `ok: true`.
- `montaje\qa-narrativo\planos.png` regenerado con el bloque 8 nuevo (un cuadro en el medio de cada segmento, numerados 1 a 9): cada bloque enseña lo que dice su plano.
- `ejecucion.md`, `tiempos.json` y `costo.json` actualizados; el resumen va en `final\REPORTE.md` (0,56 USD, 1953,8 min pedido → aprobado, de los cuales 1728,8 son espera de la aprobación de B11).
- **Entrega**: `FINAL.mp4` lo envía Pablo en HD por WhatsApp al cliente (pedido del inicio). No hay CTA con marca; el cierre es «Ahora mírate.».
