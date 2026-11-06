# Ejecución — pbravo-medicina-reel

Pedido de Pablo (2026-10-08): "inicia el ICM. Necesitamos un reel de 60 segundos." Material: `C:\Users\pablo\Downloads\MI VIDA COMO ESTUDIANTE DE MEDICINA - Dr. Andrés te explica medicina (1080p, h264).mp4` (un solo archivo, sin guion ni material de apoyo). Estilos: edición `reels-modernos-2026`, gráficos `collage-mixto` (los nombró Pablo al responder la parada de inicio).

## B01

- Decisión por defecto: id `pbravo-medicina-reel` (el tema corto sale del material). Dueño y marca por defecto (`pbravo` / Servicios Digitales PBT: el pedido no dijo marca). Formato `reel` (lo dijo Pablo). Idioma `es`.
- Decisión: el material es un solo archivo suelto en `Downloads`, y `inventario.py` pide una carpeta. Se le hizo una carpeta `videos/pbravo-medicina-reel/material/` con un enlace duro a `raw.mp4` (mismos bytes, sin copiar 122 MB; el original no se toca). Es la carpeta del material que anota `video.md`.
- Inventario y ficha: sin avisos de la herramienta. A mano quedan dos cosas: el material es apaisado (el reel pide vertical: reencuadrar en B03) y el audio viene muy fuerte (pico +0,4 dBTP: bajar, no subir, en B09).

## B02

- Transcripción: WhisperX `small`, `es`, CPU, 574 s en 192 s. La salida (`raw.json`) se renombró a `transcripcion/raw-transcript.json`. 28 segmentos, 1209 palabras, ninguna sin tiempo.
- Decisión (el pedido no dice qué parte se edita; B02 paso 4): tramo **292,4 s → 544,7 s** (252,3 s, 140,8 s de habla, 565 palabras). Por qué: la idea que se entiende sola y más rinde en un reel (elegir el hospital de cada ciclo clínico → en los de primer nivel te dejan hacer más procedimientos → eso da confianza → anécdota de urgencias pediatría → cierre sobre la vida del estudiante). Va en el "Decidí yo" de la parada de B05.
- Segmentos del tramo: `transcripcion/raw-segmentos-tramo.json` (el completo del raw queda en `raw-segmentos.json`). 102 pausas (80,1 s), 11 repeticiones, 3 falsos arranques.

## B03

- `rostro.py` en el tramo: cara en las 505 muestras cada 0,5 s, ojos en y 315,9 px (x 866,2) del cuadro 1920 × 1080, cara 403,8 px de alto, movimiento bajo (37,5 px en x, 16,2 px en y).
- `eventos.py`: 1 solo evento en 252 s (un corte en 422,6 s), 0 tramos quietos.
- La hoja del tramo (`analisis/hoja-tramo.png`) muestra un solo plano, cámara fija, fondo verde de croma, de pecho a cabeza, bata blanca con estetoscopio. Un solo corte en todo el tramo.
- `unidades.py`: 47 oraciones en 252,3 s (199,9 s de habla).
- `encuadres.py`: 48 tomas, 2 planos, todas `modo: una` `persona: p1`, ojos en el lienzo vertical entre 542,2 y 613,3 px (el perfil pide 560-760: quedan un poco altos, nada que corregir en la propuesta). 1 toma se sale de la ventana quieta (la 24, 413,4-422,6 s) por el movimiento de la persona antes del corte de 422,6 s; no se cambia ningún `modo` ni `persona` (hay una sola persona en cuadro). 100 s medidos.
- El material es un croma verde: el fondo plano es donde van los gráficos del estilo `collage-mixto`.

## B04

