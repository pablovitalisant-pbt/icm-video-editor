"""Tests del instalador (S-167). Corren con el Python del entorno: `python -m unittest discover _sistema/instalar/tests`.

Sin material de nadie: modelos falsos servidos por un http.server local, carpetas temporales con
espacios, tildes y ñ. La corrida completa e idempotente se prueba a mano (instala de verdad).
"""

import hashlib
import http.server
import json
import shutil
import subprocess
import tempfile
import threading
import unittest
from pathlib import Path

INSTALAR = Path(__file__).resolve().parents[1]
RAIZ = INSTALAR.parents[1]
PS1 = INSTALAR / "instalar.ps1"
PWSH = shutil.which("pwsh") or "powershell"


def correr(*args, raiz=None, entorno=None, extra=None):
    cmd = [PWSH, "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(PS1), *args]
    if raiz:
        cmd += ["-Raiz", str(raiz)]
    import os
    env = {**os.environ, **(entorno or {})}
    p = subprocess.run(cmd, capture_output=True, env=env, stdin=subprocess.DEVNULL, timeout=600)
    return p.returncode, p.stdout.decode("utf-8", "replace") + p.stderr.decode("utf-8", "replace")


class Servidor:
    """Sirve `contenido` en cualquier ruta y cuenta los pedidos."""

    def __init__(self, contenido):
        self.pedidos = 0
        srv = self

        class H(http.server.BaseHTTPRequestHandler):
            def do_GET(self):
                srv.pedidos += 1
                self.send_response(200)
                self.send_header("Content-Length", str(len(contenido)))
                self.end_headers()
                self.wfile.write(contenido)

            def log_message(self, *a):
                pass

        self.httpd = http.server.HTTPServer(("127.0.0.1", 0), H)
        self.url = f"http://127.0.0.1:{self.httpd.server_port}/m.bin"
        threading.Thread(target=self.httpd.serve_forever, daemon=True).start()

    def cerrar(self):
        self.httpd.shutdown()


class Verificar(unittest.TestCase):
    def test_verificar_no_instala_y_termina_con_veredicto(self):
        codigo, salida = correr("-Verificar")
        self.assertIn("ICM LISTO" if codigo == 0 else "ICM INCOMPLETO", salida)
        self.assertEqual(codigo, 0 if "ICM LISTO" in salida else 1)
        self.assertNotIn("descargando", salida.lower())
        self.assertNotIn("instalando", salida.lower())


class Winget(unittest.TestCase):
    SIN_PATH = {"PATH": r"C:\Windows\System32;C:\Windows\System32\WindowsPowerShell1.0"}

    def test_lo_busca_en_windowsapps_si_no_esta_en_el_path(self):
        with tempfile.TemporaryDirectory() as t:
            apps = Path(t) / "Microsoft" / "WindowsApps"
            apps.mkdir(parents=True)
            (apps / "winget.exe").write_bytes(b"")
            codigo, salida = correr("-BuscarWinget", entorno={**self.SIN_PATH, "LOCALAPPDATA": t})
            self.assertEqual(codigo, 0)
            self.assertIn(str(apps / "winget.exe"), salida)

    def test_si_no_esta_en_ningun_lado_no_devuelve_nada(self):
        with tempfile.TemporaryDirectory() as t:
            codigo, salida = correr("-BuscarWinget", entorno={**self.SIN_PATH, "LOCALAPPDATA": t})
            self.assertEqual((codigo, salida.strip()), (0, ""))


class Modelos(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="icm Ñandú "))
        (self.tmp / "modelos").mkdir()
        self.bueno = b"modelo-bueno" * 100

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def _json(self, url, contenido):
        f = self.tmp / "modelos.json"
        f.write_text(json.dumps([{"nombre": "falso.bin", "url": url, "bytes": len(contenido),
                                  "sha256": hashlib.sha256(contenido).hexdigest().upper()}]), encoding="utf-8")
        return f

    def _correr(self, f):
        return correr("-Solo", "modelos", "-ArchivoModelos", str(f), "-CarpetaModelos", str(self.tmp / "modelos"),
                      "-Log", str(self.tmp / "t.log"))

    def test_huella_mala_se_borra_y_se_baja_de_nuevo(self):
        srv = Servidor(self.bueno)
        try:
            destino = self.tmp / "modelos" / "falso.bin"
            destino.write_bytes(b"corrupto")
            codigo, salida = self._correr(self._json(srv.url, self.bueno))
            self.assertEqual(srv.pedidos, 1, salida)
            self.assertEqual(destino.read_bytes(), self.bueno)
            self.assertEqual(codigo, 0, salida)
            # segunda vez: no baja nada
            _, salida2 = self._correr(self._json(srv.url, self.bueno))
            self.assertEqual(srv.pedidos, 1)
            self.assertIn("ya estaba", salida2)
        finally:
            srv.cerrar()

    def test_descarga_con_otra_huella_queda_en_X_y_no_deja_el_archivo(self):
        srv = Servidor(b"otra cosa")
        try:
            codigo, salida = self._correr(self._json(srv.url, self.bueno))
            self.assertIn("[X]", salida)
            self.assertNotEqual(codigo, 0)
            self.assertFalse((self.tmp / "modelos" / "falso.bin").exists())
        finally:
            srv.cerrar()


