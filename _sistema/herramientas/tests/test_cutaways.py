"""Tests de cutaways.py (S-166): clips de motion-broll a pantalla completa en sus
ventanas, con transición corta de entrada y salida, sin tocar audio ni duración.
Medios sintéticos con FFmpeg; nunca videos reales. Carpeta temporal con espacios,
tilde y ñ.
"""

import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np

RAIZ = Path(__file__).resolve().parents[1]
SCRIPT = RAIZ / "cutaways.py"
ANCHO, ALTO = 1080, 1920


def ffmpeg(args):
    r = subprocess.run(["ffmpeg", "-y", "-v", "error"] + args, capture_output=True)
    if r.returncode != 0:
        raise RuntimeError("ffmpeg falló: " + r.stderr.decode("utf-8", "replace"))


def medio(ruta, t):
    """Promedio RGB de un cuadro (decodificado chico) en el segundo t."""
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.4f}", "-i", str(ruta),
                        "-frames:v", "1", "-vf", "scale=270:480",
                        "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                       capture_output=True)
    esperado = 270 * 480 * 3
    if r.returncode != 0 or len(r.stdout) != esperado:
        raise RuntimeError("no se pudo leer el cuadro: "
                           + r.stderr.decode("utf-8", "replace"))
    return np.frombuffer(r.stdout, np.uint8).reshape(-1, 3).mean(axis=0)


def audio(ruta):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(ruta), "-map", "0:a",
                        "-f", "s16le", "-"], capture_output=True)
    return hashlib.sha256(r.stdout).hexdigest()


def pista(ruta):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0",
                        "-show_entries", "stream=width,height,r_frame_rate,nb_frames",
                        "-of", "json", str(ruta)],
                       capture_output=True, text=True, encoding="utf-8",
                       errors="replace")
    return json.loads(r.stdout)["streams"][0]


def contar(ruta):
    return int(pista(ruta)["nb_frames"])


