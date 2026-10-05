# CRITICA — ponerles nota a los gráficos de un video, mirándolos en movimiento

Lo usa la etapa de crítica (`etapas/B10c_critica/CONTEXT.md`). `REVISAR.md` dice cuándo UN gráfico está bien hecho; este archivo dice cómo se juzga el conjunto de los gráficos de un video, ya renderizados, y cuándo se puede seguir (A-033). La nota la pone un lector aparte, que no hizo ni corrigió los gráficos (A-034): su contrato es `etapas/B10c_critica/LECTOR.md`.

## Cómo se juzga

- Se juzga solo lo que se ve: las tiras de cuadros seguidos, la hoja a tamaño de teléfono y los números de `metricas.json`. No se abre el código de ningún gráfico ni se pregunta qué se quiso hacer: si en la tira no se ve, no está.
- Primero la evidencia, después la nota. Cada nota nombra dónde se ve: el gráfico, el segundo y el archivo de la tira.
- Un 8 es "se le puede mostrar a un cliente exigente". No hay 8 sin evidencia. Ante la duda entre dos notas, la más baja.
- Una nota bajo 8 siempre tiene detrás una falla marcada de su criterio (o un hallazgo medido, o un problema de la vuelta anterior que sigue): quien corrige tiene que saber qué corregir y otro lector tiene que poder comprobarlo. Si lo que baja la nota no está en la tabla, se marca la falla más parecida de ese criterio y en `donde` se dice qué es. `critica.py` no acepta una nota bajo 8 sin ese apoyo.
- Antes de poner las notas se recorren las fallas conocidas, una por una, mirando todas las tiras y no una muestra. Una falla que se ve le pone tope a la nota de su criterio.
- Cuando algo no se alcanza a ver en una tira, se dice que no se pudo ver; no se supone.
- Si una falla choca con lo que pide el `DESIGN.md` del estilo, manda el estilo: no es falla lo que el estilo pide con sus palabras (su fondo, su contorno, sus piezas, sus colores).

## Los ocho criterios (nota de 1 a 10)

| Criterio | Un 10 se ve así |
|---|---|
| `idea` | Sin sonido y en 2 segundos se entiende de qué trata cada gráfico, y muestra lo concreto de ese momento (`REVISAR.md` 1 a 3 y 12). |
| `legibilidad` | En `telefono.jpg` (360 px de ancho) se lee todo lo que hay que leer, y la llamada a la acción es lo que mejor se lee (`REVISAR.md` 5 y 9). |
| `movimiento` | Cada cosa entra desde un lugar que tiene sentido, con peso (arranca rápido, frena, se asienta); nada aparece de golpe sin intención ni salta; ninguna entrada ni salida es solo opacidad; el texto de una caja no se ve mientras la caja cambia de forma (`REVISAR.md` 8 y 13). |
| `ritmo` | Cada cosa aparece cuando se dice; el gráfico se arma por partes; nada queda muerto: lo que se queda en pantalla sigue vivo; las entradas no son todas iguales (`REVISAR.md` 7, 10 y 15). |
| `look` | Colores, letras, formas y movimiento son los del `DESIGN.md` del estilo, sin nada inventado afuera (`REVISAR.md` 4). |
| `sincronia` | Cada golpe se lee en su palabra: en `metricas.json`, `lee_ms` de 0 a 150 en todos. |
| `composicion` | Cada gráfico aprovecha su lugar, tiene profundidad (lo de adelante se separa de lo de atrás como lo hace el estilo: sombra o superposición, nunca brillo), no tapa ojos ni boca, y el texto no queda centrado en un campo vacío (`REVISAR.md` 6, 11 y 14). |
| `terminacion` | Alineaciones exactas, nada cortado, ningún texto que toca su borde, ningún cuadro donde se ven dos textos a la vez en un cambio, nada que quede de un golpe anterior (`REVISAR.md` 9). |

## Fallas conocidas: se recorren una por una, en cada vuelta

Cada una dice a qué criterio le pone tope y cuál. El tope lo aplica `critica.py`: si la falla está marcada como vista, la nota de ese criterio no pasa de ahí, diga lo que diga la nota escrita.

