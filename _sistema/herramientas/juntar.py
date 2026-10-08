"""S-111: las medidas de varias referencias de estilo en un solo medidas.json.

Uso: python juntar.py <medidas.json> <carpeta de referencia> [<carpeta> ...]
"""

import json
import re
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")

REQUERIDOS = [("analisis/reference-technical.json", "A02"), ("analisis/eventos/eventos.json", "A04"),
              ("analisis/audio/voz.json", "A05"), ("analisis/audio/musica.json", "A05"),
              ("analisis/audio/sfx/sfx.json", "A05"), ("analisis/narrativa/densidad.json", "A06")]
GRUPOS = [("sonido", "analisis/audio/_exploracion/sfx_clasificados.tsv"),
          ("visual", "analisis/_exploracion/suaves_clasificados.tsv"),
          ("transicion", "analisis/_exploracion/eventos_clasificados.tsv")]
# S-124: con encabezado, la clase se lee por el nombre de su columna; sin
# encabezado, por la posición de siempre (`-1` = última).
COLUMNAS = {"sonido": ("clase", -1), "visual": ("clase", -1), "transicion": ("transicion", 5)}
CODIGO = re.compile(r"^[A-Z][A-Z0-9_]+$")
# S-121: las medidas de color de la persona (color.py --medir), al final de la tabla.
COLOR = ("luma_media", "contraste", "saturacion", "temperatura", "tinte", "vineta")


def dato(obj, *claves):
    for c in claves:
        if not isinstance(obj, dict) or c not in obj:
            return None
        obj = obj[c]
    return obj


def r3(x):
    return None if x is None else round(x, 3)


def mediana(vals):
    vals = sorted(vals)
    if not vals:
        return None
    m = len(vals) // 2
    return vals[m] if len(vals) % 2 else (vals[m - 1] + vals[m]) / 2


def por_minuto(dur, valor, factor):
    return None if dur is None or valor is None else valor / dur * factor


def leer_tsv(ruta, columna, indice):
    """S-124: (clases, descartados, sin_columna) de un TSV clasificado.

    Con encabezado (primera celda `n`) lee por el nombre de la columna; si
    falta esa columna, el archivo vale cero clases. Sin encabezado, por
    `indice` (`-1` = última columna). Solo cuenta como clase un código
    (`CODIGO`); el resto se descarta.
    """
    p = Path(ruta)
    if not p.is_file():
        return {}, [], False
    conteo, descartes, primera = {}, [], True
    for linea in p.read_text(encoding="utf-8").splitlines():
        if not linea.strip():
            continue
        campos = linea.split("\t")
        if primera:
            primera = False
            if campos[0].strip() == "n":
                enc = [c.strip() for c in campos]
                if columna not in enc:
                    return {}, [], True
                indice = enc.index(columna)
                continue
        if indice >= 0:
            valor = campos[indice].strip() if len(campos) > indice else ""
        else:
            valor = campos[-1].strip()
        if CODIGO.match(valor):
            conteo[valor] = conteo.get(valor, 0) + 1
        else:
            descartes.append(valor)
    return conteo, descartes, False


def _bajo_la_voz(mu):
    tramos = dato(mu, "tramos")
    if not isinstance(tramos, list):
        return None
    return mediana([t["bajo_la_voz_db"] for t in tramos
                    if isinstance(t, dict) and t.get("bajo_la_voz_db") is not None])


def _ducking(mu):
    blv = dato(mu, "bajo_la_voz")
    return blv.get("ducking_db") if isinstance(blv, dict) else None


