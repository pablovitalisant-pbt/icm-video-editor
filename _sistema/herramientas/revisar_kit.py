"""revisar_kit.py (S-051, S-052) — un gráfico usa del kit solo lo que existe.

Un `var(--nombre)` que no está en el kit no da error: lint y check pasan y el
navegador usa el valor por defecto. Esto lo dice antes del render, en un
proyecto HyperFrames del ICM (B10b, G02, U02).

Tres controles sobre `index.html` y `compositions/*.html`:
variable (S-051), clase (S-051) y color (S-052: ningún color escrito a mano).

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
# --x: valor / "--x": valor. El valor no cruza línea, `}` ni comilla: si no, una
# declaración se come a la siguiente (S-052).
DECLARA = re.compile(r"(--[A-Za-z0-9_-]+)\s*['\"]?\s*:\s*([^;\n}\"']*)")
SETPROP = re.compile(r"setProperty\(\s*['\"](--[A-Za-z0-9_-]+)")
USA_VAR = re.compile(r"var\(\s*(--[A-Za-z0-9_-]+)")             # con o sin reserva
CLASE_KIT = re.compile(r"\.(k-[A-Za-z0-9_-]+)")
CLASE_HTML = re.compile(r"class\s*=\s*(['\"])(.*?)\1", re.S)

# --- color escrito a mano (S-052) ---
# `#` + 3, 4, 6 u 8 dígitos, que no sea una entidad HTML (`&#8226;`) ni un
# selector (`#bad-g1`, `url(#abc-grad)`): después no puede seguir letra, dígito, - ni _.
HEX = re.compile(r"(?<!&)#([0-9a-fA-F]{8}|[0-9a-fA-F]{6}|[0-9a-fA-F]{4}|[0-9a-fA-F]{3})"
                 r"(?![0-9A-Za-z_-])")
VALOR_HEX = re.compile(r"#(?:[0-9a-fA-F]{8}|[0-9a-fA-F]{6}|[0-9a-fA-F]{4}|[0-9a-fA-F]{3})")
FUNCION = re.compile(r"(?<![A-Za-z0-9_-])(rgba|rgb|hsla|hsl)\(")     # `xrgb(` no cuenta
NOMBRE = re.compile(
    r"(?<![A-Za-z0-9_-])"
    r"(background-color|border-color|stop-color|backgroundColor|borderColor"
    r"|fill|stroke|color|background)\s*[=:]\s*[\"']?\s*"
    r"(white|black|red|green|blue|yellow|orange|purple|pink|gray|grey)(?![A-Za-z0-9_-])")
NOMBRES_HEX = {"white": "#FFFFFF", "black": "#000000"}   # los demás nombres: sin sugerencia


class NoEsProyecto(Exception):
    """La carpeta no es un proyecto HyperFrames: mensaje por stderr y código 2."""


def sin_comentarios(texto):
    """Un nombre dentro de un comentario no cuenta ni como definición ni como uso."""
    return COMENTARIO.sub(" ", texto)


def leer(ruta):
    return sin_comentarios(ruta.read_text(encoding="utf-8-sig"))    # con o sin BOM


def kit(carpeta):
    """Lo que existe: variables (en orden, con su valor) y clases k- de estilo/*.css."""
    variables, clases = {}, set()
    for css in sorted((carpeta / "estilo").glob("*.css")):
        texto = leer(css)
        for m in DECLARA.finditer(texto):
            variables.setdefault(m.group(1), m.group(2).strip())
        clases |= {m.group(1) for m in CLASE_KIT.finditer(texto)}
    return variables, clases


def sugerir(nombre, candidatos):
    cerca = difflib.get_close_matches(nombre, sorted(candidatos), n=1, cutoff=CORTE)
    return cerca[0] if cerca else None


def hex_normal(valor):
    """`#abc` y `#aabbcc` son el mismo color; se muestra en mayúsculas."""
    digitos = valor[1:]
    if len(digitos) in (3, 4):
        digitos = "".join(c * 2 for c in digitos)
    return "#" + digitos.upper()


def sugerir_color(nombre, variables_kit):
    """Las variables del kit que valen ese color, en el orden del kit."""
    if nombre.startswith("#"):
        valor = nombre                                   # ya viene normalizado
    else:
        valor = NOMBRES_HEX.get(nombre)
    if not valor:
        return None
    iguales = [n for n, v in variables_kit.items()
               if VALOR_HEX.fullmatch(v) and hex_normal(v) == valor]
    return " o ".join(f"var({n})" for n in iguales) or None


def anotar_color(vistos, pos, nombre):
    """Una vez por archivo y color, contando las apariciones; el orden es el de aparición."""
    if nombre in vistos:
        vistos[nombre][1] += 1
    else:
        vistos[nombre] = [pos, 1]


def revisar(archivo, variables_kit, clases_kit):
    """Problemas de un archivo, en orden de aparición, uno por nombre (o por color)."""
    texto = leer(archivo)
    propias = {m.group(1) for m in DECLARA.finditer(texto)}
    propias |= {m.group(1) for m in SETPROP.finditer(texto)}

    hallados, vistos, usadas_var, usadas_clase = [], set(), set(), set()
    for m in USA_VAR.finditer(texto):
        nombre = m.group(1)
        usadas_var.add(nombre)
        if nombre not in variables_kit and nombre not in propias and nombre not in vistos:
            vistos.add(nombre)
            hallados.append((m.start(), "variable", nombre, 1))
    for m in CLASE_HTML.finditer(texto):
        for clase in m.group(2).split():
            if not clase.startswith("k-"):
                continue
            usadas_clase.add(clase)
            if clase not in clases_kit and clase not in vistos:
                vistos.add(clase)
                hallados.append((m.start(), "clase", clase, 1))

    colores = {}
    for m in HEX.finditer(texto):
        anotar_color(colores, m.start(), hex_normal("#" + m.group(1)))
    for m in FUNCION.finditer(texto):
        anotar_color(colores, m.start(), m.group(1) + "(")
    for m in NOMBRE.finditer(texto):
        anotar_color(colores, m.start(), m.group(2))
    for nombre, (pos, veces) in colores.items():
        hallados.append((pos, "color", nombre, veces))

    problemas = []
    for _, tipo, nombre, veces in sorted(hallados):
        if tipo == "color":
            sugerencia = sugerir_color(nombre, variables_kit)
        else:
            candidatos = variables_kit if tipo == "variable" else clases_kit
            sugerencia = sugerir(nombre, candidatos)
        problemas.append({
            "archivo": archivo.name,
            "tipo": tipo,
            "nombre": nombre,
            "sugerencia": sugerencia,
            "veces": veces,
        })
    return problemas, usadas_var & variables_kit.keys(), usadas_clase & clases_kit


def texto_problema(p):
    if p["tipo"] == "color":
        cuanto = "1 vez" if p["veces"] == 1 else f"{p['veces']} veces"
        cola = f"usar {p['sugerencia']}" if p["sugerencia"] else "no es un color del kit"
        return f"{p['archivo']}: color escrito a mano {p['nombre']} ({cuanto}): {cola}"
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
