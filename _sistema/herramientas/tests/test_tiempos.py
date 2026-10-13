"""Tests de tiempos.py (S-130, S-147): cuánto dura cada etapa sin la espera de la respuesta humana,
y el tiempo del pedido a la aprobación de B11 (`pedido`, `aprobado`, `--en`).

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
from datetime import datetime
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]              # _sistema/herramientas
TIEMPOS = RAIZ / "tiempos.py"

ENCABEZADO = "instante\tevento\tetapa\tnota\n"


def iso(texto):
    """El ISO con desfase con que la herramienta escribe una hora local, para comparar."""
    return datetime.fromisoformat(texto).astimezone().isoformat(timespec="seconds")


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

    def ev(self, evento, etapa, ahora, nota=None, codigo=0, en=None, parada=False):
        args = [evento, etapa] + ([nota] if nota else [])
        if en:
            args += ["--en", en]
        if parada:
            args += ["--parada"]
        r = correr(self.carpeta, *args, ahora=ahora)
        self.assertEqual(r.returncode, codigo, f"{evento} {etapa}: {salida(r)}")
        return r

    def pedido(self, ahora, en=None, parada=False, codigo=0):
        args = ["pedido"] + (["--en", en] if en else []) + (["--parada"] if parada else [])
        r = correr(self.carpeta, *args, ahora=ahora)
        self.assertEqual(r.returncode, codigo, f"pedido: {salida(r)}")
        return r

    def resumen(self, ahora="2026-10-08T12:00:00"):
        return correr(self.carpeta, "--resumen", ahora=ahora)

    def datos(self, ahora="2026-10-08T12:00:00"):
        r = self.resumen(ahora)
        self.assertEqual(r.returncode, 0, salida(r))
        return json.loads((self.carpeta / "tiempos.json").read_text(encoding="utf-8")), r

    def escribir(self, filas):
        (self.carpeta / "tiempos.tsv").write_text(
            ENCABEZADO + "".join(f + "\n" for f in filas), encoding="utf-8")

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


class Test147Flujo(Base):
    """S-147 tests 1, 7, 10 y 11: del pedido a la aprobación, con los eventos nuevos."""

    def test_147_ejemplo_pedido_a_aprobado(self):
        """Test 1: el ejemplo completo (hora local −03:00), el bloque y la línea de consola."""
        r = self.pedido("2026-10-13T01:04:00", en="2026-10-13T01:00:00", parada=True)
        self.assertIn("OK pedido 2026-10-13T01:00:00", r.stdout)
        self.ev("inicio", "B01", "2026-10-13T01:04:00")
        self.ev("fin", "B01", "2026-10-13T01:50:00")
        self.ev("inicio", "B11", "2026-10-13T01:50:00")
        self.ev("espera", "B11", "2026-10-13T02:00:00", "parada de B11")
        self.ev("aprobado", "B11", "2026-10-13T02:30:00")

        d, r = self.datos(ahora="2026-10-13T02:30:00")
        self.assertEqual(d["pedido"], iso("2026-10-13T01:00:00"))
        self.assertEqual(d["aprobado"], iso("2026-10-13T02:30:00"))
        h = d["hasta_aprobacion"]
        self.assertAlmostEqual(h["total_s"], 5400, places=3)
        self.assertAlmostEqual(h["trabajo_s"], 3360, places=3)
        self.assertAlmostEqual(h["espera_s"], 2040, places=3)
        self.assertAlmostEqual(h["sin_registro_s"], 0, places=3)
        self.assertEqual(self.etapa(d, "B01")["inicio"], iso("2026-10-13T01:04:00"))
        self.assertEqual(self.etapa(d, "B01")["fin"], iso("2026-10-13T01:50:00"))
        self.assertEqual(self.etapa(d, "B11")["fin"], iso("2026-10-13T02:30:00"))
        self.assertIn("10-13 01:04:00", r.stdout)
        self.assertIn("10-13 02:30:00", r.stdout)
        self.assertIn("Pedido -> aprobado: 90.0 min (trabajo 56.0 + espera 34.0 + sin registro 0.0)",
                      r.stdout)
        antes = (self.carpeta / "tiempos.json").read_text(encoding="utf-8")
        self.resumen(ahora="2026-10-13T02:30:00")
        self.assertEqual((self.carpeta / "tiempos.json").read_text(encoding="utf-8"), antes)

        # B12 corre después de la aprobación: no entra en la ventana pedido → aprobado
        self.ev("inicio", "B12", "2026-10-13T02:40:00")
        d2, _ = self.datos(ahora="2026-10-13T03:00:00")
        self.assertEqual(d2["hasta_aprobacion"], h)
        self.assertEqual(d2["aprobado"], iso("2026-10-13T02:30:00"))

    def test_147_hueco_sin_registro(self):
        """Test 7: un hueco entre etapas dentro de la ventana cuenta como sin registro."""
        self.pedido("2026-10-13T10:00:00", en="2026-10-13T09:58:00", parada=True)
        self.ev("inicio", "B01", "2026-10-13T10:00:00")
        self.ev("fin", "B01", "2026-10-13T10:05:00")
        self.ev("inicio", "B02", "2026-10-13T10:15:00")
        self.ev("espera", "B02", "2026-10-13T10:20:00", "parada de B02")
        self.ev("aprobado", "B02", "2026-10-13T10:30:00")

        d, _ = self.datos(ahora="2026-10-13T10:30:00")
        h = d["hasta_aprobacion"]
        self.assertAlmostEqual(h["total_s"], 1920, places=3)
        self.assertAlmostEqual(h["sin_registro_s"], 600, places=3)

    def test_147_horas_mezcladas(self):
        """Test 10: filas viejas sin desfase y nuevas con desfase, en el mismo archivo."""
        self.escribir(["2026-10-13T09:00:00\tinicio\tinicio\t",
                       "2026-10-13T09:00:00\tfin\tinicio\tpedido"])
        self.ev("inicio", "B01", "2026-10-13T09:05:00")
        self.ev("fin", "B01", "2026-10-13T09:10:00")

        d, r = self.datos(ahora="2026-10-13T09:10:00")
        self.assertEqual(d["pedido"], iso("2026-10-13T09:00:00"))
        self.assertEqual(self.etapa(d, "B01")["inicio"], iso("2026-10-13T09:05:00"))
        self.assertAlmostEqual(self.etapa(d, "B01")["total_s"], 300, places=3)
        self.assertIn("10-13 09:00:00", r.stdout)
        self.assertIn("10-13 09:05:00", r.stdout)

    def test_147_carpeta_con_espacio_tilde_y_ene(self):
        """Test 11: el flujo nuevo escribe en una carpeta con espacio, tilde y ñ."""
        self.assertIn(" ", str(self.carpeta))
        self.pedido("2026-10-13T10:00:00", en="2026-10-13T09:59:00")
        self.ev("inicio", "B01", "2026-10-13T10:00:00")

        d, _ = self.datos(ahora="2026-10-13T10:00:00")
        self.assertEqual(d["pedido"], iso("2026-10-13T09:59:00"))
        self.assertTrue((self.carpeta / "tiempos.tsv").is_file())
        self.assertTrue((self.carpeta / "tiempos.json").is_file())


class Test147Rechazos(Base):
    """S-147 tests 2, 3, 4, 5 y 6: lo que la herramienta rechaza, sin tocar el `.tsv`."""

    def test_147_una_sola_etapa_abierta(self):
        """Test 2: `inicio` de otra etapa con una abierta, ni con la espera abierta."""
        self.ev("inicio", "B01", "2026-10-13T10:00:00")
        antes = self.tsv()
        r = self.ev("inicio", "B02", "2026-10-13T10:01:00", codigo=2)
        self.assertIn("B01 está abierta", salida(r))
        self.assertEqual(self.tsv(), antes)

        self.ev("espera", "B01", "2026-10-13T10:01:00", "parada")
        antes = self.tsv()
        r = self.ev("inicio", "B02", "2026-10-13T10:02:00", codigo=2)
        self.assertIn("B01 está abierta", salida(r))
        self.assertEqual(self.tsv(), antes)

    def test_147_en_invalido(self):
        """Test 3: `--en` anterior al último evento, futuro y no ISO; y el válido que sí entra."""
        self.ev("inicio", "B01", "2026-10-13T10:00:00")
        self.ev("fin", "B01", "2026-10-13T10:01:00")
        antes = self.tsv()
        self.ev("inicio", "B02", "2026-10-13T10:05:00", codigo=2, en="2026-10-13T10:00:30")
        self.ev("inicio", "B02", "2026-10-13T10:05:00", codigo=2, en="2026-10-13T10:06:00")
        self.ev("inicio", "B02", "2026-10-13T10:05:00", codigo=2, en="ayer")
        self.assertEqual(self.tsv(), antes)

        self.ev("inicio", "B02", "2026-10-13T10:05:00", en="2026-10-13T10:02:00")
        self.assertIn(iso("2026-10-13T10:02:00"), self.tsv())

    def test_147_pedido_va_primero(self):
        """Test 4: `pedido` con eventos ya anotados."""
        self.ev("inicio", "B01", "2026-10-13T10:00:00")
        antes = self.tsv()
        r = self.pedido("2026-10-13T10:05:00", en="2026-10-13T09:00:00", codigo=2)
        self.assertIn("pedido va primero", salida(r))
        self.assertEqual(self.tsv(), antes)

    def test_147_aprobado_sin_espera(self):
        """Test 5: `aprobado` sin una espera abierta en esa etapa."""
        self.ev("inicio", "B11", "2026-10-13T10:00:00")
        antes = self.tsv()
        r = self.ev("aprobado", "B11", "2026-10-13T10:05:00", codigo=2)
        self.assertIn("B11 no tiene una espera abierta", salida(r))
        self.assertIn("--en", salida(r))
        self.assertEqual(self.tsv(), antes)

    def test_147_b12_exige_aprobacion(self):
        """Test 6: `inicio B12` sin un `aprobado` antes, y con uno."""
        self.ev("inicio", "B11", "2026-10-13T10:00:00")
        self.ev("espera", "B11", "2026-10-13T10:05:00", "parada de B11")
        antes = self.tsv()
        r = self.ev("inicio", "B12", "2026-10-13T10:06:00", codigo=2)
        self.assertIn("falta la aprobación", salida(r))
        self.assertEqual(self.tsv(), antes)

        self.ev("aprobado", "B11", "2026-10-13T10:10:00")
        self.ev("inicio", "B12", "2026-10-13T10:10:00")


class Test147Avisos(Base):
    """S-147 test 8: la etapa de 0 s se avisa; la que está en curso, no."""

    def test_147_la_etapa_en_curso_no_avisa(self):
        """Test 12: la última etapa abierta está en curso, así que no lleva `quedó abierta`.

        El otro lado sigue avisando (una etapa abierta que no es la última que se abrió, como
        B11 en un `.tsv` viejo): test 9.
        """
        self.pedido("2026-10-13T10:00:00", en="2026-10-13T09:59:00", parada=True)
        self.ev("inicio", "B11", "2026-10-13T10:00:00")
        self.ev("espera", "B11", "2026-10-13T10:05:00", "parada de B11")
        self.ev("aprobado", "B11", "2026-10-13T10:06:00")
        self.ev("inicio", "B12", "2026-10-13T10:06:00")

        d, r = self.datos(ahora="2026-10-13T10:10:00")
        self.assertIn("(abierta)", r.stdout)
        self.assertEqual([a for a in d["avisos"] if "quedó abierta" in a], [], d["avisos"])
        self.assertNotIn("AVISO B12 quedó abierta", r.stdout)

    def test_147_avisos(self):
        self.pedido("2026-10-13T10:00:00", en="2026-10-13T09:59:00", parada=True)
        self.ev("inicio", "B01", "2026-10-13T10:00:00")
        self.ev("fin", "B01", "2026-10-13T10:05:00")
        self.ev("inicio", "B02", "2026-10-13T10:05:00")
        self.ev("fin", "B02", "2026-10-13T10:05:00")
        self.ev("inicio", "B03", "2026-10-13T10:05:00")

        d, r = self.datos(ahora="2026-10-13T10:06:00")
        aviso_cero = "B02 vuelta 1 dura 0 s (inicio y fin anotados juntos)"
        self.assertIn(aviso_cero, d["avisos"])
        self.assertIn(f"AVISO {aviso_cero}", r.stdout)
        # B03 es la última que se abrió: está en curso, así que no lleva aviso (test 12); una
        # abierta que no es la última sí lo lleva (test 9).
        self.assertEqual([a for a in d["avisos"] if "quedó abierta" in a], [], d["avisos"])
        self.assertNotIn("AVISO B03 quedó abierta", r.stdout)


class Test147Tabla(Base):
    """La tabla de la consola: la columna de la etapa mide el nombre más largo de esa tabla."""

    def test_147_tabla_alineada_con_etapa_abierta(self):
        """Test 13: con `B11 (abierta)` la columna de la etapa se estira y las columnas coinciden."""
        self.pedido("2026-10-13T10:00:00", en="2026-10-13T09:59:00", parada=True)
        self.ev("inicio", "B01", "2026-10-13T10:00:00")
        self.ev("fin", "B01", "2026-10-13T10:05:00")
        self.ev("inicio", "B11", "2026-10-13T10:05:00")

        _, r = self.datos(ahora="2026-10-13T10:06:00")
        tabla = [l for l in r.stdout.splitlines()
                 if l.strip() and not l.startswith(("Total:", "Pedido", "AVISO"))]
        self.assertTrue(any("(abierta)" in l for l in tabla), salida(r))
        largos = sorted({len(l) for l in tabla})
        self.assertEqual(len(largos), 1,
                         f"la tabla no está alineada (largos {largos}):\n" + "\n".join(tabla))
        cabecera, abierta = tabla[0], next(l for l in tabla if "(abierta)" in l)
        i = cabecera.index("fin")
        self.assertEqual(abierta[i:i + 3].strip(), "", "el `fin` vacío cae bajo la columna `fin`")


class Test147TsvViejo(Base):
    """S-147 test 9: un `.tsv` de antes del cambio (sin desfase) no rompe el resumen."""

    def test_147_tsv_viejo_sin_desfase(self):
        self.escribir([
            "2026-10-12T00:21:55\tinicio\tB01\t",
            "2026-10-12T00:22:01\tfin\tB01\t",
            "2026-10-12T00:30:52\tinicio\tB04\t",
            "2026-10-12T00:30:52\tfin\tB04\t",
            "2026-10-12T02:02:15\tinicio\tB11\t",
            "2026-10-12T02:13:51\tinicio\tB10c\t",
            "2026-10-12T02:14:45\tfin\tB10c\t",
            "2026-10-12T02:29:36\tinicio\tB10c\t",
            "2026-10-12T02:31:28\tfin\tB10c\t",
            "2026-10-12T12:03:00\tinicio\tB12\t",
            "2026-10-12T12:03:01\tfin\tB12\t",
        ])
        r = self.resumen(ahora="2026-10-12T12:10:00")
        self.assertEqual(r.returncode, 0, salida(r))
        d = json.loads((self.carpeta / "tiempos.json").read_text(encoding="utf-8"))
        self.assertIsNone(d["pedido"])
        self.assertIsNone(d["aprobado"])
        self.assertIsNone(d["hasta_aprobacion"])
        self.assertIn("sin pedido: el tiempo empieza en B01", d["avisos"])
        self.assertIn("B11 quedó abierta", d["avisos"])
        self.assertIn("B04 vuelta 1 dura 0 s (inicio y fin anotados juntos)", d["avisos"])
        self.assertIn("AVISO B11 quedó abierta", r.stdout)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    unittest.main()
