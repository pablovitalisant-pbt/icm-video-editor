"""Estilo FIJO de prueba para los tests de la fábrica (S-044).

Los tests que renderizan un demo no deben atarse al estilo real (A-011): sus tokens
cambian (opción B, B11 2026-10-01) y rompen tests de comportamiento aunque el código
esté bien. `props_fijos` copia un `props/<nombre>` con la clave `estilo` reemplazada por
`tests/estilos/<estilo>.json` (los dos estilos fijos de prueba) y lo deja en `out/`.

Los props de `props/` los sigue reescribiendo `props/sincronizar.py` con el estilo real;
esa es su razón de ser (`test_fuentes.test_4`) y no se toca desde acá.
"""

import json
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]  # _sistema/remotion
PROPS = RAIZ / "props"
ESTILOS = RAIZ / "tests" / "estilos"
SALIDA = RAIZ / "out"


def props_fijos(nombre, estilo="texto", cambios=None):
    """`props/<nombre>` con la clave `estilo` fija; ruta relativa a `_sistema/remotion`.

    `nombre` es el archivo dentro de `props/` (ej. "demo-frase.json"). `estilo` es el
    archivo dentro de `tests/estilos/` sin extensión ("texto" o "tarjetas"): si no existe,
    `FileNotFoundError` con su ruta. `cambios`, si viene, recibe el dict ya armado y lo
    modifica (para derivar variantes: un peso, un token de menos, capas pisadas).
    Escribe `out/fijo-<estilo>-<nombre>` y devuelve "out/fijo-<estilo>-<nombre>".
    """
    archivo = ESTILOS / (estilo + ".json")
    if not archivo.is_file():
        raise FileNotFoundError(str(archivo))

    props = json.loads((PROPS / nombre).read_text(encoding="utf-8"))
    props["estilo"] = json.loads(archivo.read_text(encoding="utf-8"))
    if cambios is not None:
        cambios(props)

    SALIDA.mkdir(exist_ok=True)
    destino = SALIDA / ("fijo-%s-%s" % (estilo, nombre))
    destino.write_text(json.dumps(props, ensure_ascii=False, indent=1), encoding="utf-8")
    return "out/" + destino.name
