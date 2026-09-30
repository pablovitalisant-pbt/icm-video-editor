"""Medidas narrativas de un video por secciones (A06; v2 §8 paso 23 y §6 paso 7): palabras,
ritmo, cambios de imagen y efectos por sección, si los cambios caen entre oraciones o dentro
de una, y en palabras enfatizadas.
Uso: narrativa.py <secciones.json> <whisperx.json> <salida.json> [--eventos <carpeta>]
     [--suaves-tsv <tsv>] [--sfx <sfx.json>] [--sfx-tsv <tsv>] [--voz <voz.wav>]"""

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import soundfile as sf

CLASES_SUAVE_FUERA = ("SIN_EDICION", "MOV_3D", "DESCARTE_VOZ")
CLASES_EFECTO = ("GOLPE_GRAVE", "DROP_BOOM", "PING", "CLICK", "TICS_CONTADOR", "WHOOSH",
                 "RISER", "CIERRE")
TERMINALES = (".", "?", "!")
VENTANA_ANTES_S, VENTANA_DESPUES_S, PERCENTIL_ENFASIS = 0.2, 0.4, 80
PALABRA_EN_LIMITE = ("una palabra que empieza en fin_s cuenta en la seccion siguiente "
                     "(en la ultima, en la ultima)")

# Las reglas con las que se midió, para que el JSON se lea sin abrir el código (S-009).
CRITERIOS = {
    "suaves_excluidos": list(CLASES_SUAVE_FUERA),
    "efectos_incluidos": list(CLASES_EFECTO),
    "fin_de_oracion": list(TERMINALES),
    "enfasis_percentil": PERCENTIL_ENFASIS,
    "enfasis_ventana_s": [-VENTANA_ANTES_S, VENTANA_DESPUES_S],
    "palabra_en_limite": PALABRA_EN_LIMITE,
}


class ErrorNarrativa(Exception):
    """Falla esperada: se avisa por stderr, código 1 y NO se escribe el JSON."""


def _r2(v):
    return None if v is None else round(float(v), 2)


def _json(ruta):
    if not ruta.is_file():
        raise ErrorNarrativa(f"no existe el archivo: {ruta}")
    try:
        return json.loads(ruta.read_text(encoding="utf-8"))
    except ValueError as exc:
        raise ErrorNarrativa(f"no es JSON: {ruta}: {exc}") from exc


def _palabras(transcripcion):
    """[(start, end, texto)] de las palabras con `start`; el resto se ignora (S-007)."""
    fuera = []
    for segmento in transcripcion.get("segments") or []:
        for p in segmento.get("words") or []:
            if p.get("start") is None:
                continue
            fin = p["start"] if p.get("end") is None else p["end"]
            fuera.append((float(p["start"]), float(fin), str(p.get("word") or "")))
    return sorted(fuera)


def _tsv_clases(ruta):
    """n -> clase. Un encabezado se cae solo: su primera columna no es un número."""
    filas = [[c.strip() for c in linea.split("\t")]
             for linea in Path(ruta).read_text(encoding="utf-8").splitlines()]
    return {int(f[0]): f[3] for f in filas if len(f) >= 4 and f[0].isdigit()}


def _marcados(carpeta, suaves_tsv, sfx, sfx_tsv):
    """(cambios de imagen, efectos): eventos + los suaves y sonidos de clase aceptada."""
    cambios = ([float(e["inicio_s"]) for e in _json(carpeta / "eventos.json")["eventos"]]
               if carpeta else [])
    if carpeta and suaves_tsv:
        clases = _tsv_clases(suaves_tsv)
        cambios += [float(s["t"]) for s in _json(carpeta / "suaves.json")["suaves"]
                    if clases.get(s["n"]) not in CLASES_SUAVE_FUERA]
    efectos = []
    if sfx and sfx_tsv:
        clases = _tsv_clases(sfx_tsv)
        efectos = [float(s["inicio_s"]) for s in _json(sfx)["sonidos"]
                   if clases.get(s["n"]) in CLASES_EFECTO]
    return sorted(cambios), sorted(efectos)


def _medidas(duracion, palabras, oraciones, cambios, efectos):
    """Todo con 2 decimales; toda división por cero vale 0 (sección vacía)."""
    por = lambda a, b: _r2(a / b) if b else 0.0  # noqa: E731
    return {"duracion_s": _r2(duracion), "palabras": palabras,
            "palabras_por_s": por(palabras, duracion), "oraciones": oraciones,
            "cambios": cambios, "cambios_por_min": por(cambios * 60.0, duracion),
            "s_por_cambio": por(duracion, cambios + 1) if duracion > 0 else 0.0,
            "palabras_por_plano": _r2(palabras / (cambios + 1)),
            "cambios_por_oracion": por(cambios, oraciones), "efectos": efectos,
            "efectos_por_min": por(efectos * 60.0, duracion)}


def _seccion_de(t, secciones):
    """Índice de la sección donde cae `t`; la última cierra su borde derecho."""
    for i, s in enumerate(secciones):
        if s["inicio_s"] <= t < s["fin_s"] or (i == len(secciones) - 1 and t == s["fin_s"]):
            return i
    return None


def _inicios_oraciones(palabras):
    """Inicio de cada oración: la palabra que la cierra termina en . ? o !"""
    return [p[0] for i, p in enumerate(palabras)
            if i == 0 or palabras[i - 1][2].strip().endswith(TERMINALES)]


