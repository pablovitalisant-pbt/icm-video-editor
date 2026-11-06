# Crítica propia — pbravo-medicina-reel-3

Como un director exigente que no hizo el trabajo, sobre cada hoja reducida a 360 px de ancho.
Puntaje 1-10 por: función · claridad sin sonido · lectura en el teléfono · composición y variedad · fidelidad al estilo · sincronía con la palabra.
Todo puntaje por debajo de 8 lleva su problema con su segundo.

## Ronda 1 — hojas 1-4 (cuadros de g01 a CTA)

| Toma | función | sin sonido | teléfono | composición | fidelidad | sincronía |
|---|---|---|---|---|---|---|
| g01 | 9 | 8 | 7 | 6 | 5 | 9 |
| g02 | 9 | 9 | 8 | 7 | 7 | 9 |
| g03 | 8 | 7 | 6 | 7 | 6 | 8 |
| g04 | 8 | 6 | 5 | 6 | 5 | 8 |
| g05 | 8 | 5 | 4 | 6 | 5 | 8 |
| g06 | 8 | 6 | 5 | 6 | 5 | 9 |
| g07 | 8 | 5 | 4 | 6 | 5 | 8 |
| g08 | 8 | 6 | 5 | 6 | 5 | 8 |
| g09 | 9 | 8 | 8 | 7 | 7 | 9 |
| g10 | 8 | 5 | 5 | 6 | 5 | 8 |
| CTA | 9 | 9 | 9 | 8 | 8 | 9 |

Los 3 peores problemas:

1. **La pantalla queda medio vacía, en todas las tomas (composición, 5-6).** La ventana de la persona es chica y alta (y 190 a ~1340 con la escala vieja: en realidad terminaba cerca de 1340 dejando libres los últimos 500 px) y el tercio inferior de cada cuadro queda papel crema liso. Peor: la cabeza ocupa ~25 % del ancho de la pantalla, cuando el estilo pide que la persona se vea grande. Segundo: 2,18 y 43,33 (los dos extremos del problema, con la ventana chica y la grande).
   - Causa medida: `ventana()` escalaba con `Math.max(v.w/1080, v.h/1920) * 1.10`, que muestra ~90 % del cuadro de origen dentro de una ventana de 600 × 1000. La resolución no era subir la escala sino **recortar el origen**: el cuadro trae a la persona chica y centrada, así que hay que acercarla con un recorte explícito.
2. **Cada pieza dibujada se lee como garabato (teléfono, 4-5; claridad sin sonido, 5).** En tinta de 5-6 px sobre papel claro, los ojos de g04 son un «∧∧», la puerta de g05 y la jeringa de g05 (que además sale casi en blanco), el aro y el reloj de g07, la horquilla de g08 y los cuatro íconos de g10. El estilo pide **color plano**: un relleno grande se lee a tamaño de teléfono, un contorno fino no. Segundo: 21,00 y 35,02.
3. **Las manchas de tinta del papel se leen como suciedad, no como tinta tenue (fidelidad al estilo, 5).** Cinco manchas de radio 130-350 px al 3,5 % de alfa salen como nubes grises poligonales grandes por todo el cuadro. Segundo: 12,42 y 50,48.

Problema menor anotado: con la ventana alta y el subtítulo a la altura del estilo (y 1190), el subtítulo cae sobre el papel crema en las tomas donde la ventana terminaba arriba; el texto blanco con sombra del estilo está pensado para ir sobre la persona.

### Correcciones de la ronda 1 (aplicadas en `index.html`)

- **Ventana con recorte explícito.** `ventana()` ya no escala por cobertura: recibe `z` (px de ventana por px de fuente, 0,72 por defecto), `cx` (centro horizontal del recorte) y `sy` (dónde empieza). El recorte queda siempre dentro del cuadro (x 124-957, y 0-1736), así que **nunca se ve un borde cortado de la persona** y las piezas no llevan contorno. Las ventanas crecieron a 600 × 1250 en y 190 (terminan en 1440): la banda de subtítulos (y 1000-1240) cae ahora sobre la persona, y el tercio inferior queda ocupado. La ventana de g10 bajó a 400 × 690 y la del CTA a 400 × 640, con la placa amarilla debajo (y 878-1036).
- **Piezas de color plano.** Se agregaron `figura()` (relleno + contorno a mano), `ovalo()` y `anillo()`. g04: ojos rellenos con pupila de tinta; g05: vano oscuro + hoja ocre + una jeringa con barril, líquido amarillo y aguja, más grande que el arco; g06: tablilla, tubo con tapón y jeringa con ampolla rellenos; g07: aro de tinta llena que se dibuja, reloj con marcas y agujas de 9 px, niño de ocre plano; g08: horquilla de 11 px y placa amarilla con flecha; g10: los cuatro pasos rellenos (facultad ocre, pizarrón oscuro, flecha de vuelta, libro y lámpara) y centrados con su propio `translate`.
- **Manchas del papel.** De 5 manchas de radio 130-350 px al 3,5 % a **4 manchas de radio 42-96 px al 1,8 %**: textura de papel, no nubes.
- **Trazos.** Todos los trazos subieron a 8-12 px (antes 5-6) y las puntas de flecha a 30 px.

## Ronda 2 — hojas 5-7 (cuadros de 2,18 a 54,77)

Verificación de las correcciones de la ronda 1. Lo que quedó bien: la persona llena la ventana (la cabeza pasa de ~25 % a ~55 % del ancho), la banda de subtítulos cae sobre ella y no sobre papel liso, y las piezas se leen (casillas con tilde, edificio tachado, «DOS CAMINOS», placas 3 y 2, ojos con pupila, tablilla, tubo y jeringa, aro y reloj, barras con la flecha que sube, los cuatro escalones, la placa del CTA).