MEDIDAS = [
    ("ritmo.eventos_por_min", lambda d: dato(d["ev"], "resumen", "eventos_por_minuto")),
    ("ritmo.mediana_entre_eventos_s", lambda d: dato(d["ev"], "resumen", "mediana_entre_eventos_s")),
    ("ritmo.quieto_pct", lambda d: por_minuto(d["dur"], dato(d["ev"], "resumen", "s_quietos"), 100.0)),
    ("ritmo.cambios_por_min", lambda d: dato(d["de"], "global", "cambios_por_min")),
    ("ritmo.s_por_cambio", lambda d: dato(d["de"], "global", "s_por_cambio")),
    ("ritmo.palabras_por_plano", lambda d: dato(d["de"], "global", "palabras_por_plano")),
    ("ritmo.cambios_entre_oraciones_pct", lambda d: dato(d["de"], "global", "cambios_entre_oraciones_pct")),
    ("ritmo.cambios_en_enfasis_pct", lambda d: dato(d["de"], "global", "cambios_en_enfasis_pct")),
    ("habla.palabras_por_s", lambda d: dato(d["vz"], "habla", "palabras_por_s")),
    ("habla.tiempo_hablando_pct", lambda d: dato(d["vz"], "habla", "tiempo_hablando_pct")),
    ("habla.pausa_mediana_s", lambda d: dato(d["vz"], "pausas", "mediana_entre_palabras_s")),
    ("habla.pausa_p90_s", lambda d: dato(d["vz"], "pausas", "p90_entre_palabras_s")),
    ("habla.pausas_mas_03_por_min", lambda d: por_minuto(d["dur"], dato(d["vz"], "pausas", "n_mas_03"), 60.0)),
    ("voz.lufs", lambda d: dato(d["vz"], "voz", "integrado_lufs")),
    ("voz.lra", lambda d: dato(d["vz"], "voz", "rango_lra")),
    ("voz.sobre_fondo_db", lambda d: dato(d["vz"], "fondo", "voz_sobre_fondo_db")),
    ("efectos.por_min", lambda d: dato(d["de"], "global", "efectos_por_min")),
    ("efectos.detectados_por_min", lambda d: por_minuto(d["dur"], dato(d["sf"], "resumen", "n"), 60.0)),
    ("musica.cobertura", lambda d: dato(d["mu"], "cobertura")),
    ("musica.bajo_la_voz_db", lambda d: _bajo_la_voz(d["mu"])),
    ("musica.ducking_db", lambda d: _ducking(d["mu"])),
    ("musica.tempo_bpm", lambda d: dato(d["mu"], "tempo_bpm")),
    ("final.lufs", lambda d: dato(d["te"], "audio", "loudness", "integrado_lufs")),
]
# S-121: `analisis/color.json` (color.py --medir); sin archivo o con `medidas` null, null.
MEDIDAS += [(f"color.{m}", (lambda k: lambda d: dato(d.get("co"), "medidas", k))(m))
            for m in COLOR]


def num(x):
    return f"{x:.3f}".replace(".", ",")


def cargar(carpeta):
    faltan = [t for t in REQUERIDOS if not (carpeta / t[0]).is_file()]
    if faltan:
        return faltan, None
    raiz = carpeta / "analisis"

    def leer(rel):
        return json.loads((raiz / rel).read_text(encoding="utf-8"))

    d = {"te": leer("reference-technical.json"), "ev": leer("eventos/eventos.json"),
         "vz": leer("audio/voz.json"), "mu": leer("audio/musica.json"),
         "sf": leer("audio/sfx/sfx.json"), "de": leer("narrativa/densidad.json")}
    d["co"] = leer("color.json") if (raiz / "color.json").is_file() else None
    d["dur"] = dato(d["te"], "video", "duracion_s")
    return None, d


def clases_de(carpeta, dur):
    """S-124: (clases por grupo, descartados por grupo, sin-columna por grupo)."""
    salida, descartes, sin_col = {}, {}, {}
    for grupo, rel in GRUPOS:
        columna, indice = COLUMNAS[grupo]
        conteo, desc, sin = leer_tsv(carpeta / rel, columna, indice)
        salida[grupo] = {cl: por_minuto(dur, n, 60.0) for cl, n in conteo.items()}
        descartes[grupo], sin_col[grupo] = desc, sin
    return salida, descartes, sin_col


def avisos_de(por_ref):
    """S-124: los avisos de las clases, por referencia y en su orden."""
    avisos = []
    for id_, _, descartes, sin_col in por_ref:
        for grupo, rel in GRUPOS:
            if sin_col[grupo]:
                avisos.append(f"{id_}: {Path(rel).name} sin columna {COLUMNAS[grupo][0]}")
        for grupo, _ in GRUPOS:
            if descartes[grupo]:
                ej = ", ".join(v or "(vacío)" for v in descartes[grupo][:3])
                avisos.append(f"{id_}: {grupo}: {len(descartes[grupo])} valores que no son código"
                              f" (ej.: {ej})")
    return avisos


def voto_musica(carpeta, d):
    ing = carpeta / "ingesta.json"
    if ing.is_file():
        v = dato(json.loads(ing.read_text(encoding="utf-8")), "musica_declarada")
        if isinstance(v, str) and v.strip().lower() in ("si", "no"):
            return v.strip().lower() == "si", "declarada"
    return bool(dato(d["mu"], "hay_musica")), "medida"


