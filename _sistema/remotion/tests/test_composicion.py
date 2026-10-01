"""Tests de S-018: DisenoPanel, TarjetaTitulo y RotuloEnlace (A08).

Todo es visual: `npx remotion still` sobre la composicion `DemoComposicion` + Pillow.
Los archivos de marca (logo, foto) se sirven con `--public-dir ../../estilos/servicios-digitales-pbt/marca`
(corriendo desde `_sistema/remotion`), asi `staticFile` los encuentra sin copiar nada.
"""

import re
import subprocess
import unittest
from pathlib import Path

from PIL import Image, ImageChops

from estilo_fijo import props_fijos

RAIZ = Path(__file__).resolve().parents[1]
PROPS = props_fijos("demo-composicion.json", "texto")  # S-044: estilo fijo, no el real
PUBLIC_DIR = "../../estilos/servicios-digitales-pbt/marca"
SALIDA = RAIZ / "out"
COMPONENTES = RAIZ / "src" / "componentes"

# Del style-system.json de servicios-digitales-pbt (A07/A-016).
FONDO_OSCURO = "#111111"
ACENTO_PRINCIPAL = "#F26522"
ACENTO_SECUNDARIO = "#E1BFB3"
TEXTO_SOBRE_OSCURO = "#FFFFFF"

# Composicion: 1080 x 1920, 30 fps.
CUADRO_PERSONA = 15        # 0,5 s: persona a pantalla completa, sin desplazar.
CUADRO_PANEL = 45          # 1,5 s: panel arriba, persona bajada (ojos en 1125).
CUADRO_TARJETA = 115       # 3,83 s: tarjeta asentada.
CUADRO_ROTULO_ANTES = 100  # 3,33 s: todavia sin rotulo.
CUADRO_ROTULO_FIN = 130    # 4,33 s: rotulo completo con logo.

# Cuadrado blanco de los "ojos" de la persona sustituta: 100 px en x 540.
LADO_OJOS = 100
OJOS_SIN_PANEL = 660
OJOS_CON_PANEL = 1125

