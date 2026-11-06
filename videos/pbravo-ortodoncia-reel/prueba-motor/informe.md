# Informe · prueba de capacidad A-038 (gráficos con `seek(t)` sobre la persona)

## Qué hice

Un `index.html` con un canvas transparente de 1080 × 1920 y `window.seek(t)` que dibuja el cuadro exacto del segundo `t`: limpia el canvas y vuelve a dibujar todo. Nada de estado entre cuadros, ni CSS, ni `setTimeout`, ni `requestAnimationFrame`, ni `Math.random`: cada cuadro es función pura de `t` y de los resortes de `anima.mjs`.

Tres gráficos, uno por bloque del guion, todos dentro de la banda y 940–1230 (debajo de la cara, por encima del 35 % de abajo, y por encima del lower third propio del material, que arranca cerca de y 1330):

- **g01 (0,00–7,78)** — placa oscura con barra naranja que **crece en alto** cuando llega "estrella" (dos destinos con `track`, 170 → 244 px). PAOLA (0,00) → PAOLA + PACIENTE ESTRELLA con la estrella de cinco puntas girando lento (3,10) → "0" de 150 px + alambre naranja que se dibuja, bracket blanco que cae sobre el alambre y tilde verde (5,47).
- **g02 (8,21–16,10)** — placa del doctor que se desliza desde la izquierda: DR. MONTAÑEZ (8,21) → + ORTODONCIA y el **diente** (molar de dos raíces) que se traza con `lineDash` y su alambre (9,53) → el bracket que cae sobre el diente (12,40, sin palabra, para que el tramo no quede muerto) → placa **clara** de la paciente que se desliza desde la derecha: PAOLA REYES, PACIENTE (14,36). Las dos placas juntas son el par doctor/paciente.
- **g03 (16,29–23,30)** — placa con eje y **curva del dolor** en `track` a dos destinos: sube alta a la izquierda con el punto rojo del pico (16,29 "doloroso") y baja y se aplana, con tilde verde (19,17 "después"). A 21,90 un bracket recorre la curva ya plana: el tratamiento que sigue.

Todo movimiento es un resorte (`springDe`: `ui` en placas y textos, `jugueton` solo en formas — así el texto nunca rebota) y todo texto dentro de la placa va con `swapAlpha`, como pide el contrato. Letras y colores de la marca: Archivo Narrow 700 en mayúsculas para la línea grande, Hanken Grotesk 700 para las de apoyo, `#F26522` / `#111111` / `#F9F9F9` / `#25D366` / `#D7263D`, cargadas con `@font-face` desde `marcas\servicios-digitales-pbt\fuentes\` y esperadas con `document.fonts.ready` (más dos div ocultos que fuerzan la carga antes del primer `seek`).

## Cuánto tardó cada paso

| Paso | Tiempo |
|---|---|
| Leer el contrato, el motor, la marca, los cortes y mirar 3 cuadros del material | ~5 min |
| `guia.md` + `tomas.md` | ~4 min |
| `index.html` (primera versión) | ~5 min |
| Hoja 1 (11 cuadros, arranque de Chrome incluido) | ~30 s + ~2 min de crítica |
| Arreglos (placa que crecía en t=0, `traza`, bracket del alambre, diente, velocidad de la curva) | ~2 min |
| Hoja 2 | ~30 s |
| Arreglos (claves del `track`, largo real del `lineDash`) | ~2 min |
| Render final: capa de 702 cuadros | **10,5 s (14 ms por cuadro)** + overlay del candidato |

Total, dentro del tope de 20 minutos.

## Qué no me gusta

1. **El diente de g02.** Con 7 px de trazo y 116 × 138 px se lee, pero a tamaño de teléfono queda entre un diente y un zigzag: las dos raíces pesan más que la corona. Necesita una corona más ancha y redonda y el hueco entre raíces más profundo, y quizá un contorno oscuro para separarlo de la camisa blanca del doctor.
2. **La redundancia de g02 con el material.** Entre ~7,5 y ~15 s el propio video trae su lower third con "Jesús Montañez / Ortodoncia y cosmética dental" en la parte de abajo; mi placa dice casi lo mismo 250 px más arriba. Se lee bien, pero es información duplicada. No lo toqué porque el material no se puede cambiar y el contrato pide esos golpes con ese texto.
3. **La curva de g03 tarda en llegar.** Con el resorte a 0,3 s del golpe está a ~45 % de altura: crece, pero el pico del dolor no está cuando la palabra termina. Con más tiempo subiría la dureza del primer destino y dejaría el pico clavado a los 0,4 s.
4. **La placa de la paciente es la más floja de las tres**: texto sobre fondo claro y poco más. Le falta una forma propia (la estrella de g01, el brackets de g01, la curva de g03 sí la tienen).
5. **El bloque 7,78–8,21 queda vacío** (0,43 s entre g01 y g02). Es deliberado, para que cada gráfico se vaya entero antes del siguiente, pero con más tiempo lo cerraría con el alambre de g01 saliendo por la izquierda.

## Con más tiempo

- Volver a dibujar el diente con una forma medida sobre una foto de verdad, no a ojo.
- Darle a g02 un cuarto golpe gráfico propio de la paciente (una forma, no solo texto).
- Un cuarto render de contraluz para revisar el cuadro a cuadro la caída del bracket del alambre (5,47–5,9 s), que es el movimiento más rápido de la pieza.
- Medir el contraste real de cada línea de texto contra el fondo del material cuadro a cuadro: acá asumí que la placa oscura alcanza, pero en el tramo donde el doctor viste blanco el borde de la placa contra la camisa es de bajo contraste.

## Archivos que dejó la prueba (todos en `prueba-motor\`)

`index.html` · `guia.md` · `tomas.md` · `candidato.mp4` · `capa.mov` (+ `.json`) · `hoja.png` · `hoja2.png` · `_vistazo\` (3 cuadros del material y un chequeo de 4 cuadros del candidato). `candidato.mp4` dura los 55,6 s del material: el overlay del motor es `eof_action=pass`, así que los gráficos están en los primeros 23,4 s y el resto del reel queda sin gráficos.
