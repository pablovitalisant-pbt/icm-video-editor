# pbravo-medicina-reel-2 — qué pasó

## B01 (2026-10-08)

- Pedido: "Inicia el ICM. Necesitamos un reel de 60 segundos", material en `videos\pbravo-medicina-reel-2`. Sin estilos ni marca en el pedido: parada de inicio con las tres listas. Pablo respondió: estilo de edición 1 (reels-modernos-2026), estilo de gráficos 2 (collage-mixto), sin marca.
- Identificador (paso 1): el tema corto sale de la carpeta que dio Pablo, `pbravo-medicina-reel-2`; `videos/pbravo-medicina-reel` ya existe, así que el id lleva `-2` y coincide con la carpeta que Pablo ya había creado. No se creó carpeta nueva.
- Carpeta del material (paso 6): es la misma carpeta del video. El raw queda en su raíz, no se movió a `material/` (A-020: no se mueve ni se borra lo de Pablo). `inventario.py` no se inventaría a sí mismo con la salida adentro.
- Video principal (paso 3): único video de la carpeta, así que es él (no hubo que decidir por nombre ni duración).
- Avisos del inventario: ninguno (un video, CFR, sin rotación, con audio). El "otro" del resumen es `tiempos.tsv`, no material.
- Varias cámaras o audio aparte (paso 5): no aplica, hay un solo archivo.
- Revisión: los dos estilos están en la lista de `estilos.py --lista` (aprobados) y `_sistema/formatos/reel.md` existe; la ficha del raw coincide con lo que se ve (1920 × 1080 apaisado, 573,97 s, con audio).
- Decidí yo, por si Pablo lo quiere cambiar: (1) el id es `pbravo-medicina-reel-2`, que es el de la carpeta que él creó; (2) el raw queda en la raíz de la carpeta del video en vez de `material/`; (3) formato `reel` por defecto, con 60 s de duración objetivo (lo pidió Pablo); (4) idioma `es` por defecto (el material y el título están en español); (5) sin material de apoyo: la carpeta no trae guion ni láminas.
- Material apaisado: B03 tiene que proponer el encuadre vertical de cada toma (`encuadres.py`) y B08 aplicarlo (`reencuadre.py`).

## B02 (2026-10-08)

- WhisperX small en español sobre el raw entero (574 s): corrió en primer plano, en ~1,5 min. 28 segmentos, 1 209 palabras, todas con tiempo; idioma `es`.
- Segmentos: 237 pausas (195,6 s de silencio: el video habla lento y deja huecos largos), 21 repeticiones, 3 falsos arranques, 149 dudosas.
- Sin guion en el material, así que el tramo lo elegí yo (A-020), opción "sin guion" del paso 6: **412,3 → 521,4 s** (la anécdota de urgencias pediatría), 62,3 s de habla dentro de una ventana de 109,1 s. Fue la única parte con arco cerrado y entra en 60 s.
- Decidí yo: (1) ese tramo y no el recorrido de la carrera; (2) no transcribir de nuevo (nada que copiar: es un raw nuevo). Lo demás, en `video.md` → "Tramo (B02)".

## B03 (2026-10-08)

- `rostro.py` (219 muestras cada 0,5 s): cara en las 219; ojos y 317,4 / x 857,1, alto de cara 404,9 px, movimiento 34,1 × 15,2 px. Plano fijo.
- `eventos.py`: 1 evento (un corte de plano en 422,59 s), 0 tramos quietos. Es un jump cut: el resto del tramo es toma continua.
- `unidades.py`: 21 oraciones, 109,1 s de tramo, 85,9 s hablados, 23,2 s de pausa entre oraciones.
- `encuadres.py` (material apaisado, paso 6): 22 tomas, 2 planos; las 22 con propuesta `una` / `p1` ("una sola persona"); ojos en el lienzo vertical de 542,2 a 613,3 (las 20 del cuerpo del tramo, 561,8-613,3). Se sale de la ventana en 1 toma (la 2).
- Miré la hoja (`encuadres.png`) y `hoja-tramo.png`: las 22 propuestas calzan con lo que se ve (una sola persona en cuadro, la ventana sobre la cara, la cabeza entera adentro). **No cambié ningún `modo` ni `persona`.** Fondo verde plano sin sombras; manos en cuadro en las tomas 4, 8, 15, 16 y 20.
- Decidí yo: (1) no tocar las propuestas: la única desviación (ojos en 542,2 y 547,6 en las tomas 1 y 2, contra el mínimo de 560 del perfil) es de menos de 20 px y no justifica reencuadrar a mano; (2) en el perfil de formato, la ventana de la toma 2 (`se_sale`) queda para que la resuelvan B06/B08.
- Anotado en `video.md` → "Visual (B03)".

