"""Tests de master_voz.py (S-030 + S-032 + S-034): la voz del corte a la sonoridad del estilo.

Señales sintéticas: "habla" de ruido rosa con envolvente de sílabas (ráfagas de 150-300 ms
con pausas, armadas con numpy) y un suave recorte (tanh) que le baja el factor de cresta a
~10 dB, como el de una voz. Sin ese recorte (cresta ~20 dB) el pico obliga a `loudnorm` a
trabajar en modo dinámico y aplasta el LRA de la salida él solo, que es justo lo que el
slice mide. Normalizada a la sonoridad pedida con FFmpeg. Nunca un video real de Pablo.
Carpeta temporal con tildes, ñ y espacios.

S-032 (rango dinámico): el caso 1 entra con LRA 3,5 (dentro del objetivo 3-4) y no se toca
con compresor; el caso 2 entra con LRA ~12 (dos mitades a -24 y -13 LUFS) y solo se empareja
hasta el rango; el caso 3 entra por debajo del piso y avisa en vez de expandir.
S-034 (subir sin modo dinámico): el caso 5 es el del piloto, voz a -30 LUFS con clics de
2 ms cada 0,5 s (cresta > 20 dB): con ganancia fija los picos se irían a +13,7 dBTP, así que
el limitador los recorta y el LRA no se toca.
"""

import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
import wave
from pathlib import Path

import numpy as np

RAIZ = Path(__file__).resolve().parents[1]
MASTER = RAIZ / "master_voz.py"

SR = 48000
LRA_MIN = 3.0           # el contrato: el piso del rango dinámico
TOL_LUFS = 0.5          # el contrato: integrado a ±0,5 LU del objetivo
TOL_LRA = 0.5           # el contrato: LRA <= objetivo + 0,5
TOL_VIDEO_S = 1.0 / 30  # un cuadro a 30 fps
TOL_AUDIO_S = 0.020     # el contrato: el audio dura lo mismo (±20 ms)


def correr(args):
    return subprocess.run(args, capture_output=True, text=True, encoding="utf-8",
                          errors="replace")


def ffmpeg(args):
    r = correr(["ffmpeg", "-y", "-v", "error"] + args)
    if r.returncode != 0:
        raise RuntimeError("ffmpeg falló: " + r.stderr)
    return r


def habla(segundos, seed):
    """Ruido rosa con envolvente de sílabas, recortado con tanh: la señal que el compresor
    tiene que parejar, con un factor de cresta parecido al de una voz."""
    n = int(segundos * SR)
    rng = np.random.default_rng(seed)
    espectro = np.fft.rfft(rng.standard_normal(n))
    frecuencia = np.fft.rfftfreq(n, 1.0 / SR)
    espectro[1:] /= np.sqrt(frecuencia[1:])   # rosa
    espectro[0] = 0.0
    x = np.fft.irfft(espectro, n)
    env = np.zeros(n)
    t = 0
    while t < n:
        fin = min(n, t + int(rng.uniform(0.15, 0.30) * SR))     # sílaba de 150-300 ms
        env[t:fin] = np.maximum(env[t:fin], np.hanning(fin - t))
        t = fin + int(rng.uniform(0.04, 0.12) * SR)             # pausa entre sílabas
    x = x * env
    x = np.tanh(2.0 * x / np.std(x))                            # cresta ~10 dB
    return x / (np.abs(x).max() + 1e-12)


def leer_wav(ruta):
    with wave.open(str(ruta), "rb") as w:
        return np.frombuffer(w.readframes(w.getnframes()), "<i2").astype(np.float32) / 32768.0


def clics(x, cada_s=0.5, ms=2.0, hz=2000.0, amp=0.35):
    """Clics de 2 ms cada 0,5 s, el pico corto (cresta > 20 dB) que trae el piloto."""
    golpe = amp * np.sin(2 * np.pi * hz * np.arange(int(ms / 1000.0 * SR)) / SR)
    golpe *= np.hanning(len(golpe))
    for i in range(0, len(x) - len(golpe), int(cada_s * SR)):
        x[i:i + len(golpe)] += golpe
    return np.clip(x, -1.0, 1.0)


