"""Lista de cortes del montaje medida sobre el audio real (B08). Los tiempos de la
transcripción no alcanzan para cortar: WhisperX estira palabras sobre los silencios y
las pausas dentro de la oración hay que recortarlas. Acá cada borde del tramo se ajusta
al habla real, cada pausa larga se acorta y cada palabra sale con su tiempo en el raw y
en el montaje (lo usan las frases clave y los gráficos). NO renderiza (eso es S-028).
Uso: python cortes.py <video_o_audio> <script-lock.json> <whisperx.json> <salida.json>
     [--pausa_max 0.3] [--pausa_deja 0.15] [--margen_db 10] [--pre 0.05] [--post 0.08]
     [--silencio_min 0.12] [--velocidad F | --pps_objetivo X [--velocidad_max 1.15]]"""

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


def _hay_silencio(silencios, t, radio):
    """¿Hay un silencio (de los largos) a ±radio del tiempo `t`?"""
    return any(a <= t + radio and b >= t - radio for a, b in silencios)


def _limite_palabra(palabras, t, adelante):
    """El límite de palabra más cercano a `t`: el inicio de la primera que empieza en
    t − 0,1 o después, o el fin de la última que termina en t + 0,1 o antes."""
    margen = 0.1
    if adelante:
        fines = [p["fin"] for p in palabras if p["fin"] <= t + margen]
        return max(fines) if fines else None
    inicios = [p["inicio"] for p in palabras if p["inicio"] >= t - margen]
    return min(inicios) if inicios else None


def _min_energia(db, w0, t, radio=0.04):
    """El tiempo de la ventana de mínima energía a ±radio del límite de palabra: ahí es
    donde menos se oye, así que el corte no se nota."""
    i, n = int(round((t - w0) / VENTANA)), int(round(radio / VENTANA))
    a, b = max(0, i - n), min(db.size, i + n + 1)
    return w0 + (a + int(np.argmin(db[a:b]))) * VENTANA if a < b else t


def _tramo(db, w0, tramo, umbral, opciones, palabras):
    """Los segmentos del tramo (en tiempo del raw) y el silencio que se quitó."""
    n, desde, hasta = tramo["n"], float(tramo["desde"]), float(tramo["hasta"])
    pausa_final = tramo.get("pausa_final")
    avisos = []

    # Silencio es solo el hueco largo: uno más corto que `--silencio_min` es una consonante
    # (el cierre de una p/t/k) o el paso entre dos palabras dichas de corrido.
    largo_min = int(round(opciones.silencio_min / VENTANA))
    mascara, silencios = np.ones(db.size, dtype=bool), []
    for i, j in _corridas(db <= umbral):
        if j - i >= largo_min:
            mascara[i:j] = False
            silencios.append((w0 + i * VENTANA, w0 + j * VENTANA))
    habla = _corridas(mascara)
    inicios = [w0 + i * VENTANA for i, _ in habla]
    fines = [w0 + j * VENTANA for _, j in habla]
    if not habla:
        avisos.append(f"tramo {n}: no hay habla en {desde}-{hasta} s; "
                      "se usan los tiempos pedidos")
        return [(desde, hasta)], 0.0, avisos

    # Bordes: si el borde pedido tiene un silencio al lado, va al habla real (como
    # siempre). Si cae en habla corrida, va al límite de palabra más cercano.
    if _hay_silencio(silencios, desde, HABLA_ATRAS_S):
        inicio_habla = _mas_cerca(inicios, desde, HABLA_ATRAS_S, HABLA_ATRAS_S)
        if inicio_habla is None:
            avisos.append(f"tramo {n}: no hay habla cerca de {desde} s; "
                          "el inicio queda en el tiempo pedido")
            raw_desde = desde
        else:
            raw_desde = inicio_habla - opciones.pre
    else:
        limite = _limite_palabra(palabras, desde, adelante=False)
        if limite is None:
            avisos.append(f"tramo {n}: habla continua en {desde} s y sin palabras cerca; "
                          "el inicio queda en el tiempo pedido")
            raw_desde = desde
        else:
            avisos.append(f"tramo {n}: corte en habla continua en el inicio "
                          f"({desde} → {round(limite, 3)} s)")
            raw_desde = _min_energia(db, w0, limite)

    quitado = 0.0
    if _hay_silencio(silencios, hasta, HABLA_ATRAS_S):
        fin_habla = _mas_cerca(fines, hasta, HABLA_ATRAS_S, HABLA_ADELANTE_S)
        if fin_habla is None:
            avisos.append(f"tramo {n}: no hay habla cerca de {hasta} s; "
                          "el final queda en el tiempo pedido")
            raw_hasta = hasta
        else:
            # `pausa_final` (optativo, para el remate) es el silencio que se deja después
            # de la última palabra; sin él, el margen --post. Va contra el audio del margen
            # del tramo, así que puede pasar el `hasta` pedido.
            cola = max(opciones.post, float(pausa_final)) if pausa_final is not None \
                else opciones.post
            raw_hasta = fin_habla + cola
    else:
        limite = _limite_palabra(palabras, hasta, adelante=True)
        if limite is None:
            avisos.append(f"tramo {n}: habla continua en {hasta} s y sin palabras cerca; "
                          "el final queda en el tiempo pedido")
            raw_hasta = hasta
        else:
            avisos.append(f"tramo {n}: corte en habla continua en el final "
                          f"({hasta} → {round(limite, 3)} s)")
            raw_hasta = _min_energia(db, w0, limite)

    # Pausas internas: silencios enteros adentro del tramo, más largos que `pausa_max`.
    deja_medio = opciones.pausa_deja / 2.0
    tramos_seg, cursor = [], raw_desde
    for a, b in silencios:
        if a <= raw_desde or b >= raw_hasta or (b - a) <= opciones.pausa_max:
            continue
        tramos_seg.append((cursor, a + deja_medio))
        quitado += (b - a) - opciones.pausa_deja
        cursor = b - deja_medio
    tramos_seg.append((cursor, raw_hasta))
    return tramos_seg, quitado, avisos


