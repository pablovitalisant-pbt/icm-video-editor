"""Tests de S-042: la Lista en tarjetas (B11 ronda 1).

Visual: `npx remotion still` sobre `DemoFuncionales` + Pillow. El estilo es el FIJO
"tarjetas" (`tests/estilos/tarjetas.json`, S-044), nunca el real.

Los ítems y la geometría (4 PASOS a 0,5 / 1,5 / 2,5 / 3,5 s, x0 65, y0 300, 76 px)
salen de `props/demo-funcionales-tarjetas.json`, que `DemoFuncionales` lee (S-042):
sin ellos la composición dibuja la lista de S-016, que es la que mide `test_funcionales`.

Tokens del estilo fijo: tarjeta de 950 - escalon 60 = 890 px, así que las de índice par
van de x 65 a 955 y las impar de 125 a 1015 (la 4.ª toca la zona segura por la derecha).
El borde es fondo_oscuro, igual que el fondo de la demo: lo que se ve es el relleno
(claro, o el naranja del acento). Los giros de `giros_deg` (±1,5-2°) cruzan las esquinas
de tarjetas vecinas, así que no se pueden separar por color; se separan por las filas sin
relleno que deja `separacion_px`, y en la fila del medio de cada una (donde el giro no
corre el borde en x) se mide su borde izquierdo y su círculo.
"""

import json
import subprocess
import unittest
from pathlib import Path

from PIL import Image, ImageChops

from estilo_fijo import props_fijos


def _sin_asteriscos(props):
    for item in props["items"]:
        item["texto"] = item["texto"].replace("*", "")


RAIZ = Path(__file__).resolve().parents[1]
SALIDA = RAIZ / "out"
PUBLIC_DIR = "../../estilos/servicios-digitales-pbt/marca"

# S-044: estilo fijo de prueba, no el real.
PROPS = props_fijos("demo-funcionales-tarjetas.json", "tarjetas")
PROPS_SIN_ASTERISCOS = props_fijos("demo-funcionales-tarjetas.json", "tarjetas", cambios=_sin_asteriscos)

# Del style-system.json de servicios-digitales-pbt (A07/A-016).
FONDO_OSCURO = "#111111"
FONDO_CLARO = "#F9F9F9"
ACENTO_PRINCIPAL = "#F26522"

TOL_CLARO = 4  # el blanco del texto de la demo queda fuera
TOL_ACENTO = 12
TOL_OSCURO = 30

CUADRO_DOS = 60  # 2,0 s: puestos el 1.º (0,5 s) y el 2.º (1,5 s)
CUADRO_CUATRO = 120  # 4,0 s: puestos los cuatro (el último a 3,5 s)

ESCALON_PX = 60
TOL_ESCALON = 6
X0, X1 = 65, 1015
Y1 = 1250

# El disco del número: relleno izquierdo de la tarjeta (12) + borde (4) = `izq`, así que
# arranca en izq + 16 y mide `circulo_px` = 92 (termina en izq + 104). La caja lo enmarca
# entero; se pide la mitad de su área porque el número blanco come del negro del disco.
CAJA_DISCO = (14, 102)  # de izq + 14 a izq + 102, con 10 px de margen arriba y abajo
AREA_DISCO = 3300  # el disco tiene ~6.600 px (pi x 46^2)


def rgb(hexadecimal):
    h = hexadecimal.lstrip("#")
    return tuple(int(h[i : i + 2], 16) for i in (0, 2, 4))


def subproceso(*args, **kwargs):
    return subprocess.run(list(args), cwd=str(RAIZ), capture_output=True, text=True,
                          encoding="utf-8", errors="replace", **kwargs)


def remotion(*args, timeout=900):
    return subproceso("cmd", "/c", "npx", "remotion", *args, "--public-dir=" + PUBLIC_DIR, timeout=timeout)


def remotion_ok(*args, timeout=900):
    r = remotion(*args, timeout=timeout)
    if r.returncode != 0:
        raise AssertionError(
            "remotion falló (%s):\n%s\n%s" % (r.returncode, (r.stdout or "")[-3000:], (r.stderr or "")[-3000:])
        )
    return r