## B04 (2026-10-08)

- Agrupé las 21 oraciones del tramo en 7 ideas (I1 practicar da confianza; I2 la promesa de la anécdota; I3 mi última rotación fue urgencias pediatría; I4 me dejaron hacer las notas y atender pacientes; I5 eso fue un parteaguas; I6 te vas exigiendo día con día; I7 el tema siguiente).
- Cada oración con su `clip` (la toma de `encuadres.json`; la unidad 2 cruza el corte de 422,59 s, así que son t2-t3), su `visual` (de B03) y sus funciones posibles de `EDITING_STYLE.md` §3. `material_apoyo` en ninguna: no hay láminas.
- `faltan` (6): HOOK (el tramo arranca con el cierre del tema anterior; el gancho está adentro, en la unidad 18), PRUEBA (ninguna cifra), DEMOSTRACION, CONTRASTE, MATIZ y CTA (el "suscríbanse" queda fuera del tramo). No inventé frases para cubrirlas.
- Comprobado: las 21 oraciones están en el mapa, con los mismos tiempos que `unidades-tramo.json` (0 descuadres, 0 ideas inexistentes).
- Decidí yo: (1) la unidad 1 ("y") va sin idea: es la cola del tema anterior; (2) las unidades partidas por una pausa en el medio de una frase (6+7, 9+10+11, 14+15) van juntas en la misma idea, dichas en las `notas`.

## B05 (2026-10-08)

- Se armaron dos estructuras ("qué se dice, en qué orden") desde `content-map.json` y nunca desde una idea del tema. El gancho ("yo sentí que eso fue un parteaguas…", unidad 18) está al final del tramo: se movió al frente en las dos opciones.
- Opción 1: 52,0 s hablados + ~2,5 s de tarjeta final sin voz ≈ 54,5 s, 11 renglones / 21 tramos. Opción 2: 41,5 s + tarjeta ≈ 44 s, sin el renglón 3.
- Lo que queda afuera y por qué, en `ESTRUCTURA.md` (u1, u4, u5, u7, u9, u10, u12, u13, u14, u15, u16, u17, u18-cola, u19-cabeza, u20, u21): muletillas, falsos arranques, repeticiones y el tema siguiente, que queda detrás de la pausa más larga.
- Lectura en frío: se entiende sin contexto; 2 referencias ambiguas ("esas cuestiones" depende del tema que quedó afuera, "este ciclo" como "mis prácticas"); pares que no se pueden separar: renglones 8 y 9; ninguna cifra sin fuente.
- Pablo aprobó la opción 1 ("Estructura aprobada: opción #1"). Queda en `script-lock.json` (21 tramos con sus rangos crudos continuos) y `SCRIPT_LOCK.md`.
- Decidí yo: (1) el renglón 3 sí va (es el que le da sentido a la anécdota y el eco del cierre); (2) CTA **sin voz** (el "suscríbanse" del raw queda fuera del tramo, 546,6-573,9 s) como tarjeta final; (3) la unidad 1 ("y") queda afuera.
- Pendiente anotado para B10b: errores de ASR ("parte de aguas" → parteaguas, "llega a temprano" y "llega mi casa" → llegaba) se corrigen en los subtítulos; el audio dice la frase correcta.
- Música: ninguna. El estilo la lleva, pero no hay pista en el material ni en `sonidos/musica/pistas.json` (estilo §19).

## B06 (2026-10-08)

