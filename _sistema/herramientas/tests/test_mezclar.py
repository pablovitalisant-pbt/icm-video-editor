"""Tests de mezclar.py (S-035): la pista final = voz masterizada + efectos del estilo (B11).

Voz sintética (ruido rosa con envolvente de sílabas, estéreo, 10 s a −16,7 LUFS, con
fundido al final para que el corte no aporte sonido propio). El kit real de `sfx_kit.py`
se genera en una carpeta temporal con espacios, tildes y ñ. Nunca audio real de Pablo.

Método de sonoridad: ebur128 de FFmpeg para las señales largas (voz, mezcla); para el
efecto aislado (0,25 s, más corto que la ventana de 400 ms, donde ebur128 no tiene bloque)
se usa la sonoridad de corto plazo con ponderación K calculada con numpy.
"""

import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np
import soundfile as sf

RAIZ = Path(__file__).resolve().parents[1]
MEZCLAR = RAIZ / "mezclar.py"
SFX_KIT = RAIZ / "sfx_kit.py"
ESTILO = RAIZ.parents[1] / "estilos" / "edicion" / "servicios-digitales-pbt" / "style-system.json"

SR = 48000
DUR_VOZ = 10.0
LUFS_VOZ = -16.7
TOL_MS = 0.002          # contrato: el efecto empieza dentro de ±2 ms
TOL_LU = 1.5            # contrato: el efecto a ±1,5 dB de su nivel

# Ponderación K (EBU R128) a 48 kHz.
K1_B, K1_A = [1.53512485958697, -2.69169618940638, 1.19839281085285], \
             [1.0, -1.69065929318241, 0.73248077421585]
K2_B, K2_A = [1.0, -2.0, 1.0], [1.0, -1.99004745483398, 0.99007225036621]


def correr(args):
    return subprocess.run(args, capture_output=True, text=True, encoding="utf-8",
                          errors="replace")


def ffmpeg(args):
    r = correr(["ffmpeg", "-y", "-v", "error"] + args)
    if r.returncode != 0:
        raise RuntimeError("ffmpeg falló: " + r.stderr)
    return r


def _biquad(x, b, a):
    y = np.empty_like(x)
    x1 = x2 = y1 = y2 = 0.0
    for i in range(x.size):
        v = b[0] * x[i] + b[1] * x1 + b[2] * x2 - a[1] * y1 - a[2] * y2
        y[i] = v
        x2, x1 = x1, x[i]
        y2, y1 = y1, v
    return y


def sonoridad(x, sr=SR):
    """Sonoridad (LUFS) por ventanas de 400 ms (la señal entera si es más corta), sin
    gating: el máximo, que es la "sonoridad de corto plazo máxima" del contrato."""
    x = np.asarray(x, dtype=float)
    if x.ndim == 1:
        x = x[:, None]
    y = x
    for b, a in ((K1_B, K1_A), (K2_B, K2_A)):
        y = np.stack([_biquad(y[:, c], b, a) for c in range(y.shape[1])], axis=1)
    z = (y ** 2).sum(axis=1)
    n = len(z)
    ancho = min(int(0.4 * sr), n)
    salto = max(1, int(0.1 * sr))
    ventanas = [z[i:i + ancho].mean() for i in range(0, max(1, n - ancho + 1), salto)]
    p = max(ventanas)
    return -0.691 + 10 * np.log10(p) if p > 0 else -np.inf


def medicion(ruta):
    """(integrado LUFS, LRA LU, pico verdadero dBTP) con ebur128, como los mide la herramienta."""
    r = correr(["ffmpeg", "-nostats", "-i", str(ruta), "-map", "0:a:0",
                "-af", "ebur128=peak=true", "-f", "null", "-"])
    resumen = r.stderr.rsplit("Summary:", 1)[-1]
    return tuple(float(re.search(p, resumen).group(1)) for p in
                 (r"I:\s*(-?[\d.]+)\s*LUFS", r"LRA:\s*(-?[\d.]+)\s*LU",
                  r"Peak:\s*(-?[\d.]+)\s*dBFS"))


