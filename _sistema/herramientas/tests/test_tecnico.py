"""Tests de tecnico.py (S-002). Medios sintéticos con FFmpeg; nunca videos reales."""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
SCRIPT = RAIZ / "tecnico.py"


def ffmpeg(args):
    r = subprocess.run(
        ["ffmpeg", "-y", "-v", "error"] + args,
        capture_output=True, text=True, encoding="utf-8", errors="replace",
    )
    if r.returncode != 0:
        raise RuntimeError("ffmpeg falló: " + r.stderr)


def correr(salida, *args):
    return subprocess.run(
        [sys.executable, str(SCRIPT), *args, str(salida)],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
    )


class Base(unittest.TestCase):
    """Carpeta temporal con espacio, tilde y ñ: el contrato lo exige."""

    @classmethod
    def setUpClass(cls):
        cls.dir = Path(tempfile.mkdtemp(prefix="prueba ~ ñ "))
        d = cls.dir
        # CFR 320x240 a 30 fps, 2 s, con audio estéreo.
        ffmpeg(["-f", "lavfi", "-i", "testsrc2=size=320x240:rate=30",
                "-f", "lavfi", "-i", "sine=frequency=440:sample_rate=44100",
                "-t", "2", "-ac", "2", "-c:v", "libx264", "-pix_fmt", "yuv420p",
                "-c:a", "aac", "-shortest", str(d / "cfr.mp4")])
        # Mudo: 1 s, sin pista de audio.
        ffmpeg(["-f", "lavfi", "-i", "testsrc2=size=320x240:rate=30", "-t", "1",
                "-c:v", "libx264", "-pix_fmt", "yuv420p", str(d / "mudo.mp4")])
        # Rotación 90 en metadata (el archivo sigue guardado 320x240).
        ffmpeg(["-display_rotation", "90", "-i", str(d / "cfr.mp4"),
                "-c", "copy", str(d / "rot.mp4")])
        # Audio en la pista 0, video en la 1 (como el raw del piloto).
        ffmpeg(["-f", "lavfi", "-i", "sine=frequency=440:sample_rate=48000",
                "-f", "lavfi", "-i", "testsrc2=size=320x240:rate=30", "-t", "1",
                "-map", "0:a", "-map", "1:v", "-c:v", "libx264", "-pix_fmt", "yuv420p",
                "-c:a", "aac", str(d / "av.mp4")])
        # VFR: se tiran 2 de cada 3 cuadros.
        ffmpeg(["-f", "lavfi", "-i", "testsrc2=size=320x240:rate=30", "-t", "2",
                "-vf", "select='not(mod(n\\,3))'", "-fps_mode", "vfr",
                "-c:v", "libx264", "-pix_fmt", "yuv420p", str(d / "vfr.mp4")])

    def corre(self, video, salida_nombre, *extra):
        salida = self.dir / (salida_nombre + ".json")
        r = subprocess.run(
            [sys.executable, str(SCRIPT), str(self.dir / video), str(salida), *extra],
            capture_output=True, text=True, encoding="utf-8", errors="replace",
        )
        datos = json.loads(salida.read_text(encoding="utf-8")) if salida.exists() else None
        return r, datos, salida


class TestTecnico(Base):

    def test_1_cfr_con_audio(self):
        r, j, _ = self.corre("cfr.mp4", "t1")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertTrue(j["video"]["cfr"])
        self.assertEqual(j["video"]["n_frames"], 60)
        self.assertEqual(j["video"]["relacion_aspecto"], "4:3")
        self.assertIsNotNone(j["audio"])
        for clave in ("integrado_lufs", "rango_lra", "pico_verdadero_dbtp"):
            self.assertIsInstance(j["audio"]["loudness"][clave], float, clave)
            self.assertLessEqual(j["audio"]["loudness"][clave], 0.0)
        self.assertIsNone(j["tiempo"]["archivo_frames"])
        self.assertFalse((self.dir / "t1.frames.csv").exists())

    def test_2_sin_audio(self):
        r, j, _ = self.corre("mudo.mp4", "t2")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIsNone(j["audio"])

    def test_3_rotacion_90(self):
        r, j, _ = self.corre("rot.mp4", "t3")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(j["video"]["rotacion"], 90)
        self.assertEqual(j["video"]["ancho_guardado"], 320)
        self.assertEqual(j["video"]["alto_guardado"], 240)
        self.assertEqual(j["video"]["ancho"], 240)
        self.assertEqual(j["video"]["alto"], 320)
        self.assertEqual(j["video"]["relacion_aspecto"], "3:4")

    def test_4_audio_pista_0_video_pista_1(self):
        r, j, _ = self.corre("av.mp4", "t4")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(j["video"]["index"], 1)
        self.assertEqual(j["audio"]["index"], 0)
        self.assertEqual(j["video"]["codec"], "h264")
        self.assertEqual(j["video"]["ancho"], 320)
        self.assertTrue(j["video"]["cfr"])

    def test_5_vfr_escribe_csv(self):
        r, j, _ = self.corre("vfr.mp4", "t5")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertFalse(j["video"]["cfr"])
        self.assertEqual(j["tiempo"]["base"], "vfr")
        self.assertEqual(j["tiempo"]["archivo_frames"], "t5.frames.csv")
        filas = (self.dir / "t5.frames.csv").read_text(encoding="utf-8").splitlines()
        self.assertEqual(filas[0], "cuadro,t_s")
        tiempos = [float(f.split(",")[1]) for f in filas[1:]]
        self.assertEqual(len(tiempos), j["video"]["n_frames"])
        self.assertEqual(tiempos, sorted(tiempos))
        self.assertEqual(len(set(tiempos)), len(tiempos))

    def test_6_frames_con_cfr(self):
        r, j, _ = self.corre("cfr.mp4", "t6", "--frames")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(j["tiempo"]["base"], "cfr")
        self.assertEqual(j["tiempo"]["archivo_frames"], "t6.frames.csv")
        filas = (self.dir / "t6.frames.csv").read_text(encoding="utf-8").splitlines()
        self.assertEqual(len(filas), 1 + j["video"]["n_frames"])

    def test_7_archivo_inexistente(self):
        salida = self.dir / "t7.json"
        r = subprocess.run(
            [sys.executable, str(SCRIPT), str(self.dir / "no-existe.mp4"), str(salida)],
            capture_output=True, text=True, encoding="utf-8", errors="replace",
        )
        self.assertEqual(r.returncode, 1)
        self.assertTrue(r.stderr.strip())
        self.assertFalse(salida.exists())

    def test_8_dos_corridas_iguales(self):
        salida = self.dir / "t8.json"
        r1 = correr(salida, str(self.dir / "cfr.mp4"))
        primera = salida.read_bytes()
        r2 = correr(salida, str(self.dir / "cfr.mp4"))
        self.assertEqual(r1.returncode, 0, r1.stderr)
        self.assertEqual(r2.returncode, 0, r2.stderr)
        self.assertEqual(primera, salida.read_bytes())

    def test_9_avisa_ok_por_stdout(self):
        r, _, salida = self.corre("cfr.mp4", "t9")
        self.assertEqual(r.stdout.strip(), "OK " + str(salida))


if __name__ == "__main__":
    unittest.main()
