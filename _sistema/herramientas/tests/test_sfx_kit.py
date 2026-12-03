"""Tests de sfx_kit.py (S-031). El kit se sintetiza (numpy + soundfile): se corre el
script en una carpeta temporal con espacio, tilde y ñ y se miden los WAV que produce
(formato, duración, banda por FFT, pico, corriente continua, picos de los tics). Nunca
se usa audio real de Pablo.
"""

import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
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

    def test_f4_archivo_que_no_existe_se_sintetiza(self):
        """S-171: sin el original (y sin red) un sonido base no tumba el kit: se usa el
        sintetizado y `kit.json` lo dice en ese efecto."""
        carpeta = self.kit({"drop": {"archivo": "originales/no-esta.mp3",
                                     "descripcion": "d", "fuente": FUENTE}})
        (carpeta / "kit.json").write_text('{"previo": true}', encoding="utf-8")
        r = corre(carpeta, "--sin-red")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        kit = json.loads((carpeta / "kit.json").read_text(encoding="utf-8"))
        self.assertNotIn("previo", kit)
        self.assertEqual(kit["archivos"]["drop"]["origen"],
                         "sintetizado (falta el original)")
        self.assertEqual(
            hashlib.sha256((carpeta / "drop.wav").read_bytes()).hexdigest(),
            HASHES_SEMILLA_7["drop"], "no es el sintetizado de siempre")
        self.assertFalse((carpeta / "originales" / "no-esta.mp3").exists())

    def test_f5_errores(self):
        # S-171: el original que falta ya no es error (test_g4b); quedan los otros.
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


# S-069: firma de los 7 sintetizados con semilla 7 medida antes del cambio (los WAV del
# kit viejo): el catálogo global no puede tocar la síntesis.
HASHES_SEMILLA_7 = {
    "golpe_grave": "a0916e65c9387f4192f91b4e595bda85cbb679e17e7628c08aa0c3757a6ed012",
    "drop": "365287f39162198784427dcb3f6a522c653623941053945067fbaae2542549e8",
    "ping": "bdcbdb98516b075cefd1bfaed82d5297fd40ed6475ab6558b9ff5860d6341cdc",
    "click": "a9a551fb854153c7bb8fcfd75af3ff93947e06189b1c1a66bff9d0e073bcf228",
    "tics": "9556eb4a330168f97823d812fc4ae83c303ac18777e958bc9589df02d4374527",
    "whoosh": "c78776dc2867b80b86b5ed4ed7980d311303215820b602b63f4e6df3a4e097d8",
    "cierre": "7fe99dfb66912d86b1d73c4784765ccfa4d270294f4ebaff26a905b1dfccaede",
}


