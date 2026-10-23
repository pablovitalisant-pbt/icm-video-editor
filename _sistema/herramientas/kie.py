#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""kie.py - los hechos de kie.ai: el modelo de texto a video, la tarifa y la red.

No es un script: es un **modulo**. Lo usa `broll.py`.

**Lo que decide son funciones puras y se prueban sin red:** el cuerpo que pide la API
(`cuerpo_t2v`), la duracion (`duracion_t2v`), el costo estimado (`estimado_t2v`) y como se lee
la respuesta (`resultado_de`, que trae `resultJson` como TEXTO).

`KIE_API` sale del `.env` de la raiz del ICM, no del entorno. **Todo lo que llega a la red
cuesta creditos**: el OK se pide antes, con el costo estimado.
"""
import json, os, subprocess, sys, time, urllib.parse, urllib.request
from pathlib import Path

API_SUBIDA = "https://kieai.redpandaai.co/api/file-stream-upload"
API_TAREA = "https://api.kie.ai/api/v1/jobs/createTask"
API_ESTADO = "https://api.kie.ai/api/v1/jobs/recordInfo"

CREDITOS_USD = 0.005
INTERVALO_S = 8        # entre consultas de estado
MAX_CONSULTAS = 120    # 16 min de techo: el 2026-10-23 una tarea de texto a video
                       # estuvo mas de 5 min en cola y la espera de 40 se corto (S-159)

MODELO_T2V = "kling-2.6/text-to-video"
DURACIONES_T2V = (5, 10)
ASPECTOS = ("9:16", "16:9", "1:1")
# precio publicado en kie.ai/kling-2-6, leido el 2026-10-23, sin sonido; SIN MEDIR en un video
# real (la API devuelve `creditsConsumed`).
CREDITOS_T2V = {5: 55, 10: 110}

TIPOS = {".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".png": "image/png",
         ".webp": "image/webp"}

MODELO_IMAGEN = "nano-banana-pro"
# precio publicado en kie.ai/nano-banana-pro para 1K y 2K, leido el 2026-10-23; SIN MEDIR.
CREDITOS_IMAGEN = 18
ASPECTOS_IMAGEN = ("9:16", "16:9", "1:1", "4:5", "3:4", "4:3", "2:3", "3:2", "5:4", "21:9")

MODELO_I2V = "kling-2.6/image-to-video"


def api_key(raiz=None):
    """KIE_API del `.env` de la raiz del ICM (por defecto, dos carpetas arriba de este archivo).
    Nunca imprime la clave."""
    base = Path(raiz) if raiz else Path(__file__).resolve().parents[2]
    ruta = base / ".env"
    if not ruta.is_file():
        sys.exit(f"no encuentro {ruta}")
    with open(ruta, encoding="utf-8") as f:
        for ln in f:
            if ln.strip().startswith("KIE_API="):
                return ln.strip().split("=", 1)[1].strip()
    sys.exit("no encontre KIE_API en .env")


def duracion_t2v(segundos):
    """El menor de DURACIONES_T2V que cubre `segundos`, o None si ninguno alcanza."""
    for d in DURACIONES_T2V:
        if segundos <= d:
            return d
    return None


def estimado_t2v(duracion):
    """Los creditos estimados de una generacion, o ValueError con otra duracion."""
    if duracion not in DURACIONES_T2V:
        raise ValueError(f"duracion {duracion}: solo {DURACIONES_T2V}")
    return CREDITOS_T2V[duracion]


def aspecto_de(formato):
    """El `aspect_ratio` de la API para un formato del ICM."""
    if formato == "reel":
        return "9:16"
    if formato == "largo":
        return "16:9"
    raise ValueError(f"formato {formato}: solo reel o largo")


def cuerpo_t2v(prompt, aspecto, duracion):
    """El body de createTask del modelo de texto a video."""
    if not prompt or len(prompt) > 1000:
        raise ValueError("el prompt tiene que tener entre 1 y 1000 caracteres")
    if aspecto not in ASPECTOS:
        raise ValueError(f"aspecto {aspecto}: solo {ASPECTOS}")
    if duracion not in DURACIONES_T2V:
        raise ValueError(f"duracion {duracion}: solo {DURACIONES_T2V}")
    return {"model": MODELO_T2V,
            "input": {"prompt": prompt, "sound": False,
                      "aspect_ratio": aspecto, "duration": str(duracion)}}


def cuerpo_imagen(prompt, url_imagen, aspecto):
    """El body de createTask de nano-banana-pro: una imagen de referencia y 2K en png."""
    if not prompt or len(prompt) > 5000:
        raise ValueError("el prompt tiene que tener entre 1 y 5000 caracteres")
    if not url_imagen.startswith("https://"):
        raise ValueError("la url de la imagen tiene que ser https://")
    if aspecto not in ASPECTOS_IMAGEN:
        raise ValueError(f"aspecto {aspecto}: solo {ASPECTOS_IMAGEN}")
    return {"model": MODELO_IMAGEN,
            "input": {"prompt": prompt, "image_input": [url_imagen],
                      "aspect_ratio": aspecto, "resolution": "2K", "output_format": "png"}}


def cuerpo_i2v(prompt, url_imagen, duracion):
    """El body de createTask del image-to-video: una imagen y sin sonido."""
    if not prompt or len(prompt) > 1000:
        raise ValueError("el prompt tiene que tener entre 1 y 1000 caracteres")
    if not url_imagen.startswith("https://"):
        raise ValueError("la url de la imagen tiene que ser https://")
    if duracion not in DURACIONES_T2V:
        raise ValueError(f"duracion {duracion}: solo {DURACIONES_T2V}")
    return {"model": MODELO_I2V,
            "input": {"prompt": prompt, "image_urls": [url_imagen],
                      "sound": False, "duration": str(duracion)}}


def estimado_i2v(duracion):
    """Los creditos estimados del image-to-video: kie.ai/kling-2-6 publica las mismas
    duraciones para los dos modos y la pagina no separa el precio; SIN MEDIR."""
    return estimado_t2v(duracion)


def resultado_de(datos):
    """(url del video, creditos gastados) de un `data` ya terminado.

    `resultJson` viene como STRING, no como objeto: hay que parsearlo de nuevo.
    """
    if datos.get("state") != "success":
        raise RuntimeError(f"Kie devolvio {datos.get('state')}: {datos.get('failMsg')}")
    resultado = json.loads(datos["resultJson"])
    return resultado["resultUrls"][0], datos.get("creditsConsumed")


def _json(url, cuerpo=None, cabeceras=None):
    datos = json.dumps(cuerpo).encode("utf-8") if cuerpo is not None else None
    req = urllib.request.Request(url, data=datos, method="POST" if datos else "GET")
    req.add_header("Content-Type", "application/json")
    for k, v in (cabeceras or {}).items():
        req.add_header(k, v)
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read().decode("utf-8"))


def subir(ruta, carpeta, clave):
    """POST multipart con curl.exe, NO con urllib: los metodos nativos de Windows dan 500
    contra ese servicio ("Content-Disposition header in FormData part is missing a name").
    Devuelve la url de descarga, que vale 24 h. La clave no va a la salida ni al error."""
    tipo = TIPOS.get(os.path.splitext(str(ruta))[1].lower(), "application/octet-stream")
    salida = subprocess.run(
        ["curl.exe", "-s", "-X", "POST", API_SUBIDA,
         "-H", f"Authorization: Bearer {clave}",
         "-F", f"file=@{ruta};type={tipo}",
         "-F", f"uploadPath={carpeta}",
         "-F", f"fileName={os.path.basename(str(ruta))}"],
        capture_output=True, text=True)
    if salida.returncode != 0:
        raise RuntimeError(f"curl.exe fallo subiendo {ruta}: {salida.stderr.strip()}")
    try:
        resp = json.loads(salida.stdout)
    except json.JSONDecodeError:
        raise RuntimeError(f"respuesta ilegible subiendo {ruta}: {salida.stdout[:200]}")
    if not resp.get("success"):
        raise RuntimeError(f"Kie rechazo {ruta}: {resp.get('msg')} {resp.get('error')}")
    return resp["data"]["downloadUrl"]


def crear_tarea_cruda(cuerpo, clave):
    """El `taskId` de un cuerpo **ya armado**.

    **Antes de esperar hay que guardarlo en disco** (`gasto.tarea_json`): reintentar una tarea
    ya cobrada es pagarla dos veces.
    """
    creada = _json(API_TAREA, cuerpo, {"Authorization": f"Bearer {clave}"})
    if creada.get("code") != 200:
        raise RuntimeError(f"createTask fallo: {creada.get('msg')}")
    return creada["data"]["taskId"]


def esperar(task_id, clave):
    """El `data` de la tarea, cuando termina. Corta si falla o si no llega."""
    cab = {"Authorization": f"Bearer {clave}"}
    for _ in range(MAX_CONSULTAS):
        time.sleep(INTERVALO_S)
        info = _json(f"{API_ESTADO}?{urllib.parse.urlencode({'taskId': task_id})}",
                     cabeceras=cab)
        datos = info.get("data") or {}
        if datos.get("state") in ("success", "fail"):
            return datos
    raise RuntimeError(f"la tarea {task_id} no termino en {MAX_CONSULTAS * INTERVALO_S} s")


def bajar(url, destino):
    """La direccion que devuelve Kie vence: se baja apenas termina."""
    Path(destino).parent.mkdir(parents=True, exist_ok=True)
    with urllib.request.urlopen(url, timeout=300) as r, open(destino, "wb") as f:
        while True:
            trozo = r.read(1 << 16)
            if not trozo:
                break
            f.write(trozo)