BANDA_TARJETA = (0, 270, 1080, 600)
BANDA_ROTULO = (0, 950, 1080, 1120)
# Con el panel puesto el cuadrado de los ojos cae dentro de la banda del rotulo;
# se enmascara para medir solo el logo (es persona, no rotulo).
OJOS_EN_BANDA = (480, 120, 600, 170)  # coords locales de BANDA_ROTULO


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

    def test_1_con_panel_los_ojos_caen_en_el_centro_de_cara_y(self):
        im = still("comp-45.png", CUADRO_PANEL)
        self.assertEqual(im.size, (1080, 1920))

        region = im.crop((300, 1000, 780, 1300))
        ojos = caja(region, rgb(TEXTO_SOBRE_OSCURO), 30)
        self.assertIsNotNone(ojos, "el cuadro 45 no muestra el cuadrado de los ojos")
        x0, y0, x1, y1 = ojos
        self.assertLess(abs(y0 + 1000 + (y1 - y0) / 2 - OJOS_CON_PANEL), 6, "ojos fuera de 1125: %s" % (ojos,))
        self.assertLess(abs((x1 - x0) - LADO_OJOS), 3, "los ojos no miden 100 px de ancho: %s" % (x1 - x0,))
        self.assertLess(abs((y1 - y0) - LADO_OJOS), 3, "los ojos no miden 100 px de alto: %s" % (y1 - y0,))

        for x in (100, 980):
            self.assertTrue(
                cerca(im, (x, 1500), rgb(ACENTO_SECUNDARIO), 12),
                "la persona no cubre el ancho en x %d: %s" % (x, im.getpixel((x, 1500))),
            )

    def test_2_antes_del_panel_los_ojos_estan_arriba(self):
        im = still("comp-15.png", CUADRO_PERSONA)
        region = im.crop((300, 400, 780, 900))
        ojos = caja(region, rgb(TEXTO_SOBRE_OSCURO), 30)
        self.assertIsNotNone(ojos, "el cuadro 15 no muestra el cuadrado de los ojos")
        x0, y0, x1, y1 = ojos
        self.assertLess(abs(y0 + 400 + (y1 - y0) / 2 - OJOS_SIN_PANEL), 4, "ojos fuera de 660: %s" % (ojos,))

    def test_3_la_tarjeta_pone_el_titulo_a_la_derecha_del_anillo_y_no_baja_de_560(self):
        im = still("comp-115.png", CUADRO_TARJETA)
        banda = im.crop(BANDA_TARJETA)

        anillo = caja(banda, rgb(ACENTO_PRINCIPAL), 12)
        self.assertIsNotNone(anillo, "el cuadro 115 no tiene el anillo de la foto (acento_principal)")

        # El titulo, a la derecha del anillo.
        titulo = caja(banda.crop((anillo[2], 0, banda.width, banda.height)), rgb(TEXTO_SOBRE_OSCURO), 40)
        self.assertIsNotNone(titulo, "no hay titulo blanco a la derecha del anillo")

        centro_anillo = (anillo[1] + anillo[3]) / 2
        centro_titulo = titulo[1] + (titulo[3] - titulo[1]) / 2
        self.assertLess(abs(centro_anillo - centro_titulo), 60, "anillo y titulo no estan a la misma altura")

        # Nada de la tarjeta por debajo de y 560 (270 + 290).
        self.assertLessEqual(max(anillo[3], titulo[3]), 560 - BANDA_TARJETA[1], "la tarjeta baja de y 560")

    def test_4_el_logo_entra_con_el_rotulo(self):
        antes = still("comp-100.png", CUADRO_ROTULO_ANTES).crop(BANDA_ROTULO)
        antes.paste(rgb(FONDO_OSCURO), OJOS_EN_BANDA)
        self.assertEqual(
            cuenta(antes, rgb(TEXTO_SOBRE_OSCURO), 30), 0, "el cuadro 100 ya muestra el logo"
        )

        fin = still("comp-130.png", CUADRO_ROTULO_FIN).crop(BANDA_ROTULO)
        fin.paste(rgb(FONDO_OSCURO), OJOS_EN_BANDA)
        self.assertGreater(cuenta(fin, rgb(TEXTO_SOBRE_OSCURO), 30), 0, "el cuadro 130 no muestra el logo")

    def test_6_cuadro_45_el_fondo_del_panel_tapa_todo_el_ancho(self):
        im = still("comp-45.png", CUADRO_PANEL)
        for x in (30, 1050):
            self.assertTrue(
                cerca(im, (x, 700), rgb(FONDO_OSCURO), 6),
                "el fondo del panel no tapa el ancho en x %d: %s" % (x, im.getpixel((x, 700))),
            )

    def test_5_ningun_tamano_en_px_escrito_en_los_componentes(self):
        permitidos = {"0", "1", "2", "50", "100"}
        propiedades = (
            "fontSize|width|height|borderRadius|marginTop|marginBottom|marginLeft|marginRight|"
            "padding|paddingTop|paddingBottom|paddingLeft|paddingRight|gap|top|left|right|bottom"
        )
        en_propiedad = re.compile(r"(?:%s)\s*:\s*[\"'`]?(-?\d+(?:\.\d+)?)" % propiedades)
        suelto = re.compile(r"(?<![\w$])(\d+(?:\.\d+)?)px")
        constante = re.compile(r"_PX\s*=\s*(-?\d+(?:\.\d+)?)")

        for nombre in ("DisenoPanel.tsx", "TarjetaTitulo.tsx", "RotuloEnlace.tsx"):
            texto = (COMPONENTES / nombre).read_text(encoding="utf-8")
            for numero in en_propiedad.findall(texto) + suelto.findall(texto) + constante.findall(texto):
                if numero.lstrip("-") not in permitidos:
                    self.fail("%s tiene un tamano en px escrito: %s" % (nombre, numero))


if __name__ == "__main__":
    unittest.main(verbosity=2)
