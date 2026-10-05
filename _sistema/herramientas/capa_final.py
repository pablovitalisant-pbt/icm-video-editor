"""capa_final.py (S-082, S-089, S-091) — la capa final de gráficos, renderizada gráfico por
gráfico.

El motor no puede renderizar un reel entero a `fps × subcuadros` (con transparencia
guardaría cada cuadro en disco); un gráfico solo sí, y desde S-091 se le pide en MOV con un
solo proceso, que codifica mientras captura. Aquí cada gráfico se renderiza aparte a esa
frecuencia, se promedian sus subcuadros (el desenfoque de S-081) y queda en su lugar exacto
de una capa del largo del video; donde no hay gráfico, transparente.

El motor renderiza hasta `FPS_MOTOR` cuadros por segundo. Si `fps × subcuadros` pasa ese
tope, el gráfico se renderiza `lento` veces más lento: su línea de tiempo se envuelve con
`timeScale(1/lento)` y todas sus duraciones se estiran, así el render a `FPS_MOTOR` da
`fps × subcuadros` subcuadros por cuadro final (S-089).

Uso: python capa_final.py <proyecto> <salida .webm> [--fps 30] [--subcuadros 16]
     [--obturador 180] [--temporal <carpeta>]
"""

import argparse
import contextlib
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import numpy as np

from desenfoque import promediar

RAIZ = Path(__file__).resolve().parents[2]
MOTOR = RAIZ / "_sistema/hyperframes/node_modules/hyperframes/bin/hyperframes.mjs"
VP9 = ["-c:v", "libvpx-vp9", "-pix_fmt", "yuva420p", "-auto-alt-ref", "0", "-b:v", "0",
       "-crf", "24"]
MOTOR_ENTORNO = {"HYPERFRAMES_NO_UPDATE_CHECK": "1", "HYPERFRAMES_NO_TELEMETRY": "1",
                 "HYPERFRAMES_RENDER_DETACHED": "1"}
FPS_MOTOR = 240                     # el tope que el motor da de una vez


class _Invalido(Exception):
    """Una entrada que no se puede usar: código 2 (p. ej. una composición sin línea de
    tiempo, que no se puede renderizar más lento)."""


def total_cuadros(duracion_s, fps):
    """Cuadros de la capa: el techo de duración × fps, con la tolerancia de 1e-6."""
    return math.ceil(round(duracion_s * fps, 6))


def inicio_y_fase(desde_s, fps):
    """El cuadro de la capa donde arranca el gráfico y la fase que le queda (0 .. 1/fps):
    con ella, el cuadro j del render chico es el cuadro `cuadro_inicio + j` de la capa."""
    cuadro = math.floor(desde_s * fps + 1e-6)
    return cuadro, desde_s - cuadro / fps


def indice_chico(texto_index, id, fase, duracion_s, lento=1):
    """El `index.html` del proyecto chico: la línea de capa del gráfico pedido sola (con su
    `data-start` = fase) y la raíz con la duración `fase + duracion_s`. Con `lento` > 1 la
    capa arranca en `fase × lento`, su `data-duration` y la raíz van por `lento`. El resto,
    igual (con `lento` 1 queda byte a byte como siempre)."""
    salida = []
    for linea in texto_index.splitlines(keepends=True):
        if "data-composition-src" in linea:
            if f'data-composition-id="{id}"' not in linea:
                continue
            etiqueta = re.search(r'<[^>]*data-composition-src[^>]*>', linea).group(0)
            nueva = re.sub(r'data-start="[^"]*"', f'data-start="{fase * lento:.6f}"',
                           etiqueta, count=1)
            if lento > 1:
                nueva = re.sub(r'data-duration="[^"]*"',
                               f'data-duration="{duracion_s * lento:.6f}"', nueva, count=1)
            linea = linea.replace(etiqueta, nueva)
        elif re.search(r'id="root"', linea):
            linea = re.sub(r'data-duration="[^"]*"',
                           f'data-duration="{(fase + duracion_s) * lento:.6f}"',
                           linea, count=1)
        salida.append(linea)
    return "".join(salida)