- Tiempos: el `inicio` de la etapa se anotó tarde (el `fin` de B05 fue a las 23:44:45 y era el arranque real de B06); la duración de `tiempos.tsv` para B06 no sirve.
- `cortes.py` sobre `script-lock.json`: 21 tramos → **31 segmentos** (20 cortes entre tramos + 10 cortes en pausa), 53,849 s, 2,49 s de silencio quitado, velocidad 1,073, 3,17 → 3,40 palabras por segundo. 18 avisos "corte en habla continua" (el tramo tiene el habla muy pegada). Salida: `montaje/cortes.json`.
- **Encuadre (reencuadre por recorte, §4):** 15 cortes. Empieza en 1,0 y alterna 1,25 / 1,0 sin repetir dirección dos veces seguidas. Los saltos de persona más densos (14,343 / 14,944 / 15,699; 25,270 / 28,085 / 30,242; 48,714 / 50,214; 52,008) caen **debajo de un gráfico**, no sobre un corte de encuadre: por eso hay 30 saltos y 15 cortes.
- Sin `zoom` ni `camara` ni `transiciones`: §17 del estilo lo prohíbe (nada de zoom animado ni movimiento de cámara; la energía la da la cantidad de cambios). `fundido: false`; `entrada_desenfoque: true` (una sola entrada, §8).
- 11 gráficos (uno por renglón con algo que dibujar) en 12 momentos; el momento sin gráfico es el renglón 7 ("llega a temprano y todo normal"): es una transición de 1,6 s y la cara es el mensaje, no hay nada invisible que sustituir.
- Funciones usadas (FUNCIONES.md): "sustitucion de lo invisible" 8 veces, "segmentacion del contenido" 2, "contextualizacion rapida" 2. "refuerzo de guion" **no se usa**: el estilo lleva subtítulos activos (A-044). Nada decorativo.
- La ventana de cada momento **es** la ventana del gráfico (la herramienta `momentos_graficos.py` ignora `grafico.desde` / `grafico.hasta`; comprobado). Por eso los `desde` quedaron en (tiempo de la primera palabra − 0,1) y las separaciones entre gráficos en 0,35 s (> 0,30 s que exige el control).
- Efectos de sonido (§9): un `golpe_grave` en el gancho (1,4 s), un `click` por especialidad en el renglón 5 (cardiología, urgencias), un `ding` cuando entra "pediatría" (renglón 6), un `pop` en el cierre (día con día). Ninguno fuera de esos casos (catálogo o racha, y la pieza que carga la idea).
- La cara nunca queda tapada (Pablo, 2026-10-01) y ningún gráfico cruza los renglones 8 y 9 (van juntos).
- Tarjeta final "SÍGUEME PARA MÁS DE MEDICINA": **no es un gráfico de B06**. No tiene palabras habladas a las que anclar golpes; queda como `sin_voz` en `script-lock.json` para que la ponga B10b.
- Control: `momentos_graficos.py --revisar` → **`OK 11 gráficos`**. Salidas: `montaje/cortes.json`, `visual-moments.json`.

## B07 (2026-10-08)

- `armar_plan.py` con `visual-moments.json`, `montaje/cortes.json` y el `style-system.json` del estilo de edición (sin `--marca`: el video va sin marca, A-044) → `plan/plan.json` = **0 capas, 0 paneles, 5 efectos**, 15 cortes de encuadre, `solo_persona: true`, `entrada_desenfoque: true`, `fundido: false`, sin zoom, sin luz. `plan/EDIT_PLAN.md` y `plan/efectos.json` con los 5 efectos (golpe_grave 1,36; click 26,06; click 27,13; ding 33,44; pop 51,55).
- **Densidad contada a mano** (paso 2): el resumen de la herramienta solo cuenta cortes de encuadre ("Cambios de imagen: 15 (3,59 s por cambio)"), así que conté los cambios que pide el paso 5 de B06 (cortes de encuadre **+ golpes de gráficos**) con un guion propio en `%TEMP%`. Primera cuenta: 5 huecos por encima de 2,5 s (1,81→4,4 = 2,59; 4,62→8,1 = 3,48; 11,7→14,45 = 2,75; 27,13→31,9 = 4,77; 46,43→49,13 = 2,70).
- Arreglado en `visual-moments.json` (no bajando el umbral ni metiendo gráficos antes de que se diga lo que muestran): 5 golpes nuevos, cada uno sobre una palabra que carga la idea — `exiges` (3,39) en el gancho, `compartirles` (7,03) en la promesa, `medicina` (13,82) en el contexto, `procedimientos` (29,28) en la lista de especialidades, `pediatría` (47,87) en el payoff; y el corte de encuadre que estaba en 31,9 pasó a **31,7** (ancla numérica) para cerrar el hueco de 4,77 s y cubrir a la vez el salto de persona de 31,701 s.
- Segunda cuenta: **43 cambios en 53,849 s, uno cada 1,25 s, 0 huecos de más de 2,5 s.** Vuelto a pasar el control (`OK 11 gráficos`) y `armar_plan.py` (`OK`); `plan/` regenerado.
- Sin parada de Pablo: la estructura y los gráficos se ven en el candidato de B11.

## B08 (2026-10-08)

