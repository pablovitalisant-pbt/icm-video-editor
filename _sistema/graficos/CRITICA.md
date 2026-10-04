# CRITICA — ponerles nota a los gráficos de un video, mirándolos en movimiento

Lo usa la etapa de crítica (`etapas/B10c_critica/CONTEXT.md`). `REVISAR.md` dice cuándo UN gráfico está bien hecho; este archivo dice cómo se juzga el conjunto de los gráficos de un video, ya renderizados, y cuándo se puede seguir (A-033).

## Cómo se juzga

- Se juzga solo lo que se ve: las tiras de cuadros seguidos, la hoja a tamaño de teléfono y los números de `metricas.json`. Mientras se pone nota no se abre el código de ningún gráfico ni se recuerda qué se quiso hacer: si en la tira no se ve, no está.
- Primero la evidencia, después la nota. Cada nota nombra dónde se ve: el gráfico, el segundo y el archivo de la tira.
- Un 8 es "se le puede mostrar a un cliente exigente". No hay 8 sin evidencia.
- Un problema anotado en la vuelta anterior que se sigue viendo no puede tener mejor nota que en esa vuelta.
- Cuando algo no se alcanza a ver en una tira, se piden más cuadros de ese segundo (`movimiento.py` deja 12 por golpe; para otro momento, `hf.ps1 snapshot`) en vez de suponer.

## Los ocho criterios (nota de 1 a 10)

| Criterio | Un 10 se ve así | Tope automático |
|---|---|---|
| `idea` | Sin sonido y en 2 segundos se entiende de qué trata cada gráfico, y muestra lo concreto de ese momento (`REVISAR.md` 1 a 3 y 12). | Un gráfico que es una caja con un rótulo, o que serviría igual con el texto de otra idea: máximo 6. |
| `legibilidad` | En `telefono.jpg` (360 px de ancho) se lee todo lo que hay que leer, y la llamada a la acción es lo que mejor se lee (`REVISAR.md` 5 y 9). | Un texto que hay que leer y no se lee a 360 px: máximo 6. |
| `movimiento` | Cada cosa entra desde un lugar que tiene sentido, con peso (arranca rápido, frena, se asienta); nada aparece de golpe sin intención ni salta; ninguna entrada ni salida es solo opacidad; el texto de una caja no se ve mientras la caja cambia de forma (`REVISAR.md` 8 y 13). | Un hallazgo `fundido` en `metricas.json`: máximo 6 (lo comprueba `critica.py`). Un salto visible en una tira: máximo 7. |
| `ritmo` | Cada cosa aparece cuando se dice; el gráfico se arma por partes; nada queda muerto: lo que se queda en pantalla sigue vivo; las entradas no son todas iguales (`REVISAR.md` 7, 10 y 15). | Un hallazgo `quieto`: máximo 7 (lo comprueba `critica.py`). Dos gráficos seguidos con la misma composición y la misma entrada: máximo 7. |
| `look` | Colores, letras, formas y movimiento son los del `DESIGN.md` del estilo, sin nada inventado afuera (`REVISAR.md` 4). | Una letra, un color o una forma que no es del estilo: máximo 6. |
| `sincronia` | Cada golpe se lee en su palabra: en `metricas.json`, `lee_ms` de 0 a 150 en todos. | Un hallazgo `tarde` o `sin_cambio`: máximo 6 (lo comprueba `critica.py`). |
| `composicion` | Cada gráfico aprovecha su lugar, tiene profundidad (lo de adelante se separa de lo de atrás con sombra o superposición, nunca con brillo), no tapa ojos ni boca, y el texto no queda centrado en un campo vacío (`REVISAR.md` 6, 11 y 14). | Un tercio del lugar del gráfico vacío durante más de 1 s: máximo 7. Todo plano, como calcomanías sobre un fondo liso, en un estilo que no es de calcomanías: máximo 7. |
| `terminacion` | Alineaciones exactas, nada cortado, ningún texto que toca su borde, ningún cuadro donde se ven dos textos a la vez en un cambio, nada que quede de un golpe anterior (`REVISAR.md` 9). | Un texto cortado o dos textos superpuestos en un cambio: máximo 7. |

