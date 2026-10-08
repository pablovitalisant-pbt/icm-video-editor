# Isométrico — gramática del look

Sale de `referencia/f1` (la descripción de Pablo) y `referencia/f2` (el artículo que nombra la animación isométrica en su punto 11). Se toma su gramática, nunca su contenido.

1. Proyección isométrica: todo se dibuja en una retícula de 30° (avance 2:1, los ejes X e Y suben y bajan 30° y solo la altura es vertical). El volumen se ve por la geometría —un rombo arriba y dos paralelogramos abajo—, nunca por un render 3D real: es un dibujo 2D con perspectiva de 3D. (referencia/f1, referencia/f2)
2. Volumen por tono, no por luz: cada bloque lleva sus tres caras en tres tonos del mismo color —arriba el más claro, izquierda el medio, derecha el más oscuro—; nada de degradados, luces ni brillos realistas.
3. Formas y piso: cubos, losas y barras de esquina apenas redondeada (radio 6 a 10 px) con un borde interior tenue (#111827 al 10 %). Debajo de todo, un piso en rombo grande (#E9EDF4) con la retícula insinuada (#111827 al 5 %); el piso se sale por los lados, como un paisaje. (referencia/f1)
4. Fondo liso: un solo color (#E9EDF4) detrás de la escena, el "paisaje limpio" en 2D donde flotan las piezas; ninguna mancha ni degradado. (referencia/f1)
5. Aire y apoyo: cada pieza flota un poco sobre el piso y deja debajo una sombra en rombo, del mismo ancho que la pieza (#0E1524 al 14 %), separada de ella. (referencia/f1)
6. Acento: el índigo (#4F46E5; caras #6D64F0, #4F46E5, #3B32C4) para lo que importa y, para lo secundario, el turquesa (#14B8A6; caras #3ED4C4, #14B8A6, #0E8F82); el material neutro en blanco (#FFFFFF; caras #FFFFFF, #E4E9F2, #CBD4E4); máximo tres colores por pieza. (referencia/f1)
7. La pieza es una escena: representa la idea entera con objetos isométricos —un panel, una fila de tarjetas, barras que crecen, un camino en el piso— para dar el contexto de un proceso o una situación compleja, no un dato suelto. (referencia/f2)
8. Letras y movimiento: Hanken Grotesk (de `_sistema/fuentes/`), números y títulos en 900 y etiquetas en 500, tinta #111827; el texto va siempre plano y de frente, nunca en perspectiva sobre una cara. El movimiento, con resortes (`_sistema/motor/anima.mjs`): las piezas suben y bajan por el eje Z (`pesado`) y giran sobre la retícula (`ui`), y la sombra se achica cuando la pieza salta y crece cuando baja. (referencia/f1)
