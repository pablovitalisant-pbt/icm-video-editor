"""Tests de S-041: FraseClave en tarjetas y por golpes (B11 ronda 1).

Lógica pura: `src/logica/golpes.ts` no es un módulo de React; se corre con `node` (type
stripping de Node 22) a través de `tests/golpes_check.mjs`, que imprime un JSON con los
casos; las aserciones viven acá.
Visuales: `npx remotion still` + Pillow, contra el render real de DemoFrase.
Los renders usan el estilo FIJO "tarjetas" (S-044), nunca el estilo real.

Con "texto" (los props de hoy) FraseClave queda igual: eso lo cubren test_frase_clave.py
(estilo fijo "texto") y test_6 de acá.
"""

import json
import subprocess
import unittest
from pathlib import Path

from PIL import Image, ImageChops, ImageFilter

from estilo_fijo import props_fijos

RAIZ = Path(__file__).resolve().parents[1]
CHECK = RAIZ / "tests" / "golpes_check.mjs"
SALIDA = RAIZ / "out"
PUBLIC_DIR = "../../estilos/servicios-digitales-pbt/marca"

# S-044: estilo fijo de prueba, no el real.
PROPS = props_fijos("demo-frase-tarjetas.json", "tarjetas")
PROPS_TEXTO = props_fijos("demo-frase-tarjetas.json", "texto")

# Del style-system.json de servicios-digitales-pbt (A07/A-016).
FONDO_OSCURO = "#111111"
FONDO_CLARO = "#F9F9F9"
ACENTO_PRINCIPAL = "#F26522"
TEXTO_SOBRE_OSCURO = "#FFFFFF"

# banda_y = [880, 1250] (estilo fijo "tarjetas"); se mide un poco más abajo por la sombra.
BANDA = (880, 1300)
ZONA_X = (65, 1015)

# Cuadros de la demo (30 fps), con los tiempos reales del piloto:
# 30 = 1,0 s (antes de la primera palabra fuerte -> solo la píldora)
# 99 = 3,3 s (golpe 1 completo: "NO ELIMINA" / "LA NECESIDAD")
# 126 = 4,2 s (golpe 2: "DE DIRECCIÓN")
CUADRO_PILDORA = 30
CUADRO_GOLPE_1 = 99
CUADRO_GOLPE_2 = 126

FRASE = "NO ELIMINA LA NECESIDAD DE DIRECCIÓN"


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


def props_con_linea_px(nombre, px):
    """La demo de tarjetas con `linea_fuerte_px` pisado (para el bloque que no entra)."""
    props = json.loads((RAIZ / PROPS).read_text(encoding="utf-8"))
    props["estilo"]["formatos"]["reel"]["frase_clave"]["linea_fuerte_px"] = px
    SALIDA.mkdir(exist_ok=True)
    destino = SALIDA / (nombre + ".json")
    destino.write_text(json.dumps(props, ensure_ascii=False, indent=1), encoding="utf-8")
    return "out/" + destino.name


def still(nombre, frame, props=PROPS):
    destino = SALIDA / nombre
    if destino.exists():
        destino.unlink()
    remotion_ok("still", "DemoFrase", "out/" + nombre, "--frame=%d" % frame, "--props=" + props)
    return Image.open(destino).convert("RGB")


def mascara(im, color, tol, solida=False):
    """Píxeles a menos de `tol` de `color` por canal.

    `solida` erosiona 2 px: deja solo manchas que aguantan (el relleno de una tarjeta) y
    descarta el anillo de antialias de la letra blanca, que si no se cuela como fondo_claro.
    """
    fondo = Image.new("RGB", im.size, color)
    m = ImageChops.difference(im, fondo).convert("L").point(lambda v: 255 if v <= tol else 0, mode="L")
    return m.filter(ImageFilter.MinFilter(5)) if solida else m


def cuenta(im, color, tol, solida=False):
    return mascara(im, color, tol, solida).histogram()[255]


def caja(im, color, tol, solida=False):
    return mascara(im, color, tol, solida).getbbox()


def caja_varios(im, colores, tol, solida=False):
    """Bounding box de los píxeles parecidos a cualquiera de `colores`."""
    acumulada = None
    for c in colores:
        m = mascara(im, c, tol, solida)
        acumulada = m if acumulada is None else ImageChops.lighter(acumulada, m)
    return acumulada.getbbox()


def banda(im):
    return im.crop((0, BANDA[0], im.width, BANDA[1]))


