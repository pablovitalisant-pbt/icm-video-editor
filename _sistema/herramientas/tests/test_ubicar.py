"""Tests de ubicar.py (S-021): dónde se dice cada línea del guion en la transcripción
del raw (B02-B04). JSON sintéticos escritos acá: no hace falta audio ni FFmpeg.
"""

import json
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
UBICAR = RAIZ / "ubicar.py"
TECHO_S = 20.0


def whisperx(palabras):
    """(texto, start, end, score); start/end en None = palabra sin tiempo."""
    words = []
    for texto, inicio, fin, score in palabras:
        w = {"word": texto, "score": score}
        if inicio is not None:
            w["start"], w["end"] = inicio, fin
        words.append(w)
    con_tiempo = [w for w in words if "start" in w]
    return {"segments": [{"start": con_tiempo[0]["start"], "end": con_tiempo[-1]["end"],
                          "text": " ".join(w["word"] for w in words), "words": words}]}


def por_segundo(textos, inicio=0.0, paso=0.5, dur=0.4):
    """Tramo de palabras contiguas: `dur` s de palabra y `paso` - `dur` de hueco."""
    return [(t, inicio + i * paso, inicio + i * paso + dur, 0.9) for i, t in enumerate(textos)]


class Base(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.dir = Path(tempfile.mkdtemp(prefix="ubicar ~ ñ "))

    def correr(self, datos, texto, *args, nombre):
        entrada = self.dir / (nombre + ".json")
        entrada.write_text(json.dumps(datos, ensure_ascii=False), encoding="utf-8")
        guion = self.dir / (nombre + ".txt")
        guion.write_text(texto, encoding="utf-8")
        salida = self.dir / (nombre + ".out.json")
        if salida.exists():
            salida.unlink()
        arranque = time.monotonic()
        r = subprocess.run(
            [sys.executable, str(UBICAR), str(entrada), str(guion), str(salida),
             *[str(a) for a in args]],
            capture_output=True, text=True, encoding="utf-8", errors="replace")
        segundos = time.monotonic() - arranque
        j = json.loads(salida.read_text(encoding="utf-8")) if salida.exists() else None
        return r, j, salida, segundos


class TestUbicar(Base):

    def test_1_toma_exacta(self):
        """Línea dicha una vez, igual: una toma con similitud 1,0 y sus tiempos."""
        datos = whisperx(por_segundo(["hola", "el", "cambio", "de", "paradigma", "es", "real"],
                                     inicio=10.0))
        r, j, salida, _ = self.correr(datos, "el cambio de paradigma\n", nombre="una-toma")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(j["tramo"]["lineas_total"], 1)
        self.assertEqual(j["tramo"]["lineas_cubiertas"], 1)
        self.assertEqual(j["tramo"]["sin_ubicar"], [])
        linea = j["lineas"][0]
        self.assertEqual(linea["numero"], 1)
        self.assertEqual(len(linea["tomas"]), 1, linea["tomas"])
        toma = linea["tomas"][0]
        self.assertEqual(toma["similitud"], 1.0)
        self.assertEqual((toma["desde_i"], toma["hasta_i"]), (1, 4))
        self.assertAlmostEqual(toma["desde"], 10.5, places=3)
        self.assertAlmostEqual(toma["hasta"], 12.4, places=3)
        self.assertEqual(toma["dicho"], "el cambio de paradigma")
        self.assertAlmostEqual(j["tramo"]["desde"], 10.5, places=3)
        self.assertAlmostEqual(j["tramo"]["hasta"], 12.4, places=3)
        self.assertEqual(j["cadena"][0]["desde"], toma["desde"])
        # Éxito por stdout: "OK <salida>" y el tramo (con mm:ss) en una línea.
        self.assertEqual(r.stdout.splitlines()[0], "OK " + str(salida))
        self.assertEqual(len(r.stdout.strip().splitlines()), 2)
        self.assertIn("00:10", r.stdout)
        # Idempotencia: correr otra vez no cambia la salida.
        antes = salida.read_bytes()
        self.correr(datos, "el cambio de paradigma\n", nombre="una-toma")
        self.assertEqual(salida.read_bytes(), antes)

    def test_2_dos_tomas_la_cadena_toma_la_completa(self):
        """La línea se dijo cortada y después completa: dos tomas, la cadena elige la completa."""
        datos = whisperx(por_segundo(["te", "voy", "a", "contar"])
                         + por_segundo(["te", "voy", "a", "contar", "el", "cambio"], inicio=3.0))
        r, j, _, _ = self.correr(datos, "te voy a contar el cambio\n", nombre="dos-tomas")
        self.assertEqual(r.returncode, 0, r.stderr)
        tomas = j["lineas"][0]["tomas"]
        self.assertEqual(len(tomas), 2, tomas)
        self.assertAlmostEqual(tomas[0]["similitud"], 0.8, places=3)
        self.assertEqual(tomas[0]["dicho"], "te voy a contar")
        self.assertEqual(tomas[1]["similitud"], 1.0)
        self.assertAlmostEqual(tomas[0]["desde"], 0.0, places=3)
        self.assertAlmostEqual(tomas[1]["desde"], 3.0, places=3)
        self.assertEqual(j["cadena"][0]["desde"], tomas[1]["desde"])
        self.assertAlmostEqual(j["tramo"]["desde"], 3.0, places=3)
        self.assertAlmostEqual(j["tramo"]["hasta"], 5.9, places=3)

    def test_3_palabra_distinta(self):
        """Una palabra de diferencia: similitud < 1 y >= 0,6, así que hay toma."""
        datos = whisperx(por_segundo(["puedes", "dirigir", "la", "IA"], inicio=2.0))
        r, j, _, _ = self.correr(datos, "puedes dirigir a la IA\n", nombre="palabra-distinta")
        self.assertEqual(r.returncode, 0, r.stderr)
        tomas = j["lineas"][0]["tomas"]
        self.assertEqual(len(tomas), 1, tomas)
        self.assertLess(tomas[0]["similitud"], 1.0)
        self.assertGreaterEqual(tomas[0]["similitud"], 0.6)
        self.assertAlmostEqual(tomas[0]["desde"], 2.0, places=3)
        self.assertEqual(j["tramo"]["lineas_cubiertas"], 1)

    def test_4_tres_lineas_en_orden(self):
        """Charla antes y después, y la línea 2 repetida 10 min después: fuera de --ventana."""
        datos = whisperx(
            por_segundo(["bueno", "acá", "estamos"], inicio=0.0)
            + por_segundo(["el", "cambio", "de", "paradigma", "es", "real"], inicio=5.0)
            + por_segundo(["nadie", "te", "lo", "va", "a", "decir"], inicio=9.0)
            + por_segundo(["pero", "el", "mercado", "cambia"], inicio=13.0)
            + por_segundo(["y", "se", "terminó"], inicio=16.0)
            + por_segundo(["nadie", "te", "lo", "va", "a", "decir"], inicio=613.0))
        texto = ("el cambio de paradigma es real\n"
                 "nadie te lo va a decir\n"
                 "pero el mercado cambia\n")
        r, j, _, _ = self.correr(datos, texto, nombre="tres-lineas")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(j["tramo"]["lineas_cubiertas"], 3)
        self.assertEqual(j["tramo"]["sin_ubicar"], [])
        self.assertAlmostEqual(j["tramo"]["desde"], 5.0, places=3)
        self.assertAlmostEqual(j["tramo"]["hasta"], 14.9, places=3)
        # La repetición lejana es una toma de la línea 2, pero la cadena no la toma.
        self.assertEqual(len(j["lineas"][1]["tomas"]), 2, j["lineas"][1]["tomas"])
        self.assertAlmostEqual(j["lineas"][1]["tomas"][1]["desde"], 613.0, places=3)
        self.assertAlmostEqual(j["cadena"][1]["desde"], 9.0, places=3)

    def test_5_linea_que_no_se_dijo(self):
        """Una línea sin toma queda en `sin_ubicar` y el tramo se arma con las demás."""
        datos = whisperx(
            por_segundo(["el", "cambio", "de", "paradigma", "es", "real"], inicio=5.0)
            + por_segundo(["pero", "el", "mercado", "cambia"], inicio=9.0))
        texto = ("el cambio de paradigma es real\n"
                 "nadie te lo va a decir\n"
                 "pero el mercado cambia\n")
        r, j, _, _ = self.correr(datos, texto, nombre="sin-ubicar")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(j["tramo"]["lineas_total"], 3)
        self.assertEqual(j["tramo"]["lineas_cubiertas"], 2)
        self.assertEqual(j["tramo"]["sin_ubicar"], [2])
        self.assertEqual(j["lineas"][1]["tomas"], [])
        self.assertIsNone(j["cadena"][1])
        self.assertAlmostEqual(j["tramo"]["desde"], 5.0, places=3)
        self.assertAlmostEqual(j["tramo"]["hasta"], 10.9, places=3)

    def test_6_signos_espanoles(self):
        """"¿Qué cambió?" contra "que cambio": misma normalización, similitud 1,0."""
        datos = whisperx(por_segundo(["y", "después", "que", "cambio"], inicio=1.0))
        r, j, _, _ = self.correr(datos, "¿Qué cambió?\n", nombre="signos")
        self.assertEqual(r.returncode, 0, r.stderr)
        tomas = j["lineas"][0]["tomas"]
        self.assertEqual(len(tomas), 1, tomas)
        self.assertEqual(tomas[0]["similitud"], 1.0)
        self.assertEqual(tomas[0]["dicho"], "que cambio")
        self.assertAlmostEqual(tomas[0]["desde"], 2.0, places=3)
        self.assertAlmostEqual(tomas[0]["hasta"], 2.9, places=3)

    def test_7_la_ultima_repeticion_gana(self):
        """Dos veces igual dentro de la ventana: a igualdad, la cadena toma la última."""
        datos = whisperx(
            por_segundo(["el", "cambio", "de", "paradigma"], inicio=5.0)
            + por_segundo(["el", "cambio", "de", "paradigma"], inicio=15.0)
            + por_segundo(["y", "por", "eso", "insisto"], inicio=20.0))
        texto = "el cambio de paradigma\n y por eso insisto\n"
        r, j, _, _ = self.correr(datos, texto, nombre="ultima-repeticion")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(j["tramo"]["lineas_cubiertas"], 2)
        self.assertEqual(len(j["lineas"][0]["tomas"]), 2, j["lineas"][0]["tomas"])
        self.assertAlmostEqual(j["cadena"][0]["desde"], 15.0, places=3)
        self.assertAlmostEqual(j["cadena"][1]["desde"], 20.0, places=3)

    def test_8_transcripcion_larga(self):
        """5.000 palabras y 30 líneas: termina en menos de 20 s."""
        comun = ["bueno", "entonces", "que", "la", "el", "y", "de", "en", "un", "para",
                 "porque", "cuando", "esto", "cosa", "gente", "siempre", "nunca", "hacer",
                 "tener", "poder", "querer", "decir", "ver", "saber", "dar", "ir", "venir",
                 "tiempo", "forma", "manera", "trabajo", "negocio", "sistema", "persona",
                 "mundo", "vida", "parte", "tema", "punto", "caso"]
        lineas = ["clave%d %s" % (k, " ".join(comun[(k * 7 + j) % len(comun)] for j in range(5)))
                  for k in range(30)]
        relleno = [comun[(i * 13) % len(comun)] for i in range(5000 - 30 * 6)]
        palabras = por_segundo(relleno, paso=0.4, dur=0.3)
        for k, linea in enumerate(lineas):
            sitio = k * 160
            palabras = (palabras[:sitio]
                        + por_segundo(linea.split(), inicio=sitio * 0.4, paso=0.4, dur=0.3)
                        + palabras[sitio:])
        r, j, _, segundos = self.correr(whisperx(palabras), "\n".join(lineas) + "\n",
                                        nombre="larga")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertLess(segundos, TECHO_S, f"tardó {segundos:.1f} s")
        self.assertEqual(j["tramo"]["lineas_total"], 30)
        self.assertGreater(j["tramo"]["lineas_cubiertas"], 25)

    def test_9_errores(self):
        """Inexistente, texto vacío o JSON sin segments: código 1 y nada escrito."""
        salida = self.dir / "error.json"
        guion = self.dir / "guion.txt"
        guion.write_text("una línea\n", encoding="utf-8")
        valido = self.dir / "valido.json"
        valido.write_text(json.dumps(whisperx(por_segundo(["una", "línea"])),
                                     ensure_ascii=False), encoding="utf-8")
        vacio = self.dir / "vacio.txt"
        vacio.write_text("\n  \n\n", encoding="utf-8")
        sin_segments = self.dir / "sin-segments.json"
        sin_segments.write_text('{"otra": "cosa"}', encoding="utf-8")

        casos = [(self.dir / "no-existe.json", guion),
                 (valido, self.dir / "no-existe.txt"),
                 (valido, vacio),
                 (sin_segments, guion)]
        for entrada, texto in casos:
            if salida.exists():
                salida.unlink()
            r = subprocess.run(
                [sys.executable, str(UBICAR), str(entrada), str(texto), str(salida)],
                capture_output=True, text=True, encoding="utf-8", errors="replace")
            self.assertEqual(r.returncode, 1, f"{entrada} {texto}: {r.stdout}")
            self.assertTrue(r.stderr.strip(), f"{entrada} {texto}")
            self.assertFalse(salida.exists(), f"{entrada} {texto}")


if __name__ == "__main__":
    unittest.main()
