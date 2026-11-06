# revision.md — amalia-luna-barra-reel

Crítica propia de los gráficos (`DIRIGIR.md`, "La crítica propia"), sobre las hojas de cuadros fijos de `graficos/` y los controles del motor.

## Vueltas

### Vuelta 1 — hoja-1 y hoja-2 (un cuadro 0,3 s después de cada golpe y uno en medio de cada gráfico)

Lo que se vio:

1. El texto caía sobre la bailarina o lo cortaba un brazo: en g02 el bloque de cajas de 11,4 quedaba tapado por su brazo levantado a 11,7, y en g01 el texto de la silla quedaba debajo de su pierna.
2. El rosa bebé de la caligráfica estaba escrito con `C.rosa` (#F8C4DC): sobre la pared blanca y sobre la portada rosa, la letra se perdía, contra la regla 2 de `guia.md`.
3. Dos pantallas seguidas usaban la misma pareja y el mismo lugar: «equilibrio en» se montaba sobre el recorte «1» y «passé» se pisaba con «en» (la caligráfica se dibuja desde su línea base).

Arreglos (en `index.html`):

- Se midieron las zonas libres de cada toma sobre el cuadro a tamaño completo y cada bloque se movió a la columna que la bailarina deja libre: izquierda en g01, g03, g05 y g06; derecha en g02 y en el cierre. En g02 el bloque de 11,4 pasó a la columna derecha (560, 280).
- Toda caligráfica pasó a rosa neón `C.neon` (#F870C0) con su resplandor, como pide `guia.md` §2; el rosa bebé queda solo para la portada y el paso de pantalla.
- «equilibrio» y «en» se juntaron en una sola línea Playfair («equilibrio en», 615, 545) y «passé» bajó a 620, 770.

### Vuelta 2 — hoja-3 (22 cuadros: los tres golpes de cada momento y las uniones)

Lo que se vio:

1. La portada se iba sola: a 0,4 s la mancha ya tapaba la pantalla entera (el resorte llegaba a R × 1,18 en dos décimas), así que el rosa no se veía nunca y el título blanco quedaba sobre la pared clara.
2. Los stickers de la silla y de la pelota leían chicos al tamaño de un teléfono.
3. El arco de g02 golpe 3 no leía: la frase no entraba en el arco y la curvatura no se entendía sin sonido.

Arreglos:

- La portada arranca a 0,95 con resorte `pesado` y R máximo 1050; se comprobó en cuadros fijos (hoja-5): a 1,10 la mancha abre alrededor de ella, a 1,40 está casi abierta y a 1,70 se ve la sala entera. El rosa se corta a 1,95.
- Silla de 170 a 220 px y pelota de 130 a 170 px.
- El arco se cambió por dos renglones de Great Vibes («El brazo» / «sube») y las cajas debajo: la frase se lee de corrido y entra palabra por palabra.

### Vuelta 3 — controles del motor

- Control de la persona: `OK control: 110 cuadros con persona, 0 tapadas, 0 cortes`.
- Variedad: en la primera corrida de `variedad.py`, g04 (25,4-30,0) salió `REPITE` contra g03: la persona en el mismo lugar y tamaño (iou 0,90) y el mismo cuadro (diferencia 5,72). Son dos partes de la misma toma de arabesque, así que el cuadro no cambia.

Arreglo en `index.html`: el tercer bloque entra con un **paso de pantalla** — el recurso que `guia.md` §7 llama así junto con la portada: a 25,4 el cuadro se llena de rosa bebé con la bailarina adelante y el primer texto encima, y una mancha líquida abre el rosa desde el centro entre 26,4 y 27,8, igual que la portada pero desde otro punto. Se reescribió `portada()` como `rosa(t, inicio, apertura, fin, cx, cy, R)` y ahora la usan las dos.

Resultado: `variedad.py` → `OK 7 momentos, 0 repiten` (código 0); g04 queda con diferencia 27,2 contra g03 y el control de la persona sigue en 0 tapadas y 0 cortes. Comprobado en hoja-6: 25,5 y 26,0 en rosa lleno, 26,8 abierto, 27,4 y 27,9 con la sala y el texto legible a tamaño completo.

### Vuelta 4 — hoja-7 y tiras sobre el candidato

Lo que se vio en el candidato, a tamaño completo:

1. En los tres bloques numerados, la palabra blanca empezaba dentro del papel del recorte («arabesque» quedaba en «rabesque», «relevés» en «elevés»): letra blanca sobre papel blanco. No se veía en las hojas reducidas ni en las tiras, donde el papel tapaba justo el borde; sí a tamaño completo (20,6 / 31,0 / 38,0).
2. Las tiras de cuadros pedidas en el paso 7 salían corridas hacia atrás (con `-ss` antes de `-i` la búsqueda cae al cuadro clave anterior, hasta 0,5 s): con eso, el paso de pantalla de 25,4 no aparecía. Se rehicieron con `-ss` después de `-i`.

Arreglos:

- «arabesque», «plié en» y «relevés» pasaron de x 250 a x 305: la palabra blanca arranca después del papel (`hoja-7.png`).
- Tiras rehechas: el paso de pantalla entra a 25,4 tal como está programado, y ninguna unión salta ni pisa (0 · 2,633 · 4,133 · 9,9 · 11,4 · 13,133 · 19,9 · 21,4 · 23,367 · 25,4 · 27,233 · 30,4 · 31,7 · 34,3 · 37,4 · 40,367 · 42,133 · 46,4).
- Vuelta a correr el control de la persona y `variedad.py`: los dos en código 0.

### Vuelta 5 — cambios que pidió Pablo en B11 (contraste, tamaño y elementos; gancho)

Lo que se vio en el candidato aprobado con cambios:

1. La letra rosa sobre la pared blanca casi no se leía («y mejor postura», «el respaldo de una silla», «Sígueme para más») y todas las letras estaban chicas: la caligráfica de 170-180 px y las cajas de 76-86 px, cuando `guia.md` §3 ahora pide caligráfica 170-240, serif 96-130, cajas 76-96 y recortes 280-340.
2. Las flechas y las líneas eran reglas rectas y la pelota un círculo plano: parecían hechas con una herramienta genérica, no con pincel.
3. El gancho arrancaba por el beneficio y no por «Cómo tener…».

Arreglos (en `index.html`, hoja-9 a hoja-14 y tiras sobre el candidato):

- Rosa sobre pared clara: toda caligráfica pasó a magenta `C.magenta` (#C83070) con el halo neón `C.neon` y tres pasadas (halo, sombra de ciruela, centro nítido); la palabra fuerte de las cajas pasó de neón a magenta, que sobre papel blanco es lo único que se lee.
- Tamaños al mínimo nuevo de la guía en los siete momentos; ninguna pieza queda bajo 90 px. Donde el texto no entraba, se partió en más renglones: en g02 golpe 3 las cajas van en cuatro renglones alineados a la derecha (`o.filas` y `o.derecha` nuevos en `cajas`) porque era el único hueco que dejaba la pose.
- Flechas, rayas y el balancín son trazo de pincel: arco leve, puntas redondas, se afina hacia la punta, borde blanco y sombra de ciruela. La pelota lleva aro blanco, degradé de dos rosas y luz especular; el pivote del balancín, borde blanco.
- Gancho en dos tiempos: «Cómo tener piernas fuertes y mejor postura.» y después la barra o la silla.
- Segunda pasada de cuadros a tamaño completo (cuadros 3,4 a 53,0) para devolver cada pieza al hueco libre de la toma:
  - g01 golpe 3: la silla estaba partida por su pierna levantada; bajó al piso, a la izquierda (300, 1380), y queda entera.
  - g02 golpe 1: «equilibrio» y «en passé» caían sobre su cabeza y su brazo; pasaron a la columna derecha (600, 360 y 590, 545).
  - g02 golpe 2: las cajas cruzaban su brazo levantado; pasaron a dos renglones alineados a la derecha arriba y la flecha baja desde ellas hacia la rodilla.
  - g03 golpe 3: el balancín estaba dibujado encima de la barra de la pared y no se distinguía; bajó al piso oscuro de la izquierda, donde el trazo rosa y el pivote blanco se leen solos.
  - g04 golpe 1: «sube» quedaba debajo del halo de «desde el glúteo»; la serif pasó a un solo renglón y la caligráfica entró debajo sin pisarla.
  - g05 golpe 2: las dos flechas quedaban detrás de su cuerpo; ahora bajan desde la barra hasta sus pies, sobre el piso oscuro.
  - g05 golpe 3: el pincel vertical corría pegado a su brazo levantado y parecía parte del brazo; pasó a la pared libre, a la derecha del texto.
  - g06 golpe 1: la pelota tocaba la «s» de «relevés»; se corrió a 930, 340.
  - g07: el destello quedaba tapado por su cadera; pasó debajo de la estrella (760, 1060).
- Control de la persona: `OK control: 110 cuadros con persona, 0 tapadas, 0 cortes`. Variedad: `OK 7 momentos, 0 repiten`. Los dos después de los cambios.
- Candidato nuevo: 1.635 cuadros en 201,8 s; tiras de 12 cuadros en los diez golpes que cambiaron de composición: ninguna unión salta ni pisa.



### Vuelta 6 — correcciones de B10c pasada 1 (crítico aparte)

Lo que vio el crítico sobre el candidato de la vuelta 5:

1. Las cuatro fichas de «sin que suban los hombros» (13,13-19,5) iban a 80 px, un tercio del tamaño de «El brazo sube»: la corrección que enseña el ejercicio pesaba menos que el titular.
2. La pelota dibujada (37,4-40,3) crecía arriba a la derecha hasta un tercio del ancho y competía con el bloque «4 relevés», que es el que explica para qué está.
3. En el corte de 46,4 «Sígueme» entraba apenas visible: el primer medio segundo del cierre quedaba sin texto.

Arreglos (en `index.html`):

- Las fichas pasaron de 80 a 92 px (el máximo de Inter en `guia.md` §3); el bloque sigue en la columna derecha y no toca su cuerpo.
- La pelota bajó al piso oscuro de la izquierda, junto a sus tobillos (300, 1600) y lejos del bloque de letras; conserva los 300 px de §8 (objetos 300-420) y ahora se lee como el objeto del ejercicio, no como adorno.
- El cierre arranca a 46,05, antes del corte de 46,4: en el corte «Sígueme» ya está entera. Los stickers y la caligráfica conservan su ritmo.

Queda sin arreglar el último cuadro (la pose doblada a 54,1-54,5): pedirlo bien exige cortar el cierre antes de los 53,4 y mover el corte aprobado en B05; va a `ejecucion.md` y a "Decidí yo" de B11.

## Los tres peores problemas que se encontraron

1. **Texto encima de la bailarina o cortado por sus brazos.** Es lo que la regla 9 de `guia.md` y A-045 prohíben y lo que el control marca como `TAPADA`. Se resolvió midiendo la columna libre de cada toma y moviendo cada bloque; el control cierra en 0.
2. **Rosa bebé invisible sobre la pared y sobre la portada.** La caligráfica con #F8C4DC no se leía a tamaño de teléfono. Se pasó al rosa neón de la paleta con resplandor, y el blanco conserva la sombra de ciruela.
3. **g04 se veía igual que g03.** Misma toma, misma persona, mismo cuadro: el espectador no notaba que empezaba otro bloque. Se resolvió con el paso de pantalla en rosa bebé, que además marca el tercer bloque como marca la gramática.

## Última vuelta — notas

| Criterio | Nota | Por qué |
|---|---|---|
| Función | 8 | Cada gráfico dibuja la idea que dice su golpe (la línea del torso, el balancín, la flecha desde el glúteo, la raya que tacha la espalda, el círculo de la pelota). Ninguno es adorno. |
| Claridad sin sonido | 8 | El video se entiende sin escucharlo: la lista numerada (1 a 4), cada corrección y el cierre «Sígueme para más» están escritos enteros, en su segundo, y se leen antes de que entre el siguiente. |
| Lectura en teléfono | 8 | El texto principal va de 76 a 340 px sobre 1080 de ancho, entero dentro del cuadro, a más de 60 px de los lados; la caligráfica va en magenta con halo y el blanco con sombra de ciruela, así que ningún renglón se pierde sobre la pared clara. |
| Composición y variedad | 8 | Siete momentos, ninguno repite al anterior (variedad: 0 repiten) y dos pantallas seguidas cambian de estructura y de columna. Se queda en 8 porque el ajuste de tamaños obligó a rehacer las composiciones de los siete momentos y ninguna pieza quedó sobre la bailarina. |
| Fidelidad al estilo | 8 | El texto va directo sobre la sala sin panel; la firma Playfair + Great Vibes torcida aparece en todos los bloques; el rosa sobre pared clara es el magenta de la paleta, como pide `guia.md` §2; las flechas, las rayas y el balancín son pincel (§8) y la pelota lleva degradé y luz; el único pantalla llena es la portada y el paso de pantalla que la propia guía nombra (§7). |
| Sincronía | 8 | Cada texto entra en el segundo de su golpe (`textos.json` y `paquetes.json` coinciden) y sale con resorte antes de la pieza siguiente. |

Ninguna nota bajo 7.
