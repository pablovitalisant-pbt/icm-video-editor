"""momentos_graficos.py (S-108) — los momentos con gráfico de un video, resueltos a segundos.

De la clave `grafico` de cada momento de `visual-moments.json` arma `paquetes.json`: en qué
segundo del video entra y sale cada gráfico, en qué segundo cae cada golpe (el ancla resuelta
contra los tiempos reales con el `Resolutor` de `armar_plan.py`) y qué palabras se dicen
dentro de la ventana. Lo leen quien hace los gráficos (B10b) y la autoevaluación de B10c
(`autoeval.py` usa `duracion_s` y `id`/`desde_s`/`hasta_s`/`golpes[].t`).

Uso: python momentos_graficos.py <visual-moments.json> <cortes.json> <paquetes.json>
     python momentos_graficos.py --revisar <visual-moments.json> <cortes.json>
Los dos modos imprimen lo mismo; el normal escribe el archivo solo si no hay errores.
Sale 1 si el plan no cierra (y dice todos los problemas juntos) y 2 si falta un archivo o un
JSON. Las claves de la forma vieja (`forma`, `contenido`, `zona`, `pictograma`, `texto`) se
ignoran sin error.
"""

import argparse
import json
import sys
from pathlib import Path

from armar_plan import Resolutor

ADELANTO_S = -0.1
LIENZO = {"ancho": 1080, "alto": 1920, "fps": 30}
MIN_BRECHA_S = 0.3      # entre el fin de un gráfico y el comienzo del siguiente
TOL_S = 1e-6


class ErrorUso(Exception):
    """Un archivo que falta, un JSON roto o un dato que no está: código 2."""


def _num(v):
    return round(float(v), 3)


