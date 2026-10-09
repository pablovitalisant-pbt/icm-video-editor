# DIRIGIR — cómo se decide y se revisa el tratamiento gráfico de un video

Lo usa B10b (`etapas/B10b_graficos/CONTEXT.md`). Para qué está un gráfico: `_sistema/graficos/FUNCIONES.md`. Cómo se escribe y se renderiza: `_sistema/motor/CONTEXT.md`. El look: el estilo de gráficos del video (`estilos/graficos/<graficos>/guia.md` y su `referencia/`).

## Libertad

Quien hace los gráficos decide qué se ve en cada momento: qué se escribe (o si no se escribe nada), qué se dibuja, dónde, de qué tamaño y cómo se mueve. Puede usar toda la pantalla, también encima del cuerpo; dividirla en dos o más; achicar, mover, recortar o desenfocar a la persona; pasar un momento a un gráfico a pantalla completa; o cualquier otra forma que ayude a entender lo que se dice. Las ideas, sus funciones y sus golpes vienen del plan (B06); cómo se muestran, no.

## Lo único fijo

- Cada gráfico cumple su `funcion_grafico` y ayuda a entender; si en la práctica no aporta, ese momento va sin gráfico y se dice en `tomas.md`.
- Cada cosa que muestra lo que se dice aparece en su palabra (a más tardar 0,15 s después de su golpe), nunca antes.
- La persona se ve hablando casi todo el tiempo; cuando está a la vista, no se le tapan los ojos ni la boca.
- Lo que hay que leer no va en el 14 % de arriba ni en el 35 % de abajo de la pantalla (la interfaz de la aplicación lo tapa), ni a menos de 65 px de los lados.
- Se lee en un teléfono: el texto principal de 56 px o más, y ningún texto de menos de 36 px (nada de etiquetas diminutas: si no se lee, no va).
- La pantalla no queda medio vacía: si la persona se achica o se corre, lo que se libera lo ocupa el gráfico o la persona; no queda media pantalla de solo fondo.
- El material puede traer rótulos o logos quemados: no se repiten con otro igual; si estorban, se tapan o se recorta la persona para sacarlos.
- Si el estilo de edición lleva subtítulos (`graficos/subtitulos.json`), se ven siempre que hay un bloque: ningún gráfico les pasa por encima ni los tapa, y la persona no queda debajo de ellos con la boca tapada. Su altura en cada toma la decide la composición y se escribe en `tomas.md` (por defecto, `centro_y_completa` del estilo; en pantalla partida, sobre la costura).
- La persona va adelante (A-045): ningún gráfico se dibuja encima de ella; los gráficos van detrás o al lado. Encima de la persona solo van los subtítulos (que no le tapan la boca). La excepción es un momento de zona `pantalla`, donde la persona no se ve. Para mostrarla dentro de una ventana o una forma, se la recorta con `clip`; taparle el cuerpo con una tira, un papel o un panel es taparla.
- El borde cortado de la persona (A-045): cuando el encuadre le corta la cabeza, los hombros o un brazo, su silueta toca el borde de su cuadro y ese corte es una línea recta. Ese borde va siempre pegado al borde de la pantalla (la persona grande, apoyada arriba, abajo o al costado); nunca se achica ni se baja a la persona de modo que la línea recta quede a la vista. Si un momento necesita a la persona chica, se elige un tramo donde no esté cortada o se muestra en una ventana con su fondo.
- Las cosas se dibujan con pictogramas (A-047): un objeto, una persona, un lugar o un símbolo sale de los pictogramas del motor (`_sistema/motor/CONTEXT.md`, "Pictogramas"), tratados como dice la guía del estilo; a mano solo geometría simple (flechas, líneas, subrayados, marcos, cifras). Los gráficos de datos (barras, tortas, líneas de tiempo, proporciones, diagramas, comparaciones) no son cosas: se dibujan con código, con el look del estilo, como siempre; un pictograma puede acompañarlos (la figura de cada barra, el ícono de cada paso).
- Nada de adorno (A-044): cada pieza representa algo que se dice en ese momento o el tema del video; una pieza que solo llena o "da onda" no va.
- Con subtítulos, ningún texto de un gráfico repite las palabras del subtítulo que está en pantalla al mismo tiempo (A-044): el gráfico muestra lo que las palabras no muestran (la imagen, el dato, la relación).
- Dos momentos seguidos no tienen la misma composición (dónde está la persona y qué ocupa la pantalla).
- Prohibido: título centrado sobre un degradado, todo entrando con un fundido, rótulos en las esquinas, marcos alrededor del cuadro, explosiones de partículas.

## El plan (`graficos/tomas.md`)

Por cada golpe fuerte de cada gráfico: la función que cumple, qué entiende el espectador sin sonido gracias a él, la composición (dónde está la persona, qué ocupa la pantalla) y cómo entra y sale cada cosa. Un momento puede decir "sin gráfico", con su motivo.

## La crítica propia (en B10b, antes del render)

Sobre cada hoja de cuadros, mirada como un director exigente que no hizo el trabajo, y también reducida a 360 px de ancho (el teléfono). Nota de 1 a 10 a: función (cada gráfico cumple la suya y aporta a entender), claridad sin sonido, lectura en el teléfono, composición y variedad, fidelidad al estilo, sincronía con la palabra. Cada nota bajo 8 lleva su problema con su segundo. Se anotan en `graficos/revision.md` las notas y los 3 peores problemas; se arreglan; se saca la hoja siguiente. Dos vueltas como mínimo y cuatro como máximo: quien hace el trabajo se pone más nota de la que merece, así que la revisión que manda es la de B10c, con un crítico aparte.