class TestKitGlobal(unittest.TestCase):
    """S-069: cualquier nombre de `fuentes.json` es un sonido más del kit y el catálogo
    (`kit.json`) lleva `mas_fuerte_en_s` y `nivel_db` (también en los 7 sintetizados)."""

    def setUp(self):
        self.dir = Path(tempfile.mkdtemp(prefix="global ~ ñ "))

    def kit(self, entradas, originales=None, nombre="kit de ñ"):
        carpeta = self.dir / nombre
        (carpeta / "originales").mkdir(parents=True, exist_ok=True)
        if originales:
            originales(carpeta)
        (carpeta / "fuentes.json").write_text(
            json.dumps(entradas, ensure_ascii=False), encoding="utf-8")
        return carpeta

    def test_g1_sintetizados_iguales_a_antes(self):
        """Los 7 con semilla 7 salen byte a byte iguales que antes del cambio."""
        carpeta = self.dir / "kit base"
        r = corre(carpeta)
        self.assertEqual(r.returncode, 0, r.stderr)
        for nombre, firma in HASHES_SEMILLA_7.items():
            with self.subTest(nombre):
                ruta = carpeta / f"{nombre}.wav"
                self.assertEqual(hashlib.sha256(ruta.read_bytes()).hexdigest(), firma, nombre)

    def test_g2_nombre_nuevo_y_catalogo(self):
        """Un nombre nuevo genera su WAV (mono, 48 kHz, 24 bits, pico −3 dBFS) y su entrada
        en kit.json con `mas_fuerte_en_s` y `nivel_db`; los 7 también llevan los dos campos."""
        carpeta = self.kit(
            {"pop": {"archivo": "originales/pop.wav", "descripcion": "Pop de archivo",
                     "fuente": FUENTE, "nivel_db": -11.5}},
            lambda c: ffmpeg_crea(c / "originales" / "pop.wav",
                                  "sine=frequency=900:duration=0.4:sample_rate=44100"))
        r = corre(carpeta)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("8 sonidos", r.stdout)
        self.assertIn("1 de archivo", r.stdout)

        x, info = onda(carpeta, "pop")
        self.assertEqual(info.samplerate, SR)
        self.assertEqual(info.channels, 1)
        self.assertEqual(info.subtype, "PCM_24")
        self.assertAlmostEqual(dbfs(np.abs(x).max()), -3.0, delta=0.1)
        self.assertAlmostEqual(info.duration, 0.4, delta=0.03)

        kit = json.loads((carpeta / "kit.json").read_text(encoding="utf-8"))
        self.assertEqual(len(kit["archivos"]), 8)
        e = kit["archivos"]["pop"]
        self.assertEqual(e["nivel_db"], -11.5)
        self.assertAlmostEqual(e["mas_fuerte_en_s"], round(e["mas_fuerte_en_s"], 2))
        self.assertGreaterEqual(e["mas_fuerte_en_s"], 0.0)
        self.assertLessEqual(e["mas_fuerte_en_s"], info.duration)
        for nombre in NOMBRES:
            with self.subTest(nombre):
                s = kit["archivos"][nombre]
                self.assertAlmostEqual(s["mas_fuerte_en_s"], round(s["mas_fuerte_en_s"], 2))
                self.assertEqual(s["nivel_db"], -14.0)

    def test_g3_desde_s_max_s_y_sin_quitar_silencio(self):
        """`desde_s`, `max_s` y `quitar_silencio: false` cambian la duración como se espera."""
        def fuente(c):
            # 0,5 s de silencio delante + 1,5 s de tono = 2,0 s de fuente (adelay alarga).
            ffmpeg_crea(c / "originales" / "tono.wav",
                        "sine=frequency=600:duration=1.5:sample_rate=48000", silencio_s=0.5)
        casos = [("completo", {}, 1.5), ("desde_s", {"desde_s": 0.25}, 1.25),
                 ("max_s", {"max_s": 0.5}, 0.5), ("crudo", {"quitar_silencio": False}, 2.0)]
        for nombre, extra, esperado in casos:
            with self.subTest(nombre):
                carpeta = self.kit({"ping": {"archivo": "originales/tono.wav",
                                             "fuente": FUENTE, **extra}},
                                   fuente, nombre="kit " + nombre)
                self.assertEqual(corre(carpeta).returncode, 0)
                _, info = onda(carpeta, "ping")
                self.assertAlmostEqual(info.duration, esperado, delta=0.005,
                                       msg=f"{nombre}: {info.duration:.4f} s")

    def test_g4_errores_dejan_la_carpeta_igual(self):
        """Nombre inválido y archivo corrupto: código 1, nada escrito."""
        casos = [
            ("nombre inválido", {"Mi Sonido": {"archivo": "originales/x.wav", "fuente": FUENTE}},
             lambda c: ffmpeg_crea(c / "originales" / "x.wav",
                                   "sine=frequency=500:duration=0.3:sample_rate=48000"),
             "Mi Sonido"),
            ("archivo corrupto", {"pop": {"archivo": "originales/roto.mp3",
                                          "fuente": FUENTE}},
             lambda c: (c / "originales" / "roto.mp3").write_bytes(b"no es audio"), "roto.mp3"),
        ]
        for titulo, entradas, originales, aguja in casos:
            with self.subTest(titulo):
                carpeta = self.kit(entradas, originales, nombre="kit " + titulo)
                (carpeta / "kit.json").write_text('{"previo": true}', encoding="utf-8")
                antes = (carpeta / "kit.json").read_bytes()
                r = corre(carpeta)
                self.assertEqual(r.returncode, 1, titulo)
                self.assertIn(aguja, r.stdout + r.stderr, titulo)
                self.assertEqual((carpeta / "kit.json").read_bytes(), antes, "pisó kit.json")
                self.assertEqual(list(carpeta.glob("*.wav")), [], "escribió WAV")

    def test_g4b_archivo_que_falta_avisa_y_sigue(self):
        """S-171: si no baja y no hay sintetizado con ese nombre, ese efecto no entra,
        se avisa `FALTA <nombre>: <url>` y el resto del kit se escribe (código 0)."""
        carpeta = self.kit({"pop": {"archivo": "originales/no-esta.wav",
                                    "fuente": FUENTE}})
        (carpeta / "kit.json").write_text('{"previo": true}', encoding="utf-8")
        r = corre(carpeta, "--sin-red")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn(f"FALTA pop: {FUENTE['url']}", r.stdout + r.stderr)
        kit = json.loads((carpeta / "kit.json").read_text(encoding="utf-8"))
        self.assertNotIn("previo", kit)
        self.assertNotIn("pop", kit["archivos"])
        self.assertEqual(sorted(kit["archivos"]), sorted(NOMBRES))
        self.assertEqual(len(list(carpeta.glob("*.wav"))), len(NOMBRES))
        self.assertFalse((carpeta / "originales" / "no-esta.wav").exists())

    def test_g5_pico_en_golpe_llega_al_catalogo(self):
        """S-079: `"pico_en_golpe": true` en `fuentes.json` sale verdadero en `kit.json`; los
        demás (los del archivo que no lo dicen y los 7 sintetizados) salen falsos; y la clave
        no toca los WAV (mismo hash con y sin ella)."""
        def fuente(c):
            ffmpeg_crea(c / "originales" / "w.mp3",
                        "sine=frequency=1000:duration=0.5:sample_rate=44100")
            ffmpeg_crea(c / "originales" / "p.wav",
                        "sine=frequency=700:duration=0.3:sample_rate=48000")

        def entradas(con_marca):
            whoosh = {"archivo": "originales/w.mp3", "descripcion": "Sube",
                      "fuente": FUENTE}
            if con_marca:
                whoosh["pico_en_golpe"] = True
            return {"whoosh": whoosh,
                    "pop": {"archivo": "originales/p.wav", "descripcion": "Pop",
                            "fuente": FUENTE}}

        con = self.kit(entradas(True), fuente, nombre="kit con pico")
        sin = self.kit(entradas(False), fuente, nombre="kit sin pico")
        self.assertEqual(corre(con).returncode, 0)
        self.assertEqual(corre(sin).returncode, 0)

        kit = json.loads((con / "kit.json").read_text(encoding="utf-8"))
        self.assertIs(kit["archivos"]["whoosh"]["pico_en_golpe"], True)
        self.assertIs(kit["archivos"]["pop"]["pico_en_golpe"], False)
        for nombre in NOMBRES:
            if nombre != "whoosh":
                with self.subTest(nombre):
                    self.assertIs(kit["archivos"][nombre]["pico_en_golpe"], False, nombre)

        for nombre in NOMBRES + ["pop"]:
            with self.subTest(nombre):
                self.assertEqual((con / f"{nombre}.wav").read_bytes(),
                                 (sin / f"{nombre}.wav").read_bytes(), nombre)


