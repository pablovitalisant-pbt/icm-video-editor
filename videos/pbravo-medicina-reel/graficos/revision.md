# Revisión de los gráficos — pbravo-medicina-reel

Las hojas: `hoja-1.png` (13 cuadros, m1-m6: 0,3 s después de cada golpe de g01 a g04 y un
cuadro en medio de m5) y `hoja-2.png` (14 cuadros, m7-m17: 0,3 s después de cada golpe de g05 a
g08 y del CTA, y un cuadro en medio de cada momento sin gráfico). Cada hoja se miró en su
tamaño y reducida a 360 px de ancho (el teléfono).

## Vuelta 1 — los props tapaban la cara

Mirado sobre `hoja-1.png` de la vuelta (antes del arreglo) y confirmado con 7 cuadros sueltos.

- **38,5 s (m8):** la tira de papel (150, 880, 320 × 90) caía sobre la boca de la persona.
- **44,5 s (m11):** la tira (150, 960) caía sobre la boca.
- Además, sin tapar ojos ni boca: la tira de m2 (150, 430) rozaba la frente, la de m7
  (110, 1000) el mentón, la de m13 (150, 1000) el cuello, y la luna de m14 (150, 620) el
  pelo. Cualquier corrimiento de la persona (el momento cambia de escala y de lugar) los
  metía adentro de la cara.

**Arreglo:** los dos props de cada momento con props (m2, m5, m7, m8, m9, m11, m13, m14) se
pasaron a la derecha de la silueta y fuera de la banda de subtítulos (y 1130-1250). Queda un
comentario en `index.html`, arriba de la tabla `PROPS`, con las dos razones. Verificado con 8
cuadros sueltos (`props2.png`): en ninguno se tapan los ojos ni la boca.

## Vuelta 2 — placas y tiras con la medida de otra pieza

Mirado sobre `hoja-1.png` de la vuelta. Dos fallas, una sola causa.

- **12,0 a 21,99 s (m4, g03):** la placa A se dibujaba como una franja ancha y baja (620 × 140
  px) en vez del panel de 450 × 680, y caía en medio del cuadro. El texto «TERCER / NIVEL» y
  «POCO / COMUNES» quedaba fuera de la placa.
- **29,02 y 29,943 s (m6, g04):** las tiras «SACAR MUESTRAS» y «SACAR GASOMETRÍAS» se dibujaban
  como cuadraditos de 96 × 96 en el medio, sin placa atrás. La primera tira, con su número
  bloque encima de la placa, se veía bien.

**Causa:** `placa2(w, h, sem)` guardaba el contorno en `PLACAS[sem]`, con la semilla sola como
clave. Con la misma semilla y otra medida devolvía el contorno de la primera pieza dibujada:
g03 usa la semilla 3 (la de la placa de g01, 620 × 140) y cada tira pide su bloque de número
con la semilla `sem + 1`, que es la semilla de la placa de la tira siguiente.

**Arreglo:** la clave del caché lleva las tres cosas (`w + 'x' + h + 'x' + sem`). Con eso g03
dibuja sus dos paneles de 450 × 680 y las tres tiras de g04 su placa de 640 × 120 con su bloque
de número propio.

## Vuelta 3 — la que manda (sin notas bajo 7)

Sobre `hoja-1.png` y `hoja-2.png` de esta vuelta, en tamaño y a 360 px.

| eje | nota | por qué |
|---|---|---|
| función | 8 | los 8 gráficos hacen lo que pide su momento: g01 dice el tema, g02 el nivel con práctica, g03 enfrenta los dos niveles, g04 cuenta la lista, g05 dice dónde, g06 es el remate, g07 encadena la rutina y g08 cierra con el CTA. Ninguno se queda sin decir nada. |
| claridad sin sonido | 8 | cada hoja se entiende sola: se lee la comparación de niveles (11,95-19,74 s), la lista de tres procedimientos (30,24 s) y el cierre (58,10 s) sin oír nada. |
| lectura en el teléfono | 8 | a 360 px se leen el titular de g01 («ELEGIR EL HOSPITAL»), el de g06 («PARTE DE AGUAS»), el rótulo de g05 y las tres tiras. Los subtítulos, con su sombra, se leen sobre la bata clara. |
| composición y variedad | 7 | ningún momento repite la composición del anterior: la persona cambia de escala (0,50 a 1,05) y de lado, y los gráficos van arriba, a la izquierda, a la derecha o en dos paneles. Baja el punto por m13 (47,20 s): la tira blanca queda muy cerca del pómulo y se lee como si estuviera encima; y por m6 (30,24 s): las tres tiras comparten la misma x y el mismo alto, sin nada que las despegue salvo el giro. |
| fidelidad al estilo | 8 | papel claro con grano y manchas, recorte de la persona con borde claro y sombra dura, placas y tiras de papel, piezas planas ilustradas (sol, luna, hoja, arco, flor), titular de una o dos palabras, el acento `#F26522` en la palabra que carga la idea y entradas con resorte. Se anota aparte lo que no sigue la guía (abajo). |
| sincronía con la palabra | 8 | cada placa, tira y línea entra en su golpe (0,36 s «cada», 2,63 s «hospital», 7,08 s «primer», 15,11 s «comúnmente», 27,18 s «notas», 45,29 s «fue», 53,12 s «llegar», 57,82 s «salir»): ninguna cosa se ve antes de que se diga. |