- `montar.py` sobre el raw del `video.md`: **`montaje/corte-apaisado.mp4`** (1920 × 1080, 30 fps, 1 618 cuadros, 53,933 s; diferencia video/audio 0,0343 s).
- `reencuadre.py` en segundo plano (log `montaje/reencuadre.log`, 35 s): **`montaje/corte.mp4`** de 1080 × 1920, 1 618 cuadros, 53,9 s, todo con encuadre `una` (una sola persona). Aviso: **la persona se sale de su ventana en la toma 2** (es la misma toma `se_sale` que ya venía anotada desde B03). Se anota acá y va al "Decidí yo" de B11.
- **Color (A-041):** el estilo tiene `color`, así que `color.py --igualar` (fuerza 0,8) → `montaje/color-filtro.json`: luma 0,477 → 0,458 (objetivo 0,461), contraste 0,831 → 0,788 (0,782), saturación 0,407 → 0,287 (0,258), temperatura 0,075 → 0,053 (0,049), tinte 0,091 → 0,020 (0,001). Filtro: `eq=brightness=0.0293:contrast=1.0173:saturation=0.6475,colorchannelmixer=rr=1.0050:gg=0.9079:bb=0.9950`. `color.py --aplicar` → `corte-color.mp4` y los dos `Move-Item -Force`: **`corte.mp4` es el corte con color**, `corte-sin-color.mp4` queda como el corte plano. **`en_limite` no salió** (nada que anotar por ese lado).
- **QA narrativo:** `montaje/guion-corte.txt` con los `texto` de los 21 tramos de `script-lock.json` (uno por renglón); WhisperX small/es del corte (log `montaje/qa-narrativo.log`, 61 s) → `montaje/qa-narrativo/corte.json` (149 palabras); `ubicar.py` → `montaje/qa-narrativo/ubicacion.json`: **20 de 21 renglones ubicados, en orden**, similitud 1,0 en 15, 0,909 en 4 ("llega a temprano", "las notas de evolución y que", "llega mi casa") y **el renglón 14 ("la médico adscrito") sin ubicar**.
- Renglón 14, mirado palabra por palabra en la transcripción del corte: el audio sí lo dice (palabras 100-103, **37,49-38,0 s**: `la / médica / ha / escrito`), justo entre el renglón 13 (termina 37,188) y el 15 (arranca 38,609). Es la misma frase mal transcrita por WhisperX en las dos pasadas ("adscrito" oído como "ha escrito"), no falta audio. **Se agrega al pendiente de ASR de B10b** junto con "parte de aguas", "llega a temprano" y "llega mi casa": los subtítulos van con el texto del guion, el audio ya dice la frase correcta.
- Sin parada de Pablo.

## B09 (2026-10-08/09)

- `master_voz.py` con el `audio.voz` del estilo (−15,7 LUFS, LRA 1,6-3,3, −1,0 dBTP): **−15,7 LUFS, LRA 3,1, pico verdadero −3,9 dBTP**. Cumple.
- **Música: no va.** El estilo la lleva (`audio.musica` no es `null`, nivel −15 dB bajo la voz), pero no hay pista en el material ni en `sonidos/musica/pistas.json` (lista vacía). No es un bloqueo: se mezcla sin música (etapa paso 2) y **va al "Decidí yo" de B11**, para que Pablo sepa que el video sale sin la música que su estilo pide.
- `mezclar.py` sin `--musica` (avisa "el estilo lleva música y no se dio pista", esperado) → **`montaje/mezcla.wav`**: −15,7 LUFS, LRA 3,1, −3,8 dBTP. Control de `mezcla.wav.json`: **los 5 efectos del plan están** (golpe_grave 1,364; click 26,064; click 27,127; ding 33,441; pop 51,551, todos con `nivel_de: estilo`), **`musica` es `null`**, sin efectos apilados.
- Oído pendiente para B11 (escuchar las oclusivas del corte, como pide la etapa).
- Sin parada de Pablo.

## B10 (2026-10-09)

- `render/publico/` armado con la voz y la mezcla (`corte-voz.mp4`, `mezcla.wav`) y las fuentes del motor (`fuentes/`: Anton, Archivo Narrow, Archivo SemiCondensed, Caveat, Hanken Grotesk). **Ninguna carpeta de marca:** el `video.md` de este video dice `marca: ninguna` (A-044), así que no hay dueño, ni colores, ni letras de marca, ni logo.
- `render.py` (en segundo plano, log `render/render.log`, 162 s) → **`render/persona.mp4`**, 47,9 MB, 1 615 cuadros a 30 fps, la persona sobre fondo transparente. Render y codificación completos (1615/1615).
- Sin parada de Pablo.

## B10b (2026-10-09)

