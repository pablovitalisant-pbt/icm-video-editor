# Informe — prueba de capacidad 4 (A-038)

`candidato.mp4`: 23,40 s, 1080 × 1920, 30 fps, 702 cuadros, 13,4 MB, con el audio del material. Un solo `index.html` con `window.seek(t)`; todo es función del tiempo (resortes de `anima.mjs`, `rng` sembrado una vez, nada de CSS, `setTimeout`, `requestAnimationFrame`, estado entre cuadros ni `Math.random`).

## Puerta 1 — plan
`guia.md` (la gramática de la referencia, 8 líneas) y `tomas.md` (cuatro momentos, cada uno con función, qué entiende el espectador sin sonido, composición y entrada/salida). **Cuatro composiciones distintas, ninguna repetida**, más un momento de gráfico a pantalla completa:

| Momento | Función | Composición |
|---|---|---|
| 0,09–7,62 "Pao / estrella / bracket" | refuerzo de guion + dato | persona entera; ficha baja a la izquierda + anillo-medidor suelto a la derecha |
| 8,31–13,30 "Montañez / ortodoncia / New Look / Cancún" | contextualización rápida | panel alto vertical a la izquierda; persona recortada a la derecha |
| 13,30–16,25 "…con la paciente Paola" | contextualización de la relación | pantalla partida: dos columnas con el doctor (su cuadro de 9,0 s) y Paola (el de 17,2 s), sin persona en vivo |
| 16,39–23,37 "doloroso → después" | sustitución de lo invisible | persona recortada arriba; barra ancha de vidrio cruzando la banda central con la curva del proceso |

Tiempos de palabra tomados de `montaje/cortes.json` (el material transcribe "ortodoncia" como "ortodoxo" y "New Look Dental" como "tope de Anilutienta": usé el inicio real de cada palabra, 9,63 y 10,29). Todo aparece en su palabra, nunca antes.

Tiempo: ~9 min.

## Puerta 2 — cuadros fijos
`index.html` (≈ 340 líneas) y `hoja-1.png` con 16 cuadros (uno a 0,3 s de cada momento fuerte y uno en medio de cada momento). ~4 min.

## Puerta 3 — crítica
Cuatro vueltas (`hoja-1` a `hoja-4`), notas en `revision.md`. Cada vuelta arregló al menos un problema real: en la primera el panel del doctor se salía del cuadro y la **banda azul quemada del material** quedaba flotando en el centro de la pantalla al achicar a la persona; en la segunda se colaba el logo "Look Dental" dentro del recorte; en la tercera el reencuadre duraba demasiado y la banda se estiraba por toda la pantalla. Última vuelta: función 9, claridad sin sonido 9, lectura a teléfono 8, composición y variedad 9, fidelidad 8, sincronía 9. ~7 min.

## Puerta 4 — movimiento
Tiras de 12 cuadros en 3,20 / 8,31 / 13,30 / 14,46 / 16,39 / 19,27 / 21,16 sobre el render. Arreglo: los reencuadres pasan del resorte `normal` al `ui`. Se volvió a renderizar y se revisó de nuevo. ~6 min (dos renders de fondo de 702 cuadros, 117 s cada uno, 162 ms por cuadro).

## Puerta 5 — render final
`candidato.mp4`, 702 cuadros en 117 s. ~3 min.

## Total
~40 min, en el tope.

## Qué no me gusta

- El paso de la pantalla partida (M2b) a la ficha del proceso (16,39 s) tiene cuadro y medio de mezcla sucia: se ven las manchas de color cruzadas mientras la persona se reencuadra. Es un corte, no un error, pero no es limpio.
- El vidrio vive sobre un material claro (bata blanca, consultorio claro): se lee más rosado y con menos profundidad que la referencia, que vive en violeta oscuro. El vidrio se come el color de la camisa del doctor.
- La persona solo se ve entera en M1 y en el tramo final; M2, M2b y M3 la achican o la recortan. Es una decisión (variedad), pero un plano entero entre M2 y M2b le habría dado aire.

## Con más tiempo

- Un quinto momento de **pantalla entera de gráfico** en "tratamiento" (21,16), con la persona en un círculo pequeño, como pide la referencia con sus avatares.
- Sincronizar el brillo líquido de cada pieza de vidrio con el momento fuerte en vez de dejarlo derivar libre.
- Compensar el vidrio por escena (hoy el tinte violeta → magenta es el mismo en las cuatro).
