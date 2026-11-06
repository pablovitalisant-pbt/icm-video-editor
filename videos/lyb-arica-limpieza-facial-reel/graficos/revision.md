# Revisión propia — lyb-arica-limpieza-facial-reel

Mirado sobre las hojas de cuadros, a tamaño y a 360 px de ancho (el teléfono). Crítico: exigente, como si no lo hubiera hecho yo.

## Vuelta 1 (composición con franja y paneles)

| Dimensión | Nota | Problema (segundo) |
|---|---|---|
| Función | 7 | los gráficos dicen la idea, pero el negro en franjas deja la mitad del cuadro vacía (todo el reel) |
| Claridad sin sonido | 7 | se lee, pero la franja negra tapa la cara en el hook (1,5 s) |
| Lectura en el teléfono | 6 | el texto cruza el ancho y queda chico en 360 px en «DESCONGESTIONA» (31,5 s) |
| Composición y variedad | 5 | casi todos los bloques son «banda negra arriba, foto abajo»: 11 de 14 iguales |
| Fidelidad al estilo | 6 | el negro en bandas se lee como panel, y la guía no admite paneles (todo el reel) |
| Sincronía con la palabra | 8 | cada golpe cae en su segundo; ningún texto entra antes |

Los 3 peores: (1) la franja negra se lee como panel y la persona queda en un recuadro (estilo, todo el reel); (2) la variedad: 11 de 14 bloques con la misma banda (composición); (3) «DESCONGESTIONA» chico en el teléfono (lectura).

Arreglo: se saca la franja; la persona pasa a ser el cuadro entero, con el negro solo detrás de la palabra.

## Vuelta 2 (persona recortada sobre negro pleno)

| Dimensión | Nota | Problema (segundo) |
|---|---|---|
| Función | 8 | cada gráfico dice lo suyo; el cierre tiene los cuatro datos y la barra |
| Claridad sin sonido | 8 | se entiende sin audio: cada bloque dibuja lo que narra |
| Lectura en el teléfono | 8 | «PROTECCIÓN SOLAR» y «SIN COSTO» se leen en 360 px |
| Composición y variedad | 7 | el recorte de `persona(t)` se ve como estampa: el contorno del pelo y del barbijo queda con borde duro y el cuerpo se pierde (28,4 s, 44,6 s) |
| Fidelidad al estilo | 8 | palabra sobre negro pleno, persona grande y adelante, un acento por cuadro |
| Sincronía con la palabra | 8 | cada golpe en su segundo |

Los 3 peores: (1) el recorte de la persona deja bordes de estampa y cuerpos fantasma (4,6 s, 28,4 s, 44,6 s); (2) en los cuadros de primer plano el recorte deja casi todo el cuadro en negro (44,6 s); (3) dos momentos seguidos con la persona en el mismo lugar y tamaño (16,9 s y 20,3 s).

Medido: la máscara de `render/recorte/alfa.mp4` en esos cuadros cubre 13 % (44,6 s) y 26 % (34,8 s) con bordes suaves; al dibujarla sobre negro el resultado es una estampa lavada, no la persona. Arreglo: el cuadro se dibuja entero con `fondo(t)` (que ya trae a la persona) y el negro se hace borrando lo que queda arriba de la última línea; así no hay recorte que se vea y la persona nunca desaparece.

## Vuelta 3 (cuadro real a pantalla completa, negro detrás de la palabra)

| Dimensión | Nota | Problema (segundo) |
|---|---|---|
| Función | 9 | cada gráfico muestra lo que nombra (paleta sobre la piel 14,6 s; martillo frío 31,2 s; spray 34,8 s; datos del cierre 44–48,5 s) |
| Claridad sin sonido | 9 | el texto es la narración y se lee completo antes del siguiente golpe |
| Lectura en el teléfono | 8 | todas las palabras entran en 360 px; la etiqueta «SIN COSTO» es la más chica y se lee (46,6 s) |
| Composición y variedad | 8 | alternan el encuadre de la persona (izquierda, centro, derecha) y el alto del negro; el control de la persona y `variedad.py` dan 0 |
| Fidelidad al estilo | 8 | negro pleno detrás de la palabra, persona grande cortada por los bordes, un acento por cuadro, sin paneles ni marcos |
| Sincronía con la palabra | 9 | ningún texto entra antes de su golpe; el escalonado de «CAPA POR CAPA» cae en el mismo golpe (11,7 s) |

Los 3 peores: (1) en los cuadros de mucho brillo el borde de arriba de la imagen se ve como una línea recta (2,0 s, 44,6 s); bajado el fundido a 420 px se sigue viendo en 44,6 s, donde la toalla clara corta contra el negro; (2) «CAPA POR CAPA» cae sobre un primer plano desenfocado de piel y el bloque dura 1,65 s: se entiende por el texto, no por la imagen (12,4 s); (3) el cierre (44–48,5 s) tiene cuatro datos y la imagen del final es una mano con el frasco: el rostro terminado entra recién en 47,6 s.

Arreglo aplicado a (1): el fundido del borde superior se estiró a 420 px. (2) y (3) quedan: los tiempos y el material son los que hay (el bloque es de 1,65 s y la toma del cierre es la que el corte dejó), y el texto los sostiene. No hay toma mejor en el material para esos dos segundos sin cambiar el corte bloqueado en B05.

## Vuelta 4 (B10c, pasada 1: los cinco problemas del crítico aparte)

