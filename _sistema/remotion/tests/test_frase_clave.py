"""Tests de S-011: componente FraseClave (A08).

No hay medio de entrada: el render es determinista y sale de los tokens del
estilo y de los tiempos por palabra de los props.
Cada test llama a la CLI de Remotion de verdad, desde `_sistema/remotion`.
"""

import json
import subprocess
import unittest
from pathlib import Path

from PIL import Image, ImageChops

from estilo_fijo import props_fijos

RAIZ = Path(__file__).resolve().parents[1]
PROPS_REL = props_fijos("demo-frase.json", "texto")  # S-044: estilo fijo, no el real
PROPS = RAIZ / PROPS_REL
SALIDA = RAIZ / "out"
PUBLIC_DIR = "../../estilos/servicios-digitales-pbt/marca"

# Del style-system.json de servicios-digitales-pbt (A07/A-016).
FONDO_OSCURO = "#111111"
ACENTO_PRINCIPAL = "#F26522"
TEXTO_SOBRE_OSCURO = "#FFFFFF"
BANDA_Y = (1000, 1240)  # frase_clave.banda_y
ZONA_X = (65, 1015)  # zona_segura x0/x1 = ancho_max del bloque

# Cuadros de la demo (30 fps): 0 nada, 20 solo la chica, 27 solo "DEBERÍAS",
# 45 todo, 80 después de la salida (salida_s = 2.5 -> cuadro 75).
CUADRO_NADA = 0
CUADRO_CHICA = 20
CUADRO_UNA_FUERTE = 27
CUADRO_TODO = 45
CUADRO_SALIDA = 80


def rgb(hexadecimal):
    h = hexadecimal.lstrip("#")
    return tuple(int(h[i : i + 2], 16) for i in (0, 2, 4))


def remotion(*args, timeout=900):
    """Corre `npx remotion ...` con cwd = _sistema/remotion. Devuelve el resultado crudo."""
    return subprocess.run(
        ["cmd", "/c", "npx", "remotion", *args, "--public-dir=" + PUBLIC_DIR],
        cwd=str(RAIZ),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=timeout,
    )


def remotion_ok(*args, timeout=900):
    r = remotion(*args, timeout=timeout)
    if r.returncode != 0:
        raise AssertionError(
            "remotion falló (%s):\n%s\n%s"
            % (r.returncode, (r.stdout or "")[-3000:], (r.stderr or "")[-3000:])
        )
    return r


def props_con(nombre, cambios):
    """La frase con estilo fijo, con algunos campos pisados; ruta relativa a RAIZ."""
    props = json.loads(PROPS.read_text(encoding="utf-8"))
    props.update(cambios)
    SALIDA.mkdir(exist_ok=True)
    destino = SALIDA / (nombre + ".json")
    destino.write_text(json.dumps(props, ensure_ascii=False, indent=1), encoding="utf-8")
    return destino.relative_to(RAIZ).as_posix()


def still(nombre, frame, props=PROPS_REL):
    destino = SALIDA / nombre
    if destino.exists():
        destino.unlink()
    remotion_ok(
        "still", "DemoFrase", "out/" + nombre, "--frame=%d" % frame, "--props=" + props
    )
    return Image.open(destino).convert("RGB")


def mascara(im, color, tol, cerca):
    """Píxeles a menos de `tol` de luminancia de `color` (cerca) o a más (cerca=False)."""
    fondo = Image.new("RGB", im.size, color)
    diferencia = ImageChops.difference(im, fondo).convert("L")
    return diferencia.point(lambda v: 255 if (v <= tol) == cerca else 0, mode="L")


def caja(im, color, tol, cerca=True):
    """Bounding box de los píxeles parecidos a `color`, o None si no hay ninguno."""
    return mascara(im, color, tol, cerca).getbbox()


def cuenta(im, color, tol, cerca=True):
    return mascara(im, color, tol, cerca).histogram()[255]


def banda(im):
    return im.crop((0, BANDA_Y[0], im.width, BANDA_Y[1]))


