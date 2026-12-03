# CRITICA — revisar el candidato antes de mostrárselo a Pablo

Lo usa la etapa de autoevaluación (`etapas/B10c_critica/CONTEXT.md`) y, en su pasada 1, el crítico aparte (`etapas/B10c_critica/LECTOR.md`). Es la fuente de qué se mira, qué cuenta como falla y cómo se escriben las respuestas (A-036). `REVISAR.md` sigue diciendo cuándo UN gráfico está bien hecho mientras se escribe; aquí se revisa el video ya renderizado.

## Cómo se mira

- Se mira el candidato renderizado, no el código: las imágenes que deja `autoeval.py --pasada N` en `videos/<id>/graficos/autoeval/p<N>/`. Cada imagen junta una tira de cuadros seguidos, la onda del audio y las palabras dichas, con líneas rojas en los segundos del borde y de los golpes; los cuadros con borde rojo son los más cercanos a esas líneas.
- `bordes/<nn>.png`: ±1,5 s alrededor de cada borde (un corte del montaje, la entrada o la salida de un gráfico, o varios de esos juntos). Qué hay en cada borde lo dice `puntos.json` (`id` y `que`).
- `muestras/<id>.png`: los primeros 2 s, los últimos 2 s y tres puntos del medio.
- Se miran todas, en tandas (varias imágenes por lectura), y ninguna se abre dos veces.
- Las medidas no se miran: están en `puntos.json` → `medidas`, y sus fallas las cuenta la herramienta.
- Lo que no se alcanza a ver en una imagen no se supone: si hace falta mirar más de cerca un tramo, `_sistema\herramientas\vista_tiempo.py` sobre `render/candidato.mp4` con más cuadros (sus opciones están en `_sistema/herramientas/CONTEXT.md`).

## Fallas de un borde (sí o no)

| Tipo | Se ve así |
|---|---|
| `salto` | En el corte, la imagen da un salto que no es el corte mismo: un cuadro blanco, negro o de otro plano, un destello, la persona que salta de lugar o de tamaño sin motivo. |
| `pico_audio` | Una aguja en la onda justo en el borde, más alta que la voz que la rodea (un golpe de audio que se coló en el corte). |
| `tapado` | Un gráfico tapa los ojos o la boca de la persona, o tapa un texto que hay que leer. |
| `desfasado` | El gráfico no está donde va o muestra cuadros que no son: entra antes de que se diga lo que muestra (la palabra está en la banda de abajo), empieza a la mitad de su animación, se corta antes de terminar, o el gráfico que sale y el que entra se pisan. |

## Fallas de una muestra (sí o no)

| Tipo | Se ve así |
|---|---|
| `color` | El color o la luz cambian de un cuadro a otro sin que haya un corte que lo explique. |
| `legibilidad` | Un texto que hay que leer no se lee a tamaño de teléfono. |
| `coherencia` | Lo que se ve no tiene que ver con lo que se dice en ese momento, o el principio o el final quedan cortados (la primera palabra o la última sin imagen, un cierre que dura menos de 1 s). |

Los gráficos son cutaways a pantalla completa (A-056): que un cutaway tape a la persona no es `tapado` (lo es un subtítulo que tapa un texto del cutaway); una entrada o salida de cutaway sin transición, o un cuadro con una sola pieza chica en medio del vacío, sí son fallas (`salto` y `legibilidad`).

Si algo que se ve no calza en ningún tipo, se marca el más parecido y en `que` se dice qué es.

## Qué se escribe

**Quien revisa**, en `videos/<id>/graficos/autoeval/p<N>/revision.json` (la planilla la deja `autoeval.py --pasada N` con todo en `null`; se reemplaza cada `null`, sin agregar ni quitar claves. Desde la pasada 2, lo que no cambió y estaba bien viene con `{"ok": true, "heredado": ...}`: no se mira ni se toca):

```
{
  "bordes": {
    "01": {"ok": true},
    "03": {"ok": false, "falla": "salto", "que": "a los 7,49 s un cuadro blanco en la franja de la persona, justo antes del corte de 7,55 s"}
  },
  "muestras": {
    "inicio": {"ok": true},
    "fin": {"ok": false, "falla": "legibilidad", "que": "la dirección web del cierre no se lee a tamaño de teléfono"}
  }
}
```

`que`: 10 caracteres o más, con el segundo y lo que se ve.

**El crítico aparte**, solo en la pasada 1, en `videos/<id>/graficos/autoeval/p1/critico.json`:

```
{
  "quien": "aparte",
  "veredicto": "una línea: si se le puede mostrar a un cliente exigente y por qué no",
  "problemas": [
    {"t": 7.49, "que": "cuadro blanco en la franja de la persona antes del corte", "evidencia": "bordes/03.png", "arreglo": "revisar el corte de 7,55 s y el gráfico que sale ahí"}
  ]
}
```

`problemas` va del peor al menos malo (puede ir vacía); solo cuentan los cinco primeros. `evidencia` es una ruta desde `p1/` que existe. `quien` es `"mismo"` si no se pudo abrir un crítico aparte (`etapas/B10c_critica/CONTEXT.md`, paso 2).

## El veredicto

`_sistema\herramientas\autoeval.py videos\<id> --veredicto` comprueba la forma de los dos archivos, junta las fallas de la pasada (bordes, muestras, medidas y, en la pasada 1, los cinco primeros problemas del crítico) y dice `LISTO` (sin fallas), `ARREGLAR` (con fallas, pasada 1 o 2) o `TOPE` (con fallas en la pasada 3: quedan para la parada de B11). Escribe `videos/<id>/graficos/autoeval/veredicto.json`. No hay notas.
