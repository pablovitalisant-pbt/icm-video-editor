# REVISAR — cuándo un gráfico está bien hecho

> Del motor anterior a A-039 (2026-10-08). Las etapas usan `_sistema/graficos/FUNCIONES.md` y `_sistema/graficos/DIRIGIR.md`; este archivo queda para leer los videos hechos antes.

Lo usa quien escribe un gráfico, antes de darlo por terminado, y quien revisa el video. Se revisa mirando cuadros del gráfico (hoja de cuadros), no leyendo el código. El movimiento (puntos 7, 8, 13 y 15) se mira en tiras de cuadros seguidos, no en cuadros sueltos: las deja `movimiento.py` (`_sistema/herramientas/CONTEXT.md`). Cómo se revisa el candidato ya renderizado antes de mostrárselo a Pablo: `_sistema/graficos/CRITICA.md`.

Un gráfico pasa si cumple TODO:

1. Idea: sin sonido y en 2 segundos se entiende de qué trata, y es lo que dice su `idea`.
2. Específico: muestra lo concreto de su `contenido` (los nombres, números y objetos de ese momento). Si le cambias el texto por el de otra idea y sigue sirviendo, no pasa.
3. Imagen: cada elemento importante se muestra con el recurso visual del estilo (la sección 5 de su `DESIGN.md`: una pieza de interfaz, una ilustración, un pictograma, una captura...), no solo con una caja con una palabra, y se reconoce al instante sin leer su rótulo: tapando el texto, alguien que no vio el video dice qué es. Si deja la duda, se cambia por la imagen más directa. Esa imagen es la protagonista: en todo gráfico que no sea de forma `frase`, ocupa más superficie que el texto y no mide menos que el mínimo del `DESIGN.md`. Un ícono chico al lado de un renglón de texto es una lista de una presentación, no un gráfico.
4. Look: colores, tipografías, formas y movimiento son los del `DESIGN.md` del estilo, sin nada inventado afuera de él.
5. Legible en un teléfono: ningún texto por debajo del tamaño mínimo del `DESIGN.md`; contraste alto contra lo que tiene detrás (si va sobre el video, lleva fondo propio, borde o sombra); nada cortado ni fuera de la zona segura.
6. La cara: no tapa ojos ni boca de la persona (zona `rasgos` del paquete), salvo que la zona sea `pantalla`.
7. Ritmo: cada cosa aparece cuando se dice, nunca antes (lo que entra antes de nombrarse distrae); el gráfico se arma por partes y ninguna parte queda quieta más de lo que dura su frase; lo último que aparece queda a la vista al menos un segundo antes de que el gráfico empiece a salir; sale limpio antes de que termine su ventana.
8. Movimiento con intención: lo que entra lo hace desde un lugar que tiene sentido (una flecha se dibuja en su dirección, un número cuenta, una lista se apila); nada parpadea ni se mueve porque sí.
9. Terminación: alineaciones exactas, márgenes parejos, sin elementos que se pisan, sin un renglón que pisa al de arriba. Ninguna letra toca ni pasa el borde de su bloque: entre el texto y el borde hay aire a los cuatro lados.
10. Variedad: no repite la composición del gráfico anterior del mismo video.
11. Tamaño: aprovecha el lugar que tiene. A pantalla completa, el contenido ocupa al menos el 70 % del ancho y el 75 % del alto de la zona segura, sobre un fondo que cubre todo el lienzo. En un panel, lo llena, y el fondo del panel llega hasta el borde de arriba del lienzo y a todo el ancho (no queda una franja sin usar sobre el gráfico). En una franja libre, ocupa al menos la mitad de su ancho y de su alto. Un dibujo chico perdido en un fondo grande no pasa. Lo que cuenta son los dibujos y las letras: una tarjeta más grande que lo que tiene adentro no aprovecha el lugar, lo tapa (regla 18 de `_sistema/hyperframes/CONTEXT.md`). En un gráfico de zona `pantalla` el lugar es la zona segura: lo que queda arriba y abajo de ella lleva solo el fondo.
12. Sin relleno: no hay rótulos que nombran el tipo de gráfico ("COMPARACIÓN", "TRES PASOS", "LISTA") ni títulos que repiten lo que la persona ya está diciendo. Todo texto en pantalla aporta algo que el dibujo no dice solo.
13. Entrar y salir (A-033): ninguna entrada ni salida es solo opacidad (un fundido). Cada cosa entra y sale de una de las maneras de `_sistema/hyperframes/CONTEXT.md` ("Entrar, salir y quedarse"), con la dureza de resorte que el `DESIGN.md` §7 del estilo le da a ese tipo de elemento. El texto de una caja que cambia de forma no se ve mientras la caja cambia.
14. Profundidad: lo de adelante se separa de lo de atrás con sombra de contacto, superposición o tamaño, nunca con brillo alrededor de las piezas. Un texto no queda centrado en un campo vacío.
15. Vivo: lo que se queda en pantalla más de 2 s no queda muerto: hace lo que el `DESIGN.md` §7 del estilo dice para el reposo.
16. Sin lugares comunes: título centrado sobre un degradado, todo entrando con el mismo fundido, etiquetas en las esquinas, marcos alrededor del cuadro, explosiones de partículas, giros, fallas digitales, destellos de luz, rebote en el texto. Salvo que el `DESIGN.md` del estilo lo pida con esas palabras.

Si falla un punto, se corrige el gráfico y se vuelve a mirar. Tres vueltas sin lograrlo: se simplifica el gráfico (menos elementos, la misma idea) antes de seguir intentando lo mismo.
