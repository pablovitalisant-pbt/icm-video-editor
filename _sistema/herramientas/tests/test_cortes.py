"""Tests de cortes.py (S-027): la lista de cortes con el audio real y los tiempos
raw → montaje (B08). Audio sintético hecho con FFmpeg: habla = tono de 300 Hz, fondo =
ruido rosa todo el tiempo. Carpeta temporal con tildes, ñ y espacios.
"""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
CORTES = RAIZ / "cortes.py"

# El sine de FFmpeg sale a −21,1 dBFS RMS: con 0,45 queda en −28 dBFS (habla).
VOLUMEN_TONO = 0.45
# Ruido rosa de `anoisesrc` a −55 dBFS RMS (el fondo, medido en el test).
RUIDO_ROSA = 0.0094


def ffmpeg(args):
    r = subprocess.run(["ffmpeg", "-y", "-v", "error"] + args, capture_output=True,
                       text=True, encoding="utf-8", errors="replace")
    if r.returncode != 0:
        raise RuntimeError("ffmpeg falló: " + r.stderr)


def audio_habla(ruta, hablas, total, video=False):
    """Tono de 300 Hz en cada intervalo [a, b] sobre ruido rosa de fondo."""
    entradas, retrasos = [], []
    for a, b in hablas:
        entradas += ["-f", "lavfi", "-i",
                     "sine=frequency=300:sample_rate=48000:duration=%.3f" % (b - a)]
        retrasos.append(int(round(a * 1000)))
    # `seed` fijo: sin él `anoisesrc` sortea el ruido en cada corrida y una ventana suelta
    # puede pasar el umbral (el test dejaría de ser reproducible).
    entradas += ["-f", "lavfi", "-i",
                 "anoisesrc=color=pink:amplitude=%s:seed=1234:sample_rate=48000:duration=%.3f"
                 % (RUIDO_ROSA, total)]
    partes = ["[%d:a]volume=%s,adelay=%d:all=1[h%d]" % (i, VOLUMEN_TONO, ms, i)
              for i, ms in enumerate(retrasos)]
    partes += ["[%d:a]volume=1[n]" % len(retrasos),
               "".join("[h%d]" % i for i in range(len(retrasos)))
               + "[n]amix=inputs=%d:normalize=0:duration=longest,atrim=0:%.3f[out]"
               % (len(retrasos) + 1, total)]
    filtro = ";".join(partes)
    salida = ["-filter_complex", filtro, "-map", "[out]", "-ar", "48000", "-ac", "1"]
    if not video:
        ffmpeg(entradas + salida + [str(ruta)])
        return
    entradas += ["-f", "lavfi", "-i", "color=c=0x203040:s=320x240:r=25:d=%.3f" % total]
    ffmpeg(entradas + salida + ["-map", "%d:v" % (len(retrasos) + 1), "-c:v", "libx264",
                                "-pix_fmt", "yuv420p", "-c:a", "pcm_s16le", "-shortest",
                                str(ruta)])


def whisperx(palabras):
    words = [{"word": texto, "start": inicio, "end": fin, "score": 0.9}
             for texto, inicio, fin in palabras]
    return {"segments": [{"start": palabras[0][1], "end": palabras[-1][2],
                          "text": " ".join(p[0] for p in palabras), "words": words}]}


def script(tramos):
    """tramos: [(n, desde, hasta)] o [(n, desde, hasta, pausa_final)]."""
    return {"tramos": [dict(zip(("n", "desde", "hasta", "pausa_final"), t))
                       for t in tramos]}