| N.º | Falla | Criterio | Tope |
|---|---|---|---|
| 1 | Un golpe que se lee tarde: la cosa entra cuando la persona ya dijo la palabra (hallazgo `tarde` de `metricas.json`). | `sincronia` | 6 |
| 2 | Una entrada o una salida que es solo aparecer o desaparecer: sube o baja la opacidad y nada se mueve (hallazgo `fundido`, o se ve en la tira). | `movimiento` | 6 |
| 3 | Un elemento que aparece antes de que se nombre (distrae). | `sincronia` | 7 |
| 4 | Un panel vacío al principio o al final de su ventana. | `composicion` | 7 |
| 5 | Lo último que aparece queda menos de un segundo a la vista. | `ritmo` | 7 |
| 6 | Texto que toca o pasa el borde de su bloque; una palabra, una dirección web o un nombre partidos en dos renglones. | `terminacion` | 7 |
| 7 | Un dibujo que no se reconoce sin leer su rótulo. | `idea` | 7 |
| 8 | Rótulos sin dibujo: una lista de una presentación en lugar de un gráfico, o una caja con un rótulo que serviría igual con el texto de otra idea. No cuenta en un gráfico cuya `forma` en `metricas.json` es `frase`: ahí el plan pidió solo tipografía (`_sistema/graficos/DECIDIR.md`); sí cuenta si los gráficos de forma `frase` son más de un tercio de los del video. | `idea` | 6 |
| 9 | Un gráfico chico perdido en un fondo grande: un tercio o más de su lugar queda vacío durante más de 1 s (hallazgo `vacio`, que lo mide; también se marca si se ve en un gráfico que la herramienta no mide). | `composicion` | 7 |
| 10 | Una franja sin usar sobre un panel. | `composicion` | 7 |
| 11 | Dos textos a la vista en un cambio: el que se va todavía se ve cuando llega el que entra. | `terminacion` | 7 |
| 12 | Un texto visible mientras su caja cambia de tamaño. | `movimiento` | 7 |
| 13 | Un gráfico entero sin ningún cambio a la vista más de 2 s (hallazgo `quieto`). | `ritmo` | 7 |
| 14 | Profundidad plana: nada separa lo de adelante de lo de atrás (no cuenta si el `DESIGN.md` del estilo pide piezas planas y las separa con superposición y contorno). | `composicion` | 7 |
| 15 | Lugares comunes: título centrado sobre un degradado, todo entra con el mismo fundido, etiquetas en las esquinas, marcos alrededor del cuadro, brillo alrededor de las piezas, explosiones de partículas, giros, fallas digitales, destellos de luz, rebote en el texto (no cuenta lo que el `DESIGN.md` del estilo pide con esas palabras). | `look` | 7 |
| 16 | Una falta de ortografía o un rótulo sin tilde. | `terminacion` | 7 |
| 17 | Dos gráficos seguidos (uno después del otro en el video) con la misma composición, o todas las entradas del video hechas con la misma receta. Composición es cómo están dispuestas las piezas (una fila, una escalera, un centro con ramas), no qué piezas son: que todos usen el fondo, las tarjetas y el contorno del estilo no es repetir. Para marcarla se mira la tira de cada uno de los dos gráficos por separado y se dice su disposición con una o dos palabras (una fila, una columna, una escalera, un centro con ramas, una pirámide, una pieza sola, dos lados enfrentados, piezas sueltas): se ve solo si es la misma en los dos. Si para decir en qué se parecen hay que nombrar las piezas (tarjetas, píldoras, banda, contorno), no es esta falla. En `donde` van las dos tiras, cada una con su disposición. | `ritmo` | 7 |
| 18 | Un texto que hay que leer no se lee en `telefono.jpg` (360 px de ancho), o la llamada a la acción es lo más chico de su pantalla. | `legibilidad` | 6 |
| 19 | Un salto: algo cambia de lugar o de tamaño de un cuadro al siguiente sin movimiento que lo lleve. | `movimiento` | 7 |
| 20 | Algo que no es del estilo: una letra, un color o una forma que su `DESIGN.md` no trae, o más colores por pantalla de los que permite. | `look` | 6 |

Además, los hallazgos de `metricas.json` ponen su tope aunque nadie marque la falla: `tarde` y `sin_cambio`, `sincronia` 6; `fundido`, `movimiento` 6; `quieto`, `ritmo` 7; `vacio`, `composicion` 7.

## Qué se escribe en cada vuelta

Dos archivos, cada uno de quien lo sabe. Las rutas de adentro se escriben desde `videos/<id>/graficos/critica/`.

**El lector**, en `videos/<id>/graficos/critica/r<N>/lector.json` (uno por vuelta):

