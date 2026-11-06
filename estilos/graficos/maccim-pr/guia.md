# maccim-pr — gramática del look (reels de barbería)

Sale de las fuentes con texto en pantalla (referencia/f4, referencia/f6, referencia/f7). Se toma su gramática, nunca su contenido (no se copian sus frases, marcas ni escenas).

1. Material: nada de paneles ni cajas llenas. Las piezas son texto y líneas finas directamente sobre la imagen del local; la imagen nunca se tapa ni se oscurece entera. (referencia/f4, referencia/f6, referencia/f7)
2. Fondo: la persona y el local, sin tocar. Si un texto no se lee sobre un fondo claro, se le da una sombra más densa, nunca una caja. (referencia/f4, referencia/f7)
3. Color: blanco #FFFFFF y crema #FFF8E7 para el texto; acentos solo de significado: verde #3DBE3A (sí, ✓) y rojo #E0262B (no, ✗). Sombra negra rgba(0,0,0,0.85), desenfoque 12 px, caída 3 px (sobre fondos cargados no basta menos: muestra de G02). Sin otros colores. (referencia/f6, referencia/f7)
4. Letras (de `_sistema/fuentes/`): títulos y rótulos en Anton, mayúsculas, crema #FFF8E7, condensadas y altas, de 110 px o más; la narración y las frases en Inter 800 blanco, de 96 px o más (nunca menos de 64 px en ningún texto), minúsculas como se diría, 1-2 líneas centradas. (referencia/f6 para Anton; referencia/f4, referencia/f7 para Inter) (ajuste de Pablo, 2026-10-31: letras más grandes, se leían con dificultad en el teléfono)
5. Cómo se arma una pieza: una idea por pieza. Frase: centrada, ancho máximo ~85 % de la pantalla, a ~15 % del alto (gancho fijo) o a ~55-70 % (narración). Lista: casillas apiladas a la izquierda, marco blanco de 3 px sin relleno, rótulo Anton arriba dentro del marco; la marca (✓ o ✗) entra en la casilla. (referencia/f4, referencia/f6, referencia/f7)
6. Íconos: solo ✓ y ✗ dibujados a mano con trazo grueso redondeado (12-16 px), verde o rojo, con la misma sombra. Flechas o subrayados, si hacen falta, en blanco con trazo de 6 px. (referencia/f6)
7. Aire: márgenes amplios; nunca texto sobre la cara ni sobre el corte de pelo, que es lo que se vende. (referencia/f4, referencia/f6, referencia/f7)
8. Movimiento: entradas de golpe (corte, sin fundido) con un resorte `pop` muy corto (escala 0,92 → 1, ~0,12 s) para las marcas ✓/✗; los textos aparecen y desaparecen secos con el corte de plano. Nada flota ni deriva. (referencia/f6, referencia/f7)
9. Pictogramas: casi no se usan; cuando una idea pide una cosa (tijera, máquina, reloj, ubicación), pictograma de Phosphor peso `bold`, línea blanca #FFFFFF con la sombra del punto 3, suelto sobre la imagen, sin círculo de fondo, sin `temblor`, sin `recorte`, sin `parte`; tamaño de un rótulo (120-180 px). Las piezas van en el espacio libre al lado de la persona (en vertical, casi siempre una columna a un costado), nunca encima de ella. (derivado del trazo blanco con sombra de referencia/f6 y referencia/f7)

No usado: referencia/f1, referencia/f2, referencia/f3, referencia/f5 — no tienen gráficos ni texto en pantalla (solo imagen y música); aportan al estilo de edición, no al look.