- `content-map.json`: las 47 oraciones del tramo agrupadas en 10 ideas (I1 "en el hospital se integra la teoría" → I10 "la vida del estudiante de medicina"). Cada oración con `clip`, `visual` (el plano de croma, igual en todas), `idea`, `funciones_posibles` (de EDITING_STYLE §3), `notas` (por qué sirve, si es conector, si trae repetición del raw) y `material_apoyo: null` (no hay apoyo en este material).
- `faltan`: CTA (el del canal original queda fuera del tramo, 561,3-573,9 s), gancho escrito (hay tres candidatas dentro: u16-u17, u25, u43-u44) y PRUEBA con cifras (los tres datos son de su experiencia). Nada se inventa (v2 paso 33).
- Chequeo propio: 47 oraciones en el mapa, ninguna sin mapear, texto y tiempos iguales a `unidades-tramo.json` (dos diferencias de 0,05 s corregidas).

## B05

- `ESTRUCTURA.md`: dos opciones (1: ~60 s, abre con lo que más sorprende; 2: ~46 s, cuenta la anécdota primero). Se recomendó la 1 (llega a los 60 s del pedido).
- Parada: Pablo eligió la **opción 1 con el gancho cambiado** — el gancho explica de qué se trata el reel. Se aplicó en `ESTRUCTURA.md`: la fila 2 ("en cada semestre puedes elegir el hospital donde quieres cursar ese ciclo clínico") pasa a fila 1 como HOOK y la de los procedimientos queda de segunda (PROMESA).
- `SCRIPT_LOCK.md` / `script-lock.json` (versión 1, aprobada 2026-10-08): 13 tramos con función y tiempos del raw, más el CTA sin voz. Los bordes de cada tramo se calcularon por palabra (no por oración) para no arrastrar pausas largas: la fila 5 del `ESTRUCTURA.md` (~9,6 s contando u22+u24 enteras) se partió en dos tramos (5 y 6) usando los bordes de palabra exactos, y así el reel queda en ~56 s de habla en vez de ~69 s. El corte duro del raw en 422,6 s cae justo en esa costura.
- Decisión por defecto (el pedido no lo dice): sin música. El estilo la lleva, pero no hay pista (`video.md` → `musica: ninguna`, `sonidos/musica/pistas.json` vacío). Va en "Decidí yo" de la parada de B05; queda anotado también en `SCRIPT_LOCK.md`.
- Decisión por defecto: el CTA que falta (B04 lo marcó como faltante) se resuelve como rótulo visual de enlace `SERVICIOSDIGITALESPBT.SITE` con el logo en los últimos ~3 s, sin voz (no se inventa audio).

## B06