def escribir_wav(ruta, x):
    with wave.open(str(ruta), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.clip(x, -1, 1) * 32767).astype("<i2").tobytes())


def medicion(ruta):
    """(integrado LUFS, LRA LU, pico verdadero dBTP) con ebur128, como los mide la herramienta."""
    r = correr(["ffmpeg", "-nostats", "-i", str(ruta), "-map", "0:a:0",
                "-af", "ebur128=peak=true", "-f", "null", "-"])
    resumen = r.stderr.rsplit("Summary:", 1)[-1]
    return tuple(float(re.search(p, resumen).group(1)) for p in
                 (r"I:\s*(-?[\d.]+)\s*LUFS", r"LRA:\s*(-?[\d.]+)\s*LU",
                  r"Peak:\s*(-?[\d.]+)\s*dBFS"))


def wav_a(ruta, destino, lufs):
    """El wav normalizado a `lufs` integrados (un volumen, sin comprimir)."""
    medido = medicion(ruta)[0]
    ffmpeg(["-i", str(ruta), "-af", "volume=%.4fdB" % (lufs - medido), str(destino)])
    return destino


def sonda(ruta):
    r = correr(["ffprobe", "-v", "error", "-print_format", "json", "-show_format",
                "-show_streams", str(ruta)])
    if r.returncode != 0:
        raise RuntimeError("ffprobe falló: " + r.stderr)
    return json.loads(r.stdout)


def pistas(datos, tipo):
    return [s for s in datos["streams"] if s.get("codec_type") == tipo]


class Base(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.dir = Path(tempfile.mkdtemp(prefix="master ~ ñ "))
        cls.habla = cls.dir / "habla cruda ñ.wav"
        escribir_wav(cls.habla, habla(20.0, 7))

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.dir, ignore_errors=True)

    def mitades(self, l1, l2, nombre="dos mitades.wav", semilla=12):
        """Dos mitades de 20 s a las sonoridades pedidas, una detrás de otra."""
        a = wav_a(self.habla, self.dir / "a.wav", l1)
        cruda = self.dir / "cruda b.wav"
        escribir_wav(cruda, habla(20.0, semilla))
        b = wav_a(cruda, self.dir / "b.wav", l2)
        entrada = self.dir / nombre
        ffmpeg(["-i", str(a), "-i", str(b), "-filter_complex",
                "[0:a][1:a]concat=n=2:v=0:a=1[o]", "-map", "[o]", str(entrada)])
        return entrada

    def piloto(self, lufs=-30.4):
        """El caso del piloto: −30,4 LUFS, LRA ~3,5 (dos mitades) y los clics encima."""
        escribir_wav(self.dir / "pa.wav", habla(10.0, 21))
        escribir_wav(self.dir / "pb.wav", habla(10.0, 22))
        a = wav_a(self.dir / "pa.wav", self.dir / "pa2.wav", -32.0)
        b = wav_a(self.dir / "pb.wav", self.dir / "pb2.wav", -29.0)
        dos = self.dir / "piloto liso.wav"
        ffmpeg(["-i", str(a), "-i", str(b), "-filter_complex",
                "[0:a][1:a]concat=n=2:v=0:a=1[o]", "-map", "[o]", str(dos)])
        crudo = self.dir / "piloto crudo.wav"
        escribir_wav(crudo, clics(leer_wav(dos)))
        return wav_a(crudo, self.dir / "piloto ñ.wav", lufs)

    def invocar(self, entrada, salida, *opts):
        if salida.exists():
            salida.unlink()
        pista = Path(str(salida) + ".json")
        if pista.exists():
            pista.unlink()
        r = correr([sys.executable, str(MASTER), str(entrada), str(salida),
                    *[str(o) for o in opts]])
        datos = json.loads(pista.read_text(encoding="utf-8")) if pista.exists() else None
        return r, datos, salida