def habla(segundos, seed):
    """Ruido rosa con envolvente de sílabas (voz sintética, nunca la de Pablo)."""
    n = int(segundos * SR)
    rng = np.random.default_rng(seed)
    espectro = np.fft.rfft(rng.standard_normal(n))
    frecuencia = np.fft.rfftfreq(n, 1.0 / SR)
    espectro[1:] /= np.sqrt(frecuencia[1:])
    espectro[0] = 0.0
    x = np.fft.irfft(espectro, n)
    env = np.zeros(n)
    t = 0
    while t < n:
        fin = min(n, t + int(rng.uniform(0.15, 0.30) * SR))
        env[t:fin] = np.maximum(env[t:fin], np.hanning(fin - t))
        t = fin + int(rng.uniform(0.04, 0.12) * SR)
    x = x * env
    x = np.tanh(2.0 * x / np.std(x))
    x = x / (np.abs(x).max() + 1e-12)
    x[-int(0.3 * SR):] *= np.linspace(1.0, 0.0, int(0.3 * SR))   # termina en silencio
    return x


def leer_wav(ruta, estereo=False):
    x, _ = sf.read(str(ruta), always_2d=estereo)
    return x


def probar(ruta):
    r = correr(["ffprobe", "-v", "error", "-print_format", "json", "-show_streams", str(ruta)])
    return json.loads(r.stdout)


class Base(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.dir = Path(tempfile.mkdtemp(prefix="mezcla ~ ñ "))
        # Kit real de sfx_kit.py en carpeta temporal.
        cls.kit = cls.dir / "kit ñ"
        r = correr([sys.executable, str(SFX_KIT), str(cls.kit)])
        assert r.returncode == 0, r.stderr
        # Voz sintética estéreo de 10 s a −16,7 LUFS.
        mono = habla(DUR_VOZ, 7)
        cruda = cls.dir / "voz cruda.wav"
        sf.write(str(cruda), np.stack([mono, mono], axis=1), SR, subtype="PCM_24")
        cls.voz = cls.dir / "voz ñ.wav"
        medido = medicion(cruda)[0]
        ffmpeg(["-i", str(cruda), "-af", "volume=%.4fdB" % (LUFS_VOZ - medido), str(cls.voz)])
        cls.voz_i = medicion(cls.voz)[0]

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.dir, ignore_errors=True)

    def invocar(self, efectos, nombre, voz=None):
        efx = self.dir / f"{nombre}.json"
        efx.write_text(json.dumps({"efectos": efectos}, ensure_ascii=False), encoding="utf-8")
        salida = self.dir / f"{nombre}.wav"
        if salida.exists():
            salida.unlink()
        pista = Path(str(salida) + ".json")
        if pista.exists():
            pista.unlink()
        r = correr([sys.executable, str(MEZCLAR), str(voz or self.voz), str(efx), str(self.kit),
                    str(ESTILO), str(salida)])
        datos = json.loads(pista.read_text(encoding="utf-8")) if pista.exists() else None
        return r, datos, salida


