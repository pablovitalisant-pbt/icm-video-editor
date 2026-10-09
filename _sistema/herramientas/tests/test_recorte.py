"""Tests de recorte.py (S-128): la silueta (alfa) y el contorno de la persona, una sola vez
para todo el video, con un modelo de recorte que corre en CPU.

Excepción autorizada a la regla de medios sintéticos: la calidad del recorte solo se puede
probar con una persona. Se usa `_sistema/muestras/persona.mp4` (1080 × 1920, 30 fps, 6 s,
sin audio) con `--hasta 1`, o sea 30 cuadros. Lo demás es sintético (`color=black`).

El cuadro 15 de la muestra es el del segundo 0,5: la persona ocupa la mitad del cuadro, la
esquina de arriba a la izquierda es fondo (librero) y el borde duro deja muy pocos píxeles
intermedios. Las tres corridas de la muestra van a una carpeta temporal con espacio y tilde.

`recorte.main(argv)` devuelve el código de salida (2 en los errores) y `recorte.PESOS` es la
ruta del archivo de pesos, para poder apuntarla a un archivo que no existe.
"""

import contextlib
import io
import json
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

import cv2
import numpy as np

RAIZ = Path(__file__).resolve().parents[1]        # _sistema/herramientas
ICM = RAIZ.parents[1]                             # raíz del ICM
sys.path.insert(0, str(RAIZ))

import recorte  # noqa: E402

HERRAMIENTA = RAIZ / "recorte.py"
PYTHON = Path(sys.executable)
MUESTRA = ICM / "_sistema" / "muestras" / "persona.mp4"

ANCHO, ALTO, CUADROS = 1080, 1920, 30
CLAVES = {"video", "fps", "cuadros", "ancho", "alto", "borde", "ratio", "hasta",
          "segundos", "ms_por_cuadro"}


def ffmpeg(args):
    r = subprocess.run(["ffmpeg", "-y", "-v", "error"] + args, capture_output=True,
                       text=True, encoding="utf-8", errors="replace")
    if r.returncode != 0:
        raise RuntimeError("ffmpeg falló: " + r.stderr)


def ffprobe(ruta):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                        "stream=width,height", "-of", "json", str(ruta)],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    s = json.loads(r.stdout)["streams"][0]
    return s["width"], s["height"]


def en_gris(ruta, cuadro=None):
    """Los píxeles de luma de un video (o los del cuadro `n`, 0 es el primero)."""
    args = ["-v", "error", "-i", str(ruta), "-an"]
    if cuadro is not None:
        args += ["-vf", "select=eq(n\\,%d)" % cuadro, "-frames:v", "1"]
    args += ["-f", "rawvideo", "-pix_fmt", "gray", "-"]
    r = subprocess.run(["ffmpeg"] + args, capture_output=True)
    return np.frombuffer(r.stdout, np.uint8)


def cuadro_en_gris(ruta, n):
    a = en_gris(ruta, n)
    if a.size < ANCHO * ALTO:
        raise RuntimeError("%s no tiene el cuadro %d (%d bytes)" % (ruta.name, n, a.size))
    return a[:ANCHO * ALTO].reshape(ALTO, ANCHO)


def correr(video, salida, *args):
    """Corre la herramienta como proceso aparte: (texto de consola, código)."""
    r = subprocess.run([str(PYTHON), str(HERRAMIENTA), str(video), str(salida)] + list(args),
                       capture_output=True, text=True, encoding="utf-8", errors="replace",
                       timeout=900)
    return (r.stdout + r.stderr).strip(), r.returncode


def carpeta_temporal(nombre="recorte prueba ñ "):
    return Path(tempfile.mkdtemp(prefix=nombre))


class TestContorno(unittest.TestCase):
    """El contorno es una función pura: un disco alfa engordado `borde` px."""

    def test_1_disco_dilatado(self):
        alfa = np.zeros((400, 400), np.float32)
        cv2.circle(alfa, (200, 200), 100, 1.0, -1)
        contorno = recorte.contorno_de(alfa, 12)
        self.assertEqual(contorno.shape, alfa.shape)
        radio = float(np.sqrt(float((contorno > 0.5).sum()) / np.pi))
        self.assertAlmostEqual(radio, 112, delta=2)
        self.assertTrue(bool((contorno >= alfa).all()))
        self.assertTrue(np.array_equal(recorte.contorno_de(alfa, 0), alfa))


