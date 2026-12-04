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
    cmd = [PWSH, "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(PS1), "-SinPolitica", *args]   # ningun test toca la politica de este PC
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
    def test_originales_de_efectos_no_van_a_git(self):
        r = subprocess.run(["git", "ls-files", "sonidos/efectos/originales"], cwd=RAIZ,
                           capture_output=True, text=True)
        self.assertEqual(r.stdout.strip(), "")


if __name__ == "__main__":
    unittest.main()


def git(carpeta, *args):
    p = subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", "-C", str(carpeta), *args],
                       capture_output=True, text=True, encoding="utf-8")
    assert p.returncode == 0, p.stderr
    return p.stdout.strip()


class Kit(unittest.TestCase):
    """El paso "kit" con un repo git temporal como repo del kit y un instalador falso. No toca el registro."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="icm Ñandú "))
        self.repo = self.tmp / "repo del kit"
        self.repo.mkdir()
        git(self.repo, "init", "-q")
        (self.repo / "install.ps1").write_text(
            'param([string]$Root, [string[]]$Only, [switch]$SkipHeavy)\n'
            'Add-Content -Path (Join-Path $Root "llamadas.txt") -Value "Only=$Only" -Encoding UTF8\n'
            'Write-Host "[OK] self falso"\n', encoding="utf-8")
        (self.repo / "v.txt").write_text("1", encoding="utf-8")
        git(self.repo, "add", "-A")
        git(self.repo, "commit", "-qm", "uno")
        self.c1 = git(self.repo, "rev-parse", "HEAD")
        (self.repo / "v.txt").write_text("2", encoding="utf-8")
        git(self.repo, "commit", "-qam", "dos")
        self.c2 = git(self.repo, "rev-parse", "HEAD")
        self.raiz_kit = self.tmp / "Mis Documentos Edición" / "motion-graphics"
        self.skill = self.raiz_kit / "skill"
        # Kit-Verifica corre kit.py con el Python del entorno: se pone una copia real en el ICM temporal
        herramientas = self.tmp / "_sistema" / "herramientas"
        (herramientas / ".venv" / "Scripts").mkdir(parents=True)
        shutil.copy(RAIZ / "_sistema" / "herramientas" / ".venv" / "Scripts" / "python.exe",
                    herramientas / ".venv" / "Scripts" / "python.exe")
        shutil.copy(RAIZ / "_sistema" / "herramientas" / "kit.py", herramientas / "kit.py")
        (self.tmp / "_sistema" / "kit").mkdir()

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def _correr(self, commit, *extra, repo=None):
        kj = self.tmp / "kit.json"
        kj.write_text(json.dumps({"repo": str(repo or self.repo), "commit": commit, "herramientas": {}}),
                      encoding="utf-8")
        (self.tmp / "_sistema" / "kit" / "kit.json").write_text(
            json.dumps({"repo": str(self.repo), "commit": commit, "herramientas": {}}), encoding="utf-8")
        return correr("-Solo", "kit", "-KitJson", str(kj), "-KitRaiz", str(self.raiz_kit),
                      "-Log", str(self.tmp / "t.log"), *extra, raiz=self.tmp)

    def _bundle(self):
        b = self.tmp / "_kit" / "motion-graphics-pbt.bundle"
        b.parent.mkdir(parents=True, exist_ok=True)
        git(self.repo, "bundle", "create", str(b), "--all")
        return b

    def llamadas(self):
        f = self.raiz_kit / "llamadas.txt"
        return f.read_text(encoding="utf-8").splitlines() if f.exists() else []

    def test_clona_deja_el_commit_fijo_y_corre_el_instalador_del_kit(self):
        _, salida = self._correr(self.c1)
        self.assertEqual(git(self.skill, "rev-parse", "HEAD"), self.c1, salida)
        self.assertEqual(self.llamadas(), ["Only=self,bart-motion-graphics,earshot,ace-step"], salida)

    def test_segunda_corrida_no_clona_ni_hace_checkout(self):
        self._correr(self.c1)
        marca = self.skill / ".git" / "HEAD"
        antes = marca.stat().st_mtime_ns
        _, salida = self._correr(self.c1)
        self.assertEqual(marca.stat().st_mtime_ns, antes, salida)
        self.assertNotIn("clonando", salida)
        self.assertNotIn("checkout", salida.lower())

    def test_otro_commit_con_arbol_limpio_hace_checkout(self):
        self._correr(self.c2)
        self.assertEqual(git(self.skill, "rev-parse", "HEAD"), self.c2)
        self._correr(self.c1)
        self.assertEqual(git(self.skill, "rev-parse", "HEAD"), self.c1)

    def test_con_cambios_sin_guardar_no_toca_nada(self):
        self._correr(self.c2)
        (self.skill / "v.txt").write_text("mio", encoding="utf-8")
        codigo, salida = self._correr(self.c1)
        self.assertIn("[X] kit: cambios sin guardar en", salida)
        self.assertNotEqual(codigo, 0)
        self.assertEqual(git(self.skill, "rev-parse", "HEAD"), self.c2)
        self.assertEqual((self.skill / "v.txt").read_text(encoding="utf-8"), "mio")

    def test_sin_musica_ia_el_only_no_lleva_ace_step(self):
        self._correr(self.c1, "-SinMusicaIA")
        self.assertEqual(self.llamadas(), ["Only=self,bart-motion-graphics,earshot"])

    def test_repo_que_no_se_puede_clonar_da_X(self):
        kj = self.tmp / "kit.json"
        kj.write_text(json.dumps({"repo": str(self.tmp / "no existe"), "commit": self.c1}), encoding="utf-8")
        codigo, salida = correr("-Solo", "kit", "-KitJson", str(kj), "-KitRaiz", str(self.raiz_kit),
                                "-Log", str(self.tmp / "t.log"), raiz=self.tmp)
        self.assertIn("[X] kit: no se pudo clonar", salida)
        self.assertNotEqual(codigo, 0)

    def test_con_bundle_clona_del_paquete_y_no_de_la_url(self):
        self._bundle()
        url_mala = self.tmp / "url que no existe"
        codigo, salida = self._correr(self.c1, repo=url_mala)
        self.assertEqual(codigo, 0, salida)
        self.assertEqual(git(self.skill, "rev-parse", "HEAD"), self.c1, salida)
        self.assertIn("[OK] kit %s (desde el paquete)" % self.c1[:8], salida)
        self.assertNotIn("url que no existe", salida)
        # idempotente: la segunda vez no vuelve a clonar
        _, salida2 = self._correr(self.c1, repo=url_mala)
        self.assertNotIn("clonando", salida2, salida2)

    def test_kit_ya_clonado_trae_el_commit_del_bundle(self):
        self._correr(self.c2)
        (self.repo / "v.txt").write_text("3", encoding="utf-8")
        git(self.repo, "commit", "-qam", "tres")
        c3 = git(self.repo, "rev-parse", "HEAD")
        self._bundle()
        self.repo.rename(self.tmp / "repo que ya no esta")  # si va al remoto, falla
        codigo, salida = self._correr(c3)
        self.assertEqual(codigo, 0, salida)
        self.assertEqual(git(self.skill, "rev-parse", "HEAD"), c3, salida)
        self.assertIn("(desde el paquete)", salida)

    def test_verificar_en_este_pc_da_ok_kit(self):
        codigo, salida = correr("-Verificar", "-Solo", "kit")
        self.assertRegex(salida, r"\[OK\] kit [0-9a-f]{8}")
        self.assertEqual(codigo, 0, salida)


class Perfil(unittest.TestCase):
    """S-174a: perfil ligero (OneDrive, ruta larga, preflight, politica, plan del kit)."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="icm perfil Ñ "))
        self.dest = self.tmp / "destino ICM"
        self.log = self.tmp / "t.log"

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def _icm(self, base):
        ins = base / "_sistema" / "instalar"
        ins.mkdir(parents=True)
        for n in ("instalar.ps1", "kit.ps1", "modelos.json"):
            shutil.copy(INSTALAR / n, ins / n)
        for d in (".venv", "node_modules", ".git"):
            (base / d).mkdir()
            (base / d / "x.txt").write_text("x", encoding="utf-8")
        (base / "hola.txt").write_text("hola", encoding="utf-8")
        return base

    def _perfil(self, **campos):
        f = self.tmp / "perfil.json"
        f.write_text(json.dumps(campos), encoding="utf-8")
        return f

    def _traslado(self, raiz, *extra):
        return correr("-Solo", "claves", "-Destino", str(self.dest), "-Log", str(self.log), *extra, raiz=raiz)

    def _comprueba_traslado(self, salida):
        self.assertIn("hola.txt", [p.name for p in self.dest.iterdir()])
        for d in (".venv", "node_modules", ".git"):
            self.assertFalse((self.dest / d).exists(), d)
        self.assertIn(f"El ICM quedo en {self.dest}", salida)

    def test_onedrive_con_verificar_avisa_y_no_copia(self):
        od = self.tmp / "One Drive Ñ"
        raiz = self._icm(od / "ICM")
        codigo, salida = correr("-Verificar", "-Solo", "claves", "-CarpetaOneDrive", str(od), "-Destino", str(self.dest), "-Log", str(self.log), raiz=raiz)
        self.assertIn("[X] la carpeta esta en OneDrive o es muy larga", salida)
        self.assertEqual(codigo, 1, salida)
        self.assertFalse(self.dest.exists())

    def test_onedrive_copia_y_es_idempotente(self):
        od = self.tmp / "One Drive Ñ"
        raiz = self._icm(od / "ICM")
        for _ in range(2):
            codigo, salida = self._traslado(raiz, "-CarpetaOneDrive", str(od))
            self.assertEqual(codigo, 0, salida)
            self._comprueba_traslado(salida)

    def test_ruta_larga_copia(self):
        raiz = self._icm(self.tmp / ("carpeta muy larga " * 3).strip() / "ICM")
        self.assertGreater(len(str(raiz)), 50)
        codigo, salida = self._traslado(raiz, "-CarpetaOneDrive", "Z:/nada")
        self.assertEqual(codigo, 0, salida)
        self._comprueba_traslado(salida)

    def test_preflight_espacio_insuficiente(self):
        codigo, salida = correr("-Verificar", "-Solo", "claves", "-LibreMinGB", "99999999", "-Log", str(self.log))
        self.assertEqual(codigo, 1, salida)
        self.assertIn("Espacio libre insuficiente", salida)

    def test_preflight_informa_ram_sin_fallar(self):
        codigo, salida = correr("-Verificar", "-Solo", "claves", "-Log", str(self.log))
        self.assertIn("RAM total", salida)
        self.assertNotIn("insuficiente", salida)

    def test_plan_del_kit_segun_perfil(self):
        _, sin = correr("-PlanKit", "-Perfil", str(self._perfil(perfil="ligero", musica_ia=False)))
        _, con = correr("-PlanKit", "-Perfil", str(self.tmp / "no existe.json"))
        self.assertNotIn("ace-step", sin)
        self.assertIn("ace-step", con)

    def test_politica_de_ejecucion(self):
        def accion(**d):
            base = {"MachinePolicy": "Undefined", "UserPolicy": "Undefined", "Process": "Undefined",
                    "CurrentUser": "Undefined", "LocalMachine": "Undefined", **d}
            return correr("-PoliticaLista", ",".join(f"{k}={v}" for k, v in base.items()))[1].strip()
        for p in ("Restricted", "AllSigned"):
            self.assertEqual(accion(LocalMachine=p), "cambiar", p)
        self.assertEqual(accion(), "cambiar")
        for p in ("RemoteSigned", "Bypass", "Unrestricted"):
            self.assertEqual(accion(CurrentUser=p), "nada", p)
        self.assertEqual(accion(MachinePolicy="Restricted"), "avisar")

    def test_perfil_json_valido_sin_bom(self):
        crudo = (RAIZ / "_sistema" / "kit" / "perfil.json").read_bytes()
        self.assertFalse(crudo.startswith(b"\xef\xbb\xbf"))
        self.assertEqual(json.loads(crudo.decode("utf-8")), {"perfil": "ligero", "musica_ia": False, "claude_code": True})
