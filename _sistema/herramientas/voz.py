"""Medidas de la voz y del fondo de un video: nivel, compresión, ritmo, pausas y tono
de la pista de voz (Demucs) y cuánto pesa el resto respecto de ella, cruzando la
separación de Demucs con la transcripción de WhisperX (A05).
Uso: python voz.py <voz.wav> <resto.wav> <whisperx.json> <salida.json>"""

import json
import sys
from pathlib import Path

import numpy as np
import parselmouth
import soundfile as sf

sys.path.insert(0, str(Path(__file__).resolve().parent))
from tecnico import ErrorTecnico, _loudness  # noqa: E402  (ebur128, S-002)

NULO_TONO = {"mediana_hz": None, "rango_p10_p90_st": None, "movimiento_st_por_s": None}
PASO_TONO_S = 0.01
SALTOS_MAX_ST = 3.0  # más que esto en un paso de 10 ms es un error del detector


class ErrorVoz(Exception):
    """Falla esperada: se avisa por stderr, se sale con código 1 y NO se escribe el JSON."""


def _r1(valor):
    return None if valor is None else round(float(valor), 1)


def _mono(ruta):
    """Una sola copia de la pista en memoria: mono float32 a la frecuencia original."""
    datos, sr = sf.read(str(ruta), dtype="float32", always_2d=True)
    return datos.mean(axis=1) if datos.shape[1] > 1 else datos[:, 0], sr


def _rms_dbfs(muestra):
    if muestra.size == 0:
        return None
    # ponytail: el cuadrado deja un temporal del tamaño de la muestra (109 MB en
    # 10 min a 44,1 kHz); trocear solo si alguna vez no entra en RAM.
    rms = float(np.sqrt(np.mean(np.square(muestra), dtype=np.float64)))
    return None if rms <= 0 else float(20.0 * np.log10(rms))


def _palabras(transcripcion):
    """[(start, end)] de las palabras con `start`; el resto se ignora (S-007)."""
    fuera = []
    for segmento in transcripcion.get("segments") or []:
        for palabra in segmento.get("words") or []:
            inicio = palabra.get("start")
            if inicio is None:
                continue
            fin = palabra.get("end")
            fuera.append((float(inicio), float(fin) if fin is not None else float(inicio)))
    return sorted(fuera)


def _huecos(palabras):
    """Pausa entre palabras consecutivas; un solape negativo cuenta como 0."""
    return np.array([max(0.0, palabras[i + 1][0] - palabras[i][1])
                     for i in range(len(palabras) - 1)])


def _habla(palabras):
    if not palabras:
        return {"palabras": 0, "duracion_s": None, "palabras_por_s": None,
                "tiempo_hablando_pct": None}
    duracion = palabras[-1][1] - palabras[0][0]
    hablado = sum(fin - inicio for inicio, fin in palabras)
    return {"palabras": len(palabras),
            "duracion_s": _r1(duracion),
            "palabras_por_s": (round(len(palabras) / duracion, 2)
                               if duracion > 0 else None),
            "tiempo_hablando_pct": _r1(hablado / duracion * 100) if duracion > 0 else None}


def _pausas(huecos):
    if huecos.size == 0:
        return {"n_mas_03": 0, "n_mas_06": 0, "mediana_entre_palabras_s": None,
                "p90_entre_palabras_s": None, "max_s": None}
    return {"n_mas_03": int((huecos > 0.3).sum()),
            "n_mas_06": int((huecos > 0.6).sum()),
            "mediana_entre_palabras_s": _r1(np.median(huecos)),
            "p90_entre_palabras_s": _r1(np.percentile(huecos, 90)),
            "max_s": _r1(huecos.max())}


