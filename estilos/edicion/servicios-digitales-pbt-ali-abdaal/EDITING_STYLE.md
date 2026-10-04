# EDITING_STYLE — Servicios Digitales PBT Ali Abdaal

Cómo se edita un video con el estilo "Servicios Digitales PBT Ali Abdaal". Gramática sacada de `referencias/ali-abdaal-gtRqbbiWU30` (análisis: `reference-visual.json`, `reference-audio.json`, `reference-narrative.json` en `analisis/`); identidad de marca en `marca/marca.json` (A-011). Formatos: reel (perfil `_sistema/formatos/reel.md`); largo, cuando se construya (A-013).

Cómo leer las reglas:
- Son generales y condicionales: "cuando pasa X, se hace Y". Nada se agrega "porque sí": cada cambio de imagen, texto o sonido cumple una función (v2 §33.4).
- La estructura del video NO sale de aquí: la decide B05 con el raw (A-015). Aquí está cómo se edita cada tipo de tramo cuando aparece.
- Entre corchetes, el ejemplo del referente en segundos, para contrastar la regla con un caso real.
- Los números marcados "(ajustar en el primer render)" son la traducción inicial a 1080 × 1920 y se corrigen con lo que se mida en B12.

**Lo que define a este estilo, en una línea:** el video casi no se corta y no usa subtítulos; el texto aparece en tarjetas sólidas de letra gruesa (una lista que se acumula, un rótulo de una línea y la tarjeta a pantalla completa), y la atención la sostiene la voz, que no para.

**Tratamiento de texto (2026-10-01, Pablo):** todo texto va en tarjeta (`tratamiento_graficos: tarjetas`, el mismo que el estilo "Servicios Digitales PBT"). El referente escribe suelto sobre el video; acá manda la legibilidad: letra gruesa en tarjeta sólida con borde y sombra dura.

## 1. Identidad visual

- Base: la persona hablando a cámara sobre su fondo real, plano medio fijo, con luz y color naturales (sin looks ni filtros) [PERSONA_A 0-98 s; PERSONA_B 98-634 s].
- Todo el texto va en una tarjeta sólida: fondo plano, borde, sombra dura y giro leve (tratamiento `tarjetas`, el mismo del estilo "Servicios Digitales PBT"; decisión de Pablo del 2026-10-01). La tarjeta que lleva la idea del momento va en `acento_principal` #F26522 con `texto_sobre_acento`; el resto en `fondo_oscuro` #111111 con texto blanco [en el referente el texto va suelto y blanco; acá cambia el continente, no la jerarquía].
- La tarjeta a pantalla completa mantiene el fondo plano de `fondo_oscuro` #111111 [tarjeta azul marino #303453, 534-537 s].
- Un solo acento de énfasis por pantalla: `acento_principal` #F26522 (naranja), para el paso en curso y para la palabra que carga la idea. Lo apagado (lo que todavía no llega, lo que se descarta) en `acento_secundario` #E1BFB3 o en los colores `apagado_*` del Style System. [El referente le da un color propio a cada paso (azul muy oscuro, azul, verde, lima, gris): esa es la función que la marca cubre con un acento + apagados.]
- Tipografías: Archivo Narrow 700 en MAYÚSCULAS para todo lo que se lee de un vistazo (lista de pasos, títulos de tarjeta, línea fuerte de la frase clave); Hanken Grotesk 400/700 para lo chico (línea de contexto, textos de listas y diagramas, rótulo de enlace). [El referente usa una grotesca pesada en mayúsculas; acá manda la marca (A-011).]
- Sin marca de agua permanente [el referente no la usa]. El logo aparece solo en el rótulo de enlace o el cierre.

## 2. Ritmo