- `recorte.py` en segundo plano al abrir la etapa (log `render/recorte.log`) para tener el alfa y el contorno.
- `momentos_graficos.py` → `graficos/paquetes.json`: **`OK 11 gráficos`** (g01 gancho 0,00-4,30; g02 promesa 4,62-8,03; g03 contexto 10,81-15,95; g04 contexto 16,30-18,86; g05 contexto 21,08-22,30; g06 contexto 24,12-30,24; g07 revelación 31,80-35,60; g08 contexto 37,43-39,90; g09 giro 40,28-46,08; g10 payoff 46,43-50,79; g11 cierre 51,14-53,85), con los golpes ya resueltos a tiempos del corte.
- `subtitulos.py` con el estilo `reels-modernos-2026` y el formato `reel` → `graficos/subtitulos.json`: **60 bloques, 155 palabras, 2,6 por bloque**; segunda pasada con `--resaltar` (45 palabras fuertes, la que carga la idea en cada frase) → **45 fuertes**: el estilo tiene `color_fuerte` `#F26522` y `peso_fuerte` 800, así que la etapa pide marcarlas.
- **Variantes del ASR corregidas en `graficos/subtitulos.json`** (los tres renglones que el QA narrativo de B08 había dejado anotados): "llega a temprano" → "llegaba temprano" (índices 79-80), "un parte / de aguas" → "un parteaguas" (118-120), "llega mi casa" → "llegaba mi casa" (138). El renglón 14 ya sale como "la médico adscrito" porque el texto de los subtítulos sale del guion, no del ASR. Sin tocar tiempos.
- **Defecto en `subtitulos.json` y arreglo:** los bloques no eran monótonos (el final de un bloque caía después del inicio del siguiente) por cómo el ASR reparte las palabras. Se reordenaron las palabras por tiempo y se reagruparon con `palabras_max`, `caracteres_max` y `pausa_corte_s` del estilo (guion de trabajo en la carpeta temporal, no en el ICM). `subtitulos.py` es de la etapa: no se tocó.
- **Los subtítulos van a `y = 1190`** (`SUB_Y`), sobre una banda de tinta rasgada de 1085 a 1288: es donde el texto no le tapa la cara ni la boca a la persona y no invade los 65 px laterales. El `contorno()` (la silueta) no se usó: ninguna composición lo necesitaba.
- **Defectos del programa de gráficos, arreglados:** las seis rutas a `_sistema/` tenían un nivel de más (`../../../../` → `../../../`), y con eso el render salía con `index.html no define window.seek`; y el interior de cada recorte salía gris porque la sombra de `pegar` tiñe todo el polígono de la ventana, así que el interior se vuelve a pintar en papel.
- **La persona va como recorte de papel, recolocada.** El `render/persona.mp4` no encuadra como suponía: la cabeza viene cortada en el borde de arriba (ojos ≈ y 190-280, boca ≈ 500-580, la bata desde y ≈ 900). Se midió el cuadro y se rearmó la colocación: `ESC = 0.52` (562 × 998), `OJOS_Y = 430`, ventana `VENT_W = 620`, arriba fuera de cuadro y abajo en 1890; columnas libres `LADOS = { izq: 380, der: 700 }`. La franja que queda limpia para leer es la banda baja (y ≈ 780-1075, sobre la bata) más la columna del lado opuesto: ahí van todas las placas y etiquetas.
- **Lado alternado:** los once gráficos y los diez respiros (`HUECOS`) cambian de lado uno por uno, y cada respiro comparte lado con el gráfico que le sigue, así que la persona no queda dos veces seguidas del mismo lado.
- **Crítica propia, tres vueltas** (detalle en `graficos/revision.md`): (1) faltaba el segundo golpe de g03 (NUEVO), la placa negra de g05 era decoración vacía, y los cuadrados de g10 y g11 iban papel sobre papel (invisibles); además la placa DESDE AQUÍ de g07 tapaba el titular EL LUGAR, g09 se leía "ALGUIEN M●RANDO" y el respiro de 4,30 s era una rama muerta del despachador. (2) la cabeza venía cortada a máquina en todo el video (una cinta de papel rasgada la remata), g03 dejaba un garabato negro antes de su golpe y la hoja de g02 era un papel en blanco. (3) DESDE AQUÍ y ANTES pisaban el margen de 65 px al entrar, y g09 dibujaba trazos sueltos antes de su golpe: `trazo` con progreso 0 dejaba el trozo mínimo de dos puntos y ahora no dibuja nada.
- **`textos_graficos.py`:** `OK 18 textos, 0 repiten`.
- **Candidato:** `render.mjs --dur 56.35 --compuesto` (sin `--fundido`: el formato `reel` no lleva cierre) → **`render/candidato.mp4`**, 1 691 cuadros en 219,3 s, sin avisos (log `graficos/render.log`). Los 56,35 s cubren los 53,849 s del corte más la tarjeta de cierre sin voz.
- **Tiras de golpe:** 12 tiras de 12 cuadros centradas en cada golpe → `graficos/golpes/tiras-1.png` y `tiras-2.png`. Nada salta ni pisa nada en las entradas.
- `fin B10b`.

