"""Musica de fondo con ACE-Step 1.5 local, sin GPU (S-172): reutiliza el servidor
de 127.0.0.1:8001 o lo arranca y lo apaga; el hijo no hereda el python del ICM.

python musica_ia.py <salida.wav> --duracion S [--prompt T] [--bpm N] [--semilla N]
"""

import argparse
import io
import json
import os
import subprocess
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

import numpy as np
import soundfile as sf

URL = "http://127.0.0.1:8001"
SR = 48000
INTERVALO = 10
UMBRAL = 10 ** (-50 / 20)
FUNDIDO = 1.5
PROMPT = ("instrumental background music for a business reel, modern, uplifting, "
          "light electronic pop, soft synth pads, clean plucks, steady mid-tempo "
          "beat, optimistic, no vocals")
PERFIL = Path(__file__).resolve().parents[1] / "kit" / "perfil.json"
MENSAJE_NO = ("MUSICA_IA_NO: este equipo no genera musica con IA; usa una pista "
              "de sonidos/musica o la que entregue la persona (A-052)")


def _perfil(ruta=None):
    try:
        return json.loads(Path(ruta or PERFIL).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def _json(url, cuerpo=None, tiempo=30):
    datos = json.dumps(cuerpo).encode("utf-8") if cuerpo is not None else None
    pedido = urllib.request.Request(url, data=datos, headers=(
        {"Content-Type": "application/json"} if datos else {}))
    with urllib.request.urlopen(pedido, timeout=tiempo) as respuesta:
        datos = json.loads(respuesta.read().decode("utf-8"))
    return datos.get("data") if isinstance(datos, dict) else datos


def _vivo():
    try:
        return urllib.request.urlopen(URL + "/health", timeout=2).status == 200
    except Exception:
        return False


def _carpeta_repo():
    hecho = subprocess.run(
        [sys.executable, str(Path(__file__).resolve().parent / "kit.py"), "--ruta",
         "acestep"], capture_output=True, text=True, encoding="utf-8", errors="replace")
    if hecho.returncode:
        print(hecho.stderr.strip() + "\nFALTA acestep: corre el instalador del ICM", file=sys.stderr)
        return None
    return Path(hecho.stdout.strip()).parents[2]


def _entorno_hijo():
    fuera = {"__PYVENV_LAUNCHER__", "VIRTUAL_ENV", "PYTHONHOME",
             "PYTHONPATH", "PYTHONEXECUTABLE"}
    entorno = {c: v for c, v in os.environ.items() if c.upper() not in fuera}
    entorno["ACESTEP_INIT_LLM"] = "false"
    return entorno


def _arrancar(repo, registro):
    return subprocess.Popen(
        "uv run acestep-api --host 127.0.0.1 --port 8001", shell=True,
        cwd=str(repo), env=_entorno_hijo(), stdout=registro,
        stderr=subprocess.STDOUT, creationflags=subprocess.CREATE_NO_WINDOW)


def _apagar(proceso):
    if proceso is None or proceso.poll() is not None:
        return
    subprocess.run(["taskkill", "/PID", str(proceso.pid), "/T", "/F"], capture_output=True)
    try:
        proceso.wait(timeout=10)
    except subprocess.TimeoutExpired:
        proceso.kill()


def _ruta_del_archivo(archivo):
    ruta = urllib.parse.parse_qs(
        urllib.parse.urlparse(archivo).query).get("path", [None])[0]
    return urllib.parse.unquote(ruta) if ruta else archivo


def _bajar(archivo):
    try:
        with urllib.request.urlopen(
                urllib.parse.urljoin(URL + "/", archivo), timeout=120) as r:
            return r.read()
    except Exception:
        return Path(_ruta_del_archivo(archivo)).read_bytes()


def _esperar_pista(tarea, limite):
    while time.time() < limite:
        datos = _json(URL + "/query_result", {"task_id_list": [tarea]})
        fila = datos[0] if isinstance(datos, list) and datos else {}
        if fila.get("status") == 1:
            lista = json.loads(fila.get("result") or "[]")
            return ("ok", lista[0].get("file")) if lista else ("falla", None)
        if fila.get("status") == 2:
            return "falla", None
        time.sleep(min(INTERVALO, max(0.1, limite - time.time())))
    return "tiempo", None


def _inicio_silencio(mono, sr):
    bloque = max(1, int(sr * 0.01))
    trozos = mono[:len(mono) // bloque * bloque].reshape(-1, bloque)
    suena = np.nonzero(np.sqrt((trozos ** 2).mean(axis=1)) >= UMBRAL)[0]
    return (suena[-1] + 1) * bloque / sr if len(suena) else 0.0


def _preparar(datos, sr, duracion):
    if _inicio_silencio(datos.mean(axis=1), sr) < duracion:
        return None
    if sr != SR:
        x = np.arange(int(round(len(datos) * SR / sr))) * sr / SR
        datos = np.stack([np.interp(x, np.arange(len(datos)), datos[:, c])
                          for c in range(datos.shape[1])], axis=1)
    recorte = datos[:int(round(duracion * SR))].astype(np.float64)
    fundido = min(len(recorte), int(round(FUNDIDO * SR)))
    recorte[-fundido:] *= np.linspace(1.0, 0.0, fundido)[:, None]
    return recorte


def principal(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("salida")
    p.add_argument("--duracion", type=float, required=True)
    p.add_argument("--prompt", default=PROMPT)
    p.add_argument("--bpm", type=int, default=110)
    p.add_argument("--semilla", type=int)
    p.add_argument("--espera-max-min", type=float, default=45)
    p.add_argument("--perfil")
    args = p.parse_args(argv)

    if not _perfil(args.perfil).get("musica_ia", True):
        print(MENSAJE_NO)
        return 3

    salida = Path(args.salida)
    salida.parent.mkdir(parents=True, exist_ok=True)
    limite = time.time() + args.espera_max_min * 60
    repo = _carpeta_repo()
    if repo is None:
        return 1
    proceso, arranque = None, time.time()
    try:
        if not _vivo():
            with open(str(salida) + ".servidor.log", "wb") as registro:
                try:
                    proceso = _arrancar(repo, registro)
                except OSError as error:
                    sys.exit(f"No se pudo arrancar ACE-Step: {error}")
            while not _vivo() and proceso.poll() is None and time.time() < limite:
                time.sleep(min(2, max(0.1, limite - time.time())))
            if not _vivo():
                sys.exit(f"ACE-Step no respondio: mira {salida}.servidor.log")
        segundos_servidor = round(time.time() - arranque, 2)
        pedido = {"prompt": args.prompt, "lyrics": "[Instrumental]",
                  "audio_duration": args.duracion + 8, "bpm": args.bpm,
                  "thinking": False, "inference_steps": 8, "audio_format": "wav",
                  "vocal_language": "unknown", "batch_size": 1,
                  **({"seed": args.semilla} if args.semilla is not None else {})}
        generacion = time.time()
        try:
            tarea = (_json(URL + "/release_task", pedido) or {})["task_id"]
        except Exception as error:
            sys.exit(f"No se pudo pedir la pista: {error}")
        estado, archivo = _esperar_pista(tarea, limite)
        if estado != "ok" or not archivo:
            sys.exit("ACE-Step no termino dentro de la espera" if estado == "tiempo"
                     else "ACE-Step fallo al generar la pista")
        try:
            datos, sr = sf.read(io.BytesIO(_bajar(archivo)),
                                always_2d=True, dtype="float64")
        except Exception as error:
            sys.exit(f"No se pudo leer la pista: {error}")
        recorte = _preparar(datos, sr, args.duracion)
        if recorte is None:
            sys.exit("la pista generada quedo corta: sube --duracion o usa "
                     "otra semilla")
        sf.write(str(salida), recorte, SR, subtype="PCM_16")
        info = {"prompt": args.prompt, "bpm": args.bpm, "semilla": args.semilla,
                "duracion_s": args.duracion, "segundos_servidor": segundos_servidor,
                "segundos_generacion": round(time.time() - generacion, 2),
                "primera_vez": segundos_servidor > 300, "fuente": "ACE-Step 1.5 local",
                "ruta_original": _ruta_del_archivo(archivo)}
        Path(str(salida) + ".json").write_text(
            json.dumps(info, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8")
        print(f"OK {salida} ({args.duracion:g} s)")
        return 0
    finally:
        _apagar(proceso)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    sys.exit(principal())