def still(nombre, frame, props=PROPS):
    destino = SALIDA / nombre
    if destino.exists():
        destino.unlink()
    remotion_ok("still", "DemoFuncionales", "out/" + nombre, "--frame=%d" % frame, "--props=" + props)
    return Image.open(destino).convert("RGB")


def mascara(im, color, tol):
    """Píxeles a menos de `tol` por canal del color."""
    fondo = Image.new("RGB", im.size, color)
    return ImageChops.difference(im, fondo).convert("L").point(lambda v: 255 if v <= tol else 0, mode="L")


def union(im, colores):
    """La máscara de cualquiera de los colores (color, tol)."""
    suma = None
    for color, tol in colores:
        m = mascara(im, color, tol)
        suma = m if suma is None else ImageChops.lighter(suma, m)
    return suma


def cuenta(im, color, tol):
    return mascara(im, color, tol).histogram()[255]


def tramos(ys, hueco=0):
    """Agrupa filas vecinas; `hueco` es la cantidad de filas vacías que las une."""
    grupos = []
    for y in sorted(ys):
        if grupos and y - grupos[-1][1] <= hueco + 1:
            grupos[-1][1] = y
        else:
            grupos.append([y, y])
    return grupos


def bandas(im, color, tol):
    """Tramos de y con el color."""
    m = mascara(im, color, tol)
    return tramos([y for y in range(im.height) if m.crop((0, y, im.width, y + 1)).histogram()[255]])


def banda(im, caja):
    """El relleno de la tarjeta: del borde izquierdo medido al derecho, de arriba a abajo."""
    return im.crop((caja[2], caja[0], caja[3], caja[1]))


def tarjetas(im, colores):
    """(y0, y1, x_izq, x_der) de cada tarjeta visible, de arriba abajo.

    Dos tarjetas se tocan por las esquinas giradas, así que el corte es la primera fila
    sin relleno entre una y otra (el hueco de `separacion_px` menos lo que la cruza el giro).
    """
    filas = {y for color, tol in colores for a, b in bandas(im, color, tol) for y in range(a, b + 1)}
    cajas = []
    for a, b in tramos(filas):
        y = (a + b) // 2
        izq, der = union(im, colores).crop((0, y, im.width, y + 1)).getbbox()[::2]
        cajas.append((a, b, izq, der))
    return cajas


TARJETA_CLARA = ((rgb(FONDO_CLARO), TOL_CLARO),)
TARJETA_ACENTO = ((rgb(ACENTO_PRINCIPAL), TOL_ACENTO),)
TARJETAS = TARJETA_CLARA + TARJETA_ACENTO


