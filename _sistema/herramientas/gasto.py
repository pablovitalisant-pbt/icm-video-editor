#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""gasto.py - la regla de la plata, en un solo lugar.

No es un script: es un **modulo**. Lo usa `broll.py`, que es quien lanza las tareas que se
pagan. Lo gastado y el tope **no** se leen aca: el tope lo pasa quien llama, y lo anotado lo
reescribe despues de cada lanzamiento.

Aca van solo las reglas, que son las mismas para cualquier cosa que se pague:

- **El tope se revisa ANTES de cada lanzamiento** (`puede_lanzar`). Revisar despues deja pasar
  algo ya pagado.
- **Si el costo real no se sabe, va el estimado, marcado -- nunca 0** (`sin_confirmar` y
  `marcar_sin_confirmar`): si no, el archivo queda por debajo de lo gastado y la proxima corrida
  revisa el tope contra un numero falso.
- **El `taskId` va a disco apenas la API lo devuelve** (`tarea_json`), antes de esperar:
  reintentar algo cobrado es pagarlo dos veces.
"""
import json, os

# La clave del `.tarea.json` que dice que el monto anotado es el estimado.
SIN_CONFIRMAR = "costo_sin_confirmar"


def puede_lanzar(tope, gastado, estimado):
    """El motivo por el que NO se puede lanzar, o None si se puede.

    Se llama **antes** de cada lanzamiento, con el estimado del que sigue.
    """
    if tope is not None and gastado + estimado > tope:
        return (f"gastado {gastado} + {estimado} estimados pasa el tope de {tope}")
    return None


def sin_confirmar(creditos):
    """El costo real no se sabe: la API no lo devolvio, o se corto la espera."""
    return creditos is None


def tarea_json(ruta, datos):
    """El registro de la tarea a disco. Se escribe **apenas la API devuelve el `taskId` y antes
    de esperar el resultado**: si falla la espera o la bajada, la tarea se cobro igual y no se
    puede volver a lanzar sola."""
    os.makedirs(os.path.dirname(ruta), exist_ok=True)
    with open(ruta, "w", encoding="utf-8") as f:
        json.dump(datos, f, ensure_ascii=False, indent=2)
    return ruta


def marcar_sin_confirmar(ruta):
    """Marca en el `.tarea.json` que lo anotado es el estimado y no el dato de la API, para que
    nadie lea esa cifra como un costo real."""
    with open(ruta, encoding="utf-8") as f:
        datos = json.load(f)
    datos[SIN_CONFIRMAR] = True
    with open(ruta, "w", encoding="utf-8") as f:
        json.dump(datos, f, ensure_ascii=False, indent=2)