def composicion_lenta(texto, id, lento):
    """La composición con su línea de tiempo `lento` veces más lenta: todos sus `data-start`
    y `data-duration` por `lento` y, antes del último `</div>`, un bloque que envuelve la
    línea de tiempo del gráfico con `timeScale(1/lento)`. Si no la registra, no se puede."""
    if "__timelines" not in texto:
        raise _Invalido(f'{id} no registra su línea de tiempo (window.__timelines): '
                        'no se puede renderizar más lento')
    texto = re.sub(r'data-(start|duration)="([^"]*)"',
                   lambda m: f'data-{m.group(1)}="{float(m.group(2)) * lento:.6f}"', texto)
    escala = f"{1 / lento:.6f}".rstrip("0").rstrip(".")
    bloque = (f'<script>(function () {{ var T = window.__timelines || {{}}, t = T["{id}"]; '
              f'if (!t) return; var m = gsap.timeline({{ paused: true }}); t.paused(false); '
              f't.timeScale({escala}); m.add(t, 0); T["{id}"] = m; }})();</script>')
    corte = texto.rfind("</div>")
    return texto[:corte] + bloque + texto[corte:]


def orden_motor(proyecto, fps, salida):
    """Los argumentos del render del motor: MOV y un solo proceso (codifica mientras captura,
    no guarda cuadros en disco), en una lista (sin intérprete de comandos) (S-091)."""
    return ["node", str(MOTOR), "render", str(proyecto), "--format", "mov",
            "--fps", str(fps), "--workers", "1", "--output", str(salida)]


def render_motor(proyecto, fps, salida):
    """El render de verdad: el motor del ICM, sin actualizarse y sin telemetría."""
    r = subprocess.run(
        orden_motor(proyecto, fps, salida),
        capture_output=True, text=True, encoding="utf-8", errors="replace",
        env=dict(os.environ, **MOTOR_ENTORNO))
    if r.returncode:
        print("\n".join((r.stdout + r.stderr).strip().splitlines()[-5:]), file=sys.stderr,
              flush=True)
    return r.returncode


