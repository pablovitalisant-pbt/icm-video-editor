"""Tests de inventario.py (S-019) y de la separación `describir` en tecnico.py.
Medios sintéticos con FFmpeg en carpetas temporales con tildes, ñ y espacios.
"""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from PIL import Image

RAIZ = Path(__file__).resolve().parents[1]
INVENTARIO = RAIZ / "inventario.py"
TECNICO = RAIZ / "tecnico.py"


def ffmpeg(args):
    r = subprocess.run(
        ["ffmpeg", "-y", "-v", "error"] + args,
        capture_output=True, text=True, encoding="utf-8", errors="replace",
    )
    if r.returncode != 0:
        raise RuntimeError("ffmpeg falló: " + r.stderr)


def correr(script, *args):
    return subprocess.run(
        [sys.executable, str(script), *[str(a) for a in args]],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
    )


def inventariar(carpeta, salida):
    r = correr(INVENTARIO, carpeta, salida)
    datos = json.loads(Path(salida).read_text(encoding="utf-8")) if Path(salida).exists() else None
    return r, datos


def retrato(carpeta):
    """(ruta relativa, tamaño, mtime) de todo lo que hay bajo la carpeta."""
    return sorted((p.relative_to(carpeta).as_posix(), p.stat().st_size,
                   p.stat().st_mtime_ns) for p in carpeta.rglob("*") if p.is_file())


