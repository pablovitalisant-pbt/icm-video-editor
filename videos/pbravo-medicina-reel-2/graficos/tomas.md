# tomas.md — el plan gráfico de `pbravo-medicina-reel-2`

Estilo de gráficos: **collage-mixto** (papel pegado, ventana rasgada, tinta a mano, trama de imprenta).
Estilo de edición: **reels-modernos-2026**, formato `reel`. Sin marca: ninguna pieza nombra dueño, sitio ni logo.
Duración: 53,849 s hablados (11 gráficos) + 2,5 s de tarjeta final sin voz = **56,35 s**.

## Lo que se repite en todas las tomas

- **Papel**: `PAPEL #F1EDE6` con grano fino y manchas de tinta claras, siempre debajo de todo. Nunca se ve un fondo limpio de video a pantalla completa.
- **La persona**: recortada con `persona(t)` (A-044) y pegada dentro de **una ventana rasgada** de borde de papel `#FFFDF8` 12 px y sombra dura (12 px a la derecha, 16 abajo). Entra girada y se posa con `jugueton`. La cara nunca se tapa: en todas las tomas los ojos caen entre la mitad de arriba de la ventana y la boca queda muy por encima de la banda de tinta.
- **Banda de tinta**: en todas las tomas con subtítulos se pega, **encima de la persona**, una tira rasgada de tinta `#0D0D0D` de borde a borde (x 60–1020, alto ≈ 200 px) a la altura del pie. Cumple dos cosas: da el pie oscuro que el estilo de gráficos necesita para cerrar abajo, y hace legible el subtítulo blanco del estilo de edición (`caja: null`, `contorno: null`, sombra 0,85). **Ninguna pieza y ningún texto legible baja de y = 1010.**
- **Subtítulos**: se dibujan los últimos, cada cuadro, con `_sistema/motor/subtitulos.mjs`. **Altura `y` = 1190 en todas las tomas** (el `centro_y_completa` del estilo): la boca de la persona queda entre y = 610 y y = 860 según la ventana de cada toma, siempre muy por encima de la banda (1085–1285), y el subtítulo nunca cae sobre ella. No hay tomas sin subtítulo salvo la tarjeta final (53,849 s en adelante), que no tiene bloques.
- **Textos legibles**: solo entre x 65–1015 e y 269–1010. Titulares en Hanken Grotesk 900 (1–2 palabras, una sola en `ROJO #E61316` cuando la pieza la lleva); etiquetas en Archivo Narrow 700 versal, con tracking ancho. Nada por debajo de 56 px.
- **Trama de imprenta** sobre toda zona oscura de la foto o del recorte, y como material propio donde hace falta.
- **Nada entra con fundido**: todo entra girado y se posa con resorte `jugueton` (o `pesado` en el sello de g08).

## Los huecos (sin gráfico)

| Tramo | Segundos | Qué se ve | Por qué |
|---|---|---|---|
| g01→g02 | 4,30–4,62 | papel + persona + banda + subtítulo | respiro después del gancho |
| g02→g03 | 8,03–10,81 | igual | el tramo 2 cierra la promesa; el siguiente gráfico arranca con la palabra |
| g04→g05 | 18,86–21,08 | igual | dos segundos y medio de solo persona hablando (el tema cambia) |
| g05→g06 | 22,30–24,12 | igual | respiro antes del gráfico más largo |
| g06→g07 | 30,24–31,80 | igual | el cierre en "hacer varios procedimientos" ya se dijo |
| **n8** | **35,60–37,13** | igual | **B06 lo dejó sin gráfico a propósito**: la revelación ya cerró; el corte cambia de encuadre y la sola persona sostiene el puente |
| g07→g08 | 37,13–37,43 | igual | 0,3 s de empalme |
| g08→g09 | 39,90–40,28 | igual | 0,4 s de empalme |
| g11→tarjeta | 53,849 | pasa a la tarjeta final | fin del habla |

## g01 — HOOK (0,00–4,30) · "un parteaguas"

