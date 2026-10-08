"""subtitulos.py (S-114): arma los bloques de subtitulos de un video, con sus tiempos.

Parte las palabras de `cortes.json` (en segundos del montaje) en bloques segun
`formatos.<formato>.subtitulos` de `style-system.json` y deja `graficos/subtitulos.json`.
"""

import json
import sys
from pathlib import Path

POR_DEFECTO = {
    "activo": True,
    "palabras_max": 3,
    "caracteres_max": 22,
    "pausa_corte_s": 0.35,
    "mayusculas": False,
    "quitar_puntuacion": False,
    "sostener_s": 0.3,
}

SIN_PUNTUACION = ".,;:…"
CORTA = ".?!…"


def error(motivo):
    print(f"ERROR: {motivo}")
    return 2


def limpiar(texto, sub):
    t = texto.strip()
    if sub.get("quitar_puntuacion"):
        while t and t[-1] in SIN_PUNTUACION:
            t = t[:-1].rstrip()
    if sub.get("mayusculas"):
        t = t.upper()
    return t


def leer_json(ruta, que):
    p = Path(ruta)
    if not p.is_file():
        raise ValueError(f"no está {que}: {ruta}")
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except Exception as e:
        raise ValueError(f"{que} roto ({ruta}): {e}")


def armar_bloques(palabras, sub, aislar):
    """Recorre las palabras (saltando las que no traen tiempos) y arma los bloques."""
    limpias = []
    for i, p in enumerate(palabras):
        if "montaje_inicio" not in p or "montaje_fin" not in p:
            continue
        limpias.append({"i": i, "raw": p["texto"], "texto": limpiar(p["texto"], sub),
                        "ini": p["montaje_inicio"], "fin": p["montaje_fin"]})

    pmax = sub.get("palabras_max", 3)
    cmax = sub.get("caracteres_max", 22)
    pausa = sub.get("pausa_corte_s", 0.35)
    bloques, actual = [], []
    for j, w in enumerate(limpias):
        antes = limpias[j - 1] if j else None
        if actual:
            largo = len(" ".join(x["texto"] for x in actual) + " " + w["texto"])
            corta = (len(actual) >= pmax or largo > cmax
                     or w["ini"] - antes["fin"] > pausa
                     or antes["raw"].strip().endswith(tuple(CORTA))
                     or w["i"] in aislar or antes["i"] in aislar)
            if corta:
                bloques.append(actual)
                actual = []
        actual.append(w)
    if actual:
        bloques.append(actual)
    return bloques


def tiempos(bloques, sub, D, resaltar=frozenset()):
    pausa = sub.get("pausa_corte_s", 0.35)
    sostener = sub.get("sostener_s", 0.3)
    salida = []
    for n, grupo in enumerate(bloques):
        desde = grupo[0]["ini"]
        ult = grupo[-1]["fin"]
        sig = bloques[n + 1][0]["ini"] if n + 1 < len(bloques) else None
        if sig is not None and sig - ult <= pausa:
            hasta = sig
        else:
            hasta = ult + sostener
            if sig is not None:
                hasta = min(hasta, sig)
            hasta = min(hasta, D)
        salida.append({
            "n": n + 1,
            "desde_s": round(desde, 3),
            "hasta_s": round(hasta, 3),
            "texto": " ".join(x["texto"] for x in grupo),
            "palabras": [{**{"i": x["i"], "texto": x["texto"], "desde_s": round(x["ini"], 3),
                             "hasta_s": round(x["fin"], 3)},
                          **({"fuerte": True} if x["i"] in resaltar else {})}
                         for x in grupo],
        })
    return salida


def indices(txt, nombre, palabras, con_tiempos=False):
    """Los índices de una lista `i,i,...`; error si no existen o (opcional) no traen tiempos."""
    salida = set()
    for trozo in txt.split(","):
        trozo = trozo.strip()
        try:
            idx = int(trozo)
        except ValueError:
            raise ValueError(f"{nombre}: {trozo!r} no es un índice")
        if idx < 0 or idx >= len(palabras):
            raise ValueError(f"{nombre}: {idx} no es un índice válido")
        if con_tiempos and ("montaje_inicio" not in palabras[idx]
                            or "montaje_fin" not in palabras[idx]):
            raise ValueError(f"{nombre}: {idx} es una palabra sin tiempos")
        salida.add(idx)
    return salida


def main(argv=None):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    argv = list(sys.argv[1:] if argv is None else argv)
    aislar_txt = None
    resaltar_txt = None
    args = []
    k = 0
    while k < len(argv):
        if argv[k] == "--aislar":
            if k + 1 >= len(argv):
                return error("--aislar sin valor")
            aislar_txt = argv[k + 1]
            k += 2
            continue
        if argv[k] == "--resaltar":
            if k + 1 >= len(argv):
                return error("--resaltar sin valor")
            resaltar_txt = argv[k + 1]
            k += 2
            continue
        args.append(argv[k])
        k += 1
    if len(args) != 4:
        return error("uso: subtitulos.py <cortes.json> <style-system.json> "
                     "<formato> <subtitulos.json> [--aislar <i,i,...>] "
                     "[--resaltar <i,i,...>]")
    ruta_cortes, ruta_estilo, formato, ruta_salida = args

    try:
        cortes = leer_json(ruta_cortes, "cortes.json")
        estilo = leer_json(ruta_estilo, "style-system.json")
    except ValueError as e:
        return error(str(e))

    palabras = cortes.get("palabras") or []
    segmentos = cortes.get("segmentos") or []
    D = segmentos[-1]["montaje_hasta"] if segmentos else 0.0

    formatos = estilo.get("formatos") or {}
    if formato not in formatos:
        return error(f"el formato {formato!r} no está en formatos")
    sub = (formatos[formato] or {}).get("subtitulos") or {}
    if "subtitulos" not in (formatos[formato] or {}):
        estilo_copia = {}
    else:
        estilo_copia = dict(sub)

    try:
        aislar = indices(aislar_txt, "--aislar", palabras) if aislar_txt is not None else set()
        resaltar = (indices(resaltar_txt, "--resaltar", palabras, True)
                    if resaltar_txt is not None else set())
    except ValueError as e:
        return error(str(e))

    if not sub.get("activo", True):
        dato = {"activo": False, "formato": formato, "estilo": estilo_copia, "bloques": []}
        try:
            escribir(ruta_salida, dato)
        except OSError as e:
            return error(str(e))
        print("OK sin subtítulos")
        return 0

    bloques = tiempos(armar_bloques(palabras, sub, aislar), sub, D, resaltar)
    dato = {"activo": True, "formato": formato, "estilo": estilo_copia, "bloques": bloques}
    try:
        escribir(ruta_salida, dato)
    except OSError as e:
        return error(str(e))

    total_pal = sum(len(b["palabras"]) for b in bloques)
    promedio = total_pal / len(bloques) if bloques else 0.0
    extra = f" · {len(resaltar)} fuertes" if resaltar_txt is not None else ""
    print(f"OK {len(bloques)} bloques · {total_pal} palabras · {promedio:.1f} "
          "palabras por bloque de promedio" + extra)
    return 0


def escribir(ruta, dato):
    p = Path(ruta)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(dato, ensure_ascii=False, indent=2), encoding="utf-8")


if __name__ == "__main__":
    sys.exit(main())
