"""variedad.py (S-144): marca los momentos que se ven iguales al anterior (misma persona en
caja y firma). Uso: variedad.py <control.json> <paquetes.json> <salida.json> [--iou] [--firma]
[--max_tipo]"""

import argparse
import json
import statistics
import sys
from pathlib import Path

CELDAS, COL, CANALES, HUECO_MIN = 60, 6, 3, 1.0

def _leer(ruta):
    if not Path(ruta).is_file():
        raise ValueError(f"no está el archivo {ruta}")
    return json.loads(Path(ruta).read_text(encoding="utf-8"))

def _momentos(paquetes):
    """Los gráficos y los huecos de 1 s o más, en orden de tiempo."""
    dur = float(paquetes["duracion_s"])
    graf = sorted(paquetes.get("graficos", []), key=lambda g: g["desde_s"])
    lista = [{"id": g["id"], "desde_s": float(g["desde_s"]), "hasta_s": float(g["hasta_s"])}
             for g in graf]
    huecos, prev = [], 0.0
    for g in graf:
        if float(g["desde_s"]) - prev >= HUECO_MIN:
            huecos.append((prev, float(g["desde_s"])))
        prev = float(g["hasta_s"])
    if dur - prev >= HUECO_MIN:
        huecos.append((prev, dur))
    for n, (d, h) in enumerate(huecos):
        lista.append({"id": "sin-grafico" if n == 0 else f"sin-grafico-{n + 1}",
                      "desde_s": d, "hasta_s": h})
    return sorted(lista, key=lambda m: (m["desde_s"], m["hasta_s"]))

def _en_momento(cuadros, m):
    return [c for c in cuadros if m["desde_s"] - 1e-9 <= c["t"] < m["hasta_s"] - 1e-9]

def _caja(f, t):
    """La caja `[x, y, w, h]` como la deja el control, o None. Otra forma: error (S-145)."""
    if f is None:
        return None
    if not (isinstance(f, list) and len(f) == 4):
        raise ValueError(f"caja con forma inesperada en t={t}")
    return [float(x) for x in f]

def _medir(cuadros):
    """El momento: la caja mediana de los cuadros con persona (o None si en la mitad o más no
    hay) y la firma media por celda. (None, None) si no tiene cuadros."""
    if not cuadros:
        return None, None
    con = [c for c in (_caja(c["caja"], c["t"]) for c in cuadros) if c is not None]
    caja = ([statistics.median(c[i] for c in con) for i in range(4)]
            if len(con) > len(cuadros) - len(con) else None)
    firma = [[sum(c["firma"][i][j] for c in cuadros) / len(cuadros)
              for j in range(CANALES)] for i in range(CELDAS)]
    return caja, firma

def _iou(a, b):
    if a is None and b is None:
        return 1.0
    if a is None or b is None:
        return 0.0
    ax0, ay0, aw, ah = a
    bx0, by0, bw, bh = b
    dx = min(ax0 + aw, bx0 + bw) - max(ax0, bx0)
    dy = min(ay0 + ah, by0 + bh) - max(ay0, by0)
    inter = max(0.0, dx) * max(0.0, dy)
    union = aw * ah + bw * bh - inter
    return inter / union if union > 0 else 0.0

def _dif(fa, fb):
    return sum(abs(fa[i][j] - fb[i][j]) for i in range(CELDAS) for j in range(CANALES)) / (CELDAS * CANALES)

def _espejo_caja(c):
    """La caja reflejada en horizontal (el mismo plano del otro lado, S-146)."""
    return None if c is None else [1.0 - c[0] - c[2], c[1], c[2], c[3]]

