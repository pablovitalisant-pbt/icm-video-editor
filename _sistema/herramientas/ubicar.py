"""Dónde se dice cada línea del guion en el raw (B02-B04): en la transcripción de
WhisperX, ubica todas las tomas de cada línea del texto (el raw suele repetir frases) y
el tramo continuo que cubre el guion, para recortar lo que se edita. NO elige tomas ni
corta nada: eso es B05.
Uso: python ubicar.py <whisperx.json> <texto.txt> <salida.json> [--umbral 0.6] [--ventana 120]"""

import argparse
import json
import sys
import unicodedata
from collections import Counter, defaultdict
from difflib import SequenceMatcher
from pathlib import Path

TOPE = 4  # una toma puede tener hasta 4 palabras de más o de menos que la línea


class ErrorUbicar(Exception):
    """Falla esperada: se avisa por stderr, se sale con código 1 y NO se escribe la salida."""


def normalizar(texto):
    """Minúsculas, sin tildes ni puntuación (¿ ¡ « » … también); números tal cual.
    La ñ es letra y se conserva (igual que en segmentos.py)."""
    t = unicodedata.normalize("NFD", texto.lower()).replace("ñ", "\x00")
    t = "".join(c for c in t if not unicodedata.combining(c)).replace("\x00", "ñ")
    return "".join(c for c in t if c.isalnum())


def palabras_planas(crudas):
    """Palabras con token normalizado y tiempos. La palabra sin start/end toma el fin
    de la anterior. Las que no dejan nada al normalizar (puntuación suelta) se saltean."""
    palabras = []
    for cruda in crudas:
        token = normalizar(cruda.get("word", ""))
        if not token:
            continue
        sin_tiempo = cruda.get("start") is None or cruda.get("end") is None
        if sin_tiempo:
            fin = palabras[-1]["fin"] if palabras else 0.0
            inicio = fin
        else:
            inicio, fin = float(cruda["start"]), float(cruda["end"])
        palabras.append({"i": len(palabras), "texto": cruda.get("word", "").strip(),
                         "token": token, "inicio": round(inicio, 3), "fin": round(fin, 3)})
    return palabras


def lineas_de(texto):
    """(número, texto, tokens) por renglón con algo escrito; los vacíos no cuentan."""
    lineas = []
    for renglon in texto.splitlines():
        tokens = [t for t in (normalizar(p) for p in renglon.split()) if t]
        if tokens:
            lineas.append((len(lineas) + 1, renglon.strip(), tokens))
    return lineas


def indice_de(tokens):
    indice = defaultdict(list)
    for i, token in enumerate(tokens):
        indice[token].append(i)
    return indice


def arranques_de(indice, tokens, objetivo, lmax):
    """Posiciones donde puede empezar una ventana comparable: alguna palabra de la línea
    cae dentro. ponytail: filtro barato; si no, difflib sobre cada posición y largo."""
    marca = bytearray(len(tokens))
    for token in set(objetivo):
        for p in indice.get(token, ()):
            for i in range(max(0, p - lmax + 1), p + 1):
                marca[i] = 1
    return [i for i, m in enumerate(marca) if m]


def ventanas_de(tokens, objetivo, umbral, arranques):
    """(i, largo, similitud) de las ventanas de la transcripción parecidas a la línea.
    Se descartan sin llamar a difflib las que no pueden llegar al umbral: la similitud
    nunca pasa de 2 * (palabras en común) / (largo de la línea + largo de la ventana)."""
    largo_linea = len(objetivo)
    cuenta = Counter(objetivo)
    lmin, lmax = max(1, largo_linea - TOPE), largo_linea + TOPE
    candidatas, n = [], len(tokens)
    for i in arranques:
        vista, comunes = Counter(), 0
        for largo in range(1, min(lmax, n - i) + 1):
            token = tokens[i + largo - 1]
            if vista[token] < cuenta[token]:
                comunes += 1
            vista[token] += 1
            if largo < lmin or 2 * comunes < umbral * (largo_linea + largo):
                continue
            similitud = SequenceMatcher(None, objetivo, tokens[i:i + largo],
                                        autojunk=False).ratio()
            if similitud >= umbral:
                candidatas.append((i, largo, round(similitud, 3)))
    return candidatas


def tomas_de(palabras, candidatas):
    """Tomas de una línea, sin solaparse entre sí: si dos ventanas se pisan, queda la de
    mayor similitud (y a igual similitud, la más larga). Ordenadas por tiempo."""
    elegidas = []
    for i, largo, similitud in sorted(candidatas, key=lambda c: (-c[2], c[0], -c[1])):
        if any(i < f + fl and f < i + largo for f, fl, _ in elegidas):
            continue
        elegidas.append((i, largo, similitud))
    tomas = []
    for i, largo, similitud in sorted(elegidas):
        tomas.append({"desde_i": i, "hasta_i": i + largo - 1,
                      "desde": palabras[i]["inicio"], "hasta": palabras[i + largo - 1]["fin"],
                      "similitud": similitud,
                      "dicho": " ".join(p["texto"] for p in palabras[i:i + largo]).strip()})
    return tomas


def _encaja(anterior, toma, ventana):
    """La toma va después de la anterior y a no más de `ventana` segundos de su fin."""
    if anterior is None:
        return True
    return anterior["hasta"] <= toma["desde"] and toma["desde"] - anterior["hasta"] <= ventana


