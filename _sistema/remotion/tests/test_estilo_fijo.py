"""Tests de S-044: la fábrica se prueba con un estilo FIJO, no con el real (A-011).

`props_fijos` (tests/estilo_fijo.py) es la puerta de los tests que renderizan un demo:
reescribe la clave `estilo` de un `props/<nombre>` con `tests/estilos/<estilo>.json` y lo
deja en `out/`. Acá se prueba la puerta misma; el resto de la suite la usa para no atarse
al estilo real (que cambia: opción B, B11 2026-10-01).
"""

import json
import unittest
from pathlib import Path

from estilo_fijo import RAIZ, props_fijos

ESTILOS = RAIZ / "tests" / "estilos"
PROPS = RAIZ / "props"


class TestEstiloFijo(unittest.TestCase):
    def test_1_un_estilo_que_no_existe_falla_nombrando_la_ruta(self):
        with self.assertRaises(FileNotFoundError) as ctx:
            props_fijos("prueba.json", "no-existe")
        self.assertIn("no-existe", str(ctx.exception), "el error no nombra el estilo que falta")

    def test_2_escribe_el_props_con_el_estilo_fijo_y_no_toca_el_original(self):
        original = (PROPS / "prueba.json").read_bytes()

        ruta = props_fijos("prueba.json", "texto")
        self.assertEqual(ruta, "out/fijo-texto-prueba.json")

        escrito = json.loads((RAIZ / ruta).read_text(encoding="utf-8"))
        esperado = json.loads((ESTILOS / "texto.json").read_text(encoding="utf-8"))
        self.assertEqual(escrito["estilo"], esperado, "la clave estilo no es la del archivo fijo")
        self.assertEqual(escrito["texto"], "PRUEBA", "el resto del props no se conserva")

        self.assertEqual((PROPS / "prueba.json").read_bytes(), original, "props/ se modificó")


if __name__ == "__main__":
    unittest.main(verbosity=2)
