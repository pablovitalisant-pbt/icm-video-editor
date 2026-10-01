"""Tests de S-014: DisenoPanel, RotuloEnlace y TarjetaTitulo (A08).

Todo es visual: `npx remotion still` sobre la composicion `DemoComposicion` + Pillow.
Los archivos de marca (logo, foto) se sirven con `--public-dir ../../estilos/servicios-digitales-pbt/marca`
(corriendo desde `_sistema/remotion`), asi `staticFile` los encuentra sin copiar nada.
"""

import subprocess
import unittest
from pathlib import Path

from PIL import Image, ImageChops

RAIZ = Path(__file__).resolve().parents[1]
PROPS = "props/demo-composicion.json"
PUBLIC_DIR = "../../estilos/servicios-digitales-pbt/marca"
SALIDA = RAIZ / "out"

# Del style-system.json de servicios-digitales-pbt (A07/A-016).
FONDO_OSCURO = "#111111"
ACENTO_PRINCIPAL = "#F26522"
ACENTO_SECUNDARIO = "#E1BFB3"
TEXTO_SOBRE_OSCURO = "#FFFFFF"

# Reparto de la demo (1080 x 1920, 30 fps): 0-1 s persona a pantalla completa;
# desde 1 s el panel ocupa y 270-960 y la persona y 960-1920, centrada en x
# (escala 0,5 de una fuente de 1080 x 1920 -> x 270-810).
CENTRO_X = 540
Y_PANEL = 300
Y_PERSONA = 1500

# Rotulo de enlace: centro_y 1150, caja de 44 px de texto + 22 de relleno vertical.
BANDA_ROTULO = (0, 1050, 1080, 1250)
Y_ROTULO = 1150

# Tarjeta de titulo en reel: arriba al centro, dentro de y 270-600 (el anillo de la foto).
BANDA_TARJETA = (0, 270, 1080, 600)

# Cuadros: 15 = 0,5 s (persona entera); 45 = 1,5 s (panel arriba, persona abajo);
# 115 = 3,83 s (tarjeta de titulo ya asentada); 122 = 4,07 s (rotulo al ~22 % de
# su entrada de 0,3 s desde 4 s) y 130 = 4,33 s (rotulo completo).
CUADRO_PERSONA = 15
CUADRO_PANEL = 45
CUADRO_TARJETA = 115
CUADRO_ROTULO_MITAD = 122
CUADRO_ROTULO_FIN = 130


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


def still(nombre, frame):
    destino = SALIDA / nombre
    if destino.exists():
        destino.unlink()
    remotion("still", "DemoComposicion", "out/" + nombre, "--frame=%d" % frame, "--props=" + PROPS)
    return Image.open(destino).convert("RGB")


def mascara(im, color, tol):
    """Pixeles a menos de `tol` de luminancia de `color`."""
    fondo = Image.new("RGB", im.size, color)
    return ImageChops.difference(im, fondo).convert("L").point(lambda v: 255 if v <= tol else 0, mode="L")


def cuenta(im, color, tol):
    return mascara(im, color, tol).histogram()[255]


def caja(im, color, tol):
    return mascara(im, color, tol).getbbox()


def cerca(im, xy, color, tol):
    return all(abs(a - b) <= tol for a, b in zip(im.getpixel(xy), color))


class TestComposicion(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        SALIDA.mkdir(exist_ok=True)

    def test_1_la_persona_cubre_la_pantalla_antes_del_panel(self):
        im = still("comp-15.png", CUADRO_PERSONA)
        self.assertEqual(im.size, (1080, 1920))
        self.assertTrue(
            cerca(im, (CENTRO_X, Y_PANEL), rgb(ACENTO_SECUNDARIO), 12),
            "el cuadro 15 (0,5 s) no es persona a pantalla completa: %s" % (im.getpixel((CENTRO_X, Y_PANEL)),),
        )

    def test_2_desde_el_panel_arriba_y_la_persona_abajo(self):
        im = still("comp-45.png", CUADRO_PANEL)
        self.assertFalse(
            cerca(im, (CENTRO_X, Y_PANEL), rgb(ACENTO_SECUNDARIO), 12),
            "el cuadro 45 (1,5 s) sigue mostrando la persona arriba: %s" % (im.getpixel((CENTRO_X, Y_PANEL)),),
        )
        self.assertTrue(
            cerca(im, (CENTRO_X, Y_PERSONA), rgb(ACENTO_SECUNDARIO), 12),
            "el cuadro 45 no muestra la persona abajo: %s" % (im.getpixel((CENTRO_X, Y_PERSONA)),),
        )

    def test_3_el_rotulo_completo_es_una_caja_de_acento_con_texto_blanco(self):
        im = still("comp-130.png", CUADRO_ROTULO_FIN)
        banda = im.crop(BANDA_ROTULO)
        caja_acento = caja(banda, rgb(ACENTO_PRINCIPAL), 12)
        self.assertIsNotNone(caja_acento, "el cuadro 130 no tiene rotulo (acento_principal)")
        x0, y0, x1, y1 = caja_acento
        self.assertGreaterEqual(x0, 65, "el rotulo se sale de la zona segura por la izquierda: %s" % x0)
        self.assertLessEqual(x1, 1015, "el rotulo se sale de la zona segura por la derecha: %s" % x1)
        self.assertLess(
            abs((BANDA_ROTULO[1] + (y0 + y1) / 2) - Y_ROTULO),
            60,
            "el rotulo no esta centrado en y %d: %s" % (Y_ROTULO, caja_acento),
        )

        texto = im.crop((x0, BANDA_ROTULO[1] + y0, x1, BANDA_ROTULO[1] + y1))
        self.assertGreater(cuenta(texto, rgb(TEXTO_SOBRE_OSCURO), 40), 0, "el rotulo no tiene texto blanco adentro")

    def test_4_el_rotulo_crece_de_izquierda_a_derecha(self):
        im = still("comp-122.png", CUADRO_ROTULO_MITAD)
        c122 = caja(im.crop(BANDA_ROTULO), rgb(ACENTO_PRINCIPAL), 12)
        self.assertIsNotNone(c122, "el cuadro 122 no tiene rotulo todavia")
        c130 = caja(still("comp-130.png", CUADRO_ROTULO_FIN).crop(BANDA_ROTULO), rgb(ACENTO_PRINCIPAL), 12)

        ancho122, ancho130 = c122[2] - c122[0], c130[2] - c130[0]
        self.assertLess(ancho122, ancho130, "el rotulo no crece: %s vs %s" % (ancho122, ancho130))
        self.assertLessEqual(
            abs(c122[0] - c130[0]), 4, "el rotulo se corre al crecer: %s vs %s" % (c122[0], c130[0])
        )

    def test_5_la_tarjeta_tiene_el_anillo_de_la_foto(self):
        im = still("comp-115.png", CUADRO_TARJETA)
        banda = im.crop(BANDA_TARJETA)
        anillo = caja(banda, rgb(ACENTO_PRINCIPAL), 12)
        self.assertIsNotNone(anillo, "el cuadro 115 no tiene el anillo de la foto (acento_principal)")
        x0, y0, x1, y1 = anillo
        self.assertLessEqual(y1, BANDA_TARJETA[3] - BANDA_TARJETA[1], "el anillo se sale de y 270-600: %s" % (anillo,))

        area = (x1 - x0) * (y1 - y0)
        pintados = cuenta(banda, rgb(ACENTO_PRINCIPAL), 12)
        self.assertLess(pintados, 0.3 * area, "no es un anillo sino una mancha llena: %s de %s" % (pintados, area))


if __name__ == "__main__":
    unittest.main(verbosity=2)