def _palabras(planas, segmentos):
    """Las palabras que caen en algún segmento, con su tiempo en el montaje. Entran las
    que empiezan adentro y también las que tienen la mitad o más de su audio adentro (el
    motor arranca una palabra antes del corte): las dos se recortan al segmento."""
    palabras = []
    for palabra in planas:
        inicio, fin = palabra["inicio"], palabra["fin"]
        for segmento in segmentos:
            a = max(inicio, segmento["raw_desde"])
            b = min(fin, segmento["raw_hasta"])
            mitad = (b - a) * 2 >= fin - inicio if fin > inicio \
                else segmento["raw_desde"] <= inicio <= segmento["raw_hasta"]
            if not (mitad or segmento["raw_desde"] <= inicio < segmento["raw_hasta"]):
                continue
            palabras.append({
                "texto": palabra["texto"],
                "raw_inicio": round(a, 3), "raw_fin": round(b, 3),
                "montaje_inicio": round(segmento["montaje_desde"] + a
                                        - segmento["raw_desde"], 3),
                "montaje_fin": round(segmento["montaje_desde"] + b
                                     - segmento["raw_desde"], 3),
                "tramo": segmento["tramo"]})
            break
    return palabras


def analizar(video, tramos, crudas, opciones):
    planas = palabras_planas(crudas)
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
        trozos, quita_tramo, avisos_tramo = _tramo(db, w0, tramo, umbral, opciones, planas)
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
    return {"segmentos": segmentos, "palabras": _palabras(planas, segmentos),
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


def _pps(palabras):
    """Palabras por segundo sobre los tiempos de montaje actuales (S-116)."""
    from voz import _habla  # import perezoso: parselmouth/soundfile solo si se acelera
    return _habla([(p["montaje_inicio"], p["montaje_fin"]) for p in palabras])["palabras_por_s"]


def _dividir(resultado, factor):
    """Pasa los tiempos de montaje al ritmo acelerado: todo lo de después (B07-B10c) los
    lee como si fueran los reales, así que no cambia nada más (S-116)."""
    for segmento in resultado["segmentos"]:
        segmento["montaje_desde"] = round(segmento["montaje_desde"] / factor, 3)
        segmento["montaje_hasta"] = round(segmento["montaje_hasta"] / factor, 3)
    for palabra in resultado["palabras"]:
        palabra["montaje_inicio"] = round(palabra["montaje_inicio"] / factor, 3)
        palabra["montaje_fin"] = round(palabra["montaje_fin"] / factor, 3)
    resultado["resumen"]["duracion_s"] = round(resultado["resumen"]["duracion_s"] / factor, 3)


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
    parser.add_argument("--silencio_min", type=float, default=0.12)
    parser.add_argument("--velocidad", type=float, default=None,
                        help="factor de velocidad fijo, entre 0,5 y 2,0 (S-116)")
    parser.add_argument("--pps_objetivo", type=float, default=None,
                        help="palabras por segundo a los que apunta el montaje (S-116)")
    parser.add_argument("--velocidad_max", type=float, default=1.15,
                        help="tope del factor con --pps_objetivo (S-116)")
    args = parser.parse_args(argv)

    if args.velocidad is not None and args.pps_objetivo is not None:
        parser.error("--velocidad y --pps_objetivo no se usan juntos")
    if args.velocidad is not None and not 0.5 <= args.velocidad <= 2.0:
        parser.error(f"--velocidad tiene que estar entre 0,5 y 2,0: {args.velocidad}")
    if args.velocidad_max < 1.0:
        parser.error(f"--velocidad_max no puede ser menor que 1: {args.velocidad_max}")

    video, salida = Path(args.video), Path(args.salida)
    aplicar, factor, natural = False, 1.0, None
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

        if args.pps_objetivo is not None:
            natural = _pps(resultado["palabras"])
            if not natural:
                raise ErrorCortes("no se pudo medir el ritmo del habla para --pps_objetivo")
            factor = round(min(max(args.pps_objetivo / natural, 1.0), args.velocidad_max), 3)
            aplicar = True
        elif args.velocidad is not None:
            factor = args.velocidad
            aplicar = factor != 1.0

        if aplicar:
            if natural is None:
                natural = _pps(resultado["palabras"])
            _dividir(resultado, factor)
            resultado["resumen"]["velocidad"] = factor
            resultado["resumen"]["pps_natural"] = natural
            resultado["resumen"]["pps_resultante"] = _pps(resultado["palabras"])
    except ErrorCortes as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    resultado["archivo"] = str(video)
    resultado["script"] = args.script
    salida.parent.mkdir(parents=True, exist_ok=True)
    salida.write_text(json.dumps(resultado, indent=2, ensure_ascii=False) + "\n",
                      encoding="utf-8")
    print(f"OK {args.salida}")
    if aplicar:
        print(f"velocidad ×{factor} · {natural} → "
              f"{resultado['resumen']['pps_resultante']} palabras/s")
    print(json.dumps(resultado["resumen"], ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    sys.exit(main())
