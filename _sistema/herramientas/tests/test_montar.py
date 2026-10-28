"""Tests de montar.py (S-028): el corte del raw según la lista de cortes (B08). Video
sintético de 10 s hecho con FFmpeg: testsrc2 1920 × 1080 con rotación de 90° en la
metadata (el raw del piloto es vertical guardado como horizontal), un destello blanco de
un cuadro y un pitido de 50 ms cada segundo en t = 0,5; 1,5; …, sobre una cama de ruido
marrón (el fondo con el que se mide el clic de los cortes). Carpeta temporal con tildes,
ñ y espacios.

Los pitidos caen, en el montaje de los tres segmentos, en 0,5 (2,5 del raw), 1,5 (5,5 del
raw) y 2,6 (0,5 del raw).
"""

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np

RAIZ = Path(__file__).resolve().parents[1]
MONTAR = RAIZ / "montar.py"

FPS, SR, TOTAL = 30, 48000, 10.0
PITIDOS = [0.5 + n for n in range(10)]
# El sine de FFmpeg sale a 0,125 de pico: con volumen 4 el pitido queda en ~0,5.
VOL_PITIDO = 4
# `anoisesrc` de color marrón: el fondo del sintético (pico ~0,05, saltos de ~0,004).
AMP_RUIDO = 0.05

# Los tres segmentos del caso 1, en tiempo del raw: 1,0 + 1,5 + 0,8 = 3,3 s.
SEGMENTOS = [(2.0, 3.0), (5.0, 6.5), (0.4, 1.2)]
ESPERADOS = [0.5, 1.5, 2.6]        # los pitidos del montaje
BORDES = [0.0, 1.0, 2.5, 3.3]      # los cortes del montaje (el 0 y el 3,3 son los extremos)
# Ventanas limpias: sin pitido (0,5 / 1,5 / 2,6) ni corte (0,0 / 1,0 / 2,5 / 3,3) cerca.
LIMPIAS = [0.2, 0.7, 1.2, 1.8, 2.9]
# Medido con el fundido de 8 ms: dentro de los ±5 ms del corte la señal queda en 0,5-0,6
# del fondo (el fundido la apaga a 5/8 = 0,625, que es lo que mide). Sin fundido el salto
# sube a 1,1-3,5 y con 4 ms a 0,9: el corte se escucha.
TOLERANCIA_CLIC = 0.7


def ffmpeg(args):
    r = subprocess.run(["ffmpeg", "-y", "-v", "error"] + args, capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    if r.returncode != 0:
        raise RuntimeError("ffmpeg falló: " + r.stderr)


def sintetico(ruta):
    """10 s de testsrc2 1920 × 1080 con destellos y pitidos, rotado por metadata."""
    flashes = "+".join("between(t,%.4f,%.4f)" % (t, t + 1.0 / FPS) for t in PITIDOS)
    n = len(PITIDOS)
    entradas, partes = [], []
    for i, t in enumerate(PITIDOS):
        entradas += ["-f", "lavfi", "-i",
                     "sine=frequency=1000:sample_rate=%d:duration=0.05" % SR]
        partes.append("[%d:a]volume=%s,adelay=%d:all=1[p%d]" % (i, VOL_PITIDO, int(t * 1000), i))
    entradas += ["-f", "lavfi", "-i",
                 "anoisesrc=color=brown:amplitude=%s:seed=1234:sample_rate=%d:duration=%.1f"
                 % (AMP_RUIDO, SR, TOTAL)]
    partes.append("[%d:a]volume=1[fondo]" % n)
    partes.append("".join("[p%d]" % i for i in range(n))
                  + "[fondo]amix=inputs=%d:normalize=0:duration=longest[mezcla]" % (n + 1))
    filtro = ("[%d:v][%d:v]overlay=0:0:enable='%s'[mv];" % (n + 1, n + 2, flashes)
              + ";".join(partes))
    plano = Path(str(ruta) + ".plano.mp4")
    ffmpeg(entradas
           + ["-f", "lavfi", "-i", "testsrc2=s=1920x1080:r=%d:d=%.1f" % (FPS, TOTAL),
              "-f", "lavfi", "-i", "color=c=white:s=1920x1080:r=%d:d=%.1f" % (FPS, TOTAL),
              "-filter_complex", filtro, "-map", "[mv]", "-map", "[mezcla]",
              "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", "-r", str(FPS),
              "-c:a", "aac", "-ar", str(SR), "-b:a", "192k", str(plano)])
    # La rotación va en la metadata (no en los píxeles): es el caso del raw del piloto.
    ffmpeg(["-display_rotation", "90", "-i", str(plano), "-c", "copy", str(ruta)])
    plano.unlink()


def audio(ruta):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(ruta), "-vn", "-ac", "1",
                        "-ar", str(SR), "-f", "s16le", "-"], capture_output=True)
    return np.frombuffer(r.stdout, dtype="<i2").astype(np.float64) / 32768.0


