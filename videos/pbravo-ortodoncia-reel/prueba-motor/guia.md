# Guía de la prueba (23,4 s, 1080×1920)

**Paleta (marca Servicios Digitales PBT):** naranja `#F26522` (acento y línea grande) · oscuro `#111111` (placa) · claro `#F9F9F9` · blanco `#FFFFFF` · texto sobre claro `#1A1C1C` · secundario `#594138` · beige `#E1BFB3` · línea `#8D7166` · positivo `#25D366` (bracket que no se cae, alivio) · negativo `#D7263D` (el pico del dolor).

**Letras:** Archivo Narrow 700 en MAYÚSCULAS para la línea grande y los contadores; Hanken Grotesk 700 para las líneas de apoyo. Todo se lee ≥ 56 px (la línea grande va a 64–150 px). Ninguna palabra sale de la banda y 940–1248: arriba está la cara, abajo el 35 % del reel.

**Cómo entra y sale cada cosa:** todo entra con un resorte (`springDe`: `ui` para placas y textos, `jugueton` solo en formas) en la palabra que la nombra, a más tardar 0,15 s después, nunca antes; nada de fundidos ni de rebote en el texto. Dentro de la banda, los textos van con `swapAlpha` (entra después de que arranca el golpe, sale antes del siguiente) y la placa que los sostiene tiene una deriva lenta de reposo (±2 px) para que nada quede muerto. Cada gráfico se va entero antes de que entre el próximo.

**Qué está prohibido (y no se hace):** título centrado sobre un degradado, fundido general de entrada, rótulos en las esquinas, marcos alrededor del cuadro, brillos, explosiones de partículas, rebote en el texto. Tampoco CSS, `setTimeout`, `requestAnimationFrame`, estado entre cuadros ni `Math.random`: cada cuadro es función pura de `t`.
