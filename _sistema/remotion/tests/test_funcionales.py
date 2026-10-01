"""Tests de S-016: Marca y Lista, las piezas de CONTRASTE y PASOS (A08).

Visuales: `npx remotion still` + Pillow, contra el render real de `DemoFuncionales`.
Los colores se miden por canal (no por luminancia) porque las piezas entran con
opacidad: una vineta a medio entrar ya es "naranja" aunque su luminancia este lejos
del color puro.
"""

import subprocess
import unittest
from pathlib import Path

from PIL import Image

from estilo_fijo import props_fijos

RAIZ = Path(__file__).resolve().parents[1]
PROPS_REL = props_fijos("demo-funcionales.json", "texto")  # S-044: estilo fijo, no el real
SALIDA = RAIZ / "out"
PUBLIC_DIR = "../../estilos/servicios-digitales-pbt/marca"

# Cuadros de la demo (30 fps): 33 = 1,1 s (la X todavia no entra), 44 = 1,467 s
# (la flecha todavia no entra), 45 = 1,5 s (X puesta sobre el texto),
# 60 = 2 s (flecha puesta), 84 = 2,8 s (solo el renglon 1 de la lista),
# 135 = 4,5 s (los tres renglones).
CUADRO_TEXTO = 33
CUADRO_SIN_FLECHA = 44
CUADRO_X = 45
CUADRO_FLECHA = 60
CUADRO_RENGLON_1 = 84
CUADRO_LISTA = 135

# Reparto de la demo (1080 x 1920): texto en (540, 500); X de 200 px encima,
# flecha de 160 px en (540, 800); lista en x0 65, y0 700, renglones de 56 px
# con interlineado 1,5 -> 84 px por linea.
TEXTO_CENTRO = (440, 440, 640, 560)
ZONA_X = (0, 420, 1080, 580)
BRAZO_IZQ = (460, 415, 500, 455)
CENTRO_X = (530, 490, 550, 510)
BRAZO_DER = (580, 415, 620, 455)
ZONA_FLECHA = (440, 700, 640, 900)

X0 = 65
Y0 = 700
LINEA = 84
BANDA_VINETAS_X = 101  # las vinetas van de x 65 a x 84 (0,35 x 56 px)
ZONA_VINETAS = (X0, 0, BANDA_VINETAS_X, 1250)
# El contrato pide que nada claro pase de la zona segura (x 1015).
DERECHA_ZONA_SEGURA = (1016, 700, 1080, 1250)
SEGUNDA_LINEA_RENGLON_3 = (X0, Y0 + 3 * LINEA, 1016, Y0 + 4 * LINEA)


def renglon(i):
    """Banda (x0, y0, x1, y1) del renglon i de la lista, en su primera linea."""
    return (0, Y0 + i * LINEA, 1080, Y0 + (i + 1) * LINEA)


# Del style-system.json de servicios-digitales-pbt (A07/A-016): acento_principal
# #F26522, positivo #25D366, negativo #D7263D, fondo_oscuro #111111.
def naranja(r, g, b):
    """El naranja del acento (#F26522), puro o mezclado con el fondo oscuro."""
    return r - g > 60 and r - b > 60 and r > 80


def verde(r, g, b):
    return g - r > 60 and g - b > 40


def rojo(r, g, b):
    """El rojo del negativo (#D7263D); el naranja del acento tambien pasa (no conviven)."""
    return r - g > 90 and r - b > 90 and r > 90


def claro(r, g, b):
    return r > 60 or g > 60 or b > 60


def cuenta(im, pred, banda=None):
    if banda is not None:
        im = im.crop(banda)
    return sum(1 for p in im.getdata() if pred(*p))


def franjas(im, banda=ZONA_VINETAS, hueco=10):
    """Tramos de y con vineta, agrupando los que estan a menos de `hueco` px."""
    m = im.crop(banda)
    ys = [y for y in range(m.height) if cuenta(m, naranja, (0, y, m.width, y + 1))]
    tramos = []
    for y in ys:
        if tramos and y - tramos[-1][1] <= hueco:
            tramos[-1][1] = y
        else:
            tramos.append([y, y])
    return tramos


