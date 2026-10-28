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

sys.path.insert(0, str(RAIZ))
try:
    import mezclar                     # la herramienta, para probar sus cuentas sin mezclar
finally:
    sys.path.remove(str(RAIZ))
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


def rms_db(x):
    """El nivel (dBFS) de una señal, por su valor eficaz."""
    p = float((np.asarray(x, dtype=float) ** 2).mean())
    return 10 * np.log10(p) if p > 0 else -np.inf


def ventanas_db(x, ms=50, sr=SR):
    """El nivel (dBFS) de cada ventana de `ms` milisegundos de una señal."""
    n = int(ms * sr / 1000)
    v = np.asarray(x, dtype=float)[:len(x) - len(x) % n].reshape(-1, n)
    return 10 * np.log10(np.maximum((v ** 2).mean(axis=1), 1e-20))


def tono_con_pausas(segundos, habla_s, pausa_s, sr=SR, frecuencia=220.0):
    """Ráfagas de tono separadas por silencios (voz sintética, nunca la de Pablo)."""
    n = int(segundos * sr)
    x = np.zeros(n)
    t = 0.0
    while t < segundos:
        ini, fin = int(t * sr), min(n, int((t + habla_s) * sr))
        if fin > ini:
            tt = np.arange(fin - ini) / sr
            rampa = np.minimum(1.0, np.minimum(tt / 0.05, (habla_s - tt) / 0.05))
            x[ini:fin] = 0.3 * np.sin(2 * np.pi * frecuencia * tt) * np.clip(rampa, 0.0, 1.0)
        t += habla_s + pausa_s
    return x


def musica_acorde(segundos, sr=SR):
    """Un acorde con pulso a 2 Hz (música sintética, nunca la de Pablo)."""
    t = np.arange(int(segundos * sr)) / sr
    x = sum(np.sin(2 * np.pi * f * t) for f in (110.0, 138.59, 164.81)) / 3.0
    return 0.4 * x * (0.6 + 0.4 * np.sin(2 * np.pi * 2.0 * t))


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

    def invocar(self, efectos, nombre, voz=None, kit=None, musica=None, estilo=None):
        efx = self.dir / f"{nombre}.json"
        efx.write_text(json.dumps({"efectos": efectos}, ensure_ascii=False), encoding="utf-8")
        salida = self.dir / f"{nombre}.wav"
        pista = Path(str(salida) + ".json")
        for ruta in (salida, pista):
            if ruta.exists():
                ruta.unlink()
        orden = [sys.executable, str(MEZCLAR), str(voz or self.voz), str(efx),
                 str(kit or self.kit), str(estilo or ESTILO), str(salida)]
        if musica is not None:
            orden += ["--musica", str(musica)]
        r = correr(orden)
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


