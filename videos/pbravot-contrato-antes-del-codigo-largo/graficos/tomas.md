# tomas — pbravot-contrato-antes-del-codigo-largo (liquid-glass, largo 16:9)

Pedido de Pablo que manda sobre la guia: todos los fondos claros. La guia pide vidrio con relleno violeta oscuro y fondo violeta profundo; aqui el vidrio es claro (blanco al 58 % sobre lo de atras desenfocado, borde blanco de 2 px, linea de luz arriba, brillo diagonal al entrar) y el texto va en violeta profundo #2A0A5E (lo que hace legible el texto sobre vidrio claro). El fondo, cuando la persona se recorta, es pastel (blanco lila a rosado) con manchas magenta, naranja y violeta suaves que derivan lento. El acento sigue igual: degradado naranja a magenta en circulos de iconos, numeros, barras y pildoras; pictogramas fill blancos sobre ese degradado. Letras: Hanken Grotesk 700/800 para lo que se lee, Archivo Narrow mayusculas con tracking para etiquetas.

Composiciones (la persona siempre adelante; las piezas van detras o al lado):
- REAL: el cuadro de la persona tal cual (pared crema, plantas, girasoles), panel de vidrio a la izquierda (x 96-620), la persona recortada se dibuja otra vez encima.
- P-DER / P-IZQ: la persona recortada sobre el fondo pastel, corrida a la derecha (+380 px, 92 %) o a la izquierda (-420 px, 90 %), apoyada abajo; el lado libre lo ocupa el grafico.
- P-CENTRO: persona recortada al centro (82-85 %), piezas a los dos lados.
- VENTANA: la persona con su fondo real dentro de una ventana de vidrio a la derecha; el grafico ocupa la izquierda.

| Grafico | Ventana (s) | Funcion | Composicion | Golpes: que se entiende sin sonido |
|---|---|---|---|---|
| g01 | 4,08-17,11 | refuerzo de guion | P-DER | agrega: tarjeta "Tu pedido a la IA" con la frase pedida · todos: tarjeta "La IA exporta: TODOS los pedidos" con 6 filas llenas · pantalla: tarjeta "Tu querias: solo los de la pantalla"; en la tarjeta 2 quedan 2 filas vivas y 4 se apagan |
| g02 | 26,88-45,05 | refuerzo de guion | REAL | pausa: "Pausa obligatoria antes del codigo" (mano) · claras: "Que debe quedar claro" (lista) · tres: tres circulos 1-2-3 "3 preguntas" |
| g03 | 56,88-80,06 | simplificacion de datos | P-IZQ | cuatro dudas en una grilla 2x2, una por golpe: todos los pedidos (lista), solo los filtrados (embudo), Excel o CSV (archivo), quien puede usarlo (personas) |
| g04 | 83,94-99,61 | refuerzo de guion | P-DER | contrato: "CONTRATO" grande con apreton de manos · construir: "Que se construye" · quedo: "Como saber si quedo bien" · malentendidos: "Sin malentendidos"; la tarjeta crece con cada fila |
| g05 | 103,72-128,29 | simplificacion de datos | VENTANA | el contrato del ejemplo como documento: boton para exportar, solo los filtrados, archivo CSV, sin pedidos: mensaje y sin archivo vacio |
| g06 | 134,38-172,01 | segmentacion del contenido | P-CENTRO | las tres preguntas numeradas a la izquierda, una por golpe · decidir: a la derecha "Sin respuesta: falta decidir" |
| g07 | 178,90-194,30 | sustitucion de lo invisible | P-IZQ | afecta: nodo "Boton nuevo" con "¿Afecta otras partes?" · menu, permisos, filtros: tres nodos que se conectan con lineas que se dibujan |
| g08 | 216,86-246,60 | simplificacion de datos | P-CENTRO | agrega: tarjeta "Acuerdo vago" · demasiadas: tres signos de pregunta y X · Excel: tarjeta "Acuerdo claro" · mensaje: fila "Sin resultados: mensaje, ningun archivo" y sello |
| g09 | 259,09-272,56 | refuerzo de guion | REAL | bloqueante: candado "FASE A · BLOQUEANTE" · Owner: "Tu apruebas" (persona y sello) |
| g10 | 285,65-303,88 | refuerzo de guion | P-IZQ | dos barras: "Cambiar una frase ahora" (barra corta) y "Descubrirlo despues" (barra larga, reloj de arena) |
| g11 | 309,28-324,63 | refuerzo de guion | P-DER | repaso en tres filas con check: aclarar, revisar, aprobar |
| g12 | 339,70-355,76 | refuerzo de guion | REAL | la plantilla para comentarios en dos renglones · riesgos: pildora "Proximo video: riesgos y pruebas" |

Entradas: cada pieza entra en su palabra con resorte `ui` (vidrio) o `pesado` (numeros, titulos grandes) y un brillo diagonal; al cerrar la ventana del grafico, corte seco a la persona (estilo de edicion: corte seco). Cierre: fundido a negro de 0,4 s (render).
