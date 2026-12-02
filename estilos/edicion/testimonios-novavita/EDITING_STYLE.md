# EDITING_STYLE — testimonios-novavita

Cómo se edita un video con el estilo "testimonios-novavita": testimonio de paciente sentado frente a cámara, guiado por preguntas de un entrevistador fuera de cuadro. Gramática sacada de `referencias/dra-ariherrera-DVBxPUPjdyX` (análisis: `reference-visual.json`, `reference-audio.json`, `reference-narrative.json`, `reference-technical.json` en `analisis/`; medidas juntas en `medidas.json`). El estilo no tiene marca (A-043): los colores y letras los pone la marca del video y el look de los gráficos su estilo de gráficos (A-022). Formato: reel (perfil `_sistema/formatos/reel.md`).

Cómo leer las reglas:
- Son generales y condicionales: "cuando pasa X, se hace Y". Nada se agrega porque sí.
- La estructura del video NO sale de aquí: la decide B05 con el raw (A-015). Aquí está cómo se edita cada tipo de tramo cuando aparece.
- Entre corchetes, el ejemplo del referente con su id y su segundo.
- Una sola referencia: cada número es su valor medido (rango = el valor). Los tamaños en píxeles que no se midieron llevan "(ajustar en el primer render)".

## 1. Identidad visual