class TestFraseClave(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        SALIDA.mkdir(exist_ok=True)

    def test_1_cuadro_0_banda_vacia(self):
        im = still("frase-0.png", CUADRO_NADA)
        b = banda(im)
        self.assertEqual(
            cuenta(b, rgb(ACENTO_PRINCIPAL), 12), 0, "hay acento_principal antes de la primera palabra"
        )
        self.assertEqual(cuenta(b, rgb(TEXTO_SOBRE_OSCURO), 60), 0, "hay texto blanco antes de la primera palabra")

    def test_2_cuadro_20_solo_la_chica(self):
        im = still("frase-20.png", CUADRO_CHICA)
        b = banda(im)
        self.assertGreater(cuenta(b, rgb(TEXTO_SOBRE_OSCURO), 60), 0, "la linea chica no salio")
        self.assertEqual(cuenta(b, rgb(ACENTO_PRINCIPAL), 12), 0, "salio una linea fuerte antes de tiempo")

    def test_3_cuadro_45_todo_dentro_de_la_zona(self):
        im = still("frase-45.png", CUADRO_TODO)
        self.assertGreater(cuenta(banda(im), rgb(ACENTO_PRINCIPAL), 12), 0, "no hay acento_principal en la banda")

        # "Todo el texto": los píxeles que se separan del fondo (el *blur* de la
        # sombra es negro al 40 % sobre #111111: 7 de luminancia, no llega a 20).
        caja_texto = caja(im, rgb(FONDO_OSCURO), 20, cerca=False)
        self.assertIsNotNone(caja_texto, "no hay texto en el cuadro 45")
        izq, arriba, der, abajo = caja_texto
        self.assertGreaterEqual(izq, ZONA_X[0], "el texto se sale por la izquierda: %s" % (caja_texto,))
        self.assertLessEqual(der, ZONA_X[1] + 1, "el texto se sale por la derecha: %s" % (caja_texto,))
        self.assertGreaterEqual(arriba, BANDA_Y[0], "el texto se sale por arriba: %s" % (caja_texto,))
        self.assertLessEqual(abajo, BANDA_Y[1] + 1, "el texto se sale por abajo: %s" % (caja_texto,))

    def test_4_una_fuerte_no_mueve_a_las_demas(self):
        im27 = still("frase-27.png", CUADRO_UNA_FUERTE)
        im45 = still("frase-45.png", CUADRO_TODO)
        c27 = caja(banda(im27), rgb(ACENTO_PRINCIPAL), 12)
        c45 = caja(banda(im45), rgb(ACENTO_PRINCIPAL), 12)
        self.assertIsNotNone(c27, "no salio la primera palabra fuerte en el cuadro 27")
        self.assertIsNotNone(c45, "no hay linea fuerte en el cuadro 45")

        ancho27, ancho45 = c27[2] - c27[0], c45[2] - c45[0]
        self.assertLess(ancho27, ancho45, "las palabras fuertes no se van sumando: %s vs %s" % (c27, c45))
        self.assertLessEqual(
            abs(c27[0] - c45[0]),
            4,
            "la linea fuerte se corrio al aparecer las demas palabras: %s vs %s" % (c27, c45),
        )

    def test_5_cuadro_80_banda_vacia(self):
        im = still("frase-80.png", CUADRO_SALIDA)
        b = banda(im)
        self.assertEqual(cuenta(b, rgb(ACENTO_PRINCIPAL), 12), 0, "quedo acento_principal despues de la salida")
        self.assertEqual(cuenta(b, rgb(TEXTO_SOBRE_OSCURO), 60), 0, "quedo texto despues de la salida")

    def test_6_fuerte_de_7_palabras_falla_con_mensaje_claro(self):
        siete = [
            {"texto": t, "inicio_s": round(0.8 + i * 0.2, 2)}
            for i, t in enumerate(["UNA", "DOS", "TRES", "CUATRO", "CINCO", "SEIS", "SIETE"])
        ]
        props = props_con("props-7-fuertes", {"fuerte": siete})
        r = remotion("still", "DemoFrase", "out/frase-7.png", "--frame=%d" % CUADRO_TODO, "--props=" + props)
        self.assertNotEqual(r.returncode, 0, "un render con 7 palabras fuertes no deberia salir bien")
        salida = (r.stdout or "") + (r.stderr or "")
        self.assertIn("max_lineas_fuertes", salida, "el error no explica el limite: " + salida[-2000:])


    def test_7_linea_mas_ancha_que_ancho_max_se_achica(self):
        # Extra (no pedido en el contrato): cubre la rama de ajuste de ancho.
        larga = "El tipo de contenido que deberias publicar hoy".split()
        chica = [{"texto": t, "inicio_s": 0.1} for t in larga]
        props = props_con("props-chica-larga", {"chica": chica})
        im = still("frase-larga.png", CUADRO_CHICA, props)

        caja_texto = caja(im, rgb(FONDO_OSCURO), 20, cerca=False)
        self.assertIsNotNone(caja_texto, "no se renderizo la linea chica larga")
        self.assertGreaterEqual(caja_texto[0], ZONA_X[0], "no se achico: %s" % (caja_texto,))
        self.assertLessEqual(caja_texto[2], ZONA_X[1] + 1, "no se achico: %s" % (caja_texto,))

        base = still("frase-20.png", CUADRO_CHICA)
        alto_larga = caja_texto[3] - caja_texto[1]
        caja_base = caja(banda(base), rgb(FONDO_OSCURO), 20, cerca=False)
        alto_base = caja_base[3] - caja_base[1]
        self.assertLess(alto_larga, alto_base, "la linea larga no quedo mas chica que la del token: %s vs %s" % (alto_larga, alto_base))


if __name__ == "__main__":
    unittest.main(verbosity=2)
