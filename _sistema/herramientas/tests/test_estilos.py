"""Tests de estilos.py (S-110): la lista de estilos listos y el estado de un estilo.

Todo se arma en una carpeta temporal: nunca se lee `estilos/` ni `referencias/` del ICM.
La herramienta se corre como proceso (el Python del entorno) y se miran su salida y su codigo.
"""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]          # _sistema/herramientas
ESTILOS = RAIZ / "estilos.py"
PY = RAIZ / ".venv" / "Scripts" / "python.exe"

try:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
except Exception:
    pass


def correr(*args, raiz):
    return subprocess.run(
        [str(PY), str(ESTILOS), *args, "--raiz", str(raiz)],
        capture_output=True, text=True, encoding="utf-8",
    )


def escribir_estilo(raiz, bloque, slug, texto):
    carpeta = raiz / "estilos" / bloque / slug
    carpeta.mkdir(parents=True, exist_ok=True)
    (carpeta / "estilo.md").write_text(texto, encoding="utf-8")
    return carpeta


def tocar(carpeta, *partes):
    archivo = carpeta.joinpath(*partes)
    archivo.parent.mkdir(parents=True, exist_ok=True)
    archivo.write_text("x", encoding="utf-8")
    return archivo


def lineas_lista(salida):
    """Bloques [grupo edicion, grupo graficos, sin_terminar, motor_anterior]."""
    grupos = {"ED": [], "GR": [], "ST": [], "MA": []}
    actual = None
    for linea in salida.splitlines():
        if linea.startswith("ESTILOS DE EDICIÓN"):
            actual = "ED"
        elif linea.startswith("ESTILOS DE GRÁFICOS"):
            actual = "GR"
        elif linea.startswith("SIN TERMINAR"):
            actual = "ST"
        elif linea.startswith("MOTOR ANTERIOR"):
            actual = "MA"
        elif actual and linea.strip():
            grupos[actual].append(linea)
    return grupos


RAIZ_LISTA = None


def armar_lista(base):
    """Arma la raiz del test 1-3. Devuelve la carpeta."""
    # Edicion.
    a = escribir_estilo(base, "edicion", "alfa-listo", (
        "---\n"
        "nombre: Alfa Listo\n"
        "slug: alfa-listo\n"
        "referencias:\n"
        "- referencias/ref-uno\n"
        "- referencias/ref-dos\n"
        "- referencias/ref-tres\n"
        "aprobado: 2026-10-05 (Pablo, parada A07)\n"
        "---\n"
    ))
    tocar(a, "style-system.json")
    z = escribir_estilo(base, "edicion", "zeta-listo", (
        "---\n"
        "nombre: Zeta Listo\n"
        "referencia: referencias/ref-zeta\n"
        "aprobado: 2026-10-01 (A-016)\n"
        "---\n"
    ))
    tocar(z, "style-system.json")
    escribir_estilo(base, "edicion", "sin-system", (
        "---\n"
        "nombre: Sin System\n"
        "aprobado: 2026-10-02\n"
        "---\n"
    ))
    escribir_estilo(base, "edicion", "sin-aprobado", (
        "---\n"
        "nombre: Sin Aprobado\n"
        "referencia: referencias/x\n"
        "---\n"
    ))
    # Graficos.
    escribir_estilo(base, "graficos", "seek-listo", (
        "---\n"
        "nombre: Seek Listo\n"
        "referencias:\n"
        "- referencias/g-ref\n"
        "motor: seek (programa que dibuja el cuadro entero)\n"
        "aprobado: 2026-10-08 (Pablo)\n"
        "---\n"
    ))
    escribir_estilo(base, "graficos", "otro-motor", (
        "---\n"
        "nombre: Otro Motor\n"
        "motor: hyperframes\n"
        "aprobado: 2026-10-04 (chequeo)\n"
        "---\n"
    ))
    escribir_estilo(base, "graficos", "g-sin-aprobado", (
        "---\n"
        "nombre: Sin Aprobado G\n"
        "motor: seek\n"
        "---\n"
    ))
    return base