**Función**: sustituir lo invisible — que eso fue un antes y un después.
**Sin sonido se entiende**: el cuadro está partido en dos por un tajo de tinta y cada lado está rotulado.
**Composición**: un tajo vertical de tinta cruza el cuadro entero y lo parte. Arriba a la izquierda "ANTES" (etiqueta Archivo Narrow); arriba a la derecha "DESPUÉS" (titular Hanken 900 en tinta, con el tajo en `ROJO` al costado). Abajo, a la derecha, la persona en su ventana rasgada (cx 660, cy 1150, 620 × 1500, escala 0,80).
**Entradas y salidas**: (1,364 "parte") baja el tajo, girado, y se posa; (1,812 "aguas") el tajo se cierra y del lado izquierdo se posa una ventana rasgada con tres cuadritos ocre apenas visibles (lo de antes); (3,388 "exiges") el lado derecho se llena con cinco cuadritos de tinta y rojo apilados, cada uno con su resorte escalonado, y un trazo a mano alzada cierra el borde del tajo.
**Subtítulo**: y = 1190.

## g02 — PROMESA (4,62–8,03) · "una anécdota que me gustaría compartirles"

**Función**: segmentar el contenido — empieza una historia y es para quien mira.
**Sin sonido se entiende**: se abrió un cuadernillo de papel con un titular y una etiqueta dirigida al que mira.
**Composición**: dos hojas rasgadas enfrentadas, giradas en diagonal (no hay dos tomas con el mismo reparto: acá el papel va a la izquierda y la persona a la derecha, abajo). Hoja izquierda (cx 300, cy 900) con el titular "MI HISTORIA"; abajo de ese titular, la etiqueta "PARA TI". La persona en ventana rasgada a la derecha (cx 700, cy 1180, 700 × 1350, escala 0,78).
**Entradas y salidas**: (4,625 "anécdota") el cuadernillo se abre: las dos hojas se posan giradas y el titular cae; (7,03 "compartirles") entra una etiqueta de papel con "PARA TI" y un trazo a mano alzada con punta hacia quien mira.
**Subtítulo**: y = 1190.

## g03 — CONTEXTO (10,81–15,95) · "ya lo viste como estudiante de medicina"

**Función**: sustituir lo invisible — lo desconocido deja de serlo.
**Sin sonido se entiende**: un ojo dibujado se abre del todo y un bloque amarillo dice que no hay nada nuevo.
**Composición**: arriba, ocupando el ancho, un **ojo a mano alzada** grande (centro 540, 430); abajo a la derecha un bloque amarillo rasgado con el titular "NADA" / "NUEVO" en dos renglones (cx 780, cy 760, 460 × 300); abajo a la izquierda la persona (cx 380, cy 1250, 660 × 1400, escala 0,80).
**Entradas y salidas**: (10,813 "desconocidas") el ojo aparece **cerrado** (un solo trazo a mano alzada) y el bloque amarillo se posa con "NADA"; (13,816 "medicina") entra una astilla de papel con una cruz dibujada, pegada sobre el borde del bloque, medio afuera; (14,448 "viste") el ojo **se abre** (iris, cejas y pestañas con el mismo resorte) y cae "NUEVO" con un trazo `ROJO` debajo.
**Subtítulo**: y = 1190.

## g04 — CONTEXTO (16,30–18,86) · "eso te genera confianza"

**Función**: sustituir lo invisible — la confianza se convierte en soltura.
**Sin sonido se entiende**: una línea temblorosa se endereza.
**Composición**: una tira de papel rasgada cruza el tercio de arriba con el titular "MÁS SUELTO" (cx 340, cy 620). La persona abajo a la derecha (cx 720, cy 1220, 700 × 1360, escala 0,80). Sobre la esquina de la tira, medio afuera, un recorte ocre con una mano dibujada.
**Entradas y salidas**: (16,369 "confianza") la tira se posa girada con el titular, y **debajo** aparece un trazo a mano alzada **tembloroso** (amplitud grande); (16,965 "desenvolves") el trazo se vuelve limpio —el mismo camino, amplitud mínima— y el recorte de la mano se posa sobre la esquina.
**Subtítulo**: y = 1190.

## g05 — CONTEXTO (21,08–22,30) · "todo iba muy bien"

**Función**: sustituir lo invisible — la rotación arrancaba sin sobresaltos.
**Sin sonido se entiende**: algo que entró torcido se acomoda y queda derecho.
**Composición**: a la izquierda, una tira rasgada con el titular "SIN" / "SOBRESALTOS" en dos renglones y un nivel dibujado a mano adentro (cx 300, cy 700, 460 × 420). La persona a la derecha (cx 730, cy 1280, 700 × 1300, escala 0,80).
**Entradas y salidas**: (21,177 "todo") la tira entra girada −5° con el nivel desnivelado; (21,857 "bien") la tira **se endereza** (el giro vuelve a 0 con `jugueton`), el nivel se aplana y el trazo del borde se completa. Sale con el corte, sin fundido.
**Subtítulo**: y = 1190.

