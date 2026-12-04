"""Tests de musica_ia.py (S-172): musica de fondo con ACE-Step local, sin GPU.

Ninguno usa ACE-Step de verdad. Un servidor HTTP falso en 127.0.0.1:8001 imita
/health, /release_task, /query_result y /v1/audio, y entrega un WAV sintetico
con silencio al final. Para el arranque, un `uv` falso en el PATH lanza ese
mismo servidor. Todo corre en carpetas temporales con espacio y enie.
"""

import json
import os
import socket
import subprocess
import sys
import tempfile
import time
import unittest
import urllib.request
from pathlib import Path

import numpy as np
import soundfile as sf

RAIZ = Path(__file__).resolve().parents[1]      # _sistema/herramientas
SCRIPT = RAIZ / "musica_ia.py"
PUERTO = 8001
SR = 48000
URL = f"http://127.0.0.1:{PUERTO}"

try:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
except Exception:
    pass

SERVIDOR_FALSO = r'''
import io
import json
import os
import tempfile
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import numpy as np
import soundfile as sf

PUERTO = int(os.environ.get("FALSO_PUERTO", "8001"))
PISTA = float(os.environ.get("FALSO_PISTA", "11"))
SILENCIO = float(os.environ.get("FALSO_SILENCIO", "6"))
MODO = os.environ.get("FALSO_MODO", "ok")
SR = 48000


def hacer_wav():
    n = int(PISTA * SR)
    t = np.arange(n) / SR
    audio = 0.2 * np.sin(2 * np.pi * 440 * t)
    corte = max(0, min(n, int(round((PISTA - SILENCIO) * SR))))
    audio[corte:] = 0.0
    datos = np.stack([audio, audio], axis=1)
    buf = io.BytesIO()
    sf.write(buf, datos, SR, format="WAV", subtype="PCM_16")
    return buf.getvalue()


WAV = hacer_wav()
CARPETA = tempfile.mkdtemp(prefix="pista falsa ")
RUTA_WAV = os.path.join(CARPETA, "pista.wav")
with open(RUTA_WAV, "wb") as salida:
    salida.write(WAV)
FILE = "/v1/audio?path=" + urllib.parse.quote(RUTA_WAV, safe="")


class H(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def _json(self, datos):
        cuerpo = json.dumps(
            {"data": datos, "code": 200, "error": None, "timestamp": 0}
        ).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(cuerpo)))
        self.end_headers()
        self.wfile.write(cuerpo)

    def do_GET(self):
        if self.path.startswith("/health"):
            self._json("ok")
        elif self.path.startswith("/v1/audio"):
            self.send_response(200)
            self.send_header("Content-Type", "audio/wav")
            self.send_header("Content-Length", str(len(WAV)))
            self.end_headers()
            self.wfile.write(WAV)
        else:
            self.send_error(404)

    def do_POST(self):
        largo = int(self.headers.get("Content-Length", 0))
        self.rfile.read(largo)
        if self.path.startswith("/release_task"):
            self._json({"task_id": "t1"})
        elif self.path.startswith("/query_result"):
            if MODO == "nunca":
                estado, resultado = 0, None
            elif MODO == "falla":
                estado, resultado = 2, None
            else:
                estado, resultado = 1, json.dumps([{"file": FILE}])
            self._json([{"task_id": "t1", "status": estado,
                         "result": resultado}])
        else:
            self.send_error(404)


ThreadingHTTPServer(("127.0.0.1", PUERTO), H).serve_forever()
'''

DEL_PYTHON_DEL_ICM = ("__PYVENV_LAUNCHER__", "VIRTUAL_ENV", "PYTHONHOME",
                      "PYTHONPATH", "PYTHONEXECUTABLE")



def puerto_abierto():
    with socket.socket() as sock:
        sock.settimeout(0.3)
        return sock.connect_ex(("127.0.0.1", PUERTO)) == 0


def esperar_health(segundos):
    fin = time.time() + segundos
    while time.time() < fin:
        try:
            with urllib.request.urlopen(URL + "/health", timeout=1) as resp:
                if resp.status == 200:
                    return True
        except Exception:
            time.sleep(0.1)
    return False


