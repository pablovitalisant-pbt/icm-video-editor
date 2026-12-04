"""Tests de kit.py: el kit de motion graphics, en su version fija (S-165).

Cada test arma un kit de mentira en una carpeta temporal: `skill\\` es un repo git
de verdad (se crea con git), la herramienta motion-broll con su SKILL.md y
node_modules\\playwright, y un _sistema con kit.py copiado y su kit.json temporal
apuntando al commit de ese repo. Se corre siempre por consola.
"""

import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
HERRAMIENTA = RAIZ / "kit.py"
REL_HERRAMIENTA = Path("repos/motion-graphics-bart/skills/motion-broll")


def git(carpeta, *args):
    """Corre git en la carpeta y devuelve su salida (falla el test si git falla)."""
    hecho = subprocess.run(
        ["git", *args], cwd=str(carpeta), capture_output=True, text=True,
        encoding="utf-8", errors="replace")
    if hecho.returncode != 0:
        raise AssertionError(f"git {args} fallo: {hecho.stderr}")
    return hecho.stdout.strip()


def correr(script, *args, entorno=None):
    return subprocess.run(
        [sys.executable, str(script), *args], capture_output=True, text=True,
        encoding="utf-8", errors="replace", env=entorno)


def crear_repo(carpeta):
    """Deja carpeta como repo git con un commit; devuelve el sha."""
    carpeta.mkdir(parents=True, exist_ok=True)
    (carpeta / "README.md").write_text("x\n", encoding="utf-8")
    git(carpeta, "init", "-q")
    git(carpeta, "config", "user.email", "test@test")
    git(carpeta, "config", "user.name", "test")
    git(carpeta, "add", "-A")
    git(carpeta, "commit", "-q", "-m", "uno")
    return git(carpeta, "rev-parse", "HEAD")


