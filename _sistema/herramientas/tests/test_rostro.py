"""Tests de rostro.py (S-024): dónde está la cara de la persona en el raw (B03).
Medios sintéticos hechos con FFmpeg: fondo de un color y `yo.png` (la marca de PBT, que
tiene una cara) pegada en dos alturas. Carpeta temporal con tildes, ñ y espacios.
"""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
ICM = RAIZ.parents[1]
ROSTRO = RAIZ / "rostro.py"
YO = ICM / "marcas" / "servicios-digitales-pbt" / "yo.png"
sys.path.insert(0, str(RAIZ))

import rostro  # noqa: E402

# Medido (2026-09-30) sobre yo.png escalada a 600 × 600: el punto entre los ojos queda a
# 450,5 px del borde izquierdo de la imagen, o sea 690,5 px sobre el video si la imagen
# va en x 240 (la cara no está centrada en la foto). En el video a 540 px de ancho daría
# 345: la ventana de ±40 es lo que caza una salida sin volver a tamaño completo.
OJOS_X = 240 + 450.5


def ffmpeg(args):
    r = subprocess.run(["ffmpeg", "-y", "-v", "error"] + args, capture_output=True,
                       text=True, encoding="utf-8", errors="replace")
    if r.returncode != 0:
        raise RuntimeError("ffmpeg falló: " + r.stderr)


