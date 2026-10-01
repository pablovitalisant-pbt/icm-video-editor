"""Marcas editoriales del raw (B02): pausas, repeticiones (tomas repetidas, falsos
arranques) y palabras que el motor reconoció con poca confianza, sobre el JSON de
WhisperX (v2 §11 paso 28). NO corta ni borra nada: solo marca, con tiempos.
Uso: python segmentos.py <whisperx.json> <salida.json> [--desde S] [--hasta S]
     [--pausa 0.3] [--confianza 0.5] [--ventana 30]"""

import argparse
import json
import sys
import unicodedata
from collections import defaultdict
from pathlib import Path

MIN_REPETICION = 3       # una repetición es de 3 palabras o más
MAX_FALSO_ARRANQUE = 4   # el tramo descartable de un falso arranque, hasta 4 palabras


class ErrorSegmentos(Exception):
    """Falla esperada: se avisa por stderr, se sale con código 1 y NO se escribe la salida."""


def normalizar(texto):
    """Minúsculas, sin tildes ni puntuación; la ñ es letra y se conserva."""
    t = unicodedata.normalize("NFD", texto.lower()).replace("n\u0303", "\x00")
    t = "".join(c for c in t if not unicodedata.combining(c)).replace("\x00", "ñ")
    return "".join(c for c in t if c.isalnum())


def palabras_planas(crudas):
    """Lista plana con tiempos. La palabra sin start/end hereda el fin de la anterior."""
    palabras = []
    for cruda in crudas:
        sin_tiempo = cruda.get("start") is None or cruda.get("end") is None
        if sin_tiempo:
            fin = palabras[-1]["fin"] if palabras else 0.0
            inicio = fin
        else:
            inicio, fin = float(cruda["start"]), float(cruda["end"])
        entrada = {"i": len(palabras), "texto": cruda.get("word", ""),
                   "inicio": round(inicio, 3), "fin": round(fin, 3),
                   "score": cruda.get("score")}
        if sin_tiempo:
            entrada["sin_tiempo"] = True
        palabras.append(entrada)
    return palabras


def en_tramo(palabras, desde, hasta):
    """Deja solo las palabras que empiezan dentro del tramo, y las renumera."""
    dentro = [p for p in palabras
              if (desde is None or p["inicio"] >= desde)
              and (hasta is None or p["inicio"] <= hasta)]
    for i, palabra in enumerate(dentro):
        palabra["i"] = i
    return dentro


def pausas_de(palabras, umbral):
    """Huecos entre el fin de una palabra y el inicio de la siguiente, mayores que umbral."""
    pausas = []
    for antes, (previa, siguiente) in enumerate(zip(palabras, palabras[1:])):
        duracion = round(siguiente["inicio"] - previa["fin"], 3)
        if duracion > umbral:
            pausas.append({"desde": previa["fin"], "hasta": siguiente["inicio"],
                           "duracion_s": duracion, "antes": antes})
    return pausas


def _bloque(palabras, i, largo):
    trozo = palabras[i:i + largo]
    return {"desde_i": i, "hasta_i": i + largo - 1, "desde": trozo[0]["inicio"],
            "hasta": trozo[-1]["fin"]}


def _candidatas(palabras, tokens, ventana):
    """(i, j, largo) con largo >= 3 y las dos apariciones sin pisarse. Se agrupan por
    trigrama: solo dos posiciones con el mismo trigrama pueden ser una repetición.
    Los pares a más de `ventana` segundos quedan afuera: nunca se reportarían, y así no
    se recorren los pares de un trigrama que se repite mucho (ponytail)."""
    posiciones = defaultdict(list)
    for i in range(len(tokens) - MIN_REPETICION + 1):
        posiciones[tuple(tokens[i:i + MIN_REPETICION])].append(i)
    candidatas = set()
    for sitios in posiciones.values():
        for a, i in enumerate(sitios):
            for j in sitios[a + 1:]:
                if j - i < MIN_REPETICION:
                    continue
                if palabras[j]["inicio"] - palabras[i]["fin"] > ventana:
                    break  # los siguientes todavía más lejos
                largo = MIN_REPETICION
                while (j + largo < len(tokens) and tokens[i + largo] == tokens[j + largo]):
                    largo += 1
                candidatas.add((i, j, largo))
    return candidatas


def _cubierta(clave, sitios, grupos):
    """¿Todas las apariciones caen dentro de las de una repetición más larga?
    Si sí, este pedazo ya está contado por la secuencia larga."""
    largo = clave[0]
    for otra_clave, otros_sitios in grupos.items():
        otro_largo = otra_clave[0]
        if otro_largo <= largo or otra_clave == clave:
            continue
        if all(any(o <= s and s + largo <= o + otro_largo for o in otros_sitios)
               for s in sitios):
            return True
    return False