class TestLista(unittest.TestCase):
    def setUp(self):
        self.assertTrue(ESTILOS.exists(), f"falta la herramienta: {ESTILOS}")
        self.tmp = tempfile.TemporaryDirectory()
        self.base = Path(self.tmp.name)
        armar_lista(self.base)

    def tearDown(self):
        self.tmp.cleanup()

    def test_01_lista_consola(self):
        r = correr("--lista", raiz=self.base)
        self.assertEqual(r.returncode, 0, r.stderr)
        lineas = r.stdout.splitlines()
        # Orden y numeracion de los grupos.
        esperado_ed = [
            "1. Alfa Listo (alfa-listo) · 3 referencias · aprobado 2026-10-05",
            "2. Zeta Listo (zeta-listo) · 1 referencia · aprobado 2026-10-01",
        ]
        esperado_gr = [
            "1. Seek Listo (seek-listo) · 1 referencia · aprobado 2026-10-08",
        ]
        idx_ed = lineas.index("ESTILOS DE EDICIÓN")
        idx_gr = lineas.index("ESTILOS DE GRÁFICOS")
        self.assertEqual(lineas[idx_ed + 1:idx_ed + 3], esperado_ed)
        self.assertEqual(lineas[idx_gr + 1:idx_gr + 2], esperado_gr)
        # El orden importa: edicion antes que graficos.
        self.assertLess(idx_ed, idx_gr)
        # Secciones de descarte (orden no exigido: se comparan como conjunto).
        grupos = lineas_lista(r.stdout)
        self.assertEqual(sorted(grupos["ST"]), sorted([
            "- g-sin-aprobado (graficos): sin aprobado",
            "- sin-aprobado (edicion): sin aprobado",
            "- sin-system (edicion): sin style-system.json",
        ]))
        self.assertEqual(grupos["MA"], ["- otro-motor"])

    def test_02_conteo_referencias(self):
        r = correr("--lista", raiz=self.base)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("1. Alfa Listo (alfa-listo) · 3 referencias", r.stdout)
        self.assertIn("2. Zeta Listo (zeta-listo) · 1 referencia", r.stdout)

    def test_03_json(self):
        r = correr("--lista", "--json", raiz=self.base)
        self.assertEqual(r.returncode, 0, r.stderr)
        datos = json.loads(r.stdout)
        self.assertEqual([e["slug"] for e in datos["edicion"]], ["alfa-listo", "zeta-listo"])
        self.assertEqual(datos["edicion"][0]["nombre"], "Alfa Listo")
        self.assertEqual(datos["edicion"][0]["referencias"],
                         ["referencias/ref-uno", "referencias/ref-dos", "referencias/ref-tres"])
        self.assertEqual(datos["edicion"][0]["aprobado"], "2026-10-05")
        self.assertEqual(datos["edicion"][1]["referencias"], ["referencias/ref-zeta"])
        self.assertEqual([e["slug"] for e in datos["graficos"]], ["seek-listo"])
        self.assertEqual(datos["graficos"][0]["aprobado"], "2026-10-08")
        self.assertEqual(
            sorted((e["slug"], e["bloque"], e["motivo"]) for e in datos["sin_terminar"]),
            sorted([
                ("sin-system", "edicion", "sin style-system.json"),
                ("sin-aprobado", "edicion", "sin aprobado"),
                ("g-sin-aprobado", "graficos", "sin aprobado"),
            ]),
        )
        self.assertEqual(datos["motor_anterior"], ["otro-motor"])


