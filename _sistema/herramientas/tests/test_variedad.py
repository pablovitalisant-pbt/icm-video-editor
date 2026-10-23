"""Tests de variedad.py (S-144): dos momentos seguidos no se ven iguales.

La `caja` del control va en la forma `[x, y, w, h]` que deja el motor (S-143, S-145).

Todo sintético: el control (con `caja` y `firma`) y los paquetes se escriben en una carpeta
temporal, con espacio, tilde y ñ. Nunca material real de Pablo.
"""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]              # _sistema/herramientas
TOOL = RAIZ / "variedad.py"

PASO = 0.5
CAJA_A = [0, 0, 100, 100]                                # 100x100
CAJA_B = [50, 0, 100, 100]                               # iou ~0,33 con A (otra caja)
CAJA_C = [11, 0, 100, 100]                               # iou ~0,80 con A


def firma(v):
    """60 celdas x 3 canales, todas con el mismo valor."""
    return [[v, v, v] for _ in range(60)]


def cuadros(desde, hasta, caja, valor):
    """Los cuadros de un momento, medio segundo cada uno, medio abierto [desde, hasta)."""
    t = desde
    salida = []
    while t < hasta - 1e-9:
        salida.append({"t": round(t, 3), "caja": caja, "firma": firma(valor)})
        t += PASO
    return salida


def paquetes(duracion, tramos):
    return {"duracion_s": duracion,
            "graficos": [{"id": i, "desde_s": d, "hasta_s": h} for i, d, h in tramos]}


def correr(carpeta, control, paq, *args):
    if not TOOL.is_file():
        raise AssertionError(f"falta {TOOL.name}")
    ruta_control = carpeta / "control-persona.json"
    ruta_paq = carpeta / "paquetes.json"
    ruta_sal = carpeta / "variedad.json"
    ruta_control.write_text(json.dumps(control), encoding="utf-8")
    ruta_paq.write_text(json.dumps(paq), encoding="utf-8")
    r = subprocess.run([sys.executable, str(TOOL), str(ruta_control), str(ruta_paq),
                        str(ruta_sal), *args],
                       capture_output=True, text=True, encoding="utf-8",
                       errors="replace", timeout=120)
    datos = None
    if ruta_sal.exists():
        datos = json.loads(ruta_sal.read_text(encoding="utf-8"))
    return r, datos


def firma_columnas():
    """60 celdas (6 columnas x 10 filas): cada columna con su valor, para notar el espejo."""
    return [[c * 20, c * 20 + 10, c * 20 + 20] for _ in range(10) for c in range(6)]


