"""Tests de S-015: EntradaDesenfoque, TransicionLuz y FundidoNegro (A08).

Todo es visual: `npx remotion still` sobre la composicion `DemoTransiciones` + Pillow.
La demo no usa archivos de marca (ni fotos ni fuentes), asi que no hace falta `--public-dir`.
"""

import subprocess
import sys
import unittest
from pathlib import Path

from PIL import Image, ImageStat

from estilo_fijo import props_fijos

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

RAIZ = Path(__file__).resolve().parents[1]
PROPS = props_fijos("demo-transiciones.json", "texto")  # S-044: estilo fijo, no el real
SALIDA = RAIZ / "out"
PUBLIC_DIR = "../../estilos/servicios-digitales-pbt/marca"

# Del style-system.json de servicios-digitales-pbt (A07/A-016).
FONDO_OSCURO = "#111111"
ACENTO_PRINCIPAL = "#F26522"
ACENTO_SECUNDARIO = "#E1BFB3"
BLANCO = "#FFFFFF"

# Reparto de la demo (1080 x 1920, 30 fps, 180 cuadros):
#   0-0,1 s  entrada con desenfoque (20 px -> 0)
#   5 s      TransicionLuz: corte de la persona al Lienzo, luz 4,85-5,15 s
#   5,6-6 s  fundido a negro (animacion.fundido_final.s = 0,4 s)
CUADRO_0 = 0
CUADRO_6 = 6
CUADRO_30 = 30
CUADRO_SIN_LUZ = 140  # 4,67 s
CUADRO_LUZ = 150  # 5,00 s: centro de la luz
CUADRO_CORTE = 156  # 5,20 s: ya corto al Lienzo y la luz se fue
CUADRO_ANTES_FUNDIDO = 165  # 5,50 s
CUADRO_ULTIMO = 179  # 5,97 s

# Persona sustituta: cuadrado blanco de 100 px centrado (x 490-590, y 910-1010)
# y franja blanca horizontal en y 670 (y 650-690).
BORDE_CUADRADO = (440, 940, 540, 980)  # recorte a caballo del borde izquierdo del cuadrado
LEJOS_DEL_CUADRADO_Y_LA_FRANJA = ((100, 100), (1000, 300), (200, 1800), (900, 1500))

# Bloque del Lienzo: cuadrado de 300 px centrado (x 390-690, y 810-1110).
CENTRO = (540, 960)
ESQUINA = (50, 50)

_STILLS = {}


def rgb(hexadecimal):
    h = hexadecimal.lstrip("#")
    return tuple(int(h[i : i + 2], 16) for i in (0, 2, 4))


def remotion(*args, timeout=900):
    """Corre `npx remotion ...` con cwd = _sistema/remotion. Falla el test si sale mal."""
    r = subprocess.run(
        ["cmd", "/c", "npx", "remotion", *args, "--public-dir=" + PUBLIC_DIR],
        cwd=str(RAIZ),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=timeout,
    )
    if r.returncode != 0:
        raise AssertionError(
            "remotion fallo (%s):\n%s\n%s"
            % (r.returncode, (r.stdout or "")[-3000:], (r.stderr or "")[-3000:])
        )
    return r


def still(cuadro):
    """Cuadro de DemoTransiciones, cacheado (la suite no renderiza dos veces el mismo)."""
    if cuadro not in _STILLS:
        SALIDA.mkdir(exist_ok=True)
        destino = SALIDA / ("trans-%d.png" % cuadro)
        if destino.exists():
            destino.unlink()
        remotion("still", "DemoTransiciones", "out/" + destino.name, "--frame=%d" % cuadro, "--props=" + PROPS)
        _STILLS[cuadro] = Image.open(destino).convert("RGB")
    return _STILLS[cuadro]


def varianza(im):
    return ImageStat.Stat(im.convert("L")).var[0]


def media(im):
    return ImageStat.Stat(im.convert("L")).mean[0]


def canal_max(im):
    return max(max(canal.getextrema()) for canal in im.split())


def cerca(im, xy, color, tol):
    return all(abs(a - b) <= tol for a, b in zip(im.getpixel(xy), color))


class TestTransiciones(unittest.TestCase):
    def test_1_la_entrada_arranca_borrosa_y_a_los_0_2_s_ya_es_nitida(self):
        im0, im6, im30 = still(CUADRO_0), still(CUADRO_6), still(CUADRO_30)
        self.assertEqual(im0.size, (1080, 1920))
        v0, v6, v30 = (varianza(im.crop(BORDE_CUADRADO)) for im in (im0, im6, im30))
        self.assertLess(
            v0,
            0.8 * v6,
            "el cuadro 0 no esta mas borroso que el 6: varianza %s vs %s" % (v0, v6),
        )
        self.assertLess(
            abs(v6 - v30),
            0.1 * v30,
            "el cuadro 6 no es igual de nitido que el 30: varianza %s vs %s" % (v6, v30),
        )

    def test_2_antes_de_la_luz_no_hay_ninguna_capa_encima(self):
        im = still(CUADRO_SIN_LUZ)
        for xy in LEJOS_DEL_CUADRADO_Y_LA_FRANJA:
            self.assertTrue(
                cerca(im, xy, rgb(ACENTO_SECUNDARIO), 12),
                "el cuadro 140 (0,67 s antes de la luz) no es la persona en %s: %s" % (xy, im.getpixel(xy)),
            )

    def test_3_la_luz_ilumina_todo_al_centro_y_deja_paso_al_lienzo(self):
        im140, im150, im156 = still(CUADRO_SIN_LUZ), still(CUADRO_LUZ), still(CUADRO_CORTE)
        b140, b150, b156 = media(im140), media(im150), media(im156)
        self.assertGreater(b150, b140 + 25, "el cuadro 150 no es mucho mas brillante que el 140: %s vs %s" % (b150, b140))
        self.assertGreater(b150, b156 + 80, "el cuadro 150 no es mucho mas brillante que el 156: %s vs %s" % (b150, b156))
        self.assertGreater(min(im150.convert("L").getextrema()), 200, "el cuadro 150 no llega casi a blanco")

        self.assertTrue(
            cerca(im156, ESQUINA, rgb(FONDO_OSCURO), 8),
            "el cuadro 156 no tiene fondo_oscuro en la esquina: %s" % (im156.getpixel(ESQUINA),),
        )
        self.assertTrue(
            cerca(im156, CENTRO, rgb(ACENTO_PRINCIPAL), 12),
            "el cuadro 156 no corto al Lienzo (el bloque): %s" % (im156.getpixel(CENTRO),),
        )

    def test_5_cuadro_0_sin_borde_oscuro(self):
        # Con el desenfoque de entrada, la capa se agranda lo justo para que el borde
        # no se oscurezca al tirar del fondo: a 5 px del borde todavia es la persona.
        im = still(CUADRO_0)
        for xy in ((5, 960), (1074, 960), (540, 5), (540, 1914)):
            self.assertTrue(
                cerca(im, xy, rgb(ACENTO_SECUNDARIO), 12),
                "el pixel %s del borde no es del color de la persona: %s" % (xy, im.getpixel(xy)),
            )

    def test_4_el_fundido_final_tapa_todo_en_el_ultimo_cuadro(self):
        im165, im179 = still(CUADRO_ANTES_FUNDIDO), still(CUADRO_ULTIMO)
        self.assertGreater(canal_max(im165), 100, "el cuadro 165 (antes del fundido) ya esta negro: %s" % canal_max(im165))
        self.assertLess(
            canal_max(im179),
            20,
            "el cuadro 179 (ultimo) no esta casi negro: canal mas alto %s" % canal_max(im179),
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
