"""broll.py (S-152, S-153, S-157, S-159) — revisa el plan de b-roll, genera el IA y prepara el propio.

De la clave `broll` de cada momento arma la revisión de B05/B06 y, en modo normal, recorta cada
clip propio a su ventana y genera con kie.ai los `tipo: ia` y los `tipo: ia_imagen` (la imagen, en Google Flow o con
`--motor-imagen kie`, la elige el agente; la animación, en kie.ai; A-051), anotando el gasto.

Uso: python broll.py --revisar <visual-moments.json> <cortes.json>
     python broll.py <visual-moments.json> <cortes.json> <carpeta broll> [--solo-propio]
         [--tope-creditos <n>] [--imagenes | --regenerar <n>[,<n>...]] [--motor-imagen flow|kie]
Los dos modos llevan --formato reel|largo --max-ia <n> --max-propio <n|todos>.
Sale 1 si el plan no cierra, 2 si falta un archivo o un JSON y 3 si un clip no salió.
"""

import argparse
import json
import subprocess
import sys
from datetime import datetime
from pathlib import Path

import broll_imagen
import gasto
import kie
import ugc_real
from armar_plan import Resolutor
from momentos_graficos import ADELANTO_S, MIN_BRECHA_S, _ventanas

FPS = 30
LIENZO = {"reel": (1080, 1920), "largo": (1920, 1080)}
DUR_MIN, DUR_MAX = 1.5, 5.0
TOL_S = 1e-6


class ErrorUso(Exception):
    """Un archivo que falta o un JSON roto: código 2."""


def _leer(ruta, que):
    if not Path(ruta).is_file():
        raise ErrorUso(f"no existe el archivo de {que}: {ruta}")
    try:
        return json.loads(Path(ruta).read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise ErrorUso(f"no se pudo leer {que}: {ruta}: {exc}") from exc


def _ffprobe(entrada):
    """(duración, ancho, alto) del video, o None si no se puede leer o no es un video."""
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                        "stream=duration,width,height:format=duration", "-of", "json",
                        str(entrada)], capture_output=True, text=True, encoding="utf-8",
                       errors="replace")
    if r.returncode != 0:
        return None
    try:
        datos = json.loads(r.stdout)
        flujo = (datos.get("streams") or [None])[0]
        dur = (datos.get("format") or {}).get("duration") or (flujo or {}).get("duration")
        return (float(dur), int(flujo["width"]), int(flujo["height"])) if flujo and dur else None
    except (KeyError, TypeError, ValueError):
        return None


def _estimado(tipo, duracion_s, motor="kie"):
    """Los créditos estimados de un b-roll IA: `ia_imagen` suma el clip y, con kie, sus 3
    imágenes (con Flow la imagen no se cobra: S-159)."""
    dur = kie.duracion_t2v(duracion_s)
    if tipo == "ia_imagen":
        return (3 * kie.CREDITOS_IMAGEN if motor == "kie" else 0) + kie.estimado_i2v(dur)
    return kie.estimado_t2v(dur)


