"""La unidad de edición: la oración dicha (B04), sobre el JSON de WhisperX (v2 §13
paso 31, mapa de contenido). Parte un tramo en oraciones con el tiempo exacto de su
primera y última palabra, para que los cortes caigan en palabras reales; el agente
después le pone a cada una su idea y su tratamiento (`content-map.json`). No corta ni
decide nada.
Uso: python unidades.py <whisperx.json> <salida.json> [--desde S] [--hasta S]
     [--pausa_corte 0.7]"""

import argparse
import json
import sys
from pathlib import Path

from segmentos import ErrorSegmentos, en_tramo, palabras_planas

PAUSA_INTERNA = 0.3        # una pausa de más de esto dentro de la oración se reporta
CIERRES = "\"'»)]}”’“"   # lo que puede venir después del signo: dijo.", (¿no?)
PUNTUACION_FINAL = (".", "?", "!", "…")


def cierra(texto):
    """¿La palabra cierra oración? El signo puede llevar comillas o paréntesis detrás."""
    return texto.strip().rstrip(CIERRES).rstrip().endswith(PUNTUACION_FINAL)


def pausas_de(trozo, umbral):
    """Huecos entre palabras seguidas, mayores que umbral."""
    pausas = []
    for previa, siguiente in zip(trozo, trozo[1:]):
        duracion = round(siguiente["inicio"] - previa["fin"], 3)
        if duracion > umbral:
            pausas.append({"desde": previa["fin"], "hasta": siguiente["inicio"],
                           "duracion_s": duracion})
    return pausas


def unidades_de(palabras, pausa_corte=0.7):
    """Corta donde hay puntuación final, donde el hueco con la palabra siguiente supera
    `pausa_corte` (WhisperX a veces no puntúa) o donde se acaba el tramo."""
    unidades, inicio = [], 0
    for i, palabra in enumerate(palabras):
        if i < len(palabras) - 1 and not cierra(palabra["texto"]) \
                and palabras[i + 1]["inicio"] - palabra["fin"] <= pausa_corte:
            continue
        trozo = palabras[inicio:i + 1]
        desde, hasta = trozo[0]["inicio"], trozo[-1]["fin"]
        duracion = round(hasta - desde, 3)
        unidades.append({
            "n": len(unidades) + 1, "texto": " ".join(p["texto"] for p in trozo),
            "desde": desde, "hasta": hasta, "duracion_s": duracion,
            "palabras": len(trozo), "desde_i": inicio, "hasta_i": i,
            "pausa_antes_s": None, "pausa_despues_s": None,
            "palabras_por_s": round(len(trozo) / duracion, 3) if duracion > 0 else None,
            "pausas_internas": pausas_de(trozo, PAUSA_INTERNA)})
        inicio = i + 1
    for previa, siguiente in zip(unidades, unidades[1:]):
        hueco = round(siguiente["desde"] - previa["hasta"], 3)
        previa["pausa_despues_s"] = hueco
        siguiente["pausa_antes_s"] = hueco
    return unidades


def analizar(crudas, desde=None, hasta=None, pausa_corte=0.7):
    palabras = en_tramo(palabras_planas(crudas), desde, hasta)
    if not palabras:
        raise ErrorSegmentos("el tramo no tiene palabras")
    unidades = unidades_de(palabras, pausa_corte)
    con_pausa = [u for u in unidades if u["pausa_despues_s"] is not None]
    resumen = {
        "unidades": len(unidades),
        "duracion_tramo_s": round(palabras[-1]["fin"] - palabras[0]["inicio"], 3),
        "duracion_hablada_s": round(sum(u["duracion_s"] for u in unidades), 3),
        "pausas_entre_s": round(sum(u["pausa_despues_s"] for u in con_pausa), 3)}
    return {"archivo": None, "unidades": unidades, "resumen": resumen}


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="El tramo partido en oraciones con sus tiempos (B04).")
    parser.add_argument("entrada")
    parser.add_argument("salida")
    parser.add_argument("--desde", type=float)
    parser.add_argument("--hasta", type=float)
    parser.add_argument("--pausa_corte", type=float, default=0.7)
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
        resultado = analizar(crudas, args.desde, args.hasta, args.pausa_corte)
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
