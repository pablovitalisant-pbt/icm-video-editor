"""Tests de sfx_kit.py (S-031). El kit se sintetiza (numpy + soundfile): se corre el
script en una carpeta temporal con espacio, tilde y ñ y se miden los WAV que produce
(formato, duración, banda por FFT, pico, corriente continua, picos de los tics). Nunca
se usa audio real de Pablo.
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
SCRIPT = RAIZ / "sfx_kit.py"

SR = 48000
SEMILLA = 7
NOMBRES = ["golpe_grave", "drop", "ping", "click", "tics", "whoosh", "cierre"]
SIN_FUNDIDO = {"click", "tics"}          # son clics a propósito
DURACIONES = {                            # min, max en segundos
    "golpe_grave": (0.25, 0.45), "drop": (2.3, 3.1), "ping": (0.15, 0.35),
    "click": (0.0, 0.01), "tics": (0.9, 1.1), "whoosh": (0.25, 0.5),
    "cierre": (0.2, 0.35),
}


def corre(carpeta, *extra):
    return subprocess.run(
        [sys.executable, str(SCRIPT), str(carpeta), *extra],
        capture_output=True, text=True, encoding="utf-8", errors="replace")


def onda(carpeta, nombre):
    """La señal del WAV como float mono + su info."""
    ruta = carpeta / f"{nombre}.wav"
    info = sf.info(str(ruta))
    x, _ = sf.read(str(ruta), always_2d=True)
    return x[:, 0], info


def potencia(x, sr=SR):
    """Potencia por frecuencia (FFT con ventana) y las frecuencias."""
    p = np.abs(np.fft.rfft(x * np.hanning(len(x)))) ** 2
    return p, np.fft.rfftfreq(len(x), 1 / sr)


def fraccion_bajo(x, hz):
    p, f = potencia(x)
    return p[f < hz].sum() / p.sum() if p.sum() else 0.0


def hz_pico(x):
    p, f = potencia(x)
    return float(f[np.argmax(p)])


def centroide(x):
    p, f = potencia(x)
    return float((p * f).sum() / p.sum())


def dbfs(valor):
    return -np.inf if valor <= 0 else float(20 * np.log10(valor))


def cuento_picos(x, distancia_s=0.03, umbral_rel=0.15):
    """Cuenta picos separados: envuelve, toma el máximo, borra ±distancia y repite."""
    env = np.abs(x)
    ancho = max(1, int(0.003 * SR))
    env = np.convolve(env, np.ones(ancho) / ancho, mode="same")
    d = int(distancia_s * SR)
    umbral, picos, copia = umbral_rel * env.max(), [], env.copy()
    while copia.max() >= umbral:
        i = int(np.argmax(copia))
        picos.append(i)
        copia[max(0, i - d):i + d + 1] = 0
    return sorted(picos)


class Base(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.dir = Path(tempfile.mkdtemp(prefix="prueba ~ ñ "))
        r = corre(cls.dir / "kit", "--semilla", str(SEMILLA))
        assert r.returncode == 0, r.stderr
        cls.carpeta = cls.dir / "kit"
        cls.kit = json.loads((cls.carpeta / "kit.json").read_text(encoding="utf-8"))


class TestSfxKit(Base):

    def test_1_archivos_formato_duracion(self):
        for nombre in NOMBRES:
            with self.subTest(nombre):
                x, info = onda(self.carpeta, nombre)
                self.assertEqual(info.samplerate, SR, nombre)
                self.assertEqual(info.channels, 1, nombre)
                self.assertEqual(info.subtype, "PCM_24", nombre)
                minimo, maximo = DURACIONES[nombre]
                self.assertGreaterEqual(info.duration, minimo, nombre)
                self.assertLessEqual(info.duration, maximo, nombre)
                self.assertGreater(len(x), 0, nombre)

    def test_2_bandas(self):
        g, _ = onda(self.carpeta, "golpe_grave")
        self.assertGreater(fraccion_bajo(g, 150), 0.80, "golpe grave: energía bajo 150 Hz")

        p, _ = onda(self.carpeta, "ping")
        self.assertGreaterEqual(hz_pico(p), 1000, "ping: pico de frecuencia")
        self.assertLessEqual(hz_pico(p), 5000, "ping: pico de frecuencia")

        w, _ = onda(self.carpeta, "whoosh")
        self.assertGreater(1 - fraccion_bajo(w, 800), 0.60, "whoosh: energía sobre 800 Hz")

        d, _ = onda(self.carpeta, "drop")
        n = len(d)
        self.assertGreater(centroide(d[:int(0.2 * n)]), centroide(d[int(0.5 * n):]),
                           "drop: cae de agudo a grave")

    def test_3_tics(self):
        t, _ = onda(self.carpeta, "tics")
        self.assertGreaterEqual(len(cuento_picos(t)), 10)
        self.assertLessEqual(len(cuento_picos(t)), 14)

    def test_4_nivel_corriente_continua_y_final(self):
        for nombre in NOMBRES:
            with self.subTest(nombre):
                x, _ = onda(self.carpeta, nombre)
                self.assertAlmostEqual(dbfs(np.abs(x).max()), -3.0, delta=0.1, msg=nombre)
                self.assertLess(abs(float(x.mean())), 0.001, nombre)
                if nombre not in SIN_FUNDIDO:
                    final = np.abs(x[-int(0.005 * SR):]).max()
                    self.assertLess(dbfs(final), -40.0, f"{nombre}: clic al final")

    def test_5_semilla_y_kit_json(self):
        otra = self.dir / "kit2"
        r = corre(otra, "--semilla", str(SEMILLA))
        self.assertEqual(r.returncode, 0, r.stderr)
        for nombre in NOMBRES:
            self.assertEqual((self.carpeta / f"{nombre}.wav").read_bytes(),
                             (otra / f"{nombre}.wav").read_bytes(), f"{nombre}: no es igual")
        self.assertEqual((self.carpeta / "kit.json").read_bytes(),
                         (otra / "kit.json").read_bytes(), "kit.json no es igual")

        for nombre in NOMBRES:
            with self.subTest(nombre):
                e = self.kit["archivos"][nombre]
                x, info = onda(self.carpeta, nombre)
                self.assertEqual(e["tipo"], nombre)
                self.assertAlmostEqual(e["duracion_s"], info.duration, delta=0.001)
                self.assertAlmostEqual(e["pico_dbfs"], dbfs(np.abs(x).max()), delta=0.1)
                self.assertEqual(len(e["banda_hz"]), 2)
                self.assertTrue(e["descripcion"].strip())


if __name__ == "__main__":
    unittest.main()
