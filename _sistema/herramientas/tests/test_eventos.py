"""Tests de eventos.py (S-003). Medios sintéticos con FFmpeg; nunca videos reales.

Video de prueba: 1 s de testsrc2 + 1 s de color rojo + 1 s de testsrc2, 30 fps, 320x240,
sin audio. El corte a rojo cae en 1,0 s y la vuelta a testsrc2 en 2,0 s.
"""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
SCRIPT = RAIZ / "eventos.py"


def ffmpeg(args, cwd):
    r = subprocess.run(
        ["ffmpeg", "-y", "-v", "error"] + args,
        cwd=cwd, capture_output=True, text=True, encoding="utf-8", errors="replace",
    )
    if r.returncode != 0:
        raise RuntimeError("ffmpeg falló: " + r.stderr)


def corte_al_final(d):
    """3 s de video (testsrc2 2,9 s + rojo 0,1 s) con 3,4 s de audio: el corte a rojo
    cae en los últimos 0,1 s y el contenedor dura más que la pista de video (S-004)."""
    for nombre, filtro, dur in (("f1.mp4", "testsrc2=size=320x240:rate=30", "2.9"),
                                ("f2.mp4", "color=c=red:size=320x240:rate=30", "0.1")):
        ffmpeg(["-f", "lavfi", "-i", filtro, "-t", dur, "-c:v", "libx264",
                "-pix_fmt", "yuv420p", nombre], d)
    (d / "final.txt").write_text("file 'f1.mp4'\nfile 'f2.mp4'\n", encoding="utf-8")
    ffmpeg(["-f", "concat", "-safe", "0", "-i", "final.txt", "-c", "copy", "vf.mp4"], d)
    ffmpeg(["-i", "vf.mp4", "-f", "lavfi", "-t", "3.4", "-i",
            "sine=frequency=440:sample_rate=44100", "-map", "0:v", "-map", "1:a",
            "-c:v", "copy", "-c:a", "aac", "final.mp4"], d)
    return d / "final.mp4"


class Base(unittest.TestCase):
    """Carpeta temporal con espacio, tilde y ñ: el contrato lo exige."""

    @classmethod
    def setUpClass(cls):
        cls.dir = Path(tempfile.mkdtemp(prefix="prueba ~ ñ "))
        d = cls.dir
        for nombre, filtro in (("a.mp4", "testsrc2=size=320x240:rate=30"),
                               ("b.mp4", "color=c=red:size=320x240:rate=30"),
                               ("c.mp4", "testsrc2=size=320x240:rate=30")):
            ffmpeg(["-f", "lavfi", "-i", filtro, "-t", "1", "-c:v", "libx264",
                    "-pix_fmt", "yuv420p", nombre], d)
        (d / "lista.txt").write_text("file 'a.mp4'\nfile 'b.mp4'\nfile 'c.mp4'\n",
                                     encoding="utf-8")
        ffmpeg(["-f", "concat", "-safe", "0", "-i", "lista.txt", "-c", "copy", "v.mp4"], d)
        cls.video = d / "v.mp4"
        cls.transcript = d / "guion.json"
        cls.transcript.write_text(json.dumps({
            "segments": [{"start": 0.0, "end": 2.0, "text": "uno dos tres", "words": [
                {"word": "antes", "start": 0.9, "end": 0.99},
                {"word": "despues", "start": 1.05, "end": 1.2},
                {"word": "sin_tiempo", "end": 1.5},
            ]}]}, ensure_ascii=False), encoding="utf-8")

    def corre(self, salida, *extra, video=None):
        carpeta = self.dir / salida
        r = subprocess.run(
            [sys.executable, str(SCRIPT), str(video or self.video), str(carpeta), *extra],
            capture_output=True, text=True, encoding="utf-8", errors="replace",
        )
        json_ = carpeta / "eventos.json"
        datos = json.loads(json_.read_text(encoding="utf-8")) if json_.exists() else None
        return r, datos, carpeta


