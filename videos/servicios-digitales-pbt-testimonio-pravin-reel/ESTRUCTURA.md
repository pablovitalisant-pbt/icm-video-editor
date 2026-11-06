# Estructura v3 — Testimonio Pravin (reel)

Pedido de Pablo en B11 (2026-10-13 23:29): palabras mal cortadas ("ventas", "prepararlo", "restaurante"), el orden daba a entender que la aplicación fue difícil ("…la aplicación que creamos para Vida Digital" → "me costaba mucho…"), y reordenar para que se entienda que el software fue un éxito. g03 "cinco áreas" con un ícono grande por área.

Duraciones medidas con `cortes.py` (pausa_max 0,2 · pausa_deja 0,15 · pps 3,4 · vel. máx. 1,15), más 3,016 s de logo al final.

## Arco nuevo

Gancho (resultado) → quién es → ANTES (pregunta de Pablo + el desorden) → DESPUÉS ("pero desde que cambiamos… fue como una mágica") → qué se hizo a medida → automatización → catálogo en segundos → recomendación por rubros → logo.

Se saca la frase de Pablo "con respecto a la aplicación que creamos y desarrollamos para Vida Digital": era la que, seguida de "me costaba mucho", sonaba a que la aplicación costó. La identificación del desarrollo de software queda en el rótulo de g02 y en "desde que cambiamos en la aplicación".

## Opción C (recomendada) — 57,4 s de voz + 3,0 s de logo ≈ 60,4 s

| # | Función | Texto | Raw (s) | Montaje (s) |
|---:|---|---|---|---|
| 1 | Gancho | Yo digo que casi tres cuartos de mi trabajo ha disminuido. | 424.297–426.800 | 0,0–2,7 |
| 2 | Gancho | Al cual yo puedo dedicar mi tiempo más en ventas y en otras cosas que siempre yo no tenía tiempo para hacerlo. | 427.423–433.550 | 2,7–9,0 |
| 3 | Contexto | Trabajo de importación y exportación en Zona Franca. Soy representante legal de empresa Vida Digital. | 162.168–167.310 | 9,0–14,2 |
| 4 | Antes (voz de Pablo) | Antes de tener la aplicación, | 192.000–193.700 | 14,2–15,9 |
| 5 | Antes | me costaba mucho mantener la caja mayor, las cuentas bancarias, el stock, las notas de venta y los clientes; era un tremendo desorden. | 248.840–258.800 | 15,9–25,9 |
| 6 | Después | Pero desde que cambiamos en la aplicación, para mí fue como una mágica. | 225.740–231.500 | 25,9–31,6 |
| 7 | A medida | Y además ha implementado todas las cosas que nosotros queríamos. | 597.800–601.410 | 31,6–35,1 |
| 8 | Automático | En esa aplicación es todo automático. Termina la mercadería y automáticamente aparecen listas pendientes de China, al cual tenemos que pedir. | 526.364–534.490 | 35,1–42,4 |
| 9 | Catálogo | Y gracias a la aplicación y gracias a ti, Pablo, el catálogo está en segundos. | 357.380–362.200 | 42,4–47,5 |
| 10 | Cierre | El trabajo que tú haces, Pablo, sirve para toda la empresa. | 618.402–621.050 | 47,5–50,3 |
| 11 | Cierre por rubros | No importa si es un restaurante, sea una empresa importadora o sea una empresa exportadora o una persona de retail. | 621.545–628.320 | 50,3–57,4 |

Queda afuera respecto de A: la pregunta del catálogo y "Varias horas" (el antes/después del catálogo se pierde; queda "el catálogo está en segundos").

## Opción A — 65,3 s de voz + 3,0 s de logo ≈ 68,3 s

Igual que C, pero entre las filas 8 y 9 vuelve la demostración completa del catálogo:

| # | Función | Texto | Raw (s) |
|---:|---|---|---|
| 9a | Catálogo (voz de Pablo) | Cuando un cliente mayorista le pedía un catálogo, una cotización, ¿cuánto tiempo les tomaba prepararlo? | 347.714–354.100 |
| 9b | Catálogo | Varias horas. | 355.298–356.060 |

Pasa los 60 s del objetivo.

## Cortes de palabra corregidos (medidos con la energía del audio)

- "ventas": no estaba recortada en el audio; la frase seguía ("ventas y en otras cosas…") y el corte la dejaba colgando. Ahora la frase termina completa en "para hacerlo" (433,55 s, silencio real después).
- "prepararlo" (solo en A): WhisperX la daba terminada en 353,88 s, pero la voz sigue hasta ~354,06. Nuevo fin 354,10.
- "restaurante": WhisperX la cortaba en 623,15 s y la voz sigue hasta ~623,44; `cortes.py` volvía a pegar el corte a 623,15 porque después queda ruido de fondo sobre su umbral. Se unen las filas del restaurante y de los rubros en un solo tramo (621,545–628,32): la pausa del medio la recorta `cortes.py` y la palabra queda entera.
- "Vida Digital" termina en 167,31 (antes 167,309 con el arranque del "y" siguiente; `cortes.py` lo deja en 167,349).
- Aviso que queda: "queríamos" (fila 7) `cortes.py` la corta en 601,328, el fin que da WhisperX; la palabra siguiente ("según") empieza pegada.

## Lectura en frío (opción C)

- Se entiende sin contexto: resultado primero, después quién es, antes, después, qué ganó, a quién se lo recomienda.
- El "antes" lo dice Pablo (su voz, 1,7 s); el subtítulo y un rótulo ANTES lo dejan claro.
- "Pero desde que cambiamos…" responde directo al desorden: la aplicación queda como la solución.
- "Trabajo de importación…" empieza sin sujeto: se entiende como "(yo) trabajo".
- Sin cifras nuevas: "tres cuartos" es lo que él dice.
- Español del entrevistado ("una mágica", "al cual") se deja tal cual: es su voz.

## Gráficos previstos (B06 y B10b se rehacen con los tiempos nuevos)

- Gancho: 3/4 (como ahora).
- Contexto: DESARROLLO DE SOFTWARE · EMPRESA IMPORTADORA · VIDA DIGITAL.
- Antes: rótulo ANTES; las cinco áreas como una secuencia de íconos grandes, uno por área y a lo ancho, cada uno al nombrarse (caja mayor, cuentas bancarias, stock, notas de venta, clientes); se cierra con "desorden".
- Después: rótulo DESPUÉS / la aplicación.
- A medida, reposición automática, catálogo en segundos, rubros y logo: como ahora, re-sincronizados.