- `visual-moments.json`: 17 momentos tapando los 13 tramos del script lock, 8 con gráfico (los demás llevan el `motivo` de por qué no lo llevan) y 5 efectos.
- Gráficos: g01 tarjeta del tema con «HOSPITAL» (M1, refuerzo de guion); g02 «primer nivel / mayores procedimientos» (M3); g03 dos placas enfrentadas de niveles (M4, simplificación de datos, el más largo: 10,6 s, no hay forma de dibujar la comparación en menos); g04 la lista de procedimientos como tiras (M6, segmentación del contenido); g05 rótulo «URGENCIAS PEDIATRÍA» (M10, contextualización rápida); g06 titular «UN PARTE DE AGUAS» (M12); g07 la rutina como piezas encadenadas (M15, segmentación del contenido); g08 titular «SALIR CON LOS AMIGOS» (M17).
- Reencuadres: 35 cortes en `encuadre.cortes` (1,0 ↔ 1,25 alternando, nunca dos seguidos en el mismo sentido). Cubren los 27 cortes de pausa/tramo de `cortes.json` y suman 8 reencuadres de sostén dentro de los tramos largos (18,10, 20,343, 25,50, 26,60, 32,50, 33,80, 37,40, 40,60, 47,091, 51,009) para que no queden más de 2,5 s sin un cambio. Cuenta propia del pico: el mayor hueco entre cambios (encuadres + golpes de gráfico) es 2,65 s en 52,748 → 55,396, y ahí los golpes de g07 lo bajan a 1,5 s.
- `origen_y: 0.0`: el material tiene los ojos altos en el lienzo vertical (542-613 px, B03); con 0.0 el origen fijo es el borde de arriba y al agrandar a 1,25 la cara baja al centro del cuadro, en vez de subirse al borde.
- Ventana de cada gráfico = ventana de su momento, y cada momento con gráfico arranca en la palabra de su primer golpe (B06 "Medido": la regla del primer golpe). La lista entera de procedimientos (tramo 4) y la de la rutina (tramo 12) van partidas en dos momentos: uno sin gráfico desde el corte del tramo y otro desde la primera palabra de la lista, para que la tira no aparezca antes de que se nombre el primer ítem. g02 cierra su ventana 0,35 s antes del fin del tramo para dejar aire antes de g03 (mínimo 0,3 s del paso 5).
- Efectos (§9): solo los que el estilo permite. `click` en cada ítem de la lista de procedimientos (M6, uno por ítem), `golpe_grave` en «fue un parte de aguas» (M12) y `ding` en «salir con los amigos» (M17). El `golpe_grave` va en la revelación y no en el gancho porque `ESTRUCTURA.md` lo dice ahí («el golpe_grave del reel va acá») y §9 lo admite en cualquiera de los dos. Sin `drop`, `whoosh`, `teclado`, `obturador`, `magia`, `riser`, `error`, `dinero`, `tics`, `cierre` ni `ping`.
- Sin `zoom`, sin `camara`, sin `transiciones` y sin `luz`: el estilo no tiene zoom animado ni movimiento de cámara en ninguna de sus 7 referencias (§17, §18) y la transición de luz es una como máximo (no hace falta acá). `luz` se omite también porque `_sistema/herramientas/CONTEXT.md` no define qué pide el campo.
- Sin `paneles`: B06 paso 4 deja dónde va la persona mientras hay un gráfico para B10b; el `grafico` solo lleva idea, función y golpes.
- Colas cortas aceptadas (la regla de 1,5 s después del último golpe no la controla ninguna herramienta en uso: `armar_graficos.py`, `qa_graficos.py`, `revisar_kit.py`, `movimiento.py` y `franjas.py` son del motor anterior a A-039): g04 «sacar gasometrías» queda a 1,29 s del fin de su ventana, g08 «salir» a 1,13 s y g07 «estudias» a 0,95 s. Los tres son una o dos palabras que se leen de un golpe de vista y el momento siguiente arranca con la persona.
- Chequeo de la etapa: `momentos_graficos.py --revisar` → `OK 8 gráficos` (primera corrida: 5 errores de 0,00 s entre gráficos consecutivos, porque un momento con gráfico arrancaba en el corte del tramo y no en su primer golpe; se movieron los arranques a la palabra del primer golpe y se partieron los tramos largos).
- `collage-mixto` no tiene `pictogramas_min`, así que cada golpe lleva solo `en` y `que`.
- El CTA no se puede poner en `visual-moments.json` (no hay campo de rótulo): viaja por `script-lock.json` → `sin_voz`, y el rótulo de enlace del estilo lo ubica B10b sobre los últimos segundos.

## B07

- `armar_plan.py` con la marca `servicios-digitales-pbt`: `plan/plan.json`, `plan/efectos.json` (5 efectos: 3 `click` + `golpe_grave` + `ding`) y `plan/EDIT_PLAN.md`.
- Primera corrida: error de dos momentos pisados (6 con 5 y 17 con 16). El `desde` de un momento anclado a palabra resuelve a la palabra menos el adelanto (27,175 y 57,817), así que el `hasta` del momento anterior —que había quedado en el número redondeado— caía 0,005 s después. Se ancló también el `hasta` de esos dos momentos a la misma palabra y quedó exacto.
- Densidad contada a mano (el resumen no suma los golpes de los gráficos): 36 cambios de imagen (+ 15 golpes de los gráficos) en 58,95 s = un cambio cada 1,64 s, dentro de 0,9-2,5 s del formato reel.
- Sin `paneles` ni `zoom` en el plan: el estilo no los lleva acá (encuadre fijo con jump cuts, §4 y §17).