class TestGolpesLogica(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        SALIDA.mkdir(exist_ok=True)
        r = subproceso("node", str(CHECK))
        if r.returncode != 0:
            raise AssertionError("golpes_check.mjs falló:\n%s\n%s" % ((r.stdout or "")[-3000:], (r.stderr or "")[-3000:]))
        cls.d = json.loads(r.stdout)

    def test_1_la_frase_del_gancho_da_dos_golpes(self):
        # Tokens del estilo fijo: ancho_max 950, relleno horizontal 32+32, borde 4 -> disponible 878.
        # medir = 60 x letras, así que "NO ELIMINA" (10) = 600, "LA NECESIDAD" (12) = 720 y
        # "DE DIRECCIÓN" (12) = 720: las tres entran con max_palabras_por_linea = 2.
        # 3 líneas -> golpes de max_lineas_fuertes = 2 -> [[NO ELIMINA, LA NECESIDAD], [DE DIRECCIÓN]].
        golpes = self.d["gancho"]
        self.assertEqual(len(golpes), 2, "el gancho no dio 2 golpes: %s" % golpes)
        self.assertEqual(
            [l["texto"] for l in golpes[0]["lineas"]],
            [["NO", "ELIMINA"], ["LA", "NECESIDAD"]],
            "el golpe 1 no es 'NO ELIMINA' / 'LA NECESIDAD'",
        )
        self.assertEqual([l["texto"] for l in golpes[1]["lineas"]], [["DE", "DIRECCIÓN"]])
        # El índice de línea es global y los giros alternan en toda la frase.
        self.assertEqual([l["i"] for g in golpes for l in g["lineas"]], [0, 1, 2])
        # Cada línea de estas entra entera: no se achica ninguna.
        self.assertEqual([l["tamano_px"] for g in golpes for l in g["lineas"]], [108, 108, 108])

    def test_2_el_golpe_se_ve_desde_su_primera_palabra_hasta_la_del_siguiente(self):
        g = self.d["gancho"]
        self.assertEqual(g[0]["inicio_s"], 1.939, "el golpe 1 no arranca en la primera palabra")
        self.assertEqual(g[0]["salida_s"], 3.6, "el golpe 1 no cede en la primera palabra del golpe 2")
        self.assertEqual(g[1]["inicio_s"], 3.6)
        self.assertEqual(g[1]["salida_s"], 4.641, "el ultimo golpe no sale con la frase")

    def test_3_el_acento_es_la_ultima_linea_del_golpe_si_ninguna_lo_pide(self):
        golpes = self.d["gancho"]
        self.assertEqual(golpes[0]["acento"], 1, "sin acento, el golpe 1 deberia acentuar su ultima linea")
        self.assertEqual(golpes[1]["acento"], 0)

    def test_4_una_palabra_con_acento_manda_en_su_golpe(self):
        golpes = self.d["acento_no"]
        self.assertEqual(golpes[0]["acento"], 0, "el acento de 'NO' no paso a la primera linea")
        self.assertEqual(golpes[1]["acento"], 0)

    def test_5_una_palabra_que_no_cabe_va_sola_y_achica(self):
        golpes = self.d["larga"]
        self.assertEqual(len(golpes), 1)
        self.assertEqual(len(golpes[0]["lineas"]), 1, "la palabra larga no quedo sola")
        self.assertEqual(golpes[0]["lineas"][0]["texto"], ["A" * 30])
        # disponible = 950 - 64 - 8 = 878; natural = 60 x 30 = 1800.
        # caber(1800, 878, 108) = max(0,7 x 108, 108 x 878 / 1800) = 75,6.
        self.assertAlmostEqual(golpes[0]["lineas"][0]["tamano_px"], 75.6, places=3, msg="no achico con el piso del 70 %")

    def test_6_max_palabras_por_linea_1_da_una_palabra_por_linea(self):
        golpes = self.d["una_por_linea"]
        self.assertEqual(len(golpes), 3, "con 1 palabra por linea el gancho deberia dar 3 golpes")
        for g in golpes:
            for l in g["lineas"]:
                self.assertEqual(len(l["texto"]), 1, "hay una linea con mas de una palabra: %s" % l["texto"])
        self.assertEqual([l["texto"][0] for g in golpes for l in g["lineas"]],
                         ["NO", "ELIMINA", "LA", "NECESIDAD", "DE", "DIRECCIÓN"])


class TestFraseTarjetasVisual(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        SALIDA.mkdir(exist_ok=True)

    def test_7_antes_de_la_primera_fuerte_solo_esta_la_pildora(self):
        im = still("frase-tarj-30.png", CUADRO_PILDORA)
        b = banda(im)
        self.assertEqual(cuenta(b, rgb(FONDO_CLARO), 4, solida=True), 0, "hay una tarjeta clara antes de la primera palabra fuerte")
        self.assertEqual(cuenta(b, rgb(ACENTO_PRINCIPAL), 12), 0, "hay una tarjeta de acento antes de tiempo")
        self.assertGreater(cuenta(b, rgb(TEXTO_SOBRE_OSCURO), 40), 0, "no se ve la letra de la píldora")

    def test_8_golpe_1_completo_con_tarjetas_dentro_de_la_banda(self):
        im = still("frase-tarj-99.png", CUADRO_GOLPE_1)
        b = banda(im)

        self.assertGreater(cuenta(b, rgb(FONDO_CLARO), 4, solida=True), 0, "no hay tarjeta fondo_claro (la linea sin idea)")
        self.assertGreater(cuenta(b, rgb(ACENTO_PRINCIPAL), 12), 0, "no hay tarjeta de acento")

        # Todo lo dibujado, dentro de la zona segura en x.
        caja_todo = caja_varios(b, [rgb(FONDO_CLARO), rgb(ACENTO_PRINCIPAL)], 12, solida=True)
        self.assertIsNotNone(caja_todo, "no hay tarjetas en la banda")
        self.assertGreaterEqual(caja_todo[0], ZONA_X[0], "las tarjetas se salen por la izquierda: %s" % (caja_todo,))
        self.assertLessEqual(caja_todo[2], ZONA_X[1], "las tarjetas se salen por la derecha: %s" % (caja_todo,))

        # Ningún píxel de acento fuera de la tarjeta de acento (una sola mancha sólida).
        caja_acento = caja(b, rgb(ACENTO_PRINCIPAL), 12)
        acento, _ = cuenta(b, rgb(ACENTO_PRINCIPAL), 12), None
        area = (caja_acento[2] - caja_acento[0]) * (caja_acento[3] - caja_acento[1])
        self.assertGreaterEqual(acento / area, 0.5, "el acento no es una tarjeta sólida: %d/%d" % (acento, area))

        # El borde de abajo de lo dibujado: la tarjeta termina en banda_y[1] = 1250
        # (más su sombra y el giro leve). Se mide salvo el fondo (que también es fondo_oscuro).
        abajo = caja_todo[3] + BANDA[0]
        self.assertGreaterEqual(abajo, 1235, "el bloque no baja hasta la banda: %d" % abajo)
        self.assertLessEqual(abajo, 1262, "el bloque se sale de la banda: %d" % abajo)

    def test_9_golpe_2_borra_las_tarjetas_del_golpe_1_y_deja_la_pildora(self):
        im1 = still("frase-tarj-99b.png", CUADRO_GOLPE_1)
        im2 = still("frase-tarj-126.png", CUADRO_GOLPE_2)

        # Dónde estaba la tarjeta clara del golpe 1 (arriba de la pila): ahí no queda nada claro.
        franja = caja(banda(im1), rgb(FONDO_CLARO), 4, solida=True)
        self.assertIsNotNone(franja, "el golpe 1 no tiene tarjeta clara")
        restante = cuenta(banda(im2).crop(franja), rgb(FONDO_CLARO), 4, solida=True)
        self.assertEqual(restante, 0, "las tarjetas del golpe 1 siguen en pantalla: %d px" % restante)

        b2 = banda(im2)
        self.assertGreater(cuenta(b2, rgb(ACENTO_PRINCIPAL), 12), 0, "el golpe 2 no muestra su tarjeta de acento")
        # La píldora sigue: su letra blanca queda arriba de las tarjetas.
        arriba = im2.crop((0, BANDA[0], im2.width, 1050))
        self.assertGreater(cuenta(arriba, rgb(TEXTO_SOBRE_OSCURO), 40), 0, "la píldora no sigue arriba de las tarjetas")

    def test_10_un_bloque_que_no_entra_en_la_banda_falla_nombrando_la_frase(self):
        props = props_con_linea_px("props-frase-tarj-fuera", 400)
        r = remotion("still", "DemoFrase", "out/frase-tarj-fuera.png",
                     "--frame=%d" % CUADRO_GOLPE_1, "--props=" + props)
        self.assertNotEqual(r.returncode, 0, "un bloque que no entra en la banda no deberia renderizar")
        salida = (r.stdout or "") + (r.stderr or "")
        self.assertIn(FRASE, salida, "el error no nombra la frase: " + salida[-2000:])

    def test_11_con_texto_la_frase_no_cambia(self):
        # Los props de hoy con el estilo fijo "texto": la rama de siempre (sin tarjetas).
        im = still("frase-tarj-texto.png", CUADRO_GOLPE_1, props=PROPS_TEXTO)
        b = banda(im)
        self.assertGreater(cuenta(b, rgb(ACENTO_PRINCIPAL), 12), 0, "el tratamiento 'texto' perdio su acento")
        self.assertEqual(cuenta(b, rgb(FONDO_CLARO), 4, solida=True), 0, "el tratamiento 'texto' pinto tarjetas claras")


if __name__ == "__main__":
    unittest.main(verbosity=2)
