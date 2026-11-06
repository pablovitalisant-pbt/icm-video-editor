# Informe — prueba de capacidad 3 (motion graphics con libertad, A-038)

`candidato.mp4`: 23,40 s, 1080 × 1920, 702 cuadros, 14,5 MB. Un solo `index.html` con `window.seek(t)`; todo es función del tiempo (resortes de `anima.mjs`, `rng` sembrado una vez, nada de CSS, `setTimeout`, `requestAnimationFrame`, estado entre cuadros ni `Math.random`).

## Qué hice

Un sistema de **fichas de vidrio** que vive siempre en la banda central de la pantalla (y 964–1242; arriba del 14 % y lejos del 35 % de abajo que tapa la app) y deja la cara libre: la persona se ve hablando todo el tiempo y nunca se le tapa.

- **Vidrio real**: cada ficha recorta el cuadro de la persona, lo pinta desenfocado de verdad (una copia a 540 × 960 con `blur(11px)`, una por cuadro, reutilizada por todas las fichas), encima blanco al 10 %, un tinte violeta → magenta, un brillo diagonal que barre lento y una línea de luz en el borde de arriba.
- **Escena 1 — Pao (0,09–7,62 s)**: ficha de paciente. En "Pao" entra la ficha; en "estrella" (3,20) la píldora ESTRELLA y el anillo-medidor que se llena con un resorte `jugueton` y una estrella dentro; en "bracket" (5,57) la estrella se cambia por un **0** y la etiqueta pasa a BRACKETS PERDIDOS. En la periferia alta, un orbe de vidrio con nodos y una estrella (el motivo de "avatares" de la referencia) llena la mitad de arriba de la pantalla.
- **Escena 2 — el doctor (8,31–13,16 s)**: ficha de identidad, DOCTOR / JESÚS MONTAÑEZ, y tres píldoras que entran con su palabra: ORTODONCIA (9,65), NEW LOOK DENTAL (10,30), CANCÚN (12,09).
- **Escena 2b — los dos (13,30–16,25 s)**: dos círculos recortados del propio video —el doctor en 9,0 s y Paola en 17,2 s— unidos por la línea con nodos, con sus nombres debajo; el de Paola entra con "Paola" (14,46). Mientras manda el vidrio, la persona de fondo se desenfoca y se oscurece con un resorte y vuelve nítida a las 16,32.
- **Escena 3 — Paola (16,39–22,88 s)**: ficha con barra. En "doloroso" (16,39) aparece la palabra **DOLOROSO** y el marcador con un tramo coral del 14 % (el principio malo); en "después" (19,27) la palabra se cambia por **ACOMODADO** y el marcador viaja hasta el final con un resorte `pesado`; en "tratamiento" (21,16) la etiqueta del extremo. A las 22,88 la ficha cae y quedan los últimos 0,5 s limpios.

Los tiempos salen de `montaje/cortes.json` (no de los del enunciado, que van 0,10 s antes): la palabra "ortodoncia" está transcrita como "ortodoxo" (9,63) y "New Look Dental" como "tope de Anilutienta" (10,29) — usé el inicio real de cada una. Todo aparece en su palabra, nunca antes.

## Cuánto tardó

- Leer referencia, hoja de cuadros del material y tiempos de las palabras: ~4 min.
- `guia.md` + `tomas.md` + `index.html` (≈ 380 líneas): ~7 min.
- Hoja de cuadros, 1.ª vuelta: ~1,5 min (+ extraer los 702 cuadros del fondo). 2.ª vuelta: ~1 min.
- Render final: 1 min 56 s (155 ms por cuadro, 702 cuadros).

Dos vueltas de hoja, como manda el enunciado.

## Qué no me gusta

- La persona nunca cambia de sitio ni de tamaño: el reencuadre y el recorte están sin usar. El único movimiento sobre ella es el desenfoque de la escena de los dos.
- Las cuatro fichas ocupan el mismo lugar y miden lo mismo: es un sistema coherente, pero a la cuarta vez se nota. Un cambio de ancho o una ficha alta en la escena del doctor le habría dado aire.
- El vidrio de la escena 3 se come el color de la roja de Paola y el panel queda tirando a malva; con más tiempo lo habría compensado por escena.
- El anillo-medidor de la escena 1 (172 px) es pequeño para un teléfono a media distancia.
- Las etiquetas de 26 px (nombres bajo los círculos, etiquetas de los anillos) están en el límite de "se lee en un teléfono".

## Con más tiempo

- Un momento de pantalla entera de gráfico: la persona fuera de cuadro o muy reducida en un círculo, y el vidrio ocupando todo (el enunciado lo permite).
- Reencuadrar por toma: acercar a quien habla en su momento fuerte.
- Sincronizar el brillo diagonal con los momentos fuertes en vez de dejarlo derivar libre.
- Partir el texto del doctor en dos líneas y usar ArchivoSemiCondensed para el nombre.
