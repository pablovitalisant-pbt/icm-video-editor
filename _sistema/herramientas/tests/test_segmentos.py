"""Tests de segmentos.py (S-020): pausas, repeticiones (tomas repetidas, falsos
arranques) y palabras de poca confianza del JSON de WhisperX (v2 §11 paso 28).
JSON sintéticos escritos acá: no hace falta audio.
"""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
SEGMENTOS = RAIZ / "segmentos.py"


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


def palabras_por_segundo(textos, inicio=0.0, paso=1.0, dur=0.8):
    """Tramo de palabras contiguas: 0,8 s de palabra y 0,2 s de hueco."""
    return [(t, inicio + i * paso, inicio + i * paso + dur, 0.9) for i, t in enumerate(textos)]


class Base(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.dir = Path(tempfile.mkdtemp(prefix="segmentos ~ ñ "))

    def correr(self, datos, *args, nombre):
        entrada = self.dir / (nombre + ".json")
        entrada.write_text(json.dumps(datos, ensure_ascii=False), encoding="utf-8")
        salida = self.dir / (nombre + ".out.json")
        if salida.exists():
            salida.unlink()
        r = subprocess.run(
            [sys.executable, str(SEGMENTOS), str(entrada), str(salida), *[str(a) for a in args]],
            capture_output=True, text=True, encoding="utf-8", errors="replace")
        j = json.loads(salida.read_text(encoding="utf-8")) if salida.exists() else None
        return r, j, salida


class TestSegmentos(Base):

    def test_1_pausas(self):
        """0,5 s de hueco se marca; 0,2 s no. Y el resumen sale en una línea."""
        datos = whisperx([("uno", 0.0, 1.0, 0.9), ("dos", 1.5, 2.0, 0.9),
                          ("tres", 2.2, 3.0, 0.4)])
        r, j, salida = self.correr(datos, "--pausa", "0.3", nombre="pausas")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(len(j["pausas"]), 1)
        pausa = j["pausas"][0]
        self.assertEqual((pausa["desde"], pausa["hasta"]), (1.0, 1.5))
        self.assertAlmostEqual(pausa["duracion_s"], 0.5, places=3)
        self.assertEqual(pausa["antes"], 0)
        self.assertEqual(len(j["palabras"]), 3)
        self.assertEqual([p["i"] for p in j["palabras"]], [0, 1, 2])
        self.assertEqual(j["palabras"][0]["texto"], "uno")
        # Dudosas: score bajo el umbral (0,5 por defecto), con su índice.
        self.assertEqual([d["i"] for d in j["dudosas"]], [2])
        self.assertEqual(j["resumen"]["pausas"], 1)
        self.assertAlmostEqual(j["resumen"]["pausas_s"], 0.5, places=3)
        self.assertAlmostEqual(j["resumen"]["duracion_hablada_s"], 2.3, places=3)
        self.assertEqual(j["resumen"]["dudosas"], 1)
        self.assertEqual(j["resumen"]["repeticiones"], 0)
        self.assertEqual(j["resumen"]["falsos_arranques"], 0)
        # Éxito por stdout: "OK <salida>" y el resumen en una línea.
        self.assertEqual(r.stdout.splitlines()[0], "OK " + str(salida))
        self.assertEqual(len(r.stdout.strip().splitlines()), 2)
        # Idempotencia: correr otra vez no cambia la salida.
        antes = salida.read_bytes()
        self.correr(datos, "--pausa", "0.3", nombre="pausas")
        self.assertEqual(salida.read_bytes(), antes)

    def test_2_repeticion_mas_larga(self):
        """Se reporta la secuencia más larga, no además sus pedazos; y respeta --ventana."""
        primera = palabras_por_segundo(["el", "cambio", "de", "paradigma", "es"],
                                       inicio=0.0, paso=0.5, dur=0.4)
        # La segunda toma, 8 s después del fin de la primera (2,4 s).
        segunda = palabras_por_segundo(["el", "cambio", "de", "paradigma", "es", "real"],
                                       inicio=10.4, paso=0.4, dur=0.4)
        r, j, _ = self.correr(whisperx(primera + segunda), nombre="repeticion")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(len(j["repeticiones"]), 1, j["repeticiones"])
        rep = j["repeticiones"][0]
        self.assertEqual(rep["palabras"], 5)
        self.assertEqual(rep["texto"], "el cambio de paradigma es")
        self.assertEqual((rep["primera"]["desde_i"], rep["primera"]["hasta_i"]), (0, 4))
        self.assertEqual((rep["segunda"]["desde_i"], rep["segunda"]["hasta_i"]), (5, 9))
        self.assertAlmostEqual(rep["primera"]["desde"], 0.0, places=3)
        self.assertAlmostEqual(rep["primera"]["hasta"], 2.4, places=3)
        self.assertAlmostEqual(rep["segunda"]["desde"], 10.4, places=3)
        self.assertAlmostEqual(rep["separacion_s"], 8.0, places=3)
        # Con una ventana más corta que la separación, no aparece.
        r2, j2, _ = self.correr(whisperx(primera + segunda), "--ventana", "5",
                                nombre="repeticion-corta")
        self.assertEqual(r2.returncode, 0, r2.stderr)
        self.assertEqual(j2["repeticiones"], [])

    def test_3_normalizacion(self):
        """Tildes, mayúsculas y signos españoles no cambian la secuencia."""
        datos = whisperx([("¿Qué", 0.0, 0.5, 0.9), ("Él", 0.5, 1.0, 0.9),
                          ("cambió", 1.0, 1.5, 0.9), ("que", 2.0, 2.5, 0.9),
                          ("el", 2.5, 3.0, 0.9), ("cambio", 3.0, 3.5, 0.9)])
        r, j, _ = self.correr(datos, nombre="normalizacion")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(len(j["repeticiones"]), 1, j["repeticiones"])
        self.assertEqual(j["repeticiones"][0]["palabras"], 3)
        self.assertEqual(j["repeticiones"][0]["texto"], "que el cambio")

    def test_4_falso_arranque(self):
        """Tramo corto + pausa + las mismas palabras: se marca el tramo descartable."""
        datos = whisperx([("lo", 0.0, 0.4, 0.9), ("que", 0.4, 0.8, 0.9),
                          ("yo", 0.8, 1.2, 0.9), ("lo", 1.8, 2.2, 0.9),
                          ("que", 2.2, 2.6, 0.9), ("yo", 2.6, 3.0, 0.9),
                          ("quiero", 3.0, 3.4, 0.9), ("decir", 3.4, 3.8, 0.9)])
        r, j, _ = self.correr(datos, nombre="falso-arranque")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(len(j["falsos_arranques"]), 1, j["falsos_arranques"])
        falso = j["falsos_arranques"][0]
        self.assertAlmostEqual(falso["desde"], 0.0, places=3)
        self.assertAlmostEqual(falso["hasta"], 1.2, places=3)
        self.assertEqual(j["resumen"]["falsos_arranques"], 1)

    def test_5_palabra_sin_tiempo(self):
        """Una palabra sin start/end hereda el fin de la anterior y no inventa pausa."""
        datos = whisperx([("uno", 0.0, 1.0, 0.9), ("dos", None, None, 0.9),
                          ("tres", 1.0, 2.0, 0.9)])
        r, j, _ = self.correr(datos, nombre="sin-tiempo")
        self.assertEqual(r.returncode, 0, r.stderr)
        dos = j["palabras"][1]
        self.assertTrue(dos["sin_tiempo"])
        self.assertAlmostEqual(dos["inicio"], 1.0, places=3)
        self.assertAlmostEqual(dos["fin"], 1.0, places=3)
        self.assertEqual(j["pausas"], [])
        self.assertEqual(len(j["palabras"]), 3)

    def test_6_tramos(self):
        """--desde/--hasta dejan afuera las palabras de fuera y la repetición cortada."""
        primera = palabras_por_segundo(["bueno", "uno", "dos", "tres"], inicio=0.0, paso=1.0)
        segunda = palabras_por_segundo(["uno", "dos", "tres"], inicio=10.0, paso=0.5, dur=0.4)
        cola = [("cuatro", 30.0, 30.5, 0.9)]
        datos = whisperx(primera + segunda + cola)
        r, j, _ = self.correr(datos, nombre="tramos")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(len(j["palabras"]), 8)
        self.assertEqual(len(j["repeticiones"]), 1, j["repeticiones"])
        # Con el tramo que deja afuera la primera parte, la repetición no se reporta.
        r2, j2, _ = self.correr(datos, "--desde", "5", "--hasta", "20", nombre="tramos-corto")
        self.assertEqual(r2.returncode, 0, r2.stderr)
        self.assertEqual([p["texto"] for p in j2["palabras"]], ["uno", "dos", "tres"])
        self.assertEqual([p["i"] for p in j2["palabras"]], [0, 1, 2])
        self.assertEqual(j2["repeticiones"], [])
        self.assertEqual(j2["resumen"]["palabras"], 3)

    def test_7_errores(self):
        """Archivo inexistente o JSON sin segments: código 1, nada escrito."""
        salida = self.dir / "error.json"
        if salida.exists():
            salida.unlink()
        r = subprocess.run(
            [sys.executable, str(SEGMENTOS), str(self.dir / "no-existe.json"), str(salida)],
            capture_output=True, text=True, encoding="utf-8", errors="replace")
        self.assertEqual(r.returncode, 1)
        self.assertTrue(r.stderr.strip())
        self.assertFalse(salida.exists())
        r2, j2, _ = self.correr({"otra": "cosa"}, nombre="sin-segments")
        self.assertEqual(r2.returncode, 1)
        self.assertTrue(r2.stderr.strip())
        self.assertIsNone(j2)


if __name__ == "__main__":
    unittest.main()
