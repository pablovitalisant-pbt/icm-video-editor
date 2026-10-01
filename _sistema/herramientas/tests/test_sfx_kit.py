"""Tests de sfx_kit.py (S-031). El kit se sintetiza (numpy + soundfile): se corre el
script en una carpeta temporal con espacio, tilde y ñ y se miden los WAV que produce
(formato, duración, banda por FFT, pico, corriente continua, picos de los tics). Nunca
se usa audio real de Pablo.
"""

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np
import soundfile as sf

FFMPEG = shutil.which("ffmpeg") or "ffmpeg"
FUENTE = {"titulo": "Whoosh pop", "autor": "Alguien", "pagina": "https://ej/p",
          "url": "https://ej/sonido.mp3", "licencia": "CC0"}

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


_SALIDA = {".mp3": ["-ac", "2", "-c:a", "libmp3lame", "-b:a", "192k"],
           ".wav": ["-ac", "2", "-c:a", "pcm_s16le"]}


def ffmpeg_crea(ruta, filtro, silencio_s=0.0):
    """Genera un audio sintético con FFmpeg (nunca audio real de Pablo)."""
    ruta.parent.mkdir(parents=True, exist_ok=True)
    args = [FFMPEG, "-y", "-loglevel", "error", "-f", "lavfi", "-i", filtro]
    if silencio_s:
        args += ["-af", f"adelay=delays={int(silencio_s * 1000)}:all=1"]
    args += [str(x) for x in _SALIDA.get(ruta.suffix, [])] + [str(ruta)]
    r = subprocess.run(args, capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    assert r.returncode == 0, r.stderr


class TestFuentesDeArchivo(unittest.TestCase):
    """El kit toma sonidos de un archivo real (fuentes.json) en vez de sintetizarlos."""

    def setUp(self):
        self.dir = Path(tempfile.mkdtemp(prefix="fuentes ~ ñ "))

    def kit(self, entradas, originales=None):
        carpeta = self.dir / "kit de ñ"
        (carpeta / "originales").mkdir(parents=True, exist_ok=True)
        if originales:
            originales(carpeta)
        (carpeta / "fuentes.json").write_text(
            json.dumps(entradas, ensure_ascii=False), encoding="utf-8")
        return carpeta

    def test_f1_whoosh_de_archivo(self):
        carpeta = self.dir / "kit ñ"
        carpeta.mkdir()
        ffmpeg_crea(carpeta / "originales" / "w.mp3",
                    "sine=frequency=1000:duration=0.5:sample_rate=44100",
                    silencio_s=0.2)
        (carpeta / "fuentes.json").write_text(json.dumps({"whoosh": {
            "archivo": "originales/w.mp3", "descripcion": "Whoosh de archivo",
            "fuente": FUENTE}}, ensure_ascii=False), encoding="utf-8")
        r = corre(carpeta)
        self.assertEqual(r.returncode, 0, r.stderr)

        x, info = onda(carpeta, "whoosh")
        self.assertEqual(info.samplerate, SR)
        self.assertEqual(info.channels, 1)
        self.assertEqual(info.subtype, "PCM_24")
        self.assertAlmostEqual(dbfs(np.abs(x).max()), -3.0, delta=0.1)
        self.assertAlmostEqual(info.duration, 0.5, delta=0.03)
        self.assertGreaterEqual(float(np.abs(x[: int(0.01 * SR)]).max()),
                                0.1 * float(np.abs(x).max()), "arranca con sonido")
        kit = json.loads((carpeta / "kit.json").read_text(encoding="utf-8"))
        self.assertEqual(kit["archivos"]["whoosh"]["fuente"], FUENTE)
        self.assertEqual(kit["archivos"]["whoosh"]["descripcion"], "Whoosh de archivo")
        self.assertIn("1 de archivo", r.stdout)

    def test_f2_max_s(self):
        carpeta = self.dir / "kit ñ max"
        carpeta.mkdir()
        ffmpeg_crea(carpeta / "originales" / "tono.wav",
                    "sine=frequency=500:duration=1:sample_rate=48000")
        (carpeta / "fuentes.json").write_text(json.dumps({"ping": {
            "archivo": "originales/tono.wav", "max_s": 0.3, "descripcion": "corto",
            "fuente": FUENTE}}, ensure_ascii=False), encoding="utf-8")
        r = corre(carpeta)
        self.assertEqual(r.returncode, 0, r.stderr)
        x, info = onda(carpeta, "ping")
        self.assertAlmostEqual(info.duration, 0.3, delta=0.01)
        self.assertLess(abs(float(x[-1])), 0.01)

    def test_f3_sintetizados_iguales_a_sin_fuentes(self):
        base = self.dir / "sin"
        self.assertEqual(corre(base).returncode, 0)
        carpeta = self.kit({"whoosh": {"archivo": "originales/w.mp3",
                                       "descripcion": "d", "fuente": FUENTE}},
                           lambda c: ffmpeg_crea(c / "originales" / "w.mp3",
                                                 "sine=frequency=1000:duration=0.5:sample_rate=44100"))
        self.assertEqual(corre(carpeta).returncode, 0)
        for nombre in NOMBRES:
            if nombre == "whoosh":
                continue
            self.assertEqual((base / f"{nombre}.wav").read_bytes(),
                             (carpeta / f"{nombre}.wav").read_bytes(), nombre)

    def test_f4_archivo_que_no_existe(self):
        carpeta = self.kit({"drop": {"archivo": "originales/no-esta.mp3",
                                     "descripcion": "d", "fuente": FUENTE}})
        (carpeta / "kit.json").write_text('{"previo": true}', encoding="utf-8")
        antes = (carpeta / "kit.json").read_bytes()
        r = corre(carpeta)
        self.assertEqual(r.returncode, 1)
        msg = r.stdout + r.stderr
        self.assertIn("no-esta.mp3", msg)
        self.assertIn(FUENTE["url"], msg)
        self.assertEqual((carpeta / "kit.json").read_bytes(), antes, "pisó kit.json")
        self.assertEqual(list(carpeta.glob("*.wav")), [], "escribió WAV")

    def test_f5_errores(self):
        c = self.kit({"explosion": {"archivo": "originales/x.mp3", "descripcion": "d",
                                    "fuente": FUENTE}})
        self.assertEqual(corre(c).returncode, 1, "nombre fuera del kit")
        self.assertEqual(list(c.glob("*.wav")), [])

        c = self.kit({"click": {"archivo": "originales/v.mp3", "descripcion": "d",
                                "fuente": FUENTE}},
                     lambda x: (x / "originales" / "v.mp3").write_bytes(b""))
        self.assertEqual(corre(c).returncode, 1, "archivo vacío")
        self.assertEqual(list(c.glob("*.wav")), [])

        c = self.kit({"click": {"archivo": "originales/s.wav", "descripcion": "d",
                                "fuente": FUENTE}},
                     lambda x: ffmpeg_crea(x / "originales" / "s.wav",
                                           "anullsrc=r=48000:cl=mono:d=0.5"))
        self.assertEqual(corre(c).returncode, 1, "todo silencio")
        self.assertEqual(list(c.glob("*.wav")), [])

        (c / "fuentes.json").write_text("{ no es json", encoding="utf-8")
        self.assertEqual(corre(c).returncode, 1, "fuentes.json mal formado")

    def test_f6_idempotente(self):
        carpeta = self.kit({"whoosh": {"archivo": "originales/w.mp3", "max_s": 0.4,
                                       "descripcion": "d", "fuente": FUENTE}},
                           lambda c: ffmpeg_crea(c / "originales" / "w.mp3",
                                                 "sine=frequency=800:duration=0.9:sample_rate=44100"))
        self.assertEqual(corre(carpeta).returncode, 0)
        primera = {n: (carpeta / f"{n}.wav").read_bytes() for n in NOMBRES}
        kit1 = (carpeta / "kit.json").read_bytes()
        self.assertEqual(corre(carpeta).returncode, 0)
        for nombre in NOMBRES:
            self.assertEqual(primera[nombre], (carpeta / f"{nombre}.wav").read_bytes(), nombre)
        self.assertEqual(kit1, (carpeta / "kit.json").read_bytes(), "kit.json")


if __name__ == "__main__":
    unittest.main()
