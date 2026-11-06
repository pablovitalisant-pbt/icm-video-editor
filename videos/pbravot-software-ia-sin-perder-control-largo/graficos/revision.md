# revision.md - critica propia de los graficos (B10b paso 6)

Otro agente retomo el video en este paso: index.html, tomas.md y textos.json ya estaban escritos; solo habia una hoja de prueba (hoja-0, 4 cuadros sin la persona).

## Vuelta 1 (hoja-1 a hoja-5: un cuadro 0,3 s despues de cada golpe y uno al final de cada grafico, 115 cuadros; hoja-6: los cuadros que marco el control)

Notas: funcion 8, claridad sin sonido 8, lectura en el telefono 7, composicion y variedad 5, fidelidad al estilo 7, sincronia 8.

Los 3 peores problemas:
1. Composicion (5): en V y R (58-73 s, 97-114 s, 128-161 s, 222-230 s, 247-266 s, 315-322 s, 329-344 s) la persona recortada y achicada dejaba a la vista el borde recto de su cuadro cuando las manos llegan al costado; en I y D (36,5 s, 121,5 s, 190 s, 217,5 s, 284 s, 301,5 s) las manos pasaban por encima del estudio, tapaban textos ("Software en produccion", la lista de riesgos) y quedaban cortadas en recto. Control de la persona: 53 CORTE y 4 TAPADA.
2. Lectura (7): en g21 (329,9 s) la cruz tapaba la palabra "todo" de "Cambiar todo de una vez"; en g13 (218 s) el rotulo "fuera" quedaba en x 1810-1900, fuera de la zona segura y a 40 px.
3. Variedad (5): g03-g04 y g17-g18-g19 eran la misma composicion en espejo (I, D, I) con menos de 1 s entre una y otra.

Arreglos en index.html:
- V y R: la persona va en una ventana con su fondo real (640 x 728, abajo a la izquierda o a la derecha, esquinas redondeadas, borde de luz de contra); la ventana nace del cuadro entero y vuelve a el al salir.
- I y D: el estudio pasa de 860 a 800 px, la persona se corre 440 px (I) o 400 px (D) y se dibuja solo en su lado; lo que entra al estudio queda detras.
- g21: la cruz va a la izquierda de la caja (x 880). g13: "Quedan fuera del primer slice", 44 px, centrado bajo las tarjetas (y 846).
- g03 pasa a V; g09, g13 y g17 a D; g18 a R (contenido corrido con OFFX).

## Vuelta 2 (hoja-7 y hoja-8: los cuadros de las composiciones cambiadas)

Notas: funcion 8, claridad sin sonido 8, lectura en el telefono 7, composicion y variedad 8, fidelidad al estilo 7, sincronia 8.

- Control de la persona: 0 CORTE, 4 TAPADA (121,5 s 24,5 %; 125,5 s 12,9 %; 286,5 s 15,9 %; 287 s 26 %). Son dos gestos con los brazos abiertos (g09 y g17): una mano sale del cuadro o queda detras del estudio durante 1 s. Ningun grafico tapa la cara. No se arreglo: para sacarlo habria que pasar esos dos graficos a pantalla completa (10 y 20 s sin la persona). Queda para la parada de B11.
- variedad.py: OK 37 momentos, 0 repiten.
- Lectura (7): las etiquetas grises de 38-40 px (g10 "Decide y revisa", g03 "empresas con alto volumen de mercaderia") cumplen el minimo de 36 px pero son lo mas chico del video.
- Fidelidad (7): las piezas con volumen, el piso y el halo estan; el reflejo de las piezas en el piso (guia.md punto 4) no se dibuja.
- Sin subtitulos (el estilo de edicion no los lleva): textos_graficos.py no corre.