"""Lista de cortes del montaje medida sobre el audio real (B08). Los tiempos de la
transcripción no alcanzan para cortar: WhisperX estira palabras sobre los silencios y
las pausas dentro de la oración hay que recortarlas. Acá cada borde del tramo se ajusta
al habla real, cada pausa larga se acorta y cada palabra sale con su tiempo en el raw y
en el montaje (lo usan las frases clave y los gráficos). NO renderiza (eso es S-028).
Uso: python cortes.py <video_o_audio> <script-lock.json> <whisperx.json> <salida.json>
     [--pausa_max 0.3] [--pausa_deja 0.15] [--margen_db 10] [--pre 0.05] [--post 0.08]"""

import argparse
import json
import subprocess
import sys
from itertools import groupby
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from segmentos import ErrorSegmentos as ErrorCortes, palabras_planas  # noqa: E402

SR = 16000
VENTANA = 0.01          # la energía se mide en ventanas de 10 ms (160 muestras a 16 kHz)
MARGEN_S = 1.0          # audio de más a cada lado del tramo; cubre los bordes y pausa_final
HABLA_ATRAS_S = 0.3     # cuánto puede correrse un borde hacia atrás, contra el tiempo pedido
HABLA_ADELANTE_S = 0.4  # y el final hacia adelante
MINIMO_DB = -120.0      # piso de la escala: un RMS de 0 no rompe el log


