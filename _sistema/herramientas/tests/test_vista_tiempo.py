"""Tests de vista_tiempo.py (S-096). Medios sinteticos con FFmpeg: nunca videos de Pablo."""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERRAMIENTAS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERRAMIENTAS))

import vista_tiempo  # noqa: E402

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ANCHO_CUADRO = 320
SEPARACION = 6
FPS = 30


def ffmpeg(*args):
    r = subprocess.run(
        ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", *args],
        capture_output=True, text=True, encoding="utf-8",
    )
    if r.returncode != 0:
        raise AssertionError(f"ffmpeg fallo: {r.stderr}")


def video_sintetico(destino, tamano, audio="sine=frequency=440", duracion=6):
    args = ["-f", "lavfi", "-i", f"testsrc2=size={tamano}:rate={FPS}:duration={duracion}"]
    if audio:
        args += ["-f", "lavfi", "-i", f"{audio}:duration={duracion}", "-shortest", "-c:a", "aac"]
    args += ["-c:v", "libx264", "-pix_fmt", "yuv420p", str(destino)]
    ffmpeg(*args)


def correr(*args):
    return subprocess.run(
        [sys.executable, str(HERRAMIENTAS / "vista_tiempo.py"), *[str(a) for a in args]],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
    )


def tamano_png(ruta):
    from PIL import Image
    with Image.open(ruta) as im:
        return im.size


def hay_rojo(ruta, x, filas=60):
    from PIL import Image
    with Image.open(ruta).convert("RGB") as im:
        for y in range(min(filas, im.height)):
            r, g, b = im.getpixel((x, y))
            if r > 200 and g < 60 and b < 60:
                return True
    return False


