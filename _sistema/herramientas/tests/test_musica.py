"""Tests de musica.py (S-070). Audio sintético con numpy + soundfile en una carpeta
temporal con espacio, tilde y ñ: nunca audio real de Pablo. La voz es un tono con
armónicos en ráfagas con pausas; la música, un acorde sostenido con un golpe cada 0,5 s
(el acorde es armónico a propósito: uno con batidos ensuciaría la envolvente de ataques
y el tempo saldría mal).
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
SCRIPT = RAIZ / "musica.py"

SR, SR48 = 44100, 48000
VOZ_DBFS, MUSICA_DBFS = -18.0, -32.0
GOLPE_S = 0.5


def _nivel(onda, dbfs):
    """Escala la onda para que su RMS quede en `dbfs` dBFS."""
    rms = float(np.sqrt(np.mean(np.square(onda), dtype=np.float64)))
    return onda if rms <= 0 else onda * (10.0 ** (dbfs / 20.0) / rms)


def _rampa(onda, sr, s=0.005):
    """5 ms de subida y bajada: el corte seco de un tramo mete ruido de banda ancha."""
    n = int(round(s * sr))
    if n < 2 or len(onda) < 2 * n:
        return onda
    onda = onda.copy()
    onda[:n] *= np.linspace(0.0, 1.0, n)
    onda[-n:] *= np.linspace(1.0, 0.0, n)
    return onda


def voz(dur, sr=SR, habla=(), dbfs=VOZ_DBFS, f0=150.0):
    """Tono con armónicos (f0 y sus múltiplos) en los tramos de `habla`, cada uno a
    `dbfs` dBFS; el resto, silencio digital."""
    onda = np.zeros(int(round(dur * sr)), dtype="float64")
    for a, b in habla:
        i0, i1 = int(round(a * sr)), int(round(b * sr))
        t = np.arange(i1 - i0) / sr
        tramo = sum(np.sin(2 * np.pi * f0 * k * t) / k for k in (1, 2, 3, 4))
        onda[i0:i1] = _rampa(_nivel(tramo, dbfs), sr)
    return onda


def musica(dur, sr=SR, dbfs=MUSICA_DBFS, golpe_cada=GOLPE_S):
    """Acorde sostenido (220, 440 y 660 Hz) con un golpe grave cada `golpe_cada` s."""
    n = int(round(dur * sr))
    t = np.arange(n) / sr
    onda = sum(np.sin(2 * np.pi * 220.0 * k * t) / k for k in (1, 2, 3))
    m = int(round(0.12 * sr))
    tt = np.arange(m) / sr
    golpe = np.sin(2 * np.pi * 90.0 * tt) * np.exp(-tt / 0.03)
    for k in range(int(dur / golpe_cada)):
        i0 = int(round(k * golpe_cada * sr))
        fin = min(n, i0 + m)
        onda[i0:fin] += 0.7 * golpe[:fin - i0]
    return _nivel(onda, dbfs)


def rosa(n, dbfs, semilla=7):
    """Ruido rosa: el espectro de una cama sin notas."""
    blanco = np.random.default_rng(semilla).standard_normal(n)
    acum = np.cumsum(blanco - blanco.mean())
    return _nivel(acum - acum.mean(), dbfs)


def blanco(n, dbfs, semilla=3):
    return _nivel(np.random.default_rng(semilla).standard_normal(n), dbfs)


def rafaga(dur, sr=SR, dbfs=-25.0, semilla=1):
    """Ráfaga corta de ruido con ventana de Hann: un efecto suelto, sin tono ni pulso."""
    n = int(round(dur * sr))
    ventana = np.hanning(n) if n > 2 else np.ones(n)
    return _nivel(np.random.default_rng(semilla).standard_normal(n) * ventana, dbfs)


def pegar(base, trozo, t, sr):
    """Suma `trozo` dentro de `base` a partir de `t` segundos."""
    i0 = int(round(t * sr))
    fin = min(len(base), i0 + len(trozo))
    base[i0:fin] += trozo[:fin - i0]
    return base


def escribo(ruta, onda, sr=SR, canales=1):
    datos = onda if canales == 1 else np.stack([onda, onda], axis=1)
    sf.write(str(ruta), np.asarray(datos, dtype="float32"), sr, subtype="FLOAT")


class Base(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.dir = Path(tempfile.mkdtemp(prefix="prueba ~ ñ "))
        d = cls.dir
        # ~80 % del audio con voz: el percentil 75 de voz_db cae en el nivel de habla.
        cls.habla20 = [(0.3, 4.5), (5.5, 9.5), (10.5, 14.5), (15.5, 19.5)]
        escribo(d / "voz_20.wav", voz(20.0, habla=cls.habla20))
        escribo(d / "musica_20.wav", musica(20.0))

    def corre(self, resto, voz_, salida, *extra):
        r = subprocess.run(
            [sys.executable, str(SCRIPT), str(resto), str(voz_), str(salida), *extra],
            capture_output=True, text=True, encoding="utf-8", errors="replace")
        datos = json.loads(salida.read_text(encoding="utf-8")) if salida.exists() else None
        return r, datos


class TestMusica(Base):

    def test_1_musica_de_punta_a_punta(self):
        r, j = self.corre(self.dir / "musica_20.wav", self.dir / "voz_20.wav",
                          self.dir / "s1.json")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertTrue(j["hay_musica"], j)
        self.assertEqual(len(j["tramos"]), 1, j["tramos"])
        self.assertAlmostEqual(j["tramos"][0]["desde_s"], 0.0, delta=1.0)
        self.assertAlmostEqual(j["tramos"][0]["hasta_s"], 20.0, delta=1.0)
        self.assertTrue(117 <= j["tempo_bpm"] <= 123, j["tempo_bpm"])

    def test_2_cama_y_rafagas_sueltas(self):
        d = self.dir
        onda = rosa(int(20.0 * SR), -55.0)
        for i, t in enumerate((1.2, 4.7, 8.3, 12.9, 17.4)):
            pegar(onda, rafaga(0.3, dbfs=-25.0, semilla=i + 1), t, SR)
        escribo(d / "resto_2.wav", onda)
        r, j = self.corre(d / "resto_2.wav", d / "voz_20.wav", d / "s2.json")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertFalse(j["hay_musica"], j)
        self.assertEqual(j["tramos"], [])

    def test_3_voz_colada_sin_nivel(self):
        d = self.dir
        colada = voz(20.0, habla=self.habla20) * 10 ** (-30.0 / 20.0)
        escribo(d / "resto_3.wav", colada)
        r, j = self.corre(d / "resto_3.wav", d / "voz_20.wav", d / "s3.json")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertFalse(j["hay_musica"], j)
        self.assertEqual(j["tramos"], [])

    def test_4_ruido_fuerte_sin_notas(self):
        d = self.dir
        escribo(d / "resto_4.wav", blanco(int(20.0 * SR), -30.0))
        r, j = self.corre(d / "resto_4.wav", d / "voz_20.wav", d / "s4.json")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertFalse(j["hay_musica"], j)
        self.assertEqual(j["tramos"], [])

    def test_5_silencio_digital(self):
        d = self.dir
        escribo(d / "resto_5.wav", np.zeros(int(10.0 * SR)))
        escribo(d / "voz_5.wav", np.zeros(int(10.0 * SR)))
        r, j = self.corre(d / "resto_5.wav", d / "voz_5.wav", d / "s5.json")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertFalse(j["hay_musica"], j)
        self.assertEqual(j["tramos"], [])

    def test_6_musica_diez_y_nada_diez(self):
        d = self.dir
        onda = np.zeros(int(20.0 * SR), dtype="float64")
        pegar(onda, musica(10.0), 0.0, SR)
        escribo(d / "resto_6.wav", onda)
        r, j = self.corre(d / "resto_6.wav", d / "voz_20.wav", d / "s6.json")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertTrue(j["hay_musica"], j)
        self.assertEqual(len(j["tramos"]), 1, j["tramos"])
        self.assertAlmostEqual(j["tramos"][0]["hasta_s"], 10.0, delta=1.0)
        self.assertTrue(0.45 <= j["cobertura"] <= 0.55, j["cobertura"])

    def test_7_musica_seis_de_sesenta(self):
        d = self.dir
        habla = [(0.3 + 6 * k, 5.5 + 6 * k) for k in range(10)]
        escribo(d / "voz_60.wav", voz(60.0, habla=habla))
        onda = np.zeros(int(60.0 * SR), dtype="float64")
        pegar(onda, musica(6.0), 0.0, SR)
        escribo(d / "resto_7.wav", onda)
        r, j = self.corre(d / "resto_7.wav", d / "voz_60.wav", d / "s7.json")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertFalse(j["hay_musica"], j)
        self.assertEqual(len(j["tramos"]), 1, j["tramos"])
        self.assertAlmostEqual(j["tramos"][0]["desde_s"], 0.0, delta=1.0)
        self.assertAlmostEqual(j["tramos"][0]["hasta_s"], 6.0, delta=1.0)

    def test_8_musica_con_rafagas_encima(self):
        d = self.dir
        onda = musica(20.0)
        for i, t in enumerate((0.9, 3.4, 7.1, 11.6, 16.2)):
            pegar(onda, rafaga(0.12, dbfs=-30.0, semilla=i + 11), t, SR)
        escribo(d / "resto_8.wav", onda)
        r, j = self.corre(d / "resto_8.wav", d / "voz_20.wav", d / "s8.json")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertTrue(j["hay_musica"], j)
        self.assertEqual(len(j["tramos"]), 1, j["tramos"])
        self.assertAlmostEqual(j["tramos"][0]["desde_s"], 0.0, delta=1.0)
        self.assertAlmostEqual(j["tramos"][0]["hasta_s"], 20.0, delta=1.0)

    def test_9_ducking(self):
        d = self.dir
        habla = [(0.0, 8.0), (11.0, 19.0), (22.0, 30.0)]
        pausas = [(8.0, 11.0), (19.0, 22.0)]
        escribo(d / "voz_30.wav", voz(30.0, habla=habla))
        base = musica(30.0, dbfs=0.0)
        ganancia = np.full(len(base), 10 ** (-36.0 / 20.0))
        for a, b in pausas:
            ganancia[int(a * SR):int(b * SR)] = 10 ** (-26.0 / 20.0)
        escribo(d / "resto_9.wav", base * ganancia)
        r, j = self.corre(d / "resto_9.wav", d / "voz_30.wav", d / "s9.json")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertTrue(j["hay_musica"], j)
        self.assertIsNotNone(j["bajo_la_voz"], j)
        self.assertTrue(8.0 <= j["bajo_la_voz"]["ducking_db"] <= 12.0, j["bajo_la_voz"])

    def test_10_frecuencia_y_canales(self):
        d = self.dir
        escribo(d / "voz_44e.wav", voz(20.0, sr=SR, habla=self.habla20), SR, canales=2)
        escribo(d / "mus_44e.wav", musica(20.0, sr=SR), SR, canales=2)
        escribo(d / "voz_48m.wav", voz(20.0, sr=SR48, habla=self.habla20), SR48)
        escribo(d / "mus_48m.wav", musica(20.0, sr=SR48), SR48)
        r1, j1 = self.corre(d / "mus_44e.wav", d / "voz_44e.wav", d / "s10a.json")
        r2, j2 = self.corre(d / "mus_48m.wav", d / "voz_48m.wav", d / "s10b.json")
        self.assertEqual(r1.returncode, 0, r1.stderr)
        self.assertEqual(r2.returncode, 0, r2.stderr)
        self.assertEqual(j1["hay_musica"], j2["hay_musica"])
        self.assertEqual(len(j1["tramos"]), len(j2["tramos"]))
        self.assertAlmostEqual(j1["tramos"][0]["desde_s"], j2["tramos"][0]["desde_s"],
                               delta=0.5)
        self.assertAlmostEqual(j1["tramos"][0]["hasta_s"], j2["tramos"][0]["hasta_s"],
                               delta=0.5)

    def test_11_entradas_invalidas(self):
        d = self.dir
        casos = {"sin_resto": (d / "no_existe.wav", d / "voz_20.wav"),
                 "sin_voz": (d / "musica_20.wav", d / "no_existe.wav")}
        for nombre, (resto, v) in casos.items():
            with self.subTest(nombre):
                salida = d / f"s11_{nombre}.json"
                r, _ = self.corre(resto, v, salida)
                self.assertEqual(r.returncode, 1, r.stderr)
                self.assertFalse(salida.exists())
        voz_25 = d / "voz_25.wav"
        escribo(voz_25, voz(25.0, habla=[(0.3, 4.5), (6.0, 10.0), (12.0, 16.0),
                                         (18.0, 24.0)]))
        with self.subTest("duraciones"):
            salida = d / "s11_dur.json"
            r, _ = self.corre(d / "musica_20.wav", voz_25, salida)
            self.assertEqual(r.returncode, 1, r.stderr)
            self.assertFalse(salida.exists())

    def test_12_hueco_de_un_segundo_adentro_del_tramo(self):
        """Música de punta a punta con 1 s de silencio alrededor del segundo 10 (la voz
        sigue): el tramo une el hueco, pero esa ventana no guardó autocorrelación."""
        d = self.dir
        onda = musica(20.0)
        onda[int(9.5 * SR):int(10.5 * SR)] = 0.0
        escribo(d / "resto_12.wav", onda)
        r, j = self.corre(d / "resto_12.wav", d / "voz_20.wav", d / "s12.json")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertTrue(j["hay_musica"], j)
        self.assertEqual(len(j["tramos"]), 1, j["tramos"])
        self.assertAlmostEqual(j["tramos"][0]["desde_s"], 0.0, delta=1.0)
        self.assertAlmostEqual(j["tramos"][0]["hasta_s"], 20.0, delta=1.0)
        self.assertTrue(117 <= j["tempo_bpm"] <= 123, j["tempo_bpm"])

    def test_13_bajo_la_voz_db_del_tramo(self):
        """En el caso del test 1 (voz a −18 dBFS, música a −32) el tramo queda 14 dB bajo
        la voz: `bajo_la_voz_db` = `voz_ref_dbfs` − `nivel_dbfs` del tramo."""
        d = self.dir
        r, j = self.corre(d / "musica_20.wav", d / "voz_20.wav", d / "s13.json")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(len(j["tramos"]), 1, j["tramos"])
        self.assertTrue(12.0 <= j["tramos"][0]["bajo_la_voz_db"] <= 16.0, j["tramos"][0])

    def test_14_musica_de_tres_y_medio(self):
        """Música durante 3,5 s y nada más en 30 s: sin tramos (dura menos que el mínimo
        de 5 s)."""
        d = self.dir
        voz_30 = d / "voz_14.wav"
        escribo(voz_30, voz(30.0, habla=[(0.0, 8.0), (11.0, 19.0), (22.0, 30.0)]))
        onda = np.zeros(int(30.0 * SR), dtype="float64")
        pegar(onda, musica(3.5), 0.0, SR)
        escribo(d / "resto_14.wav", onda)
        r, j = self.corre(d / "resto_14.wav", voz_30, d / "s14.json")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertFalse(j["hay_musica"], j)
        self.assertEqual(j["tramos"], [])


if __name__ == "__main__":
    unittest.main()