- Cambio de imagen = corte, jump cut, entrada o salida de rótulo, captura de pantalla o tarjeta.
- Este estilo es de ritmo LENTO por decisión, no por falta de material: un cambio de imagen cada **8-12 s** de mediana y **25-45 palabras por plano** [global del referente: 10,96 s por cambio, 45 palabras por plano].
- El gancho no se resuelve cortando: se resuelve con una pieza gráfica que se arma mientras la persona habla [0-12,8 s: una sola toma, 3 cambios de imagen en 12,8 s].
- Los tramos más quietos son el problema y el remate: ahí el corte desaparece [PROBLEMA 20,8 s por cambio; PAYOFF 29,7 s por cambio].
- Dónde cae el cambio: encima de la palabra que arranca la idea nueva, sin adelantarse [mediana +63 ms; 31 de 38 dentro de ±200 ms].
- En reel la densidad sube (perfil reel: todo el reel usa la densidad del arranque), pero la unidad del estilo no es el corte: es el rótulo que entra y sale. La regla para reel: **un rótulo nuevo cada 4-8 s**, no un corte.

## 3. Tratamiento por función narrativa (A-015)

Se aplica a cada tramo que B05 marque con su función. Si la función no está en el video, su regla no se usa.

| Función | Cómo se edita |
|---|---|
| HOOK | Una sola toma, sin cortes. Una única pieza gráfica que se arma mientras se habla: las palabras clave del tema entran una por una como píldoras de color [4,5-7 s]. Promesa del resultado completo en la voz. En reel: el mismo gesto comprimido a 3-4 s, con la primera píldora desde el primer cuadro (perfil reel: primera frase clave desde el cuadro 1). |
| CONTEXTO / PRUEBA (autoridad) | Sin gráfico: la voz sola sobre la persona, plano fijo [98,5-139,5 s, 10,25 s por cambio]. Si la autoridad viene con un nombre propio o un dato, se puede subir el nombre a un rótulo. |
| PROBLEMA | El tramo más quieto del video a propósito: ni cortes ni gráficos [139,5-181 s, 20,8 s por cambio]. Si el problema se puede enumerar, los ítems entran escalonados en un rótulo. |
| PROMESA / loop abierto | Se nombra el proceso completo antes de desarrollarlo; si son palabras clave, entran como lista acumulativa [231,1 s: "capture, clarify, organize, reflect and engage"]. |
| PUNTO (paso numerado del desarrollo) | Lista de pasos arriba a la izquierda, acumulativa: cada paso entra como una línea "N. NOMBRE" en blanco MAYÚSCULAS y queda [1. CAPTURE 265 s; 2. CLARIFY 365 s; 3. ORGANIZE 442 s]. Debajo, el rótulo de una línea con el resumen del paso ("WRITE DOWN AN OPEN LOOP") [266 s]. |
| ERROR PROPIO / CONTRASTE | El ejemplo malo se muestra y se desarma en voz alta; si hay una app o una lista de por medio, entra una captura a pantalla completa [392-400 s "website redesign"; 414-430 s capturas de Pinterest y Sketch]. |
| DEMOSTRACIÓN con captura | Captura de pantalla a pantalla completa, corte seco de entrada y de salida [app Things 286 s; tableros 414 y 427 s]. |
| DESAFÍO / tarea | Tarjeta a pantalla completa con la instrucción en dos niveles (título + cuerpo) [534-537 s: "ACTIONABLE TASK" / "WRITE DOWN EVERYTHING ON YOUR MIND AS A TO-DO"]. Duración de la tarjeta: lo que toma leerla en voz alta, sin más. |
| PAYOFF / recapitulación | Vuelta a la persona y a la lista de pasos; sin cortes durante todo el tramo [503-533 s, 29,7 s por cambio]. |
| CTA | Rótulo de enlace igual al botón de la web (caja `acento_principal`, radio 4 px, texto blanco Hanken Grotesk 700 MAYÚSCULAS). En el referente el CTA es el bloque del patrocinador, con la densidad de cambios más alta del video [21-90 s, 3,1 s por cambio]: el CTA sí rompe el ritmo del estilo. |
| Cierre del video | Vuelta a la persona y corte a negro, sin fundido trabajado [633,9 s]. |