class TestFrontmatterRoto(unittest.TestCase):
    def setUp(self):
        self.assertTrue(ESTILOS.exists(), f"falta la herramienta: {ESTILOS}")
        self.tmp = tempfile.TemporaryDirectory()
        self.base = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_04_sin_frontmatter(self):
        escribir_estilo(self.base, "edicion", "roto", "sin frontmatter\nnada\n")
        escribir_estilo(self.base, "edicion", "bueno", (
            "---\nnombre: Bueno\naprobado: 2026-10-07\n---\n"
        ))
        tocar(self.base, "estilos", "edicion", "bueno", "style-system.json")
        r = correr("--lista", raiz=self.base)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("- roto (edicion): estilo.md sin frontmatter", r.stdout)
        self.assertIn("1. Bueno (bueno) · 0 referencias · aprobado 2026-10-07", r.stdout)


class TestEstadoEdicion(unittest.TestCase):
    def setUp(self):
        self.assertTrue(ESTILOS.exists(), f"falta la herramienta: {ESTILOS}")
        self.tmp = tempfile.TemporaryDirectory()
        self.base = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def _salidas_ref(self, nombre, etapas):
        carpeta = self.base / "referencias" / nombre
        nombres = {
            "A01": "ingesta.json",
            "A02": "analisis/reference-technical.json",
            "A03": "analisis/reference-transcript.json",
            "A04": "analisis/reference-visual.json",
            "A05": "analisis/reference-audio.json",
            "A06": "analisis/reference-narrative.json",
        }
        for etapa in etapas:
            tocar(carpeta, *nombres[etapa].split("/"))

    def test_05_referencia_incompleta(self):
        carpeta = escribir_estilo(self.base, "edicion", "estado-uno", (
            "---\n"
            "nombre: Estado Uno\n"
            "referencias:\n"
            "- referencias/uno-completo\n"
            "- referencias/dos-falta-a04\n"
            "aprobado: 2026-10-06\n"
            "---\n"
        ))
        self._salidas_ref("uno-completo", ["A01", "A02", "A03", "A04", "A05", "A06"])
        self._salidas_ref("dos-falta-a04", ["A01", "A02", "A03"])
        r = correr("--estado", "estado-uno", raiz=self.base)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("estado-uno (edicion) · 2 referencias", r.stdout)
        self.assertIn("- referencias/uno-completo: A01-A06 listas", r.stdout)
        self.assertIn("- referencias/dos-falta-a04: falta A04 (analisis/reference-visual.json)", r.stdout)
        self.assertIn("SIGUIENTE: A04 con referencias/dos-falta-a04", r.stdout)
        self.assertTrue(carpeta.exists())

    def test_06_junta_y_estilo_listo(self):
        # 6a: la junta esta desactualizada (le falta una referencia).
        escribir_estilo(self.base, "edicion", "estado-dos", (
            "---\n"
            "nombre: Estado Dos\n"
            "referencias:\n"
            "- referencias/ref-uno\n"
            "aprobado: 2026-10-06\n"
            "---\n"
        ))
        carpeta = self.base / "estilos" / "edicion" / "estado-dos"
        self._salidas_ref("ref-uno", ["A01", "A02", "A03", "A04", "A05", "A06"])
        (carpeta / "medidas.json").write_text(
            json.dumps({"referencias": []}), encoding="utf-8")
        tocar(carpeta, "EDITING_STYLE.md")
        tocar(carpeta, "style-system.json")
        r = correr("--estado", "estado-dos", raiz=self.base)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("medidas.json desactualizado (faltan: ref-uno)", r.stdout)
        self.assertIn("SIGUIENTE: junta", r.stdout)

        # 6b: todo al dia.
        escribir_estilo(self.base, "edicion", "estado-tres", (
            "---\n"
            "nombre: Estado Tres\n"
            "referencias:\n"
            "- referencias/ref-uno\n"
            "aprobado: 2026-10-06\n"
            "---\n"
        ))
        carpeta3 = self.base / "estilos" / "edicion" / "estado-tres"
        (carpeta3 / "medidas.json").write_text(
            json.dumps({"referencias": ["referencias/ref-uno"]}), encoding="utf-8")
        tocar(carpeta3, "EDITING_STYLE.md")
        tocar(carpeta3, "style-system.json")
        r3 = correr("--estado", "estado-tres", raiz=self.base)
        self.assertEqual(r3.returncode, 0, r3.stderr)
        self.assertIn("SIGUIENTE: nada, el estilo está listo", r3.stdout)