def _revisar(datos, cortes, max_ia, max_propio, motor="kie"):
    """Los b-roll del plan y TODOS los problemas, sin lanzar."""
    momentos = datos.get("momentos")
    if not isinstance(momentos, list):
        raise ErrorUso("visual-moments.json no tiene 'momentos'")
    segmentos = cortes.get("segmentos")
    if not segmentos:
        raise ErrorUso("cortes.json no tiene 'segmentos'")
    duracion = float(segmentos[-1]["montaje_hasta"])
    res = Resolutor(cortes.get("palabras") or [], float(datos.get("adelanto", ADELANTO_S)))
    desde_m, hasta_m = _ventanas(res, momentos, duracion)
    errores, brolls, graficos = [], [], []
    for i, m in enumerate(momentos):
        n, b = m.get("n", i + 1), m.get("broll")
        if m.get("grafico"):
            graficos.append((n, desde_m[i], hasta_m[i]))
        if not b:
            continue
        ctx, tipo = f"m{n}", b.get("tipo")
        if tipo not in ("ia", "propio", "ia_imagen"):
            errores.append(f"{ctx}: 'tipo' tiene que ser 'ia', 'propio' o 'ia_imagen': {tipo!r}")
        if not b.get("que"):
            errores.append(f"{ctx}: falta 'que'")
        if tipo in ("ia", "ia_imagen") and not (
                b.get("prompt") and len(str(b["prompt"])) <= 1000):
            errores.append(f"{ctx}: {tipo} sin 'prompt' o con más de 1000 caracteres")
        if tipo == "ia_imagen":
            ref = b.get("referencia")
            if not ref:
                errores.append(f"{ctx}: ia_imagen sin 'referencia'")
            elif not Path(ref).is_file():
                errores.append(f"{ctx}: no existe la foto de referencia: {ref}")
            elif Path(ref).suffix.lower() not in kie.TIPOS:
                errores.append(f"{ctx}: la referencia no es una imagen (.jpg, .jpeg, .png o "
                               f".webp): {ref}")
            persona = b.get("persona", "parte")
            if persona is not True and persona is not False and persona not in ugc_real.VALORES:
                errores.append(f"{ctx}: 'persona' tiene que ser 'cara', 'parte', 'no', true o "
                               f"false: {persona!r}")
            if len(str(b.get("cambios") or "")) > 600:
                errores.append(f"{ctx}: 'cambios' tiene más de 600 caracteres")
        desde = res.tiempo(b["desde"], ctx, desde_m[i], "desde") \
            if b.get("desde") is not None else desde_m[i]
        hasta = res.tiempo(b["hasta"], ctx, hasta_m[i], "hasta") \
            if b.get("hasta") is not None else hasta_m[i]
        dur = hasta - desde
        if not DUR_MIN - TOL_S <= dur <= DUR_MAX + TOL_S:
            errores.append(f"{ctx}: la ventana dura {dur:.2f} s; tiene que durar entre 1,5 y 5 s")
        if (desde < desde_m[i] - TOL_S or hasta > hasta_m[i] + TOL_S
                or desde < -TOL_S or hasta > duracion + TOL_S):
            errores.append(f"{ctx}: la ventana {desde:.2f}-{hasta:.2f} s se sale de la del "
                           f"momento ({desde_m[i]:.2f}-{hasta_m[i]:.2f} s) o del video "
                           f"(0-{duracion:g} s)")
        if tipo == "propio":
            archivo = b.get("archivo")
            if not archivo:
                errores.append(f"{ctx}: propio sin 'archivo'")
            elif not Path(archivo).is_file():
                errores.append(f"{ctx}: no existe el clip propio: {archivo}")
            else:
                medida = _ffprobe(archivo)
                desde_clip = float(b.get("desde_s", 0.0))
                if medida is None:
                    errores.append(f"{ctx}: el archivo no es un video: {archivo}")
                elif desde_clip + dur > medida[0] + 0.05:
                    errores.append(f"{ctx}: el clip no alcanza: dura {medida[0]:.2f} s y la ventana pide hasta {desde_clip + dur:.2f} s")
        if m.get("grafico"):
            errores.append(f"{ctx}: tiene 'broll' y 'grafico' a la vez")
        brolls.append({"momento": n, "tipo": tipo, "que": b.get("que", ""),
                       "desde_s": round(desde, 3), "hasta_s": round(hasta, 3),
                       "duracion_s": round(dur, 3), "archivo": b.get("archivo"),
                       "prompt": b.get("prompt"), "desde_clip": float(b.get("desde_s", 0.0)),
                       "estimado": _estimado(tipo, dur, motor) if tipo in ("ia", "ia_imagen") else 0,
                       "referencia": b.get("referencia"),
                       "persona": b.get("persona", "parte"), "cambios": b.get("cambios") or ""})
    orden = sorted(brolls, key=lambda x: x["desde_s"])
    for a, c in zip(orden, orden[1:]):
        brecha = c["desde_s"] - a["hasta_s"]
        if brecha < -TOL_S:
            errores.append(f"m{c['momento']}: se pisa con el b-roll m{a['momento']} "
                           f"({c['desde_s']:g} < {a['hasta_s']:g})")
        elif brecha < MIN_BRECHA_S:
            errores.append(f"m{c['momento']}: queda a menos de {MIN_BRECHA_S:g} s del b-roll "
                           f"m{a['momento']} ({brecha:.2f} s)")
    for b in brolls:
        for n, gd, gh in graficos:
            if n == b["momento"]:
                continue
            if b["desde_s"] < gh and gd < b["hasta_s"]:
                errores.append(f"m{b['momento']}: el b-roll se pisa con el gráfico del momento {n}")
            elif max(gd - b["hasta_s"], b["desde_s"] - gh) < MIN_BRECHA_S:
                errores.append(f"m{b['momento']}: el b-roll queda a menos de {MIN_BRECHA_S:g} s "
                               f"del gráfico del momento {n}")
    ia = sum(1 for b in brolls if b["tipo"] in ("ia", "ia_imagen"))
    propio = sum(1 for b in brolls if b["tipo"] == "propio")
    if ia > max_ia:
        errores.append(f"{ia} b-roll IA, máximo {max_ia}")
    if max_propio != "todos" and propio > max_propio:
        errores.append(f"{propio} b-roll propio, máximo {max_propio}")
    return brolls, ia, propio, errores + res.errores