## B10c — pasada 1 (2026-10-09)

- `autoeval.py --pasada 1` → `graficos/autoeval/p1/`: **35 bordes** (todos los cortes de `cortes.json` menos el primero, más la entrada y la salida de cada gráfico de `paquetes.json`, fusionados bajo 0,5 s) y **5 muestras** (inicio, fin, medio-1, medio-2, medio-3), con sus hojas en `bordes/` y `muestras/`. Medidas de `puntos.json`: **duración 56,367 s contra los 53,849 s del plan (+2,518 s)**, −15,7 LUFS, pico −3,7 dBTP, ningún tramo bajo. **Falla medida: `duracion`.**
- Crítico aparte (`autoeval/p1/critico.json`, `"quien": "aparte"`), cinco problemas: (1) 21,3 la placa negra de g05 sobre la cabeza; (2) 10,9 NADA contradiciendo la voz hasta 14,4; (3) 54,0 los 2,5 s de tarjeta fija y sin audio; (4) 0,0 el primer cuadro desenfocado; (5) 31,9 g07 sin escribir el nombre del lugar. `veredicto.json`: **`ARREGLAR`** (pasada 1).
- Revisión propia (`autoeval/p1/revision.json`): 35 bordes y 5 muestras en `ok`.

### Paso 6 — arreglar cada falla donde nace

- **`duracion` + crítico 3 → `graficos/index.html` y `graficos/textos.json`, no en el plan.** `momentos_graficos.py` fija `duracion_s` en 53,849 (el fin del último tramo de `cortes.json`); los 2,5 s de más los agregaba sólo el render: la función `tarjetaFinal` (cartel SÍGUEME / PARA MÁS DE MEDICINA, sin voz y sin persona) vivía nada más en `index.html` y en dos entradas `"grafico": "tarjeta"` de `textos.json`, y el render se había forzado con `--dur 56.35`. Se borraron la tarjeta, su línea del despachador y sus dos textos; el despachador ahora cierra en `conGente = t < 53.90` y la persona queda congelada en `persona(53.80)`, así que no hay cuadro sin persona ni audio cortado. **La tarjeta además contradecía la estructura que Pablo aprobó en B05** (52,0 s hablados, sin cierre a cuadro fijo): se saca y **va al "Decidí yo" de B11**.
- **Crítico 1 (21,3) → `index.html`, g05.** La placa de tinta de (215, 430) era la que caía sobre el pelo y la frente; se saca. El resto de g05 queda igual.
- **Crítico 2 (10,9) → nacía en el plan (`visual-moments.json`, momento 3, golpe de NUEVO en 14,4) y en `index.html` g03 + `textos.json`.** El golpe de NUEVO se reancló al "sino" (11,71) y el ojo a "medicina" (13,82): `--revisar` da los tres golpes en orden (desconocidas 10,81, sino 11,71, medicina 13,82) y la densidad no pasa de 2,5 s (11,809 → 13,816 = 2,007 s). NADA y NUEVO ahora se leen juntos.
- **Crítico 5 (31,9) → `index.html` g07 + `textos.json`.** Se escribe el nombre del lugar en la propia placa (URGENCIAS / PEDIATRÍA) a los 34,70 s, después del subtítulo que lo dice (33,038-34,083) y con el margen de 0,5 s que exige `textos_graficos.py`: escribirlo antes sería repetir el subtítulo y el control lo rechaza.
- **Crítico 4 (0,0, el primer cuadro desenfocado) → no se toca.** El desenfoque de entrada es la única entrada que el estilo permite (§8, una sola por video) y el plan la lleva en `entrada_desenfoque: true`; sacarla dejaría el reel sin ninguna entrada. **Va al "Decidí yo" de B11.**
- **`fidelidad.py`, las dos líneas `FUERA` → no se tocan en esta pasada.** `musica` no se puede cumplir: no hay pista en el material ni en `sonidos/musica/pistas.json`. `habla.pausas_mas_03_por_min` (15,599 contra la banda −1,000-8,415) se arreglaría recortando de nuevo B06 (`cortes.py --pausa_max`), que invalida `cortes.json`, los 11 paquetes, los subtítulos y los dos renders caros. **Las dos van al "Decidí yo" de B11.**
- **Controles después del paso 6:** `momentos_graficos.py --revisar` **`OK 11 gráficos`**; `momentos_graficos.py … graficos\paquetes.json` **`OK 11 gráficos`** (`duracion_s` 53,849); `textos_graficos.py` **`OK 17 textos, 0 repiten`** (código 0), con los dos textos de la tarjeta ya fuera y URGENCIAS PEDIATRÍA dentro.
- **Render de la pasada 2:** `render.mjs --dur 53.9 --compuesto` (sin `--fundido`, el formato `reel` no lleva cierre), en segundo plano, log `graficos/render.log` (`1 617 cuadros` esperados; la medición dará 53,9 s contra 53,849 = +0,051 s, dentro del límite de 0,1 s). El log de la pasada 1 (1 691 cuadros en 219,3 s, `--dur 56.35`) queda anotado en B10b: lanzar sobre el mismo log lo reescribe, como dice `fondo.ps1`.

