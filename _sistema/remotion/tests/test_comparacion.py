"""Tests de S-026: Flujo y DosColumnas, el grafico ANTES/AHORA del piloto (A08).

Visuales: `npx remotion still` + Pillow, contra el render real de `DemoComparacion`.
Los colores se miden por diferencia de luminancia (el mismo criterio que test_graficos):
acento_secundario (#E1BFB3, luma 199) esta lejos del fondo oscuro (luma 17), del
acento_principal (#F26522, 135) y del texto blanco (255), asi que cada pieza se aisla.

Las cajas no se buscan por coordenadas fijas sino por estructura: en una columna, las
filas con acento_secundario forman bloques (cajas y flechas, separados por el hueco del
flex) y se distinguen por el ancho de su corrida horizontal mas larga: una caja tiene el
borde de arriba/abajo de 435 px; una flecha, trazos de menos de 20 px.
"""

import subprocess
import unittest
from pathlib import Path

from PIL import Image, ImageChops

from estilo_fijo import props_fijos

RAIZ = Path(__file__).resolve().parents[1]
SALIDA = RAIZ / "out"
PUBLIC_DIR = "../../estilos/servicios-digitales-pbt/marca"
PROPS = props_fijos("demo-comparacion.json", "texto")  # S-044: estilo fijo, no el real
COMPOSICION = "DemoComparacion"

# Del style-system.json de servicios-digitales-pbt (A07/A-016).
ACENTO_PRINCIPAL = "#F26522"
ACENTO_SECUNDARIO = "#E1BFB3"
TEXTO_SOBRE_OSCURO = "#FFFFFF"
LINEA = "#8D7166"

# Cuadros de la demo (30 fps): 12 = 0,4 s (solo el titulo de la izquierda),
# 33 = 1,1 s (dos pasos y la flecha de la izquierda, el tercero no),
# 90 = 3,0 s (el destacado de la derecha), 150 = 5,0 s (todo puesto).
CUADRO_TITULO_IZQ = 12
CUADRO_DOS_PASOS = 33
CUADRO_DESTACADO = 90
CUADRO_FINAL = 150

# Mitades y columnas (1080 de ancho; columnas en x 65-520 y 560-1015).
MITAD_IZQ = (0, 0, 540, 1920)
MITAD_DER = (540, 0, 1080, 1920)
ZONA_COLUMNAS = (65, 270, 1015, 1250)
COLUMNA_IZQ = (65, 270, 520, 1250)
COLUMNA_DER = (560, 270, 1015, 1250)
ZONA_LINEA = (530, 295, 550, 1250)

# Una corrida horizontal de mas de 300 px es un borde de caja (435 de ancho);
# una de menos de 60 px, un trazo de flecha.
ANCHO_CAJA_MIN = 300
ANCHO_FLECHA_MAX = 60

TOL = 25  # diferencia de luminancia al color buscado
TOL_BLANCO = 30  # el blanco puro; deja fuera el acento_secundario (luma 199)


def rgb(hexadecimal):
    h = hexadecimal.lstrip("#")
    return tuple(int(h[i : i + 2], 16) for i in (0, 2, 4))


def mascara(im, color, tol):
    """Pixeles a menos de `tol` de luminancia de `color`."""
    fondo = Image.new("RGB", im.size, color)
    return ImageChops.difference(im, fondo).convert("L").point(lambda v: 255 if v <= tol else 0, mode="L")


def cuenta(im, color, tol=TOL):
    return mascara(im, color, tol).histogram()[255]


def caja(im, color, tol=TOL):
    """Bounding box de los pixeles del color, o None si no hay ninguno."""
    return mascara(im, color, tol).getbbox()


def filas(im, banda, color, tol=TOL):
    """[(y absoluto, cuantos pixeles del color)] de la banda (x0, y0, x1, y1)."""
    x0, y0, _, _ = banda
    m = mascara(im.crop(banda), color, tol)
    w, h = m.size
    crudo = m.tobytes()
    return [(y0 + y, crudo[y * w : (y + 1) * w].count(255)) for y in range(h)]


def bloques(filas_con_pixeles, hueco=2):
    """Rangos [y0, y1) de filas seguidas con pixeles (tolera hasta `hueco` vacias)."""
    rangos = []
    for y, n in filas_con_pixeles:
        if n == 0:
            continue
        if rangos and y - rangos[-1][1] <= hueco:
            rangos[-1][1] = y + 1
        else:
            rangos.append([y, y + 1])
    return rangos


def corrida_max(im, banda, color, tol=TOL):
    """Corrida horizontal mas larga del color dentro de la banda."""
    m = mascara(im.crop(banda), color, tol)
    w, h = m.size
    crudo = m.tobytes()
    mejor = 0
    for y in range(h):
        run = 0
        for v in crudo[y * w : (y + 1) * w]:
            run = run + 1 if v else 0
            if run > mejor:
                mejor = run
    return mejor