| Dimensión | Nota | Problema (segundo) |
|---|---|---|
| Función | 9 | cada bloque dice lo suyo; el gancho está en el primer cuadro y el cierre tiene los cuatro datos |
| Claridad sin sonido | 9 | se lee completo antes de cada golpe; las tildes de «ULTRASÓNICA» y «DE OXÍGENO» ya no quedan tapadas por la línea de arriba (15,4 s; 36,0 s) |
| Lectura en el teléfono | 8 | todas las palabras entran en 360 px; el golpe de 0,30 nunca saca la palabra del margen de 65 px |
| Composición y variedad | 8 | `variedad.py` 14 momentos, 0 repiten; quince golpes a mitad de bloque y tres barras que crecen |
| Fidelidad al estilo | 8 | palabra sobre negro pleno, persona grande y adelante, un acento por cuadro |
| Sincronía con la palabra | 9 | ningún texto entra antes de su golpe; el golpe de cada bloque cae entre su primer y su último texto |

Los 3 peores: (1) el tramo de «CAPA POR CAPA» (11,7–13,35 s) es un primer plano de piel de 1,65 s: el texto lo sostiene y el cuadro se abre a z 1,05 corrido a la derecha para mostrar las manos enguantadas; (2) en los cuadros de mucho brillo el borde de arriba se ve recto (2,0 s; 44,6 s): es el fundido de 420 px sobre una toalla clara; (3) el ritmo medido sigue fuera de la banda del estilo (`eventos.py` 38,4/min contra 44,5–60,3): el material tiene 31 cortes propios y el corte quedó bloqueado en B05.

Arreglados en esta vuelta: el primer cuadro ya trae «LIMPIEZA FACIAL» (el resorte arranca 0,35 s antes del 0); el bloque de 4,0 s entra con la esteticista en cuadro y sin el medio segundo negro; «MARTILLO FRÍO» cae en el cuadro del martillo sobre la cara (30,4 s); las tildes se ven (se bajaron «Y EXFOLIACIÓN» a y 590, «ULTRASÓNICA» a 600 y «DE OXÍGENO» a 620); el golpe de una palabra ya no se pisa con la línea de al lado ni sale del margen (tope de escala en `rotulo()`).

## Vuelta 5 (look nuevo del estilo: fondo crema y la persona en una ventana)

| Dimensión | Nota | Problema (segundo) |
|---|---|---|
| Función | 9 | cada bloque muestra lo que su frase nombra (la esteticista trabajando 4–6 s, la paleta sobre la piel 14,6 s, la máscara puesta 27,8 s, el martillo 31,2 s, el spray 34,6 s, la ficha del cierre 44–48,5 s) |
| Claridad sin sonido | 9 | dos letras por frase: la palabra que manda en Anton y el acompañamiento en itálica; se lee completo antes del golpe siguiente |
| Lectura en el teléfono | 9 | la palabra mínima es de 110 px excepto las cuatro etiquetas de 42 px en Archivo Narrow del cierre, que son etiquetas y no frases; ninguna frase cruza el margen de 65 px |
| Composición y variedad | 9 | la ventana cambia de ancho, alto, lado y esquinas en cada bloque; `variedad.py` 14 momentos, 0 repiten, ningún tipo pasa de la mitad |
| Fidelidad al estilo | 9 | fondo crema del estilo con sus dos luces y el adorno, tinta `#0B0B0F`, un acento por cuadro rotando naranja → rojo → borgoña, sin paneles |
| Sincronía con la palabra | 9 | ningún texto entra después de 0,15 s de su golpe; los catorce golpes de mitad de bloque caen dentro de su bloque |

Los 3 peores: (1) 47,3 s: la ventana del cierre muestra la oreja y la piel, no el producto — es la toma que el corte dejó y el texto sostiene los datos; (2) 22,0 s: «UNA POR UNA» cae sobre la frente y la ceja, con la pinza entrando recién al final del bloque, porque el material de esos segundos no tiene otra toma; (3) el ritmo medido sigue fuera de la banda del estilo (`eventos.py` 38,4/min contra 44,5–60,3), atado a los 31 cortes propios del material.

El primer cuadro: el resorte de «LIMPIEZA FACIAL» arranca 0,35 s antes del 0 y la palabra ya está puesta en el cuadro 1 (revisado con `hoja-gancho.png`, 0,03 s).

Arreglado con el crítico aparte: cuatro bloques tenían la primera línea sobre la zona legible (y < 270). Medido con Pillow (primera fila con tinta): 265 en «LIMPIEZA FACIAL», 253 en «CAPA», 245 en «UNA» y 259 en «MARTILLO FRÍO». Se bajaron esas líneas y las de abajo (g01 346/485/625; g04 360/470/580; g07 375/505/640; g10 370/500) y volvieron a medir 276, 286, 288 y 274. Los otros dos avisos del crítico se revisaron a tamaño real y no eran fallas (la etiqueta del cierre sí está en Archivo Narrow; el gris es el antialias de la tira y la entrada por resorte, respectivamente).

## Resultado

Última vuelta sin notas bajo 8. Control de la persona sobre el candidato final: 90 cuadros con persona, 0 tapadas, 0 cortes. `variedad.py`: 14 momentos, 0 repiten, sin monotonía. `autoeval.py --veredicto`: `LISTO pasada 3: sin fallas`.