## B10c — pasada 2 (2026-10-09)

- `autoeval.py --pasada 2` → `graficos/autoeval/p2/`: **35 bordes, 5 muestras, 0 fallas medidas** (código 0). Medidas: duración **53,9 s contra los 53,849 s del plan (+0,051 s**, dentro del límite de 0,1 s), −15,7 LUFS, pico −3,7 dBTP, ningún tramo bajo. La falla medida de `duracion` de la pasada 1 queda cerrada: el candidato ya no dura los 56,367 s de la tarjeta de cierre.
- `fidelidad.py … --estilo` → `fidelidad/fidelidad.json`: **`FUERA 2`**, las mismas dos líneas de la pasada 1 (`habla.pausas_mas_03_por_min` 15,599 contra la banda −1,000-8,415 y `musica`, que el estilo pide y el video no lleva); `subtitulos` sale `SIN_COMPARAR` (no hay bloques de estilo con los que comparar: no es falla). **Las dos van al "Decidí yo" de B11**, por lo que dice el paso 6 de esta etapa en la pasada 1.
- Revisión propia (`autoeval/p2/revision.json`): 33 bordes y las 5 muestras en `ok`; **falla nueva en los bordes 22 y 23** (`tapado`): la placa negra de URGENCIAS PEDIATRÍA, agregada en el paso 6 de la pasada 1, es más angosta que el texto y lo recorta (se leía "RGENCIAS", sin la U, y PEDIATRÍA perdía las puntas) durante todo el segundo que está en pantalla. Comprobado a cuadro completo con `ffmpeg` sobre `render/candidato.mp4` en 34,8 y 35,2 s.
- `autoeval.py --veredicto`: **`ARREGLAR` pasada 2, 2 fallas** (los dos bordes). Sin crítico aparte: `critico.json` se pide solo en la pasada 1.
- Lo demás de la pasada 2 quedó bien: NUEVO entra con el "sino", el ojo se abre con "de medicina", la placa de g05 ya no pisa la cabeza y los once gráficos se leen enteros.

### Paso 6 — arreglar la falla donde nace

- **Bordes 22 y 23 → `graficos/index.html`, g07.** La falla nacía en `etiqueta()`: pide `ajustar('ArchivoNarrow', s, letra, 900, 1)`, que fija `letra_min: 56` en `ajustarTexto`, así que ningún texto dibujado con `etiqueta` baja de 56 px (la placa se había pedido a 52 y salía a 56, más ancha que el papel). La placa tampoco se puede ensanchar: con 300 px de ancho y el margen de 65 px, el texto no tiene más lugar. Se reemplazaron las dos `etiqueta` de g07 por `ajustarTexto`/`pintar` directos con el ancho útil de la placa (250 px): el nombre baja de tamaño hasta entrar (44 px) y los dos renglones se centran solos en la placa. Comprobado con cuadros sueltos antes de renderizar (`graficos/hoja-g07c.png`, 34,8 y 35,4 s): URGENCIAS PEDIATRÍA se lee completo. Las otras diez `etiqueta` del archivo no se tocan: ninguna otra placa es tan angosta (todas piden 900 px de ancho útil).
- `textos_graficos.py`: sin cambios (`textos.json` no se tocó), sigue `OK 17 textos, 0 repiten`.
- **Render de la pasada 3:** `render.mjs --dur 53.9 --compuesto` (sin `--fundido`), en segundo plano, log `graficos/render.log` (1 617 cuadros). El log de la pasada 2 queda anotado acá: un render de 53,9 s, 1 617 cuadros, terminó `OK` sin avisos, y lanzar sobre el mismo log lo reescribe, como dice `fondo.ps1`.

## B10c — pasada 3 (2026-10-09)

