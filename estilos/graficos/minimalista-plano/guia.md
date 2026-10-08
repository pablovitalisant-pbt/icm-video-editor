# Minimalista Plano — gramática del look

Sale de `referencia/f1` (la descripción) y de `referencia/f2` (los enlaces). Se toma su gramática, nunca su contenido (no se copian sus pantallas, textos ni dibujos).

1. Material de las piezas: formas geométricas planas —rectángulo, círculo, triángulo, cuña y barra— de relleno liso. Sin degradado, sin sombra, sin textura, sin ruido y sin volumen: lo que en otros look es brillo o relieve, aquí es una forma más. (referencia/f1, referencia/f2)
2. Fondo: casi todo el cuadro queda liso y vacío. Cuando una pieza necesita fondo propio, es un rectángulo liso de esquinas rectas (radio 0 a 8 px), no una tarjeta flotante; el color de ese fondo es el crema #FBF6F0 o la tinta #1D2A4C, nunca un degradado. (referencia/f1, referencia/f2)
3. Acento: cinco colores, sacados de las fuentes: coral #FF4400 (el principal), ámbar #FBB931, verde #30BD6F, azul #5DADF4 y tinta #1D2A4C. Una pieza usa como máximo tres, y uno manda; los números van en coral o en tinta. (referencia/f2)
4. Letras: Hanken Grotesk (de `_sistema/fuentes/`): palabra y número en 700; etiqueta en 400 con un poco de tracking. La jerarquía la hacen el peso y el tamaño, nunca el color, las mayúsculas sostenidas ni una caja alrededor. (referencia/f1, referencia/f2)
5. Cómo se arma una pieza: una idea por pieza, alineada a dos o tres columnas imaginarias; primero la forma, después el número o la palabra y por último la etiqueta. Lo que se dice se dibuja con una forma simple (una barra que crece, un círculo que se llena, dos bloques que se comparan), no con renglones de texto ni con láminas de título. (referencia/f1, referencia/f2)
6. Íconos: se dibujan con las formas del motor (trazo y relleno), un solo color y dos o tres trazos gruesos; nunca relleno y borde a la vez, nunca con detalle adentro. (referencia/f1)
7. Aire: margen amplio y parejo (nunca menos de 65 px de los lados del lienzo) y separación clara entre los elementos: nada se toca ni se pega al borde de su lugar. El vacío es el fondo; adentro de una pieza no queda hueco. (referencia/f1, referencia/f2)
8. Movimiento: resortes de `_sistema/motor/anima.mjs` (`ui` para barras y bloques, `pesado` para números y palabras), con recorridos cortos: las formas crecen desde el punto que marca el dato (una barra desde su base) y se desplazan y escalan, nunca giran ni rebotan. Nada entra solo con opacidad. (referencia/f1)