class Caso(unittest.TestCase):

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="kit ñ "))
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.raiz, self.script = self.montar(self.tmp / "base")

    def montar(self, base, herramientas=None, con_playwright=True):
        """Arma un kit valido en base\\kit y devuelve (raiz_kit, kit.py copiado)."""
        raiz = base / "kit"
        sha = crear_repo(raiz / "skill")
        tool = raiz / REL_HERRAMIENTA
        tool.mkdir(parents=True)
        (tool / "SKILL.md").write_text(
            "# motion-broll\nInstala Playwright en `motion/node_modules`.\n"
            "Corre con NODE_PATH=./motion/node_modules.\n", encoding="utf-8")
        if con_playwright:
            (tool / "node_modules" / "playwright").mkdir(parents=True)
            (tool / "node_modules" / "playwright" / "package.json").write_text(
                "{}", encoding="utf-8")
        sistema = base / "app" / "_sistema"
        (sistema / "kit").mkdir(parents=True)
        (sistema / "herramientas").mkdir()
        shutil.copy2(HERRAMIENTA, sistema / "herramientas" / "kit.py")
        kit = {"repo": "https://example.invalid/motion-graphics",
               "commit": sha,
               "herramientas": herramientas if herramientas is not None else
               {"motion-broll": REL_HERRAMIENTA.as_posix()}}
        (sistema / "kit" / "kit.json").write_text(
            json.dumps(kit), encoding="utf-8")
        return raiz, sistema / "herramientas" / "kit.py"

    def test_1_verificar_ok_y_no_cambia_nada(self):
        hecho = correr(self.script, "--verificar", "--raiz", str(self.raiz))
        self.assertEqual(hecho.returncode, 0, hecho.stderr)
        self.assertTrue(hecho.stdout.startswith("OK kit "), hecho.stdout)
        antes = git(self.raiz / "skill", "rev-parse", "HEAD")
        otra = correr(self.script, "--verificar", "--raiz", str(self.raiz))
        self.assertEqual(otra.stdout, hecho.stdout, "no es idempotente")
        self.assertEqual(git(self.raiz / "skill", "rev-parse", "HEAD"), antes)

    def test_2_commit_extra(self):
        skill = self.raiz / "skill"
        (skill / "nuevo.txt").write_text("x\n", encoding="utf-8")
        git(skill, "add", "-A")
        git(skill, "commit", "-q", "-m", "dos")
        hecho = correr(self.script, "--verificar", "--raiz", str(self.raiz))
        self.assertEqual(hecho.returncode, 1, hecho.stdout)
        self.assertIn("VERSION", hecho.stdout)
        self.assertIn("instalador del ICM", hecho.stdout)

    def test_3_sin_herramienta(self):
        shutil.rmtree(self.raiz / REL_HERRAMIENTA)
        hecho = correr(self.script, "--verificar", "--raiz", str(self.raiz))
        self.assertEqual(hecho.returncode, 1)
        self.assertIn("FALTA motion-broll", hecho.stdout)

    def test_3b_sin_playwright(self):
        shutil.rmtree(self.raiz / REL_HERRAMIENTA / "node_modules")
        hecho = correr(self.script, "--verificar", "--raiz", str(self.raiz))
        self.assertEqual(hecho.returncode, 1)
        self.assertIn("FALTA Playwright de motion-broll", hecho.stdout)

    def test_4_raiz_inexistente(self):
        hecho = correr(self.script, "--verificar", "--raiz",
                       str(self.tmp / "no existe"))
        self.assertEqual(hecho.returncode, 1)
        self.assertIn("FALTA el kit en", hecho.stdout)
        self.assertIn("instalador del ICM", hecho.stdout)

    def test_5_orden_de_busqueda(self):
        otra = self.tmp / "otra"
        self.montar(otra)
        entorno = dict(os.environ)
        entorno["MG_ROOT"] = str(otra / "kit")
        hecho = correr(self.script, "--verificar", "--raiz", str(self.raiz),
                       entorno=entorno)
        self.assertEqual(hecho.returncode, 0, hecho.stdout)
        self.assertIn(str(self.raiz), hecho.stdout, "--raiz no gano a MG_ROOT")
        sin_raiz = correr(self.script, "--verificar", entorno=entorno)
        self.assertIn(str(otra / "kit"), sin_raiz.stdout,
                      "MG_ROOT del proceso no gano a la carpeta por defecto")

    def test_6_ruta_con_espacio_y_tilde(self):
        base = self.tmp / "Mis Documentos" / "motición graphics"
        raiz, script = self.montar(base)
        hecho = correr(script, "--verificar", "--raiz", str(raiz))
        self.assertEqual(hecho.returncode, 0, hecho.stdout + hecho.stderr)
        self.assertIn("OK kit ", hecho.stdout)
        self.assertIn(str(raiz), hecho.stdout)

    def test_7_ruta_y_json(self):
        tool = self.raiz / REL_HERRAMIENTA
        hecho = correr(self.script, "--ruta", "motion-broll", "--raiz",
                       str(self.raiz))
        self.assertEqual(hecho.returncode, 0, hecho.stderr)
        self.assertEqual(Path(hecho.stdout.strip()), tool)
        malo = correr(self.script, "--ruta", "no-existe", "--raiz", str(self.raiz))
        self.assertEqual(malo.returncode, 1)
        js = correr(self.script, "--json", "--raiz", str(self.raiz))
        self.assertEqual(js.returncode, 0, js.stderr)
        datos = json.loads(js.stdout)
        self.assertEqual(set(datos), {"ok", "raiz", "commit_fijo",
                                      "commit_instalado", "herramientas",
                                      "problemas"})
        self.assertTrue(datos["ok"])
        self.assertEqual(Path(datos["raiz"]), self.raiz)
        self.assertEqual(datos["commit_fijo"], datos["commit_instalado"])
        self.assertEqual(Path(datos["herramientas"]["motion-broll"]), tool)
        self.assertEqual(datos["problemas"], [])
        falla = json.loads(correr(self.script, "--json", "--raiz",
                                  str(self.tmp / "no existe")).stdout)
        self.assertFalse(falla["ok"])
        self.assertIsNone(falla["commit_instalado"])
        self.assertTrue(falla["problemas"])

    def test_9_perfil_ligero_no_exige_acestep(self):
        base = self.tmp / "ligero"
        herramientas = {"motion-broll": REL_HERRAMIENTA.as_posix(),
                        "acestep": "repos/ACE-Step-1.5/.claude/skills/acestep"}
        raiz, script = self.montar(base, herramientas=herramientas)
        perfil = base / "perfil ñ.json"
        perfil.write_text('{"perfil": "ligero", "musica_ia": false}',
                          encoding="utf-8")
        hecho = correr(script, "--verificar", "--raiz", str(raiz),
                       "--perfil", str(perfil))
        self.assertEqual(hecho.returncode, 0, hecho.stdout + hecho.stderr)
        self.assertIn("OK kit ", hecho.stdout)
        datos = json.loads(correr(script, "--json", "--raiz", str(raiz),
                                  "--perfil", str(perfil)).stdout)
        self.assertTrue(datos["ok"])
        self.assertEqual(set(datos), {"ok", "raiz", "commit_fijo",
                                      "commit_instalado", "herramientas",
                                      "problemas"})

        sin_perfil = correr(script, "--verificar", "--raiz", str(raiz))
        self.assertEqual(sin_perfil.returncode, 1)
        self.assertIn("FALTA acestep", sin_perfil.stdout)

        con_musica = base / "perfil true.json"
        con_musica.write_text('{"musica_ia": true}', encoding="utf-8")
        falla = correr(script, "--verificar", "--raiz", str(raiz),
                       "--perfil", str(con_musica))
        self.assertEqual(falla.returncode, 1)
        self.assertIn("FALTA acestep", falla.stdout)

    def test_10_notas_del_perfil_en_las_etapas(self):
        raiz = RAIZ.parents[1]
        for nombre in ("B01_ingesta-video", "B09_voz-y-mezcla"):
            texto = (raiz / "etapas" / nombre / "CONTEXT.md").read_text(
                encoding="utf-8")
            self.assertIn("perfil.json", texto, nombre)
            self.assertIn("musica_ia: false", texto, nombre)

        perfil = RAIZ.parent / "kit" / "perfil.json"
        if not perfil.is_file():
            self.skipTest(f"{perfil} lo crea el instalador (otra parte)")
        crudo = perfil.read_bytes()
        self.assertFalse(crudo.startswith(b"\xef\xbb\xbf"), "sin BOM")
        datos = json.loads(crudo.decode("utf-8"))
        self.assertIn("musica_ia", datos)
        self.assertIsInstance(datos["musica_ia"], bool)

    def test_8_sin_git(self):
        vacio = self.tmp / "sin git"
        vacio.mkdir()
        entorno = dict(os.environ)
        entorno["PATH"] = str(vacio)
        hecho = correr(self.script, "--verificar", "--raiz", str(self.raiz),
                       entorno=entorno)
        self.assertEqual(hecho.returncode, 1, hecho.stdout + hecho.stderr)
        self.assertIn("FALTA git", hecho.stdout)


if __name__ == "__main__":
    unittest.main()
