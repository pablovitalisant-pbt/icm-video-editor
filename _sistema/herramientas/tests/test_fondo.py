"""Tests de fondo.ps1 (S-045): lanzar un comando largo desprendido de la consola y esperarlo.

Llaman a pwsh con subprocess (lista de argumentos). Los comandos de prueba son scripts de
Python escritos en una carpeta temporal cuyo nombre lleva espacio y tilde.
"""

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
FONDO = RAIZ / "fondo.ps1"
PWSH = shutil.which("pwsh") or r"C:\Program Files\PowerShell\7\pwsh.exe"
PY = sys.executable


def correr(*args, cwd=None):
    return subprocess.run(
        [PWSH, "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(FONDO), *args],
        capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=cwd)


def lineas(path):
    return path.read_text(encoding="utf-8-sig", errors="replace").splitlines()


class TestFondo(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.dir = Path(tempfile.mkdtemp(prefix="prueba fondo ñandú "))

    def script(self, nombre, codigo):
        p = self.dir / nombre
        p.write_text(codigo, encoding="utf-8")
        return p

    def comando(self, script, *args):
        """El programa va entre comillas: el bloque empieza con & (regla de PowerShell)."""
        return " ".join([f'& "{PY}" "{script}"'] + [f'"{a}"' for a in args])

    def test_1_codigo_de_salida(self):
        """El comando imprime hola y sale con 3: lanzar 0, esperar 1, FIN 3 en el log."""
        s = self.script("hola.py", "import sys\nprint('hola')\nsys.exit(3)\n")
        log = self.dir / "t1.log"
        if log.exists():
            log.unlink()
        r = correr("-Log", str(log), "-Comando", self.comando(s))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertRegex(r.stdout, r"EN MARCHA pid \d+ log .+")
        r2 = correr("-Log", str(log), "-Esperar", "60")
        self.assertEqual(r2.returncode, 1, r2.stdout + r2.stderr)
        ls = lineas(log)
        self.assertIn("hola", ls)
        self.assertRegex(ls[-1].strip(), r"^FIN 3 \d+ s$")

    def test_2_argumentos_intactos(self):
        """Los argumentos con espacio, tilde, ñ, %, * y corchetes llegan enteros."""
        salida = self.dir / "args.json"
        s = self.script("args.py",
                        "import json, sys\n"
                        f"open(r'{salida}', 'w', encoding='utf-8').write("
                        "json.dumps(sys.argv[1:], ensure_ascii=False))\n")
        log = self.dir / "t2.log"
        if log.exists():
            log.unlink()
        esperados = ["con espacio", "Método ñ", "x%(ext)s", "bv*[height<=1080]"]
        r = correr("-Log", str(log), "-Comando", self.comando(s, *esperados))
        self.assertEqual(r.returncode, 0, r.stderr)
        r2 = correr("-Log", str(log), "-Esperar", "60")
        self.assertEqual(r2.returncode, 0, r2.stdout + r2.stderr)
        self.assertEqual(json.loads(salida.read_text(encoding="utf-8")), esperados)

    def test_3_desprendido(self):
        """Un comando de 8 s: lanzar vuelve enseguida; con 1 s SIGUE; con 30 s termina."""
        s = self.script("duerme.py", "import time\ntime.sleep(8)\n")
        log = self.dir / "t3.log"
        if log.exists():
            log.unlink()
        t0 = time.monotonic()
        r = correr("-Log", str(log), "-Comando", self.comando(s))
        self.assertLess(time.monotonic() - t0, 5, "lanzar tiene que volver enseguida")
        self.assertEqual(r.returncode, 0, r.stderr)
        r2 = correr("-Log", str(log), "-Esperar", "1")
        self.assertEqual(r2.returncode, 2, r2.stdout + r2.stderr)
        self.assertIn("SIGUE", r2.stdout)
        r3 = correr("-Log", str(log), "-Esperar", "30")
        self.assertEqual(r3.returncode, 0, r3.stdout + r3.stderr)

    def test_4_log_viejo_no_se_confunde(self):
        """Un FIN viejo en el log no se lee como nuevo: lanzar reescribe el log."""
        s = self.script("duerme6.py", "import time\ntime.sleep(6)\n")
        log = self.dir / "t4.log"
        log.write_text("FIN 0 1 s\n", encoding="utf-8")
        r = correr("-Log", str(log), "-Comando", self.comando(s))
        self.assertEqual(r.returncode, 0, r.stderr)
        r2 = correr("-Log", str(log), "-Esperar", "1")
        self.assertEqual(r2.returncode, 2, r2.stdout + r2.stderr)

    def test_5_log_relativo_en_carpeta_que_no_existe(self):
        """El log relativo se crea con su carpeta y el comando corre en la carpeta actual."""
        s = self.script("cwd.py", "import os\nprint(os.getcwd())\n")
        rel = Path("carpeta nueva ñandú") / "x.log"
        base = self.dir
        r = correr("-Log", str(rel), "-Comando", self.comando(s), cwd=str(base))
        self.assertEqual(r.returncode, 0, r.stderr)
        r2 = correr("-Log", str(rel), "-Esperar", "60", cwd=str(base))
        self.assertEqual(r2.returncode, 0, r2.stdout + r2.stderr)
        self.assertTrue((base / "carpeta nueva ñandú").is_dir())
        ok = False
        for linea in lineas(base / rel):
            linea = linea.strip()
            try:
                if linea and os.path.samefile(linea, base):
                    ok = True
            except OSError:
                pass
        self.assertTrue(ok, lineas(base / rel))

    def test_6_esperar_sin_log(self):
        """-Esperar sobre un log que no existe: código 3 y NO HAY LOG."""
        log = self.dir / "nunca-creado.log"
        if log.exists():
            log.unlink()
        r = correr("-Log", str(log), "-Esperar", "3")
        self.assertEqual(r.returncode, 3, r.stdout + r.stderr)
        self.assertIn("NO HAY LOG", r.stdout)

    def test_7_uso(self):
        """Sin -Comando ni -Esperar, o con los dos: código 2 y no crea el log."""
        log = self.dir / "no-crear.log"
        if log.exists():
            log.unlink()
        r = correr("-Log", str(log))
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertFalse(log.exists())
        r2 = correr("-Log", str(log), "-Comando", "Write-Output x", "-Esperar", "5")
        self.assertEqual(r2.returncode, 2, r2.stdout + r2.stderr)
        self.assertFalse(log.exists())

    def test_8_stderr_en_el_log(self):
        """Un comando que escribe a stdout y a stderr: las DOS lineas quedan en el log."""
        s = self.script("dos_salidas.py",
                        "import sys\n"
                        "print('salida ñandú')\n"
                        "sys.stderr.write('error estándar\\n')\n"
                        "sys.exit(4)\n")
        log = self.dir / "t8.log"
        if log.exists():
            log.unlink()
        r = correr("-Log", str(log), "-Comando", self.comando(s))
        self.assertEqual(r.returncode, 0, r.stderr)
        r2 = correr("-Log", str(log), "-Esperar", "60")
        self.assertEqual(r2.returncode, 1, r2.stdout + r2.stderr)
        ls = lineas(log)
        self.assertIn("salida ñandú", ls)
        self.assertIn("error estándar", ls)
        self.assertRegex(ls[-1].strip(), r"^FIN 4 \d+ s$")


if __name__ == "__main__":
    unittest.main()
