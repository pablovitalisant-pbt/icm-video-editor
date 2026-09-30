# -*- coding: utf-8 -*-
"""Tests de _construccion/verificar.py (S-001).

Cada test arma un ICM minimo en una carpeta temporal cuyo nombre tiene espacio
y tilde, y corre el script como subproceso (asi se prueba tambien el codigo de
salida y la codificacion de stdout).
"""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

VERIFICAR = Path(__file__).resolve().parents[1] / "verificar.py"
SECCIONES = ("Entradas", "Proceso", "Salidas", "Revisión", "Medido")
TABLA = "| ID | Etapa | Fuentes | Estado |\n|---|---|---|---|\n"


def correr(raiz):
    r = subprocess.run(
        [sys.executable, str(VERIFICAR), "--raiz", str(raiz)],
        capture_output=True, text=True, encoding="utf-8")
    return r.returncode, r.stdout


def fila(id_, estado, etapa="Una etapa", fuentes="§4"):
    return f"| {id_} | {etapa} | {fuentes} | {estado} |"


class Caso(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory(prefix="icm prueba ~ ")
        self.raiz = Path(self._tmp.name)

    def tearDown(self):
        self._tmp.cleanup()

    def escribir(self, rel, texto):
        p = self.raiz / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(texto, encoding="utf-8")
        return p

    def estado(self, filas, claude):
        self.escribir("_construccion/ESTADO.md",
                      "# ESTADO\n\n## Etapas\n\n" + TABLA + "\n".join(filas) + "\n")
        self.escribir("CLAUDE.md", claude)

    def context(self, id_, secciones=SECCIONES, cita=""):
        cuerpo = "".join(f"## {s}\n\nnada\n\n" for s in secciones)
        if cita:
            cuerpo += f"`{cita}`\n"
        self.escribir(f"etapas/{id_}_prueba/CONTEXT.md", f"# {id_}\n\n" + cuerpo)

    def ruta_etapa(self, id_):
        return f"etapas/{id_}_prueba/CONTEXT.md"


class TestVerificar(Caso):

    def test_1_estado_desconocido(self):
        self.estado([fila("A01", "terminada")], claude="# ICM\n")
        rc, out = correr(self.raiz)
        self.assertEqual(rc, 1, out)
        self.assertIn("ERROR", out)
        self.assertIn("A01", out)

    def test_2_documentada_sin_carpeta_de_etapa(self):
        # Ejemplo literal del contrato: sin carpeta y sin ruta en CLAUDE.md = 2 errores.
        self.estado([fila("A01", "documentada")], claude="# ICM\n")
        rc, out = correr(self.raiz)
        self.assertEqual(rc, 1, out)
        self.assertIn("ERROR A01: falta etapas/A01_*/CONTEXT.md", out)
        self.assertIn("ERROR A01: documentada pero no enrutada en CLAUDE.md", out)
        self.assertIn("FALLA: 2 errores", out)

    def test_3_context_sin_seccion_medido(self):
        self.estado([fila("A01", "documentada")], claude=self.ruta_etapa("A01"))
        self.context("A01", secciones=("Entradas", "Proceso", "Salidas", "Revisión"))
        rc, out = correr(self.raiz)
        self.assertEqual(rc, 1, out)
        self.assertIn("ERROR", out)
        self.assertIn("Medido", out)

    def test_4_script_citado_inexistente_y_luego_existente(self):
        self.estado([fila("A01", "documentada")], claude=self.ruta_etapa("A01"))
        self.context("A01", cita="_sistema/herramientas/recorta.py")
        rc, out = correr(self.raiz)
        self.assertEqual(rc, 1, out)
        self.assertIn("no existe el script", out)

        self.escribir("_sistema/herramientas/recorta.py", "x = 1\n")
        rc, out = correr(self.raiz)
        self.assertEqual(rc, 0, out)
        self.assertIn("OK", out)

    def test_5_documentada_sin_ruta_en_claude(self):
        self.estado([fila("A01", "documentada")], claude="# ICM\n\nnada mas\n")
        self.context("A01")
        rc, out = correr(self.raiz)
        self.assertEqual(rc, 1, out)
        self.assertIn("no enrutada en CLAUDE.md", out)

    def test_6_enrutada_antes_de_documentada(self):
        self.estado([fila("A01", "plan")], claude=self.ruta_etapa("A01"))
        rc, out = correr(self.raiz)
        self.assertEqual(rc, 1, out)
        self.assertIn("antes de estar documentada", out)

    def test_7_revision_de_pablo_en_utf8(self):
        self.estado([fila("A01", "documentada")], claude=self.ruta_etapa("A01"))
        self.context("A01", secciones=("Entradas", "Proceso", "Salidas",
                                       "Revisión de Pablo", "Medido"))
        rc, out = correr(self.raiz)
        self.assertEqual(rc, 0, out)

    def test_8_humo_todo_en_plan(self):
        self.estado([fila("A01", "plan"), fila("B01", "plan")], claude="# ICM\n")
        rc, out = correr(self.raiz)
        self.assertEqual(rc, 0, out)
        self.assertIn("OK", out)

    def test_9_etapa_completa_y_correcta(self):
        self.estado([fila("A01", "documentada")], claude="# ICM\n\n" + self.ruta_etapa("A01"))
        self.escribir("_sistema/herramientas/recorta.py", "x = 1\n")
        self.context("A01", cita="_sistema/herramientas/recorta.py")
        rc, out = correr(self.raiz)
        self.assertEqual(rc, 0, out)
        self.assertIn("OK", out)


if __name__ == "__main__":
    unittest.main()