## 4. Reglas de edición

- Todos los cambios de escena son **corte seco**; no hay barridos, deslizamientos ni destellos [38 eventos, ninguno es una transición].
- Jump cuts hacia adelante cuando se recorta tiempo (nunca dos seguidos en el mismo sentido); son los que quedan abajo del umbral y no se distinguen de un corte [28 cortes en 636 s].
- Siempre se vuelve a la persona después de una captura o una tarjeta [eventos 4, 7, 20, 36].
- Las capturas y los rótulos se quedan hasta que la voz termina la idea; el estilo no corta "para mover".
- Silencios: se cortan las pausas de más de ~0,6 s entre ideas, pero el estilo deja respirar: solo se quitan las pausas que no aportan [el referente deja 20 pausas de más de 0,6 s en 10,6 min, la mayor de 1,8 s].
- Cambio de encuadre: **no se usa**. El referente no tiene cámara B ni reencuadres; el plano es el mismo todo el video. Con un raw de una sola cámara, el estilo resuelve el cambio con rótulo, no con zoom.

## 5. Frases clave (texto sobre la persona)

- **El referente no tiene subtítulos ni frases clave.** Este estilo tampoco usa captions continuos palabra por palabra: no está en la gramática de la que sale (v2 §33.4: nada se agrega porque sí).
- El texto que sí existe va en tarjeta, con dos formas: el rótulo de una línea y la lista de pasos (sección 6).
- Cuando el formato reel obliga a tener texto desde el primer cuadro (perfil reel: el gancho se resuelve en los primeros 3 s), se usa el rótulo de una línea en la banda de frase clave del perfil, no un caption que siga la voz.
- Tamaños en reel (ajustar en el primer render): línea fuerte de la tarjeta 88-100 px de alto de letra en Archivo Narrow 700 MAYÚSCULAS; línea de contexto 48-56 px en Hanken Grotesk 400; máximo 3 palabras por línea fuerte y 2 líneas. El alto de la tarjeta sale de su relleno, no de un valor fijo.
- Entrada: la tarjeta entra con fundido corto de 2-3 cuadros y un pop de escala 0 → 110 % → 100 % en ~0,25 s (primitiva `Pop` del Style System); sin desplazamiento [los rótulos del referente entran en 1-2 cuadros; acá el pop es el gesto de las tarjetas].
- Salida: se apaga en 1-2 cuadros con desenfoque cuando empieza la idea siguiente.

## 6. Texto en pantalla (distinto de las frases clave, C-4)

- **Lista de pasos (el elemento central del estilo):** arriba a la izquierda, una tarjeta por paso, "N. NOMBRE" en Archivo Narrow 700 MAYÚSCULAS. Las tarjetas se acumulan hacia abajo a medida que se nombran [1. CAPTURE 265 s; 2. CLARIFY 365 s; 3. ORGANIZE 442 s; 4. REFLECT 474 s; 5. ENGAGE 484 s]. La tarjeta del paso en curso va en `acento_principal` con texto `texto_sobre_acento`; las anteriores en `fondo_oscuro` con texto blanco, o en los colores `apagado_*` si el paso todavía no llegó.
- **Rótulo de una línea:** debajo de la lista o abajo a la izquierda, el resumen del paso en una tarjeta de una línea [266 s "WRITE DOWN AN OPEN LOOP"].
- **Píldoras del acrónimo:** fila de tarjetas con forma de píldora (radio completo, giro leve) con el texto en MAYÚSCULAS adentro; entran de a una de izquierda a derecha [4,5-7 s]. La píldora de la palabra que se está diciendo va en `acento_principal`; el resto en los colores `apagado_*` del Style System.
- **Tarjeta a pantalla completa:** fondo `fondo_oscuro` plano, título grande arriba y cuerpo más chico centrado, todo blanco MAYÚSCULAS [534-537 s]. Se usa para la instrucción final y para un concepto que merece pantalla entera, como máximo una vez por reel.
- **Rótulo de enlace (CTA):** igual al botón de la web (sección 3).
- Tamaños en reel de la tarjeta (ajustar en el primer render): título 96 px, cuerpo 64 px, márgenes 100 px a los lados.