## B08

- El material es apaisado, así que el corte se armó con otro nombre y se pasó a vertical toma por toma (A-037): `montar.py` → `corte-apaisado.mp4` (1920 × 1080, 1773 cuadros, 59,1 s en pocos segundos), `reencuadre.py` en segundo plano (36 s) → `corte.mp4` de 1080 × 1920. Los dos archivos intermedios quedan en `montaje/` (no se borran, A-020).
- Aviso del reencuadre: **la persona se sale de su ventana en la toma 24**. Es la misma toma que B03 ya había marcado (413,4-422,6 s del raw, movimiento antes del corte duro de 422,6 s): la cara entra un poco alta en el cuadro vertical (ojos 542 px, el perfil pide 560-760). Un solo caso en 48 tomas y con una sola persona en cuadro; va al "Decidí yo" de B11 para que Pablo lo mire en el candidato.
- Color (A-041, el estilo tiene `color` con fuerza 0,8): `--igualar` bajó luma 0,477 → 0,461 (objetivo 0,461), contraste 0,834 → 0,790 (0,782), saturación 0,405 → 0,287 (0,258), temperatura 0,076 → 0,054 (0,049), tinte 0,088 → 0,022 (0,001); sin `en_limite`. Después `--aplicar` y el reemplazo: `corte.mp4` (vertical y corregido) y `corte-sin-color.mp4` (el vertical sin corregir, queda).
- QA narrativo: `montaje/guion-corte.txt` con los 13 tramos, transcripción del corte con los mismos parámetros de B02 (~15 s) y `ubicar.py`. 12 de 13 líneas ubicadas; la 12 («en llegar a la facultad, recibir sus clases, regresas, estudias») queda con **similitud 0,9** porque WhisperX oye «degresas» donde el audio dice «regresas» (52,872-56,760 s, dentro del tramo 12 esperado): es variante de la transcripción, no una palabra cortada ni un tramo cambiado. Mismo caso que el piloto («esperara» por «esperar a», 0,909). Todo el script bloqueado se dice, en orden.

## B09

- `master_voz.py` al objetivo del estilo (§11): voz de −11,7 (raw) a **−15,7 LUFS**, LRA 3,2 (el estilo pide 1,6-3,3) y pico verdadero −4,6 dBTP (−1,0 es el techo). El audio del material venía muy fuerte: se bajó 4 dB, no se subió.
- **Sin música**: el estilo la lleva (`audio.musica`, −15 dB bajo la voz) pero el video no tiene pista (`video.md` → `musica: ninguna` y `sonidos/musica/pistas.json` vacío). `mezclar.py` avisa «el estilo lleva música y no se dio pista» y sale sin música, con `musica: null` en `mezcla.wav.json`. EDITING_STYLE §19 lo permite cuando el material no trae pista. Va al "Decidí yo" de B11.
- `mezcla.wav`: los 5 efectos del plan, cada uno en su tiempo (click 27,175 / 29,02 / 29,943; golpe_grave 45,294; ding 57,817), todos con el nivel del estilo (`nivel_de: estilo`), ninguno apilado. Mezcla −15,7 LUFS, LRA 3,2, pico −4,6 dBTP.

## B10

- Carpeta pública del render: `render/publico/` (no va a git) con las letras de `_sistema/fuentes/*.ttf`, la marca entera de `marcas/servicios-digitales-pbt/` (fuentes, logo y foto) y `corte-voz.mp4` + `mezcla.wav` del montaje; el render es el que las carga, no las rutas de origen.
- Render en segundo plano con `fondo.ps1` (`render/render.log`): `Set-Location _sistema\remotion; npx remotion render Montaje ..\..\videos\pbravo-medicina-reel\render\persona.mp4 --props=..\..\videos\pbravo-medicina-reel\plan\plan.json --public-dir=..\..\videos\pbravo-medicina-reel\render\publico --pixel-format yuv420p --color-space bt709`. Log: `FIN 0 162 s`.
- `persona.mp4`: 1768 cuadros (58,93 s), 1080 × 1920, 30 fps, H.264 `yuv420p`, 51,1 MB. Es el video sin gráficos (encuadres, jump cuts, la persona con sus paneles y la mezcla); B10b le pone los gráficos encima.
- La consola se corta antes de los 162 s, así que va por `fondo.ps1` como dice la etapa.