class TestNivelDelCatalogo(Base):
    """S-069: el nivel de cada efecto sale del efecto, del estilo o del catálogo del kit
    (el `nivel_db` de `archivos[tipo]` en `<kit>/kit.json`), y el `.json` dice de dónde."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        # Un kit con un sonido que el estilo no nombra: `pop` solo está en el catálogo.
        cls.kit_extra = cls.dir / "kit extra"
        shutil.copytree(cls.kit, cls.kit_extra)
        shutil.copy(cls.kit / "ping.wav", cls.kit_extra / "pop.wav")
        datos = json.loads((cls.kit_extra / "kit.json").read_text(encoding="utf-8"))
        datos["archivos"]["pop"] = {"tipo": "pop", "nivel_db": -14.0}
        (cls.kit_extra / "kit.json").write_text(
            json.dumps(datos, ensure_ascii=False), encoding="utf-8")

    def test_1_efecto_y_estilo_dan_el_mismo_nivel(self):
        """El `nivel_db` del efecto manda; sin él, el del estilo; los dos dan el mismo audio."""
        r1, j1, s1 = self.invocar([{"tipo": "ping", "t": 2.0, "nivel_db": -14}], "nivel_efecto")
        r2, j2, s2 = self.invocar([{"tipo": "ping", "t": 2.0}], "nivel_estilo")
        self.assertEqual(r1.returncode, 0, r1.stdout + r1.stderr)
        self.assertEqual(r2.returncode, 0, r2.stdout + r2.stderr)
        self.assertEqual(j1["efectos"][0]["nivel_de"], "efecto")
        self.assertEqual(j2["efectos"][0]["nivel_de"], "estilo")
        self.assertAlmostEqual(j1["efectos"][0]["ganancia_db"],
                               j2["efectos"][0]["ganancia_db"], delta=0.01,
                               msg="el plan de hoy (sin nivel_db) cambió de números")
        self.assertEqual(s1.read_bytes(), s2.read_bytes(), "el audio cambió")

    def test_2_catalogo_y_wav_que_falta(self):
        """Un tipo que solo está en el catálogo se mezcla a su `nivel_db`; sin WAV, código 1."""
        r, j, s = self.invocar([{"tipo": "pop", "t": 1.0}], "nivel_catalogo", kit=self.kit_extra)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(j["efectos"][0]["nivel_de"], "catalogo")
        r2, j2, s2 = self.invocar([{"tipo": "pop", "t": 1.0, "nivel_db": -14}],
                                  "nivel_pop_efecto", kit=self.kit_extra)
        self.assertEqual(r2.returncode, 0, r2.stdout + r2.stderr)
        self.assertEqual(j2["efectos"][0]["nivel_de"], "efecto")
        self.assertAlmostEqual(j["efectos"][0]["ganancia_db"],
                               j2["efectos"][0]["ganancia_db"], delta=0.01,
                               msg="el catálogo no aplicó su nivel_db")
        self.assertEqual(s.read_bytes(), s2.read_bytes(), "el audio cambió")

        # `no_existe`: ni el efecto, ni el estilo, ni el catálogo lo dan.
        r, j, s = self.invocar([{"tipo": "no_existe", "t": 1.0}], "nivel_sin_nada")
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("no_existe", r.stderr)
        self.assertFalse(s.exists())

        # `pop` está en el catálogo pero su WAV no está en la carpeta.
        sin_wav = self.dir / "kit sin wav"
        sin_wav.mkdir()
        shutil.copy(self.kit / "ping.wav", sin_wav / "ping.wav")
        (sin_wav / "kit.json").write_text(
            json.dumps({"archivos": {"pop": {"tipo": "pop", "nivel_db": -14.0}}},
                       ensure_ascii=False), encoding="utf-8")
        r, j, s = self.invocar([{"tipo": "pop", "t": 1.0}], "nivel_sin_wav", kit=sin_wav)
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("pop", r.stderr)
        self.assertIn("pop.wav", r.stderr)


class TestMusica(Base):
    """S-071: la cama de música debajo de la voz — el nivel, el ducking y los fundidos que
    pide `audio.musica` del estilo, con la pista que se le pasa a la herramienta."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        # Voz con pausas de 1 s (para ver habla y pausas) y voz que no para (huecos de 0,2 s).
        x = tono_con_pausas(DUR_VOZ, 0.5, 1.0)
        cls.voz_pausas = cls.dir / "voz pausas ñ.wav"
        sf.write(str(cls.voz_pausas), np.stack([x, x], axis=1), SR, subtype="PCM_24")
        cls.voz_pausas_i = medicion(cls.voz_pausas)[0]
        y = tono_con_pausas(DUR_VOZ, 0.8, 0.2)
        cls.voz_seguida = cls.dir / "voz seguida.wav"
        sf.write(str(cls.voz_seguida), np.stack([y, y], axis=1), SR, subtype="PCM_24")
        cls.voz_seguida_i = medicion(cls.voz_seguida)[0]
        # Música: mono 44,1 kHz en MP3 (otra tasa, otro códec y otro canal), y su decodificación
        # como la deja la herramienta (estéreo 48 kHz), que es la que se mide.
        crudo = cls.dir / "musica cruda.wav"
        sf.write(str(crudo), musica_acorde(12.0, 44100), 44100, subtype="PCM_16")
        cls.musica = cls.dir / "musica ñ.mp3"
        ffmpeg(["-i", str(crudo), "-c:a", "libmp3lame", "-b:a", "128k", str(cls.musica)])
        cls.musica48 = cls.dir / "musica 48.wav"
        ffmpeg(["-i", str(cls.musica), "-af",
                "aresample=48000,aformat=sample_fmts=flt:channel_layouts=stereo",
                str(cls.musica48)])
        cls.musica_i = medicion(cls.musica48)[0]
        # Pista corta exacta (3 s) y pista corrupta.
        cls.corta = cls.dir / "corta.wav"
        sf.write(str(cls.corta), musica_acorde(3.0), SR, subtype="PCM_24")
        cls.corrupta = cls.dir / "corrupta.mp3"
        cls.corrupta.write_bytes(b"no es audio \x00\x01" * 40)

    def estilo_con_musica(self, nombre, musica):
        """El estilo real con su `audio.musica` cambiado, en un archivo temporal."""
        datos = json.loads(ESTILO.read_text(encoding="utf-8"))
        datos["audio"]["musica"] = musica
        ruta = self.dir / f"estilo {nombre}.json"
        ruta.write_text(json.dumps(datos, ensure_ascii=False), encoding="utf-8")
        return ruta

    def aislada(self, estilo, nombre, musica):
        """La música sola dentro de la mezcla: la mezcla con música menos la misma sin ella."""
        r1, j1, salida = self.invocar([], nombre + "_con", voz=self.voz_pausas, estilo=estilo,
                                      musica=musica)
        self.assertEqual(r1.returncode, 0, r1.stdout + r1.stderr)
        r2, j2, sin = self.invocar([], nombre + "_sin", voz=self.voz_pausas)
        self.assertEqual(r2.returncode, 0, r2.stdout + r2.stderr)
        self.assertFalse(j1["limitador"], "el limitador corrió: la resta no aísla la música")
        self.assertFalse(j2["limitador"], "el limitador corrió: la resta no aísla la música")
        return leer_wav(salida, estereo=True) - leer_wav(sin, estereo=True)

    def test_1_sin_musica_los_numeros_de_hoy_no_cambian(self):
        """Sin `--musica` y con `audio.musica` en null: el `.json` de hoy, más `musica: null`."""
        r, j, salida = self.invocar([{"tipo": "ping", "t": 2.0, "nivel_db": -14}], "mus1")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(set(j), {"voz", "efectos", "mezcla", "limitador", "objetivo", "musica",
                                  "apilados"})
        self.assertIsNone(j["musica"])
        # Los números que daba la herramienta antes de la cama de música.
        self.assertAlmostEqual(j["mezcla"]["integrado_lufs"], -16.7, delta=0.2)
        self.assertAlmostEqual(j["mezcla"]["rango_lra"], 0.6, delta=0.2)
        self.assertAlmostEqual(j["mezcla"]["pico_verdadero_dbtp"], -9.1, delta=0.2)
        self.assertAlmostEqual(j["efectos"][0]["ganancia_db"], -15.45, delta=0.2)
        self.assertFalse(j["limitador"])

    def test_2_nivel_bajo_la_voz_y_ducking_en_las_pausas(self):
        """La música queda a `nivel_db` de la voz mientras hay habla y `ducking_db` más arriba
        en las pausas; la ganancia que lo logra se mide sin mezclar y en el `.json`."""
        nivel, ducking = -24.0, 6.0
        estilo = self.estilo_con_musica("nivel", {"nivel_db": nivel, "ducking_db": ducking})
        base, en_pausas = mezclar.nivel_musica(self.voz_pausas_i, self.musica_i, nivel, ducking)
        self.assertAlmostEqual(base, self.voz_pausas_i + nivel - self.musica_i, delta=0.01)
        self.assertAlmostEqual(en_pausas, base + ducking, delta=0.01)
        # La música sola con esa ganancia queda a `nivel_db` de la voz.
        ganada = self.dir / "musica ganada.wav"
        ffmpeg(["-i", str(self.musica48), "-af", "volume=%.4fdB" % base, str(ganada)])
        self.assertAlmostEqual(medicion(ganada)[0], self.voz_pausas_i + nivel, delta=TOL_LU)

        r, j, salida = self.invocar([], "mus2", voz=self.voz_pausas, estilo=estilo,
                                    musica=self.musica)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertAlmostEqual(j["musica"]["con_voz_lufs"], self.voz_pausas_i + nivel,
                               delta=TOL_LU, msg=json.dumps(j["musica"], ensure_ascii=False))
        self.assertAlmostEqual(j["musica"]["en_pausas_lufs"],
                               self.voz_pausas_i + nivel + ducking, delta=TOL_LU,
                               msg=json.dumps(j["musica"], ensure_ascii=False))

    def test_3_pista_mas_corta_se_repite_sin_huecos(self):
        """Una pista de 3 s con una voz de 10 s da 4 vueltas y ninguna ventana de 50 ms de la
        música por debajo de −60 dBFS (el cruce de las vueltas no deja huecos)."""
        estilo = self.estilo_con_musica("corta", {"nivel_db": -24, "ducking_db": 0,
                                                  "entra_s": 0.0, "fundido_entrada_s": 0.0,
                                                  "fundido_salida_s": 0.0})
        r, j, salida = self.invocar([], "mus3", voz=self.voz_pausas, estilo=estilo,
                                    musica=self.corta)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(j["musica"]["vueltas"], 4)
        aislada = self.aislada(estilo, "mus3", self.corta)
        self.assertGreater(ventanas_db(aislada[:, 0]).min(), -60.0,
                           "hay un hueco en las vueltas de la música")

    def test_4_fundido_de_entrada_y_de_salida(self):
        """Los primeros y los últimos 100 ms de la música quedan al menos 12 dB por debajo de
        su nivel medio."""
        estilo = self.estilo_con_musica("fundidos", {"nivel_db": -24, "ducking_db": 0,
                                                     "entra_s": 0.0, "fundido_entrada_s": 0.5,
                                                     "fundido_salida_s": 1.5})
        aislada = self.aislada(estilo, "mus4", self.musica)[:, 0]
        medio = rms_db(aislada)
        self.assertLess(rms_db(aislada[:int(0.1 * SR)]) - medio, -12.0, "sin fundido de entrada")
        self.assertLess(rms_db(aislada[-int(0.1 * SR):]) - medio, -12.0, "sin fundido de salida")

    def test_5_el_pico_de_la_mezcla_no_pasa_el_techo(self):
        """Con música y efectos que se enciman, el pico verdadero no pasa `audio.voz.tp_max`."""
        estilo = self.estilo_con_musica("pico", {"nivel_db": -6, "ducking_db": 6})
        efectos = [{"tipo": "golpe_grave", "t": t, "nivel_db": 6} for t in (1.0, 1.05, 1.1)]
        r, j, salida = self.invocar(efectos, "mus5", voz=self.voz_pausas, estilo=estilo,
                                    musica=self.musica)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertLessEqual(medicion(salida)[2], -1.0 + 1e-6,
                             "el pico verdadero pasó el techo del estilo")

    def test_6_los_cuatro_casos_de_musica(self):
        """`--musica` y `audio.musica`: los cuatro cruces, con su código, su mensaje y su salida."""
        definida = self.estilo_con_musica("cuatro", {"nivel_db": -24})
        # (1) Sin música en el estilo y sin `--musica`: como siempre.
        r, j, salida = self.invocar([], "c1", voz=self.voz_pausas)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIsNone(j["musica"])
        self.assertNotIn("AVISO", r.stdout + r.stderr)
        # (2) Con música en el estilo y sin `--musica`: se mezcla sin música y se avisa.
        r, j, salida = self.invocar([], "c2", voz=self.voz_pausas, estilo=definida)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIsNone(j["musica"])
        self.assertIn("AVISO", r.stdout + r.stderr)
        # (3) Con `--musica` y sin música en el estilo: no se mezcla.
        r, j, salida = self.invocar([], "c3", voz=self.voz_pausas, musica=self.musica)
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("no lleva música", r.stderr)
        self.assertFalse(salida.exists())
        # (4) Con las dos: la cama entra y el `.json` cuenta cómo.
        r, j, salida = self.invocar([], "c4", voz=self.voz_pausas, estilo=definida,
                                    musica=self.musica)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(set(j["musica"]),
                         {"archivo", "duracion_pista_s", "vueltas", "ganancia_db",
                          "con_voz_lufs", "en_pausas_lufs", "entra_s", "fundidos_s"})
        self.assertEqual(j["musica"]["fundidos_s"], [0.5, 1.5])

    def test_7_pista_corrupta_no_deja_salida(self):
        """Una pista que FFmpeg no decodifica: código 1 con la ruta y sin escribir la salida."""
        estilo = self.estilo_con_musica("corrupta", {"nivel_db": -24})
        r, j, salida = self.invocar([], "mus7", voz=self.voz_pausas, estilo=estilo,
                                    musica=self.corrupta)
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn(self.corrupta.name, r.stderr)
        self.assertFalse(salida.exists())
        self.assertFalse(Path(str(salida) + ".json").exists())

    def test_8_voz_que_no_para_no_sube_la_musica(self):
        """Sin pausas de 0,6 s no hay ducking: la música queda entera al nivel del habla."""
        _, pausas = mezclar.tramos_voz(leer_wav(self.voz_pausas, estereo=True)[:, 0])
        self.assertTrue(pausas, "la voz con pausas de 1 s debería dar al menos una")
        self.assertGreaterEqual(max(f - i for i, f in pausas), 0.6 - 0.05)
        _, sin_pausas = mezclar.tramos_voz(leer_wav(self.voz_seguida, estereo=True)[:, 0])
        self.assertEqual(sin_pausas, [], "los huecos de 0,2 s no son pausas")
        estilo = self.estilo_con_musica("seguida", {"nivel_db": -24, "ducking_db": 6})
        r, j, salida = self.invocar([], "mus8", voz=self.voz_seguida, estilo=estilo,
                                    musica=self.musica)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIsNone(j["musica"]["en_pausas_lufs"], "no hay pausas: no hay subida")
        self.assertAlmostEqual(j["musica"]["con_voz_lufs"], self.voz_seguida_i - 24,
                               delta=TOL_LU)