def remotion_ok(*args, timeout=900):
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
            "remotion falló (%s):\n%s\n%s" % (r.returncode, (r.stdout or "")[-3000:], (r.stderr or "")[-3000:])
        )
    return r


def still(nombre, frame):
    destino = SALIDA / nombre
    if destino.exists():
        destino.unlink()
    remotion_ok("still", "DemoFuncionales", "out/" + nombre, "--frame=%d" % frame, "--props=" + PROPS_REL)
    return Image.open(destino).convert("RGB")


class TestFuncionales(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        SALIDA.mkdir(exist_ok=True)

    def test_1_cuadro_33_texto_sin_marca(self):
        im = still("funcionales-33.png", CUADRO_TEXTO)
        self.assertEqual(cuenta(im, rojo), 0, "hay pixels negativo antes de que entre la X")
        self.assertEqual(cuenta(im, verde), 0, "hay pixels positivo antes de que entre la flecha")
        self.assertGreater(cuenta(im, claro, TEXTO_CENTRO), 0, "no hay texto blanco cerca de (540, 500)")

    def test_2_cuadro_45_la_x_tacha_el_texto(self):
        im = still("funcionales-45.png", CUADRO_X)
        self.assertGreater(cuenta(im, rojo, ZONA_X), 0, "no hay X sobre la zona del texto (y 420-580)")
        self.assertGreater(cuenta(im, rojo, BRAZO_IZQ), 0, "la X no tiene brazo izquierdo")
        self.assertGreater(cuenta(im, rojo, CENTRO_X), 0, "la X no cruza su centro")
        self.assertGreater(cuenta(im, rojo, BRAZO_DER), 0, "la X no tiene brazo derecho")

    def test_3_la_flecha_entra_en_el_cuadro_60(self):
        im44 = still("funcionales-44.png", CUADRO_SIN_FLECHA)
        self.assertEqual(cuenta(im44, verde), 0, "hay pixels positivo antes de la flecha")
        im60 = still("funcionales-60.png", CUADRO_FLECHA)
        self.assertGreater(cuenta(im60, verde, ZONA_FLECHA), 0, "no hay flecha alrededor de (540, 800)")

    def test_4_cuadro_84_solo_la_primera_vineta(self):
        im = still("funcionales-84.png", CUADRO_RENGLON_1)
        self.assertGreater(cuenta(im, naranja, renglon(0)), 0, "no hay vineta en el primer renglon")
        for i in (1, 2):
            self.assertEqual(cuenta(im, naranja, renglon(i)), 0, "ya hay vineta en el renglon %d" % (i + 1))
        tramos = franjas(im)
        self.assertEqual(len(tramos), 1, "no hay exactamente una vineta en x 65-100: %s" % tramos)

    def test_5_cuadro_135_los_tres_renglones(self):
        im = still("funcionales-135.png", CUADRO_LISTA)

        tramos = franjas(im)
        self.assertEqual(len(tramos), 3, "no hay tres vinetas en x 65-100 a tres alturas: %s" % tramos)
        for i, (y0, y1) in enumerate(tramos):
            self.assertGreaterEqual(y0, Y0 + i * LINEA, "la vineta %d sube de su renglon" % (i + 1))
            self.assertLessEqual(y1, Y0 + (i + 1) * LINEA, "la vineta %d baja de su renglon" % (i + 1))

        # La palabra clave del renglon 2 ("*usuarios*") va en el acento, a la derecha de la vineta.
        self.assertGreater(
            cuenta(im, naranja, (150, Y0 + LINEA, 1016, Y0 + 2 * LINEA)),
            0,
            "no hay palabra clave en acento a la derecha de x 150 en el renglon 2",
        )

        # El texto no se sale de la zona segura (x 1015).
        self.assertEqual(cuenta(im, claro, DERECHA_ZONA_SEGURA), 0, "hay texto a la derecha de x 1015")

        # El renglon 3 es mas largo que el ancho: salta de linea.
        self.assertGreater(
            cuenta(im, claro, SEGUNDA_LINEA_RENGLON_3), 0, "el renglon 3 no ocupa mas de una linea"
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