def main(argv):
    if len(argv) < 3:
        print("uso: juntar.py <medidas.json> <carpeta> [<carpeta> ...]", file=sys.stderr)
        return 2
    salida, carpetas = Path(argv[1]), [Path(a) for a in argv[2:]]
    if any(not c.is_dir() for c in carpetas):
        print("carpeta inexistente", file=sys.stderr)
        return 2

    refs, datos, faltas = [], [], []
    for c in carpetas:
        refs.append(c.name if c.name not in refs else f"{c.name} ({len(refs)})")
        try:
            falta, d = cargar(c)
        except (json.JSONDecodeError, UnicodeDecodeError, OSError) as e:
            print(f"{c.name}: JSON roto ({e})", file=sys.stderr)
            return 2
        if falta:
            faltas += [(refs[-1], rel, etapa) for rel, etapa in falta]
        datos.append(d)
    if faltas:
        for id_, rel, etapa in faltas:
            print(f"{id_}: falta {rel} ({etapa})")
        return 1

    n = len(refs)
    metricas = {}
    for nombre, fn in MEDIDAS:
        vals = {}
        for id_, d in zip(refs, datos):
            try:
                vals[id_] = r3(fn(d))
            except (TypeError, KeyError):
                vals[id_] = None
        nn = [v for v in vals.values() if v is not None]
        metricas[nombre] = {"valores": vals, "n": len(nn), "min": min(nn) if nn else None,
                            "max": max(nn) if nn else None, "mediana": r3(mediana(nn))}

    por_ref = [(id_,) + clases_de(c, d["dur"]) for id_, c, d in zip(refs, carpetas, datos)]
    avisos = avisos_de(por_ref)
    clases = {}
    for grupo, _ in GRUPOS:
        clases[grupo] = {}
        for clase in sorted({cl for _, g, _, _ in por_ref for cl in g[grupo]}):
            pm = {id_: r3(g[grupo].get(clase, 0.0)) for id_, g, _, _ in por_ref}
            vals = list(pm.values())
            clases[grupo][clase] = {
                "por_min": pm,
                "presente_en": sum(1 for _, g, _, _ in por_ref if g[grupo].get(clase)),
                "min": min(vals), "max": max(vals), "mediana": r3(mediana(vals))}

    votos, fuentes = {}, {}
    for id_, c, d in zip(refs, carpetas, datos):
        votos[id_], fuentes[id_] = voto_musica(c, d)
    si, no = [i for i in refs if votos[i]], [i for i in refs if not votos[i]]
    hay = True if len(si) > len(no) else False if len(no) > len(si) else "empate"

    contras = []
    if si and no:
        contras.append(f"musica: {', '.join(si)} si; {', '.join(no)} no")
    for nombre, _ in MEDIDAS:
        mn, mx = metricas[nombre]["min"], metricas[nombre]["max"]
        if mn is not None and mn > 0 and mx > 2 * mn:
            contras.append(f"{nombre}: varía mucho ({mn}–{mx})")
    for grupo, _ in GRUPOS:
        for clase, v in clases[grupo].items():
            if 0 < v["presente_en"] < n:
                contras.append(f"{grupo} {clase}: solo en {v['presente_en']} de {n} referencias")

    salida.write_text(json.dumps({
        "referencias": refs,
        "duracion_s": {id_: r3(d["dur"]) for id_, d in zip(refs, datos)},
        "metricas": metricas, "clases": clases,
        "musica": {"votos": votos, "fuente": fuentes, "hay": hay},
        "contradicciones": contras, "avisos": avisos}, ensure_ascii=False, indent=2),
        encoding="utf-8")

    for nombre, _ in MEDIDAS:
        m = metricas[nombre]
        if m["n"] == 0:
            print(f"{nombre} sin dato")
        else:
            print(f"{nombre} {num(m['min'])}–{num(m['max'])} · mediana {num(m['mediana'])} · {m['n']} refs")
    for grupo, _ in GRUPOS:
        for clase, v in clases[grupo].items():
            print(f"{grupo} {clase} {num(v['min'])}–{num(v['max'])}/min · en {v['presente_en']} de {n}")
    for c in contras:
        print(f"! {c}")
    for a in avisos:
        print(f"AVISO {a}")
    print(f"OK {n} referencias")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
