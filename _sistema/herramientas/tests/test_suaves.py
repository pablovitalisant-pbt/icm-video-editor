"""Tests de suaves.py (S-005). La lógica (picos, graduales, transcripción) se prueba con
`puntajes.csv` y `eventos.json` armados a mano a 30 fps; los cuadros y las hojas, con un
video sintético de FFmpeg. Nunca videos reales de Pablo.
"""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
SCRIPT = RAIZ / "suaves.py"
EVENTOS = RAIZ / "eventos.py"


def ffmpeg(args, cwd):
    r = subprocess.run(
        ["ffmpeg", "-y", "-v", "error"] + args,
        cwd=cwd, capture_output=True, text=True, encoding="utf-8", errors="replace",
    )
    if r.returncode != 0:
        raise RuntimeError("ffmpeg falló: " + r.stderr)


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

    def arma(self, nombre, puntajes, eventos=None, umbral=4.0):
        """Carpeta de eventos.py a mano: 30 fps (t = i/30), una fila por cuadro."""
        carpeta = self.dir / nombre
        carpeta.mkdir(parents=True, exist_ok=True)
        filas = ["t_s,puntaje"] + [f"{i / 30:.6f},{p}" for i, p in enumerate(puntajes)]
        (carpeta / "puntajes.csv").write_text("\n".join(filas) + "\n", encoding="utf-8")
        (carpeta / "eventos.json").write_text(
            json.dumps({"umbral": umbral, "eventos": eventos or [], "quietos": []}),
            encoding="utf-8")
        return carpeta

    def corre(self, carpeta, *extra):
        r = subprocess.run(
            [sys.executable, str(SCRIPT), str(self.video), str(carpeta), *extra],
            capture_output=True, text=True, encoding="utf-8", errors="replace")
        json_ = carpeta / "suaves.json"
        datos = json.loads(json_.read_text(encoding="utf-8")) if json_.exists() else None
        return r, datos


