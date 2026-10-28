"""Tiempos de un video sin voz: el texto en pantalla narra (A-052). Toma el script-lock
con bloques (un plano de un clip y sus golpes de texto) y escribe `cortes.json` con la
misma forma que `cortes.py`: cada palabra del texto ocupa el lugar de una palabra dicha,
así `armar_plan.py`, `momentos_graficos.py` y los controles de lectura no cambian.
Uso: python cortes_texto.py <script-lock.json> <salida.json>
     [--cps 17] [--min 0.8333] [--fps 30]"""

import argparse
import json
import math
import subprocess
import sys
from pathlib import Path


def _cuadros(segundos, fps):
    """El borde en cuadros enteros (redondeo hacia arriba en el medio cuadro)."""
    return int(math.floor(segundos * fps + 0.5))


def _duracion(clip):
    """Duración del contenedor según ffprobe; None si no se pudo leer."""
    orden = ["ffprobe", "-v", "error", "-show_entries", "format=duration",
             "-of", "default=nw=1:nk=1", str(clip)]
    try:
        proceso = subprocess.run(orden, capture_output=True)
    except OSError:
        return None
    if proceso.returncode != 0:
        return None
    try:
        return float(proceso.stdout.decode("utf-8", "replace").strip())
    except ValueError:
        return None


def _coma(valor):
    """7.2 → '7,2' (el mensaje de error, como lo lee Pablo)."""
    return f"{valor:.1f}".replace(".", ",")


def _golpes(textos, minimo, cps, fps, cuadros_bloque):
    """Los bordes de cada golpe, en cuadros desde el comienzo del bloque. La lectura se
    redondea hacia ARRIBA: nunca queda menos tiempo que el texto (si no, el cps pasa del
    tope). El último golpe llega al fin del bloque, que es el fin del plano."""
    bordes, inicio = [], 0
    for texto in textos:
        lectura = max(minimo, len(texto) / cps)
        bordes.append(min(inicio + int(math.ceil(lectura * fps - 1e-9)), cuadros_bloque))
        inicio = bordes[-1]
    return bordes


def _revisar(datos, fps, cps, minimo):
    """Los bloques validados y TODOS los errores juntos, sin cortar."""
    errores = []
    if datos.get("narracion") != "texto":
        errores.append(f"narracion no es 'texto': {datos.get('narracion')!r}")
    bloques = datos.get("bloques")
    if not isinstance(bloques, list) or not bloques:
        return [], errores + ["el script-lock no tiene 'bloques'"]

    validos, duraciones = [], {}
    for b in bloques:
        n = b.get("n") if isinstance(b, dict) else None
        try:
            desde, hasta = float(b["desde"]), float(b["hasta"])
            clip = str(b["clip"])
            crudos = b.get("golpes")
        except (KeyError, TypeError, ValueError):
            errores.append(f"bloque {n}: mal armado: {b!r}")
            continue

        del_bloque = []
        if not Path(clip).is_file():
            del_bloque.append(f"bloque {n}: no existe el clip: {clip}")
        elif hasta > desde:
            if clip not in duraciones:
                duraciones[clip] = _duracion(clip)
            dur = duraciones[clip]
            if dur is None:
                del_bloque.append(f"bloque {n}: no se pudo leer la duración de {clip}")
            elif hasta > dur + 1.0 / fps:
                del_bloque.append(f"bloque {n}: 'hasta' ({hasta:g} s) pasa la duración "
                                  f"del clip ({dur:.3f} s)")

        if hasta <= desde:
            del_bloque.append(f"bloque {n}: 'hasta' ({hasta:g}) no es mayor que "
                              f"'desde' ({desde:g})")
        if not isinstance(crudos, list) or not crudos:
            del_bloque.append(f"bloque {n}: sin golpes de texto")

        textos = []
        for i, golpe in enumerate(crudos or [], 1):
            texto = golpe.get("texto") if isinstance(golpe, dict) else None
            if not isinstance(texto, str) or not texto.strip():
                del_bloque.append(f"bloque {n}: golpe {i} sin texto")
            else:
                textos.append(texto)

        plano = hasta - desde
        necesidad = sum(max(minimo, len(t) / cps) for t in textos)
        if textos and hasta > desde and necesidad > plano + 1e-9:
            del_bloque.append(f"bloque {n}: el texto necesita {_coma(necesidad)} s y el "
                              f"plano dura {_coma(plano)} s: alarga el plano o acorta el texto")

        errores += del_bloque
        if not del_bloque:
            validos.append({"n": n, "clip": clip, "desde": desde, "hasta": hasta,
                            "planos": textos})
    return validos, errores


