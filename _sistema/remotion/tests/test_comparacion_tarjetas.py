"""Tests de S-043: DosColumnas y Flujo en tarjetas (ANTES/AHORA), B11 ronda 1.

Visuales: `npx remotion still` + Pillow, contra el render real de `DemoComparacion`.
El estilo es el FIJO "tarjetas" (`tests/estilos/tarjetas.json`, S-044), nunca el real.

Sobre el lienzo `fondo_claro` las tarjetas normales (relleno `fondo_claro`) son del mismo
color que el fondo: se las ve por su borde `fondo_oscuro` y su sombra dura, del mismo
color. El borde es un rectangulo completo, asi que el borde izquierdo de cada tarjeta es
una corrida vertical `fondo_oscuro` en x 571 (entre las flechas, que van centradas): una
por tarjeta. El bbox oscuro de esa banda mide `ancho_tarjeta` + `sombra_px` (la sombra
corre al borde, no al pie izquierdo) y debajo de la tarjeta queda una corrida horizontal
oscura de mas de 300 px: la sombra. La tarjeta apagada no tiene ninguna de las dos.
"""

import subprocess
import unittest
from pathlib import Path

from PIL import Image, ImageChops, ImageFilter

from estilo_fijo import props_fijos

RAIZ = Path(__file__).resolve().parents[1]
SALIDA = RAIZ / "out"
PUBLIC_DIR = "../../estilos/servicios-digitales-pbt/marca"
COMPOSICION = "DemoComparacion"
COMPOSICION_MARCA = "DemoFuncionales"

# S-044: estilo fijo de prueba, no el real.
PROPS = props_fijos("demo-comparacion-tarjetas.json", "tarjetas")
PROPS_MARCA = props_fijos("demo-marca-tarjetas.json", "tarjetas")
PROPS_MARCA_TEXTO = props_fijos("demo-marca-tarjetas.json", "texto")

# Del estilo fijo tests/estilos/tarjetas.json (A07/A-016).
FONDO_OSCURO = "#111111"
FONDO_CLARO = "#F9F9F9"
ACENTO_PRINCIPAL = "#F26522"
APAGADO_FONDO = "#EDEDED"
APAGADO_BORDE = "#BDBDBD"
LINEA = "#8D7166"
NEGATIVO = "#D7263D"

# Sobre el fondo claro, `fondo_oscuro` (luma 17) solo lo dan bordes, sombras, la pildora
# del titulo y el texto oscuro del acento; `apagado_fondo` (237) esta a 12 del `fondo_claro`
# (249), asi que su tolerancia es chica; el acento (luma 136) esta lejos de todo.
TOL_OSCURO = 8
TOL_APAGADO = 4
TOL_ACENTO = 30
TOL_LINEA = 25
TOL_NEGATIVO = 40

# Reparto de las columnas (1080 de ancho; 65-520 y 560-1015, zona segura x 65-1015).
COLUMNA_IZQ = (65, 270, 520, 1250)
COLUMNA_DER = (560, 270, 1015, 1250)
BANDA_TITULO_IZQ = (65, 270, 520, 420)
BANDA_TITULO_DER = (560, 270, 1015, 420)
ZONA_LINEA = (530, 295, 550, 1250)
ZONA_X = (0, 420, 1080, 580)  # la X de DemoFuncionales (540, 500) de 200 px

CUADRO_FINAL = 150  # 5,0 s: las dos columnas completas
CUADRO_X = 60  # 2,0 s: la X de la demo funcional ya entro (1,2 s) y falta el contraste

ANCHO_TARJETA = 435  # (1015 - 65 - 40) / 2 - 20 de margen de caja en el Flujo
ANCHO_SOMBRA_MIN = 300  # una corrida mas larga que esto es el pie de una sombra
SOMBRA_PX = 10  # tarjetas.sombra_px: la sombra corre al borde y al pie
X_BORDE_IZQ = 571  # dentro del borde izquierdo de 4 px de las tarjetas de la derecha
HALO_DESDE, HALO_HASTA = 2, 4  # anillo alrededor del trazo, medido desde su borde


def rgb(hexadecimal):
    h = hexadecimal.lstrip("#")
    return tuple(int(h[i : i + 2], 16) for i in (0, 2, 4))


def mascara(im, color, tol):
    """Pixeles a menos de `tol` de luminancia del color."""
    fondo = Image.new("RGB", im.size, color)
    return ImageChops.difference(im, fondo).convert("L").point(lambda v: 255 if v <= tol else 0, mode="L")


def cuenta(im, color, tol):
    return mascara(im, color, tol).histogram()[255]


def caja(im, color, tol):
    """Bounding box de los pixeles del color, o None si no hay ninguno."""
    return mascara(im, color, tol).getbbox()


def union(im, colores):
    """La mascara de cualquiera de los colores (color, tol)."""
    suma = None
    for color, tol in colores:
        m = mascara(im, color, tol)
        suma = m if suma is None else ImageChops.lighter(suma, m)
    return suma


