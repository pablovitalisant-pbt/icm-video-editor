"""Tests de qa_cara.py (S-046): ningún gráfico tapa la cara (B11).

La medición es pura (cuadros numpy) y no necesita medios. El humo de punta a punta
renderiza la demo de Montaje dos veces a escala chica (el candidato y, desde qa_cara.py,
el mismo plan con `solo_persona`) y mide con `--cara-fija`. Carpeta temporal con tildes,
ñ y espacios.
"""

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np

RAIZ = Path(__file__).resolve().parents[1]          # _sistema/herramientas
ICM = RAIZ.parents[1]                                # raíz del ICM
REMOTION = RAIZ.parent / "remotion"
QA = RAIZ / "qa_cara.py"
sys.path.insert(0, str(RAIZ))

import qa_cara  # noqa: E402

ESCALA = 0.25
W, H = 270, 480
CARA = (340, 700, 400, 450)  # px de 1080 × 1920; a escala 0.25 cae en y 175-287


def cuadro(base=0, tarjeta=None):
    """Cuadro chico (H × W × 3); `tarjeta` es (x0, y0, x1, y1, color) en px de 1080 × 1920."""
    im = np.full((H, W, 3), base, dtype=np.uint8)
    if tarjeta:
        x0, y0, x1, y1, color = tarjeta
        im[int(y0 * ESCALA) : int(y1 * ESCALA), int(x0 * ESCALA) : int(x1 * ESCALA)] = color
    return im


class TestMedicion(unittest.TestCase):
    def test_4_tapado_sobre_la_cara(self):
        sin = cuadro(0)
        # Tarjeta a lo ancho de y 1000-1100: cruza la cara (y 700-1150) ≈ 22 %.
        sobre = cuadro(0, (0, 1000, 1080, 1100, 255))
        tapado, ok = qa_cara.medir_cuadro(sobre, sin, CARA, ESCALA, 0.03)
        self.assertAlmostEqual(tapado, 0.22, delta=0.04)
        self.assertFalse(ok)
        # Tarjeta en y 1300-1400: no toca la cara.
        fuera = cuadro(0, (0, 1300, 1080, 1400, 255))
        tapado, ok = qa_cara.medir_cuadro(fuera, sin, CARA, ESCALA, 0.03)
        self.assertEqual(tapado, 0.0)
        self.assertTrue(ok)
        # Sin cara: la muestra no cuenta.
        tapado, ok = qa_cara.medir_cuadro(sobre, sin, None, ESCALA, 0.03)
        self.assertIsNone(tapado)
        self.assertIsNone(ok)

    def test_5_tramos(self):
        """Fallas en 1,0 / 1,5 / 2,0 y 4,0 con cada 0,5 → dos tramos: 1,0-2,0 y 4,0-4,0."""
        falla = lambda t: {"t": t, "cara": [0, 0, 10, 10], "tapado": 0.5, "ok": False}
        pasa = lambda t: {"t": t, "cara": [0, 0, 10, 10], "tapado": 0.0, "ok": True}
        muestras = [pasa(0.5), falla(1.0), falla(1.5), falla(2.0), pasa(2.5), pasa(3.0), pasa(3.5), falla(4.0)]
        tramos = qa_cara.tramos_de(muestras, 0.5)
        self.assertEqual([(t["desde"], t["hasta"]) for t in tramos], [(1.0, 2.0), (4.0, 4.0)])
        self.assertEqual([t["max_tapado"] for t in tramos], [0.5, 0.5])

    def test_7_capas_del_tramo(self):
        """`capas_en` nombra el panel y las capas del plan que caen en la ventana."""
        plan = {
            "capas": [{"componente": "FraseClave", "desde_s": 1.0, "hasta_s": 2.0,
                       "props": {"texto": "DUEÑO DEL"}}],
            "paneles": [{"desde_s": 2.5, "hasta_s": 4.0, "capas": []}],
        }
        self.assertEqual(qa_cara.capas_en(plan, 1.2, 1.8), ['FraseClave "DUEÑO DEL"'])
        self.assertEqual(qa_cara.capas_en(plan, 3.0, 3.5), ["panel"])
        self.assertEqual(qa_cara.capas_en(plan, 4.5, 5.0), [])


class DetectorFalso:
    """Un detector con la interfaz de YuNet (`setInputSize` + `detect`) que siempre devuelve
    la misma fila cruda: caja, 5 puntos y confianza, como los devuelve OpenCV."""

    def __init__(self, fila):
        self.fila = np.array([fila], dtype=np.float32)

    def setInputSize(self, _):
        pass

    def detect(self, _):
        return 1, self.fila