def _entre_oraciones(cambios, palabras):
    """% de cambios justo después de una oración cerrada; None si no hay cambios."""
    if not cambios:
        return None
    entre = 0
    for t in cambios:
        previas = [p for p in palabras if p[1] <= t]
        if previas and max(previas, key=lambda p: p[1])[2].strip().endswith(TERMINALES):
            entre += 1
    return _r2(entre / len(cambios) * 100.0)


def _enfasis_pct(voz_ruta, palabras, cambios):
    """% de cambios cuya primera palabra de [t-0,2 s, t+0,4 s] supera el p80 de la voz."""
    if not cambios:
        return None
    datos, sr = sf.read(str(voz_ruta), dtype="float32", always_2d=True)
    mono = datos.mean(axis=1) if datos.shape[1] > 1 else datos[:, 0]  # una sola copia
    niveles = []
    for inicio, fin, _ in palabras:
        trozo = mono[int(inicio * sr):max(int(fin * sr), int(inicio * sr) + 1)]
        rms = float(np.sqrt(np.mean(np.square(trozo), dtype=np.float64))) if trozo.size else 0.0
        niveles.append(20.0 * np.log10(rms) if rms > 0 else None)
    del datos, mono
    oidos = [n for n in niveles if n is not None]
    umbral = np.percentile(oidos, PERCENTIL_ENFASIS) if oidos else np.inf
    fuertes = {i for i, n in enumerate(niveles) if n is not None and n >= umbral}
    cuenta = 0
    for t in cambios:
        cerca = [i for i, (a, _, _) in enumerate(palabras)
                 if t - VENTANA_ANTES_S <= a <= t + VENTANA_DESPUES_S]
        if cerca and min(cerca) in fuertes:
            cuenta += 1
    return _r2(cuenta / len(cambios) * 100.0)


def medir(secciones_ruta, transcripcion_ruta, salida, eventos=None, suaves_tsv=None,
          sfx=None, sfx_tsv=None, voz=None):
    secciones = _json(secciones_ruta)
    if not secciones:
        raise ErrorNarrativa("el archivo de secciones está vacío")
    for i, s in enumerate(secciones):
        if not {"nombre", "funcion", "inicio_s", "fin_s"} <= set(s):
            raise ErrorNarrativa(f"sección {i}: falta nombre, funcion, inicio_s o fin_s")
        if s["fin_s"] < s["inicio_s"] or (i and s["inicio_s"] < secciones[i - 1]["fin_s"]):
            raise ErrorNarrativa(f"sección {i} ({s['nombre']}): solapada, fuera de orden "
                                 "o con fin_s antes de inicio_s")

    palabras = _palabras(_json(transcripcion_ruta))
    cambios, efectos = _marcados(eventos, suaves_tsv, sfx, sfx_tsv)
    fuentes = ([p[0] for p in palabras], _inicios_oraciones(palabras), cambios, efectos)
    donde = lambda ts: [_seccion_de(t, secciones) for t in ts]  # noqa: E731
    cuenta = [donde(tiempos) for tiempos in fuentes]

    por_seccion = [_medidas(s["fin_s"] - s["inicio_s"], *(c.count(i) for c in cuenta))
                   for i, s in enumerate(secciones)]
    inicio, fin = secciones[0]["inicio_s"], secciones[-1]["fin_s"]
    dentro = lambda ts: [t for t in ts if inicio <= t <= fin]  # noqa: E731
    global_ = _medidas(fin - inicio, len(dentro(fuentes[0])), len(dentro(fuentes[1])),
                       len(dentro(cambios)), len(dentro(efectos)))
    global_["cambios_entre_oraciones_pct"] = _entre_oraciones(dentro(cambios), palabras)
    global_["cambios_en_enfasis_pct"] = (_enfasis_pct(voz, palabras, dentro(cambios))
                                         if voz else None)

    resultado = {
        "secciones": [dict({"nombre": s["nombre"], "funcion": s["funcion"],
                            "inicio_s": s["inicio_s"], "fin_s": s["fin_s"]}, **m)
                      for s, m in zip(secciones, por_seccion)],
        "global": global_, "criterios": dict(CRITERIOS)}
    salida.parent.mkdir(parents=True, exist_ok=True)
    salida.write_text(json.dumps(resultado, indent=2, ensure_ascii=False) + "\n",
                      encoding="utf-8")
    return len(secciones)


def main(argv=None):
    p = argparse.ArgumentParser(description="Medidas narrativas por sección (A06).")
    p.add_argument("secciones")
    p.add_argument("whisperx")
    p.add_argument("salida")
    for opcion in ("--eventos", "--suaves-tsv", "--sfx", "--sfx-tsv", "--voz"):
        p.add_argument(opcion)
    a = p.parse_args(sys.argv[1:] if argv is None else argv)
    try:
        n = medir(Path(a.secciones), Path(a.whisperx), Path(a.salida),
                  *(Path(x) if x else None for x in (a.eventos, a.suaves_tsv, a.sfx,
                                                     a.sfx_tsv, a.voz)))
    except (ErrorNarrativa, OSError, KeyError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    print(f"OK {n} secciones -> {a.salida}")
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    sys.exit(main())