class ServidorDePrueba:
    """Servidor HTTP local mínimo: sirve un cuerpo fijo, o el estado de error pedido."""

    def __init__(self, cuerpo=b"", estado=200):
        self.cuerpo, self.estado, self.peticiones = cuerpo, estado, []
        dueno = self

        class Manejador(BaseHTTPRequestHandler):
            def do_GET(self):
                dueno.peticiones.append({k.lower(): v for k, v in self.headers.items()})
                self.send_response(dueno.estado)
                self.send_header("Content-Length", str(len(dueno.cuerpo)))
                self.end_headers()
                self.wfile.write(dueno.cuerpo)

            def log_message(self, *args):
                pass

        self.httpd = ThreadingHTTPServer(("127.0.0.1", 0), Manejador)
        self.url = f"http://127.0.0.1:{self.httpd.server_port}/sonido.mp3"
        threading.Thread(target=self.httpd.serve_forever, daemon=True).start()

    def cerrar(self):
        self.httpd.shutdown()
        self.httpd.server_close()


class TestOriginalesSinRedistribuir(unittest.TestCase):
    """S-171: los originales de los efectos salen de git; el kit los baja de su `url`
    cuando puede y, si no, usa el sintetizado del mismo nombre."""

    def setUp(self):
        self.dir = Path(tempfile.mkdtemp(prefix="originales ~ ñ "))

    def kit(self, entradas, nombre="kit"):
        carpeta = self.dir / nombre
        (carpeta / "originales").mkdir(parents=True)
        (carpeta / "fuentes.json").write_text(
            json.dumps(entradas, ensure_ascii=False), encoding="utf-8")
        return carpeta

    def test_s1_sin_red_cae_al_sintetizado_y_avisa_el_que_no_tiene(self):
        carpeta = self.kit({
            "ping": {"archivo": "originales/ping.mp3", "nivel_db": -11.0,
                     "descripcion": "Ping de archivo", "fuente": FUENTE},
            "dinero": {"archivo": "originales/100.mp3", "nivel_db": -9.0,
                       "descripcion": "Dinero",
                       "fuente": dict(FUENTE, url="https://ej/100.mp3")}})
        r = corre(carpeta, "--sin-red")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("FALTA dinero: https://ej/100.mp3", r.stdout + r.stderr)

        kit = json.loads((carpeta / "kit.json").read_text(encoding="utf-8"))
        ping = kit["archivos"]["ping"]
        self.assertEqual(ping["origen"], "sintetizado (falta el original)")
        self.assertEqual(ping["nivel_db"], -11.0)
        self.assertEqual(ping["descripcion"], "Ping de archivo")
        self.assertEqual(
            hashlib.sha256((carpeta / "ping.wav").read_bytes()).hexdigest(),
            HASHES_SEMILLA_7["ping"], "no es el sintetizado de siempre")
        self.assertNotIn("dinero", kit["archivos"])
        self.assertFalse((carpeta / "dinero.wav").exists())
        self.assertFalse((carpeta / "originales" / "100.mp3").exists())

    def test_s2_baja_el_original_y_lo_usa(self):
        ffmpeg_crea(self.dir / "tono.mp3",
                    "sine=frequency=440:duration=0.4:sample_rate=44100")
        servidor = ServidorDePrueba((self.dir / "tono.mp3").read_bytes())
        try:
            carpeta = self.kit({"whoosh": {
                "archivo": "originales/w.mp3", "descripcion": "Bajado",
                "fuente": dict(FUENTE, url=servidor.url)}}, "kit baja")
            r = corre(carpeta)
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            bajado = carpeta / "originales" / "w.mp3"
            self.assertTrue(bajado.exists())
            self.assertEqual(bajado.read_bytes(), (self.dir / "tono.mp3").read_bytes())

            _, info = onda(carpeta, "whoosh")
            self.assertAlmostEqual(info.duration, 0.4, delta=0.03)
            kit = json.loads((carpeta / "kit.json").read_text(encoding="utf-8"))
            self.assertNotIn("origen", kit["archivos"]["whoosh"])
            self.assertEqual(kit["archivos"]["whoosh"]["fuente"]["url"], servidor.url)
            agentes = [p.get("user-agent", "") for p in servidor.peticiones]
            self.assertTrue(any("Mozilla" in a and "Chrome" in a for a in agentes),
                            agentes)
        finally:
            servidor.cerrar()

    def test_s3_si_el_servidor_niega_cae_al_sintetizado(self):
        servidor = ServidorDePrueba(b"prohibido", estado=403)
        try:
            carpeta = self.kit({"ping": {
                "archivo": "originales/ping.mp3",
                "fuente": dict(FUENTE, url=servidor.url)}}, "kit 403")
            r = corre(carpeta)
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            kit = json.loads((carpeta / "kit.json").read_text(encoding="utf-8"))
            self.assertEqual(kit["archivos"]["ping"]["origen"],
                             "sintetizado (falta el original)")
            self.assertFalse((carpeta / "originales" / "ping.mp3").exists())
        finally:
            servidor.cerrar()

    def test_s3b_si_baja_html_en_vez_del_sonido_cae_al_sintetizado(self):
        # S-171: Cloudflare contesta 200 con una página; no es el sonido y no queda en originales.
        servidor = ServidorDePrueba(b"<html>Just a moment...</html>")
        try:
            carpeta = self.kit({"whoosh": {
                "archivo": "originales/whoosh.mp3",
                "fuente": dict(FUENTE, url=servidor.url)}}, "kit html")
            r = corre(carpeta)
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            kit = json.loads((carpeta / "kit.json").read_text(encoding="utf-8"))
            self.assertEqual(kit["archivos"]["whoosh"]["origen"],
                             "sintetizado (falta el original)")
            izquierda = sorted(p.name for p in (carpeta / "originales").iterdir())
            self.assertEqual(izquierda, [], "quedó un archivo que no es el original")
        finally:
            servidor.cerrar()

    def test_s4_con_los_originales_el_kit_es_el_de_hoy(self):
        efectos = RAIZ.parents[1] / "sonidos" / "efectos"
        if not (efectos / "originales").is_dir() or not (efectos / "kit.json").exists():
            self.skipTest("este PC no tiene los originales o el kit")
        carpeta = self.dir / "kit con originales"
        shutil.copytree(efectos / "originales", carpeta / "originales")
        shutil.copy2(efectos / "fuentes.json", carpeta / "fuentes.json")
        r = corre(carpeta, "--sin-red")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual((carpeta / "kit.json").read_bytes(),
                         (efectos / "kit.json").read_bytes())
        kit = json.loads((carpeta / "kit.json").read_text(encoding="utf-8"))
        self.assertEqual(len(kit["archivos"]), 15)
        for nombre in kit["archivos"]:
            with self.subTest(nombre):
                self.assertEqual((carpeta / f"{nombre}.wav").read_bytes(),
                                 (efectos / f"{nombre}.wav").read_bytes(), nombre)


if __name__ == "__main__":
    unittest.main()