def armar(datos, fps, cps, minimo):
    """(resultado, errores). El resultado tiene la forma de `cortes.py`."""
    bloques, errores = _revisar(datos, fps, cps, minimo)
    if errores:
        return None, errores

    segmentos, golpes, palabras = [], [], []
    inicio_c = 0
    for b in bloques:
        cuadros_bloque = _cuadros(b["hasta"] - b["desde"], fps)
        fin_c = inicio_c + cuadros_bloque
        segmentos.append({
            "archivo": b["clip"], "raw_desde": round(b["desde"], 3),
            "raw_hasta": round(b["desde"] + cuadros_bloque / fps, 3),
            "montaje_desde": round(inicio_c / fps, 3),
            "montaje_hasta": round(fin_c / fps, 3),
            "tramo": b["n"],
            "corte_antes": "inicio" if not segmentos else "entre_tramos"})

        bordes = _golpes(b["planos"], minimo, cps, fps, cuadros_bloque)
        previo = 0
        for i, texto in enumerate(b["planos"], 1):
            ini_h = inicio_c + previo
            fin_h = fin_c if i == len(b["planos"]) else inicio_c + bordes[i - 1]
            previo = bordes[i - 1]
            montaje_de = round(ini_h / fps, 3)
            montaje_ha = round(fin_h / fps, 3)
            raw_de = round(b["desde"] + (ini_h - inicio_c) / fps, 3)
            raw_ha = round(b["desde"] + (fin_h - inicio_c) / fps, 3)
            golpes.append({"tramo": b["n"], "i": i, "texto": texto,
                           "caracteres": len(texto), "montaje_desde": montaje_de,
                           "montaje_hasta": montaje_ha,
                           "cps": round(len(texto) / ((fin_h - ini_h) / fps), 3)})
            for parte in texto.split():
                palabras.append({"texto": parte, "raw_inicio": raw_de,
                                 "raw_fin": raw_ha, "montaje_inicio": montaje_de,
                                 "montaje_fin": montaje_ha, "tramo": b["n"],
                                 "golpe": i})
        inicio_c = fin_c

    duracion = round(inicio_c / fps, 3)
    return {
        "narracion": "texto", "segmentos": segmentos, "palabras": palabras,
        "golpes": golpes,
        "resumen": {"bloques": len(segmentos), "golpes": len(golpes),
                    "palabras": len(palabras), "duracion_s": duracion,
                    "cps_max": max((g["cps"] for g in golpes), default=0.0)},
        "avisos": []}, []


def main(argv=None):
    p = argparse.ArgumentParser(description="Tiempos de un video sin voz, desde su texto.")
    p.add_argument("script")
    p.add_argument("salida")
    p.add_argument("--cps", type=float, default=17.0)
    p.add_argument("--min", type=float, default=5 / 6)
    p.add_argument("--fps", type=float, default=30.0)
    args = p.parse_args(argv)

    try:
        datos = json.loads(Path(args.script).read_text(encoding="utf-8"))
        if not isinstance(datos, dict):
            raise ValueError("no es un objeto JSON")
    except (OSError, ValueError) as exc:
        print(f"ERROR: no se pudo leer el script-lock: {args.script}: {exc}",
              file=sys.stderr)
        return 1

    resultado, errores = armar(datos, args.fps, args.cps, args.min)
    if errores:
        for error in errores:
            print(f"ERROR: {error}", file=sys.stderr)
        return 1

    salida = Path(args.salida)
    salida.parent.mkdir(parents=True, exist_ok=True)
    salida.write_text(json.dumps(resultado, indent=2, ensure_ascii=False) + "\n",
                      encoding="utf-8")
    resumen = resultado["resumen"]
    print(f"OK {args.salida} {resumen['bloques']} bloques {resumen['golpes']} golpes "
          f"{resumen['duracion_s']} s")
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    sys.exit(main())
