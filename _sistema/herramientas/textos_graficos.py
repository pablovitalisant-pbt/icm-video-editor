"""textos_graficos.py (S-132): ningun texto de los graficos repite el subtitulo de su tramo.

Compara `graficos/textos.json` con las palabras de `graficos/subtitulos.json` del tramo.
"""

import argparse
import json
import re
import sys
import unicodedata
from pathlib import Path

MARGEN, MAX_COMUN = 0.5, 0.5
SIGNOS = re.compile(r"[^a-z0-9ñ]+")
# Palabras sin contenido (articulos, preposiciones, conjunciones, pronombres): no cuentan.
VACIAS = frozenset((
    "el la los las un una unos unas de del al a en con por para y o u que se lo le les"
    " mi tu su sus es son como pero mas muy ya no si").split())


def error(motivo):
    print(f"ERROR: {motivo}")
    return 2


def normalizar(texto):
    """Minusculas, sin tildes (la enie se conserva) ni signos; tokens por espacios."""
    t = unicodedata.normalize("NFD", texto.lower().replace("ñ", "\x00"))
    t = "".join(c for c in t if not unicodedata.combining(c)).replace("\x00", "ñ")
    return SIGNOS.sub(" ", t).split()


def leer_json(ruta, que):
    if not Path(ruta).is_file():
        raise ValueError(f"no está {que}: {ruta}")
    try:
        return json.loads(Path(ruta).read_text(encoding="utf-8"))
    except Exception as e:
        raise ValueError(f"{que} roto ({ruta}): {e}")


def revisar(items):
    for n, x in enumerate(items, 1):
        for clave in ("desde_s", "hasta_s", "texto"):
            if not isinstance(x, dict) or clave not in x:
                raise ValueError(f"textos.json: el texto {n} no trae {clave}")
        if x["hasta_s"] < x["desde_s"]:
            raise ValueError(f"textos.json: el texto {n} termina antes de empezar")


def comparar(x, bloques, margen, max_comun):
    lo, hi = x["desde_s"] - margen, x["hasta_s"] + margen
    del_sub = set()
    for b in bloques:
        for p in b.get("palabras") or []:
            if p["hasta_s"] >= lo and p["desde_s"] <= hi:
                del_sub.update(normalizar(p.get("texto", "")))
    con = [w for w in normalizar(x["texto"]) if w not in VACIAS]
    if not con:
        return 0.0, False, []
    repetidas = [w for w in dict.fromkeys(con) if w in del_sub]
    comun = sum(1 for w in con if w in del_sub) / len(con)
    return comun, comun > max_comun, repetidas


def main(argv=None):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    ap = argparse.ArgumentParser(
        description="ningun texto de los graficos repite el subtitulo de su tramo")
    ap.add_argument("textos", metavar="textos.json")
    ap.add_argument("subtitulos", metavar="subtitulos.json")
    ap.add_argument("salida", metavar="salida.json")
    ap.add_argument("--margen", type=float, default=MARGEN)
    ap.add_argument("--max_comun", type=float, default=MAX_COMUN)
    a = ap.parse_args(sys.argv[1:] if argv is None else argv)
    try:
        items = leer_json(a.textos, "textos.json").get("textos") or []
        subtitulos = leer_json(a.subtitulos, "subtitulos.json")
        revisar(items)
    except ValueError as e:
        return error(str(e))

    activo = subtitulos.get("activo", True)
    bloques = (subtitulos.get("bloques") or []) if activo else []
    salida, repetidos = [], 0
    for x in items:
        comun, repite, repetidas = (comparar(x, bloques, a.margen, a.max_comun) if activo
                                    else (0.0, False, []))
        if repite:
            repetidos += 1
            print(f"REPITE {x.get('grafico') or '-'} {x['desde_s']}-{x['hasta_s']} s: "
                  f"\"{x['texto']}\" ({comun:.0%} del subtítulo: {', '.join(repetidas)})")
        salida.append({**x, "comun": round(comun, 4), "repite": repite,
                       "palabras_repetidas": repetidas})

    p = Path(a.salida)
    try:
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps({"textos": salida, "repetidos": repetidos},
                                ensure_ascii=False, indent=2), encoding="utf-8")
    except OSError as e:
        return error(str(e))
    print(f"OK {len(salida)} textos, {repetidos} repiten")
    return 1 if repetidos else 0

if __name__ == "__main__":
    sys.exit(main())