- Cuando el video es un testimonio, la base es la persona sentada a cámara en plano general fijo (cuerpo casi entero, cabeza en el tercio de arriba), fondo real de la clínica desenfocado y oscuro, luz cálida lateral sobre la cara [dra-ariherrera-DVBxPUPjdyX 0-60 s, estado P_ANCHO].
- Cuando hay texto, va encima de la persona, centrado sobre el torso, nunca sobre la cara [dra-ariherrera-DVBxPUPjdyX 1,0 s; 36,3 s].
- El referente usa un acento rosa-magenta (#ED49D9) para la palabra clave y lila claro para la manuscrita, texto blanco con sombra suave; en este estilo esos roles son `acento_principal` y `acento_secundario` de la marca del video (o del estilo de gráficos si el video va sin marca) [dra-ariherrera-DVBxPUPjdyX 36,3 s "terminé"].
- Sin logo ni marca de agua durante el testimonio [no observado en el referente]; el logo solo si el video lo pide (A-044).

## 2. Ritmo

- Cambio de imagen = jump cut, corte a otra toma, entrada o salida de frase clave, tarjeta de pregunta. Valor a buscar: un cambio cada 3,6 s (15,9 cambios/min), 11,4 palabras por plano [medidas.json ritmo.s_por_cambio 3,56; ritmo.cambios_por_min 15,85; ritmo.palabras_por_plano 11,41].
- Cuando hay solo eventos de corte (sin contar frases): 6,9 por minuto, mediana 2,2 s entre eventos [medidas.json ritmo.eventos_por_min 6,935; ritmo.mediana_entre_eventos_s 2,183].
- El ritmo es parejo de punta a punta: no hay tramos quietos (0 %) porque los subtítulos cambian palabra a palabra [medidas.json ritmo.quieto_pct 0].
- Cuando entra una pregunta del entrevistador, el tramo se vuelve más denso (0,6-1,4 s por cambio) [densidad.json pregunta_resultado 0,64 s; pregunta_antes 1,42 s].
- Dónde cae el cambio: en el inicio de la palabra que abre la respuesta o la pregunta, entre 0 y 150 ms antes; 5 de 7 dentro de ±200 ms, 7 de 7 dentro de ±300 ms [reference-visual.json metricas.sincronia_palabra].
- El 31 % de los cambios caen entre oraciones y el 19 % en una palabra enfatizada: el corte sigue a las ideas, no a la puntuación [medidas.json ritmo.cambios_entre_oraciones_pct 31,25; ritmo.cambios_en_enfasis_pct 18,75].

## 3. Tratamiento por función narrativa (A-015)

Se aplica a cada tramo que B05 marque con su función. Si la función no está en el video, su regla no se usa.

| Función | Cómo se edita |
|---|---|
| HOOK (presentación) | Cuando la persona se presenta: frase clave que se arma palabra a palabra con su nombre en manuscrita `acento_principal` y el nombre del profesional en sans negrita grande; un whoosh suave al entrar el nombre [dra-ariherrera-DVBxPUPjdyX 0-5,1 s "Hola / ¿Cómo están? / Soy Rachel"; whoosh 4,9 s]. ~2 s por cambio. |
| CONTEXTO (pregunta del entrevistador) | Cuando el entrevistador pregunta fuera de cámara: la pregunta se escribe en pantalla como frase clave, encabezada por el nombre de la persona en manuscrita si es la primera [5,9-8,7 s]; si la pregunta separa dos etapas (antes → proceso), va como tarjeta a pantalla completa de ~1,1 s [20,77-21,9 s]; si pregunta por el resultado, frase clave con un signo ? grande en `acento_principal` [42,5-44 s]. |
| PROBLEMA (emoción del antes) | Cuando la persona cuenta el miedo o la duda inicial: en la primera reacción emotiva, corte a un inserto en blanco y negro (~0,7 s) y luego a un primer plano cerrado (~0,8 s), y vuelta al plano general; ahí entra el ritmo de la música [8,73-10,23 s "No, me paniqueé"]. Un cambio cada ~3 s. |
| HISTORIA (proceso) | Cuando relata el proceso: subtítulos palabra a palabra y jump cuts cada 5-10 s; cada beneficio concreto que dice ella (rapidez, poco dolor, comodidad) se sube a frase clave [32,8 s jump cut; 35,6-37 s "terminé muy rápido"; 37-39 s "no tuve mucho dolor"]. ~4 s por cambio, sin efectos. |
| PAYOFF (resultado) | Cuando habla del resultado: deja la palabra de emoción sola (una palabra en pantalla) y sube a frase clave la imagen final de la transformación [44,35 s "Feliz."; 51-52,8 s "No me puedo dejar de ver en el espejo"]. ~3,2 s por cambio. |
| Cierre del video | Fundido a negro corto (~0,3 s) sobre la última frase, sin efecto de cierre [60,23 s]. |

## 4. Reglas de edición

- Cuando hay una pregunta del entrevistador en el audio del raw, se conserva su texto en pantalla (sección 3) y se puede quitar su voz si es débil; la respuesta empieza con corte seco en su primera palabra [20,77 s; 21,9 s].
- Cuando la persona cambia de idea dentro de la misma respuesta, jump cut en el mismo encuadre, sin transición; nunca dos seguidos en menos de ~3 s [jump cuts a 11,5 / 32,8 / 44,73 / 49,13 s].
- Cuando hay una reacción emotiva fuerte (risa nerviosa, miedo, llanto contado) y el raw trae otra toma o se puede recortar: inserto en blanco y negro ~0,7 s + primer plano cerrado ~0,8 s; como máximo una vez por reel [8,73-10,23 s].
- Silencios: se cortan las pausas de más de 0,3 s; pausa más larga máxima 1,2 s [voz.json pausas.p90 0,2 s, max 1,2 s; 13,9 pausas de más de 0,3 s por minuto].
- Siempre se vuelve al plano general después de un inserto, un primer plano o una tarjeta [10,23 s; 21,9 s].

## 5. Frases clave y subtítulos

- Hay subtítulos continuos: todo lo que se dice va escrito (A-041) [dra-ariherrera-DVBxPUPjdyX 0-60 s].
- Subtítulo normal: 1 a 3 palabras por vez, en tipo oración (no MAYÚSCULAS), sans geométrica negrita blanca con sombra suave, sin caja ni contorno; la palabra no cambia de color al decirse [vista general: "yo no", "me ofrecieron", "mucho tiempo"].
- Cambio: cada grupo aparece con fundido + desenfoque de 2-3 cuadros en el inicio de la palabra dicha y se reemplaza de golpe por el siguiente [secuencia frase_clave_inicio 1,3-1,8 s].
- Alto de letra del subtítulo: ~4 % del alto de pantalla (~75 px en 1080 × 1920; ajustar en el primer render). Altura: centro de la pantalla, y ≈ 1050-1150 (sobre el torso), dentro de la banda de frase clave del perfil reel [medido en 720 × 1280: y ≈ 715 de 1280].
- Frase clave: en las ideas clave (presentación, preguntas, beneficios, resultado) el subtítulo se convierte en una frase de 2-4 líneas centradas que se arma palabra a palabra en su lugar final y se queda hasta que termina la idea; luego sale de golpe y vuelve el subtítulo normal [35,6-37 s; 51-52,8 s].
- Mezcla tipográfica de la frase clave, por palabra: la palabra que carga la emoción o el beneficio en sans extra negrita `acento_principal` o en manuscrita grande; los conectores en sans fina blanca chica; el resto en sans negrita blanca [36,3 s "terminé" rosa + "muy" fina + "rápido." manuscrita; 38,2 s "no" rosa + "tuve mucho" fina + "dolor," manuscrita].
- Tamaños de la frase clave (ajustar en el primer render): palabra fuerte ~110-140 px; manuscrita ~120-150 px; fina ~55-65 px; ancho máximo 950 px.
- Frecuencia: 4 frases clave por minuto [medidas.json visual.FRASE_SALE 3,96/min].

## 6. Texto en pantalla (distinto de los subtítulos)

- Nombre de la persona: cuando se presenta o cuando el entrevistador la nombra, su nombre en manuscrita `acento_secundario` encima de la frase [5,9 s "Rachel"].
- Tarjeta de pregunta: a pantalla completa, fondo en degradado del `acento_principal` hacia un tono más frío (en el referente rosa-magenta #E74EE8 → lila #9059D7) con una forma de onda más clara; la pregunta centrada con la misma mezcla tipográfica de la frase clave [20,77-21,9 s "¿Cómo fue el proceso?"].
- Signo de pregunta grande en `acento_principal` al final de una pregunta clave [43,5 s].
- No hay rótulos de datos, contadores ni listas [no observado].

## 7. Motion graphics y animación

- Palabra a palabra: fundido + desenfoque de 2-3 cuadros (~0,07-0,1 s); la manuscrita algo más lenta (~0,15 s) [36,1-36,3 s].
- Tarjeta de pregunta: entra casi blanca y se satura al color en ~0,5 s; la pregunta se escribe palabra a palabra; la onda clara entra deslizándose desde abajo a la izquierda en ~0,3 s con freno [20,8-21,6 s].
- Salida de frase clave: corte seco, sin animación [37,0 s].
- No hay gráficos de datos, íconos, diagramas ni paneles en el referente: cuando el raw no pide explicar un dato, no se agregan [reference-visual.json no_observado].

## 8. Transiciones

- Entre tomas: corte seco, 4 por minuto [medidas.json transicion.CORTE_SECO 3,96/min].
- Destello claro (`destello`): solo para entrar a la tarjeta de pregunta a pantalla completa, 1 por minuto, como máximo una por reel [medidas.json transicion.TRANS_DESTELLO 0,99/min; 20,77 s].
- Fin: `fundido_negro` de ~0,3 s [medidas.json visual.FUNDIDO_NEGRO 0,99/min; 60,23 s].
- No se usan barridos, zooms de paso ni desenfoques entre tomas [no observado].

## 9. Diseño sonoro

- Casi sin efectos: 1 por minuto [medidas.json efectos.por_min 0,99]. La voz y la música cargan todo.
- `whoosh` suave cuando entra el nombre de la persona o la primera frase clave del gancho, ~170 ms antes del cambio [reference-audio.json efectos: 4,9 s].
- Cuando entra la tarjeta de pregunta, se puede acompañar con `magia` muy bajo (la PAUTA lo da para antes y después / revelaciones); el referente no lo trae audible, así que es opcional y nunca más de uno [20,77 s sin efecto visible].
- No van efectos en jump cuts, subtítulos ni frases clave [ningún efecto en 9-60 s].
- Nivel: siempre por debajo de la voz.

## 10. Música

- Lleva música de fondo todo el video [reference-audio.json musica.hay true, declarada si, cobertura 100 %].
- Nivel: 13,9 dB bajo la voz [medidas.json musica.bajo_la_voz_db 13,9]. Ducking: no medido (la voz casi no para); se deja fija.
- Dónde entra y sale: desde el primer cuadro hasta el final, sin cortes en los jump cuts. En dos partes: colchón tonal suave sin ritmo durante la presentación y la primera pregunta; en el primer momento emotivo (sección 3, PROBLEMA) entra el ritmo y sigue hasta el final [0-9,4 s pads; desde 9,4 s pulso].
- Carácter: pop suave, cálido y optimista, ~120 bpm [medidas.json musica.tempo_bpm 120]. La pista sale del material del video o de `sonidos/musica/`; la del referente no se usa.

## 11. Voz

- Sonoridad integrada −14,2 LUFS (±1), rango 2,1 LU (compresión fuerte), pico verdadero ≤ −1 dBTP [medidas.json voz.lufs −14,2; voz.lra 2,1; voz.json pico −0,8 dBTP]. Final del video −14,1 LUFS [medidas.json final.lufs].
- Voz 12,4 dB sobre el fondo [medidas.json voz.sobre_fondo_db 12,4].
- Ritmo de habla 3,2 palabras/s; habla el 68 % del tiempo [medidas.json habla.palabras_por_s 3,21; habla.tiempo_hablando_pct 67,9].
- Si el raw viene bajo, se sube y se comprime hasta lo de arriba.

## 12. Paneles y pantalla dividida

- No se usan: el testimonio es la persona a pantalla completa [no observado].
- Excepción: si el video necesita mostrar un antes/después real del paciente y el material lo trae, va como inserto a pantalla completa (sección 14), no como panel.

## 13. Quitar el fondo

- No se usa [no observado]: el fondo real de la clínica es parte de la prueba del testimonio.

## 14. B-roll

- El referente no usa b-roll [no observado]. Cuando el raw trae una toma alternativa de la persona, se usa como inserto emocional (sección 4).
- Cuando el video trae b-roll propio (clínica, tratamiento, resultado), va a pantalla completa en los tramos de HISTORIA o PAYOFF, sobre la voz, con corte seco y como máximo ~2 s cada uno, y siempre se vuelve a la persona.

## 15. Color

- Persona: look cálido y contrastado, fondo oscuro con viñeta marcada. Objetivo de color [color.json: luma 0,253, contraste 0,531, saturación 0,273, temperatura +0,054, tinte −0,030, viñeta 0,695].
- Inserto emocional: blanco y negro [8,73-9,4 s].
- Textos y tarjetas: solo los colores de la marca por rol; un acento de énfasis por frase.

## 16. Composición

- Reel: zonas seguras, bandas y diseños de `_sistema/formatos/reel.md`.
- Persona centrada, plano general sentada, ojos entre y 560 y 760; texto en el centro, sobre el torso, dentro de x 65-1015 y nunca en el 35 % de abajo.
- Tarjeta: texto centrado con márgenes amplios.

## 17. Zoom y reencuadre

- Jump cut en el mismo encuadre, 4 por minuto, corte seco [medidas.json visual.JUMP_CUT 3,96/min].
- Primer plano cerrado (~170 %) como corte, no como zoom animado, solo en la reacción emotiva (sección 4) [9,4-10,2 s].
- Sin zoom animado, sin empuje, paneo ni temblor de cámara [no observado; ZOOM_ANIMADO 0/min].

## 18. Qué NO hacer

- Gráficos de datos, contadores, íconos o paneles que no pidió el raw.
- Efectos de sonido en cada palabra, jump cut o frase.
- Barridos, zooms de paso u otras transiciones de plantilla entre tomas.
- Cortar la música en los jump cuts.
- Texto sobre la cara o en el 35 % de abajo.
- Emojis.
- Más de un color de énfasis por frase.
- Copiar el contenido del referente (nombres, tratamientos, frases): se toma solo la gramática.

## 19. Excepciones

- El inserto en blanco y negro y el primer plano solo si el raw trae otra toma o la resolución permite el recorte sin perder nitidez; si no, jump cut normal.
- La tarjeta a pantalla completa solo cuando una pregunta separa dos etapas del relato; si el video tiene una sola, no se usa.

## 20. Traducción del referente al formato reel (resumen)

| En el referente (reel 9:16, 720 × 1280) | En este estilo, reel 1080 × 1920 |
|---|---|
| Subtítulo palabra a palabra al centro (y ≈ 715 de 1280) | y ≈ 1050-1150, dentro de la banda de frase clave |
| Rosa #ED49D9 / lila claro / blanco | `acento_principal` / `acento_secundario` / blanco de la marca |
| Tarjeta rosa-magenta → lila con onda | Degradado del `acento_principal` hacia un tono más frío, con onda clara |
| Sans geométrica + fina + manuscrita | Las letras del estilo de gráficos o de la marca, con una manuscrita para el énfasis |
| Música pop suave ~120 bpm, 13,9 dB bajo la voz | Igual, pista de `sonidos/musica/` o del material |
| 1 whoosh en 60 s | 1 efecto por minuto como máximo |

## 21. Referencias y diferencias

- `referencias/dra-ariherrera-DVBxPUPjdyX`: reel de Instagram de @dra.ariherrera (https://www.instagram.com/reel/DVBxPUPjdyX/), publicado el 2026-02-21, 60,6 s, testimonio de ortodoncia. Una sola referencia: no hay contradicciones entre referencias (`medidas.json` → `contradicciones` vacío).
- Aviso de `medidas.json`: 2 eventos sin código de transición (son animaciones de frase, no cambios de imagen; correcto según A04).
