"""vuelta_graficos.py (S-087) — una vuelta de corrección de los gráficos, en un comando.

Corre, siempre en el mismo orden y parando en el primero que falla, lo que hoy se corre a
mano cada vez que se toca un gráfico: `lint`, `check` (con su salida a `check.json`),
`revisar_kit`, `franjas` (el control de bloques, S-093), el render de la capa,
`qa_graficos`, el candidato y, con `--medir <N>`, la medición de la vuelta N.

Uso: python vuelta_graficos.py <carpeta del video> [--medir <N>]

`<carpeta del video>` es `videos/<id>`: usa su `graficos/` (el proyecto HyperFrames, con
`paquetes.json`), su `render/persona.mp4`, y deja `graficos/franjas.json` (paso 4),
`graficos/capa.webm` (paso 5), `graficos/check.json`, `graficos/kit.json`,
`graficos/qa-graficos.json` y `render/candidato.mp4` (paso 7). La medición escribe en
`graficos/critica/r<N>`.

No decide nada: no corrige, no reintenta, no salta pasos. Imprime una línea por paso, con
sus segundos, y las líneas de la herramienta que falló (hasta 40). Sale 0 (vuelta lista),
1 (algo falló) o 2 (falta una entrada: no corre nada).
"""

import argparse
import json
import os
import subprocess
import sys
import time
from pathlib import Path

from capa_final import MOTOR, MOTOR_ENTORNO

RAIZ = Path(__file__).resolve().parents[2]
HERRAMIENTAS = RAIZ / "_sistema/herramientas"
PYTHON = str(HERRAMIENTAS / ".venv/Scripts/python.exe")
NODE = "node"
NOMBRES = ["lint", "check", "revisar_kit", "franjas", "capa", "qa_graficos", "candidato"]
MARCA_ERROR = "✗"                       # lo que el motor le pone delante a cada error
MAXIMO = 40                             # líneas de la herramienta que falló


def correr_proceso(nombre, comando):
    """El paso, como proceso aparte, desde la raíz del ICM y con el entorno del motor
    (el mismo de `capa_final.py`: sin él un render no se desprende bien)."""
    r = subprocess.run([str(c) for c in comando], cwd=str(RAIZ), capture_output=True,
                       text=True, encoding="utf-8", errors="replace",
                       env=dict(os.environ, **MOTOR_ENTORNO))
    return r.returncode, r.stdout + r.stderr


def _json(texto):
    """El primer objeto JSON del texto, o None. `check.json` es el log de la corrida:
    puede traer avisos del motor alrededor del JSON."""
    i = texto.find("{")
    while i >= 0:
        try:
            return json.JSONDecoder().raw_decode(texto, i)[0]
        except ValueError:
            i = texto.find("{", i + 1)
    return None


def _termina_en_ok(salida):
    lineas = [l.strip() for l in salida.splitlines() if l.strip()]
    return bool(lineas) and lineas[-1].startswith("OK")


def _lineas(nombre, salida):
    """Lo que se imprime debajo de la falla. Del `lint`, las de error (su marca y la línea
    `Fix:` que las sigue); si no hay ninguna, la salida entera."""
    lineas = salida.splitlines()
    if nombre != "lint":
        return lineas
    error = [l for i, l in enumerate(lineas)
             if MARCA_ERROR in l
             or (l.strip().startswith("Fix:") and i and MARCA_ERROR in lineas[i - 1])]
    return error or lineas