def _fondo(voz, sr, resto, palabras, huecos):
    """RMS del resto en las pausas y bajo las palabras, contra el RMS de la voz."""
    # Pausas de más de 0,6 s, recortando 0,1 s de cada borde (bordes de palabra).
    largas = [(palabras[i][1], palabras[i + 1][0])
              for i in range(len(palabras) - 1) if huecos[i] > 0.6]
    trozos = [resto[int((a + 0.1) * sr):int((b - 0.1) * sr)] for a, b in largas]
    trozos = [t for t in trozos if t.size]
    en_pausas = _rms_dbfs(np.concatenate(trozos)) if trozos else None

    # Con más de 500 palabras se muestrea una de cada 20 (el RMS no cambia).
    muestra = palabras if len(palabras) <= 500 else palabras[::20]
    bajo_palabras = [resto[int(a * sr):int(b * sr)] for a, b in muestra]
    bajo_palabras = [t for t in bajo_palabras if t.size]
    con_voz = _rms_dbfs(np.concatenate(bajo_palabras)) if bajo_palabras else None

    voz_dbfs = _rms_dbfs(voz)
    sobre = (voz_dbfs - en_pausas if voz_dbfs is not None and en_pausas is not None
             else None)
    return {"resto_en_pausas_dbfs": _r1(en_pausas),
            "resto_con_voz_dbfs": _r1(con_voz),
            "voz_dbfs": _r1(voz_dbfs),
            "voz_sobre_fondo_db": _r1(sobre)}


def _tono(voz, sr):
    """F0 con parselmouth (75-400 Hz, paso 10 ms) en semitonos."""
    f0 = parselmouth.Sound(voz, sampling_frequency=sr).to_pitch(
        time_step=PASO_TONO_S, pitch_floor=75.0, pitch_ceiling=400.0
    ).selected_array["frequency"]
    f0 = f0[f0 > 0]
    if f0.size == 0:
        return dict(NULO_TONO)
    st = 12.0 * np.log2(f0)
    p10, p90 = np.percentile(st, [10, 90])
    saltos = np.abs(np.diff(st))
    saltos = saltos[saltos <= SALTOS_MAX_ST]
    return {"mediana_hz": _r1(np.median(f0)),
            "rango_p10_p90_st": _r1(p90 - p10),
            "movimiento_st_por_s": (_r1(np.median(saltos) / PASO_TONO_S)
                                    if saltos.size else None)}


def medir(voz_ruta, resto_ruta, transcripcion_ruta, salida):
    for ruta in (voz_ruta, resto_ruta, transcripcion_ruta):
        if not ruta.is_file():
            raise ErrorVoz(f"no existe el archivo: {ruta}")
    try:
        transcripcion = json.loads(transcripcion_ruta.read_text(encoding="utf-8"))
    except ValueError as exc:
        raise ErrorVoz(f"la transcripción no es JSON: {transcripcion_ruta}: {exc}") from exc

    voz, sr = _mono(voz_ruta)
    resto, _ = _mono(resto_ruta)
    palabras = _palabras(transcripcion)
    huecos = _huecos(palabras)

    try:
        resultado = {"voz": _loudness(voz_ruta, 0), "resto": _loudness(resto_ruta, 0),
                     "fondo": _fondo(voz, sr, resto, palabras, huecos),
                     "habla": _habla(palabras), "pausas": _pausas(huecos)}
    except ErrorTecnico as exc:
        raise ErrorVoz(str(exc)) from exc

    del resto  # el tono de parselmouth copia el audio entero: liberar antes
    resultado["tono"] = _tono(voz, sr)

    salida.parent.mkdir(parents=True, exist_ok=True)
    salida.write_text(json.dumps(resultado, indent=2, ensure_ascii=False) + "\n",
                      encoding="utf-8")


def main(argv=None):
    args = sys.argv[1:] if argv is None else argv
    if len(args) != 4:
        print("uso: voz.py <voz.wav> <resto.wav> <whisperx.json> <salida.json>",
              file=sys.stderr)
        return 1
    try:
        medir(Path(args[0]), Path(args[1]), Path(args[2]), Path(args[3]))
    except (ErrorVoz, OSError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    print(f"OK {args[3]}")
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    sys.exit(main())