class TestSuaves(Base):

    def test_1_pico_aislado(self):
        p = [0.1] * 30
        p[10] = 2.5
        r, j = self.corre(self.arma("t1a", p))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual([c["tipo"] for c in j["suaves"]], ["pico"], j["suaves"])
        self.assertAlmostEqual(j["suaves"][0]["t"], 10 / 30, places=4)
        self.assertEqual(j["resumen"], {"n": 1, "n_picos": 1, "n_graduales": 0})
        # Un vecino de 1,0 ya no es "mucho menor" que 2,5 (0,35 × 2,5 = 0,875) → no hay pico.
        p2 = [0.1] * 30
        p2[9], p2[10] = 1.0, 2.5
        r2, j2 = self.corre(self.arma("t1b", p2))
        self.assertEqual(r2.returncode, 0, r2.stderr)
        self.assertEqual(j2["suaves"], [])

    def test_2_pico_cerca_de_un_evento(self):
        p = [0.1] * 30
        p[10] = 2.5  # t = 0,3333 s
        r, j = self.corre(self.arma("t2", p, eventos=[{"n": 1, "inicio_s": 0.1}]))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(j["suaves"], [], "a 0,23 s del evento, no es candidato")

    def test_3_graduales_no_se_solapan(self):
        p = [0.0] * 40
        p[:30] = [0.6] * 30  # dos rampas de 15 cuadros; ventana = round(0,5 × 30) = 15
        r, j = self.corre(self.arma("t3", p))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual([c["tipo"] for c in j["suaves"]], ["gradual", "gradual"], j["suaves"])
        primero, segundo = j["suaves"]
        self.assertAlmostEqual(primero["t"], 0.0, places=4)
        self.assertAlmostEqual(primero["t_fin"], 14 / 30, places=4)
        self.assertAlmostEqual(primero["suma"], 9.0, places=3)
        self.assertAlmostEqual(segundo["t"], 15 / 30, places=4)
        self.assertGreaterEqual(segundo["t"], primero["t_fin"], "no se solapan")
        self.assertEqual(j["resumen"], {"n": 2, "n_picos": 0, "n_graduales": 2})

    def test_4_cuadro_sobre_el_umbral_rompe_la_ventana(self):
        p = [0.0] * 40
        p[10:25] = [0.6] * 15
        p[17] = 5.0  # ≥ umbral: ninguna ventana con este cuadro es gradual
        r, j = self.corre(self.arma("t4", p))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(j["resumen"]["n_graduales"], 0, j["suaves"])
        self.assertEqual(j["suaves"], [])

    def test_5_transcript_anota_palabras(self):
        p = [0.1] * 30
        p[15] = 2.5  # t = 0,5 s
        guion = self.dir / "guion.json"
        guion.write_text(json.dumps({"segments": [{"start": 0.0, "end": 1.0, "text": "x",
            "words": [{"word": "hola", "start": 0.35, "end": 0.45},
                      {"word": "mundo", "start": 0.7, "end": 0.8}]}]},
            ensure_ascii=False), encoding="utf-8")
        r, j = self.corre(self.arma("t5", p), "--transcript", str(guion))
        self.assertEqual(r.returncode, 0, r.stderr)
        c = j["suaves"][0]
        self.assertEqual(c["palabra_antes"], "hola", c)
        self.assertEqual(c["palabra_despues"], "mundo", c)
        self.assertEqual(c["delta_palabra_ms"], -150, c)

    def test_6_humo_con_eventos_y_no_borra_lo_ajeno(self):
        carpeta = self.dir / "t6"
        r = subprocess.run([sys.executable, str(EVENTOS), str(self.video), str(carpeta)],
                           capture_output=True, text=True, encoding="utf-8",
                           errors="replace")
        self.assertEqual(r.returncode, 0, r.stderr)
        eventos_json = (carpeta / "eventos.json").read_bytes()
        ajenos = {p.name for p in (carpeta / "cuadros").iterdir()}
        ajenos |= {p.name for p in (carpeta / "hojas").iterdir()}

        r2, j = self.corre(carpeta)
        self.assertEqual(r2.returncode, 0, r2.stderr)
        self.assertTrue((carpeta / "suaves.json").is_file())
        self.assertEqual(j["resumen"]["n"],
                         j["resumen"]["n_picos"] + j["resumen"]["n_graduales"])
        if j["resumen"]["n"]:
            self.assertTrue((carpeta / "hojas" / "suaves_01.png").is_file(), j["hojas"])
        self.assertEqual((carpeta / "eventos.json").read_bytes(), eventos_json)
        self.assertTrue(ajenos <= {p.name for p in (carpeta / "cuadros").iterdir()}
                        | {p.name for p in (carpeta / "hojas").iterdir()})

        primero = (carpeta / "suaves.json").read_bytes()
        r3, _ = self.corre(carpeta)
        self.assertEqual(r3.returncode, 0, r3.stderr)
        self.assertEqual(primero, (carpeta / "suaves.json").read_bytes(),
                         "correr dos veces no cambia la salida")

    def test_7_cuadros_y_hojas(self):
        p = [0.1] * 30
        p[10] = p[20] = 2.5
        carpeta = self.arma("t7", p)
        r, j = self.corre(carpeta)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(j["resumen"]["n_picos"], 2, j["suaves"])
        for n in (1, 2):
            for sufijo in ("a", "d"):
                cuadro = carpeta / "cuadros" / f"s{n}_{sufijo}.jpg"
                self.assertTrue(cuadro.is_file(), cuadro)
                self.assertGreater(cuadro.stat().st_size, 0)
        hoja = carpeta / "hojas" / "suaves_01.png"
        self.assertTrue(hoja.is_file(), j["hojas"])
        self.assertEqual(j["hojas"], ["hojas/suaves_01.png"])
        from PIL import Image
        with Image.open(hoja) as im:
            # 3 pares por fila = 6 cuadros de 240 px; no caben 4 pares (1920 px).
            self.assertGreaterEqual(im.width, 3 * 2 * 240)
            self.assertLess(im.width, 4 * 2 * 240)

    def test_8_falta_puntajes_csv(self):
        carpeta = self.dir / "t8"
        carpeta.mkdir(parents=True, exist_ok=True)
        (carpeta / "eventos.json").write_text("{}", encoding="utf-8")
        r, j = self.corre(carpeta)
        self.assertEqual(r.returncode, 1)
        self.assertTrue(r.stderr.strip())
        self.assertFalse((carpeta / "suaves.json").exists())


if __name__ == "__main__":
    unittest.main()