## B10b

- `graficos/index.html` (361 líneas) es el programa del video: saca el verde de `persona.mp4` cuadro por cuadro (`.fondo/30/`, caché de 1768 jpg que arma `render.mjs`), dibuja el papel (`#F1EDE6` con 4 manchas y 26.000 motas) y encima las placas, tiras y piezas. El CTA y los rótulos van con la marca.
- Tres vueltas propias (`graficos/revision.md`). Vuelta 1: los props de 8 momentos caían cerca de la cara y dos la tapaban (m8 y m11 sobre la boca); se pasaron a la derecha de la silueta y fuera de la banda de subtítulos. Vuelta 2: `placa2(w,h,sem)` cacheaba el contorno solo por semilla, así que g03 y las tiras 2 y 3 de g04 se dibujaban con el contorno de otra pieza; la clave lleva las tres cosas. Vuelta 3 (la que manda): sin notas bajo 7 en los 6 ejes; los 3 peores problemas quedan anotados y sin arreglar con su razón.
- Chequeo propio de entrada (B10b paso 6): una tira de 12 cuadros en cada uno de los 20 golpes (20 archivos `graficos/tira-<t>.png`, 11,4 MB). Lo que salta o se pisa, nada: en las 20 el cuadro anterior al golpe no tiene el gráfico y el del golpe sí, y los props no tapan la cara en ninguno.
- **Desviación medida:** el render del candidato tardó **997 ms por cuadro** (1768 cuadros en 1765,8 s = 29,4 min). La etapa mide 1-5 min para un reel de 60 s. Causa: los `drop-shadow` de `conBorde` por cada pieza y la cadena de 7 sombras que recorta a la persona, cuadro por cuadro en Chrome. Sale bien (exit 0, 1768 cuadros, 58,944 s) pero cada pasada de B10c cuesta ~30 min. No se toca: funciona y el costo es el del estilo.

## B10c