def cadena_de(lineas_tomas, ventana):
    """Una toma por línea (o ninguna), en el orden del texto: la mayor cantidad de líneas
    cubiertas y, a igualdad, la mayor suma de similitudes. Entre las tomas de una misma
    línea que empatan, la última (el que graba suele repetir hasta que le sale)."""
    n = len(lineas_tomas)
    planas = [(k, t) for k, tomas in enumerate(lineas_tomas) for t in tomas]
    for j, (_, toma) in enumerate(planas):
        toma["_id"] = j
    por_id = {toma["_id"]: toma for _, toma in planas}
    memo = {}

    def mejor(k, previo):
        if k == n:
            return (0, 0.0), None
        if (k, previo) in memo:
            return memo[(k, previo)]
        anterior = por_id.get(previo)
        elegido = (mejor(k + 1, previo)[0], None)   # esta línea no entra: no hay toma
        for toma in lineas_tomas[k]:
            if not _encaja(anterior, toma, ventana):
                continue
            (cubiertas, suma), _ = mejor(k + 1, toma["_id"])
            valor = (cubiertas + 1, round(toma["similitud"] + suma, 6))
            if valor >= elegido[0]:     # >= : a igualdad, la última toma de la línea
                elegido = valor, toma
        memo[(k, previo)] = elegido
        return elegido

    mejor(0, -1)
    elegidas, k, previo = [], 0, -1
    while k < n:
        toma = memo[(k, previo)][1]
        elegidas.append(toma)
        if toma is not None:
            previo = toma["_id"]
        k += 1
    for _, toma in planas:
        toma.pop("_id", None)
    return elegidas


def mmss(segundos):
    return f"{int(segundos) // 60:02d}:{int(segundos) % 60:02d}"


def tramo_de(lineas, elegidas):
    ubicadas = [t for t in elegidas if t is not None]
    if ubicadas:
        desde, hasta = ubicadas[0]["desde"], ubicadas[-1]["hasta"]
    else:
        desde = hasta = None
    return {"desde": desde, "hasta": hasta,
            "desde_mmss": None if desde is None else mmss(desde),
            "hasta_mmss": None if hasta is None else mmss(hasta),
            "duracion_s": 0.0 if desde is None else round(hasta - desde, 3),
            "lineas_cubiertas": len(ubicadas), "lineas_total": len(lineas),
            "sin_ubicar": [lineas[k][0] for k, t in enumerate(elegidas) if t is None]}


def analizar(crudas, texto, umbral=0.6, ventana=120.0):
    palabras = palabras_planas(crudas)
    tokens = [p["token"] for p in palabras]
    indice = indice_de(tokens)
    lineas = lineas_de(texto)
    tomas_por_linea = []
    for _, _, objetivo in lineas:
        arranques = arranques_de(indice, tokens, objetivo, len(objetivo) + TOPE)
        tomas_por_linea.append(tomas_de(palabras, ventanas_de(tokens, objetivo, umbral,
                                                              arranques)))
    elegidas = cadena_de(tomas_por_linea, ventana)
    contenido = [{"numero": numero, "texto": renglon, "tomas": tomas}
                 for (numero, renglon, _), tomas in zip(lineas, tomas_por_linea)]
    cadena = [None if toma is None else dict(toma, numero=lineas[k][0], texto=lineas[k][1])
              for k, toma in enumerate(elegidas)]
    return {"palabras": len(palabras), "lineas": contenido, "cadena": cadena,
            "tramo": tramo_de(lineas, elegidas)}


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Ubica en el raw cada línea del guion (B02-B04).")
    parser.add_argument("entrada")
    parser.add_argument("texto")
    parser.add_argument("salida")
    parser.add_argument("--umbral", type=float, default=0.6)
    parser.add_argument("--ventana", type=float, default=120.0)
    args = parser.parse_args(argv)

    entrada, guion = Path(args.entrada), Path(args.texto)
    try:
        if not entrada.is_file():
            raise ErrorUbicar(f"no existe el archivo: {entrada}")
        if not guion.is_file():
            raise ErrorUbicar(f"no existe el archivo: {guion}")
        try:
            datos = json.loads(entrada.read_text(encoding="utf-8"))
            texto = guion.read_text(encoding="utf-8")
        except (OSError, ValueError) as exc:
            raise ErrorUbicar(f"no se pudo leer: {exc}")
        if not isinstance(datos, dict) or not isinstance(datos.get("segments"), list):
            raise ErrorUbicar(f"el JSON no tiene 'segments': {entrada}")
        if not lineas_de(texto):
            raise ErrorUbicar(f"el texto no tiene ninguna línea: {guion}")
        crudas = [w for segmento in datos["segments"] for w in (segmento.get("words") or [])]
        resultado = analizar(crudas, texto, args.umbral, args.ventana)
    except ErrorUbicar as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    resultado.update({"archivo": str(entrada), "texto": str(guion),
                      "umbral": args.umbral, "ventana": args.ventana})
    salida = Path(args.salida)
    salida.parent.mkdir(parents=True, exist_ok=True)
    salida.write_text(json.dumps(resultado, indent=2, ensure_ascii=False) + "\n",
                      encoding="utf-8")
    print(f"OK {args.salida}")
    print(json.dumps(resultado["tramo"], ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    sys.exit(main())