def _entrada(video):
    """Los datos de `paquetes.json`, o el texto de lo que falta (código 2)."""
    if not video.is_dir():
        return f"FALTA la carpeta del video: {video}"
    paquetes = video / "graficos/paquetes.json"
    if not paquetes.is_file():
        return f"FALTA {paquetes}"
    persona = video / "render/persona.mp4"
    if not persona.is_file():
        return f"FALTA {persona}"
    try:
        datos = json.loads(paquetes.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return f"FALTA un paquetes.json legible: {paquetes}"
    if not datos.get("check_at"):
        return f"FALTA check_at en {paquetes}"
    if not (datos.get("lienzo") or {}).get("fps"):
        return f"FALTA lienzo.fps en {paquetes}"
    return datos


def _comando(nombre, ctx):
    """El comando de cada paso, tal cual el que corre a mano (el del candidato es el paso
    8 de B10b, argumento por argumento)."""
    g, r = ctx["graficos"], ctx["render"]
    check, capa = g / "check.json", g / "capa.webm"
    candidato = r / "candidato.mp4"
    if nombre == "lint":
        return [NODE, str(MOTOR), "lint", str(g)]
    if nombre == "check":
        return [NODE, str(MOTOR), "check", str(g), "--json", "--at", ctx["check_at"]]
    if nombre == "revisar_kit":
        return [PYTHON, str(HERRAMIENTAS / "revisar_kit.py"), str(g), "--check", str(check),
                "--salida", str(g / "kit.json")]
    if nombre == "franjas":
        return [PYTHON, str(HERRAMIENTAS / "franjas.py"), str(g),
                "--salida", str(g / "franjas.json")]
    if nombre == "capa":
        return [NODE, str(MOTOR), "render", str(g), "--format", "webm",
                "--fps", str(ctx["fps"]), "--output", str(capa)]
    if nombre == "qa_graficos":
        return [PYTHON, str(HERRAMIENTAS / "qa_graficos.py"), str(capa),
                str(ctx["paquetes"]), str(g / "qa-graficos.json")]
    if nombre == "candidato":
        return ["ffmpeg", "-v", "error", "-y", "-i", str(r / "persona.mp4"), "-c:v",
                "libvpx-vp9", "-i", str(capa), "-filter_complex",
                "[0:v][1:v]overlay=0:0:format=auto:shortest=1[v]", "-map", "[v]",
                "-map", "0:a?", "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p",
                "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc",
                "bt709", "-c:a", "copy", "-movflags", "+faststart", str(candidato)]
    return [PYTHON, str(HERRAMIENTAS / "movimiento.py"), str(capa),
            str(g / "critica" / f'r{ctx["medir"]}'), "--paquetes", str(ctx["paquetes"]),
            "--telefono", str(candidato), "--franjas", str(g / "franjas.json")]


def _resultado(nombre, codigo, salida, check):
    """(¿pasó?, línea extra si el motivo no está en la salida de la herramienta)."""
    if nombre == "lint":
        return codigo == 0, None            # el motor sale 1 solo cuando hay errores
    if nombre == "check":
        return _json(salida) is not None, None   # el código 1 por hallazgos no es falla
    if nombre == "revisar_kit":
        if codigo != 0 or not _termina_en_ok(salida):
            return False, None
        if not (_json(check.read_text(encoding="utf-8")) or {}).get("ok"):
            return False, f'check.json no trae "ok": true: {check}'
        return True, None
    if nombre in ("franjas", "qa_graficos"):
        return codigo == 0 and _termina_en_ok(salida), None
    if nombre == "medir":
        return codigo in (0, 1), None       # el 1 son los hallazgos a corregir
    return codigo == 0, None                # capa, candidato


def correr_vuelta(carpeta, medir=None, correr=None):
    """Los pasos, en orden. Devuelve 0, 1 o 2."""
    correr = correr or correr_proceso
    video = Path(carpeta)
    datos = _entrada(video)
    if isinstance(datos, str):
        print(datos, flush=True)
        return 2
    ctx = {"graficos": video / "graficos", "render": video / "render",
           "paquetes": video / "graficos/paquetes.json", "check_at": datos["check_at"],
           "fps": datos["lienzo"]["fps"], "medir": medir}
    nombres = NOMBRES + (["medir"] if medir is not None else [])
    for n, nombre in enumerate(nombres, start=1):
        comando = _comando(nombre, ctx)
        inicio = time.monotonic()
        codigo, salida = correr(nombre, comando)
        segundos = time.monotonic() - inicio
        if nombre == "check":
            ctx["graficos"].joinpath("check.json").write_text(salida, encoding="utf-8")
        ok, motivo = _resultado(nombre, codigo, salida, ctx["graficos"] / "check.json")
        if not ok:
            print(f"PASO {n} {nombre}: FALLA", flush=True)
            for linea in _lineas(nombre, salida)[:MAXIMO]:
                print(linea, flush=True)
            if motivo:
                print(motivo, flush=True)
            print(f"FALLA en {nombre}: se corrige y se vuelve a correr", flush=True)
            return 1
        print(f"PASO {n} {nombre}: OK ({segundos:.1f} s)", flush=True)
        if nombre == "medir":
            for linea in salida.splitlines():
                print(linea, flush=True)
    print(f"OK vuelta lista: {carpeta}", flush=True)
    return 0


def main(argv=None):
    analizador = argparse.ArgumentParser(description="Una vuelta de los gráficos (S-087).")
    analizador.add_argument("carpeta", help="videos/<id>")
    analizador.add_argument("--medir", type=int, help="el número de vuelta de la crítica")
    args = analizador.parse_args(argv)
    return correr_vuelta(args.carpeta, args.medir)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    sys.exit(main())
