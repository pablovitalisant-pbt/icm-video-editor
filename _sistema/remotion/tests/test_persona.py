"""Tests de S-022: Encuadre (jump cut) y ZoomEnfasis de la persona (A08).

Todo es visual: `npx remotion still` sobre la composicion `DemoPersona` + Pillow.
La demo no usa archivos de marca (ni fotos ni fuentes), asi que no hace falta `--public-dir`.

Reparto de la demo (1080 x 1920, 30 fps, 150 cuadros):
    Encuadre:  0 s -> 1,0 | 1,5 s -> 1,2 | 3 s -> 1,0 (cortes secos)
    ZoomEnfasis: 3,5 s -> 1,25 en 0,75 s (curva con freno), despues se queda
La "persona" es un rectangulo acento_secundario con un cuadrado blanco de 100 px
centrado en x 540, y 672 (= 0,35 del alto: los ojos en reel).
"""

import json
import subprocess
import sys
import unittest
from pathlib import Path

from PIL import Image

from estilo_fijo import props_fijos

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

RAIZ = Path(__file__).resolve().parents[1]
PROPS = props_fijos("demo-persona.json", "texto")  # S-044: estilo fijo, no el real
SALIDA = RAIZ / "out"
PUBLIC_DIR = "../../estilos/servicios-digitales-pbt/marca"

# Del style-system.json de servicios-digitales-pbt (A07/A-016).
ACENTO_SECUNDARIO = "#E1BFB3"

CENTRO_X = 540
CENTRO_Y = 672  # 0,35 * 1920
LADO_CUADRADO = 100

ESQUINAS = ((2, 2), (1077, 2), (2, 1917), (1077, 1917))

# Cuadros medidos.
F30, F44, F45, F60, F95 = 30, 44, 45, 60, 95  # 1,0 | 1,467 | 1,5 | 2,0 | 3,167 s
F105, F135, F145 = 105, 135, 145  # 3,5 | 4,5 | 4,833 s

_STILLS = {}


def rgb(hexadecimal):
    h = hexadecimal.lstrip("#")
    return tuple(int(h[i : i + 2], 16) for i in (0, 2, 4))


def remotion(*args, timeout=900, esperar_fallo=False):
    """Corre `npx remotion ...` con cwd = _sistema/remotion. Devuelve el CompletedProcess."""
    r = subprocess.run(
        ["cmd", "/c", "npx", "remotion", *args, "--public-dir=" + PUBLIC_DIR],
        cwd=str(RAIZ),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=timeout,
    )
    if not esperar_fallo and r.returncode != 0:
        raise AssertionError(
            "remotion fallo (%s):\n%s\n%s"
            % (r.returncode, (r.stdout or "")[-3000:], (r.stderr or "")[-3000:])
        )
    return r


def still(cuadro):
    """Cuadro de DemoPersona, cacheado (la suite no renderiza dos veces el mismo)."""
    if cuadro not in _STILLS:
        SALIDA.mkdir(exist_ok=True)
        destino = SALIDA / ("persona-%d.png" % cuadro)
        if destino.exists():
            destino.unlink()
        remotion("still", "DemoPersona", "out/" + destino.name, "--frame=%d" % cuadro, "--props=" + PROPS)
        _STILLS[cuadro] = Image.open(destino).convert("RGB")
    return _STILLS[cuadro]


def blanco(pixel):
    return min(pixel) >= 200


def fila_blanca(im, y):
    """(ancho, centro_x) del tramo blanco de la fila `y`; (0, None) si no hay."""
    px = im.load()
    xs = [x for x in range(im.width) if blanco(px[x, y])]
    return (0, None) if not xs else (max(xs) - min(xs) + 1, (min(xs) + max(xs)) / 2)


def columna_blanca(im, x):
    """(alto, centro_y) del tramo blanco de la columna `x`; (0, None) si no hay."""
    px = im.load()
    ys = [y for y in range(im.height) if blanco(px[x, y])]
    return (0, None) if not ys else (max(ys) - min(ys) + 1, (min(ys) + max(ys)) / 2)


