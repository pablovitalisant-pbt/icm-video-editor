"""revisar_kit.py (S-051) — un gráfico usa del kit solo lo que existe.

Un `var(--nombre)` que no está en el kit no da error: lint y check pasan y el
navegador usa el valor por defecto. Esto lo dice antes del render, en un
proyecto HyperFrames del ICM (B10b, G02, U02).

Uso: python revisar_kit.py <carpeta del proyecto> [--salida <archivo.json>]
Sale 0 si no hay problemas, 1 si hay y 2 si la carpeta no es un proyecto.
"""

import argparse
import difflib
import json
import re
import sys
from pathlib import Path

CORTE = 0.6                                     # parecido mínimo para sugerir
COMENTARIO = re.compile(r"/\*.*?\*/|<!--.*?-->", re.S)
DECLARA = re.compile(r"(--[A-Za-z0-9_-]+)\s*['\"]?\s*:")        # --x: / "--x": (GSAP)
SETPROP = re.compile(r"setProperty\(\s*['\"](--[A-Za-z0-9_-]+)")
USA_VAR = re.compile(r"var\(\s*(--[A-Za-z0-9_-]+)")             # con o sin reserva
CLASE_KIT = re.compile(r"\.(k-[A-Za-z0-9_-]+)")
CLASE_HTML = re.compile(r"class\s*=\s*(['\"])(.*?)\1", re.S)


class NoEsProyecto(Exception):
    """La carpeta no es un proyecto HyperFrames: mensaje por stderr y código 2."""


def sin_comentarios(texto):
    """Un nombre dentro de un comentario no cuenta ni como definición ni como uso."""
    return COMENTARIO.sub(" ", texto)


def leer(ruta):
    return sin_comentarios(ruta.read_text(encoding="utf-8-sig"))    # con o sin BOM


def kit(carpeta):
    """Lo que existe: variables y clases k- de todos los estilo/*.css (sin subcarpetas)."""
    variables, clases = set(), set()
    for css in sorted((carpeta / "estilo").glob("*.css")):
        texto = leer(css)
        variables |= {m.group(1) for m in DECLARA.finditer(texto)}
        clases |= {m.group(1) for m in CLASE_KIT.finditer(texto)}
    return variables, clases


def sugerir(nombre, candidatos):
    cerca = difflib.get_close_matches(nombre, sorted(candidatos), n=1, cutoff=CORTE)
    return cerca[0] if cerca else None


def revisar(archivo, variables_kit, clases_kit):
    """Problemas de un archivo, en orden de aparición, uno por nombre."""
    texto = leer(archivo)
    propias = {m.group(1) for m in DECLARA.finditer(texto)}
    propias |= {m.group(1) for m in SETPROP.finditer(texto)}

    hallados, vistos, usadas_var, usadas_clase = [], set(), set(), set()
    for m in USA_VAR.finditer(texto):
        nombre = m.group(1)
        usadas_var.add(nombre)
        if nombre not in variables_kit and nombre not in propias and nombre not in vistos:
            vistos.add(nombre)
            hallados.append((m.start(), "variable", nombre))
    for m in CLASE_HTML.finditer(texto):
        for clase in m.group(2).split():
            if not clase.startswith("k-"):
                continue
            usadas_clase.add(clase)
            if clase not in clases_kit and clase not in vistos:
                vistos.add(clase)
                hallados.append((m.start(), "clase", clase))

    problemas = []
    for _, tipo, nombre in sorted(hallados):
        candidatos = variables_kit if tipo == "variable" else clases_kit
        problemas.append({
            "archivo": archivo.name,
            "tipo": tipo,
            "nombre": nombre,
            "sugerencia": sugerir(nombre, candidatos),
        })
    return problemas, usadas_var & variables_kit, usadas_clase & clases_kit


def texto_problema(p):
    nombre = f"var({p['nombre']})" if p["tipo"] == "variable" else f"la clase {p['nombre']}"
    cola = f" (¿{p['sugerencia']}?)" if p["sugerencia"] else ""
    return f"{p['archivo']}: {nombre} no existe en el kit{cola}"


def principal(argv=None):
    parser = argparse.ArgumentParser(description="Revisa que un gráfico use solo lo que hay en el kit.")
    parser.add_argument("carpeta", help="carpeta del proyecto HyperFrames")
    parser.add_argument("--salida", help="escribe el resultado en este JSON")
    args = parser.parse_args(argv)

    carpeta = Path(args.carpeta)
    if not (carpeta / "estilo" / "base.css").is_file():
        raise NoEsProyecto(f"no es un proyecto HyperFrames: falta {carpeta / 'estilo' / 'base.css'}")
    archivos = [carpeta / "index.html"]
    comps = sorted((carpeta / "compositions").glob("*.html"))
    if not comps:
        raise NoEsProyecto(f"no es un proyecto HyperFrames: no hay {carpeta / 'compositions'}/*.html")
    archivos += comps

    variables_kit, clases_kit = kit(carpeta)
    problemas, usadas_var, usadas_clase = [], set(), set()
    for archivo in archivos:
        propios, var, clase = revisar(archivo, variables_kit, clases_kit)
        problemas += propios
        usadas_var |= var
        usadas_clase |= clase

    for p in problemas:
        print(texto_problema(p))
    if problemas:
        print(f"FALLA {len(problemas)} problemas en {len({p['archivo'] for p in problemas})} archivos")
    else:
        print(f"OK {len(archivos)} archivos: usan {len(usadas_var)} variables "
              f"y {len(usadas_clase)} clases del kit")

    if args.salida:
        salida = Path(args.salida)
        salida.parent.mkdir(parents=True, exist_ok=True)
        salida.write_text(
            json.dumps({
                "proyecto": str(carpeta),
                "ok": not problemas,
                "archivos": len(archivos),
                "problemas": problemas,
            }, indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8")

    return 1 if problemas else 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    try:
        sys.exit(principal())
    except NoEsProyecto as e:
        print(f"FALLA {e}", file=sys.stderr)
        sys.exit(2)