| Toma | función | sin sonido | teléfono | composición | fidelidad | sincronía |
|---|---|---|---|---|---|---|
| g01 | 9 | 8 | 8 | 8 | 8 | 9 |
| g02 | 9 | 9 | 8 | 8 | 8 | 9 |
| g03 | 9 | 8 | 8 | 8 | 7 | 9 |
| g04 | 9 | 8 | 8 | 8 | 8 | 9 |
| g05 | 8 | 6 | 6 | 6 | 7 | 9 |
| g06 | 8 | 7 | 7 | 8 | 7 | 9 |
| g07 | 8 | 7 | 7 | 8 | 7 | 9 |
| g08 | 8 | 7 | 7 | 8 | 7 | 9 |
| g09 | 9 | 8 | 9 | 8 | 8 | 9 |
| g10 | 8 | 6 | 6 | 8 | 7 | 9 |
| CTA | 9 | 9 | 9 | 9 | 9 | 9 |

Los 3 peores problemas:

1. **Las placas de papel no se ven: la pieza queda como un dibujo flotando (g06 y g10, teléfono 5-6).** `PLACA = '#EBE3D5'` estaba a un pelo de `PAPEL = '#F1EDE6'`, así que la tablilla, el tubo, la jeringa de g06 y los cuatro pasos de g10 se leían como líneas sueltas sobre el fondo, sin el recorte de papel que pide el estilo. Segundo: 28,83 y 50,48.
2. **g07: el niño y el reloj quedan finos (sin sonido 5, teléfono 4).** El niño era una tira angosta con brazos de 5 px y el reloj tenía agujas de 10 px: a tamaño de teléfono se leen como garabatos, no como la figura de color plano que pide el estilo. Segundo: 37,06 y 36,59.
3. **g08: la horquilla no pesa (sin sonido 6).** Once píxeles de tinta en un cuadro de 1080 no sostienen la idea del parteaguas, y la placa amarilla con la flecha queda chica al lado. Segundo: 39,79 y 41,68.

### Correcciones de la ronda 2 (aplicadas en `index.html`)

- **Placas visibles.** `PLACA` pasó a `#E4DAC6` (se separa del papel) y la sombra dura subió a alfa 0,26 con desplazamiento 12/16. Ahora cada pieza se lee como papel pegado.
- **g07 con cuerpo.** El niño tiene torso ancho, brazos de color plano y contorno de 11 px; el reloj pasó a trazo de 12 y marcas de 12 px en radios 70-96.
- **g08 con peso.** La horquilla subió a 17 px, con `punta` de 34/15, el tallo más corto y la placa amarilla a 185 px.

## Ronda 3 — hojas 8-9 (cuadros de 21,00 a 54,77)

Verificación de las correcciones de la ronda 2, más la corrección de A-045 que salió de mirar la hoja 8 al tamaño del teléfono.

| Toma | función | sin sonido | teléfono | composición | fidelidad | sincronía |
|---|---|---|---|---|---|---|
| g01 | 9 | 8 | 8 | 8 | 8 | 9 |
| g02 | 9 | 9 | 9 | 8 | 8 | 9 |
| g03 | 9 | 8 | 8 | 8 | 8 | 9 |
| g04 | 9 | 8 | 8 | 8 | 8 | 9 |
| g05 | 8 | 8 | 8 | 8 | 8 | 9 |
| g06 | 9 | 8 | 8 | 8 | 8 | 9 |
| g07 | 9 | 8 | 8 | 8 | 8 | 9 |
| g08 | 8 | 8 | 8 | 8 | 8 | 9 |
| g09 | 9 | 8 | 9 | 8 | 8 | 9 |
| g10 | 8 | 8 | 8 | 8 | 8 | 9 |
| CTA | 9 | 9 | 9 | 9 | 9 | 9 |

Los 2 peores problemas de la hoja 8 (los dos quedaron corregidos y verificados en la hoja 9):

1. **g05: la puerta invadía la ventana de la persona (composición 6, A-045).** La ventana de g05 estaba en x 340 con 400 de ancho, o sea su polígono iba de 229 a 851, y la puerta —que estaba en el hueco de la izquierda, x 65 con 245 de ancho— llegaba hasta x 352: unos 120 px de pieza **encima** de la persona, que es justo lo que A-045 prohíbe. Segundo: 21,00.
   - Corrección: la ventana de g05 pasó a x 60 con 520 de ancho (polígono 49-591, con borde claro hasta 615) y **toda la piecería se fue a la columna derecha**: la placa «1» en 720, la puerta en 680 (borde hasta 641) y la jeringa en 700, achicada con `g.scale(0.68)` para que siga siendo la pieza más alta de la toma (348 px contra los 248 de la puerta).
2. **g10 paso 1: la facultad se leía como un bloque oscuro (sin sonido 6).** La fachada era una franja ancha y baja (320 × 122) con la puerta y las ventanas en tinta encima: al tamaño del teléfono quedaba un rectángulo oscuro sin forma de edificio. Segundo: 50,48.
   - Corrección: la fachada es ahora un edificio vertical (216 × 196) con cornisa de tinta, franja clara de letrero, puerta y dos ventanas simétricas.

Ninguna toma queda por debajo de 8 en la última ronda. La hoja 9 (21,00 · 22,50 · 50,48 · 52,46 · 54,77) es la verificación final de estas dos correcciones.