class TestMuestra(unittest.TestCase):
    """Una sola corrida de la muestra con `--hasta 1` alimenta los tests 2, 3, 4 y 8."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = carpeta_temporal()
        cls.addClassCleanup(shutil.rmtree, cls.tmp, True)
        cls.salida = cls.tmp / "salida con tilde"
        cls.consola, cls.codigo = correr(MUESTRA, cls.salida, "--hasta", "1")
        cls.json = json.loads((cls.salida / "recorte.json").read_text(encoding="utf-8"))
        cls.alfa15 = cuadro_en_gris(cls.salida / "alfa.mp4", 15)
        cls.contorno15 = cuadro_en_gris(cls.salida / "contorno.mp4", 15)

    def test_2_salida(self):
        self.assertEqual(self.codigo, 0, self.consola)
        self.assertTrue(self.consola.startswith("OK recorte"), self.consola)
        for nombre in ("alfa.mp4", "contorno.mp4"):
            ruta = self.salida / nombre
            self.assertTrue(ruta.exists(), nombre)
            self.assertEqual(ffprobe(ruta), (ANCHO, ALTO))
            self.assertEqual(en_gris(ruta).size // (ANCHO * ALTO), CUADROS, nombre)
        self.assertEqual(set(self.json), CLAVES)
        self.assertEqual(set(self.json["video"]), {"ruta", "tamano", "fecha"})
        self.assertTrue(Path(self.json["video"]["ruta"]).is_absolute())
        # S-133: la fecha va en milisegundos, la misma unidad que la del motor (mtimeMs)
        self.assertLess(abs(self.json["video"]["fecha"] - MUESTRA.stat().st_mtime_ns / 1e6), 1)
        self.assertEqual(self.json["cuadros"], CUADROS)
        self.assertEqual((self.json["ancho"], self.json["alto"]), (ANCHO, ALTO))
        self.assertEqual(self.json["borde"], 12)
        self.assertEqual(self.json["ratio"], 0.25)
        self.assertEqual(self.json["hasta"], 1)
        self.assertEqual(self.json["fps"], 30)
        self.assertGreater(self.json["segundos"], 0.5)

    def test_3_alfa(self):
        self.assertLess(float(self.alfa15[:60, :60].mean()), 20)
        persona = self.alfa15 > 128
        self.assertGreater(float(persona.mean()), 0.10)
        self.assertLess(float(persona.mean()), 0.90)
        intermedios = (self.alfa15 > 30) & (self.alfa15 < 225)
        self.assertLess(float(intermedios.sum()) / float(persona.sum()), 0.03)

    def test_4_contorno(self):
        self.assertTrue(bool((self.contorno15.astype(np.int16)
                              >= self.alfa15.astype(np.int16) - 20).all()))
        self.assertGreater(int((self.contorno15 > 128).sum()),
                           int((self.alfa15 > 128).sum()))

    def test_6_cache(self):
        t0 = time.monotonic()
        consola, codigo = correr(MUESTRA, self.salida, "--hasta", "1")
        self.assertEqual(codigo, 0, consola)
        self.assertIn("OK ya estaba", consola)
        self.assertLess(time.monotonic() - t0, 3)
        consola, codigo = correr(MUESTRA, self.salida, "--hasta", "1", "--borde", "6")
        self.assertEqual(codigo, 0, consola)
        self.assertIn("OK recorte", consola)

    def test_7_sin_pesos(self):
        salida = self.tmp / "sin pesos"
        original = recorte.PESOS
        self.addCleanup(setattr, recorte, "PESOS", original)
        recorte.PESOS = self.tmp / "no-existe-rvm.pth"
        error = io.StringIO()
        with contextlib.redirect_stderr(error), contextlib.redirect_stdout(io.StringIO()):
            codigo = recorte.main([str(MUESTRA), str(salida), "--hasta", "1"])
        self.assertEqual(codigo, 2)
        self.assertIn("no-existe-rvm.pth", error.getvalue())
        self.assertFalse((salida / "recorte.json").exists())

    def test_8_tiempo(self):
        self.assertLess(self.json["ms_por_cuadro"], 600)

    def test_9_errores_de_uso(self):
        salida = self.tmp / "errores"
        for args in ([str(self.tmp / "no-existe.mp4"), str(salida)],
                     [str(MUESTRA), str(salida), "--borde", "-1"]):
            error = io.StringIO()
            with contextlib.redirect_stderr(error), contextlib.redirect_stdout(io.StringIO()):
                codigo = recorte.main(args)
            self.assertEqual(codigo, 2, "%s → %s" % (args[0], error.getvalue()))
            self.assertTrue(error.getvalue().strip())


class TestNegro(unittest.TestCase):
    """Un cuadro negro no tiene persona: el alfa queda en cero."""

    def test_5_video_negro(self):
        tmp = carpeta_temporal("recorte negro ñ ")
        self.addCleanup(shutil.rmtree, tmp, True)
        negro = tmp / "negro.mp4"
        ffmpeg(["-f", "lavfi", "-i", "color=black:s=%dx%d:r=30:d=1" % (ANCHO, ALTO),
                "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", "-r", "30", str(negro)])
        salida = tmp / "out"
        consola, codigo = correr(negro, salida)
        self.assertEqual(codigo, 0, consola)
        alfa = en_gris(salida / "alfa.mp4")
        self.assertEqual(alfa.size // (ANCHO * ALTO), CUADROS, consola)
        self.assertLess(float(alfa.mean()), 5)


if __name__ == "__main__":
    unittest.main()
