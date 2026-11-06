# tomas — el plan gráfico del reel (B10b)

Estilo de gráficos: `collage-mixto` (gramática de `estilos/graficos/collage-mixto/guia.md`).
Sin marca (`video.md` → `marca: ninguna`): ninguna pieza nombra dueño, marca, sitio ni logo.
El video lleva subtítulos del estilo (`reales-modernos-2026`, 61 bloques): se dibujan últimos,
en la altura `subY` de cada toma, y ningún gráfico los tapa ni les pasa por encima.

## Cómo se arma cada toma

- **La ventana (la persona).** La persona va recortada en una ventana de papel claro (#FFFDF8)
  de 14 a 20 lados con los bordes quebrados, girada -3° a +3°, con sombra dura
  (#0D0D0D al 22 %, corrida 12 px a la derecha y 16 abajo) — regla 2 de la guía. Dentro de la
  ventana van el cuadro de la persona (`persona(t)` recortado por `clip`) y su borde de papel
  (`contorno(t, '#FFFDF8')`). La fuente del recorte es croma verde; la ventana recorta antes de
  que se viera el verde, así que nunca se ve el fondo del material.
- **La piecería.** Fuera de la ventana se pegan tiras y placas de papel y piezas ilustradas de
  color plano (pictogramas del motor, peso `fill` con `silueta` en azul #484890, ocre #C07848 o
  ladrillo #C06048, `temblor` y `recorte` de papel — regla 9), y trazos a mano alzada en tinta
  #0D0D0D de 6 px (regla 6). Cada pieza entra girada y se acomoda con `jugueton` (regla 8);
  nada entra con un fundido; nada está de adorno (A-044).
- **Quién va adelante (A-045).** El orden del cuadro es: papel → ventana → piecería → persona →
  subtítulos. Ningún gráfico se dibuja encima de la persona.
- **Lo que se lee** vive en y 270–1250 y a más de 65 px de los lados (nada de texto bajo 56 px).
- **Los textos de los gráficos no repiten** las palabras del subtítulo de ese momento (A-044):
  por eso la piecería muestra imágenes, cifras y relaciones, y las palabras que escribe son
  otras (`¿CUÁL?`, `3.º`, `2.º`, `1.º`, `PERMISO`, `RARAS`).

## Toma por toma

| # | s | ventana | pieza 1 (golpe) | pieza 2 (golpe) | pieza 3 (golpe) | subY |
|---|---|---|---|---|---|---|
| g01 | 1,37–5,79 | derecha (x 340) | hospital (pictograma azul) en «elegir» | placa amarilla «¿CUÁL?» en «hospital» | trazo-flecha en «cursar» | 1190 |
| g02 | 5,79–10,32 | izquierda (x 40) | trazo-señal (dos caminos) en «eliges» | placa amarilla «3.º» en «tercer» | placa amarilla «2.º» en «segundo» | 1190 |
| g03 | 10,32–13,27 | derecha (x 340) | hospital (pictograma ladrillo) en «tercer» | virus (pictograma azul) en «patologías» | trazo-tachado rojo + «RARAS» en «no» | 1190 |
| g04 | 13,27–18,73 | izquierda (x 40) | placa amarilla «1.º» en «primer» | termómetro (pictograma ladrillo) en «ver» | botiquín (pictograma azul) en «enfrentar» | 1190 |
| g05 | 18,73–23,63 | derecha (x 340) | placa ocre «PERMISO» en «primer» | jeringa (pictograma azul) en «dejan» | flecha-arriba (pictograma ladrillo) + trazo en «mayores» | 1190 |
| g06 | 26,82–30,92 | izquierda (x 40) | libreta (ocre) + «1» en «notas» | tubo de ensayo (azul) + «2» en «muestras» | gota (ladrillo) + «3» en «gasometrías» | 1190 |
| g07 | 34,47–37,68 | derecha (x 340) | ambulancia (pictograma ocre) en «última» | hospital (pictograma azul) en «urgencias» | trazo-corchete uniéndolos en «pediatría» | 1190 |
| g08 | 37,68–42,43 | izquierda (x 40) | trazo-bifurcación (la línea que se parte) en «parte» | camino (pictograma azul) en «exiges» | — | 1190 |
| g09 | 42,43–47,61 | derecha (x 340) | trazo-curva que sube en «poquito» | calendario sin número (pictograma azul) + marcas en «día» | flecha-arriba (pictograma ladrillo) en «desenvolverte» | 1190 |
| g10 | 47,61–54,06 | izquierda (x 40) | estudiante (ocre) + «1» en «llegar» | pizarrón (azul) + «2» en «recibir» | casa (ladrillo) + «3» en «recibir/regresas»; libro (ocre) + «4» en «estudias» | 1190 |
| CTA | 54,06–56,42 | centro | placa amarilla con «¿Y tú, qué hospital elegiste? Cuéntame en los comentarios.» (sin voz) | — | — | 1190 |

**Qué entiende el espectador sin sonido**

- g01: hay una decisión sobre la mesa y lo que se elige es un hospital.
- g02: son dos caminos, uno de tercer nivel y otro de segundo.
- g03: en el tercer nivel aparecen enfermedades poco comunes; el tachado dice que no se ven.
- g04: en el primer nivel sí aparecen las enfermedades con las que va a toparse.
- g05: ahí hay permiso para hacer los procedimientos grandes.
- g06: lo que hacía eran tres cosas concretas, contadas una por una.
- g07: la última rotación fue en un lugar de urgencias y de niños.
- g08: la línea de la historia se parte en dos y de ahí sale otro camino.
- g09: la exigencia crece día con día y lo que deja es subir.
- g10: el día del estudiante son cuatro pasos.
- CTA: la pregunta al espectador y qué hacer (comentar).

**Momentos sin gráfico:** 0–1,37 s; 23,63–26,82; 30,92–34,47. En esos tramos se ve la persona
en la ventana central, sin piecería.

**Los límites de cada toma son cortes del montaje (B10c, pasada 1):** la ventana cambia de
lugar y de tamaño solo donde hay un corte, así que la persona nunca salta en medio de un
plano. En cambio, las piezas de una toma siguen entrando en el golpe de su palabra.

**Composiciones:** ninguna toma seguida repite la ventana ni la columna de piecería
(derecha / izquierda / centro alternan); la piecería cambia de lado y de forma en cada toma.