- `quien`: `"aparte"` (un lector que no hizo ni corrigió los gráficos) o `"mismo"` (no hubo cómo abrir uno: `etapas/B10c_critica/CONTEXT.md`, paso 3).
- `fallas`: las veinte, con su número como clave (`"1"` a `"20"`): `se_ve` (`true` o `false`) y `donde` (va siempre. Cuando se ve: el gráfico, el segundo y un archivo de esta vuelta, que exista, donde se ve: la tira del golpe, `telefono.jpg`; en la falla 17, la tira de un golpe de cada uno de los dos gráficos. Cuando no se ve: qué se miró para descartarla).
- `notas`: los ocho criterios, cada uno con `nota` (entero de 1 a 10) y `evidencia` (20 caracteres o más que nombren un gráfico, un segundo o un archivo de la vuelta). Una nota bajo 8 lleva una falla marcada de su criterio ("Cómo se juzga").
- `problemas`: los tres peores (o menos, si no hay tres; con alguna nota bajo 8 o alguna falla vista tiene que haber de uno a tres), en orden de daño: `grafico`, `t` (segundo del video), `que` (lo que se ve), `causa` (lo que se ve que lo produce) y `criterio` (a cuál de los ocho daña).
- `anteriores` (desde la vuelta 2; uno por cada problema de `problemas` de la vuelta anterior): `problema` (su número en esa lista, desde 1), `sigue` (`true` si se sigue viendo) y `donde` (el archivo de ESTA vuelta donde se comprobó; tiene que existir).

**El que corrige**, en `videos/<id>/graficos/critica/critica.json`: `{"video": "<id>", "vueltas": [ ... ]}`; cada vuelta agrega una entrada, sin tocar las anteriores: `n`, `revisado` (la carpeta de esa vuelta: `r1`, `r2`...) y `arreglos` (lista vacía en la vuelta 1; desde la 2, uno por cada problema de la vuelta anterior: `problema`, su número, y `que`, lo que se cambió, o por qué no se cambió).

Un `lector.json` de ejemplo, de una vuelta 2 de un video cualquiera (dos de las veinte fallas y dos de los ocho criterios; van todos):

```
{
  "quien": "aparte",
  "fallas": {
    "7": {"se_ve": true, "donde": "g04, 21,3 s (r2/g04-g1.jpg): el dibujo no se reconoce tapando su rótulo"},
    "16": {"se_ve": false, "donde": "r2/telefono.jpg: los 22 rótulos, con sus tildes"}
  },
  "notas": {
    "idea": {"nota": 7, "evidencia": "g04, 21,3 s (r2/g04-g1.jpg): el dibujo no se reconoce tapando su rótulo; los otros siete, sí"},
    "sincronia": {"nota": 9, "evidencia": "r2/metricas.json: los 22 golpes se leen entre 9 y 132 ms; el peor, g03 golpe 3 a 15,1 s"}
  },
  "problemas": [
    {"grafico": "g04", "t": 21.3, "que": "el dibujo no se reconoce sin leer su rótulo (r2/g04-g1.jpg)", "causa": "un pictograma genérico para una idea concreta", "criterio": "idea"}
  ],
  "anteriores": [
    {"problema": 1, "sigue": false, "donde": "r2/g07-g2.jpg"}
  ]
}
```

Y la entrada de esa vuelta en `critica.json`: `{"n": 2, "revisado": "r2", "arreglos": [{"problema": 1, "que": "el rótulo entra en su segundo y la flecha se dibuja después"}]}`.

## El veredicto

`critica.py` lee los dos archivos, comprueba la forma y calcula la nota que vale de cada criterio en cada vuelta: la del lector, bajada al tope de cada falla marcada y de cada hallazgo de `metricas.json`, y, si un problema de la vuelta anterior `sigue`, bajada a la nota que su criterio tuvo en esa vuelta. Nadie corrige una nota a mano. Con las notas que valen de la última vuelta da el veredicto: `OTRA VUELTA`, `SIGUE` (tres vueltas o más y las ocho en 8 o más) o `TOPE` (cinco vueltas: lo que quedó bajo 8 se le dice a Pablo en la parada de revisión).

Una vuelta medida con `"reglas": 2` en su `metricas.json` (todas las que se miden desde S-088) pasa además dos comprobaciones de forma: cada nota bajo 8 tiene su apoyo y el `donde` de cada falla vista nombra un archivo de la vuelta que existe (la 17, tiras de dos gráficos distintos). Las vueltas medidas antes se comprueban con las reglas de su momento: un video ya criticado no cambia de veredicto.