class TestListaTarjetas(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        SALIDA.mkdir(exist_ok=True)

    def test_1_el_acento_sigue_a_la_voz(self):
        im = still("lista-tarj-dos.png", CUADRO_DOS)

        cajas = tarjetas(im, TARJETAS)
        self.assertEqual(len(cajas), 2, "no hay dos tarjetas a los 2 s: %s" % cajas)
        self.assertGreater(cuenta(banda(im, cajas[0]), rgb(FONDO_CLARO), TOL_CLARO), 0, "la 1.ª no es fondo_claro")
        self.assertEqual(cuenta(banda(im, cajas[0]), rgb(ACENTO_PRINCIPAL), TOL_ACENTO), 0, "la 1.ª está en acento")
        self.assertGreater(cuenta(banda(im, cajas[1]), rgb(ACENTO_PRINCIPAL), TOL_ACENTO), 0, "la 2.ª no está en acento")

        # Debajo de la tarjeta que se está diciendo no hay nada: los ítems 3 y 4 no entraron.
        abajo = (0, cajas[1][1] + 1, im.width, Y1)
        self.assertEqual(cuenta(im.crop(abajo), rgb(FONDO_CLARO), TOL_CLARO), 0, "ya se ve la 3.ª tarjeta")
        self.assertEqual(cuenta(im.crop(abajo), rgb(ACENTO_PRINCIPAL), TOL_ACENTO), 0, "hay otra tarjeta de acento")

    def test_2_los_cuatro_en_escalera_y_dentro_de_la_zona_segura(self):
        im = still("lista-tarj-cuatro.png", CUADRO_CUATRO)

        cajas = tarjetas(im, TARJETAS)
        self.assertEqual(len(cajas), 4, "no hay cuatro tarjetas a los 4 s: %s" % cajas)
        for caja in cajas[:3]:
            self.assertGreater(cuenta(banda(im, caja), rgb(FONDO_CLARO), TOL_CLARO), 0, "una de las 3 primeras no es clara")
        self.assertGreater(cuenta(banda(im, cajas[3]), rgb(ACENTO_PRINCIPAL), TOL_ACENTO), 0, "la 4.ª no está en acento")

        # Las impares van `escalon_px` a la derecha; nada se sale de la zona segura.
        for i, caja in enumerate(cajas):
            self.assertGreaterEqual(caja[2], X0, "la tarjeta %d se sale por la izquierda: %s" % (i + 1, caja))
            self.assertLessEqual(caja[3], X1, "la tarjeta %d se sale por la derecha: %s" % (i + 1, caja))
        izquierdas = [caja[2] for caja in cajas]
        self.assertAlmostEqual(izquierdas[1] - izquierdas[0], ESCALON_PX, delta=TOL_ESCALON,
                               msg="la 2.ª tarjeta no está escalonada: %s" % izquierdas)
        self.assertAlmostEqual(izquierdas[3] - izquierdas[2], ESCALON_PX, delta=TOL_ESCALON,
                               msg="la 4.ª tarjeta no está escalonada: %s" % izquierdas)
        self.assertLess(abs(izquierdas[2] - izquierdas[0]), TOL_ESCALON, "la 3.ª no vuelve al borde de la 1.ª")

    def test_3_el_circulo_va_en_fondo_oscuro_y_los_asteriscos_no_se_dibujan(self):
        im = still("lista-tarj-circulos.png", CUADRO_CUATRO)

        cajas = tarjetas(im, TARJETAS)
        self.assertEqual(len(cajas), 4, "no hay cuatro tarjetas: %s" % cajas)
        for i, (a, b, izq, _) in enumerate(cajas):
            caja = (izq + CAJA_DISCO[0], a + 10, izq + CAJA_DISCO[1], b - 10)
            oscuro = cuenta(im.crop(caja), rgb(FONDO_OSCURO), TOL_OSCURO)
            self.assertGreater(
                oscuro, AREA_DISCO,
                "la tarjeta %d no tiene el círculo en fondo_oscuro (%d px en %s)" % (i + 1, oscuro, caja),
            )

        # Los asteriscos marcan la palabra clave en el tratamiento "texto"; en tarjetas son
        # texto normal, así que el MISMO demo sin asteriscos en el JSON se dibuja igual.
        sin = still("lista-tarj-sin-asteriscos.png", CUADRO_CUATRO, props=PROPS_SIN_ASTERISCOS)
        self.assertIsNone(ImageChops.difference(im, sin).getbbox(), "los asteriscos se dibujan")

    def test_4_un_icono_que_no_existe_hace_fallar_el_render(self):
        props = json.loads((RAIZ / PROPS).read_text(encoding="utf-8"))
        props["items"][0]["icono"] = "no-existe"
        roto = SALIDA / "props-lista-icono-malo.json"
        roto.write_text(json.dumps(props, ensure_ascii=False, indent=1), encoding="utf-8")

        r = remotion("still", "DemoFuncionales", "out/lista-icono-malo.png",
                     "--frame=%d" % CUADRO_CUATRO, "--props=out/" + roto.name)
        salida = (r.stdout or "") + (r.stderr or "")
        self.assertNotEqual(r.returncode, 0, "un icono que no existe no debería renderizar:\n%s" % salida[-2000:])
        self.assertIn("no-existe", salida, "el error no nombra el icono que falta:\n%s" % salida[-2000:])


if __name__ == "__main__":
    unittest.main(verbosity=2)