class TestPersona(unittest.TestCase):
    def test_1_el_jump_cut_cambia_el_encuadre_sin_mover_los_ojos(self):
        for cuadro, esperado, tol in ((F30, LADO_CUADRADO, 4), (F60, 120, 5), (F95, LADO_CUADRADO, 4)):
            im = still(cuadro)
            self.assertEqual(im.size, (1080, 1920))
            ancho, centro_x = fila_blanca(im, CENTRO_Y)
            alto, centro_y = columna_blanca(im, CENTRO_X)
            self.assertAlmostEqual(
                ancho,
                esperado,
                delta=tol,
                msg="cuadro %d: ancho del cuadrado %s, se esperaba %s" % (cuadro, ancho, esperado),
            )
            self.assertAlmostEqual(
                centro_y,
                CENTRO_Y,
                delta=4,
                msg="cuadro %d: el cuadrado quedo centrado en y %s y no en los ojos (672)" % (cuadro, centro_y),
            )
            self.assertAlmostEqual(
                centro_x,
                CENTRO_X,
                delta=4,
                msg="cuadro %d: el cuadrado quedo centrado en x %s" % (cuadro, centro_x),
            )

    def test_2_el_corte_es_seco_entre_los_cuadros_44_y_45(self):
        ancho44, _ = fila_blanca(still(F44), CENTRO_Y)
        ancho45, _ = fila_blanca(still(F45), CENTRO_Y)
        self.assertAlmostEqual(
            ancho44, LADO_CUADRADO, delta=4, msg="el cuadro 44 (1,467 s) ya no esta en 100 px: %s" % ancho44
        )
        self.assertAlmostEqual(
            ancho45, 120, delta=5, msg="el cuadro 45 (1,5 s) no salto a 120 px: %s" % ancho45
        )

    def test_3_el_zoom_de_enfasis_arranca_en_3_5_s_y_se_queda_en_1_25(self):
        ancho105, _ = fila_blanca(still(F105), CENTRO_Y)
        ancho135, _ = fila_blanca(still(F135), CENTRO_Y)
        ancho145, _ = fila_blanca(still(F145), CENTRO_Y)
        self.assertAlmostEqual(
            ancho105, LADO_CUADRADO, delta=4, msg="el cuadro 105 (3,5 s) no arranca el zoom en 100 px: %s" % ancho105
        )
        self.assertAlmostEqual(
            ancho135, 125, delta=6, msg="el cuadro 135 (1 s despues) no llego a 125 px: %s" % ancho135
        )
        self.assertAlmostEqual(
            ancho145,
            ancho135,
            delta=2,
            msg="el zoom no se quedo despues de la animacion: %s en el 135 vs %s en el 145" % (ancho135, ancho145),
        )

    def test_4_una_escala_fuera_de_rango_rompe_el_render_con_el_rango_en_el_mensaje(self):
        SALIDA.mkdir(exist_ok=True)
        malos = SALIDA / "persona-mala.json"
        props = json.loads((RAIZ / PROPS).read_text(encoding="utf-8"))
        props["cortes"] = [{"desde_s": 1, "escala": 1.5}]
        malos.write_text(json.dumps(props), encoding="utf-8")
        r = remotion(
            "still",
            "DemoPersona",
            "out/persona-mala.png",
            "--frame=30",
            "--props=out/" + malos.name,
            esperar_fallo=True,
        )
        salida = (r.stdout or "") + (r.stderr or "")
        self.assertNotEqual(r.returncode, 0, "una escala de 1,5 no rompio el render:\n%s" % salida[-2000:])
        self.assertIn("rango", salida.lower(), "el error no nombra el rango permitido:\n%s" % salida[-2000:])
        self.assertIn("1.25", salida, "el error no nombra la escala maxima (1.25):\n%s" % salida[-2000:])

    def test_5_ningun_cuadro_deja_bordes_vacios(self):
        persona = rgb(ACENTO_SECUNDARIO)
        for cuadro in (F30, F44, F45, F60, F95, F105, F135, F145):
            im = still(cuadro).load()
            for xy in ESQUINAS:
                self.assertTrue(
                    all(abs(a - b) <= 12 for a, b in zip(im[xy], persona)),
                    "el cuadro %d deja un borde vacio en %s: %s" % (cuadro, xy, im[xy]),
                )


if __name__ == "__main__":
    unittest.main(verbosity=2)
