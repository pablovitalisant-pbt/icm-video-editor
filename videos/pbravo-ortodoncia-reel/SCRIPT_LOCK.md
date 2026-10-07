# SCRIPT_LOCK — pbravo-ortodoncia-reel

- Versión: **1**
- Fecha: 2026-10-05
- Aprobó: Pablo (parada de B05: "va la opción 1 (recomendada, ~54 s, sin el bloque del cepillado)")
- Opción: la 1 de `ESTRUCTURA.md` — sin el bloque del cepillado (I4).
- Duración estimada: **54,6 s** (52,37 s de habla + 11 pausas de 0,20 s).
- El texto sale de `transcripcion/unidades-tramo.json`. **Dos frases se escribieron a mano** porque WhisperX destrozó los nombres propios: el tramo 2 ("especialista en ortodoncia y de la clínica New Look Dental, tu dentista en Cancún") y el tramo 12 ("New Look Dental, Cancún"). Lo demás es lo dicho, sin agregar ni cambiar palabras.

Los textos y los rangos de esta tabla son los de `script-lock.json`, que es el archivo que leen las etapas. La columna "Del raw" es el tramo que se copia del material, con sus pausas internas; los tiempos reales del corte (ya sin esas pausas) salen de `montaje/cortes.json` (B06), que en total da 55,572 s.

## Filas

| # | Función | Del raw | Texto | Del raw (s) |
|---|---|---|---|---|
| 1 | HOOK | 0,231 – 8,375 | "Pao fue una de mis pacientes estrella porque no tiró un solo bracket durante todo el tratamiento." | 8,144 |
| 2 | CONTEXTO | 13,458 – 21,522 | "Soy el doctor Jesús Montañez, especialista en ortodoncia y de la clínica New Look Dental, tu dentista en Cancún. El día de hoy me encuentro con la paciente Paola Reyes." | 8,064 |
| 3 | PUNTO | 27,776 – 34,143 | "Pues el principio fue doloroso porque nunca había tenido brackets, pero ya después lo fui acomodando el tratamiento." | 6,367 |
| 4 | PAYOFF | 77,677 – 80,278 | "¿Cómo te sentiste durante el retiro?" | 2,601 |
| 5 | PAYOFF | 85,500 – 89,482 | "Pero pues ya el resultado, la verdad, fue muy bonito." | 3,982 |
| 6 | PAYOFF | 91,363 – 96,466 | "La verdad sí, estoy muy sorprendida porque pues el antes y después de mis dientes." | 5,103 |
| 7 | PAYOFF | 97,626 – 99,428 | "La verdad el doctor hizo un muy buen trabajo." | 1,802 |
| 8 | PRUEBA | 112,519 – 114,761 | "Nunca se le cayó un solo bracket." *(la mamá, Elizabeth Cabrera)* | 2,242 |
| 9 | PRUEBA | 122,427 – 127,204 | "Sí fue muy aplicada en todas las indicaciones que le dijeron que hiciera." *(la mamá)* | 4,777 |
| 10 | SERVICIO | 137,229 – 142,913 | "El doctor muy profesional, la verdad, que son muy amables, todo muy excelente, muy recomendable, el 100 %." *(la mamá)* | 5,684 |
| 11 | SERVICIO | 134,847 – 136,428 | "¡Oye, excelente servicio!" *(la mamá)* | 1,581 |
| 12 | CTA | 148,420 – 152,700 | "Los esperamos aquí en New Look Dental, Cancún, con las puertas abiertas." *(el doctor)* | 4,280 |

Recortes dentro de una oración (partidos en un borde de palabra, como permite B05 paso 3):

- Tramo 3: corta en 34,143, el fin de "tratamiento."; "¿Cuéntale" (34,163) queda afuera. `cortes.py` corta en 34,366 (0,20 s dentro del arranque de la palabra siguiente): no hay silencio ahí que se pueda usar de borde, y se juzga en la parada de B11.
- Tramo 5: entra en 85,5 (borde de palabra); se corta la primera mitad de la unidad 20 ("pues la verdad fue un poco doloroso porque mis dientes estaban muy sensibles").
- Tramo 6: se corta el arranque de la unidad 22 ("la verdad sí").
- Tramo 9: son las unidades 29 y 30 con la pausa de 0,82 s entre las dos recortada a 0,20 s.
- Tramo 11: va **después** del tramo 10 (remate), aunque en el raw está antes.

Todas las pausas del raw mayores a 0,3 s se recortan a 0,20 s (§4 del estilo). Las que quedan entre tramos son de 0,20 s.

## Sin voz

| Qué | Dónde |
|---|---|
| Tarjeta de cierre a pantalla completa (mosaico de tarjetas flotando despacio, sin persona) con **"NEW LOOK DENTAL — CANCÚN / TU DENTISTA EN CANCÚN"** | Después del tramo 12, a partir de 152,7 s del raw. 2,0 s, cierre en seco, sin fundido (§3 CTA y §8 del estilo: el CTA corta a un mosaico sin persona) |

## Lo que manda este lock

- El texto no cambia en el montaje. Si B06-B10 se topan con un problema que obligue a cambiar una frase, se vuelve acá y sale la versión 2 (v2 §37.2).
- Los gráficos previstos de cada fila están en `ESTRUCTURA.md`.
- El orden de las filas manda: el montaje sigue esta tabla, no el orden del raw.
