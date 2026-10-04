# TÉCNICAS — cómo se anima un dibujo para que cuente la idea

Ocho demos cortas, siete con una forma de mover un dibujo y una con las maneras de entrar, salir y quedarse en pantalla, en `_sistema/hyperframes/tecnicas/compositions/`. Están en un look neutro a propósito: de aquí se toma la TÉCNICA (cómo está armado el SVG y cómo está escrita la animación); el dibujo, la composición y el look de un gráfico de un video son propios de su idea y de su estilo. No se copia ninguna demo.

Se leen las que sirven para el gráfico que se va a escribir (una o dos), no todas.

| Demo | Técnica | Sirve para formas como |
|---|---|---|
| `t1.html` | construir: un dibujo grande hecho de partes con id, que entran una por una (crecer desde un borde, trazos que se dibujan, un remate que salta) | `cosa-real`, `definicion`, `metafora`, cualquier dibujo |
| `t2.html` | transformar: la primera cosa se achica y se va, un destello, y la segunda aparece en el mismo lugar | `transformacion`, `comparacion` (antes → ahora) |
| `t3.html` | conectar: dos figuras, una flecha que se dibuja de una a otra, algo que viaja por la flecha y el que recibe reacciona | `relacion`, `causa-efecto`, `proceso` |
| `t4.html` | medir: un número que cuenta, una barra que crece desde un lado, una fila de figuras donde una parte se apaga | `cantidad`, `proporcion`, `tendencia` |
| `t5.html` | pegar: las cosas caen grandes y giradas, se aplastan al tocar y quedan torcidas, unas sobre otras | `lista`, `frase`, cualquier entrada con peso |
| `t6.html` | demostrar: una pantalla simple donde se escribe letra por letra, una mano hace clic y aparece el resultado | `demostracion`, `cosa-real` |
| `t7.html` | bifurcar: de un punto sale un camino que se abre en ramas; cada destino aparece cuando su rama llega | `bifurcacion`, `jerarquia`, `proceso` con desvíos |
| `t8.html` | entrar, salir y quedarse (A-033), con resortes: subir tras una máscara, crecer desde algo, construirse, cambiar dentro de una caja que cambia de forma, tres salidas sin fundido y el reposo de lo que se queda | cualquier forma: es cómo entra y sale cada parte |

Qué mirar en cada una:

- El dibujo es grande (ocupa el panel) y está hecho de pocas formas simples; cada parte que se mueve por separado tiene su id.
- Cada parte entra con `fromTo` en su segundo, con el punto de apoyo que le corresponde (`transformOrigin`: lo que crece del piso, `"50% 100%"`; lo que sale de la izquierda, `"0% 50%"`).
- El orden de las entradas cuenta la idea: primero lo que se nombra primero.
- Un trazo que se dibuja usa `getTotalLength()`, `strokeDasharray`, `strokeDashoffset` y opacidad.
- Lo que no se puede escribir como una propiedad (un número que cuenta, un texto que se escribe, un punto que viaja por un trazo) se hace con un objeto que GSAP anima y un `onUpdate` que pone el valor.
- Las combinaciones valen: una comparación puede usar `t2` y `t5`; un proceso, `t3` y `t7`.

## Medido

- 2026-10-03: las siete primeras pasan `lint` (0 errores) y se ven completas en `snapshot` (cuadros a mitad de la animación y al final), con trazos, contador, texto que se escribe y punto que viaja bajo el salto de cuadros de HyperFrames.