## 7. Motion graphics y animación

- Se anima poco y en corto: cada tarjeta entra con un pop de escala 0 → 110 % → 100 % en ~0,25 s sobre un fundido de 2-3 cuadros [el referente entra en 1-2 cuadros; el pop es el gesto del tratamiento `tarjetas`].
- Las píldoras del acrónimo entran de a una de izquierda a derecha, con el mismo pop, ~0,2 s cada una [4,5-7 s].
- La lista de pasos crece agregando tarjetas hacia abajo; no se reacomoda lo que ya está.
- No hay máquinas de escribir ni brillos en el referente: si un gráfico del Style System los hace, no se usan para este estilo.
- Las capturas de pantalla están quietas mientras se habla de ellas [286-291 s, 414-430 s]; no llevan deriva ni zoom.

## 8. Transiciones

- Entre planos: **siempre corte seco** [ninguno de los 38 eventos es una transición].
- Entre la persona y una captura o tarjeta: corte seco en los dos sentidos.
- Fin: corte a negro [633,9 s]; no hay fundido trabajado.

## 9. Diseño sonoro

- **El referente no diseña sonido.** No hay golpes, pings, clicks, whooshes, risers ni cierre: 0 candidatos por encima del umbral en 630 s [los 8 candidatos que dio el análisis caen entre 0,35 y 5,45 s y son la música del gancho].
- Regla del estilo: **los efectos del kit NO se usan** salvo en el rótulo de enlace (un whoosh al aparecer) y en la tarjeta a pantalla completa (un golpe grave al entrar), que son las dos únicas entradas del estilo que piden un acento sonoro. Nada de efectos en los cortes.
- Si Pablo pide efectos, se usan con la frecuencia del arranque (modo de ejecución de CLAUDE.md, A-020: es una decisión de producto, va en la parada).
- No hay foley que conservar: el referente no tiene escena.

## 10. Música

- **Sin música de fondo bajo la voz** [el resto separado por Demucs queda 24 dB bajo la voz y no hay notas sostenidas en el espectrograma].
- Solo se admite música en el gancho (una entrada corta que acompaña las píldoras) y en el cierre, si el material lo pide [referente: música clara en 0-10 s y 620-634 s].
- En reel, si se usa, va por debajo de la voz y sin ducking audible.

## 11. Voz

- Sonoridad integrada −18,2 LUFS (±1), rango 3-4 LU (comprimida y pareja), pico verdadero ≤ −1 dBTP [referente: −18,2 LUFS, 3,7 LU, −4,0 dBTP].
- La voz es el motor del video: no se toca el ritmo de la palabra, no se estira ni se recorta dentro de la idea.
- Si el raw viene bajo (el del piloto pBRAVO: −29,1 LUFS), se sube y se comprime hasta lo de arriba.
- Pausas: se cortan las de más de ~0,6 s entre ideas; se dejan las que separan bloques (hasta ~1,5 s).

## 12. Paneles y pantalla dividida

- **No se usan.** El referente nunca parte la pantalla ni corre a la persona a un costado; cuando hay que mostrar algo, va a pantalla completa y se vuelve.
- En reel, la persona a pantalla completa; si hace falta mostrar algo con la persona visible, se usa la tarjeta arriba y la persona debajo (perfil reel), no un panel lateral.

## 13. Quitar el fondo

- **No observado.** El referente nunca recorta a la persona.

## 14. B-roll

