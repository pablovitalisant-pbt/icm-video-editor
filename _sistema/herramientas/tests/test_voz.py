"""Tests de voz.py (S-007). Los audios son sintéticos (numpy + soundfile) para
controlar el nivel con exactitud: un seno a −20 dBFS sobre ruido a −60 dBFS tiene
que dar 40 dB de diferencia. Nunca audios reales de Pablo.
"""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np
import soundfile as sf

RAIZ = Path(__file__).resolve().parents[1]
SCRIPT = RAIZ / "voz.py"
SR = 16000


def escribe(ruta, datos):
    sf.write(str(ruta), np.asarray(datos, dtype=np.float32), SR)


def ruido(n, dbfs, semilla=7):
    """Ruido uniforme con RMS exactamente `dbfs` dBFS."""
    rms = 10.0 ** (dbfs / 20.0)
    x = np.random.RandomState(semilla).uniform(-0.5, 0.5, n)
    return x * (rms / np.std(x))


def guion(palabras):
    """[(start, end)] -> transcripción con la forma real de WhisperX (dicts)."""
    palabras = [{"word": f"w{i}", "start": a, "end": b}
                for i, (a, b) in enumerate(palabras)]
    return {"segments": [{"start": palabras[0]["start"] if palabras else 0.0,
                          "end": palabras[-1]["end"] if palabras else 0.0,
                          "text": "x", "words": palabras}]}


class Base(unittest.TestCase):
    """Carpeta temporal con espacio, tilde y ñ: el contrato lo exige."""

    @classmethod
    def setUpClass(cls):
        cls.dir = Path(tempfile.mkdtemp(prefix="prueba ~ ñ "))

    def corre(self, voz, resto, transcripcion, nombre):
        d = self.dir / nombre
        d.mkdir(parents=True, exist_ok=True)
        escribe(d / "voz.wav", voz)
        escribe(d / "resto.wav", resto)
        (d / "t.json").write_text(json.dumps(transcripcion, ensure_ascii=False),
                                  encoding="utf-8")
        r = subprocess.run([sys.executable, str(SCRIPT), str(d / "voz.wav"),
                            str(d / "resto.wav"), str(d / "t.json"), str(d / "v.json")],
                           capture_output=True, text=True, encoding="utf-8",
                           errors="replace")
        datos = (json.loads((d / "v.json").read_text(encoding="utf-8"))
                 if (d / "v.json").exists() else None)
        return r, datos


