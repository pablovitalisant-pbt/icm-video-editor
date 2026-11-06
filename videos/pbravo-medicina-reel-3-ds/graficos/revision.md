# revision — la crítica propia de los gráficos (B10b paso 6)

Miro cada hoja como un director exigente que no hizo el trabajo, y también reducida a 360 px
de ancho (el teléfono). Vuelta 1: `hoja-1.png` (24 cuadros) y `hoja-2.png` (21 cuadros), con un
cuadro 0,3 s después de cada golpe y uno en medio de cada gráfico.
Los tres problemas de cada vuelta van con su segundo; los arreglos, con lo que cambió en
`index.html`.

## Vuelta 1

| Nota | Qué | Por qué |
|---|---|---|
| 4 | función | el cierre (54,70–55,40) no se lee: la placa amarilla queda debajo de la persona y del subtítulo; el espectador no recibe la pregunta |
| 7 | claridad sin sonido | las piezas de cada momento se entienden (hospital, virus, jeringa, los pasos numerados), pero el cierre no dice nada |
| 6 | lectura en el teléfono | el texto del cierre baja a ~40 px de altura real: ilegible a 360 px de ancho |
| 6 | composición y variedad | la piecería se apila en las esquinas de arriba (y 330–660) y deja la mitad de abajo del costado vacía; el cierre no tiene composición |
| 6 | fidelidad al estilo | la ventana de papel se pierde: el borde claro (#FFFDF8) no se distingue del guardapolvo blanco y no se ve la trama, así que el recorte no se lee como papel pegado |
| 9 | sincronía con la palabra | cada pieza entra en el segundo del golpe que le toca (0,00 s de adelanto), con el resorte `jugueton` |

**Los 3 peores**

1. 54,70 s — el cierre: la placa está detrás de la persona y el texto no se lee.
2. 3,77 s — la ventana no se lee como recorte: sin filo oscuro, el papel se confunde con el guardapolvo.
3. 45,34 s — la columna de piecería queda con la mitad de abajo vacía (calendario y flecha en y 660–1150, el resto papel liso).

**Arreglos (vuelta 2)**

1. El cierre tiene su propia composición (`lay: cta`): la placa de papel arriba (70, 300, 940 × 520,
   letra medida para 5 renglones) y la persona abajo, más chica (esc 0,62), sin pisarse; el
   subtítulo de ese momento sube a y 900 para no caer sobre la cara (A-045).
2. La ventana lleva filo de tinta (#0D0D0D, 32 px) por fuera del borde de papel (20 px) y la
   trama de imprenta; el grano del fondo sube a 5,5 %.
3. Piezas más grandes (220 → 250 px), corridas dentro de la zona segura (x ≥ 70, x ≤ 1010) y
   repartidas en la columna; el cierre deja de ser la única pieza del momento.

## Vuelta 2

| Nota | Qué | Por qué |
|---|---|---|
| 9 | función | cada momento dice lo suyo; el cierre ahora se lee entero |
| 9 | claridad sin sonido | hospital → ¿CUÁL? → 3.º/2.º/1.º → RARAS tachado → PERMISO → los 3 pasos → los 4 pasos: la historia se sigue a cuadro cerrado |
| 9 | lectura en el teléfono | los textos de gráfico (56–130 px) se leen a 360 px; el subtítulo es el del estilo (64 px), no se toca |
| 8 | composición y variedad | la ventana alterna derecha/izquierda/centro y la piecería cambia de lado y de forma; en las tomas de dos piezas la mitad de abajo del costado queda con papel solo |
| 8 | fidelidad al estilo | filo de tinta, borde de papel, trama, sombra dura (12, 16), piezas de color plano con borde de papel, trazos de tinta de 6 px, todo con resorte |
| 9 | sincronía con la palabra | las 35 piezas entran en el segundo de su golpe, ninguna antes |

**Los 3 peores de esta vuelta**

1. 25,00 s — la parte de arriba del pelo queda cortada por la ventana cuando levanta la cabeza (los ojos y la boca nunca quedan tapados: es recorte, no falla).
2. 55,30 s — el subtítulo del cierre cae sobre la línea del pelo (permitido: sobre la persona solo va el subtítulo).
3. 41,02 s / 45,34 s — el costado queda con papel solo en la mitad de abajo.

Control: `textos_graficos.py` → `OK 14 textos, 0 repiten` (código 0); control de la persona →
`OK control: 114 cuadros con persona, 0 tapadas, 0 cortes` (código 0). Dos vueltas; manda la
revisión de B10c, con un crítico aparte.