def normalizar(entrada, salida, desde_s, dur, ancho, alto):
    """El clip desde `desde_s`, `dur` segundos, sin audio, en el lienzo, 30 fps constantes."""
    orden = ["ffmpeg", "-y", "-v", "error", "-ss", f"{desde_s:.3f}", "-i", str(entrada), "-t",
             f"{dur:.3f}", "-an", "-vf",
             f"scale={ancho}:{alto}:force_original_aspect_ratio=increase:force_divisible_by=2,"
             f"crop={ancho}:{alto},setsar=1,fps={FPS}",
             "-c:v", "libx264", "-pix_fmt", "yuv420p", "-r", str(FPS), str(salida)]
    r = subprocess.run(orden, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode != 0:
        raise RuntimeError(r.stderr.strip() or f"ffmpeg salió {r.returncode}")


def _tabla_ia(brolls):
    """El gasto que se va a hacer: una línea por b-roll IA y el total (S-153, S-157)."""
    total = 0
    for b in brolls:
        if b["tipo"] not in ("ia", "ia_imagen"):
            continue
        est = b["estimado"]
        total += est
        if b["tipo"] == "ia_imagen":
            clip = kie.estimado_i2v(kie.duracion_t2v(b["duracion_s"]))
            print(f"m{b['momento']} ia_imagen  imagen ≤ {est - clip} + clip {clip}  {est} créditos")
        else:
            print(f"m{b['momento']} ia {kie.duracion_t2v(b['duracion_s'])} s  {est} créditos")
    print(f"Total: {total} créditos ({round(total * kie.CREDITOS_USD, 3)} USD)")


def _clips_previos(carpeta):
    """Los clips IA de un `broll.json` anterior, por momento (idempotencia)."""
    try:
        datos = json.loads((carpeta / "broll.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    return {c.get("momento"): c for c in datos.get("clips") or []
            if c.get("tipo") in ("ia", "ia_imagen")}


def _task_id(tarea):
    """El `taskId` guardado en un `m<n>.tarea.json`, o None."""
    try:
        return json.loads(Path(tarea).read_text(encoding="utf-8")).get("taskId")
    except (OSError, ValueError):
        return None


def _clip_ia(b, carpeta, task_id, creditos, confirmado):
    clip = {"momento": b["momento"], "tipo": "ia", "que": b["que"],
            "desde_s": b["desde_s"], "hasta_s": b["hasta_s"],
            "duracion_s": b["duracion_s"],
            "archivo": f"{carpeta.name}/m{b['momento']}.mp4",
            "creditos": creditos, "taskId": task_id}
    if not confirmado:
        clip["costo_sin_confirmar"] = True
    return clip


def _bajar_y_normalizar(b, info, carpeta, ancho, alto):
    """Baja el clip de una tarea terminada y lo recorta a la ventana."""
    url, _ = kie.resultado_de(info)
    crudo = carpeta / f"m{b['momento']}.kie.mp4"
    kie.bajar(url, crudo)
    normalizar(crudo, carpeta / f"m{b['momento']}.mp4", 0.0, b["duracion_s"], ancho, alto)


def _ia(brolls, carpeta, formato, tope):
    """Genera los b-roll IA con kie.ai, sin relanzar nada cobrado.

    Primero resuelve las tareas que ya están en disco (gratis consultarlas), después crea las que
    faltan sin esperar y recién al final espera. -> (clips, fallos, créditos, sin_confirmar).
    """
    ancho, alto = LIENZO[formato]
    aspecto = kie.aspecto_de(formato)
    previos = _clips_previos(carpeta)
    clips, fallos, cuentas, pendientes, creadas = [], [], [], [], []
    clave, cortado = [], []

    def la_clave():
        if not clave:
            clave.append(kie.api_key())
        return clave[0]

    def anotar(creditos, confirmado):
        cuenta = [creditos, confirmado]
        cuentas.append(cuenta)
        return cuenta

    def gastado():
        return sum(c[0] for c in cuentas)

    for b in sorted(brolls, key=lambda x: x["desde_s"]):
        n = b["momento"]
        dur = kie.duracion_t2v(b["duracion_s"])
        estimado = kie.estimado_t2v(dur)
        mp4, tarea = carpeta / f"m{n}.mp4", carpeta / f"m{n}.tarea.json"
        if mp4.is_file():
            if n in previos:
                clip = previos[n]
                anotar(clip.get("creditos", estimado),
                       "creditos" in clip and not clip.get("costo_sin_confirmar"))
                clips.append(clip)
            else:
                anotar(estimado, False)
                clips.append(_clip_ia(b, carpeta, _task_id(tarea), estimado, False))
            continue
        if not tarea.is_file():
            pendientes.append((b, dur, estimado))
            continue
        # Tarea creada en una corrida anterior: se consulta; nunca se vuelve a crear.
        task_id = _task_id(tarea)
        if not task_id:
            fallos.append({"momento": n, "motivo": f"no se pudo leer el taskId de {tarea.name}"})
            continue
        crudo = carpeta / f"m{n}.kie.mp4"
        if crudo.is_file():   # ya se bajó en otra corrida: solo se normaliza
            try:
                normalizar(crudo, mp4, 0.0, b["duracion_s"], ancho, alto)
            except (RuntimeError, OSError) as exc:
                fallos.append({"momento": n, "motivo": f"no salió el clip: {exc}"})
                continue
            previo = previos.get(n) or {}
            creditos = previo.get("creditos")
            confirmado = creditos is not None and not previo.get("costo_sin_confirmar")
            anotar(creditos if creditos is not None else estimado, confirmado)
            clips.append(_clip_ia(b, carpeta, task_id,
                                  creditos if creditos is not None else estimado, confirmado))
            continue
        try:
            info = kie.esperar(task_id, la_clave())
        except (RuntimeError, OSError) as exc:
            fallos.append({"momento": n, "motivo": f"tarea {task_id} en estado desconocido: {exc}; "
                                                   "no se relanza sola"})
            anotar(estimado, False)
            continue
        real = info.get("creditsConsumed")
        if info.get("state") != "success":
            fallos.append({"momento": n, "motivo": f"tarea {task_id} en estado {info.get('state')}: "
                                                   f"{info.get('failMsg')}; no se relanza sola"})
            anotar(real if real is not None else estimado, real is not None)
            continue
        try:
            _bajar_y_normalizar(b, info, carpeta, ancho, alto)
        except (RuntimeError, OSError) as exc:
            fallos.append({"momento": n, "motivo": f"tarea {task_id} no se pudo bajar: {exc}; "
                                                   "no se relanza sola"})
            anotar(real if real is not None else estimado, real is not None)
            continue
        anotar(real if real is not None else estimado, real is not None)
        clips.append(_clip_ia(b, carpeta, task_id, real if real is not None else estimado,
                              real is not None))
        if real is not None and real > estimado:
            print(f"AVISO costo real {real} > estimado {estimado} en m{n}")
            cortado.append(n)

    for b, dur, estimado in pendientes:
        n = b["momento"]
        if cortado:
            fallos.append({"momento": n, "motivo":
                           "no se lanzó: el costo real de una tarea anterior superó el estimado"})
            continue
        motivo = gasto.puede_lanzar(tope, gastado(), estimado)
        if motivo:
            fallos.append({"momento": n, "motivo": motivo})
            continue
        try:
            task_id = kie.crear_tarea_cruda(kie.cuerpo_t2v(b["prompt"], aspecto, dur), la_clave())
        except (RuntimeError, OSError, ValueError) as exc:
            fallos.append({"momento": n, "motivo": f"no se pudo crear la tarea: {exc}"})
            continue
        gasto.tarea_json(str(carpeta / f"m{n}.tarea.json"), {
            "taskId": task_id, "momento": n, "modelo": kie.MODELO_T2V,
            "prompt": b["prompt"], "duracion": dur, "costo_estimado": estimado,
            "hora": datetime.now().isoformat(timespec="seconds")})
        creadas.append((b, task_id, estimado, anotar(estimado, False)))

    for b, task_id, estimado, cuenta in creadas:
        n = b["momento"]
        try:
            info = kie.esperar(task_id, la_clave())
        except (RuntimeError, OSError) as exc:
            fallos.append({"momento": n, "motivo": f"tarea {task_id} en estado desconocido: {exc}; "
                                                   "no se relanza sola"})
            continue
        real = info.get("creditsConsumed")
        if info.get("state") != "success":
            fallos.append({"momento": n, "motivo": f"tarea {task_id} en estado {info.get('state')}: "
                                                   f"{info.get('failMsg')}; no se relanza sola"})
            if real is not None:
                cuenta[0], cuenta[1] = real, True
            continue
        try:
            _bajar_y_normalizar(b, info, carpeta, ancho, alto)
        except (RuntimeError, OSError) as exc:
            fallos.append({"momento": n, "motivo": f"tarea {task_id} no se pudo bajar: {exc}; "
                                                   "no se relanza sola"})
            if real is not None:
                cuenta[0], cuenta[1] = real, True
            continue
        if real is None:
            gasto.marcar_sin_confirmar(str(carpeta / f"m{n}.tarea.json"))
            clips.append(_clip_ia(b, carpeta, task_id, estimado, False))
        else:
            cuenta[0], cuenta[1] = real, True
            clips.append(_clip_ia(b, carpeta, task_id, real, True))
            if real > estimado:
                print(f"AVISO costo real {real} > estimado {estimado} en m{n}")

    clips.sort(key=lambda c: c["desde_s"])
    return clips, fallos, sum(c[0] for c in cuentas), any(not c[1] for c in cuentas)


def _modo_normal(brolls, carpeta, formato, max_ia, max_propio, solo_propio, tope):
    ancho, alto = LIENZO[formato]
    carpeta.mkdir(parents=True, exist_ok=True)
    clips, fallos = [], []
    for b in sorted(brolls, key=lambda x: x["desde_s"]):
        if b["tipo"] in ("ia", "ia_imagen"):
            continue
        mp4 = carpeta / f"m{b['momento']}.mp4"
        medida = _ffprobe(mp4) if mp4.is_file() else None
        if not (medida and abs(medida[0] - b["duracion_s"]) <= 0.05 and (medida[1], medida[2]) == (ancho, alto)):
            try:
                normalizar(b["archivo"], mp4, b["desde_clip"], b["duracion_s"], ancho, alto)
            except (RuntimeError, OSError) as exc:
                fallos.append({"momento": b["momento"], "motivo": f"no salió el clip: {exc}"})
                continue
        clips.append({"momento": b["momento"], "tipo": "propio", "que": b["que"],
                      "desde_s": b["desde_s"], "hasta_s": b["hasta_s"],
                      "duracion_s": b["duracion_s"], "fuente": str(b["archivo"]),
                      "archivo": f"{carpeta.name}/m{b['momento']}.mp4", "creditos": 0})
    creditos, sin_confirmar = 0, False
    if not solo_propio:
        ia = [b for b in brolls if b["tipo"] == "ia"]
        if ia:
            clips_ia, fallos_ia, creditos, sin_confirmar = _ia(ia, carpeta, formato, tope)
            clips += clips_ia
            fallos += fallos_ia
        iim = [b for b in brolls if b["tipo"] == "ia_imagen"]
        if iim:
            restante = None if tope is None else max(0, tope - creditos)
            clips_i, fallos_i, c_i, sc_i = broll_imagen.animar(
                iim, carpeta, restante, LIENZO[formato], normalizar, _clips_previos(carpeta))
            clips += clips_i
            fallos += fallos_i
            creditos += c_i
            sin_confirmar = sin_confirmar or sc_i
    clips.sort(key=lambda c: c["desde_s"])
    datos = {"formato": formato, "lienzo": {"ancho": ancho, "alto": alto, "fps": FPS},
             "max": {"ia": max_ia, "propio": max_propio}, "clips": clips,
             "gasto": {"creditos": creditos, "usd": round(creditos * kie.CREDITOS_USD, 3),
                       "sin_confirmar": sin_confirmar}, "fallos": fallos}
    (carpeta / "broll.json").write_text(json.dumps(datos, indent=2, ensure_ascii=False) + "\n",
                                        encoding="utf-8")
    return fallos


def main(argv=None):
    p = argparse.ArgumentParser(description="El plan de b-roll: revisión y b-roll propio (S-152).")
    p.add_argument("--revisar", action="store_true", help="imprime el plan sin escribir nada")
    p.add_argument("archivos", nargs="+", metavar="ARCHIVO")
    p.add_argument("--formato", choices=("reel", "largo"), default="reel")
    p.add_argument("--max-ia", type=int, default=0)
    p.add_argument("--max-propio", type=lambda v: v if v == "todos" else int(v), default="todos")
    p.add_argument("--solo-propio", action="store_true", help="no cuenta los b-roll ia")
    p.add_argument("--imagenes", action="store_true",
                   help="solo la imagen de cada ia_imagen, para que el agente la elija")
    p.add_argument("--regenerar", metavar="N[,N]",
                   help="otro intento de imagen para esos momentos")
    p.add_argument("--motor-imagen", choices=("flow", "kie"), default="flow",
                   help="dónde se hace la imagen de ia_imagen (S-159; kie, pagado, de respaldo)")
    p.add_argument("--tope-creditos", type=int, default=None,
                   help="créditos máximos del b-roll IA (por defecto, la suma de los estimados)")
    args = p.parse_args(argv)
    if len(args.archivos) != (2 if args.revisar else 3):
        uso = "--revisar <visual-moments.json> <cortes.json>" if args.revisar else "<visual-moments.json> <cortes.json> <carpeta broll>"
        print(f"ERROR: se esperan {uso}", file=sys.stderr)
        return 2
    try:
        datos = _leer(args.archivos[0], "los momentos visuales")
        cortes = _leer(args.archivos[1], "los cortes")
        brolls, ia, propio, errores = _revisar(datos, cortes, args.max_ia, args.max_propio,
                                              args.motor_imagen)
    except (ErrorUso, KeyError, TypeError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2
    if (not errores and not args.revisar and not args.solo_propio and ia
            and not args.imagenes and not args.regenerar):
        _tabla_ia(brolls)
    for b in brolls:
        print(f"m{b['momento']} {b['tipo']} {b['desde_s']:.1f}-{b['hasta_s']:.1f} s "
              f"({b['duracion_s']:.1f} s) {b['que']}")
    if errores:
        print("\n".join(errores))
        print(f"ERRORES: {len(errores)}")
        return 1
    print(f"OK {ia} ia (max {args.max_ia}), {propio} propio")
    if args.revisar:
        return 0
    tope = args.tope_creditos
    if tope is None:
        tope = sum(b["estimado"] for b in brolls if b["tipo"] in ("ia", "ia_imagen"))
        if not (args.imagenes or args.regenerar):   # imágenes ya cobradas + el clip de cada una
            tope = (sum(b["estimado"] for b in brolls if b["tipo"] == "ia")
                    + broll_imagen._creditos(broll_imagen._leer(Path(args.archivos[2])))
                    + sum(_estimado("ia_imagen", b["duracion_s"], "flow")
                          for b in brolls if b["tipo"] == "ia_imagen"))
    if args.imagenes or args.regenerar:
        if args.imagenes and args.regenerar:
            print("ERROR: --imagenes y --regenerar no van juntos", file=sys.stderr)
            return 2
        regenerar = [int(x) for x in args.regenerar.split(",")] if args.regenerar else None
        return broll_imagen.correr([b for b in brolls if b["tipo"] == "ia_imagen"],
                                   Path(args.archivos[2]), args.formato, tope, regenerar,
                                   args.motor_imagen)
    fallos = _modo_normal(brolls, Path(args.archivos[2]), args.formato, args.max_ia,
                          args.max_propio, args.solo_propio, tope)
    for f in fallos:
        print(f"m{f['momento']} {f['motivo']}")
    print(f"{'FALLOS ' + str(len(fallos)) if fallos else 'OK'} {args.archivos[2]}")
    return 3 if fallos else 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    sys.exit(main())
