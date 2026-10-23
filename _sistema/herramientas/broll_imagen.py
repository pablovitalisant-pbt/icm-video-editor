"""broll_imagen.py (S-157, S-159) — las dos pasadas del b-roll `ia_imagen` (A-051).

La imagen se hace una vez desde una foto real, en Google Flow (`_sistema/flow/flow_imagen.mjs`,
gratis) o con `nano-banana-pro` de kie.ai (`--motor-imagen kie`), y la herramienta para, para
que el agente elija la buena mirando `m<n>.img<k>-comparacion.jpg`; la elegida se anima con
`kling-2.6/image-to-video` en el modo normal de `broll.py`, que llama a `animar`.

No es un script: es un **modulo**. Las guardas de gasto son las de `gasto.py`: tope antes de
cada tarea, `taskId` a disco antes de esperar y nunca se relanza sola una tarea cobrada.
"""
import json
import subprocess
import sys
from datetime import datetime
from pathlib import Path

import gasto
import kie
import ugc_real

ARCHIVO = "imagenes.json"
MAX_INTENTOS = 3
SIN_ELEGIR = "imagen sin elegir: corre --imagenes y elige en imagenes.json"
FLOW = Path(__file__).resolve().parents[1] / "flow" / "flow_imagen.mjs"
SIN_SESION = r"SIN SESION: corre node _sistema\flow\flow_imagen.mjs --login"


def _leer(carpeta, estricto=False):
    ruta = carpeta / ARCHIVO
    try:
        return json.loads(ruta.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return {"imagenes": [], "fallos": []}
    except (OSError, ValueError) as exc:
        if estricto:   # no se puede saber lo ya gastado: no se lanza nada
            raise RuntimeError(f"no se pudo leer {ruta}: {exc}") from exc
        return {"imagenes": [], "fallos": []}


def _escribir(carpeta, datos):
    (carpeta / ARCHIVO).write_text(json.dumps(datos, indent=2, ensure_ascii=False) + "\n",
                                   encoding="utf-8")


def _creditos(datos):
    """Lo cobrado por los intentos de imagen anotados, elegidos o no."""
    return sum(i.get("creditos", 0) for e in datos.get("imagenes") or []
               for i in e.get("intentos") or [])


def _entrada(datos, b):
    for e in datos["imagenes"]:
        if e.get("momento") == b["momento"]:
            return e
    e = {"momento": b["momento"], "referencia": b["referencia"], "elegida": None,
         "intentos": []}
    datos["imagenes"].append(e)
    return e


def _comparacion(referencia, imagen, salida):
    """La foto real y la generada lado a lado, cada una a 720 px de alto (A-051)."""
    r = subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-i", str(referencia), "-i", str(imagen),
         "-filter_complex", "[0:v]scale=-2:720[a];[1:v]scale=-2:720[b];[a][b]hstack=inputs=2",
         "-frames:v", "1", "-q:v", "3", str(salida)],
        capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode != 0:
        raise RuntimeError(r.stderr.strip() or f"ffmpeg salió {r.returncode}")


def _intento(b, k, carpeta, clave):
    """Una imagen desde la foto real. -> (intento, motivo del fallo); nunca relanza."""
    n = b["momento"]
    png = carpeta / f"m{n}.img{k}.png"
    tarea = carpeta / f"m{n}.img{k}.tarea.json"
    sin_confirmar = False
    try:
        if tarea.is_file():   # tarea de una corrida anterior: se consulta, no se crea
            task_id = json.loads(tarea.read_text(encoding="utf-8"))["taskId"]
        else:
            url = kie.subir(b["referencia"], f"icm-video-editor/{carpeta.parent.name}", clave())
            task_id = kie.crear_tarea_cruda(
                kie.cuerpo_imagen(ugc_real.prompt_imagen(b["cambios"], b["persona"]), url,
                                  kie.aspecto_de(b["formato"])), clave())
            gasto.tarea_json(str(tarea), {
                "taskId": task_id, "momento": n, "modelo": kie.MODELO_IMAGEN,
                "aspecto": kie.aspecto_de(b["formato"]),
                "costo_estimado": kie.CREDITOS_IMAGEN,
                "hora": datetime.now().isoformat(timespec="seconds")})
        info = kie.esperar(task_id, clave())
        url, real = kie.resultado_de(info)
        if not png.is_file():
            kie.bajar(url, png)
        _comparacion(b["referencia"], png, carpeta / f"m{n}.img{k}-comparacion.jpg")
    except (RuntimeError, OSError, ValueError, KeyError) as exc:
        return None, f"intento {k}: {exc}"
    if real is None:   # nunca 0: va el estimado, marcado
        real, sin_confirmar = kie.CREDITOS_IMAGEN, True
        gasto.marcar_sin_confirmar(str(tarea))
    return {"k": k, "archivo": png.name, "comparacion": f"m{n}.img{k}-comparacion.jpg",
            "creditos": real, "costo_sin_confirmar": sin_confirmar, "taskId": task_id}, None