def remotion(*args, timeout=900):
    return subprocess.run(
        ["cmd", "/c", "npx", "remotion", *args, "--public-dir=" + PUBLIC_DIR],
        cwd=str(RAIZ),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=timeout,
    )


def still(nombre, frame):
    destino = SALIDA / nombre
    if destino.exists():
        destino.unlink()
    r = remotion("still", COMPOSICION, "out/" + nombre, "--frame=%d" % frame, "--props=" + PROPS)
    if r.returncode != 0:
        raise AssertionError(
            "remotion fallo (%s):\n%s\n%s" % (r.returncode, (r.stdout or "")[-3000:], (r.stderr or "")[-3000:])
        )
    return Image.open(destino).convert("RGB")


def cajas_de(im, banda):
    """Bloques de la columna que son cajas (corrida ancha), no flechas."""
    return [
        r
        for r in bloques(filas(im, banda, ACENTO_SECUNDARIO))
        if corrida_max(im, (banda[0], r[0], banda[2], r[1]), ACENTO_SECUNDARIO) > ANCHO_CAJA_MIN
    ]


class TestComparacion(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        SALIDA.mkdir(exist_ok=True)

    def test_1_cuadro_12_solo_el_titulo_de_la_izquierda(self):
        im = still("comparacion-12.png", CUADRO_TITULO_IZQ)
        self.assertGreater(cuenta(im.crop(MITAD_IZQ), rgb(ACENTO_PRINCIPAL)), 0, "no hay titulo a la izquierda")
        self.assertEqual(cuenta(im.crop(MITAD_DER), rgb(ACENTO_PRINCIPAL)), 0, "hay acento a la derecha antes de su titulo")
        self.assertEqual(cuenta(im, rgb(ACENTO_SECUNDARIO)), 0, "hay cajas antes de su primer paso")

    def test_2_cuadro_33_dos_cajas_y_una_flecha_a_la_izquierda(self):
        im = still("comparacion-33.png", CUADRO_DOS_PASOS)
        banda = COLUMNA_IZQ
        rangos = bloques(filas(im, banda, ACENTO_SECUNDARIO))
        self.assertEqual(len(rangos), 3, "se esperaban caja, flecha y caja: %s" % rangos)

        anchos = [corrida_max(im, (banda[0], r[0], banda[2], r[1]), ACENTO_SECUNDARIO) for r in rangos]
        self.assertGreater(anchos[0], ANCHO_CAJA_MIN, "el primer bloque no es una caja: %s" % anchos[0])
        self.assertLess(anchos[1], ANCHO_FLECHA_MAX, "entre las cajas no hay una flecha: %s" % anchos[1])
        self.assertTrue(0 < anchos[1], "la flecha no se ve: %s" % anchos[1])
        self.assertGreater(anchos[2], ANCHO_CAJA_MIN, "el tercer bloque no es una caja: %s" % anchos[2])

    def test_3_cuadro_90_destacado_a_la_derecha_y_linea_al_medio(self):
        im = still("comparacion-90.png", CUADRO_DESTACADO)
        self.assertGreater(
            corrida_max(im, COLUMNA_DER, rgb(ACENTO_PRINCIPAL)),
            ANCHO_CAJA_MIN,
            "no hay una caja llena de acento_principal a la derecha",
        )
        self.assertGreater(cuenta(im.crop(ZONA_LINEA), rgb(LINEA)), 0, "no esta el separador del medio")

    def test_4_cuadro_150_las_dos_columnas_completas(self):
        im = still("comparacion-150.png", CUADRO_FINAL)

        bbox = caja(im, rgb(ACENTO_SECUNDARIO))
        self.assertIsNotNone(bbox, "no hay cajas")
        self.assertGreaterEqual(bbox[0], ZONA_COLUMNAS[0], "una caja se sale por la izquierda: %s" % (bbox,))
        self.assertLessEqual(bbox[2], ZONA_COLUMNAS[2], "una caja se sale por la derecha: %s" % (bbox,))
        self.assertGreaterEqual(bbox[1], ZONA_COLUMNAS[1], "una caja se sale por arriba: %s" % (bbox,))
        self.assertLessEqual(bbox[3], ZONA_COLUMNAS[3], "una caja se sale por abajo: %s" % (bbox,))

        for banda, esperadas in ((COLUMNA_IZQ, 3), (COLUMNA_DER, 4)):
            cajas = cajas_de(im, banda)
            self.assertEqual(len(cajas), esperadas, "cajas en %s: %s" % (banda, cajas))
            # Ningun texto (blanco) fuera de una caja.
            for y, n in filas(im, banda, rgb(TEXTO_SOBRE_OSCURO), TOL_BLANCO):
                if n == 0:
                    continue
                self.assertTrue(
                    any(r[0] <= y < r[1] for r in cajas), "texto fuera de las cajas en y=%d (%s)" % (y, cajas)
                )


if __name__ == "__main__":
    unittest.main(verbosity=2)
