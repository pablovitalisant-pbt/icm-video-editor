# EDITING_STYLE — Reels Modernos 2026

Cómo se edita un video con el estilo "Reels Modernos 2026". Gramática sacada de las 7 referencias de `estilo.md` (análisis en `referencias/<id>/analisis/`: `reference-visual.json`, `reference-audio.json`, `reference-narrative.json`); números de `medidas.json`. Identidad de marca en `marcas/servicios-digitales-pbt/marca.json` (A-011). Formatos: reel (`_sistema/formatos/reel.md`); largo, cuando exista (A-013).

Cómo leer las reglas:
- Son generales y condicionales: "cuando pasa X, se hace Y". Nada se agrega "porque sí": cada cambio de imagen, texto o sonido cumple una función (v2 §33.4).
- La estructura del video NO sale de aquí: la decide B05 con el raw (A-015). Aquí está cómo se edita cada tipo de tramo cuando aparece.
- Entre corchetes, el ejemplo de una referencia en segundos, para contrastar la regla con un caso real.
- Los tamaños en píxeles marcados "(ajustar en el primer render)" son la traducción inicial a 1080 × 1920 y se corrigen con lo que se mida en B12.

## 0. Ajustes de Pablo (mandan sobre las referencias)

Pedidos por Pablo al revisar los 6 reels del 2026-10-12 (`ajustes.md`). Donde una sección de abajo diga otra cosa, manda esto.

- **Pantalla dividida en dos mitades, nunca la persona en una ventana.** Cuando hay gráfico, el cuadro se parte en dos: arriba el gráfico animado (fondo del estilo de gráficos, y 0-900, contenido en y 280-820) y abajo la persona con su fondo real, de borde a borde (y 900-1920, recorte 1:1 del material apaisado, cabeza justo bajo la línea de corte, ojos ~y 1180). Prohibido encerrar a la persona en un recuadro, tarjeta o ventana flotante. **Sin línea divisoria:** el gráfico y la persona se tocan directo, sin raya, barra ni trazo que marque la división (pedido de Pablo, 2026-10-12: se notaba sobre todo cuando la cabeza pasa a la mitad de arriba).
- **La cabeza se sale de su mitad, a veces.** En uno de cada tres gráficos la persona se acerca (~1,25x) y la cabeza sube ~170 px por encima de la línea de corte, sobre el gráfico: se dibuja con el recorte de silueta (`recorte.py`), solo la parte de la persona que pasa la línea. Ese gráfico deja libre su franja de abajo (contenido en y 280-700).
- **Fondos claros.** Los gráficos van sobre fondo claro (blanco roto, crema o un color casi blanco del estilo de gráficos); el texto en un color oscuro o de acento que contraste. Nada de fondos oscuros a pantalla completa.
- **Subtítulos grandes y en negrita, de un color que resalte:** Hanken Grotesk 900, ~92 px, amarillo #FFE600 con contorno negro de 10 px; la palabra fuerte en blanco. Hasta 3 palabras por vez. Con pantalla dividida van sobre la línea de corte (centro y 900); con la persona a pantalla completa, en y ~1180.
- **Color de la persona: el mismo del video largo aprobado** (estilo `alex-hormozi`, §15): luma 0,46, contraste 0,82, saturación 0,44, temperatura 0,0, tinte −0,03, fuerza 1,0. Fresco, vibrante y luminoso.
- **Cada texto se queda hasta que se pueda leer.** El último texto de un gráfico queda al menos 2,0 s en pantalla antes de que el gráfico se vaya; ningún texto dura menos de ~1,2 s solo. Si el gráfico siguiente llega antes, se pasa de un gráfico al otro sin volver a la persona entera. En un catálogo (ítems seguidos a menos de 1,2 s) los anteriores quedan visibles en lista. El texto dice lo mismo que la voz en ese momento.
- **Efectos de sonido sí:** un `whoosh` cuando entra cada gráfico (pantalla dividida), un `pop` suave por cada texto que entra, `click` por ítem de un catálogo, `golpe_grave` al abrir el gancho y `ding` en el remate o el CTA. Todos bajo la voz (niveles en `style-system.json`).