class Base(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.dir = Path(tempfile.mkdtemp(prefix="prueba ~ ñ "))
        cls.raw = cls.dir / "Método pBRAVO" / "raw"
        (cls.raw / "sub").mkdir(parents=True)
        # 2 s con audio estéreo (el video "de referencia" de los tests).
        ffmpeg(["-f", "lavfi", "-i", "testsrc2=size=320x240:rate=30",
                "-f", "lavfi", "-i", "sine=frequency=440:sample_rate=44100",
                "-t", "2", "-ac", "2", "-c:v", "libx264", "-pix_fmt", "yuv420p",
                "-c:a", "aac", "-shortest", str(cls.raw / "video-a.mp4")])
        # 1 s sin pista de audio, en subcarpeta.
        ffmpeg(["-f", "lavfi", "-i", "testsrc2=size=320x240:rate=30", "-t", "1",
                "-c:v", "libx264", "-pix_fmt", "yuv420p", str(cls.raw / "sub" / "video-b.mp4")])
        ffmpeg(["-f", "lavfi", "-i", "sine=frequency=440:sample_rate=44100", "-t", "1",
                str(cls.raw / "voz.wav")])
        Image.new("RGB", (64, 32), (10, 20, 30)).save(cls.raw / "foto.png")
        (cls.raw / "NOTAS.MD").write_text("notas del rodaje\n", encoding="utf-8")
        (cls.raw / "raro.xyz").write_bytes(b"\x00\x01\x02")
        # .mp4 que es texto: ffprobe no lo lee.
        (cls.raw / "roto.mp4").write_text("esto no es un video\n", encoding="utf-8")

        # Carpeta de avisos: dos videos (uno mudo y rotado), un VFR, un audio
        # suelto y otro corrupto.
        cls.avisos_dir = cls.dir / "avisos"
        cls.avisos_dir.mkdir()
        ffmpeg(["-f", "lavfi", "-i", "testsrc2=size=320x240:rate=30",
                "-f", "lavfi", "-i", "sine=frequency=440:sample_rate=44100",
                "-t", "1", "-c:v", "libx264", "-pix_fmt", "yuv420p",
                "-c:a", "aac", "-shortest", str(cls.avisos_dir / "cam1.mp4")])
        ffmpeg(["-f", "lavfi", "-i", "testsrc2=size=320x240:rate=30", "-t", "1",
                "-c:v", "libx264", "-pix_fmt", "yuv420p", str(cls.avisos_dir / "cam2.mp4")])
        ffmpeg(["-display_rotation", "90", "-i", str(cls.avisos_dir / "cam1.mp4"),
                "-c", "copy", str(cls.avisos_dir / "rot.mp4")])
        # VFR: se tiran 2 de cada 3 cuadros.
        ffmpeg(["-f", "lavfi", "-i", "testsrc2=size=320x240:rate=30", "-t", "2",
                "-vf", "select='not(mod(n\\,3))'", "-fps_mode", "vfr",
                "-c:v", "libx264", "-pix_fmt", "yuv420p", str(cls.avisos_dir / "vfr.mp4")])
        ffmpeg(["-f", "lavfi", "-i", "sine=frequency=660:sample_rate=44100", "-t", "1",
                str(cls.avisos_dir / "aparte.wav")])
        (cls.avisos_dir / "roto.mp4").write_text("tampoco\n", encoding="utf-8")

    def avisos_de(self, datos):
        return "\n".join(datos["avisos"]).lower()

    def por_ruta(self, datos):
        return {a["ruta"]: a for a in datos["archivos"]}


class TestInventario(Base):

    def test_1_recorre_tipos_y_fichas(self):
        salida = self.dir / "inv1.json"
        r, j = inventariar(self.raw, salida)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(len(j["archivos"]), 7)
        rutas = [a["ruta"] for a in j["archivos"]]
        self.assertEqual(rutas, sorted(rutas), rutas)
        self.assertEqual(rutas, ["NOTAS.MD", "foto.png", "raro.xyz", "roto.mp4",
                                 "sub/video-b.mp4", "video-a.mp4", "voz.wav"])
        tipos = {a["ruta"]: a["tipo"] for a in j["archivos"]}
        self.assertEqual(tipos["video-a.mp4"], "video")
        self.assertEqual(tipos["sub/video-b.mp4"], "video")
        self.assertEqual(tipos["voz.wav"], "audio")
        self.assertEqual(tipos["foto.png"], "imagen")
        self.assertEqual(tipos["NOTAS.MD"], "documento")
        self.assertEqual(tipos["raro.xyz"], "otro")
        self.assertEqual(tipos["roto.mp4"], "video")
        a = self.por_ruta(j)
        self.assertAlmostEqual(a["video-a.mp4"]["ficha"]["video"]["duracion_s"], 2.0, delta=0.1)
        self.assertAlmostEqual(a["sub/video-b.mp4"]["ficha"]["video"]["duracion_s"], 1.0, delta=0.1)
        self.assertIsNone(a["sub/video-b.mp4"]["ficha"]["audio"])
        self.assertEqual(a["foto.png"]["ancho"], 64)
        self.assertEqual(a["foto.png"]["alto"], 32)
        self.assertIn("error", a["roto.mp4"])
        self.assertEqual(a["raro.xyz"]["tamano_bytes"], 3)
        # El corrupto no corta el resto: el último de la lista sigue ahí.
        self.assertNotIn("error", a["voz.wav"])
        # Resumen: cantidades por tipo y suma de duraciones legibles.
        self.assertEqual(j["resumen"]["video"], 3)
        self.assertEqual(j["resumen"]["audio"], 1)
        self.assertEqual(j["resumen"]["imagen"], 1)
        self.assertEqual(j["resumen"]["documento"], 1)
        self.assertEqual(j["resumen"]["otro"], 1)
        self.assertAlmostEqual(j["resumen"]["duracion_video_s"], 3.0, delta=0.2)
        # Éxito por stdout: "OK <salida>" y el resumen en una línea.
        self.assertEqual(r.stdout.splitlines()[0], "OK " + str(salida))
        self.assertEqual(len(r.stdout.strip().splitlines()), 2)

    def test_2_avisos(self):
        salida = self.dir / "inv2.json"
        r, j = inventariar(self.avisos_dir, salida)
        self.assertEqual(r.returncode, 0, r.stderr)
        avisos = self.avisos_de(j)
        self.assertIn("sin pista de audio", avisos)
        self.assertIn("cam2.mp4", avisos)
        self.assertTrue("más de un video" in avisos or "varias cámaras" in avisos, avisos)
        self.assertIn("frame rate variable", avisos)
        self.assertIn("vfr.mp4", avisos)
        self.assertIn("audio grabado aparte", avisos)
        self.assertIn("aparte.wav", avisos)
        self.assertIn("roto.mp4", avisos)
        # Rotación distinta de 0 avisa y nombra el archivo.
        self.assertIn("rot.mp4", avisos)
        self.assertTrue("rotación" in avisos or "rotacion" in avisos, avisos)

    def test_3_no_toca_la_carpeta(self):
        antes = retrato(self.raw)
        r, j = inventariar(self.raw, self.dir / "inv3.json")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(retrato(self.raw), antes)
        # Y si la salida cae dentro, no se inventaría a sí misma.
        dentro = self.raw / "dentro.json"
        r2, j2 = inventariar(self.raw, dentro)
        self.assertEqual(r2.returncode, 0, r2.stderr)
        self.assertEqual(len(j2["archivos"]), 7)
        self.assertNotIn("dentro.json", [a["ruta"] for a in j2["archivos"]])

    def test_4_carpeta_inexistente_o_vacia(self):
        salida = self.dir / "inv4.json"
        r = correr(INVENTARIO, self.dir / "no-existe", salida)
        self.assertEqual(r.returncode, 1)
        self.assertTrue(r.stderr.strip())
        self.assertFalse(salida.exists())
        vacia = Path(tempfile.mkdtemp(prefix="vacía ~ ñ "))
        salida2 = self.dir / "inv4b.json"
        r2 = correr(INVENTARIO, vacia, salida2)
        self.assertEqual(r2.returncode, 1)
        self.assertTrue(r2.stderr.strip())
        self.assertFalse(salida2.exists())

    def test_5_tecnico_no_cambia(self):
        salida = self.dir / "tec.json"
        r = correr(TECNICO, self.raw / "video-a.mp4", salida)
        self.assertEqual(r.returncode, 0, r.stderr)
        j = json.loads(salida.read_text(encoding="utf-8"))
        self.assertTrue(j["video"]["cfr"])
        self.assertEqual(j["video"]["n_frames"], 60)
        self.assertEqual(j["video"]["relacion_aspecto"], "4:3")
        self.assertIsNotNone(j["audio"])
        self.assertIsNone(j["tiempo"]["archivo_frames"])
        self.assertFalse((self.dir / "tec.frames.csv").exists())
        # describir() no escribe nada (la usa inventario.py).
        sys.path.insert(0, str(RAIZ))
        try:
            import tecnico
        finally:
            sys.path.pop(0)
        antes = {p.name for p in self.raw.iterdir()}
        ficha = tecnico.describir(self.raw / "video-a.mp4")
        self.assertEqual(ficha["video"]["n_frames"], 60)
        self.assertIsNone(ficha["tiempo"]["archivo_frames"])
        self.assertEqual({p.name for p in self.raw.iterdir()}, antes)


if __name__ == "__main__":
    unittest.main()