def _espejo_firma(f):
    """La firma con las 6 columnas al revés (S-146)."""
    return [f[(i // COL) * COL + (COL - 1 - i % COL)] for i in range(CELDAS)]

def _tipo(caja):
    """Tamaño + altura de la persona, sin importar el lado (S-146)."""
    if caja is None:
        return "sin-persona"
    _, y, w, h = caja
    area = w * h
    tam = "chica" if area < 0.30 else ("media" if area < 0.60 else "grande")
    centro = y + h / 2
    alt = "arriba" if centro < 0.40 else ("centro" if centro <= 0.60 else "abajo")
    return f"{tam}-{alt}"

def _monotono(tipos, n, max_tipo):
    """El tipo que se pasa de `max_tipo` de los momentos, o None (S-146)."""
    return next((t for t, c in sorted(tipos.items(), key=lambda kv: -kv[1]) if c > max_tipo * n), None)

def correr(control, paquetes, iou_umbral, firma_umbral):
    cuadros = control.get("cuadros")
    # S-155: los cuadros de b-roll van solo con t y broll; no traen caja/firma.
    if not isinstance(cuadros, list) or any(
            "caja" not in c or "firma" not in c for c in cuadros if not c.get("broll")):
        raise ValueError("vuelve a correr el control (falta caja/firma)")
    momentos, prev, tipos = [], None, {}           # prev: el último momento con cuadros
    for m in _momentos(paquetes):
        en_momento = _en_momento(cuadros, m)
        con_persona = [c for c in en_momento if not c.get("broll")]
        caja, firma = _medir(con_persona)
        tipo = _tipo(caja)
        # S-155: un momento cuyos cuadros son todos b-roll no cuenta (ni tipos ni MONOTONO).
        if not en_momento or con_persona:
            tipos[tipo] = tipos.get(tipo, 0) + 1
        fila = {"id": m["id"], "desde_s": m["desde_s"], "hasta_s": m["hasta_s"], "caja": caja,
                "tipo": tipo, "iou_con_anterior": None, "dif_con_anterior": None,
                "repite": None, "espejo": None}
        if firma is None:
            print(f"AVISO {m['id']} ({m['desde_s']}-{m['hasta_s']} s): sin cuadros, no se compara")
        elif prev is not None:
            iou_d, dif_d = _iou(caja, prev[0]), _dif(firma, prev[1])
            iou_e = _iou(caja, _espejo_caja(prev[0]))
            espejo = iou_e > iou_d                     # el más parecido de los dos (S-146)
            iou, dif = (iou_e, _dif(firma, _espejo_firma(prev[1]))) if espejo else (iou_d, dif_d)
            fila["iou_con_anterior"], fila["dif_con_anterior"] = round(iou, 4), round(dif, 4)
            fila["espejo"] = espejo
            fila["repite"] = iou >= iou_umbral and dif <= firma_umbral
        if firma is not None:
            prev = (caja, firma)
        momentos.append(fila)
    return {"momentos": momentos,
            "repetidos": sum(1 for f in momentos if f["repite"]),
            "distintos": sum(1 for f in momentos if f["repite"] is False),
            "tipos": tipos}

def main(argv=None):
    p = argparse.ArgumentParser(description="Marca los momentos que se ven iguales al anterior.")
    p.add_argument("control"); p.add_argument("paquetes"); p.add_argument("salida")
    p.add_argument("--iou", type=float, default=0.75); p.add_argument("--firma", type=float, default=18.0)
    p.add_argument("--max_tipo", type=float, default=0.5)
    a = p.parse_args(argv)
    try:
        datos = correr(_leer(a.control), _leer(a.paquetes), a.iou, a.firma)
    except ValueError as e:
        print(str(e), file=sys.stderr)
        return 2
    Path(a.salida).write_text(json.dumps(datos, ensure_ascii=False, indent=2), encoding="utf-8")
    anterior = None
    for f in datos["momentos"]:
        if f["repite"]:
            print(f"REPITE {f['id']} ({f['desde_s']}-{f['hasta_s']} s) se ve como {anterior}: "
                  f"persona en el mismo lugar y tamaño (iou {f['iou_con_anterior']:.2f}) y mismo "
                  f"cuadro (diferencia {f['dif_con_anterior']:.2f})"
                  + (" (en espejo)" if f["espejo"] else ""))
        anterior = f["id"]
    mono = _monotono(datos["tipos"], len(datos["momentos"]), a.max_tipo)
    if mono:
        ids = ", ".join(f["id"] for f in datos["momentos"] if f["tipo"] == mono)
        print(f"MONOTONO: {mono} en {datos['tipos'][mono]} de {len(datos['momentos'])} "
              f"momentos ({ids})")
    print(f"OK {len(datos['momentos'])} momentos, {datos['repetidos']} repiten")
    return 1 if (datos["repetidos"] or mono) else 0

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