## 1. Identidad visual

- Base: una sola filmación, cámara fija, la persona hablando a cámara sobre su fondo real, plano medio o medio corto, con luz y color naturales (sin looks ni filtros) [las 7: cámara fija, sin cambios de ángulo; jack 0-38 s].
- Sobre esa base, tarjetas y lienzos de color plano con texto grande: el contenido va arriba y la persona queda recortada al pie [duncan lienzo crema ocupa los 4/5 de arriba, persona al pie; jack un lienzo de color distinto por bloque].
- Un solo acento de énfasis por pantalla, en la palabra fuerte del subtítulo o del título: `acento_principal` #F26522 (naranja). En las 7 el acento es un color saturado y único por cuadro, y en 4 de 7 es un naranja casi igual al de la marca [jay #E07B39, 5,7-8,7 s; neil #E8590C, 11,7 s; brock #E8500F, 6,4 s; nick #F2541B, 2,0 s].
- Fondos de contenido: claro (`fondo_claro` #F9F9F9 → el crema hueso de las referencias, #F2EDE6 / #EDE9DE) para tarjetas y capturas [duncan lienzo #EDE9DE; nick lienzo #F2EDE6]; oscuro (`fondo_oscuro` #111111) solo para las tarjetas de dato y la píldora del subtítulo [jay píldora #2B2B2B, 5,7 s; neil tarjeta de ronda #1A1208, 11,7 s].
- Tipografías de marca: Archivo Narrow 700 en MAYÚSCULAS para lo grande (palabra fuerte, títulos de tarjeta, cifras); Hanken Grotesk 400/700 para el subtítulo y los textos chicos. La mezcla de una sans pesada con una serif en cursiva dentro de la misma frase que usan bart, duncan y nick es un look: la decide el estilo de gráficos (A-022); este estilo solo pide que la palabra fuerte se destaque.
- Sin marca de agua permanente [ninguna de las 7 la tiene]. El logo aparece una vez y crece de golpe en ~2 cuadros cuando se nombra la marca [bart: el logo Ae aparece de golpe].

## 2. Ritmo

- Cambio de imagen = corte, jump cut de recorte, cambio de subtítulo, entrada o salida de tarjeta o captura.
- Valor a buscar: un cambio cada ~1,2 s y ~4,5 palabras por plano (`ritmo.s_por_cambio` 1,04-2,89 s, mediana 1,24; `ritmo.palabras_por_plano` 3,75-9,46, mediana 4,50). En cambios por minuto: 20,0-55,6, mediana 46,4 (`ritmo.cambios_por_min`).
- Tramo lento para el tramo en que se lee un dato o una captura: hasta ~2,9 s por cambio y 9,5 palabras por plano [neil 18,0-24,6 s, la segunda ronda, 3,3 s por cambio].
- En ningún momento el video se queda quieto: 0 % de tiempo sin cambio en 6 de 7 referencias [bart 1,6 %, neil 3,0 %].
- Reel: todo el video usa la densidad de arriba de punta a punta (perfil reel: un Reel es todo arranque).
- Dónde cae el cambio: en el inicio de la palabra que carga la idea, dentro de ±0,2 s [jack 1,568 s, con la palabra "deletes"; mediana de sincronía +0 ms en jack, −67 ms en neil, −100 ms en brock]. No manda la puntuación: el corte sigue la palabra, no el punto [nick 4,8 s "All I did was describe"].
- Palabras enfatizadas: ~1 de cada 4 cambios cae en una (`ritmo.cambios_en_enfasis_pct` 17,65-40,74, mediana 27,78).
- Pausas: se cortan las de más de ~0,2 s entre palabras (`habla.pausa_p90_s` 0,1-0,2 s, mediana 0,2; `habla.pausa_mediana_s` 0-0,1). Se dejan unas 4 pausas largas de más de 0,3 s por minuto para separar ideas (`habla.pausas_mas_03_por_min` 0-7,4, mediana 4,4).

## 3. Tratamiento por función narrativa (A-015)

Se aplica a cada tramo que B05 marque con su función. Si la función no está en el video, su regla no se usa. Son las funciones que aparecen en las 7 referencias.

| Función | Cómo se edita |
|---|---|
| HOOK | Densidad máxima desde el primer cuadro: uno o dos cambios en los primeros 2 s y el subtítulo lleno desde la primera palabra [nick 0-2,0 s: 7 cortes en 4,8 s]. Si se dice un resultado, la tarjeta del tema entra de golpe con el nombre tachado o el número [nick "Paid booking tools" con Paid tachado; neil la cifra 2.731 al 9 s]. Tarjeta a pantalla completa con corte seco para despejar lo que NO hace falta [brock 2,5-4,8 s "WITHOUT A CAMERA"]. Golpe grave al abrir [neil 1,8 s; brock 0,1 s]. |
| PRUEBA (cifras, autoridad) | Cada cifra = una tarjeta de dato: cifra o resultado en grande, con la etiqueta en `acento_principal`; si es un ranking, tarjeta casi negra con el rótulo de la ronda en naranja [neil "Round 01 Open Rate" 11,7 s; 18,0 s; 24,6 s]. |
| PROMESA / loop abierto | La frase que abre el loop se dice con un cambio de recorte encima y la palabra fuerte en el subtítulo; el objeto o el nombre entra en tarjeta 1-2 s después [nick el nombre con el concepto a los 4,8 s]. |
| CONTEXTO, PROBLEMA | Lienzo de color a pantalla completa, sin persona, con el texto en el medio y margen amplio [brock 8,4-15,6 s; nick]. |
| DEMOSTRACION (uso, pasos) | Captura de la pantalla o del producto en tarjeta clara que ocupa arriba (panel), con la persona recortada al pie; el contenido de la captura se enfoca y sube al entrar [neil 11,7-33,4 s; duncan 1,0-22,0 s]. La captura queda mientras se habla de ella y se cambia con el corte. |
| CONTRASTE / negación | Dos columnas o dos paneles comparados con "VS" en el medio, o la palabra tachada [neil "a mailing tool VS a messaging system"; nick "Paid" tachado]. |
| MATIZ (objeción) | Racha de tarjetas iguales, una por ítem, con click por ítem [brock 21,0-26,3 s: 5 cortes y 5 clicks en la grilla de avatares]. |
| REVELACION / concepto con nombre | El nombre en palabra grande (sans pesada o serif cursiva) sobre lienzo, de golpe, 1-3 s [nick "ONE SHOT PROMPT"; duncan el título mixto 1,5-2,5 s]. |
| CTA | La persona a cámara con el subtítulo; no cambia el ritmo. Rótulo de enlace en caja `acento_principal` solo si hay enlace [no observado en 4 de 7: piden comentar o suscribirse]. |
| PAYOFF | Frase final en palabra grande sobre lienzo, sola sobre fondo vacío, 1-2 s [nick la última palabra en serif cursiva; brock 26,3-28,4 s]. |

## 4. Reglas de edición

- Cortar en el inicio de la idea nueva, en el inicio de la palabra (sección 2).
- Con una sola cámara (lo que hacen las 7), el reencuadre se hace con el recorte: plano completo ↔ plano cerrado, corte seco, sin animación [jack 1,568 s; bart el jump cut de acercamiento en la cámara]. Nunca dos reencuadres seguidos en el mismo sentido.
- Zoom animado de énfasis: ninguna de las 7 lo mide; no se usa (sección 17).
- Siempre se vuelve a la persona después de una tarjeta o captura: los bloques de gráfico duran 1-4 s y terminan en la persona [brock 1,5-2,5 s por tarjeta con vuelta a la persona; jack tarjetas de 1-3 s].
- B-roll: cuando se habla de algo que se puede mostrar. Prioridad: material del raw → material autorizado → generado (v2 §43). El b-roll de producto con cámara en mano conserva su movimiento [brock 18-20 s].
- Capturas y ventanas: quedan en pantalla con deriva lenta; cuando una ventana se va, sale con un desenfoque corto [jay "la ventana se va con desenfoque", 3 veces en 32 s].
- Silencios: se cortan las pausas de más de ~0,2 s entre palabras; se dejan unas 4 pausas de más de 0,3 s por minuto entre ideas (sección 2).

## 5. Frases clave (subtítulos continuos)

- **Sí hay subtítulos continuos: los 7 escriben todo lo que se dice, de punta a punta** [bart 0-32 s; duncan 0-38 s "de punta a punta"; neil, jack, brock y nick igual].
- Cantidad: 1 a 5 palabras por vez (`palabras_max` 5; mediana ~3). bart 2-4, duncan 1-4, jay 3-6, neil 2-5, jack 2, brock 1-3, nick 1-3.
- Cuándo cambian: en 6 de 7 crecen palabra por palabra, cada una en el momento en que se dice, y la línea entera se reemplaza cuando cambia la frase [duncan "palabra por palabra, en el momento en que se dice"; jack 4,271 s]. La excepción es bart: el bloque cambia entero de golpe en el corte, nunca palabra por palabra [bart, durante todo el video].
- Forma: una sola línea al pie, centrada, sobre la persona. Blanco con sombra marcada en 5 de 7 [duncan "sombra marcada"; brock "sombra dura"]; la palabra fuerte va en otro color o en negrita: en `acento_principal` (naranja) [brock pone "Submagic" en amarillo; nick "on Replit" en naranja con borde claro; jay el sustantivo fuerte en naranja]; en bart y duncan la fuerte va en negrita o la línea entera en cursiva serif [bart cursiva serif; duncan "el sustantivo fuerte va en negrita"].
- Mayúsculas: no, tipo oración en todas; el serif en cursiva de bart y el pie en serif mayúsculas de brock sobre el b-roll son la excepción de una referencia [brock 18-20 s].
- Caja: no hay caja en 6 de 7, solo sombra; jay usa una píldora oscura redondeada con texto blanco [jay 5,7-8,7 s "Mem, which"].
- Altura: al pie del cuadro en las 7 referencias (las referencias son Shorts, donde la parte de abajo está libre). En reel va en la banda y 1000-1240 del perfil, fuera del 35 % de abajo. Alto de letra 60-66 px (ajustar en el primer render) [perfil reel; jack `style-system` del modelo].
- Ancho máximo ~900 px; nunca más de 2-3 palabras por línea (ajustar en el primer render).

## 6. Texto en pantalla (distinto de los subtítulos, C-4)

- Título de bloque: dos líneas, la chica en mayúsculas arriba y la grande con la palabra fuerte en sans pesada; entra con el bloque, con un deslizamiento corto [jay "Claude Mem", "Find Skills", "AnyDoc" arriba].
- Tarjeta de título con lo que NO hace falta: lienzo de color con el texto en mayúsculas dentro de un recuadro claro, 1,5-2,5 s [brock 2,5-4,8 s "WITHOUT A CAMERA"; 4,8-6,2 s "WITHOUT A STUDIO"].
- Rótulo de ronda o de paso: tarjeta casi negra, título en `acento_principal`, un resplandor del mismo color y los productos dibujados abajo [neil "Round 01 Open Rate", 11,7 s].
- Cierre en palabra grande: la frase que remata la idea, sola, sobre lienzo vacío, en serif cursiva o sans pesada, 1-2 s [nick "I DID", "ONE SHOT PROMPT"; brock 26,3 s].
- Palabra tachada: el término que se descarta, tachado en `acento_principal` [nick "Paid", tarjeta del gancho; brock "Paid" en naranja].
- Rótulo de enlace (CTA): si el video lo pide, la caja de la web: fondo `acento_principal`, texto blanco Hanken Grotesk 700 MAYÚSCULAS, radio 4 px [modelo de marca; no observado en las 7].

## 7. Motion graphics y animación

- La tarjeta aparece completa con el corte, nunca se arma de a poco desde vacío [duncan "corte seco del lienzo entero"; brock "entrada: corte seco"]. Duración 1-4 s: 1,5-2,5 s en duncan y brock, 2-4 s en neil, 1-3 s en nick [neil 11,7-33,4 s; nick el video alterna bloques de 1-3 s].
- Lo que sí se arma por partes es lo de adentro: las etiquetas, las filas, las cajas de selección y las palabras de los globos entran de a una, en el momento en que se dicen [jack: 6 piezas que se arman y 2 frases que crecen; bart "las etiquetas y las cajas entran de a una sobre el panel ya puesto"].
- Escalonado de filas o de ítems: uno por vez, en orden [neil "el contenido de adentro se enfoca y sube al entrar"; brock la grilla de avatares entra tarjeta por tarjeta, 23,05-25,80 s].
- Entre tarjeta y tarjeta, vuelta a la persona: nunca dos lienzos seguidos sin que la persona aparezca [brock "vuelta a la persona entre medio"; duncan el cuadro se lee de arriba abajo].
- Tiempos de animación: los del modelo `servicios-digitales-pbt` (asentamiento 0,4 s, pop 0,13 s, escalonado 0,2 s, contador 1,0 s), porque ninguna de las 7 los mide; quedan como valor inicial y se ajustan al ver el primer render.

## 8. Transiciones

- Entre planos: corte seco, siempre. 101 de los 104 cambios con transición anotada son corte seco (`juntar.py` no separó esta clase: se contó sobre los 7 `reference-visual.json`).
- Desenfoque corto (~0,3 s, ajustar en el primer render) solo cuando una ventana o tarjeta de producto se va de la pantalla, nunca entre dos planos de la persona: hasta 3 en un reel de 32 s [jay, 3 veces: 15,0 / 23,8 / 25,8 s].
- Fundido final: no observado en las 7; queda a criterio de B06/B08 (ajustar en el primer render).
- Cantidad: las mismas 20,0-55,6 cambios por minuto de la sección 2, casi todos corte seco [mediana 46,4/min].

## 9. Diseño sonoro

- En 5 de las 7 referencias no hay ningún efecto diseñado: `efectos.por_min` tiene mediana 0 (rango 0-11,92) y los únicos que lo mueven son brock (11,92/min) y neil (3,7/min). El ritmo lo hacen el corte y, en las que llevan, la música [bart, duncan, jay, jack, nick: 0 efectos].
- Cuando el video pasa por una racha de ítems iguales (un catálogo, una grilla, una ronda): un `click` por ítem, cae con el corte [brock 5 clicks en la grilla de avatares, 23,05-25,80 s; neil 1 click en cada ronda, 11,7 / 18,0 / 24,6 s].
- Cuando se abre el gancho o entra un bloque de gráfico grande: un `golpe_grave` (~0,3 s, 20-150 Hz) [neil 1,8-2,9 s; brock 0,1-2,0 s]. Uno por reel.
- Cuando el video cierra el remate o el resultado: un `ding` o un `pop` con la palabra que aparece [neil el dato que cierra la ronda; brock el cierre]. Uso condicional: solo si hay una pieza que aparece y carga la idea.
- Sincronía: el efecto cae con el cambio de imagen, dentro de ±0,1 s [mediana −67 ms en neil, −100 ms en brock].
- Todo efecto va por debajo de la voz (sección 11). No se marca cada corte con un efecto.
- No se usan en este estilo: `drop` (no se midió ninguno), `teclado`, `obturador`, `magia`, `riser`, `error`, `dinero`, `tics`, `cierre`, `ping` (los tres últimos no están en la pauta de la biblioteca).

## 10. Música

- **El estilo lleva música.** 4 de las 7 referencias la llevan (duncan, jay, jack, nick) y 3 no (bart, neil, brock): manda la mayoría. En las 3 sin música el resto queda 19-43 dB bajo la voz y sin pulso (`medidas.json` `musica.cobertura` 0,0 y `reference-audio.json` de cada una).
- Nivel: ~15 dB bajo la voz (`musica.bajo_la_voz_db` 10,25-18,9, mediana 15,4; jay 15,4, jack 10,25 y 10,7, duncan 18,9 y 17,9). Valor a usar: −15 (jack, la más audible, es −10).
- Ducking: no medido en ninguna (`musica.ducking_db` sin dato): la voz no para lo suficiente dentro de los tramos. Se deja en 0 y se escucha en el primer render.
- Entra y sale: cama continua con un tramo largo, no por bloque. Cobertura 60,5-89,7 % del video: entra cerca del inicio y sale cerca del final [jay 3,5-32,0 s, cobertura 87,9 %; jack 6,0-15,5 s y 22,5-36,0 s, cobertura 60,5 %].
- Carácter (2-3 palabras, para elegir la pista): pulso constante, media-alta energía, sin voz. Tempo 109-176 BPM, mediana 120 [duncan 176,5; jay 120,0; jack 109,1]. La pista sale del material del video o de `sonidos/musica/`; la música del referente no se usa.

## 11. Voz

- Sonoridad integrada ~−15,7 LUFS (`voz.lufs` −16,9 a −13,6, mediana −15,7), compresión pareja y fuerte (`voz.lra` 1,6-3,3 LU, mediana 2,0), pico verdadero ≤ −1 dBTP [bart −1,0 dBTP].
- Si el raw viene bajo, se sube y se comprime hasta lo de arriba.
- El video final cierra en ~−14,8 LUFS (`final.lufs` −16,8 a −11,7, mediana −14,8).

## 12. Paneles y pantalla dividida

- Persona recortada al pie (20-45 % del alto del cuadro) con el contenido arriba: es el diseño base cuando hay algo que mostrar [jack 30-45 %; jay 25-35 %; duncan ~20 %; neil mitad inferior].
- El panel ocupa los dos tercios o los cuatro quintos de arriba, de borde a borde o con márgenes amplios [duncan 4/5; neil dos tercios; perfil reel: panel y 270-960 con márgenes de 65 px].
- El subtítulo va al pie, encima de la persona recortada, no dentro del panel [duncan "al pie, sobre la franja de la persona"; jack].
- No hay pantalla dividida entre dos personas; cuando hay comparación, es un panel con "VS" en el medio dentro de la misma tarjeta [neil].

## 13. Quitar el fondo

- No se quita el fondo: las 7 resuelven con el recorte por encuadre (la persona ocupa la franja de abajo, el fondo real se ve cuando habla a cámara completa). No hay recorte de silueta sobre un muro de capturas [no observado].

## 14. B-roll

- Para mostrar lo que se nombra: capturas del producto o de la web, a pantalla completa o como panel de arriba, con deriva lenta mientras están en pantalla [duncan 1,0-22,0 s; jay la ventana del producto; neil las capturas de las tarjetas].
- El b-roll filmado con cámara en mano conserva su movimiento: es la única cámara que se mueve en las 7 [brock 18-20 s, el b-roll del producto con el pie en serif encima].
- Puede llevar subtítulo o frase clave encima [brock 18-20 s].

## 15. Color

- **Regla de Pablo (manda, 2026-10-12): color brillante, vibrante, fresco y luminoso.** Nunca un grading opaco, apagado, oscurecido o desaturado. Es el mismo color del video largo aprobado (`alex-hormozi` §15) y el de los 6 reels aprobados del 2026-10-12.
- Objetivo: luma 0,46, contraste 0,82, saturación 0,44, temperatura 0,0 (neutra, sin tirar a cálido), tinte −0,03; se aplica con fuerza 1,0 (`style-system.json` → `color`). El filtro de referencia ya medido está en `videos/pbravot-software-ia-sin-perder-control-largo/montaje/color-filtro.json` (eq brillo +0,03, contraste 1,056, saturación 1,50).
- Al revisar el candidato: si la piel o el fondo se ven grises, apagados u oscuros, el color está mal aunque los números den; se sube luma y saturación antes de mostrarlo.
- Antes (descartado): la mediana de las 7 referencias (luma 0,461, contraste 0,782, saturación 0,258, temperatura 0,049, fuerza 0,8) dejaba a la persona apagada.
- Viñeta ~1,0 = sin viñeta. Los extremos (brock 0,405, jay 1,254) son el b-roll y los lienzos oscuros, no un look [contradicción anotada, sección 21].
- Gráficos: solo colores de la marca por rol (sección 1). Máximo un acento por pantalla.

## 16. Composición

- Reel: zonas seguras, bandas y diseños de `_sistema/formatos/reel.md` (x 65-1015, y 270-1250).
- Persona: ojos entre y 560 y 760 a pantalla completa; recortada al pie con la cara hacia y 1050-1200 cuando hay panel arriba.
- Subtítulo: banda y 1000-1240 (en las referencias va al pie; en reel sube a la banda por la zona segura).
- Gráfico a pantalla completa: contenido dentro de y 270-1250, lo importante en y 500-1100.
- Tres franjas cuando hay contenido (lo que hacen duncan, jay, neil): contenido arriba, persona recortada al pie, subtítulo encima de la persona [jay "título arriba, contenido en el medio, persona y pie abajo"].

## 17. Zoom y punch-in

- Sin zoom animado y sin movimiento de cámara: ninguna de las 7 mueve la cámara (clases `ZOOM_ANIMADO`, `MOV_3D`, `empuje`, `paneo` y `temblor` no aparecen).
- El cambio de encuadre es de golpe, por recorte (sección 4): plano completo ↔ plano cerrado [jack 1,568 s; bart].
- Capturas y ventanas: deriva lenta mientras están en pantalla y desenfoque corto al salir [jay].
- La energía la pone la cantidad de cambios, no el movimiento (sección 2).

## 18. Qué NO hacer

- Mover la cámara: zoom, empuje, paneo o temblor (no están en las 7).
- Transiciones de plantilla entre planos: barridos, deslizamientos, giros.
- Marcar cada corte de la persona con un efecto de sonido (los efectos van con los gráficos y sus textos, §0).
- Pintar el subtítulo entero de color: solo se destaca la palabra fuerte.
- Más de un color de énfasis por pantalla; colores fuera de la marca (salvo positivo/negativo).
- Dejar la tarjeta armándose sola de la nada: la tarjeta entra completa con el corte; lo que se arma son sus partes.
- Dos lienzos seguidos sin que la persona aparezca.
- Emojis.
- Texto, cifras o caras fuera de las zonas seguras del formato.
- Un texto que dura menos que lo que toma leerlo (prueba de legibilidad, v2 §40).
- Copiar el contenido de las referencias (temas, cifras, historias): de ellas se toma solo la gramática.

## 19. Excepciones

- El subtítulo puede ir al pie del cuadro (como en las 7 referencias) solo si el formato lo permite; en reel sube a la banda y 1000-1240.
- La píldora oscura del subtítulo (jay) y el pie en serif mayúsculas sobre el b-roll (brock) son variantes de una referencia: se usan solo si el video lo pide.
- El b-roll grabado en mano conserva su movimiento.
- La música puede no estar si el material del video no trae pista y `sonidos/musica/` no da una que encaje: el video sale sin música (el estilo la pide, no la impone).

## 20. Traducción del referente al formato reel (resumen)

| En el referente (Shorts 9:16) | En este estilo, reel 9:16 |
|---|---|
| Subtítulo al pie del cuadro | Banda y 1000-1240, fuera del 35 % de abajo |
| La persona recortada al pie (20-45 %) ya está en 9:16 | Igual: contenido arriba, persona al pie, ojos y 560-760 a cuadro completo |
| Acento naranja en 4 de 7 (verde fosforescente en duncan, azul marino en bart) | Naranja de marca #F26522, un acento por pantalla |
| Tipografías mezcladas (sans pesada + serif cursiva) | Archivo Narrow 700 (títulos) y Hanken Grotesk (texto), de la marca; el serif cursiva es decisión del estilo de gráficos (A-022) |
| Cámara fija, 109-176 BPM de música | Igual: cámara fija; música ~15 dB bajo la voz |
| Sin efectos en 5 de 7 | Igual: sin efectos salvo catálogo o gancho (sección 9) |

## 21. Referencias y diferencias

**Las 7 referencias no se parecen entre sí en ritmo**: 7 de las 8 medidas `ritmo.*` de `medidas.json` dan "varía mucho" (de 20 a 55,6 cambios por minuto; de 1,04 a 2,89 s por cambio; de 3,75 a 9,46 palabras por plano). Por eso cada regla de la sección 2 lleva su rango y su mediana, y el valor a buscar es la mediana.

Referencias (id y de dónde salió cada una; todas analizadas en A04-A06 el 2026-10-08):

| Referencia | Duración | Qué aporta al estilo |
|---|---|---|
| `bart-slodyczka-skMWcNE3Fko` | 32,1 s | Subtítulo en cursiva serif que cambia entero en el corte; tarjetas con la interfaz de un editor; el logo que crece de golpe; sin música. |
| `duncan-rogoff-learn-claude-code-VovQsKaz5xc` | 38,4 s | Lienzo crema en los 4/5 de arriba con la persona al pie; título mixto sans+serif; ventanas que salen con desenfoque (contradice el corte seco); música muy baja (18,9 dB). |
| `jay-e-robonuggets-4Lg1cQtOjJc` | 32,4 s | Píldora oscura con el subtítulo palabra por palabra; tres franjas; las 3 únicas transiciones de desenfoque de las 7. |
| `neil-patel-diy-uzJGtkA` | 81,1 s | El video más largo y más lento en imagen (2,89 s por cambio, 9,46 palabras por plano); tarjetas de ronda casi negras; 5 efectos con click por ronda. |
| `jack-roberts-AEcyhoHKuaI` | 38,0 s | Lienzos pastel con mascota y globos; la sincronía más ajustada (+0 ms de mediana, 21/24 dentro de ±0,2 s); 6 piezas que se arman y 2 frases que crecen. |
| `brock-mesarich-ai-for-non-techies-ntQEs_4h_Bc` | 30,3 s | El ritmo más alto (55,6 cambios/min) y la única racha con 5 clicks por catálogo; tarjetas de 1,5-2,5 s con vuelta a la persona. |
| `nick-automates-nAK_Vr_yyqo` | 21,2 s | El más corto y el segundo más denso en palabras (4,53 por s); cierre en serif cursiva; palabra tachada; música declarada por Pablo (A-030) que `musica.py` no marcó: nivel estimado. |

Contradicciones de `medidas.json` y qué se decidió:

| Contradicción | Decisión |
|---|---|
| `musica`: 4 sí / 3 no | El estilo lleva música: nivel ~15 dB bajo la voz (`musica.bajo_la_voz_db` mediana). |
| `ritmo.*` (7 medidas varían mucho) | Se usa el rango con la mediana como valor a buscar (sección 2). |
| `voz.lra` 1,6-3,3 | Compresión pareja: LRA objetivo 2,0 (mediana), rango medido 1,6-3,3. |
| `color.saturacion` 0,125-0,432 | Objetivo 0,258 (mediana): color natural y acento fuerte por cuadro. |
| `color.temperatura` 0,018-0,087 | Objetivo 0,049 (mediana): un punto cálido. |
| `color.vineta` 0,405-1,254 | Objetivo 1,022 (mediana): sin viñeta; los extremos son b-roll y lienzos oscuros. |
| `sonido CLICK` solo en 2 de 7 (brock, neil) | Regla condicional: click por ítem solo cuando hay catálogo o ronda (sección 9). |
| `sonido DROP_BOOM`/`golpe_grave` solo en 2 de 7 (brock, neil) | Regla condicional: un golpe grave al abrir el gancho (sección 9). |
| `sonido C`, `COLA`, `INCIERTO`, `MUSICA`, `DESCARTE_VOZ`, `d` | No son del estilo (A07): `DESCARTE_VOZ`, `INCIERTO`, `COLA` y las de música quedan fuera; `C` y `d` son residuos de la clasificación de A05. |
| `transicion` y `visual` de `medidas.json` (clases por palabra o por frase) | La clasificación de clases de `juntar.py` no sirvió para estas 7: los `reference-visual.json` marcan la transición como `CORTE_SECO`/`TRANS_DESENFOQUE` y el cambio visual con una frase descriptiva. Las cuentas de las secciones 8 y 17 se hicieron sobre los 7 `reference-visual.json`. Anotado en `ejecucion.md`. |
| Cámara y zoom: sin clases `ZOOM_ANIMADO`, `MOV_3D`, `SIN_EDICION` | Regla: cámara fija; el encuadre cambia de golpe por recorte (secciones 4 y 17). El b-roll en mano de brock es la excepción. |