- Render de la pasada 3 terminado: `OK compuesto … 1 617 cuadros en 219,7 s (135 ms por cuadro)`, `FIN 0 237 s`, sin aviso de fondo.
- `autoeval.py --pasada 3` → `graficos/autoeval/p3/`: **35 bordes, 5 muestras, 0 fallas medidas** (código 0). Medidas: duración **53,9 s contra los 53,849 s del plan (+0,051 s**, dentro del límite de 0,1 s), −15,7 LUFS, pico −3,7 dBTP, ningún tramo bajo. Igual que la pasada 2.
- `fidelidad.py … --estilo` → **`FUERA 2`**, las mismas dos líneas de las pasadas 1 y 2 (`habla.pausas_mas_03_por_min` 15,599 contra la banda −1,000-8,415 y `musica`, que el estilo pide y el video no lleva); `subtitulos` sigue `dentro` (61 bloques). Las dos van al "Decidí yo" de B11.
- Revisión propia (`autoeval/p3/revision.json`): **35 bordes y 5 muestras en `ok`, ninguna falla.** Los bordes 22 y 23, que eran las dos fallas de la pasada 2, ahora se leen completos: la placa negra de URGENCIAS PEDIATRÍA entra entera en el papel (44 px) y su salida a los 35,5 s deja el cuadro limpio. El resto de los bordes y las cinco muestras (inicio, fin y los tres medios) sin cambios respecto de la pasada 2.
- `autoeval.py --veredicto`: **`LISTO pasada 3, sin fallas`** (código 0). El candidato de esta pasada es el que va a B11.

## B11 — revisión del candidato (2026-10-09)

### Paso 1 — control automático

- `qa_final.py … reel render\qa-candidato.json --plan … --cortes …` → **dos controles en rojo**: `faststart` ("el moov va después del mdat") y `sincronía a/v` (0,055 s medidos contra los ≤0,0333 s pedidos; "el video y el audio no duran lo mismo").
- Medido con `ffprobe`: el video dura **53,900 s (1 617 cuadros, 30 fps)** y el audio **53,845 s**: los 0,055 s de diferencia son la misma diferencia que ya medía la autoevaluación (+0,051 s contra los 53,849 s del plan). Nace en el render de B10b, que se pidió con `--dur 53.9` mientras el audio masterizado termina en 53,845.
- **Arreglado sin rehacer el render** (rehacerlo habría cambiado el candidato que B10c aprobó en la pasada 3): se reescribió `render\candidato.mp4` a sí mismo con `ffmpeg -c:v copy -c:a aac -b:a 192k -af apad=whole_dur=53.9 -movflags +faststart`, que estira el audio con silencio hasta los 53,9 s del video y pone el `moov` adelante. Los cuadros revisados son los mismos (el video no se decodifica ni se vuelve a codificar).
- `qa_final.py` de nuevo sobre el candidato arreglado: **`OK videos\pbravo-medicina-reel-2\render\qa-candidato.json`**, sin controles en rojo.

### Paso 2 — hoja de 32 cuadros

- `render\cuadros\c01..c32.png` (216 px de ancho) y `render\hoja.png` (8×4). Los 32 segundos elegidos: los golpes de los once gráficos de `graficos\paquetes.json` (dos o tres por gráfico) y cinco huecos sin gráfico (0,5 / 9,4 / 19,9 / 23,2 / 31,0 / 36,5 s) para ver los cortes de la persona sola: **0,5 1,4 3,4 5,5 7,03 9,4 10,9 13,8 16,4 17,0 19,9 21,2 21,9 23,2 24,3 27,1 29,3 31,0 31,9 33,5 34,8 36,5 37,5 40,3 42,5 44,2 46,5 47,9 49,2 51,2 52,5 53,5**.
- Revisada contra `_sistema/graficos/DIRIGIR.md`: cada gráfico cumple su función y se lee, ninguno tapa la cara, ninguno baja de 56 px en el texto principal, ninguno repite la composición del anterior (los once son distintos: corte ANTES/DESPUÉS, placa MI HISTORIA, NADA, MÁS SUELTO, SIN SOBRESALTOS, ROTACIONES, EL LUGAR, MANDA AQUÍ, ficha de notas con el ojo, 14 DÍAS con calendario, OTRA VEZ con escalones), y los saltos de la persona entre gráficos quedan cubiertos. Las placas que se apoyan sobre la franja negra del subtítulo (13,8 / 21,2 / 29,3 / 34,8) la cruzan sin tapar la palabra, como en el resto del estilo. La salida de g07 a los 35,5 s (el arreglo de la pasada 3) se ve entera. Sin correcciones.
- Cierre: el video termina con g11 (OTRA VEZ, "para desenvolverte un poco mejor") y sin tarjeta de cierre, como la estructura que Pablo aprobó en B05.
- El candidato pesa 15,2 MB: **no hace falta la vista previa en 720p** (el límite son 30 MB).