def _json_ok(ruta):
    try:
        return json.loads(Path(ruta).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def _intento_flow(b, k, carpeta):
    """Una imagen en Google Flow, de a una. -> (intento, motivo del fallo)."""
    n = b["momento"]
    png = carpeta / f"m{n}.img{k}.png"
    meta = Path(f"{png}.json")
    hecho = _json_ok(meta) if png.is_file() else {}
    if not hecho.get("ok"):   # un PNG con su .json en ok no se vuelve a pedir
        texto = carpeta / f"m{n}.img{k}.prompt.txt"
        texto.write_text(ugc_real.prompt_imagen(b["cambios"], b["persona"]), encoding="utf-8")
        r = subprocess.run(["node", str(FLOW), "--referencia", str(b["referencia"]),
                            "--prompt-archivo", str(texto), "--salida", str(png),
                            "--aspecto", kie.aspecto_de(b["formato"])],
                           capture_output=True, text=True, encoding="utf-8", errors="replace")
        if r.returncode == 2:
            return None, SIN_SESION
        hecho = _json_ok(meta)
        if r.returncode != 0 or not hecho.get("ok") or not png.is_file():
            return None, (f"intento {k}: Flow salió {r.returncode}, {hecho.get('paso')}: "
                          f"{hecho.get('motivo') or r.stderr.strip()}")
    try:
        _comparacion(b["referencia"], png, carpeta / f"m{n}.img{k}-comparacion.jpg")
    except (RuntimeError, OSError) as exc:
        return None, f"intento {k}: {exc}"
    return {"k": k, "archivo": png.name, "comparacion": f"m{n}.img{k}-comparacion.jpg",
            "motor": "flow", "creditos": 0, "segundos": hecho.get("segundos"),
            "proyecto": hecho.get("proyecto")}, None


def correr(brolls, carpeta, formato, tope, regenerar=None, motor="flow"):
    """La pasada de imágenes: un intento por momento. -> 0 listas, 1 ya hay 3, 2 JSON, 3 fallos."""
    try:
        datos = _leer(carpeta, estricto=True)
    except RuntimeError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2
    datos.setdefault("imagenes", [])
    carpeta.mkdir(parents=True, exist_ok=True)
    seleccion = [b for b in brolls if regenerar is None or b["momento"] in regenerar]
    if regenerar is not None:   # se valida todo antes de lanzar la primera
        for b in seleccion:
            e = next((x for x in datos["imagenes"] if x.get("momento") == b["momento"]), None)
            if e and len(e["intentos"]) >= MAX_INTENTOS:
                print(f"m{b['momento']}: ya tiene {MAX_INTENTOS} intentos", file=sys.stderr)
                return 1
    clave = []

    def la_clave():
        if not clave:
            clave.append(kie.api_key())
        return clave[0]

    fallos, sin_sesion = [], False
    for b in sorted(seleccion, key=lambda x: x["desde_s"]):
        b["formato"] = formato
        e = _entrada(datos, b)
        if regenerar is None and (e.get("elegida") is not None or e["intentos"]):
            continue
        if len(e["intentos"]) >= MAX_INTENTOS:
            print(f"m{b['momento']}: ya tiene {MAX_INTENTOS} intentos", file=sys.stderr)
            return 1
        if sin_sesion:   # sin sesión en Flow se corta el lote; no se pasa a kie solo
            fallos.append({"momento": b["momento"], "motivo": "no se intento: sin sesion"})
            continue
        # lo que resta del estimado del momento: la imagen nueva más su clip
        restante = max(0, b["estimado"] - sum(i.get("creditos", 0) for i in e["intentos"]))
        motivo = gasto.puede_lanzar(tope, _creditos(datos), restante)
        if motivo:
            fallos.append({"momento": b["momento"], "motivo": motivo})
            continue
        k = len(e["intentos"]) + 1
        intento, motivo = (_intento_flow(b, k, carpeta) if motor == "flow"
                           else _intento(b, k, carpeta, la_clave))
        sin_sesion = motivo == SIN_SESION
        if motivo:
            fallos.append({"momento": b["momento"], "motivo": motivo})
            continue
        e["intentos"].append(intento)
        _escribir(carpeta, datos)
    datos["fallos"] = fallos
    _escribir(carpeta, datos)
    for f in fallos:
        print(f"m{f['momento']} {f['motivo']}")
    print(f"{'FALLOS ' + str(len(fallos)) if fallos else 'OK'} {carpeta}")
    print(f"REVISAR {carpeta / ARCHIVO}")
    faltan = any(not e["intentos"] for e in datos["imagenes"]
                 if e.get("momento") in {b["momento"] for b in seleccion})
    return 3 if fallos or faltan else 0


def animar(brolls, carpeta, tope, lienzo, normalizar, previos):
    """Anima la imagen elegida de cada momento, como los `ia`.

    -> (clips, fallos, créditos, sin_confirmar); los créditos incluyen los intentos no elegidos.
    """
    datos = _leer(carpeta)
    entradas = {e.get("momento"): e for e in datos.get("imagenes") or []}
    base = _creditos(datos)
    ancho, alto = lienzo
    clips, fallos, cuentas, clave = [], [], [], []

    def la_clave():
        if not clave:
            clave.append(kie.api_key())
        return clave[0]

    for b in sorted(brolls, key=lambda x: x["desde_s"]):
        n = b["momento"]
        mp4, crudo = carpeta / f"m{n}.mp4", carpeta / f"m{n}.kie.mp4"
        tarea = carpeta / f"m{n}.tarea.json"
        e = entradas.get(n) or {}
        intentos = e.get("intentos") or []
        if mp4.is_file() and n in previos:   # ya salió en otra corrida
            clip = previos[n]
            cuentas.append([clip.get("creditos", 0), not clip.get("costo_sin_confirmar")])
            clips.append(clip)
            continue
        elegida = e.get("elegida")
        if not elegida or not any(i.get("k") == elegida for i in intentos):
            fallos.append({"momento": n, "motivo": SIN_ELEGIR})
            continue
        dur = kie.duracion_t2v(b["duracion_s"])
        estimado = kie.estimado_i2v(dur)
        real, task_id = None, None
        try:
            if tarea.is_file():   # nunca se relanza algo cobrado
                task_id = json.loads(tarea.read_text(encoding="utf-8")).get("taskId")
                if not task_id:
                    raise RuntimeError(f"no se pudo leer el taskId de {tarea.name}")
            else:
                motivo = gasto.puede_lanzar(tope, base + sum(c[0] for c in cuentas), estimado)
                if motivo:
                    fallos.append({"momento": n, "motivo": motivo})
                    continue
                imagen = carpeta / f"m{n}.img{elegida}.png"
                if not imagen.is_file():
                    raise RuntimeError(f"no existe la imagen elegida {imagen.name}")
                url = kie.subir(imagen, f"icm-video-editor/{carpeta.parent.name}", la_clave())
                task_id = kie.crear_tarea_cruda(kie.cuerpo_i2v(b["prompt"], url, dur),
                                                la_clave())
                gasto.tarea_json(str(tarea), {
                    "taskId": task_id, "momento": n, "modelo": kie.MODELO_I2V,
                    "prompt": b["prompt"], "duracion": dur, "costo_estimado": estimado,
                    "hora": datetime.now().isoformat(timespec="seconds")})
            if not crudo.is_file():
                url, real = kie.resultado_de(kie.esperar(task_id, la_clave()))
                kie.bajar(url, crudo)
            normalizar(crudo, mp4, 0.0, b["duracion_s"], ancho, alto)
        except (RuntimeError, OSError, ValueError, KeyError) as exc:
            fallos.append({"momento": n, "motivo": f"tarea {n}: {exc}; no se relanza sola"})
            continue
        previo = previos.get(n) or {}
        if real is not None:
            confirmado = True
        elif previo.get("creditos") is not None:
            real = previo["creditos"]
            confirmado = not previo.get("costo_sin_confirmar", False)
        else:   # nunca 0: va el estimado, marcado
            real, confirmado = estimado, False
            gasto.marcar_sin_confirmar(str(tarea))
        cuentas.append([real, confirmado])
        clip = {"momento": n, "tipo": "ia_imagen", "que": b["que"],
                "desde_s": b["desde_s"], "hasta_s": b["hasta_s"],
                "duracion_s": b["duracion_s"], "fuente": b["referencia"],
                "imagen": f"m{n}.img{elegida}.png", "archivo": f"{carpeta.name}/m{n}.mp4",
                "creditos": sum(i.get("creditos", 0) for i in intentos) + real,
                "taskId": task_id}
        if not confirmado or any(i.get("costo_sin_confirmar") for i in intentos):
            clip["costo_sin_confirmar"] = True
        if real > estimado:
            print(f"AVISO costo real {real} > estimado {estimado} en m{n}")
        clips.append(clip)
    clips.sort(key=lambda c: c["desde_s"])
    sin_confirmar = (any(not c[1] for c in cuentas)
                     or any(i.get("costo_sin_confirmar") for e in datos.get("imagenes") or []
                            for i in e.get("intentos") or []))
    return clips, fallos, base + sum(c[0] for c in cuentas), sin_confirmar