class Claves(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="icm Ñandú "))
        (self.tmp / "_sistema" / "instalar").mkdir(parents=True)

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_escribe_la_clave_y_no_la_muestra_ni_la_loguea(self):
        codigo, salida = correr("-Solo", "claves", raiz=self.tmp, entorno={"ICM_CLAVE_KIE_API": "sk-secreta-123"})
        self.assertIn("KIE_API=sk-secreta-123", (self.tmp / ".env").read_text(encoding="utf-8"))
        self.assertNotIn("sk-secreta-123", salida)
        for log in (self.tmp / "_sistema" / "instalar").glob("instalar-*.log"):
            self.assertNotIn("sk-secreta-123", log.read_text(encoding="utf-8"))
        self.assertIn("[!]", salida)  # ATISTCH_API vacia: opcional

    def test_no_pisa_claves_que_ya_estan(self):
        (self.tmp / ".env").write_text("KIE_API=vieja\nATISTCH_API=otra\n", encoding="utf-8")
        correr("-Solo", "claves", raiz=self.tmp, entorno={"ICM_CLAVE_KIE_API": "nueva"})
        self.assertEqual((self.tmp / ".env").read_text(encoding="utf-8"), "KIE_API=vieja\nATISTCH_API=otra\n")

    def test_sin_clave_kie_avisa_sin_b_roll_ia(self):
        _, salida = correr("-Solo", "claves", raiz=self.tmp)
        self.assertIn("sin b-roll IA", salida)


class Cmd(unittest.TestCase):
    def test_cmd_desde_ruta_con_espacio_y_tilde_encuentra_su_carpeta(self):
        tmp = Path(tempfile.mkdtemp(prefix="Mis Documentos Edición Ñandú "))
        try:
            (tmp / "_sistema" / "instalar").mkdir(parents=True)
            shutil.copy(RAIZ / "INSTALAR.cmd", tmp)
            for n in ("instalar.ps1", "modelos.json"):
                shutil.copy(INSTALAR / n, tmp / "_sistema" / "instalar")
            p = subprocess.run(["cmd", "/c", str(tmp / "INSTALAR.cmd"), "-Verificar"], capture_output=True,
                               stdin=subprocess.DEVNULL, timeout=300)
            salida = p.stdout.decode("utf-8", "replace")
            self.assertIn(tmp.name, salida)
            self.assertIn("ICM INCOMPLETO", salida)  # la copia no trae el entorno
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def test_cmd_es_ascii(self):
        (RAIZ / "INSTALAR.cmd").read_bytes().decode("ascii")


class Gitignore(unittest.TestCase):
    def test_originales_de_efectos_entran_a_git(self):
        for n in ("a.mp3", "b.wav"):
            r = subprocess.run(["git", "check-ignore", "-q", f"sonidos/efectos/originales/{n}"], cwd=RAIZ)
            self.assertEqual(r.returncode, 1, n)


if __name__ == "__main__":
    unittest.main()