def en_espejo(f):
    """La firma con las 6 columnas al revés (lo que hace la herramienta)."""
    return [f[(i // 6) * 6 + (5 - i % 6)] for i in range(60)]


def cuadros_firma(desde, hasta, caja, fmat):
    """Como `cuadros`, pero con la firma dada."""
    t, salida = desde, []
    while t < hasta - 1e-9:
        salida.append({"t": round(t, 3), "caja": caja, "firma": fmat})
        t += PASO
    return salida


def bloques(cajas):
    """Momentos de 2 s seguidos (uno por caja), firma alternada para que no repitan de a pares."""
    paq, cuads, t = [], [], 0.0
    for n, caja in enumerate(cajas):
        paq.append((f"g{n + 1:02d}", t, t + 2))
        cuads += cuadros(t, t + 2, caja, 10 if n % 2 == 0 else 70)
        t += 2
    return cuads, paquetes(t, paq)


class Base(unittest.TestCase):

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.carpeta = Path(self._tmp.name) / "video prueba á ñ"
        self.carpeta.mkdir(parents=True, exist_ok=True)

    def momento(self, datos, mid):
        for m in datos["momentos"]:
            if m["id"] == mid:
                return m
        raise AssertionError(f"no está el momento {mid}: {datos['momentos']}")


class TestVariedad(Base):

    def test_1_tres_iguales(self):
        cuads = (cuadros(0, 2, CAJA_A, 10) + cuadros(2, 4, CAJA_A, 10)
                 + cuadros(4, 6, CAJA_A, 10))
        r, d = correr(self.carpeta, {"paso": PASO, "cuadros": cuads},
                      paquetes(6.0, [("g01", 0, 2), ("g02", 2, 4), ("g03", 4, 6)]))
        self.assertEqual(r.returncode, 1, (r.stdout or "") + (r.stderr or ""))
        self.assertIsNone(d["momentos"][0]["repite"])            # el primero no tiene anterior
        self.assertTrue(self.momento(d, "g02")["repite"])
        self.assertTrue(self.momento(d, "g03")["repite"])
        self.assertEqual(d["repetidos"], 2)
        self.assertIn("OK 3 momentos, 2 repiten", r.stdout)
        self.assertIn("REPITE g02", r.stdout)

    def test_2_otra_caja(self):
        cuads = (cuadros(0, 2, CAJA_A, 10) + cuadros(2, 4, CAJA_B, 10)
                 + cuadros(4, 6, CAJA_B, 10))
        r, d = correr(self.carpeta, {"paso": PASO, "cuadros": cuads},
                      paquetes(6.0, [("g01", 0, 2), ("g02", 2, 4), ("g03", 4, 6)]))
        self.assertEqual(r.returncode, 1, (r.stdout or "") + (r.stderr or ""))
        g02 = self.momento(d, "g02")
        self.assertFalse(g02["repite"])
        self.assertLess(g02["iou_con_anterior"], 0.4)
        self.assertTrue(self.momento(d, "g03")["repite"])
        self.assertEqual(d["repetidos"], 1)

    def test_3_misma_caja_firma_distinta(self):
        cuads = cuadros(0, 2, CAJA_A, 10) + cuadros(2, 4, CAJA_A, 70)
        r, d = correr(self.carpeta, {"paso": PASO, "cuadros": cuads},
                      paquetes(4.0, [("g01", 0, 2), ("g02", 2, 4)]))
        # S-146: dos momentos de un solo tipo son monotonía (código 1); la firma distinta
        # sigue sin repetir, que es lo que prueba este test.
        self.assertEqual(r.returncode, 1, (r.stdout or "") + (r.stderr or ""))
        self.assertIn("MONOTONO", r.stdout)
        g02 = self.momento(d, "g02")
        self.assertFalse(g02["repite"])
        self.assertAlmostEqual(g02["dif_con_anterior"], 60, places=1)

    def test_4_hueco_sin_grafico(self):
        # sin-grafico: hay hueco de gráfico, pero la persona sigue igual (no es "sin persona").
        cuads = cuadros(0, 2, CAJA_A, 10) + cuadros(2, 4, CAJA_A, 10) + cuadros(4, 6, CAJA_A, 10)
        r, d = correr(self.carpeta, {"paso": PASO, "cuadros": cuads},
                      paquetes(6.0, [("g01", 0, 2), ("g02", 4, 6)]))
        self.assertEqual(r.returncode, 1, (r.stdout or "") + (r.stderr or ""))
        hueco = self.momento(d, "sin-grafico")
        self.assertAlmostEqual(hueco["desde_s"], 2, places=3)
        self.assertAlmostEqual(hueco["hasta_s"], 4, places=3)
        self.assertIn("iou_con_anterior", hueco)                 # se compara con el anterior
        self.assertEqual([m["id"] for m in d["momentos"]], ["g01", "sin-grafico", "g02"])

    def test_5_control_sin_caja(self):
        cuads = [{"t": 0.0, "firma": firma(10)}]                 # anterior a S-143
        r, d = correr(self.carpeta, {"paso": PASO, "cuadros": cuads},
                      paquetes(2.0, [("g01", 0, 2)]))
        self.assertEqual(r.returncode, 2, (r.stdout or "") + (r.stderr or ""))
        self.assertIn("vuelve a correr el control (falta caja/firma)",
                      (r.stdout or "") + (r.stderr or ""))
        self.assertIsNone(d)

    def test_6_iou_mas_exigente(self):
        cuads = cuadros(0, 2, CAJA_A, 10) + cuadros(2, 4, CAJA_C, 10)
        r0, d0 = correr(self.carpeta, {"paso": PASO, "cuadros": cuads},
                        paquetes(4.0, [("g01", 0, 2), ("g02", 2, 4)]))
        self.assertEqual(r0.returncode, 1, (r0.stdout or "") + (r0.stderr or ""))
        self.assertTrue(self.momento(d0, "g02")["repite"])
        r1, d1 = correr(self.carpeta, {"paso": PASO, "cuadros": cuads},
                        paquetes(4.0, [("g01", 0, 2), ("g02", 2, 4)]), "--iou", "0.9")
        # S-146: sigue sin repetir (lo que prueba el test); el código es 1 por monotonía.
        self.assertEqual(self.momento(d1, "g02")["repite"], False)
        self.assertEqual(r1.returncode, 1, (r1.stdout or "") + (r1.stderr or ""))

    def test_7_carpeta_con_espacio_tilde_y_ene(self):
        cuads = cuadros(0, 2, CAJA_A, 10) + cuadros(2, 4, CAJA_C, 10)
        r, d = correr(self.carpeta, {"paso": PASO, "cuadros": cuads},
                      paquetes(4.0, [("g01", 0, 2), ("g02", 2, 4)]))
        self.assertEqual(r.returncode, 1, (r.stdout or "") + (r.stderr or ""))
        self.assertTrue((self.carpeta / "variedad.json").is_file())
        self.assertEqual(d["repetidos"], 1)                      # leyó y escribió esa carpeta

    def test_8_caja_diccionario(self):
        cuads = cuadros(0, 2, CAJA_A, 10)
        cuads[1]["caja"] = {"x0": 0, "y0": 0, "x1": 100, "y1": 100}   # otra forma, no [x,y,w,h]
        r, d = correr(self.carpeta, {"paso": PASO, "cuadros": cuads},
                      paquetes(2.0, [("g01", 0, 2)]))
        self.assertEqual(r.returncode, 2, (r.stdout or "") + (r.stderr or ""))
        self.assertIn("caja con forma inesperada en t=0.5",
                      (r.stdout or "") + (r.stderr or ""))
        self.assertIsNone(d)

    def test_9_control_real(self):
        # La forma exacta que deja el motor (S-143): caja como [x, y, w, h] o null.
        cuads = [
            {"t": 0.0, "en_pantalla": True, "tapada": False, "corte_px": 0,
             "caja": [0.1, 0.2, 0.3, 0.4], "firma": firma(10)},
            {"t": 0.5, "en_pantalla": True, "tapada": False, "corte_px": 0,
             "caja": [0.1, 0.2, 0.3, 0.4], "firma": firma(10)},
        ]
        control = {"paso": PASO, "cuadros": cuads, "tapadas": 0, "cortes": [0.5]}
        r, d = correr(self.carpeta, control, paquetes(1.0, [("g01", 0, 1)]))
        # S-146: un solo momento es "una sola composición" (código 1); no es error (ese es 2).
        self.assertEqual(r.returncode, 1, (r.stdout or "") + (r.stderr or ""))
        self.assertIsNotNone(d)                                  # corrió sin error
        self.assertEqual(self.momento(d, "g01")["caja"], [0.1, 0.2, 0.3, 0.4])


    def test_10_espejo(self):
        # La misma caja de los dos lados (x 0,02 ↔ 0,30) y la firma en espejo: repite.
        cuads = (cuadros_firma(0, 2, [0.02, 0.14, 0.68, 0.72], firma_columnas())
                 + cuadros_firma(2, 4, [0.30, 0.14, 0.68, 0.72], en_espejo(firma_columnas())))
        r, d = correr(self.carpeta, {"paso": PASO, "cuadros": cuads},
                      paquetes(4.0, [("g01", 0, 2), ("g02", 2, 4)]))
        self.assertEqual(r.returncode, 1, (r.stdout or "") + (r.stderr or ""))
        g02 = self.momento(d, "g02")
        self.assertTrue(g02["repite"])
        self.assertTrue(g02["espejo"])
        self.assertIn("(en espejo)", r.stdout)

    def test_11_espejo_otro_tamano(self):
        # Mismo lado, pero la persona mide w 0,4: el espejo ya no la hace igual.
        cuads = (cuadros_firma(0, 2, [0.02, 0.14, 0.68, 0.72], firma_columnas())
                 + cuadros_firma(2, 4, [0.30, 0.14, 0.40, 0.72], en_espejo(firma_columnas())))
        r, d = correr(self.carpeta, {"paso": PASO, "cuadros": cuads},
                      paquetes(4.0, [("g01", 0, 2), ("g02", 2, 4)]))
        self.assertEqual(r.returncode, 0, (r.stdout or "") + (r.stderr or ""))
        self.assertFalse(self.momento(d, "g02")["repite"])

    def test_12_monotono(self):
        # Diez momentos alternando lado con la misma caja: un solo tipo en todo el video.
        a, b = [0.02, 0.14, 0.68, 0.72], [0.30, 0.14, 0.68, 0.72]
        cuads, paq = bloques([a if n % 2 == 0 else b for n in range(10)])
        r, d = correr(self.carpeta, {"paso": PASO, "cuadros": cuads}, paq)
        self.assertEqual(r.returncode, 1, (r.stdout or "") + (r.stderr or ""))
        self.assertIn("MONOTONO: media-centro en 10 de 10", r.stdout)
        self.assertEqual(d["tipos"]["media-centro"], 10)

    def test_13_tres_tipos_repartidos(self):
        m, g, c = [0.02, 0.14, 0.68, 0.72], [0, 0, 1, 1], [0.02, 0.30, 0.40, 0.60]
        cuads, paq = bloques([m, m, m, m, g, g, g, c, c, c])
        r, d = correr(self.carpeta, {"paso": PASO, "cuadros": cuads}, paq)
        self.assertEqual(r.returncode, 0, (r.stdout or "") + (r.stderr or ""))
        self.assertNotIn("MONOTONO", r.stdout)
        self.assertEqual(d["tipos"], {"media-centro": 4, "grande-centro": 3, "chica-centro": 3})

    def test_14_max_tipo(self):
        # Ocho de diez de un tipo: con --max_tipo 0.9 no es monotonía.
        m, c = [0.02, 0.14, 0.68, 0.72], [0.02, 0.30, 0.40, 0.60]
        cuads, paq = bloques([m] * 8 + [c] * 2)
        r, d = correr(self.carpeta, {"paso": PASO, "cuadros": cuads}, paq, "--max_tipo", "0.9")
        self.assertEqual(r.returncode, 0, (r.stdout or "") + (r.stderr or ""))
        self.assertNotIn("MONOTONO", r.stdout)
        self.assertEqual(d["tipos"]["media-centro"], 8)

    def test_15_ventana_broll(self):
        # S-155: g01 y g03 son la misma persona y g02 está tapado por b-roll.
        broll = [{"t": round(t, 3), "broll": True} for t in (2.0, 2.5, 3.0, 3.5)]
        cuads = cuadros(0, 2, CAJA_A, 10) + broll + cuadros(4, 6, CAJA_A, 10)
        r, d = correr(self.carpeta, {"paso": PASO, "cuadros": cuads},
                      paquetes(6.0, [("g01", 0, 2), ("g02", 2, 4), ("g03", 4, 6)]))
        self.assertEqual(r.returncode, 1, (r.stdout or "") + (r.stderr or ""))
        self.assertIsNotNone(d, (r.stdout or "") + (r.stderr or ""))
        self.assertIsNone(self.momento(d, "g01")["repite"])       # el primero no tiene anterior
        self.assertIsNone(self.momento(d, "g02")["repite"])       # solo b-roll: no se compara
        self.assertTrue(self.momento(d, "g03")["repite"])         # se compara con g01
        self.assertEqual(d["repetidos"], 1)
        self.assertNotIn("REPITE g02", r.stdout)

    def test_16_sin_broll_igual_que_hoy(self):
        # Sin cuadros broll, el mismo caso que test_1 (S-155 no cambia nada).
        cuads = (cuadros(0, 2, CAJA_A, 10) + cuadros(2, 4, CAJA_A, 10)
                 + cuadros(4, 6, CAJA_A, 10))
        r, d = correr(self.carpeta, {"paso": PASO, "cuadros": cuads},
                      paquetes(6.0, [("g01", 0, 2), ("g02", 2, 4), ("g03", 4, 6)]))
        self.assertEqual(r.returncode, 1, (r.stdout or "") + (r.stderr or ""))
        self.assertEqual(d["repetidos"], 2)
        self.assertTrue(self.momento(d, "g02")["repite"])
        self.assertTrue(self.momento(d, "g03")["repite"])

    def test_17_momentos_todo_broll_fuera_de_tipos(self):
        # S-155: tres momentos enteros de b-roll no cuentan como "sin-persona" ni para
        # MONOTONO; solo quedan los dos momentos de la persona.
        broll = []
        for d in range(2, 8, 2):
            broll += [{"t": round(t, 3), "broll": True} for t in (d, d + 0.5, d + 1, d + 1.5)]
        cuads = cuadros(0, 2, CAJA_A, 10) + broll + cuadros(8, 10, CAJA_A, 10)
        r, d = correr(self.carpeta, {"paso": PASO, "cuadros": cuads},
                      paquetes(10.0, [("g01", 0, 2), ("g02", 2, 4), ("g03", 4, 6),
                                      ("g04", 6, 8), ("g05", 8, 10)]))
        self.assertEqual(r.returncode, 1, (r.stdout or "") + (r.stderr or ""))
        self.assertIsNotNone(d, (r.stdout or "") + (r.stderr or ""))
        self.assertEqual(d["tipos"], {"grande-abajo": 2})
        self.assertNotIn("MONOTONO", r.stdout)
        self.assertTrue(self.momento(d, "g05")["repite"])         # se compara con g01


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    unittest.main()
