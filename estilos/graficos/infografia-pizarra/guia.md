# Infografía y Pizarra — gramática del look

Sale de `referencia/f1` (la descripción de Pablo: la pizarra que imita una mano dibujando y la infografía que convierte datos en relato) y de `referencia/f2` y `referencia/f4` (los dos artículos que nombran el tipo: "Whiteboard Animation" y "Infographic and data-in-motion" en f2; "Whiteboard Videos" e "Infographic Animation Videos" en f4). Se toma su gramática, nunca su contenido (no se copian sus pantallas, textos ni íconos).

1. Pizarra blanca: el fondo es el tablero, liso y casi blanco (#FBFBF8), con la textura apenas insinuada (unas manchas del mismo tono al 3 %). Nada de marcos ni bordes alrededor del cuadro: el tablero es la pantalla entera. El tablero cubre a la persona, que no desaparece: va en una ventana sobre el tablero —un recorte suyo contorneado a mano, que se sale por el borde del cuadro que toca— y el dibujo ocupa el resto, siempre sin taparle los ojos ni la boca. (referencia/f1, referencia/f4)

2. Todo se dibuja a mano alzada: cada línea, círculo, flecha y letra está hecha de trazos con temblor (`rng` con semilla, unos 2 px de desvío), sin regla. Un rectángulo es un trazo que no cierra del todo; un círculo, dos vueltas de mano que se pisan. (referencia/f1)

3. El trazo se dibuja en vivo: cada pieza aparece trazándose en el sentido en que se escribe o se dibuja (el contorno primero, el relleno después, y el subrayado al final), nunca entera de golpe. Es el "mimics a hand drawing graphics onto the screen in real time" de la descripción: el trazo se revela, con un punto de marcador al frente. (referencia/f1)

4. Marcador: el trazo es de punta redonda y ancho parejo (8 a 14 px), tinta casi negra (#242424) para lo que se dice, y un marcador de acento dibuja lo que importa —subrayados, un círculo alrededor del dato, una flecha— en azul marcador (#2563EB) o rojo marcador (#E11D48); el resaltador amarillo (#FDE68A al 55 %) va detrás de la palabra, medio salido por abajo, como trazo plano. (referencia/f1)

5. Datos como dibujo: barras, columnas, una torta en gajos, una línea con puntos y un número grande que cuenta mientras sube. Cada dato vive dentro de lo que se dibuja (la barra es un trazo relleno con rayado a mano, no un bloque de color); los ejes son dos líneas trazadas a mano y las etiquetas van manuscritas; los datos se cuentan como un relato que fluye, no como una lámina quieta. (referencia/f1, referencia/f2, referencia/f4)

6. Letras: títulos, etiquetas, números y anotaciones en Caveat (manuscrita, de `_sistema/fuentes/`), peso 700 para lo grande y 400 para lo escrito al margen; los textos de apoyo (un párrafo corto, una unidad, la fuente de un dato) en Hanken Grotesk 600 con la tinta del trazo. Los números grandes van a mano alzada, en Caveat 700, con el mismo temblor del resto. (referencia/f1)

7. Íconos y conectores: garabatos de una sola línea —bombilla, persona, reloj, carpeta, engranaje— dibujados a mano y sin relleno, y flechas trazadas a mano con la punta abierta que unen una idea con la siguiente. Las cajas y los párrafos que encierran algo se trazan alrededor, dejando el renglón libre de aire; se agrupa con corchetes de llave, no con líneas rectas. (referencia/f1, referencia/f4)

8. Aire y movimiento: una idea por vez en su zona, con el resto del tablero limpio, y hasta tres colores por pieza (tinta, acento, resaltador). El movimiento es con resortes (`_sistema/motor/anima.mjs`): el progreso del trazo es un resorte `normal` (entra dibujándose y se detiene), el resaltador cae con `jugueton`, y los números y las barras con `pesado`; al cambiar de idea, lo trazado se borra hacia atrás antes de que entre lo siguiente. (referencia/f1)

No usado: referencia/f3 (Medium responde 403), referencia/f5 (el catálogo de Jitter solo confirma que los charts son parte del género), referencia/f6 (Pinterest carga por JavaScript) y referencia/f7 (Dribbble devuelve 0 bytes).