def brillo(ruta):
    """El brillo medio de cada cuadro del video (16 × 16 en gris)."""
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(ruta), "-an", "-vf", "scale=16:16",
                        "-f", "rawvideo", "-pix_fmt", "gray", "-"], capture_output=True)
    return np.frombuffer(r.stdout, dtype=np.uint8).reshape(-1, 256).mean(axis=1)


def sonda(ruta):
    r = subprocess.run(["ffprobe", "-v", "error", "-print_format", "json", "-show_format",
                        "-show_streams", str(ruta)], capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    if r.returncode != 0:
        raise RuntimeError("ffprobe falló: " + r.stderr)
    return json.loads(r.stdout)


class Base(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.dir = Path(tempfile.mkdtemp(prefix="montar ~ ñ "))
        cls.raw = cls.dir / "raw con tilde ñ.mp4"
        sintetico(cls.raw)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.dir, ignore_errors=True)

    def correr(self, nombre, segmentos=SEGMENTOS, archivo="corte.mp4", *opts):
        cortes = self.dir / (nombre + ".cortes.json")
        # Como los escribe cortes.py: el montaje_desde es la suma de los segmentos previos
        # (lo mismo que hace montar.py al pegar los pedazos).
        escritos, montaje = [], 0.0
        for a, b in segmentos:
            escritos.append({"raw_desde": a, "raw_hasta": b, "montaje_desde": round(montaje, 3),
                             "montaje_hasta": round(montaje + (b - a), 3), "tramo": 1,
                             "corte_antes": "inicio"})
            montaje += b - a
        cortes.write_text(json.dumps({"archivo": "raw.mp4", "segmentos": escritos, "palabras": [],
                                      "resumen": {}}, ensure_ascii=False), encoding="utf-8")
        salida = self.dir / archivo
        if salida.exists():
            salida.unlink()
        r = subprocess.run([sys.executable, str(MONTAR), str(self.raw), str(cortes),
                            str(salida), *[str(o) for o in opts]],
                           capture_output=True, text=True, encoding="utf-8", errors="replace")
        pista = Path(str(salida) + ".json")
        datos = json.loads(pista.read_text(encoding="utf-8")) if pista.exists() else None
        return r, datos, salida


class TestMontar(Base):

    def test_1_tres_segmentos(self):
        """Los tres segmentos pegados en orden: 1080 × 1920, 30 fps constantes y 3,3 s."""
        r, j, salida = self.correr("tres")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertTrue(salida.is_file(), r.stdout + r.stderr)
        v, a = sonda(salida)["streams"]
        self.assertEqual((v["width"], v["height"]), (1080, 1920))
        self.assertEqual((v["codec_name"], v["pix_fmt"]), ("h264", "yuv420p"))
        self.assertEqual((v["r_frame_rate"], v["avg_frame_rate"]), ("30/1", "30/1"))
        self.assertEqual(int(v["nb_frames"]), 99)
        self.assertAlmostEqual(float(v["duration"]), 3.3, delta=1.0 / FPS)
        self.assertAlmostEqual(float(a["duration"]), 3.3, delta=1.0 / FPS)
        self.assertEqual((a["codec_name"], a["sample_rate"]), ("aac", "48000"))
        # El .json de al lado dice lo mismo.
        self.assertEqual(j["segmentos"], 3)
        self.assertEqual((j["ancho"], j["alto"], j["fps"], j["cuadros"]), (1080, 1920, 30, 99))
        self.assertAlmostEqual(j["duracion_video_s"], 3.3, delta=1.0 / FPS)
        self.assertAlmostEqual(j["duracion_audio_s"], 3.3, delta=1.0 / FPS)
        self.assertAlmostEqual(j["duracion_esperada_s"], 3.3, delta=0.001)
        self.assertLessEqual(abs(j["diferencia_s"]), 2.0 / FPS)
        # Éxito por stdout: "OK <salida>" y la duración en una línea.
        self.assertEqual(r.stdout.splitlines()[0], "OK " + str(salida))
        self.assertEqual(len(r.stdout.strip().splitlines()), 2)

    def test_2_destello_y_pitido_en_el_mismo_cuadro(self):
        """Los tres destellos y sus pitidos caen en el mismo cuadro del montaje."""
        r, _, salida = self.correr("sincronia")
        self.assertEqual(r.returncode, 0, r.stderr)
        x, b = audio(salida), brillo(salida)
        for esperado in ESPERADOS:
            n, w = int(round(esperado * SR)), int(0.15 * SR)
            alto = np.flatnonzero(np.abs(x[max(0, n - w):n + w]) > 0.1)
            self.assertTrue(alto.size, "no hay pitido cerca de %.1f s" % esperado)
            t_pitido = (alto[0] + max(0, n - w)) / SR
            f0 = max(0, int((esperado - 0.15) * FPS))
            f1 = min(b.size, int((esperado + 0.15) * FPS))
            t_destello = (int(np.argmax(b[f0:f1])) + f0) / FPS
            self.assertLessEqual(abs(t_pitido - t_destello), 1.0 / FPS + 1e-6,
                                 "%.1f s: destello %.4f, pitido %.4f" % (esperado, t_destello,
                                                                         t_pitido))

    def test_3_sin_clics_en_los_cortes(self):
        """En ±5 ms de cada corte la señal no salta más que el fondo del sintético (el
        fundido de 8 ms la apaga)."""
        r, _, salida = self.correr("clics")
        self.assertEqual(r.returncode, 0, r.stderr)
        x = audio(salida)

        def salto(centro):
            w = int(0.005 * SR)
            n = int(round(centro * SR))
            trozo = x[max(0, n - w):min(x.size, n + w)]
            return np.abs(np.diff(trozo)).max() if trozo.size > 1 else 0.0

        fondo = max(salto(t) for t in LIMPIAS)
        self.assertGreater(fondo, 0.0, "el sintético no tiene fondo con qué comparar")
        for corte in BORDES:
            self.assertLessEqual(salto(corte), TOLERANCIA_CLIC * fondo,
                                 "clic en el corte de %.1f s" % corte)

    def test_4_doscientos_segmentos(self):
        """200 segmentos de 0,04 s: el filtro no entra en la línea de comandos de Windows,
        se escribe a un archivo y el montaje sale igual (8,0 s)."""
        segmentos = [(0.5 + i * 0.04, 0.5 + (i + 1) * 0.04) for i in range(200)]
        r, j, salida = self.correr("doscientos", segmentos, "largo.mp4")
        self.assertEqual(r.returncode, 0, r.stderr[-2000:])
        self.assertTrue(salida.is_file())
        self.assertEqual(j["segmentos"], 200)
        self.assertAlmostEqual(j["duracion_video_s"], 8.0, delta=2.0 / FPS)
        self.assertAlmostEqual(j["duracion_esperada_s"], 8.0, delta=0.01)
        self.assertEqual(j["cuadros"], 240)

    def test_5_errores(self):
        """Raw inexistente, lista de cortes inexistente o sin segmentos: código 1, sin salida."""
        buena = self.dir / "err.cortes.json"
        buena.write_text(json.dumps({"segmentos": [
            {"raw_desde": 2.0, "raw_hasta": 3.0}]}), encoding="utf-8")
        vacia = self.dir / "err.vacia.json"
        vacia.write_text(json.dumps({"segmentos": []}), encoding="utf-8")
        for nombre, raw, cortes in [
                ("sin-raw", self.dir / "no-existe.mp4", buena),
                ("sin-cortes", self.raw, self.dir / "no-existe.json"),
                ("sin-segmentos", self.raw, vacia)]:
            salida = self.dir / (nombre + ".mp4")
            r = subprocess.run([sys.executable, str(MONTAR), str(raw), str(cortes), str(salida)],
                               capture_output=True, text=True, encoding="utf-8",
                               errors="replace")
            self.assertEqual(r.returncode, 1, f"{nombre}: {r.stdout}{r.stderr}")
            self.assertTrue(r.stderr.strip(), nombre)
            self.assertFalse(salida.exists(), nombre)


def dominante(x, sr):
    """La frecuencia dominante del audio, en Hz."""
    x = x - x.mean()
    if x.size == 0:
        return 0.0
    esp = np.abs(np.fft.rfft(x * np.hanning(x.size)))
    f = np.fft.rfftfreq(x.size, 1.0 / sr)
    return float(f[int(np.argmax(esp))])


def _cargar_montar():
    """montar.py como módulo, para capturar el filtro sin renderizar."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("montar_velocidad", MONTAR)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class TestMontarVelocidad(unittest.TestCase):
    """S-116: `montar.py` acelera el video y el audio con `resumen.velocidad`."""

    SEGMENTOS = [(0.5, 1.5), (2.0, 3.0)]

    @classmethod
    def setUpClass(cls):
        cls.dir = Path(tempfile.mkdtemp(prefix="montar velocidad ~ ñ "))
        cls.raw = cls.dir / "raw tono.mp4"
        ffmpeg(["-f", "lavfi", "-i", "testsrc2=s=320x240:r=%d:d=4.0" % FPS,
                "-f", "lavfi", "-i", "sine=frequency=440:sample_rate=%d:duration=4.0" % SR,
                "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
                "-shortest", str(cls.raw)])

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.dir, ignore_errors=True)

    def _cortes(self, nombre, resumen):
        ruta = self.dir / (nombre + ".cortes.json")
        escritos, montaje = [], 0.0
        for a, b in self.SEGMENTOS:
            escritos.append({"raw_desde": a, "raw_hasta": b, "montaje_desde": round(montaje, 3),
                             "montaje_hasta": round(montaje + (b - a), 3), "tramo": 1,
                             "corte_antes": "inicio"})
            montaje += b - a
        ruta.write_text(json.dumps({"archivo": "raw.mp4", "segmentos": escritos,
                                    "palabras": [], "resumen": resumen}, ensure_ascii=False),
                        encoding="utf-8")
        return ruta

    def _correr(self, nombre, resumen):
        salida = self.dir / (nombre + ".mp4")
        if salida.exists():
            salida.unlink()
        r = subprocess.run([sys.executable, str(MONTAR), str(self.raw),
                            str(self._cortes(nombre, resumen)), str(salida)],
                           capture_output=True, text=True, encoding="utf-8", errors="replace")
        return r, salida

    def test_6_velocidad_en_el_montaje(self):
        """Con `resumen.velocidad` 1.25 la duración de video y audio queda a menos de un
        cuadro de la suma de segmentos / 1,25, y el tono sigue en 440 Hz (atempo conserva
        el tono)."""
        r, salida = self._correr("vel125", {"velocidad": 1.25})
        self.assertEqual(r.returncode, 0, r.stderr[-2000:])
        esperada = sum(b - a for a, b in self.SEGMENTOS) / 1.25
        v, a = sonda(salida)["streams"]
        self.assertAlmostEqual(float(v["duration"]), esperada, delta=1.0 / FPS)
        self.assertAlmostEqual(float(a["duration"]), esperada, delta=1.0 / FPS)
        self.assertAlmostEqual(dominante(audio(salida), SR), 440.0, delta=10.0)
        datos = json.loads(Path(str(salida) + ".json").read_text(encoding="utf-8"))
        self.assertEqual(datos["velocidad"], 1.25)

    def test_7_sin_velocidad_mismo_filtro(self):
        """Sin `velocidad` (o con 1,0) el filtro es el de hoy; con 1,25 acelera video y
        audio."""
        mod = _cargar_montar()
        capt = {}

        def falso(raw, salida, filtro, crf, en_archivo):
            capt["filtro"] = filtro

        mod._render = falso

        def filtro_de(nombre, resumen):
            mod.main([str(self.raw), str(self._cortes(nombre, resumen)),
                      str(self.dir / (nombre + ".mp4"))])
            return capt.pop("filtro")

        sin_clave = filtro_de("sin-velocidad", {})
        self.assertEqual(sin_clave, filtro_de("vel-uno", {"velocidad": 1.0}))
        self.assertNotIn("atempo", sin_clave)
        con_125 = filtro_de("vel-125", {"velocidad": 1.25})
        self.assertIn("atempo=1.25", con_125)
        self.assertIn("PTS/1.25", con_125)


def clip_sintetico(ruta, ancho, alto, duracion, con_audio=True, estereo=True):
    """testsrc2 del tamaño pedido; con audio, un sine de 440 Hz de toda la duración."""
    args = ["-f", "lavfi", "-i", "testsrc2=s=%dx%d:r=%d:d=%.2f" % (ancho, alto, FPS, duracion)]
    if con_audio:
        args += ["-f", "lavfi", "-i", "sine=frequency=440:sample_rate=%d:duration=%.2f"
                 % (SR, duracion), "-ac", "2" if estereo else "1"]
    args += ["-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", "-r", str(FPS)]
    if con_audio:
        args += ["-c:a", "aac", "-ar", str(SR), "-b:a", "128k"]
    ffmpeg(args + [str(ruta)])


def clip_rotado(ruta):
    """Un cuadrado blanco de 400 × 400 centrado en 1920 × 1080, guardado acostado con
    rotación de 90° en la metadata (como los clips verticales de un teléfono)."""
    plano = Path(str(ruta) + ".plano.mp4")
    ffmpeg(["-f", "lavfi", "-i", "color=c=black:s=1920x1080:r=%d:d=4.0" % FPS,
            "-vf", "drawbox=x=(iw-400)/2:y=(ih-400)/2:w=400:h=400:color=white:t=fill",
            "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", "-r", str(FPS), str(plano)])
    ffmpeg(["-display_rotation", "90", "-i", str(plano), "-c", "copy", str(ruta)])
    plano.unlink()


def fotograma(ruta, segundo, ancho, alto):
    """Un cuadro del video en gris, para mirar qué se ve."""
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", "%.3f" % segundo, "-i", str(ruta),
                        "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "gray", "-"],
                       capture_output=True)
    return np.frombuffer(r.stdout, dtype=np.uint8).reshape(alto, ancho)


class TestMontarVariosClips(unittest.TestCase):
    """S-162: cada segmento puede traer `archivo` y salir de otro clip. El raw se pide
    `-` cuando todos los segmentos lo dicen. Clip A 1080 × 1920 con sine estéreo; clip B
    720 × 1280 sin pista de audio (el caso de los clips de una misma persona)."""

    @classmethod
    def setUpClass(cls):
        cls.dir = Path(tempfile.mkdtemp(prefix="montar clips ~ ñ "))
        cls.a = cls.dir / "clip A 1080 ñ.mp4"
        cls.b = cls.dir / "clip B 720 sin audio.mp4"
        clip_sintetico(cls.a, 1080, 1920, 6.0, con_audio=True, estereo=True)
        clip_sintetico(cls.b, 720, 1280, 4.0, con_audio=False)
        # 1,0 + 1,0 + 1,0 s; el del medio sale del clip sin audio.
        cls.segmentos = [(cls.a, 0.5, 1.5), (cls.b, 0.5, 1.5), (cls.a, 2.0, 3.0)]

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.dir, ignore_errors=True)

    def correr(self, nombre, segmentos, raw="-", *opts):
        cortes = self.dir / (nombre + ".cortes.json")
        escritos, montaje = [], 0.0
        for archivo, a, b in segmentos:
            escritos.append({"archivo": str(archivo), "raw_desde": a, "raw_hasta": b,
                             "montaje_desde": round(montaje, 3),
                             "montaje_hasta": round(montaje + (b - a), 3),
                             "tramo": 1, "corte_antes": "inicio"})
            montaje += b - a
        cortes.write_text(json.dumps({"narracion": "texto", "segmentos": escritos,
                                      "palabras": [], "resumen": {}}, ensure_ascii=False),
                          encoding="utf-8")
        salida = self.dir / (nombre + ".mp4")
        r = subprocess.run([sys.executable, str(MONTAR), str(raw), str(cortes), str(salida)]
                           + [str(o) for o in opts],
                           capture_output=True, text=True, encoding="utf-8", errors="replace")
        pista = Path(str(salida) + ".json")
        datos = json.loads(pista.read_text(encoding="utf-8")) if pista.exists() else None
        return r, datos, salida

    def test_8_dos_clips_con_y_sin_audio(self):
        """Raw `-` y tres segmentos alternados: 3,0 s en 1080 × 1920 a 30 fps, estéreo, y
        en silencio el tramo del clip que no tiene audio."""
        r, j, salida = self.correr("dos-clips", self.segmentos)
        self.assertEqual(r.returncode, 0, r.stderr[-2000:])
        v, a = sonda(salida)["streams"]
        self.assertEqual((v["width"], v["height"]), (1080, 1920))
        self.assertEqual(v["r_frame_rate"], "30/1")
        self.assertLessEqual(abs(float(v["duration"]) - 3.0), 1.0 / FPS)
        self.assertLessEqual(abs(float(a["duration"]) - 3.0), 1.0 / FPS)
        self.assertEqual((a["channels"], a["sample_rate"]), (2, "48000"))

        x = audio(salida)

        def tramo(t0, t1):
            return x[int(t0 * SR):int(t1 * SR)]

        self.assertGreater(np.abs(tramo(0.15, 0.85)).max(), 0.05,
                           "el tono del clip A no entró")
        self.assertLess(np.abs(tramo(1.1, 1.9)).max(), 0.01,
                        "el tramo del clip sin audio no está en silencio")
        self.assertGreater(np.abs(tramo(2.15, 2.85)).max(), 0.05,
                           "el tono del tercer segmento no entró")

        fuentes = {Path(f["archivo"]).name: f for f in j["fuentes"]}
        self.assertEqual(fuentes[self.a.name]["segmentos"], 2)
        self.assertEqual(fuentes[self.b.name]["segmentos"], 1)
        self.assertTrue(fuentes[self.a.name]["con_audio"])
        self.assertFalse(fuentes[self.b.name]["con_audio"])
        self.assertEqual((fuentes[self.a.name]["ancho"], fuentes[self.a.name]["alto"]),
                         (1080, 1920))
        self.assertEqual((fuentes[self.b.name]["ancho"], fuentes[self.b.name]["alto"]),
                         (720, 1280))

        # Idempotencia: la misma corrida otra vez deja lo mismo.
        r2, j2, _ = self.correr("dos-clips", self.segmentos)
        self.assertEqual(r2.returncode, 0, r2.stderr[-2000:])
        self.assertEqual((j2["cuadros"], j2["ancho"], j2["alto"]),
                         (j["cuadros"], j["ancho"], j["alto"]))

    def test_9_tamano_de_salida(self):
        """`--tamano` manda el tamaño; las fuentes 9:16 se escalan sin deformar y se
        rellenan con negro a los costados."""
        r, j, salida = self.correr("cuadrado", self.segmentos, "-", "--tamano", "1080x1080")
        self.assertEqual(r.returncode, 0, r.stderr[-2000:])
        v = sonda(salida)["streams"][0]
        self.assertEqual((v["width"], v["height"]), (1080, 1080))
        self.assertEqual((j["ancho"], j["alto"]), (1080, 1080))
        cuadro = fotograma(salida, 0.5, 1080, 1080)
        self.assertLess(int(cuadro[:, :150].max()), 30, "no hay banda negra a la izquierda")
        self.assertGreater(int(cuadro[:, 300:780].max()), 100, "el cuadro quedó negro")

    def test_10_clip_acostado_con_rotacion(self):
        """Un clip 1920 × 1080 guardado con rotación 90 en la metadata entra vertical y sin
        deformar: el cuadrado blanco de 400 × 400 sigue midiendo 400 × 400."""
        rotado = self.dir / "clip acostado girado.mp4"
        clip_rotado(rotado)
        r, _, salida = self.correr("girado", [(self.a, 0.5, 1.5), (rotado, 0.5, 2.5)])
        self.assertEqual(r.returncode, 0, r.stderr[-2000:])
        v = sonda(salida)["streams"][0]
        self.assertEqual((v["width"], v["height"]), (1080, 1920))
        # t = 1,5 s cae dentro del segmento del clip girado (desde 1,0 s del montaje).
        filas, columnas = np.nonzero(fotograma(salida, 1.5, 1080, 1920) > 200)
        self.assertTrue(filas.size, "no se ve el cuadrado blanco")
        self.assertAlmostEqual(int(filas.max() - filas.min() + 1), 400, delta=12)
        self.assertAlmostEqual(int(columnas.max() - columnas.min() + 1), 400, delta=12)

    def test_11_errores_de_fuente(self):
        """Raw `-` con un segmento sin `archivo`, y un `archivo` que no existe: código 1
        con el motivo y sin dejar salida."""
        cortes = self.dir / "sin-dueno.cortes.json"
        cortes.write_text(json.dumps({"segmentos": [
            {"archivo": str(self.a), "raw_desde": 0.5, "raw_hasta": 1.5},
            {"raw_desde": 0.5, "raw_hasta": 1.5}]}), encoding="utf-8")
        salida = self.dir / "sin-dueno.mp4"
        r = subprocess.run([sys.executable, str(MONTAR), "-", str(cortes), str(salida)],
                           capture_output=True, text=True, encoding="utf-8", errors="replace")
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("no dice de qué archivo sale", r.stderr)
        self.assertFalse(salida.exists(), "dejó una salida con un segmento sin archivo")

        falta = self.dir / "clip que no existe.mp4"
        cortes = self.dir / "falta.cortes.json"
        cortes.write_text(json.dumps({"segmentos": [
            {"archivo": str(falta), "raw_desde": 0.0, "raw_hasta": 1.0}]}), encoding="utf-8")
        salida = self.dir / "falta.mp4"
        r = subprocess.run([sys.executable, str(MONTAR), "-", str(cortes), str(salida)],
                           capture_output=True, text=True, encoding="utf-8", errors="replace")
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn(str(falta), r.stderr)
        self.assertFalse(salida.exists(), "dejó una salida con un archivo que no existe")


if __name__ == "__main__":
    unittest.main()