class TestCutaways(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.dir = Path(tempfile.mkdtemp(prefix="cutaways ~ ñ "))
        cls.base = cls.dir / "base 6s.mp4"
        ffmpeg(["-f", "lavfi", "-i", "testsrc2=size=1080x1920:rate=30:duration=6",
                "-f", "lavfi", "-i", "sine=frequency=440:sample_rate=48000:duration=6",
                "-shortest", "-c:v", "libx264", "-preset", "ultrafast", "-crf", "18",
                "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k", str(cls.base)])
        cls.mudo = cls.dir / "base muda.mp4"
        ffmpeg(["-f", "lavfi", "-i", "testsrc2=size=1080x1920:rate=30:duration=6",
                "-c:v", "libx264", "-preset", "ultrafast", "-crf", "18",
                "-pix_fmt", "yuv420p", str(cls.mudo)])
        cls.rojo2 = cls._clip("rojo 2s.mp4", "1080x1920", "30", 2)
        cls.rojo1 = cls._clip("rojo 1s.mp4", "1080x1920", "30", 1)
        cls.rojo29 = cls._clip("rojo 29.mp4", "720x1280", "30000/1001", 2)

    @classmethod
    def _clip(cls, nombre, tamano, fps, dur):
        ruta = cls.dir / nombre
        ffmpeg(["-f", "lavfi", "-i", f"color=c=red:size={tamano}:rate={fps}:duration={dur}",
                "-c:v", "libx264", "-preset", "ultrafast", "-crf", "18",
                "-pix_fmt", "yuv420p", str(ruta)])
        return ruta

    def json_(self, nombre, clips):
        ruta = self.dir / nombre
        ruta.write_text(json.dumps({"clips": clips}, ensure_ascii=False),
                        encoding="utf-8")
        return ruta

    def correr(self, base, json_, salida, *extra):
        r = subprocess.run([sys.executable, str(SCRIPT), str(base), str(json_),
                            str(salida), *extra], capture_output=True, text=True,
                           encoding="utf-8", errors="replace")
        return r, salida

    def es_rojo(self, m):
        self.assertGreater(m[0], 180, m)
        self.assertLess(m[1], 60, m)
        self.assertLess(m[2], 60, m)

    def test_1_corte_cuadros_audio_y_json(self):
        j = self.json_("corte.json", [{"archivo": str(self.rojo2), "desde": 1,
                                       "hasta": 3, "entrada": "corte",
                                       "salida": "corte"}])
        r, sal = self.correr(self.base, j, self.dir / "corte out.mp4")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(contar(sal), 180)
        self.es_rojo(medio(sal, 2))
        self.assertLess(np.abs(medio(sal, 0.5) - medio(self.base, 0.5)).max(), 8)
        self.assertLess(np.abs(medio(sal, 4) - medio(self.base, 4)).max(), 8)
        self.assertEqual(audio(sal), audio(self.base))
        datos = json.loads(Path(str(sal) + ".json").read_text(encoding="utf-8"))
        for clave in ("cuadros", "fps", "duracion_s", "clips", "segundos_render"):
            self.assertIn(clave, datos, clave)
        self.assertEqual(datos["cuadros"], 180)
        self.assertEqual(datos["fps"], 30)
        self.assertAlmostEqual(datos["duracion_s"], 6.0, delta=0.05)
        clip = datos["clips"][0]
        for clave in ("archivo", "desde", "hasta", "entrada", "salida",
                      "duracion_clip_s", "relleno_s"):
            self.assertIn(clave, clip, clave)

    def test_2_fundido(self):
        j = self.json_("fundido.json", [{"archivo": str(self.rojo2), "desde": 1,
                                         "hasta": 3, "entrada": "fundido",
                                         "salida": "fundido"}])
        r, sal = self.correr(self.base, j, self.dir / "fundido out.mp4",
                             "--transicion-s", "0.3")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        medio_t, base_t = medio(sal, 1.15), medio(self.base, 1.15)
        self.assertLess(medio_t[1], base_t[1] - 10, (medio_t, base_t))
        self.assertGreater(medio_t[1], 40, medio_t)
        self.es_rojo(medio(sal, 1.5))

    def test_2b_salida_gradual(self):
        # clip más largo que su ventana (rojo2 en 1-2,5) y más corto (rojo1 en 1-3)
        for clip, hasta in ((self.rojo2, 3), (self.rojo1, 3)):
            for tipo in ("fundido", "zoom"):
                with self.subTest(clip=clip.name, tipo=tipo):
                    j = self.json_("salida.json", [{"archivo": str(clip), "desde": 1,
                                                    "hasta": hasta, "entrada": "corte",
                                                    "salida": tipo}])
                    r, sal = self.correr(self.base, j, self.dir / "salida out.mp4",
                                         "--transicion-s", "0.3")
                    self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
                    en, base_t = medio(sal, 2.85), medio(self.base, 2.85)
                    self.assertLess(en[1], base_t[1] - 10, (en, base_t))
                    self.assertGreater(en[1], 20, en)
                    self.assertLess(np.abs(medio(sal, 3.05) - medio(self.base, 3.05)).max(), 8)

    def test_3_relleno_ultimo_cuadro(self):
        j = self.json_("relleno.json", [{"archivo": str(self.rojo1), "desde": 1,
                                         "hasta": 3, "entrada": "corte",
                                         "salida": "corte"}])
        r, sal = self.correr(self.base, j, self.dir / "relleno out.mp4")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        datos = json.loads(Path(str(sal) + ".json").read_text(encoding="utf-8"))
        self.assertAlmostEqual(datos["clips"][0]["relleno_s"], 1.0, delta=0.1)
        self.es_rojo(medio(sal, 2.5))

    def test_4_clip_2997_y_720p(self):
        j = self.json_("2997.json", [{"archivo": str(self.rojo29), "desde": 1,
                                      "hasta": 3, "entrada": "corte",
                                      "salida": "corte"}])
        r, sal = self.correr(self.base, j, self.dir / "2997 out.mp4")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        p = pista(sal)
        self.assertEqual(contar(sal), 180)
        self.assertEqual((p["width"], p["height"]), (ANCHO, ALTO))
        num, den = p["r_frame_rate"].split("/")
        self.assertAlmostEqual(float(num) / float(den), 30.0, delta=0.01)

    def test_5_ventanas_pisan_y_archivo_que_falta(self):
        j = self.json_("pisan.json", [
            {"archivo": str(self.rojo2), "desde": 1, "hasta": 3},
            {"archivo": str(self.rojo1), "desde": 2.5, "hasta": 4}])
        sal = self.dir / "pisan out.mp4"
        r, _ = self.correr(self.base, j, sal)
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("pisan", (r.stdout + r.stderr).lower())
        self.assertFalse(sal.exists())
        self.assertFalse(Path(str(sal) + ".json").exists())
        falta = self.dir / "no existe ñ.mp4"
        j2 = self.json_("falta.json", [{"archivo": str(falta), "desde": 1,
                                        "hasta": 3}])
        sal2 = self.dir / "falta out.mp4"
        r2, _ = self.correr(self.base, j2, sal2)
        self.assertEqual(r2.returncode, 1, r2.stdout + r2.stderr)
        self.assertIn("no existe", (r2.stdout + r2.stderr).lower())
        self.assertFalse(sal2.exists())
        self.assertFalse(Path(str(sal2) + ".json").exists())

    def test_6_video_sin_audio(self):
        j = self.json_("mudo.json", [{"archivo": str(self.rojo2), "desde": 1,
                                      "hasta": 3, "entrada": "corte",
                                      "salida": "corte"}])
        r, sal = self.correr(self.mudo, j, self.dir / "mudo out.mp4")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(contar(sal), 180)
        pistas = json.loads(subprocess.run(
            ["ffprobe", "-v", "error", "-show_entries", "stream=codec_type",
             "-of", "json", str(sal)], capture_output=True, text=True,
            encoding="utf-8", errors="replace").stdout)["streams"]
        self.assertEqual([p["codec_type"] for p in pistas], ["video"])

    def test_7_rutas_con_espacios_tilde_y_ñ(self):
        j = self.json_("cortes ñ.json", [{"archivo": str(self.rojo2), "desde": 1,
                                          "hasta": 3, "entrada": "corte",
                                          "salida": "corte"}])
        r, sal = self.correr(self.base, j, self.dir / "salida con ñ.mp4")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertTrue(sal.exists())
        self.assertTrue(Path(str(sal) + ".json").exists())
        self.assertEqual(contar(sal), 180)

    def test_8_zoom_barrido_desenfoque(self):
        for tipo in ("zoom", "barrido", "desenfoque"):
            with self.subTest(tipo=tipo):
                j = self.json_(f"{tipo}.json", [{"archivo": str(self.rojo2),
                                                 "desde": 1, "hasta": 3,
                                                 "entrada": tipo,
                                                 "salida": tipo}])
                r, sal = self.correr(self.base, j, self.dir / f"{tipo} out.mp4")
                self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
                self.assertEqual(contar(sal), 180)
                self.es_rojo(medio(sal, 2))

    def test_10_cuenta_de_cuadros_de_la_pista(self):
        # contenedor (audio 3 s) más largo que la pista de video (60 cuadros) y el
        # último clip llega hasta el final del contenedor: la salida no puede pasar de 60
        base = self.dir / "base audio largo.mp4"
        ffmpeg(["-f", "lavfi", "-i", "testsrc2=size=1080x1920:rate=30:duration=2",
                "-f", "lavfi", "-i", "sine=frequency=440:sample_rate=48000:duration=3",
                "-c:v", "libx264", "-preset", "ultrafast", "-crf", "18",
                "-pix_fmt", "yuv420p", "-c:a", "aac", str(base)])
        j = self.json_("fin.json", [{"archivo": str(self.rojo1), "desde": 2,
                                     "hasta": 3, "entrada": "corte", "salida": "corte"}])
        r, sal = self.correr(base, j, self.dir / "fin out.mp4")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(contar(sal), 60)

    def test_9_idempotente(self):
        j = self.json_("idem.json", [{"archivo": str(self.rojo2), "desde": 1,
                                      "hasta": 3, "entrada": "zoom",
                                      "salida": "zoom"}])
        sal = self.dir / "idem out.mp4"
        r1, _ = self.correr(self.base, j, sal)
        self.assertEqual(r1.returncode, 0, r1.stdout + r1.stderr)
        d1 = json.loads(Path(str(sal) + ".json").read_text(encoding="utf-8"))
        c1 = contar(sal)
        r2, _ = self.correr(self.base, j, sal)
        self.assertEqual(r2.returncode, 0, r2.stdout + r2.stderr)
        d2 = json.loads(Path(str(sal) + ".json").read_text(encoding="utf-8"))
        self.assertEqual(c1, contar(sal))
        d1.pop("segundos_render")
        d2.pop("segundos_render")
        self.assertEqual(d1, d2)


if __name__ == "__main__":
    unittest.main()