def esperar_caida(segundos):
    fin = time.time() + segundos
    while time.time() < fin:
        if not puerto_abierto():
            return True
        time.sleep(0.1)
    return False


class Caso(unittest.TestCase):

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="prueba ~ ñ "))
        self.addCleanup(lambda: __import__("shutil").rmtree(self.tmp, True))
        self.servidor = None
        self.addCleanup(self._parar_servidor)
        if puerto_abierto():
            self.fail(f"el puerto {PUERTO} esta ocupado antes de empezar")

        # Kit de mentira con la carpeta de ACE-Step en su lugar.
        self.kit = self.tmp / "kit"
        self.repo = self.kit / "repos" / "ACE-Step-1.5"
        skill = self.repo / ".claude" / "skills" / "acestep"
        skill.mkdir(parents=True)
        (skill / "SKILL.md").write_text("falso\n", encoding="utf-8")

        self.falso = self.tmp / "falso_servidor.py"
        self.falso.write_text(SERVIDOR_FALSO, encoding="utf-8")

    def _parar_servidor(self):
        if self.servidor is not None and self.servidor.poll() is None:
            self.servidor.kill()
            self.servidor.wait(timeout=10)
        esperar_caida(10)

    def entorno(self, pista=11, silencio=6, modo="ok"):
        entorno = os.environ.copy()
        entorno["MG_ROOT"] = str(self.kit)
        entorno["FALSO_PISTA"] = str(pista)
        entorno["FALSO_SILENCIO"] = str(silencio)
        entorno["FALSO_MODO"] = modo
        return entorno

    def arrancar_servidor(self, pista=11, silencio=6, modo="ok"):
        registro = self.tmp / "servidor.log"
        with open(registro, "wb") as log:
            self.servidor = subprocess.Popen(
                [sys.executable, str(self.falso)],
                env=self.entorno(pista, silencio, modo),
                stdout=log, stderr=subprocess.STDOUT)
        if not esperar_health(15):
            self.fail(f"el servidor falso no arranco: "
                      f"{registro.read_text(errors='replace')}")

    def falso_uv(self, volcar_entorno=False):
        """Carpeta con un `uv` falso que arranca el servidor que se le pase."""
        binario = self.tmp / "bin"
        binario.mkdir()
        (binario / "falso_servidor.py").write_text(SERVIDOR_FALSO, encoding="utf-8")
        # `set` de cmd vuelca el entorno que recibio el proceso arrancado, sin
        # un python de por medio que pudiera volver a agregarle variables.
        volcado = 'chcp 65001 >nul\r\nset > "%FALSO_ENTORNO%"\r\n' if volcar_entorno else ""
        (binario / "uv.cmd").write_text(
            "@echo off\r\n" + volcado +
            f'"{sys.executable}" "%~dp0falso_servidor.py"\r\n',
            encoding="utf-8")
        return binario

    def correr(self, *args, entorno=None, timeout=90):
        return subprocess.run(
            [sys.executable, str(SCRIPT), *args],
            capture_output=True, text=True, encoding="utf-8", errors="replace",
            env=entorno or self.entorno(), timeout=timeout)

    def test_1_pista_con_silencio_final_sale_recortada_con_fundido_y_json(self):
        self.arrancar_servidor(pista=11, silencio=6)
        salida = self.tmp / "con espacio ñ" / "pista.wav"
        hecho = self.correr(str(salida), "--duracion", "3", "--semilla", "7")
        self.assertEqual(hecho.returncode, 0, hecho.stderr)

        datos, sr = sf.read(str(salida), always_2d=True)
        self.assertEqual(sr, SR)
        self.assertEqual(datos.shape[1], 2)
        self.assertEqual(len(datos), 3 * SR, "dura exactamente 3 s")

        mono = datos.mean(axis=1)
        self.assertGreater(np.abs(mono[:SR]).max(), 0.05, "la pista suena")
        self.assertLess(np.abs(mono[int(2.9 * SR):]).max(), 0.02,
                        "el fundido llega a cero al final")

        info = json.loads(
            Path(str(salida) + ".json").read_text(encoding="utf-8"))
        self.assertEqual(set(info), {
            "prompt", "bpm", "semilla", "duracion_s", "segundos_servidor",
            "segundos_generacion", "primera_vez", "fuente", "ruta_original"})
        self.assertEqual(info["semilla"], 7)
        self.assertEqual(info["bpm"], 110)
        self.assertEqual(info["duracion_s"], 3)
        self.assertEqual(info["fuente"], "ACE-Step 1.5 local")
        self.assertFalse(info["primera_vez"])
        self.assertIn("instrumental", info["prompt"])
        self.assertIsInstance(info["segundos_servidor"], (int, float))
        self.assertIsInstance(info["segundos_generacion"], (int, float))
        self.assertTrue(Path(info["ruta_original"]).is_file())

    def test_2_pista_que_termina_antes_de_s_no_escribe_salida(self):
        self.arrancar_servidor(pista=7, silencio=5)   # silencio desde 2 s
        salida = self.tmp / "corta" / "pista.wav"
        hecho = self.correr(str(salida), "--duracion", "5")
        self.assertEqual(hecho.returncode, 1)
        self.assertIn("cort", (hecho.stdout + hecho.stderr).lower())
        self.assertFalse(salida.exists())
        self.assertFalse(Path(str(salida) + ".json").exists())

    def test_3_sin_terminar_a_tiempo_corta_por_la_espera(self):
        self.arrancar_servidor(pista=11, silencio=6, modo="nunca")
        salida = self.tmp / "nunca" / "pista.wav"
        comienzo = time.time()
        hecho = self.correr(str(salida), "--duracion", "3",
                            "--espera-max-min", "0.05", timeout=40)
        self.assertEqual(hecho.returncode, 1, hecho.stderr)
        self.assertLess(time.time() - comienzo, 30, "corta por la espera, no cuelga")
        self.assertFalse(salida.exists())

    def test_4_el_servidor_que_arranca_la_herramienta_queda_apagado(self):
        binario = self.falso_uv()
        entorno = self.entorno()
        entorno["PATH"] = str(binario) + os.pathsep + entorno["PATH"]
        salida = self.tmp / "arranca" / "pista.wav"
        hecho = self.correr(str(salida), "--duracion", "2", entorno=entorno)
        self.assertEqual(hecho.returncode, 0, hecho.stderr)
        self.assertTrue(salida.exists())
        self.assertTrue(Path(str(salida) + ".servidor.log").exists())
        self.assertTrue(esperar_caida(10), "el servidor quedo encendido")

    def test_4b_el_servidor_que_arranca_la_herramienta_queda_apagado_al_fallar(self):
        binario = self.falso_uv()
        entorno = self.entorno(modo="falla")
        entorno["PATH"] = str(binario) + os.pathsep + entorno["PATH"]
        salida = self.tmp / "falla" / "pista.wav"
        hecho = self.correr(str(salida), "--duracion", "2", entorno=entorno)
        self.assertEqual(hecho.returncode, 1)
        self.assertTrue(esperar_caida(10), "el servidor quedo encendido al fallar")

    def test_6_el_servidor_no_hereda_el_python_del_icm(self):
        """El hijo arrancado no recibe las variables que desvian su biblioteca."""
        binario = self.falso_uv(volcar_entorno=True)
        volcado = self.tmp / "entorno del hijo.txt"
        entorno = self.entorno()
        entorno["PATH"] = str(binario) + os.pathsep + entorno["PATH"]
        entorno["FALSO_ENTORNO"] = str(volcado)
        entorno["__PYVENV_LAUNCHER__"] = "C:/falso/python.exe"
        entorno["VIRTUAL_ENV"] = "C:/falso/venv"
        entorno["PYTHONPATH"] = str(self.tmp / "sitio falso")
        salida = self.tmp / "entorno" / "pista.wav"
        hecho = self.correr(str(salida), "--duracion", "2", entorno=entorno)
        self.assertEqual(hecho.returncode, 0, hecho.stderr)
        self.assertTrue(volcado.is_file(), "el uv falso no corrio")
        recibido = {}
        for linea in volcado.read_text(encoding="utf-8").splitlines():
            if "=" in linea and not linea.startswith("="):
                clave, valor = linea.split("=", 1)
                recibido[clave] = valor
        claves = {clave.upper() for clave in recibido}
        for clave in DEL_PYTHON_DEL_ICM:
            self.assertNotIn(clave.upper(), claves,
                             f"el hijo heredo {clave} del python del ICM")
        self.assertEqual(recibido["ACESTEP_INIT_LLM"], "false")
        self.assertEqual(recibido["MG_ROOT"], str(self.kit),
                         "el resto del entorno tiene que llegar")

        # PYTHONHOME y PYTHONEXECUTABLE romperian al padre del propio test, asi
        # que se comprueban sobre la funcion que arma el entorno del hijo.
        sys.path.insert(0, str(RAIZ))
        try:
            import musica_ia
        finally:
            sys.path.pop(0)
        guardado = os.environ.copy()
        try:
            for clave in DEL_PYTHON_DEL_ICM:
                os.environ[clave] = "C:/falso"
            armado = musica_ia._entorno_hijo()
        finally:
            os.environ.clear()
            os.environ.update(guardado)
        for clave in DEL_PYTHON_DEL_ICM:
            self.assertNotIn(clave, armado, f"_entorno_hijo dejo pasar {clave}")
        self.assertEqual(armado["ACESTEP_INIT_LLM"], "false")

    def test_7_apagar_no_cuelga_si_taskkill_no_termina_el_proceso(self):
        class ProcesoQueNoMuere:
            pid = 0
            llamadas = []

            def poll(self):
                return None

            def wait(self, timeout=None):
                self.llamadas.append(("wait", timeout))
                raise subprocess.TimeoutExpired("falso", timeout)

            def kill(self):
                self.llamadas.append(("kill",))

        sys.path.insert(0, str(RAIZ))
        try:
            import musica_ia
        finally:
            sys.path.pop(0)
        proceso = ProcesoQueNoMuere()
        comienzo = time.time()
        musica_ia._apagar(proceso)
        self.assertLess(time.time() - comienzo, 20, "_apagar espero sin limite")
        self.assertIn("kill", [llamada[0] for llamada in proceso.llamadas])
        self.assertTrue(any(llamada[0] == "wait" and llamada[1] is not None
                            for llamada in proceso.llamadas),
                        "_apagar tiene que esperar con tiempo maximo")

    def test_5_el_servidor_que_ya_estaba_no_se_apaga(self):
        self.arrancar_servidor(pista=11, silencio=6)
        salida = self.tmp / "preexistente" / "pista.wav"
        hecho = self.correr(str(salida), "--duracion", "2")
        self.assertEqual(hecho.returncode, 0, hecho.stderr)
        self.assertTrue(salida.exists())
        self.assertTrue(esperar_health(5), "el servidor que ya estaba se apago")

    def test_8_perfil_sin_musica_ia_termina_sin_generar_nada(self):
        perfil = self.tmp / "perfil ligero.json"
        perfil.write_text('{"perfil": "ligero", "musica_ia": false}',
                          encoding="utf-8")
        salida = self.tmp / "no creada" / "musica.wav"
        hecho = self.correr(str(salida), "--duracion", "3",
                            "--perfil", str(perfil))
        self.assertEqual(hecho.returncode, 3, hecho.stdout + hecho.stderr)
        self.assertIn(
            "MUSICA_IA_NO: este equipo no genera musica con IA; usa una pista "
            "de sonidos/musica o la que entregue la persona (A-052)",
            hecho.stdout + hecho.stderr)
        self.assertFalse(salida.parent.exists(), "no se crean carpetas")
        self.assertFalse(puerto_abierto(), "no se levanta el servidor")


if __name__ == "__main__":
    unittest.main()
