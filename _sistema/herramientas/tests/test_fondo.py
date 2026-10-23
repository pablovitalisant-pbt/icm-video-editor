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


def correr(*args, cwd=None, env=None):
    return subprocess.run(
        [PWSH, "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(FONDO), *args],
        capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=cwd, env=env)


def lineas(path):
    return path.read_text(encoding="utf-8-sig", errors="replace").splitlines()


# Clases de ventana de consola: la de Windows Terminal, la del conhost viejo y la del
# pseudoconsola. Si el lanzamiento abre una terminal, aparece una de estas (S-068).
CLASES_DE_CONSOLA = {
    "CASCADIA_HOSTING_WINDOW_CLASS",
    "ConsoleWindowClass",
    "PseudoConsoleWindow",
}


def ventanas_visibles():
    """Identificadores de las ventanas visibles de consola que hay ahora."""
    import ctypes
    from ctypes import wintypes

    user32 = ctypes.WinDLL("user32", use_last_error=True)
    user32.IsWindowVisible.argtypes = [wintypes.HWND]
    user32.GetClassNameW.argtypes = [wintypes.HWND, wintypes.LPWSTR, ctypes.c_int]
    proc = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
    vistas = set()

    def visita(hwnd, _):
        if user32.IsWindowVisible(hwnd):
            buf = ctypes.create_unicode_buffer(256)
            user32.GetClassNameW(hwnd, buf, 256)
            if buf.value in CLASES_DE_CONSOLA:
                vistas.add(int(hwnd))
        return True

    user32.EnumWindows(proc(visita), 0)
    return vistas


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

    def test_9_lanzar_sin_ventana(self):
        """Lanzar no abre ninguna ventana de consola visible nueva (S-068)."""
        log = self.dir / "t9.log"
        if log.exists():
            log.unlink()
        antes = ventanas_visibles()
        r = correr("-Log", str(log), "-Comando", "Start-Sleep 3")
        self.assertEqual(r.returncode, 0, r.stderr)
        nuevas = set()
        t0 = time.monotonic()
        while time.monotonic() - t0 < 2.0:
            nuevas |= ventanas_visibles() - antes
            time.sleep(0.05)
        r2 = correr("-Log", str(log), "-Esperar", "30")
        self.assertEqual(r2.returncode, 0, r2.stdout + r2.stderr)
        self.assertRegex(lineas(log)[-1].strip(), r"^FIN 0 \d+ s$")
        self.assertEqual(nuevas, set(), f"ventanas de consola nuevas: {nuevas}")

    def test_10_programa_de_consola_adentro_sin_ventana(self):
        """Un comando que llama a ffmpeg tampoco abre ventana y su salida va al log (S-068)."""
        s = self.script("anidado.py",
                        "import subprocess\n"
                        "r = subprocess.run(['ffmpeg', '-version'], capture_output=True, text=True)\n"
                        "print(r.stdout.splitlines()[0])\n")
        log = self.dir / "t10.log"
        if log.exists():
            log.unlink()
        antes = ventanas_visibles()
        r = correr("-Log", str(log), "-Comando", self.comando(s))
        self.assertEqual(r.returncode, 0, r.stderr)
        nuevas = set()
        t0 = time.monotonic()
        while time.monotonic() - t0 < 2.0:
            nuevas |= ventanas_visibles() - antes
            time.sleep(0.05)
        r2 = correr("-Log", str(log), "-Esperar", "60")
        self.assertEqual(r2.returncode, 0, r2.stdout + r2.stderr)
        ls = lineas(log)
        self.assertTrue(any("ffmpeg version" in x for x in ls), ls)
        self.assertEqual(nuevas, set(), f"ventanas de consola nuevas: {nuevas}")

    def test_11_sesion_comando_corto(self):
        """-Sesion (S-160): EN MARCHA y el log con INICIO, hola y FIN 0.

        Y corre en la sesion de quien lo lanza, no por WMI: hereda su entorno (un proceso
        creado por Win32_Process.Create no lo hereda)."""
        log = self.dir / "t11.log"
        if log.exists():
            log.unlink()
        env = dict(os.environ, S160_MARCA="desde la sesion")
        r = correr("-Log", str(log), "-Sesion", "-Comando",
                   f'& "{PY}" -c "print(\'hola\')"; "marca=$env:S160_MARCA"', env=env)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertRegex(r.stdout, r"EN MARCHA pid \d+ log .+")
        r2 = correr("-Log", str(log), "-Esperar", "60")
        self.assertEqual(r2.returncode, 0, r2.stdout + r2.stderr)
        ls = lineas(log)
        self.assertTrue(ls[0].startswith("INICIO "), ls)
        self.assertIn("hola", ls)
        self.assertIn("marca=desde la sesion", ls)
        self.assertRegex(ls[-1].strip(), r"^FIN 0 \d+ s$")

    def test_12_sesion_sobrevive_a_la_consola(self):
        """-Sesion lanzado desde un pwsh que termina enseguida: el FIN llega igual."""
        s = self.script("duerme4.py", "import time\ntime.sleep(4)\nprint('listo')\n")
        log = self.dir / "t12.log"
        if log.exists():
            log.unlink()
        comando = self.comando(s) + '; "marca=$env:S160_MARCA"'
        lanzar = (f"& '{FONDO}' -Log '{log}' -Sesion -Comando "
                  + "'" + comando.replace("'", "''") + "'")
        env = dict(os.environ, S160_MARCA="consola que termino")
        r = subprocess.run([PWSH, "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", lanzar],
                           capture_output=True, text=True, encoding="utf-8", errors="replace",
                           env=env)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("EN MARCHA", r.stdout)
        r2 = correr("-Log", str(log), "-Esperar", "60")
        self.assertEqual(r2.returncode, 0, r2.stdout + r2.stderr)
        ls = lineas(log)
        self.assertIn("listo", ls)
        self.assertIn("marca=consola que termino", ls)
        self.assertRegex(ls[-1].strip(), r"^FIN 0 \d+ s$")

    def test_13_sesion_log_con_espacio_y_enie(self):
        """-Sesion con el log en una carpeta nueva con espacio y ñ; lanzar dos veces reescribe."""
        s = self.script("eco.py", "print('eco ñandú')\n")
        log = self.dir / "otra carpeta ñu" / "t13.log"
        for _ in range(2):
            r = correr("-Log", str(log), "-Sesion", "-Comando", self.comando(s))
            self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
            r2 = correr("-Log", str(log), "-Esperar", "60")
            self.assertEqual(r2.returncode, 0, r2.stdout + r2.stderr)
        ls = lineas(log)
        self.assertEqual(sum(x.startswith("INICIO ") for x in ls), 1, ls)
        self.assertEqual(ls.count("eco ñandú"), 1, ls)
        self.assertRegex(ls[-1].strip(), r"^FIN 0 \d+ s$")


if __name__ == "__main__":
    unittest.main()