class Base(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.dir = Path(tempfile.mkdtemp(prefix="rostro ~ ñ "))
        color = ["-f", "lavfi", "-i", "color=c=0x203040:s=1080x1920:r=30"]
        cls.cara = cls.dir / "cara.mp4"          # la cara sube de y 400 a y 800 a los 2 s
        cls.cara_rot = cls.dir / "cara-rot.mp4"  # la misma, guardada 1920 × 1080 y rotada
        ffmpeg(color + ["-loop", "1", "-i", str(YO), "-filter_complex",
                        "[1:v]scale=600:600[c];[0:v][c]overlay=240:240:y='if(lt(t,2),400,800)'",
                        "-t", "4", "-c:v", "libx264", "-pix_fmt", "yuv420p", str(cls.cara)])
        girada = cls.dir / "girada.mp4"
        ffmpeg(["-i", str(cls.cara), "-vf", "transpose=1", "-c:v", "libx264",
                "-pix_fmt", "yuv420p", str(girada)])
        ffmpeg(["-display_rotation", "90", "-i", str(girada), "-c", "copy", str(cls.cara_rot)])
        # 2 s de un solo color: no hay ninguna cara.
        cls.sola = cls.dir / "sola.mp4"
        ffmpeg(color + ["-t", "2", "-c:v", "libx264", "-pix_fmt", "yuv420p", str(cls.sola)])
        # Dos caras: la grande en y 400 y otra de 240 px abajo a la izquierda.
        cls.dos = cls.dir / "dos.mp4"
        ffmpeg(color + ["-loop", "1", "-i", str(YO), "-filter_complex",
                        "[1:v]scale=600:600[g];[1:v]scale=240:240[p];"
                        "[0:v][g]overlay=240:400[a];[a][p]overlay=60:1200",
                        "-t", "1", "-c:v", "libx264", "-pix_fmt", "yuv420p", str(cls.dos)])
        cls.solo_audio = cls.dir / "solo-audio.wav"
        ffmpeg(["-f", "lavfi", "-i", "sine=frequency=440:sample_rate=44100", "-t", "1",
                str(cls.solo_audio)])

    def correr(self, video, *args, nombre):
        salida = self.dir / (nombre + ".json")
        if salida.exists():
            salida.unlink()
        r = subprocess.run([sys.executable, str(ROSTRO), str(video), str(salida),
                            *[str(a) for a in args]],
                           capture_output=True, text=True, encoding="utf-8", errors="replace")
        j = json.loads(salida.read_text(encoding="utf-8")) if salida.exists() else None
        return r, j, salida

    def con_cara(self, j):
        return [m for m in j["muestras"] if m["cara"] is not None]

    def ojos_y(self, j):
        """Altura del punto entre los ojos de cada muestra; None donde no hay cara."""
        return [None if m["cara"] is None else (m["cara"]["ojo_izq"][1] + m["cara"]["ojo_der"][1]) / 2
                for m in j["muestras"]]


class TestRostro(Base):

    def test_1_la_cara_sube(self):
        """8 muestras cada 0,5 s: todas con cara; de 2 a 4 s los ojos están 400 px más abajo."""
        r, j, salida = self.correr(self.cara, nombre="cara")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(j["video"], {"ancho": 1080, "alto": 1920})
        self.assertEqual([m["t"] for m in j["muestras"]], [0, 0.5, 1, 1.5, 2, 2.5, 3, 3.5])
        self.assertTrue(all(m["cara"] is not None for m in j["muestras"]), j["muestras"])
        ys = self.ojos_y(j)
        for arriba, abajo in zip(ys[:4], ys[4:]):
            self.assertAlmostEqual(abajo - arriba, 400, delta=12)
        # Los ojos y la nariz, dentro de la caja de la cara (en píxeles del video).
        for m in self.con_cara(j):
            c = m["cara"]
            for nombre in ["ojo_izq", "ojo_der", "nariz", "boca_izq", "boca_der"]:
                x, y = c[nombre]
                self.assertTrue(c["x"] <= x <= c["x"] + c["ancho"], (nombre, c))
                self.assertTrue(c["y"] <= y <= c["y"] + c["alto"], (nombre, c))
            self.assertEqual(c["caras_extra"], 0)
            self.assertGreater(c["confianza"], 0.6)
        # El punto entre los ojos, a tamaño completo (a 540 px de ancho daría 345).
        for m in self.con_cara(j):
            medio = (m["cara"]["ojo_izq"][0] + m["cara"]["ojo_der"][0]) / 2
            self.assertAlmostEqual(medio, OJOS_X, delta=40)
        resumen = j["resumen"]
        self.assertEqual((resumen["muestras"], resumen["con_cara"], resumen["sin_cara"]),
                         (8, 8, 0))
        self.assertAlmostEqual(resumen["ojos_y_mediana"], 720.85, delta=12)
        self.assertAlmostEqual(resumen["ojos_x_mediana"], OJOS_X, delta=40)
        self.assertAlmostEqual(resumen["alto_cara_mediana"], 122, delta=15)
        self.assertGreater(resumen["movimiento_px"]["y"], 150)   # sube 400 px
        self.assertLess(resumen["movimiento_px"]["x"], 15)       # no se mueve de lado
        p10, p90 = resumen["ojos_y_p10_p90"]
        self.assertAlmostEqual(p10, 520.9, delta=12)
        self.assertAlmostEqual(p90, 920.8, delta=12)
        # Éxito por stdout: "OK <salida>" y el resumen en una línea.
        self.assertEqual(r.stdout.splitlines()[0], "OK " + str(salida))
        self.assertEqual(len(r.stdout.strip().splitlines()), 2)
        # Idempotencia: correr otra vez no cambia la salida.
        antes = salida.read_bytes()
        self.correr(self.cara, nombre="cara")
        self.assertEqual(salida.read_bytes(), antes)

    def test_2_video_rotado(self):
        """Guardado 1920 × 1080 con rotación 90: se ve 1080 × 1920 y las mismas alturas."""
        _, con_giro, _ = self.correr(self.cara_rot, nombre="rotada")
        _, derecha, _ = self.correr(self.cara, nombre="recta")
        self.assertEqual(con_giro["video"], {"ancho": 1080, "alto": 1920})
        ys_giro, ys_recta = self.ojos_y(con_giro), self.ojos_y(derecha)
        self.assertEqual(len(ys_giro), 8)
        for girado, recto in zip(ys_giro, ys_recta):
            self.assertIsNotNone(girado, con_giro["muestras"])
            self.assertAlmostEqual(girado, recto, delta=12)
        # Y del mismo lado: la x no se espeja ni se recorta al girar.
        medio_giro = [(m["cara"]["ojo_izq"][0] + m["cara"]["ojo_der"][0]) / 2 for m in
                      self.con_cara(con_giro)]
        self.assertTrue(all(abs(x - OJOS_X) < 40 for x in medio_giro), medio_giro)

    def test_3_sin_cara(self):
        """Un solo color: todas las muestras sin cara y el resumen no falla."""
        r, j, _ = self.correr(self.sola, nombre="sin-cara")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(len(j["muestras"]), 4)
        self.assertTrue(all(m["cara"] is None for m in j["muestras"]), j["muestras"])
        resumen = j["resumen"]
        self.assertEqual((resumen["muestras"], resumen["con_cara"], resumen["sin_cara"]),
                         (4, 0, 4))
        self.assertIsNone(resumen["ojos_y_mediana"])
        self.assertIsNone(resumen["ojos_x_mediana"])
        self.assertIsNone(resumen["ojos_y_p10_p90"])
        self.assertIsNone(resumen["alto_cara_mediana"])
        self.assertIsNone(resumen["movimiento_px"])

    def test_4_tramo(self):
        """--desde 2 --hasta 4: solo ese tramo y con la altura de la segunda posición."""
        _, j, _ = self.correr(self.cara, "--desde", 2, "--hasta", 4, nombre="tramo")
        self.assertEqual([m["t"] for m in j["muestras"]], [2, 2.5, 3, 3.5])
        for y in self.ojos_y(j):
            self.assertIsNotNone(y)
            self.assertAlmostEqual(y, 920.8, delta=12)

    def test_5_varias_caras_gana_la_mas_grande(self):
        """Dos caras en el cuadro: la que se mide es la más grande y se cuentan las otras."""
        r, j, _ = self.correr(self.dos, "--cada", 1, nombre="dos-caras")
        self.assertEqual(r.returncode, 0, r.stderr)
        caras = self.con_cara(j)
        self.assertTrue(caras, j["muestras"])
        for m in caras:
            c = m["cara"]
            self.assertEqual(c["caras_extra"], 1)
            self.assertAlmostEqual((c["ojo_izq"][1] + c["ojo_der"][1]) / 2, 520.9, delta=12)
            self.assertAlmostEqual(c["ancho"], 92.8, delta=15)

    def test_6_errores(self):
        """Modelo inexistente, video inexistente o archivo sin video: código 1 y nada escrito."""
        salida = self.dir / "error.json"
        casos = [(self.cara, ["--modelo", self.dir / "no-existe.onnx"]),
                 (self.dir / "no-existe.mp4", []),
                 (self.solo_audio, [])]
        for video, extra in casos:
            if salida.exists():
                salida.unlink()
            r = subprocess.run([sys.executable, str(ROSTRO), str(video), str(salida),
                                *[str(a) for a in extra]],
                               capture_output=True, text=True, encoding="utf-8", errors="replace")
            self.assertEqual(r.returncode, 1, f"{video}: {r.stdout}{r.stderr}")
            self.assertTrue(r.stderr.strip(), f"{video}")
            self.assertFalse(salida.exists(), f"{video}")
        # El mensaje del modelo dice de dónde bajarlo.
        r = subprocess.run([sys.executable, str(ROSTRO), str(self.cara), str(salida),
                            "--modelo", str(self.dir / "no-existe.onnx")],
                           capture_output=True, text=True, encoding="utf-8", errors="replace")
        self.assertIn("opencv_zoo", r.stderr)


class TestCuadros(unittest.TestCase):
    """S-053: la muestra con `t = T` mide el cuadro que el video muestra en T (el último
    cuyo tiempo es ≤ T), no el que FFmpeg elige por defecto al redondear.

    Video sintético de 30 fps: negro, y blanco desde 1,1 s. Con `fps=1/<cada>` a secas la
    muestra "1,0 s" ya salía blanca (el cuadro de ~0,23 s después).
    """

    @classmethod
    def setUpClass(cls):
        cls.dir = Path(tempfile.mkdtemp(prefix="cuadros ~ ñ "))
        cls.video = cls.dir / "negro y blanco.mp4"
        ffmpeg(["-f", "lavfi", "-i",
                "color=c=black:s=64x64:r=30:d=3,"
                "drawbox=enable='gte(t,1.1)':x=0:y=0:w=64:h=64:color=white:t=fill",
                "-c:v", "libx264", "-pix_fmt", "yuv420p", str(cls.video)])

    def medir(self, cada, desde=None):
        """Un booleano por muestra: True si el cuadro medido es blanco."""
        return [float(cuadro.mean()) > 128
                for cuadro in rostro.cuadros(self.video, desde, None, cada, 8, 8)]

    def test_1_cada_0_5(self):
        self.assertEqual(self.medir(0.5), [False, False, False, True, True, True])

    def test_2_cada_0_25_y_1(self):
        # 0, 0,25 … 1,0 negros; 1,25 … 2,75 blancos.
        self.assertEqual(self.medir(0.25), [False] * 5 + [True] * 7)
        self.assertEqual(self.medir(1), [False, False, True])

    def test_3_desde_0_4(self):
        # El tramo corre 0,4 s: 0,4 y 0,9 negros; 1,4 en adelante blancos.
        self.assertEqual(self.medir(0.5, desde=0.4),
                         [False, False, True, True, True, True])


if __name__ == "__main__":
    unittest.main()