class TestMasterVoz(Base):

    def test_1_entrada_dentro_del_rango_no_se_toca(self):
        """Entrada 20 s con LRA 3,5 (dentro del objetivo 3-4) a -18,6 LUFS -> -16,7 ± 0,5 LUFS,
        pico <= -1,0 dBTP, LRA >= 2,5 (no aplastado) y el .json dice "sin compresor"."""
        entrada = self.mitades(-20.0, -17.5, "entrada 1.wav")
        lra_entrada = medicion(entrada)[1]
        self.assertGreaterEqual(lra_entrada, LRA_MIN, "el sintético no entra por el rango")
        self.assertLessEqual(lra_entrada, 4.0, "el sintético no entra por el rango")
        r, j, salida = self.invocar(entrada, self.dir / "salida 1.wav")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertTrue(salida.is_file(), r.stdout + r.stderr)
        integrado, lra, pico = medicion(salida)
        self.assertAlmostEqual(integrado, -16.7, delta=TOL_LUFS)
        self.assertGreaterEqual(lra, 2.5, "la salida salió aplastada")
        self.assertLessEqual(lra, 4.0 + TOL_LRA)
        self.assertLessEqual(pico, -1.0 + 1e-9)
        # Lo que dice el .json de al lado tiene que ser eso mismo.
        self.assertEqual(j["objetivo"], {"lufs": -16.7, "lra": 4.0, "tp": -1.0})
        self.assertEqual(j["rama"], "sin_compresor", j)
        self.assertIsNone(j["margen_db"], j)
        self.assertTrue(j["cumple"], j)
        self.assertAlmostEqual(j["salida"]["integrado_lufs"], integrado, delta=0.15)
        self.assertAlmostEqual(j["entrada"]["integrado_lufs"], -18.6, delta=TOL_LUFS)
        # Éxito por stdout: "OK <salida>" y los tres números en una línea.
        self.assertEqual(r.stdout.splitlines()[0], "OK " + str(salida))
        self.assertEqual(len(r.stdout.strip().splitlines()), 2)

    def test_2_lra_alto_se_empareja_lo_justo(self):
        """Dos mitades a -24 y -13 LUFS (LRA de entrada ~12): la salida queda en 2,5-4,5 LU y
        el .json dice con qué margen lo logró."""
        entrada = self.mitades(-24.0, -13.0)
        self.assertGreaterEqual(medicion(entrada)[1], 10.0, "el sintético no tiene LRA alto")
        r, j, salida = self.invocar(entrada, self.dir / "salida 2.wav")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        integrado, lra, pico = medicion(salida)
        self.assertGreaterEqual(lra, LRA_MIN - TOL_LRA, "la salida pasó por el piso")
        self.assertLessEqual(lra, 4.0 + TOL_LRA, "la salida sigue con el LRA de la entrada")
        self.assertAlmostEqual(integrado, -16.7, delta=TOL_LUFS)
        self.assertLessEqual(pico, -1.0 + 1e-9)
        self.assertEqual(j["rama"], "compresor", j)
        self.assertGreaterEqual(j["margen_db"], 6.0, j)
        self.assertLessEqual(j["margen_db"], 24.0, j)
        self.assertTrue(j["cumple"], j)

    def test_3_mp4_el_video_no_se_toca(self):
        """mp4 (testsrc2 + el habla): mismo códec, mismos cuadros y misma duración de video
        (±1 cuadro); el audio dura lo mismo (±20 ms)."""
        entrada = self.dir / "entrada video ñ.mp4"
        ffmpeg(["-f", "lavfi", "-i", "testsrc2=s=640x360:r=30:d=20", "-i", str(self.habla),
                "-c:v", "libx264", "-pix_fmt", "yuv420p", "-r", "30", "-c:a", "aac",
                "-ar", str(SR), str(entrada)])
        antes = sonda(entrada)
        r, j, salida = self.invocar(entrada, self.dir / "salida 3.mp4")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertTrue(salida.is_file(), r.stdout + r.stderr)
        despues = sonda(salida)
        v0, v1 = pistas(antes, "video")[0], pistas(despues, "video")[0]
        a0, a1 = pistas(antes, "audio")[0], pistas(despues, "audio")[0]
        self.assertEqual(v1["codec_name"], v0["codec_name"])
        self.assertEqual((v1["width"], v1["height"]), (v0["width"], v0["height"]))
        self.assertEqual(int(v1["nb_frames"]), int(v0["nb_frames"]))
        self.assertAlmostEqual(float(v1["duration"]), float(v0["duration"]), delta=TOL_VIDEO_S)
        self.assertAlmostEqual(float(a1["duration"]), float(a0["duration"]), delta=TOL_AUDIO_S)
        self.assertEqual((a1["codec_name"], a1["sample_rate"]), ("aac", "48000"))
        self.assertAlmostEqual(medicion(salida)[0], -16.7, delta=TOL_LUFS)
        # La entrada ya viene por debajo del piso (LRA ~0,8): no se expande y se avisa.
        self.assertEqual(j["rama"], "entrada_bajo_lra", j)
        self.assertTrue(j["aviso"], j)
        self.assertTrue(j["cumple"], j)

    def test_5_piloto_sube_con_limitador_sin_tocar_el_lra(self):
        """El corte del piloto (−30,4 LUFS, LRA 3,5, cresta > 20 dB): +13,7 dB de ganancia fija
        con los clics recortados por el limitador -> −16,7 ± 0,5 LUFS, pico <= −1,0 dBTP y
        LRA a ±0,5 del de la entrada; el .json dice la ganancia y lo que bajó el limitador."""
        entrada = self.piloto()
        integrado, lra, pico = medicion(entrada)
        self.assertAlmostEqual(integrado, -30.4, delta=TOL_LUFS, msg="el sintético no entra a −30,4")
        self.assertGreater(pico - integrado, 20.0, "el sintético no tiene picos cortos altos")
        self.assertGreaterEqual(lra, 2.5, "el sintético no entra por el rango")
        self.assertLessEqual(lra, 4.0, "el sintético no entra por el rango")

        r, j, salida = self.invocar(entrada, self.dir / "salida 5.wav")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        sal_integrado, sal_lra, sal_pico = medicion(salida)
        self.assertAlmostEqual(sal_integrado, -16.7, delta=TOL_LUFS)
        self.assertLessEqual(sal_pico, -1.0 + 1e-9, "los clics se fueron del techo")
        self.assertAlmostEqual(sal_lra, lra, delta=0.5, msg="el limitador cambió el rango")
        self.assertEqual(j["rama"], "sin_compresor", j)
        self.assertAlmostEqual(j["ganancia_db"], 13.7, delta=1.0, msg=j)
        self.assertGreater(j["bajada_limitador_db"], 5.0, msg=j)
        self.assertTrue(j["cumple"], j)

    def test_4_errores(self):
        """Entrada sin audio o inexistente: código 1, sin salida."""
        muda = self.dir / "sin audio.mp4"
        ffmpeg(["-f", "lavfi", "-i", "testsrc2=s=320x240:r=30:d=2", "-an", str(muda)])
        for nombre, entrada in [("sin-audio", muda), ("no-existe", self.dir / "nada.wav")]:
            salida = self.dir / (nombre + ".wav")
            r, _, salida = self.invocar(entrada, salida)
            self.assertEqual(r.returncode, 1, f"{nombre}: {r.stdout}{r.stderr}")
            self.assertTrue(r.stderr.strip(), nombre)
            self.assertFalse(salida.exists(), nombre)
            self.assertFalse(Path(str(salida) + ".json").exists(), nombre)


if __name__ == "__main__":
    unittest.main()