class Base(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = Path(tempfile.mkdtemp(prefix="vista_tiempo_"))
        cls.addClassCleanup(lambda: None)
        cls.vertical = cls.tmp / "vertical.mp4"
        cls.horizontal = cls.tmp / "horizontal.mp4"
        cls.mudo = cls.tmp / "mudo.mp4"
        cls.silencio = cls.tmp / "silencio.mp4"
        cls.negro = cls.tmp / "negro.mp4"
        video_sintetico(cls.vertical, "1080x1920")
        video_sintetico(cls.horizontal, "1920x1080")
        video_sintetico(cls.mudo, "640x360", audio=None)
        video_sintetico(cls.silencio, "640x360", audio="anullsrc=channel_layout=mono:sample_rate=8000")
        ffmpeg("-f", "lavfi", "-i", f"color=c=black:size=320x180:rate={FPS}:duration=6",
               "-f", "lavfi", "-i", "sine=frequency=440:duration=6", "-shortest",
               "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", str(cls.negro))

    def salida(self, nombre):
        return self.tmp / nombre


class TestVistaTiempo(Base):
    def test_01_humo_tira_vertical(self):
        out = self.salida("humo.png")
        r = correr(self.vertical, 1, 4, out, "--cuadros", 8, "--titulo", "Prueba")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("OK", r.stdout)
        self.assertTrue(out.exists())
        ancho, _ = tamano_png(out)
        self.assertEqual(ancho, 8 * ANCHO_CUADRO + 7 * SEPARACION)
        d = vista_tiempo.vista(self.vertical, 1, 4, out, cuadros=8)
        self.assertEqual(len(d["cuadros"]), 8)
        self.assertAlmostEqual(d["cuadros"][0], 1.0, places=6)
        self.assertLessEqual(d["cuadros"][-1], 4 - 1 / FPS + 1e-6)
        self.assertEqual(r.returncode, correr(self.vertical, 1, 4, out, "--cuadros", 8).returncode)

    def test_02_recorte_al_contenedor(self):
        d = vista_tiempo.vista(self.vertical, -1, 99, self.salida("recorte.png"), cuadros=4)
        self.assertEqual(d["desde"], 0)
        self.assertAlmostEqual(d["hasta"], 6, delta=0.05)

    def test_03_tramo_vacio(self):
        r = correr(self.vertical, 3, 3.05, self.salida("vacio.png"))
        self.assertEqual(r.returncode, 2)
        self.assertIn("tramo vacío", r.stdout + r.stderr)
        with self.assertRaises(ValueError) as ctx:
            vista_tiempo.vista(self.vertical, 3, 3.05, self.salida("vacio2.png"))
        self.assertIn("tramo vacío", str(ctx.exception))

    def test_04_sin_pista_de_audio(self):
        out = self.salida("mudo.png")
        r = correr(self.mudo, 1, 4, out, "--cuadros", 3)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertTrue(out.exists())

    def test_05_silencio_total(self):
        out = self.salida("silencio.png")
        r = correr(self.silencio, 1, 4, out, "--cuadros", 3)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertTrue(out.exists())

    def test_06_palabras_dos_formas_y_fuera_del_tramo(self):
        dentro = [{"texto": "hola", "montaje_inicio": 1.5, "montaje_fin": 1.9}]
        cortes = self.salida("cortes.json")
        cortes.write_text(json.dumps({"palabras": dentro + [
            {"texto": "fuera", "montaje_inicio": 20.0, "montaje_fin": 20.5}]}, ensure_ascii=False),
            encoding="utf-8")
        suelta = self.salida("suelta.json")
        suelta.write_text(json.dumps([
            {"texto": "hola", "inicio": 1.5, "fin": 1.9}], ensure_ascii=False), encoding="utf-8")

        a, b = self.salida("pal_a.png"), self.salida("pal_b.png")
        ra = correr(self.vertical, 1, 4, a, "--cuadros", 5, "--palabras", cortes)
        rb = correr(self.vertical, 1, 4, b, "--cuadros", 5, "--palabras", suelta)
        self.assertEqual(ra.returncode, 0, ra.stderr)
        self.assertEqual(rb.returncode, 0, rb.stderr)
        self.assertTrue(a.exists() and b.exists())
        self.assertEqual(a.read_bytes(), b.read_bytes(), "las dos formas deben dar la misma imagen")

        mala = self.salida("mala.json")
        mala.write_text(json.dumps({"otra_cosa": 1}), encoding="utf-8")
        self.assertEqual(correr(self.vertical, 1, 4, self.salida("pal_c.png"),
                               "--palabras", mala).returncode, 2)

    def test_07_marcas(self):
        out = self.salida("marcas.png")
        d = vista_tiempo.vista(self.negro, 1, 4, out, marcas=[2.0, 9.0])
        self.assertEqual(d["marcas"], [2.0])
        idx = min(range(len(d["cuadros"])), key=lambda i: abs(d["cuadros"][i] - 2.0))
        x = idx * (ANCHO_CUADRO + SEPARACION)
        self.assertTrue(hay_rojo(out, x + 2), f"el cuadro {idx} deberia tener borde rojo")
        otro = 0 if idx != 0 else len(d["cuadros"]) - 1
        self.assertFalse(hay_rojo(out, otro * (ANCHO_CUADRO + SEPARACION) + 2),
                         "un cuadro lejos de la marca no lleva borde")

    def test_08_cuadros_fuera_de_rango_y_uno(self):
        for n in (0, 25):
            r = correr(self.vertical, 1, 4, self.salida(f"n{n}.png"), "--cuadros", n)
            self.assertEqual(r.returncode, 2, f"--cuadros {n} deberia dar 2")
        d = vista_tiempo.vista(self.vertical, 1, 4, self.salida("uno.png"), cuadros=1)
        self.assertEqual(len(d["cuadros"]), 1)
        self.assertAlmostEqual(d["cuadros"][0], 2.5, delta=0.2)

    def test_09_rutas_con_espacios_tildes_y_enie(self):
        carpeta = self.tmp / "carpeta ñoña con espacios"
        carpeta.mkdir(exist_ok=True)
        video = carpeta / "vi deo ñ.mp4"
        video.write_bytes(self.vertical.read_bytes())
        palabras = carpeta / "pala bras ñ.json"
        palabras.write_text(json.dumps([{"texto": "ñandú", "inicio": 1.2, "fin": 1.8}],
                                       ensure_ascii=False), encoding="utf-8")
        out = carpeta / "sub dir ñ" / "ima gen ñ.png"
        r = correr(video, 1, 4, out, "--cuadros", 4, "--palabras", palabras, "--titulo", "ñandú")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertTrue(out.exists())

    def test_10_corrupto_y_inexistente(self):
        corrupto = self.salida("corrupto.mp4")
        corrupto.write_text("esto no es un video", encoding="utf-8")
        for origen in (corrupto, self.tmp / "no_existe.mp4"):
            r = correr(origen, 0, 2, self.salida("x.png"))
            self.assertEqual(r.returncode, 2, f"{origen} deberia dar 2")
            salida = [l for l in (r.stdout + r.stderr).splitlines() if l.strip()]
            self.assertNotIn("Traceback", "\n".join(salida))
            self.assertEqual(len(salida), 1, salida)

    def test_11_video_horizontal_mantiene_proporcion(self):
        chico = self.salida("h.png")
        r = correr(self.horizontal, 1, 4, chico, "--cuadros", 1)
        self.assertEqual(r.returncode, 0, r.stderr)
        ancho, alto_h = tamano_png(chico)
        self.assertEqual(ancho, ANCHO_CUADRO)
        correr(self.vertical, 1, 4, self.salida("v.png"), "--cuadros", 1)
        _, alto_v = tamano_png(self.salida("v.png"))
        # 320x180 vs 320x568: la diferencia de alto es la de los cuadros (388), no la de la onda
        self.assertGreater(alto_v - alto_h, 300)


if __name__ == "__main__":
    unittest.main(verbosity=2)