def _leer(ruta, que):
    if not Path(ruta).is_file():
        raise ErrorUso(f"no existe el archivo de {que}: {ruta}")
    try:
        return json.loads(Path(ruta).read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise ErrorUso(f"no se pudo leer {que}: {ruta}: {exc}") from exc


def _duracion(cortes):
    """El final del último segmento de `cortes.json`."""
    segmentos = cortes.get("segmentos")
    if not segmentos:
        raise ErrorUso("cortes.json no tiene 'segmentos'")
    return float(segmentos[-1]["montaje_hasta"])


def _ventanas(res, momentos, duracion):
    """`desde` y `hasta` de cada momento, como los resuelve `armar_plan.py`."""
    desde = [res.tiempo(m["desde"], f"momento {m.get('n', i + 1)}", 0.0, "desde")
             if m.get("desde") is not None else 0.0 for i, m in enumerate(momentos)]
    hasta = []
    for i, m in enumerate(momentos):
        if m.get("hasta") is not None:
            hasta.append(res.tiempo(m["hasta"], f"momento {m.get('n', i + 1)}", desde[i],
                                    "hasta"))
        else:
            hasta.append(desde[i + 1] if i + 1 < len(momentos) else duracion)
    return desde, hasta


def _palabras_dentro(palabras, desde, hasta):
    """Las palabras de `cortes.json` que caen en la ventana, por su segundo de montaje."""
    dentro = sorted((p for p in palabras if desde <= p.get("montaje_inicio", -1e9) <= hasta),
                    key=lambda p: p.get("montaje_inicio", 0.0))
    return [{"texto": p.get("texto"), "inicio": _num(p.get("montaje_inicio", 0.0)),
             "fin": _num(p.get("montaje_fin", p.get("montaje_inicio", 0.0)))}
            for p in dentro]


def _golpes(res, g, gid, desde, hasta, errores):
    """Cada golpe con su segundo del video (absoluto, no relativo a la ventana)."""
    crudos = []
    for k, go in enumerate(g.get("golpes") or []):
        en = go.get("en")
        t = res.tiempo(en, f"gráfico {gid} golpe {k + 1}", desde, "en")
        if t < desde - TOL_S or t > hasta + TOL_S:
            errores.append(f"gráfico {gid}: el golpe {k + 1} ({t:.2f} s) cae fuera de la "
                           f"ventana del momento ({desde:.2f}-{hasta:.2f} s)")
        crudos.append((_num(t), en.get("palabra") if isinstance(en, dict) else None,
                       go.get("que", "")))
    crudos.sort(key=lambda x: x[0])
    return [{"n": i, "t": t, "palabra": palabra, "que": que}
            for i, (t, palabra, que) in enumerate(crudos, start=1)]


def _armar(datos, cortes):
    """El paquete resuelto y TODOS los problemas, sin lanzar."""
    momentos = datos.get("momentos")
    if not isinstance(momentos, list):
        raise ErrorUso("visual-moments.json no tiene 'momentos'")
    duracion = _duracion(cortes)
    palabras = cortes.get("palabras") or []
    res = Resolutor(palabras, float(datos.get("adelanto", ADELANTO_S)))
    desde_m, hasta_m = _ventanas(res, momentos, duracion)

    errores, graficos, orden = [], [], 0
    for i, m in enumerate(momentos):
        g = m.get("grafico")
        if not g:
            continue
        orden += 1
        gid = f"g{orden:02d}"
        desde, hasta = desde_m[i], hasta_m[i]
        if not g.get("idea"):
            errores.append(f"gráfico {gid}: falta 'idea'")
        if not g.get("funcion_grafico"):
            errores.append(f"gráfico {gid}: falta 'funcion_grafico'")
        if not g.get("golpes"):
            errores.append(f"gráfico {gid}: falta al menos un golpe")
        graficos.append({
            "id": gid, "momento": m.get("n", i + 1), "funcion": m.get("funcion", ""),
            "funcion_grafico": g.get("funcion_grafico", ""), "idea": g.get("idea", ""),
            "texto_hablado": m.get("texto_hablado", ""),
            "desde_s": _num(desde), "hasta_s": _num(hasta), "duracion_s": _num(hasta - desde),
            "golpes": _golpes(res, g, gid, desde, hasta, errores),
            "palabras": _palabras_dentro(palabras, desde, hasta)})

    graficos.sort(key=lambda g: g["desde_s"])
    for a, b in zip(graficos, graficos[1:]):
        brecha = b["desde_s"] - a["hasta_s"]
        if brecha < -TOL_S:
            errores.append(f"gráfico {b['id']}: se pisa con el {a['id']} "
                           f"({b['desde_s']:g} < {a['hasta_s']:g})")
        elif brecha < MIN_BRECHA_S:
            errores.append(f"gráfico {b['id']}: quedan {brecha:.2f} s desde el fin del "
                           f"{a['id']} ({a['hasta_s']:.2f} s) hasta su comienzo "
                           f"({b['desde_s']:.2f} s; mínimo {MIN_BRECHA_S:g} s)")

    # S-154: el b-roll de cada momento (A-050); un gráfico pegado o pisado es error.
    broll = []
    for i, m in enumerate(momentos):
        b = m.get("broll")
        if not b or not isinstance(b, dict):
            continue
        desde = res.tiempo(b["desde"], f"b-roll del momento {m.get('n', i + 1)}",
                           desde_m[i], "desde") if b.get("desde") is not None else desde_m[i]
        hasta = res.tiempo(b["hasta"], f"b-roll del momento {m.get('n', i + 1)}",
                           desde_m[i], "hasta") if b.get("hasta") is not None else hasta_m[i]
        broll.append({"momento": m.get("n", i + 1), "desde_s": _num(desde),
                      "hasta_s": _num(hasta), "que": b.get("que", "")})
    for k, b in enumerate(broll, start=1):
        for g in graficos:
            if b["desde_s"] >= g["desde_s"]:
                brecha, antes, ahora = b["desde_s"] - g["hasta_s"], g["id"], f"b-roll {k}"
            else:
                brecha, antes, ahora = g["desde_s"] - b["hasta_s"], f"b-roll {k}", g["id"]
            if brecha < -TOL_S:
                errores.append(f"{ahora}: se pisa con el {antes}")
            elif brecha < MIN_BRECHA_S:
                errores.append(f"{ahora}: quedan {brecha:.2f} s desde el fin del {antes} "
                               f"hasta su comienzo (mínimo {MIN_BRECHA_S:g} s)")
    errores += res.errores
    resuelto = {"video": datos.get("video"), "duracion_s": _num(duracion), "lienzo": LIENZO,
                "graficos": graficos, "broll": broll}
    return resuelto, errores


def _coma(t):
    return f"{t:.2f}".replace(".", ",")


def _lineas(resuelto):
    """Una línea por gráfico, igual en los dos modos."""
    lineas = []
    for g in resuelto["graficos"]:
        golpes = ", ".join(f"{go['palabra'] or '—'} {_coma(go['t'])}" for go in g["golpes"])
        lineas.append(f"{g['id']} {_coma(g['desde_s'])}–{_coma(g['hasta_s'])} {g['funcion']} · "
                      f"{g['funcion_grafico']} · {len(g['golpes'])} golpes: {golpes}")
    return lineas


def main(argv=None):
    p = argparse.ArgumentParser(
        description="Los momentos con gráfico de un video, resueltos a segundos (S-108).")
    p.add_argument("--revisar", action="store_true",
                   help="imprime el plan sin escribir el archivo")
    p.add_argument("archivos", nargs="+", metavar="ARCHIVO",
                   help="<visual-moments.json> <cortes.json> <paquetes.json> "
                        "(con --revisar: <visual-moments.json> <cortes.json>)")
    args = p.parse_args(argv)
    esperados = 2 if args.revisar else 3
    if len(args.archivos) != esperados:
        uso = ("--revisar <visual-moments.json> <cortes.json>" if args.revisar
               else "<visual-moments.json> <cortes.json> <paquetes.json>")
        print(f"ERROR: se esperan {uso}", file=sys.stderr)
        return 2
    try:
        datos = _leer(args.archivos[0], "los momentos visuales")
        cortes = _leer(args.archivos[1], "los cortes")
        resuelto, errores = _armar(datos, cortes)
    except (ErrorUso, KeyError, TypeError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2
    for linea in _lineas(resuelto):
        print(linea)
    if errores:
        for error in errores:
            print(error)
        print(f"ERRORES: {len(errores)}")
        return 1
    if not args.revisar:
        salida = Path(args.archivos[2])
        salida.parent.mkdir(parents=True, exist_ok=True)
        salida.write_text(json.dumps(resuelto, indent=2, ensure_ascii=False) + "\n",
                          encoding="utf-8")
    print(f"OK {len(resuelto['graficos'])} gráficos")
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    sys.exit(main())