def _grupos(ruta, ancho, alto, K):
    """Los cuadros de un render, de a K, por tubería; el último grupo puede venir con menos.
    El decodificador se fuerza a VP9 solo con un `.webm` (lo necesita por su alfa); un
    ProRes 4444 trae su alfa (S-091)."""
    orden = ["ffmpeg", "-v", "error"]
    if str(ruta).lower().endswith(".webm"):
        orden += ["-c:v", "libvpx-vp9"]
    orden += ["-i", str(ruta), "-f", "rawvideo", "-pix_fmt", "rgba", "-"]
    proceso = subprocess.Popen(orden, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    tamano = ancho * alto * 4
    try:
        grupo = []
        while True:
            bloque = proceso.stdout.read(tamano)
            if len(bloque) < tamano:
                break
            grupo.append(np.frombuffer(bloque, np.uint8).reshape(alto, ancho, 4))
            if len(grupo) == K:
                yield grupo
                grupo = []
        if grupo:
            yield grupo
    finally:
        with contextlib.suppress(OSError):
            proceso.stdout.close()
            proceso.stderr.close()
        proceso.wait()


def _proyecto_chico(proyecto, destino, texto, g, lento=1):
    """El proyecto de un solo gráfico, en la carpeta temporal. Con `lento` > 1 su línea de
    tiempo y sus duraciones se estiran (la composición, con el bloque que la envuelve)."""
    destino.mkdir(parents=True, exist_ok=True)
    for nombre in ("estilo", "iconos", "assets"):
        if (proyecto / nombre).is_dir():
            shutil.copytree(proyecto / nombre, destino / nombre, dirs_exist_ok=True)
    (destino / "compositions").mkdir(parents=True, exist_ok=True)
    (destino / "index.html").write_text(
        indice_chico(texto, g["id"], g["fase"], g["duracion_s"], lento), encoding="utf-8")
    origen = proyecto / "compositions" / f'{g["id"]}.html'
    if lento > 1:
        (destino / "compositions" / origen.name).write_text(
            composicion_lenta(origen.read_text(encoding="utf-8"), g["id"], lento),
            encoding="utf-8")
    else:
        (destino / "compositions" / origen.name).write_bytes(origen.read_bytes())
    (destino / "index.motion.json").write_text(json.dumps(
        {"duration": round((g["fase"] + g["duracion_s"]) * lento, 6), "assertions": []}),
        encoding="utf-8")


def armar_capa(proyecto, salida, fps=30, subcuadros=16, obturador=180, temporal=None,
               render=None):
    """Arma la capa final. Devuelve 0 (bien), 1 (falló el render o la escritura) o 2
    (entrada inválida, archivo que falta o gráficos que se pisan)."""
    render = render or render_motor
    fps = int(fps) if float(fps).is_integer() else fps
    inicio_reloj = time.monotonic()
    proyecto, salida = Path(proyecto), Path(salida)
    if not (proyecto / "index.html").is_file() \
            or not (proyecto / "paquetes.json").is_file():
        print(f"ERROR: falta index.html o paquetes.json en {proyecto}", flush=True)
        return 2
    if not salida.parent.is_dir():
        print(f"ERROR: no existe la carpeta de la salida: {salida.parent}", flush=True)
        return 2
    try:
        paquetes = json.loads((proyecto / "paquetes.json").read_text(encoding="utf-8"))
        if not paquetes.get("graficos"):
            print("ERROR: paquetes.json no trae gráficos", flush=True)
            return 2
        ancho, alto = int(paquetes["lienzo"]["ancho"]), int(paquetes["lienzo"]["alto"])
        duracion_s = float(paquetes["duracion_s"])
        texto = (proyecto / "index.html").read_text(encoding="utf-8")
    except (KeyError, TypeError, ValueError, OSError) as exc:
        print(f"ERROR: no se pudo leer el proyecto {proyecto}: {exc}", flush=True)
        return 2

    K = max(1, int(subcuadros))
    # ponytail: si `fps × K` pasa el tope del motor, el gráfico se renderiza más lento
    lento = max(1, math.ceil(fps * K / FPS_MOTOR))
    por_segundo = fps * K / lento
    if K % lento or por_segundo != int(por_segundo):
        print(f"ERROR: --subcuadros {K} no se puede con {fps} cuadros por segundo: "
              f"el motor llega a {FPS_MOTOR}; usar un múltiplo de {lento}", flush=True)
        return 2
    por_segundo = int(por_segundo)
    usados = max(1, min(K, round(K * int(obturador) / 360)))
    N = total_cuadros(duracion_s, fps)
    graficos = []
    for g in sorted(paquetes["graficos"], key=lambda x: float(x["desde_s"])):
        cuadro, fase = inicio_y_fase(float(g["desde_s"]), fps)
        graficos.append({"id": str(g["id"]), "desde_s": float(g["desde_s"]),
                         "duracion_s": float(g["duracion_s"]), "cuadro_inicio": cuadro,
                         "fase": fase})
    fin, anterior = 0, ""
    for g in graficos:
        if g["cuadro_inicio"] < fin:
            print(f'ERROR: los gráficos {anterior} y {g["id"]} se pisan', flush=True)
            return 2
        fin, anterior = g["cuadro_inicio"] + total_cuadros(g["duracion_s"], fps), g["id"]
        if not (proyecto / "compositions" / f'{g["id"]}.html').is_file():
            print(f'ERROR: falta compositions/{g["id"]}.html', flush=True)
            return 2

    propio = temporal is None
    base = Path(tempfile.mkdtemp(prefix="capa_final-")) if propio else Path(temporal)
    base.mkdir(parents=True, exist_ok=True)
    parcial = salida.with_name(salida.name + ".parcial")
    vacio = bytes(ancho * alto * 4)
    escritor, escritos, registros, codigo = None, 0, [], 0
    try:
        for g in graficos:
            chico = base / g["id"]
            try:
                _proyecto_chico(proyecto, chico, texto, g, lento)
            except _Invalido as exc:
                print(f"ERROR: {exc}", flush=True)
                codigo = 2
                break
            destino = base / f'{g["id"]}.mov'
            t0 = time.monotonic()
            if render(chico, por_segundo, destino) != 0:
                print(f'ERROR: el render de {g["id"]} falló; no queda la capa', flush=True)
                codigo = 1
                break
            segundos = time.monotonic() - t0
            if escritor is None:                      # el único codificador de la capa
                escritor = subprocess.Popen(
                    ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgba",
                     "-s", f"{ancho}x{alto}", "-r", str(fps), "-i", "-", *VP9,
                     "-f", "webm", str(parcial)],
                    stdin=subprocess.PIPE, stdout=subprocess.DEVNULL,
                    stderr=subprocess.PIPE)
            while escritos < min(g["cuadro_inicio"], N):   # el hueco hasta el gráfico
                escritor.stdin.write(vacio)
                escritos += 1
            cuadros_g = 0
            for grupo in _grupos(destino, ancho, alto, K):
                if escritos >= N:
                    break
                # ponytail: el corte del principio es del gráfico, no del desenfoque
                if cuadros_g / fps < g["fase"]:
                    escritor.stdin.write(vacio)
                else:
                    usados_g = grupo[:usados]
                    # ponytail: lo quieto (casi todo un gráfico) no pasa por promediar
                    if all(np.array_equal(usados_g[0], c) for c in usados_g[1:]):
                        escritor.stdin.write(usados_g[0].tobytes())
                    else:
                        escritor.stdin.write(promediar(usados_g).tobytes())
                escritos += 1
                cuadros_g += 1
            if propio:            # el pico de disco es el del gráfico más largo (S-091)
                destino.unlink(missing_ok=True)
            registros.append({"id": g["id"], "cuadro_inicio": g["cuadro_inicio"],
                              "cuadros": cuadros_g, "render_s": round(segundos, 3)})
            print(f'{g["id"]}: {cuadros_g} cuadros en {segundos:.0f} s', flush=True)
        if not codigo:
            while escritos < N:                       # el hueco hasta el final
                escritor.stdin.write(vacio)
                escritos += 1
            escritor.stdin.close()
            if escritor.wait() != 0:
                print(f"ERROR: no se pudo escribir la capa: {salida}", flush=True)
                codigo = 1
            else:
                os.replace(parcial, salida)
            escritor.stderr.close()
            escritor = None
    except Exception as exc:  # ponytail: cualquier falla deja la capa limpia
        print(f"ERROR: {exc}", flush=True)
        codigo = 1
    if codigo:
        if escritor is not None:
            with contextlib.suppress(OSError):
                escritor.stdin.close()
                escritor.stderr.close()
            escritor.kill()
            escritor.wait()
        parcial.unlink(missing_ok=True)
    if propio:
        shutil.rmtree(base, ignore_errors=True)
    if codigo:
        return codigo

    Path(str(salida) + ".json").write_text(json.dumps(
        {"fps": fps, "subcuadros": K, "usados": usados, "lento": lento,
         "obturador": int(obturador),
         "cuadros": N, "ancho": ancho, "alto": alto, "graficos": registros,
         "total_s": round(time.monotonic() - inicio_reloj, 3)},
        indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"OK {N} cuadros: {salida}", flush=True)
    return 0


def main(argv=None):
    p = argparse.ArgumentParser(description="La capa final de gráficos (S-082).")
    p.add_argument("proyecto")
    p.add_argument("salida")
    p.add_argument("--fps", type=float, default=30)
    p.add_argument("--subcuadros", type=int, default=16)
    p.add_argument("--obturador", type=int, default=180)
    p.add_argument("--temporal")
    a = p.parse_args(argv)
    return armar_capa(a.proyecto, a.salida, a.fps, a.subcuadros, a.obturador, a.temporal)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    sys.exit(main())