## g06 — CONTEXTO (24,12–30,24) · las especialidades por las que ya pasó

**Función**: contextualización rápida — antes de esta rotación ya había recorrido varias.
**Sin sonido se entiende**: un camino punteado con tres paradas marcadas, cada una con su dibujo.
**Composición**: un **camino punteado** a mano alzada cruza la mitad de arriba de izquierda a derecha; sobre él, tres marcas y tres tarjetas rasgadas: (a) corazón dibujado en papel amarillo, (b) cruz dibujada en ocre, (c) instrumento dibujado en azul, la tercera ya en la banda de arriba a la derecha. Titular "ROTACIONES" abajo a la derecha del camino (cx 830, cy 700). Etiqueta "PRÁCTICA REAL" `ROJO` debajo. La persona abajo a la izquierda (cx 340, cy 1260, 640 × 1360, escala 0,80).
**Entradas y salidas**: (24,217 "especialidades") el camino se dibuja solo (el trazo avanza) y cae el titular; (26,064 "cardiología") se posa la tarjeta del corazón en la primera parada; (27,127 "urgencias") se posa la de la cruz en la segunda; (29,281 "procedimientos") se posa la del instrumento en la tercera y entra "PRÁCTICA REAL" con un trazo a mano alzada. Cada tarjeta entra girada y se posa con `jugueton`.
**Subtítulo**: y = 1190.

## g07 — REVELACION (31,80–35,60) · "mi última rotación fue urgencias pediatría"

**Función**: segmentar el contenido — cuál fue la última rotación (el nombre lo dice la voz).
**Sin sonido se entiende**: una tarjeta grande entra y dice que acá pasa todo lo que sigue.
**Composición**: una **tarjeta grande rasgada** (papel con sombra dura) entra desde la derecha y se queda con el titular "EL" / "LUGAR" (cx 740, y 700 / 840); una etiqueta "DESDE AQUÍ" abajo; un trazo a mano alzada de punta hacia abajo. La persona abajo a la izquierda, más chica que en las otras tomas (cx 300, cy 1270, 600 × 1340, escala 0,78).
**Entradas y salidas**: (31,896 "rotación") la tarjeta entra desde la derecha girada y se posa con "EL"; (33,441 "pediatría") cae "LUGAR", entra "DESDE AQUÍ", se completa el trazo y un recorte con un estetoscopio dibujado se pega sobre el borde de abajo de la tarjeta, medio afuera.
**Subtítulo**: y = 1190.

## g08 — CONTEXTO (37,43–39,90) · "nos dice la médico adscrito"

**Función**: contextualización rápida — quién da la orden.
**Sin sonido se entiende**: un sello entra de golpe y una flecha a mano alzada señala a la que manda.
**Composición**: arriba a la derecha, una **etiqueta-sello** rasgada con el titular "MANDA" (`ROJO`) + "AQUÍ" (tinta) en un renglón (cx 700, y 620); de ella sale un trazo a mano alzada con punta hacia la ventana de la persona, abajo a la izquierda (cx 400, cy 1300, 700 × 1300, escala 0,78).
**Entradas y salidas**: (37,43 "médico") la etiqueta entra girada −8° y se posa con `pesado` y cae "MANDA"; (37,71 "adscrito") cae "AQUÍ" y el trazo con punta se dibuja hacia la persona.
**Subtítulo**: y = 1190.

## g09 — GIRO (40,28–46,08) · las notas, los pacientes y la supervisión