def tramos(ys, hueco=2):
    """Rangos [y0, y1) de filas seguidas (tolera hasta `hueco` filas vacias)."""
    rangos = []
    for y in sorted(ys):
        if rangos and y - rangos[-1][1] <= hueco:
            rangos[-1][1] = y + 1
        else:
            rangos.append([y, y + 1])
    return rangos


def corrida_max(mascara_im, w, y):
    """Corrida horizontal mas larga de la fila y."""
    mejor = run = 0
    fila = mascara_im.tobytes()[y * w : (y + 1) * w]
    for v in fila:
        run = run + 1 if v else 0
        if run > mejor:
            mejor = run
    return mejor


def sombras(im, banda):
    """Tramos [y0, y1) de las filas con una corrida `fondo_oscuro` de mas de 300 px."""
    x0, y0, x1, y1 = banda
    m = mascara(im.crop(banda), rgb(FONDO_OSCURO), TOL_OSCURO)
    w, h = m.size
    return tramos([y0 + y for y in range(h) if corrida_max(m, w, y) > ANCHO_SOMBRA_MIN])


def tarjetas_de(im, banda, x_borde):
    """Tramos [y0, y1) en que el borde izquierdo de una tarjeta (columna x_borde) es oscuro."""
    _, y0, _, y1 = banda
    m = mascara(im.crop((x_borde, y0, x_borde + 1, y1)), rgb(FONDO_OSCURO), TOL_OSCURO)
    crudo = m.tobytes()
    return tramos([y0 + y for y in range(y1 - y0) if crudo[y]])


def hay_corrida_larga(im, banda, desde, hasta):
    """True si alguna fila de [desde, hasta) tiene una corrida `fondo_oscuro` de mas de 300 px."""
    x0, _, x1, _ = banda
    m = mascara(im.crop((x0, desde, x1, hasta)), rgb(FONDO_OSCURO), TOL_OSCURO)
    w, h = m.size
    return any(corrida_max(m, w, y) > ANCHO_SOMBRA_MIN for y in range(h))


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


_CACHE = {}


def still(nombre, frame, composicion=COMPOSICION, props=PROPS):
    if nombre in _CACHE:
        return _CACHE[nombre]
    destino = SALIDA / nombre
    if destino.exists():
        destino.unlink()
    r = remotion("still", composicion, "out/" + nombre, "--frame=%d" % frame, "--props=" + props)
    if r.returncode != 0:
        raise AssertionError(
            "remotion fallo (%s):\n%s\n%s" % (r.returncode, (r.stdout or "")[-3000:], (r.stderr or "")[-3000:])
        )
    _CACHE[nombre] = Image.open(destino).convert("RGB")
    return _CACHE[nombre]


def halo_de_la_x(im):
    """(halo total, pixeles oscuros, pixeles blancos) en el halo de la X.

    El halo es el anillo de `HALO_DESDE` a `HALO_HASTA` px alrededor del trazo negativo
    (arranca a 2 px para no medir el borde suavizado del propio trazo). Si la Marca dibuja
    el contorno `fondo_oscuro`, el anillo entero es oscuro y no queda blanco del texto
    pegado al trazo.
    """
    recorte = im.crop(ZONA_X)
    neg = mascara(recorte, rgb(NEGATIVO), TOL_NEGATIVO)
    halo = ImageChops.subtract(
        neg.filter(ImageFilter.MaxFilter(2 * HALO_HASTA + 1)), neg.filter(ImageFilter.MaxFilter(2 * HALO_DESDE - 1))
    )
    total = halo.histogram()[255]
    oscuro = ImageChops.multiply(halo, mascara(recorte, rgb(FONDO_OSCURO), TOL_OSCURO)).histogram()[255]
    blanco = ImageChops.multiply(halo, mascara(recorte, rgb("#FFFFFF"), 20)).histogram()[255]
    return total, oscuro, blanco


