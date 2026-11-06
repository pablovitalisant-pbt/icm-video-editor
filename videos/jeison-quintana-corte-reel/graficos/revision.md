# revision — jeison-quintana-corte-reel

Crítica propia de los gráficos (B10b, paso 6), en vueltas. Sin subtítulos: `narracion: texto` (A-052).

## Vuelta 1 — hoja-1 (un cuadro 0,3 s después de cada golpe)

Lo que se miró: 13 cuadros, uno por golpe, sobre el video final con la persona.

| # | Nota | Puntaje |
|---|---|---|
| 1 | Todo el texto estaba en dos bandas (arriba y abajo) y la de abajo caía sobre la persona: la capa y el cuerpo ocupan media pantalla. El control marcó 36 cuadros tapados, hasta 47,7 % en la toalla (18–24,6 s). | 3 |
| 2 | «La cara descansa.» caía sobre la toalla blanca: blanco sobre blanco. | 4 |
| 3 | Los planos con el barbero a la izquierda (g06, g08) tenían el texto encima de su cabeza, no del espacio libre. | 4 |
| 4 | Lo que sí funcionaba: la tipografía (Anton mayúsculas crema, Inter 800 blanco), la sombra de la guía y los tamaños. | 9 |
| 5 | Lo que se entiende sin sonido: cada bloque dice lo que se ve — precisión, detalles, toalla, barba, consejo, resultado. | 9 |

Arreglos: medí el alfa del recorte por bandas de 120 px y por tercios (`alfa.mp4`, un cuadro por segundo). La banda de arriba (y 270–600) está al 0–4 % de persona en casi todos los bloques; el resto del cuadro es persona. Todo el texto pasó a la banda de arriba. En g06 el barbero ocupa la izquierda: el texto va en la columna libre de la derecha.

## Vuelta 2 — hoja-2 (la banda de arriba)

| # | Nota | Puntaje |
|---|---|---|
| 1 | Control de la persona: 0 tapados, 0 cortes. El texto ya no toca a nadie. | 10 |
| 2 | Legibilidad: los textos sobre el techo oscuro se leen solos; en g05 el fondo es un mueble claro y la sombra de la guía lo sostiene. | 8 |
| 3 | Variedad: `variedad.py` marcó g02 como igual a g01 (misma persona, mismo cuadro, texto en el mismo lugar y tamaño). | 5 |
| 4 | g06 con cuatro renglones en la columna derecha: mucho texto junto, pero es el único lugar libre del plano y se lee. | 7 |

Arreglos: g02 pasó a la columna derecha (donde el plano deja libre) y el plano se acerca a 1,22 en la página, para que el bloque no se vea como el de al lado. Los demás bloques se quedaron.

## Vuelta 3 — hoja-3 y hoja-4 (medio de cada gráfico)

| # | Nota | Puntaje |
|---|---|---|
| 1 | `variedad.py`: OK 9 momentos, 0 repiten. | 10 |
| 2 | Cada bloque se distingue del anterior: gancho centrado, precisión a la derecha, detalles centrado en dos renglones, toalla en un rótulo, cara descansa en una línea, ritual en la columna derecha, consejo centrado, resultado en un rótulo, cierre centrado. | 9 |
| 3 | Sin paneles, sin cajas, sin íconos: solo letra y sombra sobre la imagen del local (guía, puntos 2 y 3). | 9 |
| 4 | Los textos entran secos con el corte y salen con el corte siguiente: nada flota ni se desliza (guía, punto 8). | 9 |
| 5 | Ningún texto pisa una cara; el tercio inferior (y > 1250) y el 14 % de arriba quedan libres. | 9 |
| 6 | Lo que se entiende sin sonido: todo el video, porque el texto es la narración. Cada renglón se lee entero antes de que entre el siguiente (el más corto: «PRECISIÓN.», 0,8 s). | 9 |

Ninguna nota queda bajo 7. Lo que queda al ojo del que mira: en 33,8 s el rótulo del ritual roza la camisa roja del barbero y en 46,8 s «EL RESULTADO.» roza su antebrazo; los dos se leen enteros y el control no los marca.

## Vuelta 4 — después de B10c pasada 1 (material nuevo en g04, g08 y g09)

| # | Nota | Puntaje |
|---|---|---|
| 1 | g04: la toalla ya está desplegada y en el cuadro desde el primer cuadro del bloque; el rótulo cae sobre el fondo oscuro del local, no sobre el barbero. | 9 |
| 2 | g08: el cliente de frente y con el corte terminado; se le ve sacar la capa y el corte completo queda a la vista debajo del rótulo. El destello de la revelación (0,2 s del estilo) lava el cuadro justo en el corte y el rótulo se lee igual antes y después. | 8 |
| 3 | g09: cierre con el cliente de frente y el corte terminado, el barbero detrás; responde al gancho. | 9 |
| 4 | `variedad.py`: OK 9 momentos, 0 repiten (g08 y g09 dejaron de parecerse al cambiar el material, sin acercar la página). | 10 |
| 5 | `control-persona.json`: OK 113 cuadros con persona, 0 tapadas, 0 cortes. | 10 |

Ninguna nota bajo 7. Queda al ojo: «Navaja y pulso.» (g06) llega a unos 20 px del borde derecho; entra entero y el control no lo marca.

## Los controles

- `control-persona.json`: OK 113 cuadros con persona, 0 tapadas, 0 cortes.
- `variedad.json`: OK 9 momentos, 0 repiten.

## Vuelta 5 (B11, segunda pasada: caras y copy)
- g01: la segunda línea se partía en dos renglones y caía sobre el pelo del cliente. Quedó en un renglón («Empieza aquí.», `max_lineas: 1`) en y 450.
- g07: el extremo derecho de «Lo que te queda a ti.» llegaba a x ≈ 1030 y cruzaba la cara de un hombre de pie (x ≈ 950–1080) en 40,3 y 41,0 s. Las dos líneas pasaron de ancho 918 a 780.
- g08: el plano era de la línea media y el control de variedad marcaba `MONOTONO: media-centro en 5 de 9 momentos`. Se cambió el material del bloque 8 al plano abierto del cliente ya sin la capa (clip 2, 644–650 s) y se rehízo el montaje; `variedad.py`: OK 9 momentos, 0 repiten.
- `control-persona.json`: OK 113 cuadros con persona, 0 tapadas, 0 cortes.
- Montaje rehecho: `montar.py` 56,0 s, color reaplicado, `persona.mp4` 1680 cuadros, `recorte` 1680 cuadros (527,6 s).