def repeticiones_de(palabras, tokens, ventana):
    """Una secuencia de 3+ palabras normalizadas que vuelve a aparecer igual dentro de
    ventana segundos. Se reporta la secuencia más larga, en pares de apariciones seguidas."""
    grupos = defaultdict(set)
    for i, j, largo in _candidatas(palabras, tokens, ventana):
        grupos[(largo, tuple(tokens[i:i + largo]))].update((i, j))
    repeticiones = []
    for (largo, secuencia), sitios in grupos.items():
        if _cubierta((largo, secuencia), sitios, grupos):
            continue
        limpias = []
        for sitio in sorted(sitios):
            if not limpias or sitio >= limpias[-1] + largo:  # ponytail: sin pisarse
                limpias.append(sitio)
        for i, j in zip(limpias, limpias[1:]):
            primera, segunda = _bloque(palabras, i, largo), _bloque(palabras, j, largo)
            separacion = round(segunda["desde"] - primera["hasta"], 3)
            if separacion > ventana:
                continue
            repeticiones.append({"primera": primera, "segunda": segunda, "palabras": largo,
                                 "texto": " ".join(t for t in secuencia if t),
                                 "separacion_s": separacion})
    repeticiones.sort(key=lambda r: r["segunda"]["desde_i"])
    return repeticiones


def falsos_arranques_de(palabras, tokens, pausa):
    """Un tramo de 1 a 4 palabras, pausa, y después las mismas primeras palabras."""
    falsos = []
    i, n = 0, len(palabras)
    while i < n:
        elegido = None
        for largo in range(min(MAX_FALSO_ARRANQUE, n - i), 0, -1):
            fin_tramo = i + largo
            if fin_tramo >= n:
                continue
            if palabras[fin_tramo]["inicio"] - palabras[fin_tramo - 1]["fin"] <= pausa:
                continue
            repetibles = min(largo, n - fin_tramo)
            eco = tokens[i:i + repetibles]
            if any(eco) and eco == tokens[fin_tramo:fin_tramo + repetibles]:
                elegido = largo
                break
        if elegido is None:
            i += 1
            continue
        trozo = palabras[i:i + elegido]
        falsos.append({"desde": trozo[0]["inicio"], "hasta": trozo[-1]["fin"],
                       "desde_i": i, "hasta_i": i + elegido - 1, "palabras": elegido,
                       "texto": " ".join(t for t in tokens[i:i + elegido] if t)})
        i += elegido
    return falsos


def analizar(crudas, desde=None, hasta=None, pausa=0.3, confianza=0.5, ventana=30.0):
    palabras = en_tramo(palabras_planas(crudas), desde, hasta)
    tokens = [normalizar(p["texto"]) for p in palabras]
    pausas = pausas_de(palabras, pausa)
    dudosas = [p for p in palabras if p["score"] is not None and p["score"] < confianza]
    repeticiones = repeticiones_de(palabras, tokens, ventana)
    falsos = falsos_arranques_de(palabras, tokens, pausa)
    resumen = {
        "palabras": len(palabras),
        "duracion_hablada_s": round(sum(p["fin"] - p["inicio"] for p in palabras), 3),
        "pausas": len(pausas), "pausas_s": round(sum(p["duracion_s"] for p in pausas), 3),
        "repeticiones": len(repeticiones), "falsos_arranques": len(falsos),
        "dudosas": len(dudosas)}
    return {"palabras": palabras, "pausas": pausas, "dudosas": dudosas,
            "repeticiones": repeticiones, "falsos_arranques": falsos, "resumen": resumen}


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Pausas, repeticiones y palabras dudosas del raw (B02).")
    parser.add_argument("entrada")
    parser.add_argument("salida")
    parser.add_argument("--desde", type=float)
    parser.add_argument("--hasta", type=float)
    parser.add_argument("--pausa", type=float, default=0.3)
    parser.add_argument("--confianza", type=float, default=0.5)
    parser.add_argument("--ventana", type=float, default=30.0)
    args = parser.parse_args(argv)

    entrada, salida = Path(args.entrada), Path(args.salida)
    try:
        if not entrada.is_file():
            raise ErrorSegmentos(f"no existe el archivo: {entrada}")
        try:
            datos = json.loads(entrada.read_text(encoding="utf-8"))
        except (OSError, ValueError) as exc:
            raise ErrorSegmentos(f"no se pudo leer el JSON: {exc}")
        if not isinstance(datos, dict) or not isinstance(datos.get("segments"), list):
            raise ErrorSegmentos(f"el JSON no tiene 'segments': {entrada}")
        crudas = [w for segmento in datos["segments"] for w in (segmento.get("words") or [])]
        resultado = analizar(crudas, args.desde, args.hasta, args.pausa,
                             args.confianza, args.ventana)
    except ErrorSegmentos as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    resultado["archivo"] = str(entrada)
    salida.parent.mkdir(parents=True, exist_ok=True)
    salida.write_text(json.dumps(resultado, indent=2, ensure_ascii=False) + "\n",
                      encoding="utf-8")
    print(f"OK {args.salida}")
    print(json.dumps(resultado["resumen"], ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    sys.exit(main())