class TestRasgos(unittest.TestCase):
    """La zona que se mide son los rasgos, no la caja entera (2ª vuelta, S-046)."""

    # Fila cruda en el cuadro chico 270 × 480 (escala 0,25): caja 85,175 100×112
    # (= 340,700 400×448 en 1080 × 1920), ojos en y 195 y comisuras en y 250.
    FILA = [85, 175, 100, 112, 100, 195, 170, 195, 135, 215, 110, 250, 160, 250, 0.9]

    def test_8_zona_de_rasgos_y_barbilla(self):
        cara, rasgos = qa_cara.cara_y_rasgos(cuadro(0), DetectorFalso(self.FILA), ESCALA)
        self.assertEqual(cara, [340, 700, 400, 448])
        # x de ojos y comisuras (100..170) ± 0,15 × 100; y de los ojos (195) − 0,12 × 112
        # hasta la comisura más baja (250) + 0,06 × 112, todo ×4 a 1080 × 1920.
        self.assertEqual(rasgos, [340, 726, 400, 301])
        sin = cuadro(0)
        # Una tarjeta sobre la boca (dentro de la zona) falla...
        tapado, ok = qa_cara.medir_cuadro(cuadro(0, (0, 980, 1080, 1020, 255)), sin, rasgos,
                                          ESCALA, 0.03)
        self.assertAlmostEqual(tapado, 0.13, delta=0.02)
        self.assertFalse(ok)
        # ...y la que cae solo en la barbilla (dentro de la caja, fuera de los rasgos) pasa.
        tapado, ok = qa_cara.medir_cuadro(cuadro(0, (0, 1040, 1080, 1140, 255)), sin, rasgos,
                                          ESCALA, 0.03)
        self.assertEqual(tapado, 0.0)
        self.assertTrue(ok)

    def test_9_pantalla_completa_no_cuenta(self):
        sin = cuadro(0)
        self.assertTrue(qa_cara.pantalla_completa(cuadro(0, (0, 0, 1080, 1920, 255)), sin))
        self.assertFalse(qa_cara.pantalla_completa(cuadro(0, (0, 980, 1080, 1020, 255)), sin))


class TestCuadrosRgb(unittest.TestCase):
    """S-053: `cuadros_rgb` mide el cuadro que el video muestra en cada `t`, igual que
    `rostro.cuadros` (video de 30 fps: negro, y blanco desde 1,1 s)."""

    @classmethod
    def setUpClass(cls):
        cls.dir = Path(tempfile.mkdtemp(prefix="cuadros rgb ~ ñ "))
        cls.video = cls.dir / "negro y blanco.mp4"
        subprocess.run(
            ["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i",
             "color=c=black:s=64x64:r=30:d=3,"
             "drawbox=enable='gte(t,1.1)':x=0:y=0:w=64:h=64:color=white:t=fill",
             "-c:v", "libx264", "-pix_fmt", "yuv420p", str(cls.video)], check=True)

    def test_4_cada_0_5(self):
        valores = [float(cuadro.mean()) > 128
                   for cuadro in qa_cara.cuadros_rgb(self.video, 0.5, 8, 8)]
        self.assertEqual(valores, [False, False, False, True, True, True])


class TestHumo(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.dir = Path(tempfile.mkdtemp(prefix="qa-cara ~ ñ "))
        pub = cls.dir / "publico ñ"
        pub.mkdir()
        subprocess.run(
            ["ffmpeg", "-y", "-v", "error", "-f", "lavfi",
             "-i", "testsrc2=size=1080x1920:rate=30:duration=6",
             "-c:v", "libx264", "-pix_fmt", "yuv420p", str(pub / "corte.mp4")],
            check=True,
        )
        shutil.copytree(ICM / "marcas" / "servicios-digitales-pbt", pub, dirs_exist_ok=True)
        cls.pub = pub
        plan = json.loads((REMOTION / "props" / "demo-montaje.json").read_text(encoding="utf-8"))
        plan["estilo"] = json.loads((REMOTION / "tests" / "estilos" / "texto.json").read_text(encoding="utf-8"))
        cls.plan = cls.dir / "plan.json"
        cls.plan.write_text(json.dumps(plan, ensure_ascii=False), encoding="utf-8")
        # El candidato: la demo de Montaje renderizada chica, con sus gráficos.
        cls.candidato = cls.dir / "candidato.mp4"
        r = subprocess.run(
            ["cmd", "/c", "npx", "remotion", "render", "Montaje", str(cls.candidato),
             "--props=" + str(cls.plan), "--public-dir=" + str(pub), "--scale=%s" % ESCALA],
            cwd=str(REMOTION), capture_output=True, text=True, encoding="utf-8",
            errors="replace", timeout=900,
        )
        assert r.returncode == 0, (r.stdout or "")[-3000:] + (r.stderr or "")[-3000:]

    def test_6_humo_de_punta_a_punta(self):
        salida = self.dir / "qa.json"
        r = subprocess.run(
            [sys.executable, str(QA), str(self.candidato), str(self.plan), str(self.pub),
             str(salida), "--cada", "1", "--cara-fija", "340,700,400,450", "--escala", str(ESCALA)],
            capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=900,
        )
        self.assertIn(r.returncode, (0, 1), r.stdout + r.stderr)
        j = json.loads(salida.read_text(encoding="utf-8"))
        self.assertEqual(j["candidato"], str(self.candidato))
        self.assertEqual(j["cada_s"], 1.0)
        self.assertEqual(j["escala"], ESCALA)
        self.assertEqual(len(j["muestras"]), 6)
        for m in j["muestras"]:
            self.assertEqual(m["cara"], [340, 700, 400, 450])
            if m["pantalla_completa"]:
                # El Lienzo de la demo ocupa la pantalla entera: no cuenta como "tapa la cara".
                self.assertIsNone(m["tapado"])
            else:
                self.assertIsNotNone(m["tapado"])
        self.assertEqual(j["ok"], r.returncode == 0)
        self.assertEqual(bool(j["tramos"]), not j["ok"])
        # La demo tiene gráficos tapando la cara a 340,700-740,1150: hay tramos y el <salida>
        # .solo-persona.mp4 se escribió.
        self.assertTrue(Path(str(salida) + ".solo-persona.mp4").is_file())
        self.assertTrue(Path(str(salida) + ".solo-persona.json").is_file())
        if j["tramos"]:
            self.assertTrue(any(":" in l for l in r.stdout.strip().splitlines()))


if __name__ == "__main__":
    unittest.main()
