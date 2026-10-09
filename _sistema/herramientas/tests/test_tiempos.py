"""Tests de tiempos.py (S-130): cuánto dura cada etapa sin la espera de la respuesta humana.

Todo se prueba por la línea de comandos, que es como la usa una etapa; el reloj se fija con
`TIEMPOS_AHORA` para que los números no dependan de cuándo se corre. Carpetas temporales, con
espacio, tilde y ñ: nunca material real de Pablo.
"""

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]              # _sistema/herramientas
TIEMPOS = RAIZ / "tiempos.py"

ENCABEZADO = "instante\tevento\tetapa\tnota\n"


def correr(carpeta, *args, ahora):
    if not TIEMPOS.is_file():
        raise AssertionError(f"falta {TIEMPOS.name}")
    entorno = dict(os.environ)
    entorno["TIEMPOS_AHORA"] = ahora
    return subprocess.run([sys.executable, str(TIEMPOS), str(carpeta), *args],
                          capture_output=True, text=True, encoding="utf-8",
                          errors="replace", env=entorno, timeout=120)


def salida(r):
    return (r.stdout or "") + (r.stderr or "")


class Base(unittest.TestCase):

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.carpeta = Path(self._tmp.name) / "video prueba á ñ"
        self.carpeta.mkdir(parents=True, exist_ok=True)

    def ev(self, evento, etapa, ahora, nota=None, codigo=0):
        r = correr(self.carpeta, *[evento, etapa] + ([nota] if nota else []), ahora=ahora)
        self.assertEqual(r.returncode, codigo, f"{evento} {etapa}: {salida(r)}")
        return r

    def resumen(self, ahora="2026-10-08T12:00:00"):
        return correr(self.carpeta, "--resumen", ahora=ahora)

    def datos(self):
        r = self.resumen()
        self.assertEqual(r.returncode, 0, salida(r))
        return json.loads((self.carpeta / "tiempos.json").read_text(encoding="utf-8")), r

    def etapa(self, d, etapa, vuelta=1):
        for e in d["etapas"]:
            if e["etapa"] == etapa and e["vuelta"] == vuelta:
                return e
        raise AssertionError(f"no está {etapa} vuelta {vuelta}: {d['etapas']}")

    def tsv(self):
        return (self.carpeta / "tiempos.tsv").read_text(encoding="utf-8")


class TestResumen(Base):

    def test_1_etapas_con_espera(self):
        self.ev("inicio", "B01", "2026-10-08T10:00:00")
        self.ev("fin", "B01", "2026-10-08T10:05:00")
        self.ev("inicio", "B10b", "2026-10-08T10:05:00")
        self.ev("espera", "B10b", "2026-10-08T10:10:00", "parada de B10c")
        self.ev("sigue", "B10b", "2026-10-08T10:40:00")
        self.ev("fin", "B10b", "2026-10-08T10:50:00")

        d, r = self.datos()
        self.assertAlmostEqual(self.etapa(d, "B01")["trabajo_s"], 300, places=3)
        b10b = self.etapa(d, "B10b")
        self.assertAlmostEqual(b10b["total_s"], 2700, places=3)
        self.assertAlmostEqual(b10b["espera_s"], 1800, places=3)
        self.assertAlmostEqual(b10b["trabajo_s"], 900, places=3)
        self.assertAlmostEqual(d["trabajo_s"], 1200, places=3)
        self.assertAlmostEqual(d["espera_s"], 1800, places=3)
        self.assertIn("Total: 20.0 min de trabajo + 30.0 min de espera", r.stdout)

    def test_2_dos_vueltas(self):
        self.ev("inicio", "B10c", "2026-10-08T09:00:00")
        self.ev("fin", "B10c", "2026-10-08T09:01:00")
        self.ev("inicio", "B10c", "2026-10-08T10:00:00")
        self.ev("fin", "B10c", "2026-10-08T10:01:00")

        d, _ = self.datos()
        self.assertEqual([e["vuelta"] for e in d["etapas"] if e["etapa"] == "B10c"], [1, 2])
        self.assertAlmostEqual(self.etapa(d, "B10c", 1)["total_s"], 60, places=3)
        self.assertAlmostEqual(self.etapa(d, "B10c", 2)["total_s"], 60, places=3)

    def test_5_etapa_abierta(self):
        self.ev("inicio", "B11", "2026-10-08T11:00:00")
        self.ev("espera", "B11", "2026-10-08T11:01:00", "parada de B11")

        d, r = self.datos()
        b11 = self.etapa(d, "B11")
        self.assertIsNone(b11["fin"])
        self.assertAlmostEqual(b11["total_s"], 60, places=3)
        self.assertIn("(abierta)", r.stdout)

    def test_7_sin_tsv(self):
        r = self.resumen()
        self.assertEqual(r.returncode, 2, salida(r))
        self.assertIn("no hay tiempos en", salida(r))
        self.assertFalse((self.carpeta / "tiempos.json").exists())


class TestEventosInvalidos(Base):

    def test_3_fin_sin_inicio_no_toca_el_tsv(self):
        self.ev("inicio", "B01", "2026-10-08T10:00:00")
        self.ev("fin", "B01", "2026-10-08T10:01:00")
        antes = self.tsv()
        self.ev("fin", "B02", "2026-10-08T10:02:00", codigo=2)
        self.assertEqual(self.tsv(), antes)

    def test_4_inicio_repetido_y_espera_sin_abrir(self):
        self.ev("sigue", "B01", "2026-10-08T10:00:00", codigo=2)
        self.ev("inicio", "B01", "2026-10-08T10:01:00")
        self.ev("inicio", "B01", "2026-10-08T10:02:00", codigo=2)
        self.ev("espera", "B01", "2026-10-08T10:03:00")
        self.ev("fin", "B01", "2026-10-08T10:04:00", codigo=2)

    def test_6_encabezado_una_sola_vez(self):
        self.ev("inicio", "B01", "2026-10-08T10:00:00", "arranca")
        self.ev("fin", "B01", "2026-10-08T10:01:00")
        texto = self.tsv()
        self.assertEqual(texto.splitlines()[0] + "\n", ENCABEZADO)
        self.assertEqual(texto.count("instante\tevento\tetapa\tnota"), 1)
        self.assertEqual(len(texto.strip().splitlines()), 3)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    unittest.main()