class TestVoz(Base):

    def test_1_niveles_tono_y_pausas(self):
        # Seno de 120 Hz con 2 huecos de 1 s. Amplitud a·√3 para que el RMS del
        # archivo entero (4 s de 6 con señal) sea 0,1 = −20 dBFS, justo 40 dB
        # sobre el ruido de fondo a −60 dBFS.
        n = 6 * SR
        t = np.arange(n) / SR
        voz = 0.1 * np.sqrt(3.0) * np.sin(2 * np.pi * 120 * t)
        voz[2 * SR:3 * SR] = 0.0
        voz[4 * SR:5 * SR] = 0.0
        palabras = [(0.0, 0.5), (0.5, 1.0), (1.0, 1.5), (1.5, 2.0),
                    (3.0, 3.5), (3.5, 4.0),
                    (5.0, 5.5), (5.5, 6.0)]
        r, j = self.corre(voz, ruido(n, -60.0), guion(palabras), "t1")
        self.assertEqual(r.returncode, 0, r.stderr)
        # ebur128 sí midió (el valor exacto depende del filtro K, no lo fijo).
        self.assertTrue(-45.0 < j["voz"]["integrado_lufs"] < -5.0, j["voz"])
        self.assertAlmostEqual(j["fondo"]["voz_sobre_fondo_db"], 40.0, delta=3.0,
                               msg=j["fondo"])
        self.assertAlmostEqual(j["fondo"]["resto_en_pausas_dbfs"], -60.0, delta=1.0,
                               msg=j["fondo"])
        self.assertAlmostEqual(j["tono"]["mediana_hz"], 120.0, delta=5.0, msg=j["tono"])
        self.assertEqual(j["pausas"]["n_mas_06"], 2, j["pausas"])
        self.assertEqual(j["pausas"]["n_mas_03"], 2, j["pausas"])
        self.assertEqual(j["habla"]["palabras"], 8, j["habla"])
        self.assertAlmostEqual(j["habla"]["duracion_s"], 6.0, places=1)
        self.assertAlmostEqual(j["habla"]["tiempo_hablando_pct"], 66.7, delta=0.3)
        self.assertAlmostEqual(j["pausas"]["max_s"], 1.0, delta=0.05)

    def test_2_movimiento_del_tono(self):
        # Barrido exponencial de 100 a 200 Hz en 1 s = 12 semitonos por segundo.
        n = SR
        t = np.arange(n) / SR
        voz = 0.1 * np.sin(2 * np.pi * 100 * (2.0 ** t - 1) / np.log(2))
        r, j = self.corre(voz, np.zeros(n), guion([(0.0, 1.0)]), "t2")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertAlmostEqual(j["tono"]["movimiento_st_por_s"], 12.0, delta=2.0,
                               msg=j["tono"])
        self.assertAlmostEqual(j["tono"]["rango_p10_p90_st"], 10.8, delta=2.0,
                               msg=j["tono"])

    def test_3_sin_pausas_largas(self):
        n = 3 * SR
        t = np.arange(n) / SR
        voz = 0.1 * np.sin(2 * np.pi * 150 * t)
        palabras = [(i * 0.5, i * 0.5 + 0.5) for i in range(6)]
        r, j = self.corre(voz, ruido(n, -60.0), guion(palabras), "t3")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIsNone(j["fondo"]["resto_en_pausas_dbfs"], j["fondo"])
        self.assertIsNone(j["fondo"]["voz_sobre_fondo_db"], j["fondo"])
        self.assertEqual(j["pausas"]["n_mas_06"], 0, j["pausas"])

    def test_4_palabra_sin_start_se_ignora(self):
        n = 2 * SR
        t = np.arange(n) / SR
        voz = 0.1 * np.sin(2 * np.pi * 130 * t)
        palabras = [{"word": "a", "start": 0.0, "end": 0.4},
                    {"word": "sin-tiempo"},
                    {"word": "b", "start": 1.0, "end": 1.4}]
        r, j = self.corre(voz, ruido(n, -60.0),
                          {"segments": [{"start": 0.0, "end": 1.4, "text": "x",
                                         "words": palabras}]}, "t4")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(j["habla"]["palabras"], 2, j["habla"])
        self.assertAlmostEqual(j["pausas"]["max_s"], 0.6, delta=0.05, msg=j["pausas"])

    def test_5_archivo_inexistente(self):
        d = self.dir / "t5"
        d.mkdir(parents=True, exist_ok=True)
        r = subprocess.run([sys.executable, str(SCRIPT), str(d / "no-existe.wav"),
                            str(d / "tampoco.wav"), str(d / "t.json"),
                            str(d / "v.json")],
                           capture_output=True, text=True, encoding="utf-8",
                           errors="replace")
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertTrue(r.stderr.strip(), "el error va por stderr")
        self.assertFalse((d / "v.json").exists(), "no se escribe JSON al fallar")

    def test_6_voz_sin_tono_no_rompe(self):
        # Riesgo del contrato: voz sin cuadros con tono -> todo null en tono.
        n = 2 * SR
        r, j = self.corre(np.zeros(n), ruido(n, -60.0), guion([(0.0, 1.0)]), "t6")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(j["tono"], {"mediana_hz": None, "rango_p10_p90_st": None,
                                     "movimiento_st_por_s": None}, j["tono"])


    def test_7_estereo_y_mono_dan_lo_mismo(self):
        # Riesgo del contrato: estéreo o mono. El mismo seno en los 2 canales
        # tiene que medir igual que en uno solo.
        n = 3 * SR
        t = np.arange(n) / SR
        seno = 0.1 * np.sin(2 * np.pi * 110 * t)
        palabras = [(0.0, 1.0), (1.5, 2.5)]
        d = self.dir / "t7"
        d.mkdir(parents=True, exist_ok=True)
        escribe(d / "mono.wav", seno)
        escribe(d / "estereo.wav", np.stack([seno, seno], axis=1))
        escribe(d / "resto.wav", ruido(n, -60.0))
        (d / "t.json").write_text(json.dumps(guion(palabras)), encoding="utf-8")
        salidas = []
        for nombre in ("mono", "estereo"):
            r = subprocess.run([sys.executable, str(SCRIPT), str(d / f"{nombre}.wav"),
                                str(d / "resto.wav"), str(d / "t.json"),
                                str(d / f"{nombre}.json")],
                               capture_output=True, text=True, encoding="utf-8",
                               errors="replace")
            self.assertEqual(r.returncode, 0, r.stderr)
            salidas.append(json.loads((d / f"{nombre}.json").read_text(encoding="utf-8")))
        mono, estereo = salidas
        self.assertEqual(mono["fondo"], estereo["fondo"], "el estéreo se promedia a mono")
        self.assertEqual(mono["tono"], estereo["tono"])
        self.assertEqual(mono["pausas"], estereo["pausas"])


if __name__ == "__main__":
    unittest.main()