class TestMezclar(Base):

    def test_1_ping_en_su_segundo_y_a_su_nivel(self):
        """Un ping en t=2,0 a −14 dB: arranca en 2,000 s (±2 ms) y su sonoridad queda a
        −14 dB de la de la voz (±1,5)."""
        r, j, salida = self.invocar([{"tipo": "ping", "t": 2.0, "nivel_db": -14}], "caso1")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertTrue(salida.is_file(), r.stdout + r.stderr)

        # La voz sola (sin efectos) para restarla y aislar el ping colocado.
        r2, _, voz_sola = self.invocar([], "caso1_vozsola")
        self.assertEqual(r2.returncode, 0, r2.stderr)
        mezcla = leer_wav(salida, estereo=True)
        sola = leer_wav(voz_sola, estereo=True)
        self.assertEqual(mezcla.shape, sola.shape, "la mezcla cambió de largo")
        aislado = mezcla - sola
        ping = leer_wav(self.kit / "ping.wav")            # mono
        ping = np.stack([ping, ping], axis=1)             # como se coloca (estéreo)

        esperado = int(round(2.0 * SR))
        ini, fin = esperado - 960, esperado + len(ping) + 960
        ventana = aislado[ini:fin, 0]
        corr = np.correlate(ventana, ping[:, 0], mode="valid")
        arranque = ini + int(np.argmax(np.abs(corr)))
        self.assertLessEqual(abs(arranque - esperado), int(TOL_MS * SR),
                             f"el ping arranca en {arranque / SR:.4f} s")

        medido = sonoridad(aislado[esperado:esperado + len(ping)])
        self.assertAlmostEqual(medido, self.voz_i - 14, delta=TOL_LU,
                               msg=json.dumps(j, ensure_ascii=False))

    def test_2_drop_que_pasa_el_final_se_corta_con_fundido(self):
        """Un drop a +2 en t=9,0 (dura 2,7 s y pasa el final): la mezcla dura lo mismo que la
        voz (±1 ms) y termina sin clic (últimos 5 ms bajo −40 dB respecto del pico)."""
        r, j, salida = self.invocar([{"tipo": "drop", "t": 9.0, "nivel_db": 2}], "caso2")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        x = leer_wav(salida, estereo=True)
        dur = len(x) / SR
        self.assertAlmostEqual(dur, DUR_VOZ, delta=0.001, msg=f"la mezcla dura {dur:.4f} s")
        pico = np.abs(x).max()
        cola = np.abs(x[-int(0.005 * SR):]).max()
        self.assertLess(20 * np.log10(cola / pico), -40.0, "clic al final de la mezcla")

    def test_3_tres_golpes_encimados_cuidan_el_pico(self):
        """Tres golpes encimados a +6: el pico verdadero de la mezcla no pasa −1,0 dBTP."""
        efectos = [{"tipo": "golpe_grave", "t": t, "nivel_db": 6} for t in (1.0, 1.05, 1.1)]
        r, j, salida = self.invocar(efectos, "caso3")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertLessEqual(medicion(salida)[2], -1.0 + 1e-6,
                             "el pico verdadero pasó el techo del estilo")

    def test_4_estereo_48k_e_integrada_cerca_de_la_voz(self):
        """La mezcla es estéreo 48 kHz; con los efectos de los tests 1 y 3 la integrada queda a
        ±1 LU de la de la voz (los efectos son cortos y no mueven la sonoridad)."""
        efectos = [{"tipo": "ping", "t": 2.0, "nivel_db": -14},
                   {"tipo": "golpe_grave", "t": 1.0, "nivel_db": 6},
                   {"tipo": "golpe_grave", "t": 1.05, "nivel_db": 6},
                   {"tipo": "golpe_grave", "t": 1.1, "nivel_db": 6}]
        r, j, salida = self.invocar(efectos, "caso4")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        pistas = [s for s in probar(salida)["streams"] if s.get("codec_type") == "audio"]
        self.assertEqual(len(pistas), 1)
        self.assertEqual(int(pistas[0]["sample_rate"]), 48000)
        self.assertEqual(int(pistas[0]["channels"]), 2)
        self.assertAlmostEqual(medicion(salida)[0], self.voz_i, delta=1.0)

        # Idempotencia: correr otra vez no cambia la salida.
        antes = salida.read_bytes()
        self.invocar(efectos, "caso4")
        self.assertEqual(salida.read_bytes(), antes, "correr dos veces cambió la salida")

    def test_5_errores(self):
        """Tipo que no está en el kit o t fuera de la voz: código 1, con detalle, sin salida."""
        for nombre, efectos in [("tipo", [{"tipo": "no_existe", "t": 1.0}]),
                                ("t", [{"tipo": "ping", "t": 11.0}])]:
            r, j, salida = self.invocar(efectos, "error_" + nombre)
            self.assertEqual(r.returncode, 1, f"{nombre}: {r.stdout}{r.stderr}")
            self.assertTrue(r.stderr.strip(), nombre)
            self.assertFalse(salida.exists(), nombre)
            self.assertFalse(Path(str(salida) + ".json").exists(), nombre)

    def test_6_voz_en_mp4_no_cambia_la_duracion(self):
        """La voz puede venir en mp4: se le extrae el audio sin cambiar la duración (±5 ms)."""
        mp4 = self.dir / "voz ñ.mp4"
        ffmpeg(["-f", "lavfi", "-i", "testsrc2=s=320x240:r=30:d=%.1f" % DUR_VOZ,
                "-i", str(self.voz), "-c:v", "libx264", "-pix_fmt", "yuv420p", "-r", "30",
                "-c:a", "aac", "-ar", str(SR), "-shortest", str(mp4)])
        r, j, salida = self.invocar([{"tipo": "ping", "t": 1.0, "nivel_db": -14}], "caso6",
                                    voz=mp4)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        x = leer_wav(salida, estereo=True)
        self.assertAlmostEqual(len(x) / SR, DUR_VOZ, delta=0.005)


if __name__ == "__main__":
    unittest.main()