## Fallas conocidas: se revisan una por una, en cada vuelta

1. Un golpe que se lee tarde: la cosa entra cuando la persona ya dijo la palabra (hallazgo `tarde`).
2. Una entrada que es solo aparecer (hallazgo `fundido`), o todas las entradas iguales.
3. Un elemento que aparece antes de que se nombre (distrae).
4. Un panel vacío al principio o al final de su ventana.
5. Lo último que aparece queda menos de un segundo a la vista.
6. Texto que toca o pasa el borde de su bloque; una palabra, una dirección web o un nombre partidos en dos renglones.
7. Un dibujo que no se reconoce sin leer su rótulo.
8. Rótulos sin dibujo: una lista de una presentación en lugar de un gráfico.
9. Un gráfico chico perdido en un fondo grande.
10. Una franja sin usar sobre un panel.
11. Dos textos a la vista en un cambio: el que se va todavía se ve cuando llega el que entra.
12. Un texto visible mientras su caja cambia de tamaño.
13. Un gráfico entero quieto más de 2 s (hallazgo `quieto`).
14. Profundidad plana: nada separa lo de adelante de lo de atrás.
15. Lugares comunes: título centrado sobre un degradado, todo entra con el mismo fundido, etiquetas en las esquinas, marcos alrededor del cuadro, brillo alrededor de las piezas, explosiones de partículas, giros, fallas digitales, destellos de luz, rebote en el texto.
16. Una falta de ortografía o un rótulo sin tilde.

## Qué se escribe en cada vuelta

En `videos/<id>/graficos/critica/critica.json`. El archivo entero es `{"video": "<id>", "vueltas": [ ... ]}`; en la primera vuelta se crea y en cada vuelta se le agrega una más a `vueltas`, sin tocar las anteriores. Cada vuelta:

- `n` y `revisado` (la carpeta de esa vuelta: `r1`, `r2`...).
- `notas`: los ocho criterios, cada uno con `nota` (entero de 1 a 10) y `evidencia` (dónde se ve: gráfico, segundo, archivo).
- `problemas`: los tres peores (o menos, si no hay tres), en orden de daño: `grafico`, `t` (segundo del video), `que` (lo que se ve) y `causa`. Los hallazgos graves de `metricas.json` se corrigen todos, estén o no entre los tres.
- `arreglos` (lista vacía en la primera vuelta; desde la segunda, uno por cada problema de la vuelta anterior): `problema` (su número en la lista `problemas` de la vuelta anterior, contando desde 1), `que` (lo que se cambió) y `comprobado` (el archivo de ESTA vuelta donde se ve arreglado, con la ruta desde la carpeta de `critica.json`, por ejemplo `r2/g07-g2.jpg`).

Una vuelta, de ejemplo (dos de los ocho criterios; van los ocho):

```
{
  "n": 1,
  "revisado": "r1",
  "notas": {
    "sincronia": {"nota": 6, "evidencia": "g07 golpe 2, 36,1 s (r1/g07-g2.jpg): se lee 516 ms después de su segundo"},
    "look": {"nota": 8, "evidencia": "g05, 29,9 s (r1/telefono.jpg): las piezas y los colores son los del estilo"}
  },
  "problemas": [
    {"grafico": "g07", "t": 36.1, "que": "el segundo golpe se lee medio segundo tarde", "causa": "la flecha empieza a dibujarse después de su segundo y tarda en verse"}
  ],
  "arreglos": []
}
```

`critica.py` comprueba la forma, aplica los topes de la tabla que dependen de `metricas.json` y da el veredicto: `OTRA VUELTA`, `SIGUE` (tres vueltas o más y las ocho notas en 8 o más) o `TOPE` (cinco vueltas: lo que quedó bajo 8 se le dice a Pablo en la parada de revisión).