def crear_riser(ruta, dur=1.5, pico_s=1.0, meseta_s=0.05, caida_s=0.25, sr=SR):
    """Un sonido que sube hacia su golpe: la amplitud crece hasta `pico_s`, se mantiene una
    ventana (`meseta_s`) y cae (S-079). Su ventana de 50 ms más fuerte es la que empieza en
    `pico_s`: sin la meseta la ventana que TERMINA en el pico tiene más energía (el pico está
    en el borde) y el punto más fuerte caería una ventana antes."""
    t = np.arange(int(dur * sr)) / sr
    env = np.where(t < pico_s, t / pico_s,
                   np.where(t <= pico_s + meseta_s, 1.0,
                            np.maximum(0.0, 1.0 - (t - pico_s - meseta_s) / caida_s)))
    sf.write(str(ruta), 0.9 * np.sin(2 * np.pi * 300.0 * t) * env, sr, subtype="PCM_24")


def ventana_mas_fuerte_s(x, ms=50, sr=SR):
    """El inicio (s) de la ventana de 50 ms más fuerte de una señal (S-079)."""
    return float(int(np.argmax(ventanas_db(x, ms, sr)))) * ms / 1000.0


class TestPicoEnGolpe(Base):
    """S-079: un sonido que sube hacia su golpe (`pico_en_golpe` en el catálogo) se pone para
    que su punto más fuerte caiga en su `t`; los demás, como hoy; y `apilados` avisa cuando
    más de dos efectos caen en el mismo instante."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        entry = {"tipo": "riser", "nivel_db": -14.0, "mas_fuerte_en_s": 1.0}
        # Con la marca, sin la marca y con un kit de antes (sin la clave).
        for nombre, marca in (("kit riser", True), ("kit riser falso", False),
                              ("kit riser viejo", None)):
            carpeta = cls.dir / nombre
            shutil.copytree(cls.kit, carpeta)
            crear_riser(carpeta / "riser.wav")
            datos = json.loads((carpeta / "kit.json").read_text(encoding="utf-8"))
            datos["archivos"]["riser"] = dict(entry)
            if marca is not None:
                datos["archivos"]["riser"]["pico_en_golpe"] = marca
            (carpeta / "kit.json").write_text(json.dumps(datos, ensure_ascii=False),
                                              encoding="utf-8")
            setattr(cls, nombre.replace(" ", "_"), carpeta)
        # Un kit con `pop` (el estilo no lo nombra) para el aviso de apilados.
        cls.kit_apilados = cls.dir / "kit apilados"
        shutil.copytree(cls.kit, cls.kit_apilados)
        shutil.copy(cls.kit / "ping.wav", cls.kit_apilados / "pop.wav")
        datos = json.loads((cls.kit_apilados / "kit.json").read_text(encoding="utf-8"))
        datos["archivos"]["pop"] = {"tipo": "pop", "nivel_db": -14.0}
        (cls.kit_apilados / "kit.json").write_text(json.dumps(datos, ensure_ascii=False),
                                                   encoding="utf-8")

    def aislado(self, efectos, nombre, kit):
        """El efecto solo dentro de la mezcla: la mezcla menos la misma voz sin efectos."""
        r, j, salida = self.invocar(efectos, nombre, kit=kit)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        r2, _, sola = self.invocar([], nombre + " voz", kit=kit)
        self.assertEqual(r2.returncode, 0, r2.stdout + r2.stderr)
        return j, leer_wav(salida, estereo=True) - leer_wav(sola, estereo=True)

    def test_2_con_la_marca_el_mas_fuerte_cae_en_su_t(self):
        """Un riser (más fuerte en 1,0 s) en t=3,0: `inicio_s` = 2,0 y su ventana más fuerte
        queda en 3,0 s, no en 4,0."""
        j, aislado = self.aislado([{"tipo": "riser", "t": 3.0, "nivel_db": -14}],
                                  "pico2", self.kit_riser)
        self.assertAlmostEqual(j["efectos"][0]["inicio_s"], 2.0, delta=0.01,
                               msg=json.dumps(j, ensure_ascii=False))
        self.assertAlmostEqual(ventana_mas_fuerte_s(aislado[:, 0]), 3.0, delta=0.05)

    def test_3_sin_la_marca_empieza_en_su_t(self):
        """El mismo riser sin la marca: arranca en t=3,0 y su punto más fuerte cae en 4,0."""
        j, aislado = self.aislado([{"tipo": "riser", "t": 3.0, "nivel_db": -14}],
                                  "pico3", self.kit_riser_falso)
        self.assertAlmostEqual(j["efectos"][0]["inicio_s"], 3.0, delta=0.01,
                               msg=json.dumps(j, ensure_ascii=False))
        self.assertAlmostEqual(ventana_mas_fuerte_s(aislado[:, 0]), 4.0, delta=0.05)

    def test_4_adelantado_que_empezaria_antes_de_cero(self):
        """Con la marca y t=0,4 (empezaría en −0,6): no falla, empieza en 0 y su punto más
        fuerte queda en 0,4."""
        j, aislado = self.aislado([{"tipo": "riser", "t": 0.4, "nivel_db": -14}],
                                  "pico4", self.kit_riser)
        self.assertAlmostEqual(j["efectos"][0]["inicio_s"], 0.0, delta=0.01,
                               msg=json.dumps(j, ensure_ascii=False))
        self.assertAlmostEqual(ventana_mas_fuerte_s(aislado[:, 0]), 0.4, delta=0.05)

    def test_5_kit_de_antes_sin_la_clave_da_lo_de_hoy(self):
        """Un `kit.json` sin `pico_en_golpe`: mismos números y mismo audio que uno con la
        clave en falso."""
        efectos = [{"tipo": "riser", "t": 3.0, "nivel_db": -14}]
        r1, j1, s1 = self.invocar(efectos, "pico5_viejo", kit=self.kit_riser_viejo)
        r2, j2, s2 = self.invocar(efectos, "pico5_falso", kit=self.kit_riser_falso)
        self.assertEqual(r1.returncode, 0, r1.stdout + r1.stderr)
        self.assertEqual(r2.returncode, 0, r2.stdout + r2.stderr)
        self.assertAlmostEqual(j1["efectos"][0]["inicio_s"], 3.0, delta=0.01,
                               msg=json.dumps(j1, ensure_ascii=False))
        self.assertEqual(j1["apilados"], [])
        self.assertEqual(j1["efectos"], j2["efectos"], "el kit sin la clave no dio lo de hoy")
        self.assertEqual(s1.read_bytes(), s2.read_bytes(), "el audio cambió")

    def test_6_apilados_avisa_y_sale_cero(self):
        """Tres efectos a 5,00, 5,02 y 5,04: un `AVISO` que nombra los tres, código 0 y un
        elemento en `apilados`. Dos juntos: sin aviso."""
        r, j, salida = self.invocar([{"tipo": "ping", "t": 5.00, "nivel_db": -14},
                                     {"tipo": "pop", "t": 5.02, "nivel_db": -14},
                                     {"tipo": "whoosh", "t": 5.04, "nivel_db": -14}],
                                    "pico6", kit=self.kit_apilados)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertTrue(salida.is_file(), r.stdout + r.stderr)
        apilados = j["apilados"]
        self.assertEqual(len(apilados), 1, json.dumps(j, ensure_ascii=False))
        self.assertEqual(set(apilados[0]["tipos"]), {"ping", "pop", "whoosh"})
        aviso = [l for l in (r.stdout + r.stderr).splitlines() if "AVISO" in l]
        self.assertEqual(len(aviso), 1, r.stdout + r.stderr)
        self.assertIn("3 efectos", aviso[0])
        for tipo in ("ping", "pop", "whoosh"):
            self.assertIn(tipo, aviso[0])

        # Dos efectos juntos: no hay nada que avisar.
        r2, j2, _ = self.invocar([{"tipo": "ping", "t": 5.00, "nivel_db": -14},
                                  {"tipo": "whoosh", "t": 5.02, "nivel_db": -14}],
                                 "pico6_dos", kit=self.kit_apilados)
        self.assertEqual(r2.returncode, 0, r2.stdout + r2.stderr)
        self.assertEqual(j2["apilados"], [])
        self.assertNotIn("AVISO", r2.stdout + r2.stderr)

    def test_7_mezclar_dos_veces_no_cambia_el_json(self):
        """Correr la misma mezcla otra vez deja el mismo `<salida>.json`, `apilados`
        incluido."""
        efectos = [{"tipo": "riser", "t": 3.0, "nivel_db": -14},
                   {"tipo": "ping", "t": 6.0, "nivel_db": -14}]
        r1, j1, s1 = self.invocar(efectos, "pico7", kit=self.kit_riser)
        self.assertEqual(r1.returncode, 0, r1.stdout + r1.stderr)
        self.assertEqual(j1["apilados"], [])
        primero = Path(str(s1) + ".json").read_bytes()
        r2, j2, s2 = self.invocar(efectos, "pico7", kit=self.kit_riser)
        self.assertEqual(r2.returncode, 0, r2.stdout + r2.stderr)
        self.assertEqual(j2["apilados"], [])
        self.assertEqual(Path(str(s2) + ".json").read_bytes(), primero,
                         "correr dos veces cambió el .json")


def dos_frecuencias(segundos=60.0, corte_s=10.0, sr=44100):
    """Un tono de 300 Hz que pasa a 900 Hz en el segundo `corte_s` (musica sintetica)."""
    t = np.arange(int(segundos * sr)) / sr
    return 0.3 * np.sin(2 * np.pi * np.where(t < corte_s, 300.0, 900.0) * t)


def frecuencia_dominante(x, t, ancho=0.5, sr=SR):
    """La frecuencia mas fuerte (Hz) de la ventana de `ancho` s que empieza en `t`."""
    w = np.asarray(x, dtype=float)
    if w.ndim > 1:
        w = w.mean(axis=1)
    tramo = w[int(t * sr):int((t + ancho) * sr)]
    tramo = tramo * np.hanning(len(tramo))
    return float(np.fft.rfftfreq(len(tramo), 1.0 / sr)
                 [int(np.argmax(np.abs(np.fft.rfft(tramo))))])


def nivel_en(x, frecuencia, t=1.0, ancho=1.0, sr=SR):
    """El nivel (dB) de una frecuencia en la ventana de `ancho` s que empieza en `t`."""
    w = np.asarray(x, dtype=float)
    if w.ndim > 1:
        w = w.mean(axis=1)
    tramo = w[int(t * sr):int((t + ancho) * sr)] * np.hanning(int(ancho * sr))
    esp = np.abs(np.fft.rfft(tramo)) / max(1, len(tramo))
    fr = np.fft.rfftfreq(len(tramo), 1.0 / sr)
    i = int(np.argmin(np.abs(fr - frecuencia)))
    return 20 * np.log10(esp[max(0, i - 2):i + 3].max() + 1e-20)


class TestSinVoz(Base):
    """S-163: un video sin voz — la musica es la base al objetivo del estilo, empieza en el
    segundo de la pista que se dice, el audio del corte no entra y los efectos se refieren a
    la musica ya ajustada. `--musica-desde` tambien vale con voz."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        audio = json.loads(ESTILO.read_text(encoding="utf-8"))["audio"]
        cls.lufs = float(audio["voz"]["lufs"])
        cls.tp_max = float(audio["voz"]["tp_max"])
        cls.estilo = cls.estilo_con_musica(
            "sin voz", {"nivel_db": -20.0, "ducking_db": 6.0, "entra_s": 0.0,
                        "fundido_entrada_s": 0.0, "fundido_salida_s": 0.0})
        cls.corte_sin_audio = cls.dir / "corte sin audio.mp4"
        ffmpeg(["-f", "lavfi", "-i", "testsrc2=s=160x120:r=10:d=20", "-c:v", "libx264",
                "-pix_fmt", "yuv420p", str(cls.corte_sin_audio)])
        cls.corte_con_audio = cls.dir / "corte con audio ñ.mp4"
        ffmpeg(["-f", "lavfi", "-i", "testsrc2=s=160x120:r=10:d=20",
                "-f", "lavfi", "-i", "sine=frequency=2500:sample_rate=48000:duration=20",
                "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
                "-shortest", str(cls.corte_con_audio)])
        cls.musica = cls.dir / "musica 60 ñ.wav"
        sf.write(str(cls.musica), dos_frecuencias(60.0), 44100, subtype="PCM_16")

    @classmethod
    def estilo_con_musica(cls, nombre, musica):
        datos = json.loads(ESTILO.read_text(encoding="utf-8"))
        datos["audio"]["musica"] = musica
        ruta = cls.dir / f"estilo {nombre}.json"
        ruta.write_text(json.dumps(datos, ensure_ascii=False), encoding="utf-8")
        return ruta

    def invocar(self, efectos, nombre, voz=None, musica=None, estilo=None,
                sin_voz=False, desde=None):
        """Como `Base.invocar`, con las opciones nuevas y el corte sin voz por defecto."""
        efx = self.dir / f"{nombre}.json"
        efx.write_text(json.dumps({"efectos": efectos}, ensure_ascii=False), encoding="utf-8")
        salida = self.dir / f"{nombre}.wav"
        pista = Path(str(salida) + ".json")
        for ruta in (salida, pista):
            if ruta.exists():
                ruta.unlink()
        orden = [sys.executable, str(MEZCLAR), str(voz or self.corte_sin_audio), str(efx),
                 str(self.kit), str(estilo or self.estilo), str(salida)]
        if musica is not None:
            orden += ["--musica", str(musica)]
        if sin_voz:
            orden += ["--sin-voz"]
        if desde is not None:
            orden += ["--musica-desde", str(desde)]
        r = correr(orden)
        datos = json.loads(pista.read_text(encoding="utf-8")) if pista.exists() else None
        return r, datos, salida

    def test_1_sin_voz_la_musica_es_la_base_al_objetivo_y_desde_su_segundo(self):
        """Corte sin audio de 20 s y pista de 60 s con `--sin-voz --musica-desde 10`: dura
        20 s (±1 muestra), queda en `audio.voz.lufs` (±0,5 LU) bajo `tp_max`, y la musica
        empieza en el segundo 10 de la pista (300 Hz hasta el 10, 900 Hz despues)."""
        r, j, salida = self.invocar([], "sv1", musica=self.musica, sin_voz=True, desde=10,
                                    estilo=self.estilo)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertTrue(salida.is_file(), r.stdout + r.stderr)
        self.assertEqual(j["modo"], "sin_voz", json.dumps(j, ensure_ascii=False))
        self.assertEqual(j["musica"]["desde_s"], 10)
        x = leer_wav(salida, estereo=True)
        self.assertAlmostEqual(len(x) / SR, 20.0, delta=1.0 / SR,
                               msg=f"la mezcla dura {len(x) / SR:.6f} s")
        integrado, _, pico = medicion(salida)
        self.assertAlmostEqual(integrado, self.lufs, delta=0.5,
                               msg=json.dumps(j.get("mezcla"), ensure_ascii=False))
        self.assertLessEqual(pico, self.tp_max + 1e-6, "el pico verdadero paso el techo")
        self.assertAlmostEqual(frecuencia_dominante(x, 1.0), 900.0, delta=5.0,
                               msg="la musica no empieza en el segundo 10 de la pista")
        self.assertAlmostEqual(frecuencia_dominante(x, 15.0), 900.0, delta=5.0)
        # Idempotencia: la misma invocacion deja la misma salida.
        antes = salida.read_bytes()
        r2, _, _ = self.invocar([], "sv1", musica=self.musica, sin_voz=True, desde=10,
                                estilo=self.estilo)
        self.assertEqual(r2.returncode, 0, r2.stdout + r2.stderr)
        self.assertEqual(salida.read_bytes(), antes, "correr dos veces cambio la salida")

    def test_2_el_audio_del_corte_no_entra_a_la_mezcla(self):
        """Un corte CON audio (un tono de 2500 Hz) y `--sin-voz`: en la mezcla no aparece
        ese tono (queda 40 dB bajo la musica) y la duracion es la del corte."""
        r, j, salida = self.invocar([], "sv2", voz=self.corte_con_audio, musica=self.musica,
                                    sin_voz=True, estilo=self.estilo)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(j["modo"], "sin_voz", json.dumps(j, ensure_ascii=False))
        x = leer_wav(salida, estereo=True)
        self.assertAlmostEqual(len(x) / SR, 20.0, delta=1.0 / SR)
        ajeno = nivel_en(x, 2500.0) - nivel_en(x, 300.0)
        self.assertLess(ajeno, -40.0, "el audio del corte entro a la mezcla")

    def test_3_el_efecto_entra_en_su_muestra_al_nivel_del_estilo(self):
        """Un ping en t=5: arranca en 5,000 s (±2 ms) y queda a `audio.sfx.niveles_db.ping`
        de la musica ya ajustada (±1 dB)."""
        r, j, salida = self.invocar([{"tipo": "ping", "t": 5.0}], "sv3", musica=self.musica,
                                    sin_voz=True, estilo=self.estilo)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        r2, j2, base = self.invocar([], "sv3_base", musica=self.musica, sin_voz=True,
                                    estilo=self.estilo)
        self.assertEqual(r2.returncode, 0, r2.stdout + r2.stderr)
        self.assertEqual(j["efectos"][0]["nivel_de"], "estilo")
        mezcla, sola = leer_wav(salida, estereo=True), leer_wav(base, estereo=True)
        self.assertEqual(mezcla.shape, sola.shape, "la mezcla cambio de largo")
        aislado = mezcla - sola
        ping = leer_wav(self.kit / "ping.wav")
        esperado = int(round(5.0 * SR))
        ini, fin = esperado - 960, esperado + len(ping) + 960
        corr = np.correlate(aislado[ini:fin, 0], ping, mode="valid")
        arranque = ini + int(np.argmax(np.abs(corr)))
        self.assertLessEqual(abs(arranque - esperado), int(TOL_MS * SR),
                             f"el ping arranca en {arranque / SR:.4f} s")
        medido = sonoridad(aislado[esperado:esperado + len(ping)])
        self.assertAlmostEqual(medido, self.lufs - 14.0, delta=1.0,
                               msg=json.dumps(j["efectos"][0], ensure_ascii=False))

    def test_4_sin_voz_sin_pista_y_desde_fuera_de_la_pista(self):
        """`--sin-voz` sin `--musica`, y `--musica-desde` mas alla de la pista: codigo 1,
        con detalle y sin salida."""
        r, j, salida = self.invocar([], "sv4_sin_pista", sin_voz=True, estilo=self.estilo)
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("sin voz", r.stderr)
        self.assertIn("música", r.stderr)
        self.assertFalse(salida.exists())
        self.assertFalse(Path(str(salida) + ".json").exists())

        r, j, salida = self.invocar([], "sv4_desde", musica=self.musica, sin_voz=True,
                                    desde=70, estilo=self.estilo)
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertTrue(r.stderr.strip(), "sin detalle del error")
        self.assertFalse(salida.exists())
        self.assertFalse(Path(str(salida) + ".json").exists())

    def test_5_con_voz_la_pista_empieza_donde_se_dice(self):
        """Con voz y `--musica-desde 10`: la musica empieza en el segundo 10 de la pista
        (900 Hz desde el arranque) y el resto queda como hoy."""
        estilo = self.estilo_con_musica(
            "con voz", {"nivel_db": -24.0, "ducking_db": 0, "entra_s": 0.0,
                        "fundido_entrada_s": 0.0, "fundido_salida_s": 0.0})
        r, j, salida = self.invocar([], "sv5", voz=self.voz, musica=self.musica, desde=10,
                                    estilo=estilo)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(j["modo"], "voz", json.dumps(j, ensure_ascii=False))
        self.assertEqual(j["musica"]["desde_s"], 10)
        self.assertAlmostEqual(j["musica"]["con_voz_lufs"], self.voz_i - 24.0, delta=TOL_LU)
        r2, _, sin = self.invocar([], "sv5_sin", voz=self.voz, estilo=estilo)
        self.assertEqual(r2.returncode, 0, r2.stdout + r2.stderr)
        aislada = leer_wav(salida, estereo=True) - leer_wav(sin, estereo=True)
        self.assertAlmostEqual(len(aislada) / SR, DUR_VOZ, delta=0.005)
        self.assertAlmostEqual(frecuencia_dominante(aislada, 1.0), 900.0, delta=5.0,
                               msg="la musica no empieza en el segundo 10 de la pista")

    def test_6_sin_voz_y_estilo_sin_fundidos_mezcla_igual_y_avisa(self):
        """`--sin-voz --musica` con un estilo cuyo `audio.musica` es null: mezcla igual, sin
        fundidos (0 y 0), con el aviso impreso y en el `.json`."""
        r, j, salida = self.invocar([], "sv6", musica=self.musica, sin_voz=True,
                                    estilo=ESTILO)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        aviso = "el estilo no dice fundidos de musica: sin fundidos"
        self.assertIn(aviso, r.stdout + r.stderr)
        self.assertEqual(j["aviso"], aviso, json.dumps(j, ensure_ascii=False))
        self.assertEqual(j["musica"]["fundidos_s"], [0.0, 0.0])
        x = leer_wav(salida, estereo=True)
        self.assertAlmostEqual(len(x) / SR, 20.0, delta=1.0 / SR)
        self.assertAlmostEqual(medicion(salida)[0], self.lufs, delta=0.5)
        self.assertGreater(rms_db(x[:int(0.1 * SR)]) - rms_db(x), -3.0,
                           "la musica arranca con un fundido que el estilo no pide")

    def test_7_musica_desde_sin_pista_es_error(self):
        """`--musica-desde` sin `--musica`: codigo 1, con detalle y sin salida."""
        r, j, salida = self.invocar([], "sv7", voz=self.voz, desde=10, estilo=ESTILO)
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("--musica", r.stderr)
        self.assertFalse(salida.exists())
        self.assertFalse(Path(str(salida) + ".json").exists())


if __name__ == "__main__":
    unittest.main()