- Paso 1: `autoeval.py --pasada 1` → 31 bordes, 5 muestras; `fidelidad.py` → `FUERA 2`: `habla.pausas_mas_03_por_min` 16,286 sobre la banda (-1,000 a 8,415) y `musica` (el estilo la pide y el video va sin música). El primero nace en B08 (`cortes.py --pausa_max 0.3`): arreglarlo es recortar el montaje y eso mueve todos los golpes; no se intenta, va a B11.
- Paso 2: crítico aparte (`quien: aparte`), contexto limpio, escribe `p1/critico.json`.
- Paso 3: mirados los 31 `bordes/` y las 5 `muestras/`, ninguna dos veces. 7 bordes con `tapado`: la tira de props de m8 (35,44-35,76 s), m11 (44,12-45,21 s) y m13 (46,94-51,01 s) caía sobre el ojo derecho. Confirmado con cuadros sueltos de 4 por ventana (`vista_tiempo.py`): la tira va delante de la cara (el comentario de `PROPS` dice "a la derecha de la silueta", pero a esa escala la cara llega hasta x 1000). Descartados el punto 2 del crítico (m5, 22,1 s: el sol queda al lado de la mejilla, no encima) y el 3 (los props de m2 son el diseño del momento sin gráfico, `tomas.md`). Las 5 muestras, ok.
- Paso 5: `--veredicto` → ARREGLAR pasada 1, 12 fallas (7 propias y 5 del crítico).
- Paso 6: arreglado donde nace, en `index.html`: las tiras de los props 8, 11 y 13 pasan a x 880 (antes 740 / 620 / 700) y a y 600. Comprobado con `graficos/hoja-fix1.png` (35,46 / 44,25 / 47,00 s): los tres ojos libres. Del crítico quedan sin arreglar el 4 (el título del cierre entra con «salir» a 57,82 s y no antes: DIRIGIR.md prohíbe adelantarlo a su palabra) y el 5 (la dirección mide 40 px, el mínimo de DIRIGIR.md es 36; el ancho lo limita la placa de 660). Se rehace el candidato y va la pasada 2.
- Candidato de la pasada 2: 1768 cuadros en 1748,3 s (987 ms por cuadro), `FIN 0 1751 s` (`graficos/render.log`).
- Paso 1 (pasada 2): `autoeval.py --pasada 2` → 31 bordes, 5 muestras, 0 fallas medidas; `fidelidad.py` → otra vez `FUERA 2` (los mismos dos: `habla.pausas_mas_03_por_min` 16,286 y `musica`), todo lo demás `dentro` (`subtitulos: estilo True · 65 · dentro`).
- Paso 3 (pasada 2): mirados los 31 `bordes/` y las 5 `muestras/`; los tres tramos de `tapado` de la pasada 1 (m8, m11, m13) están libres en todos los cuadros. El borde 06 sigue con los dos props de m2 solos y sin gráfico: es el diseño del momento. `p2/revision.json` con todo en `ok`.
- Paso 5: `--veredicto` → `LISTO pasada 2: sin fallas`.
- Paso 6 (la regla extra para una pasada `LISTO`): la fidelidad dio `FUERA`, así que sus dos líneas se revisan otra vez. Ninguna se puede arreglar donde nace sin rehacer el video: la música porque el material no trae pista (`video.md` → `musica: ninguna`, `sonidos/musica/pistas.json` vacío) y `EDITING_STYLE §19` la autoriza sin ella; el conteo de pausas nace en B08 (`cortes.py --pausa_max 0.3`) y arreglarlo mueve el montaje entero, y con él todos los golpes. Las dos ya estaban anotadas como no intentadas y van al "Decidí yo" de B11. Nada que arreglar → paso 7: el candidato de la pasada 2 va a B11.

## B11

- Paso 1: `qa_final.py` sobre el candidato → 1 control en rojo, `faststart` (`ok` en `false`). El candidato lo escribe `render.mjs` y B12 copia el candidato tal cual (mismo hash), así que el final también lo tendría: se arregla donde vive el control, rehaciendo el contenedor sin recodificar (`ffmpeg -c copy -movflags +faststart`), y se sobrescribe `render/candidato.mp4`. Vuelto a correr: `OK videos\pbravo-medicina-reel\render\qa-candidato.json`, 0 controles en rojo. El candidato queda en 31,5 MB.
- Paso 2: hoja de 32 cuadros (`render/cuadros/c01..c32.png` + `render/hoja.png`), los segundos tomados de los 20 golpes de `graficos/paquetes.json` (no hay `check_at`) más 12 en los huecos y en el cierre (0; 4,5; 6,0; 13,5; 22,5; 25,0; 30,6; 33,5; 36,5; 39,5; 48,0; 58,85). Revisados contra DIRIGIR.md: cada gráfico cumple su función y se lee, la persona se ve casi todo el tiempo con ojos y boca libres (los sellos de m5 y m8 quedan al lado o arriba de la cara), los saltos van cubiertos por el recorte, las composiciones no se repiten entre momentos seguidos y el cierre (título con la marca) está. Nada que corregir.
- Paso 4: parada de Pablo con el candidato y la vista previa en 720p (`render/vista-previa.mp4`, 6,3 MB, el candidato pasa los 30 MB) para escuchar con atención las oclusivas: la voz se masterizó a −15,7 LUFS y el pico quedó en −4,6 dBTP.