**Los 3 peores problemas de esta vuelta**

1. **47,20 s (m13).** La tira blanca (700, 640, 320 × 85) pasa a 30 px del pómulo: con la
   persona grande (1,02) se lee pegada a la cara. *Se deja*: no tapa la boca ni los ojos
   (DIRIGIR.md) y el borde queda libre; el número no cierra a la izquierda porque la cara y el
   hombro ocupan ese lado.
2. **30,24 s (m6).** Las tres tiras tienen la misma x y el mismo alto. *Se deja*: van giradas
   distinto (−1,5° / 1,0° / −1,0°), entran una por una con su palabra y con su `click`, y el
   trazo a mano las une; la lectura de lista es justamente lo que pide el momento.
3. **39,40 s (m9).** La pieza `flor` (700, 500) queda a la derecha del pelo: a tamaño de
   teléfono se lee como una mancha sobre la cabeza. *Se deja*: la medida de la persona en m9
   (0,87; dy 105) deja el borde del pelo en x 376, así que la pieza arranca 234 px afuera; en
   el cuadro grande se ve separada.

Ningún problema bajo 7 en esta vuelta.

## Las tiras de entrada (B10b paso 6)

Una tira de 12 cuadros seguidos en cada uno de los 20 golpes del candidato renderizado
(`tira-<t>.png`, desde `t − 0,2 s`; el cuadro 7 de cada tira es el golpe exacto). Miradas
las 20.

- En las 20, el cuadro 6 (uno antes del golpe) no tiene nada del gráfico y el 7 sí: ninguna
  cosa se ve antes de su palabra.
- Los props de los 9 momentos sin gráfico quedan a la derecha de la silueta en los 9: el
  cuadro 1 de cada tira lo confirma con la persona en su medida (m2, m5, m7, m8, m9, m11,
  m13, m14, m16).
- Las dos fallas de la vuelta 2 no se repiten en el render: g03 dibuja sus dos paneles de
  450 × 680 y g04 sus tres tiras de 640 × 120 con su bloque de número.

No hubo nada que arreglar: no se volvió a renderizar el candidato.

El fondo de papel (`capaPapel()`): 4 manchas de `rgba(13,13,13,0.05)` (radio 190-260 px) y
26.000 motas de 1-2 px, como pide `guia.md` («manchas de tinta apenas visibles»). A tamaño
de hoja se ven más de lo que dice la guía; a 360 px no estorban.

## Lo que no sigue la guía (anotado, no arreglado)

- **Sin trama de puntos en la persona.** `guia.md` pide el reticulado de tipografía sobre las
  zonas oscuras; el reticulado va en las piezas ilustradas (sol, luna, hoja, flor, arco) y no
  en la foto: la trama sobre el pelo y la bata le come la cara a 360 px.
- **Placas en `#FFFDF8` sobre papel `#F1EDE6`.** En g02, en g04 y en los dos paneles de g03 la
  placa va en el borde claro del estilo, sin color. Es lo que dice `guia.md` (placa de papel,
  borde claro, sombra dura): lo que la despega del papel es la sombra dura, no el color. A 360
  px se distinguen.
- **El rótulo del gancho sin tira.** `tomas.md` pedía una tira de papel para «CADA SEMESTRE,
  PUEDES» (y 330); va como rótulo suelto, igual que «TE DEJAN» (m3) y «PROCEDIMIENTOS» (m6).
  A 52 px con tracking ancho la tira tendría que ir de x 110 a 970 y subir al borde de arriba.
- **El rótulo quemado del canal en la bata** (arriba a la derecha del recorte) queda dentro del
  cuadro en las tomas donde la persona es grande: es del material, mide unos 60 px y no se lee.
- **El cierre.** El último cuadro no funde: el papel y el CTA quedan hasta el final, como dice
  `tomas.md`; el fundido de 0,4 s (`fundido_final` del estilo) lo aplica el render final.
