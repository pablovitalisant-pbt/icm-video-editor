"""Tests de sfx.py (S-006). Audio sintético con numpy + soundfile (nunca audio real de
Pablo), en una carpeta temporal con espacio, tilde y ñ. La lógica se prueba con sonidos
construidos a mano: un golpe grave, un click agudo, dos golpes juntos, y eventos y
palabras armados a mano.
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
SCRIPT = RAIZ / "sfx.py"

SR, DUR = 44100, 5.0     # 100 ventanas de 50 ms
GOLPE_S, CLICK_S = 2.0, 3.0


def ruido_muy_bajo(n, semilla):
    """Piso de ruido ancho, ~ -60 dBFS (el "silencio" de una pista sin voz)."""
    rng = np.random.default_rng(semilla)
    blanco = rng.standard_normal(n)
    rosa = np.cumsum(blanco - blanco.mean())
    return (rosa / np.abs(rosa).max() * 10 ** (-60 / 20)).astype("float32")


def golpe(segundos=0.3, hz=60.0, amp=0.5):
    """Seno grave con caída exponencial: un impacto de batería."""
    t = np.arange(int(segundos * SR)) / SR
    return (amp * np.sin(2 * np.pi * hz * t) * np.exp(-t / 0.08)).astype("float32")


def click(segundos=0.005, corte_hz=4000.0, amp=0.8, semilla=3):
    """Burst de 5 ms de ruido filtrado por encima de `corte_hz`: un tic agudo."""
    n = int(segundos * SR)
    rng = np.random.default_rng(semilla)
    espectro = np.fft.rfft(rng.standard_normal(n))
    espectro[np.fft.rfftfreq(n, 1 / SR) < corte_hz] = 0
    crudo = np.fft.irfft(espectro, n) * np.hanning(n)
    return (crudo / np.abs(crudo).max() * amp).astype("float32")


def escribo(ruta, onda, canales=1):
    """float32 a WAV; con 2 canales, la misma señal duplicada (estéreo)."""
    datos = onda if canales == 1 else np.stack([onda, onda], axis=1)
    sf.write(str(ruta), datos, SR, subtype="FLOAT")


class Base(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.dir = Path(tempfile.mkdtemp(prefix="prueba ~ ñ "))
        d = cls.dir

        # 1 y 3: piso de ruido + golpe(s) grave(s). Estéreo: la pista "resto" de Demucs
        # puede venir en estéreo aunque el audio de origen sea mono.
        base = ruido_muy_bajo(int(DUR * SR), 7)
        g = golpe()
        onda = base.copy()
        onda[int(GOLPE_S * SR):int(GOLPE_S * SR) + len(g)] += g
        escribo(d / "grave.wav", onda, canales=2)

        # 3: un segundo golpe 0,2 s después (menos de los 0,3 s que salta S-006).
        doble = base.copy()
        for t in (GOLPE_S, GOLPE_S + 0.2):
            doble[int(t * SR):int(t * SR) + len(g)] += g
        escribo(d / "doble.wav", doble, canales=2)

        # 2: piso de ruido + click agudo. Mono: hay que aceptar también una sola pista.
        c = click()
        agudo = base.copy()
        agudo[int(CLICK_S * SR):int(CLICK_S * SR) + len(c)] += c
        escribo(d / "agudo.wav", agudo)

    def corre(self, wav, carpeta, *extra):
        r = subprocess.run(
            [sys.executable, str(SCRIPT), str(wav), str(carpeta), *extra],
            capture_output=True, text=True, encoding="utf-8", errors="replace")
        json_ = carpeta / "sfx.json"
        datos = json.loads(json_.read_text(encoding="utf-8")) if json_.exists() else None
        return r, datos

    def eventos(self, nombre, inicio_s):
        """Carpeta mínima de eventos.py con un solo evento visual."""
        carpeta = self.dir / nombre
        carpeta.mkdir(parents=True, exist_ok=True)
        (carpeta / "eventos.json").write_text(
            json.dumps({"umbral": 4.0, "eventos": [
                {"n": 1, "inicio_s": inicio_s, "fin_s": inicio_s, "clase": "corte"}]}),
            encoding="utf-8")
        return carpeta


class TestSfx(Base):

    def test_1_golpe_grave(self):
        r, j = self.corre(self.dir / "grave.wav", self.dir / "t1")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual([s["banda"] for s in j["sonidos"]], ["sub"], j["sonidos"])
        self.assertAlmostEqual(j["sonidos"][0]["pico_s"], GOLPE_S, places=2)
        self.assertGreaterEqual(j["sonidos"][0]["inicio_s"], 1.9)
        self.assertLessEqual(j["sonidos"][0]["inicio_s"], 2.05)
        self.assertEqual(j["resumen"]["n"], 1)
        self.assertIn("OK 1 sonidos", r.stdout)

    def test_2_click_agudo(self):
        r, j = self.corre(self.dir / "agudo.wav", self.dir / "t2")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual([s["banda"] for s in j["sonidos"]], ["agudo"], j["sonidos"])
        self.assertAlmostEqual(j["sonidos"][0]["inicio_s"], CLICK_S, places=2)

    def test_3_dos_golpes_juntos_son_uno(self):
        r, j = self.corre(self.dir / "doble.wav", self.dir / "t3")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(len(j["sonidos"]), 1, j["sonidos"])

    def test_4_evento_visual_cercano(self):
        r, j = self.corre(self.dir / "grave.wav", self.dir / "t4a",
                          "--eventos", str(self.eventos("ev_cerca", 2.05)))
        self.assertEqual(r.returncode, 0, r.stderr)
        s = j["sonidos"][0]
        self.assertTrue(50 <= s["delta_evento_ms"] <= 150, s)
        self.assertEqual(s["evento_cercano"]["origen"], "evento")
        self.assertEqual(s["evento_cercano"]["n"], 1)

        r2, j2 = self.corre(self.dir / "grave.wav", self.dir / "t4b",
                            "--eventos", str(self.eventos("ev_lejos", 0.5)))
        self.assertEqual(r2.returncode, 0, r2.stderr)
        self.assertIsNone(j2["sonidos"][0]["delta_evento_ms"], j2["sonidos"][0])

    def test_5_palabras(self):
        guion = self.dir / "guion.json"
        guion.write_text(json.dumps({"segments": [{"start": 1.5, "end": 3.0, "text": "x",
            "words": [{"word": "antes", "start": 1.8, "end": 1.9},
                      {"word": "mundo", "start": 2.6, "end": 2.7}]}]},
            ensure_ascii=False), encoding="utf-8")
        r, j = self.corre(self.dir / "grave.wav", self.dir / "t5",
                          "--transcript", str(guion))
        self.assertEqual(r.returncode, 0, r.stderr)
        s = j["sonidos"][0]
        self.assertEqual(s["palabra_antes"], "antes", s)
        self.assertEqual(s["palabra_despues"], "mundo", s)
        self.assertEqual(s["delta_palabra_ms"],
                         round((1.8 - s["inicio_s"]) * 1000), s)

    def test_6_hoja_e_idempotencia(self):
        carpeta = self.dir / "t6"
        r, j = self.corre(self.dir / "grave.wav", carpeta)
        self.assertEqual(r.returncode, 0, r.stderr)
        hoja = carpeta / "hojas" / "sfx_01.png"
        self.assertTrue(hoja.is_file(), j["hojas"])
        self.assertEqual(j["hojas"], ["hojas/sfx_01.png"])
        self.assertGreater(hoja.stat().st_size, 0)
        primero = (carpeta / "sfx.json").read_bytes()

        r2, _ = self.corre(self.dir / "grave.wav", carpeta)
        self.assertEqual(r2.returncode, 0, r2.stderr)
        self.assertEqual(primero, (carpeta / "sfx.json").read_bytes(),
                         "correr dos veces no cambia la salida")

    def test_7_archivo_inexistente(self):
        carpeta = self.dir / "t7"
        r, j = self.corre(self.dir / "no_existe.wav", carpeta)
        self.assertEqual(r.returncode, 1)
        self.assertTrue(r.stderr.strip())
        self.assertFalse((carpeta / "sfx.json").exists())


if __name__ == "__main__":
    unittest.main()