class TestEstadoGraficos(unittest.TestCase):
    def setUp(self):
        self.assertTrue(ESTILOS.exists(), f"falta la herramienta: {ESTILOS}")
        self.tmp = tempfile.TemporaryDirectory()
        self.base = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_07_graficos(self):
        # (a) la referencia no existe.
        escribir_estilo(self.base, "graficos", "g-falta-ref", (
            "---\n"
            "nombre: G Falta Ref\n"
            "referencias:\n"
            "- referencia/f1\n"
            "aprobado: 2026-10-09\n"
            "---\n"
        ))
        r = correr("--estado", "g-falta-ref", raiz=self.base)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("g-falta-ref (graficos) · 1 referencia", r.stdout)
        self.assertIn("SIGUIENTE: G01", r.stdout)

        # (b) guia.md sin nombrar la referencia.
        carpeta = escribir_estilo(self.base, "graficos", "g-guia-vieja", (
            "---\n"
            "nombre: G Guia Vieja\n"
            "referencias:\n"
            "- referencia/f1\n"
            "aprobado: 2026-10-09\n"
            "---\n"
        ))
        tocar(carpeta, "referencia", "f1", "foto.jpg")
        (carpeta / "guia.md").write_text("una guia que no nombra la fuente\n", encoding="utf-8")
        rb = correr("--estado", "g-guia-vieja", raiz=self.base)
        self.assertEqual(rb.returncode, 0, rb.stderr)
        self.assertIn("SIGUIENTE: G01 de nuevo", rb.stdout)

        # (c) falta muestra/.
        carpeta_c = escribir_estilo(self.base, "graficos", "g-sin-muestra", (
            "---\n"
            "nombre: G Sin Muestra\n"
            "referencias:\n"
            "- referencia/f1\n"
            "aprobado: 2026-10-09\n"
            "---\n"
        ))
        tocar(carpeta_c, "referencia", "f1", "foto.jpg")
        (carpeta_c / "guia.md").write_text("guia de referencia/f1\n", encoding="utf-8")
        rc = correr("--estado", "g-sin-muestra", raiz=self.base)
        self.assertEqual(rc.returncode, 0, rc.stderr)
        self.assertIn("SIGUIENTE: G02", rc.stdout)


class TestCodigosYRaiz(unittest.TestCase):
    def test_08_codigos(self):
        self.assertTrue(ESTILOS.exists(), f"falta la herramienta: {ESTILOS}")
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            writing = armar_lista(base)
            r = correr("--estado", "no-existe", raiz=writing)
            self.assertEqual(r.returncode, 2, r.stdout)
            # Sin carpeta estilos/.
            vacia = base / "vacia"
            vacia.mkdir()
            r2 = correr("--lista", raiz=vacia)
            self.assertEqual(r2.returncode, 2, r2.stdout)

    def test_09_raiz_con_espacio_tilde_y_enie(self):
        self.assertTrue(ESTILOS.exists(), f"falta la herramienta: {ESTILOS}")
        with tempfile.TemporaryDirectory(prefix="raiz con espacio ~ tilde ") as tmp:
            base = Path(tmp) / "carpeta ñ"
            base.mkdir()
            carpeta = escribir_estilo(base, "edicion", "listo-ñ", (
                "---\n"
                "nombre: Listo Ñandú Nº1\n"
                "referencia: referencias/ref-ñ\n"
                "aprobado: 2026-10-05 (Pablo)\n"
                "---\n"
            ))
            tocar(carpeta, "style-system.json")
            r = correr("--lista", raiz=base)
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertIn("Listo Ñandú Nº1 (listo-ñ) · 1 referencia · aprobado 2026-10-05", r.stdout)


if __name__ == "__main__":
    unittest.main()
