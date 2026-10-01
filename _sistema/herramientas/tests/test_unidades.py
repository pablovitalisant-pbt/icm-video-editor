"""Tests de unidades.py (S-025): el tramo partido en oraciones con sus tiempos, sobre
el JSON de WhisperX (v2 §13 paso 31, mapa de contenido). JSON sintéticos: no hace falta audio.
"""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
UNIDADES = RAIZ / "unidades.py"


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


class Base(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.dir = Path(tempfile.mkdtemp(prefix="unidades ~ ñ "))

    def correr(self, datos, *args, nombre):
        entrada = self.dir / (nombre + ".json")
        entrada.write_text(json.dumps(datos, ensure_ascii=False), encoding="utf-8")
        salida = self.dir / (nombre + ".out.json")
        if salida.exists():
            salida.unlink()
        r = subprocess.run(
            [sys.executable, str(UNIDADES), str(entrada), str(salida), *[str(a) for a in args]],
            capture_output=True, text=True, encoding="utf-8", errors="replace")
        j = json.loads(salida.read_text(encoding="utf-8")) if salida.exists() else None
        return r, j, salida


class TestUnidades(Base):

    def test_1_oraciones_con_puntuacion(self):
        """Tres oraciones por puntuación, con los tiempos de sus palabras de borde."""
        datos = whisperx([("Hola.", 0.0, 0.5, 0.9), ("¿Qué", 0.5, 0.9, 0.9),
                          ("tal?", 0.9, 1.3, 0.9), ("Bien!", 1.4, 1.9, 0.9)])
        r, j, salida = self.correr(datos, nombre="puntuacion")
        self.assertEqual(r.returncode, 0, r.stderr)
        u = j["unidades"]
        self.assertEqual([x["texto"] for x in u], ["Hola.", "¿Qué tal?", "Bien!"])
        self.assertEqual([x["n"] for x in u], [1, 2, 3])
        self.assertEqual([(x["desde"], x["hasta"]) for x in u],
                         [(0.0, 0.5), (0.5, 1.3), (1.4, 1.9)])
        self.assertEqual([(x["desde_i"], x["hasta_i"]) for x in u], [(0, 0), (1, 2), (3, 3)])
        self.assertEqual([x["palabras"] for x in u], [1, 2, 1])
        self.assertAlmostEqual(u[1]["duracion_s"], 0.8, places=3)
        # Cierres después del signo también cierran la oración.
        self.assertEqual(j["resumen"]["unidades"], 3)
        self.assertAlmostEqual(j["resumen"]["duracion_tramo_s"], 1.9, places=3)
        self.assertAlmostEqual(j["resumen"]["duracion_hablada_s"], 1.8, places=3)
        # Éxito por stdout: "OK <salida>" y el resumen en una línea.
        self.assertEqual(r.stdout.splitlines()[0], "OK " + str(salida))
        self.assertEqual(len(r.stdout.strip().splitlines()), 2)
        # Idempotencia: correr otra vez no cambia la salida.
        antes = salida.read_bytes()
        self.correr(datos, nombre="puntuacion")
        self.assertEqual(salida.read_bytes(), antes)

    def test_2_cierre_con_comillas_y_pausa_de_corte(self):
        """`.` seguido de comilla cierra; y la pausa mayor que --pausa_corte corta."""
        datos = whisperx([('dijo.', 0.0, 0.5, 0.9), ('"No', 0.5, 0.9, 0.9),
                          ('sé".', 0.9, 1.3, 0.9), ("bueno", 2.3, 2.8, 0.9)])
        r, j, _ = self.correr(datos, nombre="cierres")
        self.assertEqual(r.returncode, 0, r.stderr)
        # "bueno" está a 1,0 s de "sé".: 2,3 − 1,3 = 1,0 > 0,7 por defecto.
        self.assertEqual([x["texto"] for x in j["unidades"]],
                         ['dijo.', '"No sé".', "bueno"])
        # Sin puntuación pero con 1,0 s de pausa: también corta (WhisperX a veces no puntúa).
        dos = whisperx([("uno", 0.0, 0.5, 0.9), ("dos", 1.5, 2.0, 0.9)])
        r2, j2, _ = self.correr(dos, nombre="pausa-larga")
        self.assertEqual(r2.returncode, 0, r2.stderr)
        self.assertEqual([x["texto"] for x in j2["unidades"]], ["uno", "dos"])
        # La misma pareja con 0,4 s de hueco es una sola oración...
        corta = whisperx([("uno", 0.0, 0.5, 0.9), ("dos", 0.9, 1.4, 0.9)])
        r3, j3, _ = self.correr(corta, nombre="pausa-corta")
        self.assertEqual([x["texto"] for x in j3["unidades"]], ["uno dos"])
        # ...salvo que se baje --pausa_corte por debajo del hueco.
        r4, j4, _ = self.correr(corta, "--pausa_corte", "0.3", nombre="pausa-corte-baja")
        self.assertEqual(r4.returncode, 0, r4.stderr)
        self.assertEqual([x["texto"] for x in j4["unidades"]], ["uno", "dos"])

    def test_3_pausa_interna(self):
        """0,5 s dentro de la oración: aparece en pausas_internas y no corta."""
        datos = whisperx([("uno", 0.0, 0.5, 0.9), ("dos", 1.0, 1.5, 0.9),
                          ("tres.", 1.5, 2.0, 0.9)])
        r, j, _ = self.correr(datos, nombre="interna")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(len(j["unidades"]), 1, j["unidades"])
        u = j["unidades"][0]
        self.assertEqual(u["texto"], "uno dos tres.")
        self.assertEqual(len(u["pausas_internas"]), 1)
        pausa = u["pausas_internas"][0]
        self.assertEqual((pausa["desde"], pausa["hasta"]), (0.5, 1.0))
        self.assertAlmostEqual(pausa["duracion_s"], 0.5, places=3)
        self.assertAlmostEqual(u["palabras_por_s"], 3 / 2.0, places=3)
        self.assertEqual(j["resumen"]["pausas_entre_s"], 0.0)

    def test_4_pausas_entre_unidades(self):
        """pausa_antes_s / pausa_despues_s son el hueco con la vecina; null en los bordes."""
        datos = whisperx([("uno", 0.0, 0.5, 0.9), ("dos", 1.5, 2.0, 0.9),
                          ("tres", 2.8, 3.4, 0.9)])  # huecos de 1,0 y 0,8 s: los dos cortan
        r, j, _ = self.correr(datos, nombre="entre")
        self.assertEqual(r.returncode, 0, r.stderr)
        u = j["unidades"]
        self.assertEqual(len(u), 3, u)
        self.assertIsNone(u[0]["pausa_antes_s"])
        self.assertAlmostEqual(u[0]["pausa_despues_s"], 1.0, places=3)
        self.assertAlmostEqual(u[1]["pausa_antes_s"], 1.0, places=3)
        self.assertAlmostEqual(u[1]["pausa_despues_s"], 0.8, places=3)
        self.assertAlmostEqual(u[2]["pausa_antes_s"], 0.8, places=3)
        self.assertIsNone(u[2]["pausa_despues_s"])
        self.assertAlmostEqual(j["resumen"]["pausas_entre_s"], 1.8, places=3)

    def test_5_tramo(self):
        """--desde/--hasta dejan afuera las palabras de fuera; la oración cortada por el
        borde queda con las palabras de adentro."""
        datos = whisperx([("uno", 0.0, 0.5, 0.9), ("dos.", 1.0, 1.5, 0.9),
                          ("tres", 2.0, 2.5, 0.9), ("cuatro.", 3.0, 3.5, 0.9),
                          ("cinco", 10.0, 10.5, 0.9), ("seis.", 11.0, 11.5, 0.9)])
        r, j, _ = self.correr(datos, nombre="tramo")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(len(j["unidades"]), 3, j["unidades"])
        r2, j2, _ = self.correr(datos, "--desde", "1.8", "--hasta", "10.8", nombre="tramo-corto")
        self.assertEqual(r2.returncode, 0, r2.stderr)
        u = j2["unidades"]
        self.assertEqual([x["texto"] for x in u], ["tres cuatro.", "cinco"])
        self.assertEqual([(x["desde_i"], x["hasta_i"]) for x in u], [(0, 1), (2, 2)])
        self.assertAlmostEqual(u[0]["desde"], 2.0, places=3)
        self.assertAlmostEqual(j2["resumen"]["duracion_tramo_s"], 8.5, places=3)

    def test_6_palabra_sin_tiempo(self):
        """Una palabra sin start/end en medio de la oración no corta ni genera pausa."""
        datos = whisperx([("uno", 0.0, 0.5, 0.9), ("dos", None, None, 0.9),
                          ("tres.", 0.5, 1.0, 0.9)])
        r, j, _ = self.correr(datos, nombre="sin-tiempo")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(len(j["unidades"]), 1, j["unidades"])
        u = j["unidades"][0]
        self.assertEqual(u["texto"], "uno dos tres.")
        self.assertEqual(u["palabras"], 3)
        self.assertEqual(u["pausas_internas"], [])
        self.assertAlmostEqual(u["desde"], 0.0, places=3)
        self.assertAlmostEqual(u["hasta"], 1.0, places=3)

    def test_7_errores(self):
        """Archivo inexistente, JSON sin segments o tramo sin palabras: código 1, nada escrito."""
        salida = self.dir / "error.json"
        if salida.exists():
            salida.unlink()
        r = subprocess.run(
            [sys.executable, str(UNIDADES), str(self.dir / "no-existe.json"), str(salida)],
            capture_output=True, text=True, encoding="utf-8", errors="replace")
        self.assertEqual(r.returncode, 1)
        self.assertTrue(r.stderr.strip())
        self.assertFalse(salida.exists())
        r2, j2, _ = self.correr({"otra": "cosa"}, nombre="sin-segments")
        self.assertEqual(r2.returncode, 1)
        self.assertTrue(r2.stderr.strip())
        self.assertIsNone(j2)
        datos = whisperx([("uno.", 0.0, 0.5, 0.9)])
        r3, j3, _ = self.correr(datos, "--desde", "100", nombre="tramo-vacio")
        self.assertEqual(r3.returncode, 1)
        self.assertTrue(r3.stderr.strip())
        self.assertIsNone(j3)


if __name__ == "__main__":
    unittest.main()