def _db(ruta, inicio, duracion):
    """Ventanas de 10 ms del tramo [inicio, inicio + duracion], en dB RMS. Solo ese
    pedazo: nunca se decodifica el archivo entero."""
    orden = ["ffmpeg", "-v", "error", "-nostdin", "-ss", f"{inicio:.3f}",
             "-t", f"{duracion:.3f}", "-i", str(ruta), "-vn", "-ac", "1",
             "-ar", str(SR), "-f", "s16le", "-"]
    proceso = subprocess.run(orden, capture_output=True)
    if proceso.returncode != 0:
        error = proceso.stderr.decode("utf-8", "replace").strip()[:200]
        raise ErrorCortes(f"ffmpeg no pudo leer el audio de {ruta}: {error}")
    muestras = np.frombuffer(proceso.stdout, dtype="<i2").astype(np.float64) / 32768.0
    largo = SR // 100
    trozos = muestras[:muestras.size // largo * largo].reshape(-1, largo)
    if trozos.size == 0:
        return np.zeros(0)
    rms = np.sqrt(np.mean(trozos ** 2, axis=1))
    return np.maximum(20.0 * np.log10(np.maximum(rms, 10 ** (MINIMO_DB / 20))), MINIMO_DB)


def _corridas(mascara):
    """Los tramos de ventanas seguidas en True, como [(i, j)] con j exclusivo."""
    corridas, i = [], 0
    for hay, grupo in groupby(mascara):
        n = len(list(grupo))
        if hay:
            corridas.append((i, i + n))
        i += n
    return corridas


def _mas_cerca(tiempos, t, atras, adelante):
    """El tiempo más cercano a `t` dentro de [t − atras, t + adelante]; None si no hay."""
    cerca = [x for x in tiempos if t - atras <= x <= t + adelante]
    return min(cerca, key=lambda x: abs(x - t)) if cerca else None


def _tramo(db, w0, tramo, umbral, opciones):
    """Los segmentos del tramo (en tiempo del raw) y el silencio que se quitó."""
    n, desde, hasta = tramo["n"], float(tramo["desde"]), float(tramo["hasta"])
    pausa_final = tramo.get("pausa_final")
    avisos = []

    habla = _corridas(db > umbral)
    inicios = [w0 + i * VENTANA for i, _ in habla]
    fines = [w0 + j * VENTANA for _, j in habla]
    if not habla:
        avisos.append(f"tramo {n}: no hay habla en {desde}-{hasta} s; "
                      "se usan los tiempos pedidos")
        return [(desde, hasta)], 0.0, avisos

    inicio_habla = _mas_cerca(inicios, desde, HABLA_ATRAS_S, HABLA_ATRAS_S)
    if inicio_habla is None:
        avisos.append(f"tramo {n}: no hay habla cerca de {desde} s; "
                      "el inicio queda en el tiempo pedido")
        raw_desde = desde
    else:
        raw_desde = inicio_habla - opciones.pre

    fin_habla = _mas_cerca(fines, hasta, HABLA_ATRAS_S, HABLA_ADELANTE_S)
    quitado = 0.0
    if fin_habla is None:
        avisos.append(f"tramo {n}: no hay habla cerca de {hasta} s; "
                      "el final queda en el tiempo pedido")
        raw_hasta = hasta
    else:
        # `pausa_final` (optativo, para el remate) es el silencio que se deja después de
        # la última palabra; sin él, el margen --post. Va contra el audio del margen del
        # tramo, así que puede pasar el `hasta` pedido.
        cola = max(opciones.post, float(pausa_final)) if pausa_final is not None \
            else opciones.post
        raw_hasta = fin_habla + cola

    # Pausas internas: silencios enteros adentro del tramo, más largos que `pausa_max`.
    deja_medio = opciones.pausa_deja / 2.0
    tramos_seg, cursor = [], raw_desde
    for i, j in _corridas(~(db > umbral)):
        a, b = w0 + i * VENTANA, w0 + j * VENTANA
        if a <= raw_desde or b >= raw_hasta or (b - a) <= opciones.pausa_max:
            continue
        tramos_seg.append((cursor, a + deja_medio))
        quitado += (b - a) - opciones.pausa_deja
        cursor = b - deja_medio
    tramos_seg.append((cursor, raw_hasta))
    return tramos_seg, quitado, avisos


def _palabras(crudas, segmentos):
    """Las palabras que caen en algún segmento, con su tiempo en el montaje. Una palabra
    que se estira sobre una pausa se recorta al segmento donde empieza."""
    palabras = []
    for palabra in palabras_planas(crudas):
        inicio = palabra["inicio"]
        segmento = next((s for s in segmentos if s["raw_desde"] <= inicio < s["raw_hasta"]),
                        None)
        if segmento is None:
            continue
        fin = min(palabra["fin"], segmento["raw_hasta"])
        palabras.append({
            "texto": palabra["texto"],
            "raw_inicio": round(inicio, 3), "raw_fin": round(fin, 3),
            "montaje_inicio": round(segmento["montaje_desde"] + inicio
                                    - segmento["raw_desde"], 3),
            "montaje_fin": round(segmento["montaje_desde"] + fin
                                 - segmento["raw_desde"], 3),
            "tramo": segmento["tramo"]})
    return palabras


def analizar(video, tramos, crudas, opciones):
    ventanas = []
    for tramo in tramos:
        w0 = max(0.0, float(tramo["desde"]) - MARGEN_S)
        w1 = float(tramo["hasta"]) + MARGEN_S
        db = _db(video, w0, w1 - w0)
        ventanas.append((db[:int(round((w1 - w0) / VENTANA))], w0))
    if not any(db.size for db, _ in ventanas):
        raise ErrorCortes(f"no se pudo leer audio de {video}")

    # Piso de ruido: percentil 10 de las ventanas de TODOS los tramos. El raw del piloto
    # está a −29 LUFS: el umbral tiene que ser relativo, no un número fijo.
    piso = float(np.percentile(np.concatenate([db for db, _ in ventanas if db.size]), 10))
    umbral = piso + opciones.margen_db

    segmentos, avisos = [], []
    quitado = 0.0
    montaje = 0.0
    for tramo, (db, w0) in zip(tramos, ventanas):
        trozos, quita_tramo, avisos_tramo = _tramo(db, w0, tramo, umbral, opciones)
        avisos += avisos_tramo
        quitado += quita_tramo
        for k, (a, b) in enumerate(trozos):
            corte = ("inicio" if not segmentos
                     else "entre_tramos" if k == 0 else "pausa_interna")
            segmentos.append({"raw_desde": round(a, 3), "raw_hasta": round(b, 3),
                              "montaje_desde": round(montaje, 3),
                              "montaje_hasta": round(montaje + (b - a), 3),
                              "tramo": tramo["n"], "corte_antes": corte})
            montaje += b - a

    resumen = {
        "duracion_s": round(montaje, 3), "segmentos": len(segmentos),
        "cortes_entre_tramos": sum(1 for s in segmentos
                                   if s["corte_antes"] == "entre_tramos"),
        "cortes_pausa": sum(1 for s in segmentos if s["corte_antes"] == "pausa_interna"),
        "silencio_quitado_s": round(quitado, 3),
        "piso_db": round(piso, 1), "umbral_db": round(umbral, 1)}
    return {"segmentos": segmentos, "palabras": _palabras(crudas, segmentos),
            "resumen": resumen, "avisos": avisos}


def _leer_json(ruta, que):
    if not ruta.is_file():
        raise ErrorCortes(f"no existe el archivo: {ruta}")
    try:
        return json.loads(ruta.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise ErrorCortes(f"no se pudo leer {que}: {ruta}: {exc}") from exc


def _tramos(datos):
    """Los tramos del script-lock, en el orden del montaje, ya validados."""
    if not isinstance(datos, dict) or not isinstance(datos.get("tramos"), list):
        raise ErrorCortes("el script-lock no tiene 'tramos'")
    if not datos["tramos"]:
        raise ErrorCortes("el script-lock no tiene ningún tramo")
    tramos = []
    for tramo in datos["tramos"]:
        try:
            n, desde, hasta = tramo["n"], float(tramo["desde"]), float(tramo["hasta"])
        except (TypeError, KeyError, ValueError) as exc:
            raise ErrorCortes(f"tramo mal armado: {tramo}") from exc
        if hasta <= desde:
            raise ErrorCortes(f"tramo {n}: 'hasta' ({hasta}) no es mayor que "
                              f"'desde' ({desde})")
        tramos.append({"n": n, "desde": desde, "hasta": hasta,
                       **({"pausa_final": tramo["pausa_final"]}
                          if "pausa_final" in tramo else {})})
    return tramos


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Lista de cortes del montaje con el audio real (B08).")
    parser.add_argument("video")
    parser.add_argument("script")
    parser.add_argument("transcripcion")
    parser.add_argument("salida")
    parser.add_argument("--pausa_max", type=float, default=0.3)
    parser.add_argument("--pausa_deja", type=float, default=0.15)
    parser.add_argument("--margen_db", type=float, default=10.0)
    parser.add_argument("--pre", type=float, default=0.05)
    parser.add_argument("--post", type=float, default=0.08)
    args = parser.parse_args(argv)

    video, salida = Path(args.video), Path(args.salida)
    try:
        if not video.is_file():
            raise ErrorCortes(f"no existe el archivo: {video}")
        tramos = _tramos(_leer_json(Path(args.script), "el script-lock"))
        transcripcion = _leer_json(Path(args.transcripcion), "la transcripción")
        if not isinstance(transcripcion, dict) \
                or not isinstance(transcripcion.get("segments"), list):
            raise ErrorCortes(f"la transcripción no tiene 'segments': {args.transcripcion}")
        crudas = [p for segmento in transcripcion["segments"]
                  for p in (segmento.get("words") or [])]
        resultado = analizar(video, tramos, crudas, args)
    except ErrorCortes as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    resultado["archivo"] = str(video)
    resultado["script"] = args.script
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