class Base(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.dir = Path(tempfile.mkdtemp(prefix="cortes ~ ñ "))
        # a: habla 1,0-2,0 y 2,8-4,0 (la del caso 1); también con video.
        cls.a = cls.dir / "a.wav"
        audio_habla(cls.a, [(1.0, 2.0), (2.8, 4.0)], 5.0)
        cls.a_video = cls.dir / "a-con-video.mkv"
        audio_habla(cls.a_video, [(1.0, 2.0), (2.8, 4.0)], 5.0, video=True)
        # b: habla 1-2 y 5-6, para los dos tramos en orden inverso.
        cls.b = cls.dir / "b.wav"
        audio_habla(cls.b, [(1.0, 2.0), (5.0, 6.0)], 7.0)
        # c: solo ruido, sin habla.
        cls.c = cls.dir / "c.wav"
        audio_habla(cls.c, [], 3.0)
        # d: habla continua 1,0-3,0 con un hueco de 60 ms en 1,95-2,01 (una oclusiva).
        cls.d = cls.dir / "d.wav"
        audio_habla(cls.d, [(1.0, 1.95), (2.01, 3.0)], 4.0)
        # e: habla 1,0-1,8, hueco de 0,10 s, habla 1,9-2,8.
        cls.e = cls.dir / "e.wav"
        audio_habla(cls.e, [(1.0, 1.8), (1.9, 2.8)], 3.5)

    def correr(self, video, tramos, palabras, nombre, *opts):
        entrada = self.dir / (nombre + ".script.json")
        w = self.dir / (nombre + ".whisperx.json")
        entrada.write_text(json.dumps(script(tramos), ensure_ascii=False), encoding="utf-8")
        w.write_text(json.dumps(whisperx(palabras), ensure_ascii=False), encoding="utf-8")
        salida = self.dir / (nombre + ".json")
        if salida.exists():
            salida.unlink()
        r = subprocess.run([sys.executable, str(CORTES), str(video), str(entrada), str(w),
                            str(salida), *[str(o) for o in opts]],
                           capture_output=True, text=True, encoding="utf-8", errors="replace")
        j = json.loads(salida.read_text(encoding="utf-8")) if salida.exists() else None
        return r, j, salida


class TestCortes(Base):

    def test_1_pausa_interna(self):
        """Un tramo con habla 1-2, silencio de 0,8 s y habla 2,8-4: el silencio queda en
        0,15 s, hay un corte de pausa interna y el montaje dura 2,48 s."""
        r, j, salida = self.correr(self.a, [(1, 0.9, 4.1)],
                                   [("uno", 0.95, 1.4), ("dos", 3.0, 3.4)], "pausa")
        self.assertEqual(r.returncode, 0, r.stderr)
        segs = j["segmentos"]
        self.assertEqual(len(segs), 2, segs)
        self.assertAlmostEqual(segs[0]["raw_desde"], 0.95, delta=0.03)
        self.assertAlmostEqual(segs[0]["raw_hasta"], 2.075, delta=0.03)
        self.assertAlmostEqual(segs[1]["raw_desde"], 2.725, delta=0.03)
        self.assertAlmostEqual(segs[1]["raw_hasta"], 4.08, delta=0.03)
        # El silencio de 0,8 s queda en 0,15 s: se quita el medio (0,65 s) y los 0,075
        # que se dejan quedan pegados al habla, adentro de cada segmento.
        self.assertAlmostEqual(segs[1]["raw_desde"] - segs[0]["raw_hasta"], 0.65, delta=0.03)
        self.assertEqual([s["corte_antes"] for s in segs], ["inicio", "pausa_interna"])
        self.assertEqual([s["tramo"] for s in segs], [1, 1])
        # Montaje contiguo, empezando en 0.
        self.assertAlmostEqual(segs[0]["montaje_desde"], 0.0, delta=0.001)
        self.assertAlmostEqual(segs[1]["montaje_desde"], segs[0]["montaje_hasta"], delta=0.001)
        resumen = j["resumen"]
        self.assertAlmostEqual(resumen["duracion_s"], 2.48, delta=0.05)
        self.assertAlmostEqual(segs[1]["montaje_hasta"], resumen["duracion_s"], delta=0.001)
        self.assertEqual((resumen["segmentos"], resumen["cortes_pausa"],
                          resumen["cortes_entre_tramos"]), (2, 1, 0))
        self.assertAlmostEqual(resumen["silencio_quitado_s"], 0.65, delta=0.03)
        self.assertAlmostEqual(resumen["umbral_db"] - resumen["piso_db"], 10.0, delta=0.2)
        self.assertEqual(j["avisos"], [])
        # Éxito por stdout: "OK <salida>" y el resumen en una línea.
        self.assertEqual(r.stdout.splitlines()[0], "OK " + str(salida))
        self.assertEqual(len(r.stdout.strip().splitlines()), 2)
        # Idempotencia: correr otra vez no cambia la salida.
        antes = salida.read_bytes()
        self.correr(self.a, [(1, 0.9, 4.1)], [("uno", 0.95, 1.4), ("dos", 3.0, 3.4)], "pausa")
        self.assertEqual(salida.read_bytes(), antes)

    def test_2_bordes_al_habla(self):
        """Pedir 1,25 (dentro del habla que arranca en 1,0) mueve el inicio a 0,95; pedir
        3,7 mueve el final al fin del habla, 4,0 + 0,08."""
        r, j, _ = self.correr(self.a, [(1, 1.25, 3.7)], [("uno", 1.3, 1.8)], "bordes")
        self.assertEqual(r.returncode, 0, r.stderr)
        segs = j["segmentos"]
        self.assertEqual(len(segs), 2, segs)     # el silencio 2,0-2,8 se recorta
        self.assertAlmostEqual(segs[0]["raw_desde"], 0.95, delta=0.03)
        self.assertAlmostEqual(segs[1]["raw_hasta"], 4.08, delta=0.03)
        # El margen --pre/--post se puede bajar.
        r2, j2, _ = self.correr(self.a, [(1, 1.0, 4.0)], [("uno", 1.0, 1.4)], "bordes-0",
                                "--pre", "0", "--post", "0")
        self.assertEqual(r2.returncode, 0, r2.stderr)
        self.assertAlmostEqual(j2["segmentos"][0]["raw_desde"], 1.0, delta=0.03)
        self.assertAlmostEqual(j2["segmentos"][-1]["raw_hasta"], 4.0, delta=0.03)

    def test_3_dos_tramos_en_orden_inverso(self):
        """Primero el tramo de 5-6 s del raw, después el de 1-2: el montaje los pone en
        ese orden, contiguos, con un corte entre tramos."""
        r, j, _ = self.correr(self.b, [(1, 4.9, 6.1), (2, 0.9, 2.1)],
                              [("uno", 5.2, 5.6), ("dos", 1.2, 1.6)], "inverso")
        self.assertEqual(r.returncode, 0, r.stderr)
        segs = j["segmentos"]
        self.assertEqual(len(segs), 2, segs)
        self.assertAlmostEqual(segs[0]["raw_desde"], 4.95, delta=0.03)
        self.assertAlmostEqual(segs[0]["raw_hasta"], 6.08, delta=0.03)
        self.assertAlmostEqual(segs[1]["raw_desde"], 0.95, delta=0.03)
        self.assertAlmostEqual(segs[1]["raw_hasta"], 2.08, delta=0.03)
        self.assertEqual([s["tramo"] for s in segs], [1, 2])
        self.assertEqual([s["corte_antes"] for s in segs], ["inicio", "entre_tramos"])
        self.assertAlmostEqual(segs[1]["montaje_desde"], segs[0]["montaje_hasta"], delta=0.001)
        self.assertEqual(j["resumen"]["cortes_entre_tramos"], 1)
        self.assertEqual(j["resumen"]["cortes_pausa"], 0)
        # Las palabras van a su tramo, con el tiempo del montaje.
        por_tramo = {p["tramo"]: p for p in j["palabras"]}
        self.assertAlmostEqual(por_tramo[1]["montaje_inicio"],
                               por_tramo[1]["raw_inicio"] - 4.95, delta=0.03)
        self.assertAlmostEqual(por_tramo[2]["montaje_inicio"],
                               segs[1]["montaje_desde"] + por_tramo[2]["raw_inicio"] - 0.95,
                               delta=0.03)

    def test_4_palabra_estirada_sobre_el_silencio(self):
        """WhisperX estira "usar" de 1,8 a 2,7 (encima del silencio): la palabra se
        recorta al fin de su segmento."""
        r, j, _ = self.correr(self.a, [(1, 0.9, 4.1)],
                              [("usar", 1.8, 2.7), ("tres", 3.0, 3.4)], "estirada")
        self.assertEqual(r.returncode, 0, r.stderr)
        segs, palabras = j["segmentos"], j["palabras"]
        self.assertEqual([p["texto"] for p in palabras], ["usar", "tres"])
        usar = palabras[0]
        self.assertAlmostEqual(usar["montaje_inicio"], 0.85, delta=0.03)
        self.assertLessEqual(usar["montaje_fin"], segs[0]["montaje_hasta"] + 1e-6)
        self.assertAlmostEqual(usar["montaje_fin"], segs[0]["montaje_hasta"], delta=0.03)
        self.assertAlmostEqual(usar["raw_fin"], segs[0]["raw_hasta"], delta=0.03)
        self.assertEqual(usar["tramo"], 1)

    def test_5_mapeo_raw_a_montaje(self):
        """Una palabra en raw 3,0 s cae en el montaje en 3,0 − 0,95 − 0,65 = 1,40 s."""
        r, j, _ = self.correr(self.a, [(1, 0.9, 4.1)],
                              [("tres", 3.0, 3.4), ("cuatro", 3.5, 3.9)], "mapeo")
        self.assertEqual(r.returncode, 0, r.stderr)
        tres = [p for p in j["palabras"] if p["texto"] == "tres"][0]
        self.assertAlmostEqual(tres["montaje_inicio"], 1.40, delta=0.03)
        self.assertAlmostEqual(tres["montaje_fin"], 1.80, delta=0.03)
        for p in j["palabras"]:
            self.assertEqual(set(p), {"texto", "raw_inicio", "raw_fin", "montaje_inicio",
                                      "montaje_fin", "tramo"})

    def test_6_pausa_final(self):
        """Con `pausa_final` 0,6 el tramo deja 0,6 s de silencio después de la última
        palabra; sin él deja el silencio por defecto (--pausa_deja)."""
        r, j, _ = self.correr(self.a, [(1, 0.9, 2.2, 0.6)], [("uno", 1.1, 1.6)], "remate")
        self.assertEqual(r.returncode, 0, r.stderr)
        segs = j["segmentos"]
        self.assertEqual(len(segs), 1, segs)
        self.assertAlmostEqual(segs[0]["raw_hasta"], 2.60, delta=0.03)
        self.assertAlmostEqual(segs[0]["raw_hasta"] - 2.0, 0.6, delta=0.03)
        # Sin `pausa_final` el tramo termina con el margen --post, no con 0,6 s.
        r2, j2, _ = self.correr(self.a, [(1, 0.9, 2.2)], [("uno", 1.1, 1.6)], "remate-def")
        self.assertEqual(r2.returncode, 0, r2.stderr)
        self.assertAlmostEqual(j2["segmentos"][0]["raw_hasta"], 2.08, delta=0.03)

    def test_7_sin_habla_y_errores(self):
        """Un tramo sin habla deja los tiempos pedidos y avisa; los archivos malos o los
        tramos imposibles salen con código 1 y no escriben nada."""
        r, j, _ = self.correr(self.c, [(1, 0.5, 1.5)], [("uno", 0.5, 1.0)], "sin-habla")
        self.assertEqual(r.returncode, 0, r.stderr)
        segs = j["segmentos"]
        self.assertEqual(len(segs), 1, segs)
        self.assertAlmostEqual(segs[0]["raw_desde"], 0.5, delta=0.001)
        self.assertAlmostEqual(segs[0]["raw_hasta"], 1.5, delta=0.001)
        self.assertEqual(segs[0]["corte_antes"], "inicio")
        self.assertTrue(j["avisos"], j)
        self.assertTrue(any("habla" in a for a in j["avisos"]), j["avisos"])
        self.assertEqual(j["resumen"]["cortes_pausa"], 0)

        salida = self.dir / "error.json"
        for nombre, video, tramos in [
                ("sin-video", self.dir / "no-existe.wav", [(1, 0.5, 1.5)]),
                ("al-reves", self.a, [(1, 2.0, 1.0)]),
                ("iguales", self.a, [(1, 2.0, 2.0)]),
                ("sin-tramos", self.a, [])]:
            if salida.exists():
                salida.unlink()
            entrada = self.dir / (nombre + ".script.json")
            w = self.dir / (nombre + ".whisperx.json")
            entrada.write_text(json.dumps(script(tramos)), encoding="utf-8")
            w.write_text(json.dumps(whisperx([("uno", 0.5, 1.0)])), encoding="utf-8")
            r = subprocess.run([sys.executable, str(CORTES), str(video), str(entrada),
                                str(w), str(salida)],
                               capture_output=True, text=True, encoding="utf-8",
                               errors="replace")
            self.assertEqual(r.returncode, 1, f"{nombre}: {r.stdout}{r.stderr}")
            self.assertTrue(r.stderr.strip(), nombre)
            self.assertFalse(salida.exists(), nombre)

    def test_8_video_con_pista_de_audio(self):
        """El raw del piloto es un video con la pista de audio: se corta igual que el
        mismo audio suelto (solo audio = caso 1)."""
        r, j, _ = self.correr(self.a_video, [(1, 0.9, 4.1)],
                              [("uno", 0.95, 1.4), ("dos", 3.0, 3.4)], "con-video")
        self.assertEqual(r.returncode, 0, r.stderr)
        _, del_audio, _ = self.correr(self.a, [(1, 0.9, 4.1)],
                                      [("uno", 0.95, 1.4), ("dos", 3.0, 3.4)], "solo-audio")
        for s_video, s_audio in zip(j["segmentos"], del_audio["segmentos"]):
            self.assertAlmostEqual(s_video["raw_desde"], s_audio["raw_desde"], delta=0.03)
            self.assertAlmostEqual(s_video["raw_hasta"], s_audio["raw_hasta"], delta=0.03)


class TestCortesHablaContinua(Base):
    """S-033: el corte no puede caer adentro de una palabra."""

    def test_9_corte_en_habla_continua(self):
        """Habla de 1,0 a 3,0 con un hueco de 60 ms en 1,95-2,01 (el cierre de una
        oclusiva, no una pausa): pedir el inicio en 1,90 lo deja en la palabra
        (1,90 ± 0,05), no en el hueco (2,01 − --pre = 1,96), y lo avisa."""
        r, j, _ = self.correr(self.d, [(1, 1.9, 2.8)], [("hasta", 1.9, 2.1)], "continua")
        self.assertEqual(r.returncode, 0, r.stderr)
        segs = j["segmentos"]
        self.assertEqual(len(segs), 1, segs)
        self.assertAlmostEqual(segs[0]["raw_desde"], 1.90, delta=0.05)
        self.assertTrue(any("corte en habla continua" in a for a in j["avisos"]), j["avisos"])

    def test_10_hueco_corto_no_es_pausa(self):
        """Un hueco de 0,10 s entre dos palabras (menor que --silencio_min 0,12) no es
        una pausa: ni con --pausa_max 0,05 se recorta."""
        r, j, _ = self.correr(self.e, [(1, 0.9, 2.9)],
                              [("uno", 1.1, 1.6), ("dos", 2.0, 2.5)], "hueco",
                              "--pausa_max", "0.05")
        self.assertEqual(r.returncode, 0, r.stderr)
        segs = j["segmentos"]
        self.assertEqual(len(segs), 1, segs)
        self.assertEqual(j["resumen"]["cortes_pausa"], 0)
        self.assertAlmostEqual(j["resumen"]["silencio_quitado_s"], 0.0, delta=0.001)

    def test_11_palabra_que_empieza_antes_del_segmento(self):
        """Una palabra que empieza 30 ms antes del inicio del segmento y dura 200 ms está
        en `palabras` (más de la mitad de su audio cae adentro), recortada al segmento."""
        r, j, _ = self.correr(self.d, [(1, 1.0, 3.0)], [("antes", 0.97, 1.17)],
                              "a-caballo", "--pre", "0", "--post", "0")
        self.assertEqual(r.returncode, 0, r.stderr)
        palabras = j["palabras"]
        self.assertEqual([p["texto"] for p in palabras], ["antes"], palabras)
        self.assertAlmostEqual(palabras[0]["raw_inicio"], 1.0, delta=0.001)
        self.assertAlmostEqual(palabras[0]["raw_fin"], 1.17, delta=0.001)
        self.assertAlmostEqual(palabras[0]["montaje_inicio"], 0.0, delta=0.001)


class TestCortesVelocidad(Base):
    """S-116: el factor de velocidad divide los tiempos del montaje."""

    TRAMOS = [(1, 0.9, 4.1)]
    PALABRAS = [("uno", 0.95, 1.4), ("dos", 3.0, 3.4)]

    def _base(self):
        r, j, s = self.correr(self.a, self.TRAMOS, self.PALABRAS, "vel-base")
        self.assertEqual(r.returncode, 0, r.stderr)
        return j, s

    def test_12_sin_velocidad_igual_que_hoy(self):
        """Sin argumentos nuevos el JSON no tiene claves nuevas y es byte a byte el de
        hoy; `--velocidad 1.0` (F = 1) tampoco agrega nada."""
        j0, s0 = self._base()
        self.assertNotIn("velocidad", j0["resumen"])
        self.assertNotIn("pps_natural", j0["resumen"])
        self.assertNotIn("pps_resultante", j0["resumen"])
        antes = s0.read_bytes()
        # El mismo nombre de salida: el JSON lleva adentro la ruta del script, así que dos
        # nombres distintos no darían el mismo texto por ese campo.
        r, _, s1 = self.correr(self.a, self.TRAMOS, self.PALABRAS, "vel-base",
                               "--velocidad", "1.0")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(s1.read_bytes(), antes)
        # La consola tampoco suma la línea de velocidad.
        self.assertEqual(len(r.stdout.strip().splitlines()), 2, r.stdout)

    def test_13_velocidad_fija(self):
        """`--velocidad 1.25`: cada tiempo de montaje es el de sin velocidad / 1,25; los
        raw_* no cambian y el resumen lo dice."""
        j0, _ = self._base()
        r, j, _ = self.correr(self.a, self.TRAMOS, self.PALABRAS, "vel-125",
                              "--velocidad", "1.25")
        self.assertEqual(r.returncode, 0, r.stderr)
        f = 1.25
        for seg0, seg in zip(j0["segmentos"], j["segmentos"]):
            self.assertAlmostEqual(seg["raw_desde"], seg0["raw_desde"], places=3)
            self.assertAlmostEqual(seg["raw_hasta"], seg0["raw_hasta"], places=3)
            self.assertAlmostEqual(seg["montaje_desde"], seg0["montaje_desde"] / f, delta=0.001)
            self.assertAlmostEqual(seg["montaje_hasta"], seg0["montaje_hasta"] / f, delta=0.001)
        for p0, p in zip(j0["palabras"], j["palabras"]):
            self.assertAlmostEqual(p["raw_inicio"], p0["raw_inicio"], places=3)
            self.assertAlmostEqual(p["raw_fin"], p0["raw_fin"], places=3)
            self.assertAlmostEqual(p["montaje_inicio"], p0["montaje_inicio"] / f, delta=0.001)
            self.assertAlmostEqual(p["montaje_fin"], p0["montaje_fin"] / f, delta=0.001)
        self.assertEqual(j["resumen"]["velocidad"], 1.25)
        self.assertAlmostEqual(j["resumen"]["duracion_s"], j0["resumen"]["duracion_s"] / f,
                               delta=0.001)

    def test_14_pps_objetivo(self):
        """Con `--pps_objetivo` F = objetivo / natural, con tope en --velocidad_max y sin
        bajar de 1,0."""
        j0, _ = self._base()
        pal = sorted(j0["palabras"], key=lambda p: p["montaje_inicio"])
        natural = round(len(pal) / (pal[-1]["montaje_fin"] - pal[0]["montaje_inicio"]), 2)
        self.assertGreater(natural, 0)

        obj = round(natural * 1.1, 2)
        r, j, _ = self.correr(self.a, self.TRAMOS, self.PALABRAS, "pps-alto",
                              "--pps_objetivo", str(obj))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(j["resumen"]["pps_natural"], natural)
        self.assertEqual(j["resumen"]["velocidad"],
                         round(min(max(obj / natural, 1.0), 1.15), 3))

        _, j2, _ = self.correr(self.a, self.TRAMOS, self.PALABRAS, "pps-tope",
                               "--pps_objetivo", str(round(natural * 5, 2)))
        self.assertEqual(j2["resumen"]["velocidad"], 1.15)

        _, j3, _ = self.correr(self.a, self.TRAMOS, self.PALABRAS, "pps-bajo",
                               "--pps_objetivo", str(round(natural * 0.5, 2)))
        self.assertEqual(j3["resumen"]["velocidad"], 1.0)
        self.assertEqual(j3["segmentos"][0]["montaje_desde"],
                         j0["segmentos"][0]["montaje_desde"])

    def test_15_combinaciones_invalidas(self):
        """`--velocidad` con `--pps_objetivo`, o F fuera de [0,5; 2,0]: código 2 con el
        motivo (no un argumento desconocido), sin escribir la salida."""
        for nombre, opts in (("vel-juntos", ["--velocidad", "1.25", "--pps_objetivo", "3.0"]),
                             ("vel-alta", ["--velocidad", "3"])):
            r, j, _ = self.correr(self.a, self.TRAMOS, self.PALABRAS, nombre, *opts)
            self.assertEqual(r.returncode, 2, f"{nombre}: {r.stdout}{r.stderr}")
            self.assertNotIn("unrecognized", r.stderr.lower(), nombre)
            self.assertIsNone(j, nombre)


if __name__ == "__main__":
    unittest.main()
