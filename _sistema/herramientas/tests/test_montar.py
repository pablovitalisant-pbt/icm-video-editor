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


if __name__ == "__main__":
    unittest.main()