- El referente no usa b-roll filmado: usa capturas de pantalla cuando nombra una app o una web [286, 414, 427 s].
- Regla del estilo: cuando se nombra algo que se puede mostrar, entra una captura a pantalla completa (corte seco de entrada y salida), no un plano de recurso.
- Prioridad del material: captura o material del raw → material autorizado → generado (v2 §43).

## 15. Color

- Persona: color natural, exposición y balance de blancos corregidos a neutro; sin looks.
- Gráficos: solo colores de la marca por rol (sección 1). Máximo un acento de énfasis por pantalla: el referente usa cinco colores porque son cinco pasos distintos; acá el paso en curso va en `acento_principal` y el resto en apagado.

## 16. Composición

- Reel: zonas seguras, bandas y diseños de `_sistema/formatos/reel.md`.
- Largo: persona centrada en plano medio; lista de pasos arriba a la izquierda; rótulo de una línea abajo a la izquierda; tarjetas y capturas a pantalla completa con márgenes amplios (10 % a los lados).

## 17. Zoom y punch-in

- **No se usan.** El referente no tiene ni un zoom animado ni un reencuadre.
- Si el raw es una sola cámara y el video se siente plano, el estilo resuelve con rótulo (sección 6), nunca con zoom animado. Es la diferencia principal con el estilo "Servicios Digitales PBT".

## 18. Qué NO hacer

- Subtítulos continuos palabra por palabra.
- Música de fondo sostenida bajo la voz.
- Efectos de sonido en los cortes o sin un cambio que los justifique.
- Barridos, deslizamientos, destellos o transiciones de plantilla.
- Zoom animado de énfasis y reencuadres.
- Pantalla dividida y paneles laterales.
- Recortar a la persona del fondo.
- Más de un color de énfasis por pantalla; colores fuera de la marca (salvo negativo/positivo).
- Emojis.
- Texto, cifras o caras fuera de las zonas seguras del formato.
- Un texto que dura menos que lo que toma leerlo (prueba de legibilidad, v2 §40).
- Copiar el contenido del referente (temas, cifras, historias): de él se toma solo la gramática.

## 19. Excepciones

- El CTA sí puede romper el ritmo del estilo: en el referente el bloque del patrocinador es el tramo más denso [3,1 s por cambio].
- En reel, el gancho se comprime: la misma gramática (una toma, una pieza gráfica que se arma) en 3-4 s en vez de 12,8 s.
- El tratamiento de texto es `tarjetas` (decisión de Pablo, 2026-10-01): la gramática del referente (texto suelto) se traduce a tarjeta sólida. Es la única regla donde el estilo se aparta del referente a propósito.

## 20. Traducción del referente al formato reel (resumen)

| En el referente (largo 16:9) | En este estilo, reel 9:16 |
|---|---|
| Un cambio de imagen cada ~11 s | Un rótulo nuevo cada 4-8 s; el corte sigue siendo escaso |
| Lista de pasos arriba a la izquierda | Lista arriba, dentro de la zona segura (y 270-560) |
| Rótulo de una línea abajo a la izquierda | Banda de frase clave del perfil reel (y 880-1250), alineado a la izquierda o centrado |
| Cinco colores, uno por paso | `acento_principal` para el paso en curso; apagados para el resto |
| Rótulo blanco sin caja sobre el video | Tarjeta sólida con borde y sombra dura; Archivo Narrow 700 MAYÚSCULAS |
| Tarjeta a pantalla completa azul marino | Tarjeta en `fondo_oscuro` #111111, texto blanco MAYÚSCULAS |
| Grotesca pesada en mayúsculas | Archivo Narrow 700 (títulos) y Hanken Grotesk (texto), de la web |
| Rótulo de enlace del patrocinador | Botón de la web: caja naranja, texto blanco |
| Sin música bajo la voz, sin efectos | Igual: sin música sostenida; efectos solo en el rótulo de enlace y la tarjeta |
| Gancho de 12,8 s sin cortes | Gancho de 3-4 s, una sola toma, con la pieza gráfica armándose |