class TestEventos(Base):

    def test_1_eventos_y_tramo_quieto(self):
        r, j, _ = self.corre("t1")
        self.assertEqual(r.returncode, 0, r.stderr)
        inicios = [e["inicio_s"] for e in j["eventos"]]
        self.assertEqual(len(j["eventos"]), 2, inicios)
        self.assertAlmostEqual(inicios[0], 1.0, delta=0.1)
        self.assertAlmostEqual(inicios[1], 2.0, delta=0.1)
        for e in j["eventos"]:
            self.assertEqual(e["clase"], "corte", e)
            self.assertEqual(e["n_cuadros"], 1, e)
            self.assertGreaterEqual(e["pico"], j["umbral"])
        quietos = [q for q in j["quietos"] if 0.9 <= q["inicio_s"] <= 1.1]
        self.assertEqual(len(quietos), 1, j["quietos"])
        self.assertAlmostEqual(quietos[0]["fin_s"], 2.0, delta=0.1)
        self.assertGreaterEqual(quietos[0]["dur_s"], 0.8)
        self.assertEqual(j["resumen"]["n_cortes"], 2)
        self.assertEqual(j["resumen"]["n_quietos"], len(j["quietos"]))

    def test_2_desde_hasta_conservan_tiempos_del_video(self):
        r, j, _ = self.corre("t2", "--desde", "0.5", "--hasta", "3")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(j["desde"], 0.5)
        self.assertEqual(j["hasta"], 3.0)
        inicios = [e["inicio_s"] for e in j["eventos"]]
        self.assertAlmostEqual(inicios[0], 1.0, delta=0.1, msg=inicios)
        self.assertAlmostEqual(inicios[1], 2.0, delta=0.1, msg=inicios)

    def test_3_transcript_anota_palabras(self):
        r, j, _ = self.corre("t3", "--transcript", str(self.transcript))
        self.assertEqual(r.returncode, 0, r.stderr)
        e = j["eventos"][0]
        self.assertAlmostEqual(e["inicio_s"], 1.0, delta=0.1)
        self.assertEqual(e["palabra_antes"], "antes", e)
        self.assertEqual(e["palabra_despues"], "despues", e)
        self.assertEqual(e["delta_palabra_ms"], 50, e)
        self.assertIsInstance(e["delta_palabra_ms"], int)
        # El evento de ~2,0 s: la última palabra antes es la de 1,05 s; no hay después.
        self.assertEqual(j["eventos"][1]["palabra_antes"], "despues", j["eventos"][1])
        self.assertIsNone(j["eventos"][1]["palabra_despues"], j["eventos"][1])

    def test_4_hojas_y_cuadros(self):
        r, j, carpeta = self.corre("t4", "--ancho", "320")
        self.assertEqual(r.returncode, 0, r.stderr)
        n_eventos = len(j["eventos"])
        for n in range(1, n_eventos + 1):
            for sufijo in ("a", "d"):
                cuadro = carpeta / "cuadros" / f"e{n}_{sufijo}.jpg"
                self.assertTrue(cuadro.is_file(), cuadro)
                self.assertGreater(cuadro.stat().st_size, 0)
        hoja = carpeta / "hojas" / "eventos_01.png"
        self.assertTrue(hoja.is_file(), j["hojas"])
        self.assertEqual(j["hojas"], ["hojas/eventos_01.png"])
        from PIL import Image
        with Image.open(hoja) as im:
            # 3 pares por fila = 6 cuadros de 240 px; no caben 4 pares (1920 px).
            self.assertGreaterEqual(im.width, 3 * 2 * 240)
            self.assertLess(im.width, 4 * 2 * 240)

    def test_5_video_inexistente(self):
        r, j, carpeta = self.corre("t5", video=self.dir / "no-existe.mp4")
        self.assertEqual(r.returncode, 1)
        self.assertTrue(r.stderr.strip())
        self.assertFalse((carpeta / "eventos.json").exists())

    def test_6_dos_corridas_iguales(self):
        r1, _, carpeta = self.corre("t6")
        self.assertEqual(r1.returncode, 0, r1.stderr)
        json_primero = (carpeta / "eventos.json").read_bytes()
        n_cuadros = len(list((carpeta / "cuadros").iterdir()))
        r2, _, _ = self.corre("t6")
        self.assertEqual(r2.returncode, 0, r2.stderr)
        self.assertEqual(json_primero, (carpeta / "eventos.json").read_bytes())
        self.assertEqual(n_cuadros, len(list((carpeta / "cuadros").iterdir())))

    def test_7_puntajes_una_fila_por_cuadro(self):
        r, j, carpeta = self.corre("t7")
        self.assertEqual(r.returncode, 0, r.stderr)
        filas = (carpeta / "puntajes.csv").read_text(encoding="utf-8").splitlines()
        self.assertEqual(filas[0], "t_s,puntaje")
        self.assertEqual(len(filas) - 1, j["n_cuadros_medidos"])
        self.assertAlmostEqual(j["n_cuadros_medidos"], 90, delta=5)
        tiempos = [float(f.split(",")[0]) for f in filas[1:]]
        self.assertEqual(tiempos, sorted(tiempos))
        self.assertEqual(r.stdout.strip(),
                         f"OK {len(j['eventos'])} eventos, {len(j['quietos'])} "
                         f"tramos quietos -> {carpeta / 'eventos.json'}")
    def test_8_corte_en_el_final_del_video(self):
        """El último evento cae en los últimos 0,1 s: el cuadro 'después' se pide más allá
        del último cuadro real de la pista de video y FFmpeg no saca nada."""
        video = corte_al_final(self.dir)
        r, j, carpeta = self.corre("t8", video=video)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertGreater(j["hasta"], 3.2, "el contenedor dura más que el video")
        ultimo = j["eventos"][-1]
        self.assertGreater(ultimo["inicio_s"], 2.8, j["eventos"])
        cuadros = sorted(p.name for p in (carpeta / "cuadros").iterdir())
        self.assertIn(f"e{ultimo['n']}_d.jpg", cuadros, cuadros)

    def test_9_salida_con_ruta_relativa(self):
        """El comando documentado usa rutas relativas; ffmpeg corre con cwd = carpeta de
        salida, así que la carpeta tiene que ir resuelta."""
        r = subprocess.run(
            [sys.executable, str(SCRIPT), "v.mp4", "t9"],
            cwd=self.dir, capture_output=True, text=True, encoding="utf-8",
            errors="replace")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertTrue((self.dir / "t9" / "eventos.json").is_file())
        self.assertTrue((self.dir / "t9" / "cuadros" / "e1_a.jpg").is_file())


if __name__ == "__main__":
    unittest.main()