class TestComparacionTarjetas(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        SALIDA.mkdir(exist_ok=True)

    def test_1_la_columna_derecha_en_tarjetas_con_sombra(self):
        im = still("comparacion-tarj-150.png", CUADRO_FINAL)

        # El destacado ("Director Tecnico IA") es la unica tarjeta de acento.
        bb = caja(im.crop(COLUMNA_DER), rgb(ACENTO_PRINCIPAL), TOL_ACENTO)
        self.assertIsNotNone(bb, "no hay tarjeta de acento en la columna derecha")
        self.assertGreater(bb[2] - bb[0], ANCHO_SOMBRA_MIN, "el acento no es una tarjeta: %s" % (bb,))

        # Una tarjeta por paso: cuatro en AHORA (el borde izquierdo de cada una).
        tarjetas = tarjetas_de(im, COLUMNA_DER, X_BORDE_IZQ)
        self.assertEqual(len(tarjetas), 4, "no hay cuatro tarjetas con borde en la columna derecha: %s" % tarjetas)

        for i, (a, b) in enumerate(tarjetas):
            cuerpo = caja(im.crop((COLUMNA_DER[0], a, COLUMNA_DER[2], b)), rgb(FONDO_OSCURO), TOL_OSCURO)
            self.assertIsNotNone(cuerpo, "la tarjeta %d no tiene borde fondo_oscuro" % (i + 1))
            self.assertAlmostEqual(
                cuerpo[2] - cuerpo[0],
                ANCHO_TARJETA + SOMBRA_PX,
                delta=10,
                msg="la tarjeta %d no mide %d px con su sombra a la derecha: %s" % (i + 1, ANCHO_TARJETA + SOMBRA_PX, cuerpo),
            )
            self.assertTrue(
                hay_corrida_larga(im, COLUMNA_DER, b, b + SOMBRA_PX + 3),
                "la tarjeta %d no tiene la sombra debajo (filas %d-%d)" % (i + 1, b, b + SOMBRA_PX + 3),
            )

    def test_2_la_columna_izquierda_apagada(self):
        im = still("comparacion-tarj-150.png", CUADRO_FINAL)

        self.assertGreater(
            cuenta(im.crop(COLUMNA_IZQ), rgb(APAGADO_FONDO), TOL_APAGADO), 5000, "las cajas de ANTES no estan en apagado_fondo"
        )
        self.assertGreater(
            cuenta(im.crop(BANDA_TITULO_IZQ), rgb(APAGADO_BORDE), TOL_APAGADO), 1000, "el titulo de ANTES no es una pildora apagado_borde"
        )

        # Lo descartado no lleva sombra ni borde: no hay fondo_oscuro en la columna.
        self.assertEqual(cuenta(im.crop(COLUMNA_IZQ), rgb(FONDO_OSCURO), TOL_OSCURO), 0, "hay fondo_oscuro (sombra o borde) en la columna apagada")
        self.assertEqual(sombras(im, COLUMNA_IZQ), [], "la columna apagada tiene el pie de una sombra")

    def test_3_la_pildora_del_titulo_de_ahora(self):
        im = still("comparacion-tarj-150.png", CUADRO_FINAL)
        arriba = im.crop(BANDA_TITULO_DER)

        bb = caja(arriba, rgb(FONDO_OSCURO), TOL_OSCURO)
        self.assertIsNotNone(bb, "no hay pildora fondo_oscuro en el titulo AHORA")
        pildora = arriba.crop(bb)
        self.assertGreater(cuenta(pildora, rgb(FONDO_OSCURO), TOL_OSCURO), 2000, "la pildora no es fondo_oscuro")
        claros = pildora.convert("L").point(lambda v: 255 if v > 200 else 0, mode="L").histogram()[255]
        self.assertGreater(claros, 200, "la pildora de AHORA no tiene letra clara: %d px" % claros)

    def test_4_sin_separador_y_dentro_de_la_zona_segura(self):
        im = still("comparacion-tarj-150.png", CUADRO_FINAL)

        self.assertEqual(cuenta(im.crop(ZONA_LINEA), rgb(LINEA), TOL_LINEA), 0, "en tarjetas se dibuja el separador del medio")

        todo = union(
            im,
            [
                (rgb(APAGADO_FONDO), TOL_APAGADO),
                (rgb(APAGADO_BORDE), TOL_APAGADO),
                (rgb(ACENTO_PRINCIPAL), TOL_ACENTO),
                (rgb(FONDO_OSCURO), TOL_OSCURO),
            ],
        ).getbbox()
        self.assertIsNotNone(todo, "no hay nada dibujado")
        self.assertGreaterEqual(todo[0], 65, "algo se sale por la izquierda: %s" % (todo,))
        # La sombra de la tarjeta destacada corre `sombra_px` al borde y al pie de la caja.
        self.assertLessEqual(todo[2], 1015 + SOMBRA_PX, "algo se sale por la derecha: %s" % (todo,))
        self.assertLessEqual(todo[3], 1250 + SOMBRA_PX, "algo se sale por abajo: %s" % (todo,))

    def test_4b_la_equis_lleva_borde_oscuro_solo_en_tarjetas(self):
        con = still("comparacion-marca-tarjetas.png", CUADRO_X, COMPOSICION_MARCA, PROPS_MARCA)
        sin = still("comparacion-marca-texto.png", CUADRO_X, COMPOSICION_MARCA, PROPS_MARCA_TEXTO)

        halo, oscuro, blanco = halo_de_la_x(con)
        self.assertGreater(halo, 1000, "no se midio el halo de la X: %d px" % halo)
        self.assertGreater(
            oscuro / halo, 0.97, "el trazo negativo en tarjetas no tiene el contorno fondo_oscuro: %d/%d" % (oscuro, halo)
        )
        self.assertLess(blanco, 50, "queda letra blanca pegada al trazo en tarjetas: %d px" % blanco)

        halo_t, _, blanco_t = halo_de_la_x(sin)
        self.assertGreater(blanco_t, 100, "en texto la X ya no cruza el texto blanco: %d px" % blanco_t)
        self.assertGreater(blanco_t, blanco + 100, "en texto tendria que haber mas blanco pegado al trazo: %d vs %d" % (blanco_t, blanco))


if __name__ == "__main__":
    unittest.main(verbosity=2)