**Función**: sustituir lo invisible — qué le dejaron hacer y con qué condición.
**Sin sonido se entiende**: una hoja clínica escrita a mano, una tarjeta con un trazo de corazón, y un ojo dibujado que mira desde arriba.
**Composición**: arriba a la derecha, la **hoja clínica** rasgada con renglones y garabatos a mano alzada (cx 780, cy 460, 420 × 360); pegada sobre su esquina, medio afuera, la **tarjeta del electro** con el trazo dibujado (cx 800, cy 700, 300 × 200). Una tira de papel rasgada cruza el pie por encima de la persona con el titular "ALGUIEN MIRANDO" en un renglón (cx 540, y 960) y **la letra O de MIRANDO es el hueco** donde va un ojo dibujado. La persona abajo a la izquierda (cx 320, cy 1270, 620 × 1340, escala 0,78); sobre su ventana, un arco a mano alzada con un ojo en la cima.
**Entradas y salidas**: (40,282 "notas") se posa la hoja clínica y sus renglones se escriben solos (el trazo avanza); (42,492 "pacientes") se pega la tarjeta del electro sobre la esquina; (44,169 "supervisión") entra la tira con "ALGUIEN MIRANDO", el ojo del hueco se abre y el arco con el ojo se dibuja encima de la ventana de la persona.
**Subtítulo**: y = 1190.

## g10 — PAYOFF (46,43–50,79) · las dos semanas

**Función**: sustituir lo invisible — cuánto duró y a qué volvía después.
**Sin sonido se entiende**: catorce cuadraditos que caen uno por uno cuentan los días; una casa dibujada a mano dice a dónde volvía.
**Composición**: a la izquierda, un bloque amarillo rasgado con el titular "14 DÍAS" (cx 340, cy 480, 460 × 280); debajo, una **cuadrícula de catorce cuadraditos** de papel que van cayendo (5 × 3, x 80–578, y 660–950); abajo a la izquierda, sobre la última fila, una **casa dibujada a mano alzada** con una ventana amarilla. La persona a la derecha (cx 830, cy 1250, 620 × 1400, escala 0,72).
**Entradas y salidas**: (46,434 "semanas") cae el bloque con "14 DÍAS" y los cuadraditos empiezan a caer, escalonados por un resorte cada uno; (47,87 "pediatría") se pega una etiqueta rasgada con un estetoscopio dibujado sobre la esquina del bloque, medio afuera; (49,126 "casa") se posa la casa dibujada sobre la última fila de cuadraditos y su trazo se completa.
**Subtítulo**: y = 1190.

## g11 — CIERRE (51,14–53,849) · "día con día"

**Función**: sustituir lo invisible — la repetición es lo que lo hizo crecer.
**Sin sonido se entiende**: cuadraditos iguales suben uno detrás del otro y un trazo sube con ellos.
**Composición**: a la izquierda, una tira rasgada con el titular "OTRA" / "VEZ" (`VEZ` en `ROJO`) (cx 320, y 460 / 570); debajo, tres cuadraditos de papel iguales en escalera, subiendo hacia la derecha, con un trazo a mano alzada que los atraviesa. La persona a la derecha (cx 700, cy 1270, 700 × 1340, escala 0,78).
**Entradas y salidas**: (51,14 "día") se posa la tira con "OTRA" y cae el primer cuadradito; (51,551 "día") cae el segundo y el tercero, el trazo sube y se completa, y cae "VEZ" en `ROJO`. El corte a la tarjeta final es duro, sin fundido.
**Subtítulo**: y = 1190.

## Tarjeta final (53,849–56,35) · "SÍGUEME PARA MÁS DE MEDICINA"

No es un gráfico de B06 (no tiene palabras habladas: viene de `sin_voz` de `script-lock.json`), así que no tiene golpes: **entra 0,05 s después del último bloque y se queda hasta el final**.
**Función**: pedir el seguimiento, que es el único texto que no dice el hablante en todo el reel.
**Sin sonido se entiende**: una tarjeta grande de papel dice qué hacer.
**Composición**: solo papel, sin persona (el material se termina en 53,85 s) y sin subtítulos. En el medio, una tarjeta rasgada grande con el titular "SÍGUEME" (Hanken 900, ≈ 200 px) y, abajo, la etiqueta "PARA MÁS DE MEDICINA" (Archivo Narrow 700); un trazo a mano alzada con punta hacia la derecha debajo del titular; dos recortes pegados sobre los bordes de la tarjeta, medio afuera: un trozo de bloque amarillo (arriba a la izquierda) y un recorte ocre con un pulgar dibujado (abajo a la derecha). Nada nombra dueño, sitio ni logo (sin marca, A-044).
**Entradas**: la tarjeta entra girada −4° a los 53,90 s y se posa con `jugueton`; el titular cae con ella; los dos recortes se posan 0,15 s después. No hay salida: el reel termina acá (el formato `reel` del estilo no lleva fundido, y el material no lo trae).
