# Liquid Glass — gramática del look

Sale de `referencia/f1` (todos los puntos). Se toma su gramática, nunca su contenido (no se copian sus pantallas, textos ni íconos).

1. Vidrio real: esquinas muy redondeadas (radio 40 a 60 px), relleno violeta oscuro translúcido (el violeta profundo del fondo al 65 % sobre la persona desenfocada: esa base oscura es lo que hace que el texto blanco se lea sobre cualquier fondo; el relleno claro no: sobre un librero o una pared clara, el blanco desaparece), borde blanco fino de 2 px; detrás, la persona misma desenfocada (`ctx.filter = 'blur(...)'` sobre su cuadro, recortado a la forma del panel): vidrio esmerilado, nunca una caja opaca. Lo claro del vidrio son el borde, la línea de luz y el brillo del punto 5, nunca el relleno.
2. Fondo vivo: manchas radiales magenta → naranja → violeta que derivan lento; sobre la persona, en modo `screen` y suaves: tiñen, nunca tapan. Donde no está la persona, el violeta profundo de la referencia (#2A0A5E a #4A0E8F).
3. Acento: degradado naranja → magenta (#FFB21A → #FF2E9A) en píldoras, barras, arcos y círculos de íconos; los datos van montados en ese color, no en texto plano.
4. Letras (de la marca): valor o título grande en HankenGrotesk 700 blanco; etiquetas en ArchivoNarrow mayúsculas con tracking ancho.
5. Brillo líquido: una banda diagonal blanca muy suave barre cada pieza de vidrio al entrar, y una línea de luz de 3 px vive en su borde de arriba.
6. Íconos: dentro de círculos con el degradado del acento, de línea blanca, grandes y simples.
7. Aire: pocos puntos blancos diminutos, solo en los márgenes, nunca sobre la cara.
8. Movimiento: todo con resortes (`_sistema/motor/anima.mjs`): el vidrio entra con `ui`, los números y los marcadores con `pesado`; el texto dentro de un panel que cambia entra después del cambio y sale antes del siguiente.
