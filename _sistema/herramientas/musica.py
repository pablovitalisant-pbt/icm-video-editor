"""Música en la pista "resto" (Demucs sin voz): tramos con música, nivel contra la voz,
cobertura, tempo y ducking. Uso: python musica.py <resto.wav> <voz.wav> <salida.json>
[--ventana 1.0] [--min_tramo 5.0]  (S-070)
"""

import json
import sys
from pathlib import Path

import numpy as np
import soundfile as sf

BLOQUE = 1 << 20
VENTANA_S, MIN_TRAMO_S = 1.0, 5.0
CUADRO_S, CONTEXTO_S, MARCO_S = 0.01, 6.0, 0.093
LAG_MIN_S, LAG_MAX_S = 0.33, 1.0           # 60 a 180 pulsos por minuto
BANDAS = ((150, 300), (300, 600), (600, 1200), (1200, 2400), (2400, 4000))
DB_MIN, VOZ_REF_PCT = -120.0, 75.0
NIVEL_BAJO_VOZ_REF_DB, NIVEL_BAJO_VOZ_VENTANA_DB = 26, 22
VOZ_CON_DB, VOZ_PAUSA_DB = 15, 30
TONAL_MIN, PULSO_MIN, COBERTURA_MIN = 0.45, 0.5, 0.25
HUECO_MAX_S, DUR_MAX_DIF_S = 1.0, 1.0


class ErrorMusica(Exception):
    """Falla esperada: se avisa por stderr, se sale con código 1 y NO se escribe el JSON."""


def _db(energia):
    """dBFS de una energía media, con piso (nunca −inf)."""
    return np.maximum(10.0 * np.log10(np.maximum(energia, 1e-12)), DB_MIN)


_mezcla_db = lambda energias: float(_db(np.mean(energias))) if len(energias) else None  # noqa: E731


def _leer(ruta):
    """Mono float32 (promedio de canales) por bloques: nunca hay 2 copias en memoria."""
    with sf.SoundFile(str(ruta)) as f:
        sr, mono, leidos = f.samplerate, np.empty(len(f), dtype="float32"), 0
        while leidos < len(mono):
            bloque = f.read(BLOQUE, dtype="float32", always_2d=True)
            if not len(bloque):
                break
            mono[leidos:leidos + len(bloque)] = bloque.mean(axis=1)
            leidos += len(bloque)
    return mono[:leidos], sr


def _ventanas(mono, sr, ventana_s):
    """Energía media de cada ventana (salto de media ventana) y el segundo donde empieza."""
    n = max(1, int(round(ventana_s * sr)))
    acum = np.concatenate(([0.0], np.cumsum(np.square(mono.astype("float64")))))
    inicios = np.arange(0, len(mono) - n + 1, max(1, n // 2))
    return (acum[inicios + n] - acum[inicios]) / n, inicios / sr


def _tonal(mono, sr, desde_s, largo_s):
    """1 − planitud por bandas del espectro de potencia promediado de la ventana."""
    n = int(round(MARCO_S * sr))
    i0, fin = int(round(desde_s * sr)), min(len(mono), int(round((desde_s + largo_s) * sr)))
    if n < 8 or fin - i0 < n:
        return 0.0
    vista = np.lib.stride_tricks.sliding_window_view(mono[i0:fin], n)[::n // 2]
    potencia = np.mean(np.abs(np.fft.rfft(vista * np.hanning(n), axis=1)) ** 2, axis=0)
    frec = np.fft.rfftfreq(n, 1 / sr)
    suma, pesos = 0.0, 0.0
    for lo, hi in BANDAS:
        banda = potencia[(frec >= lo) & (frec <= hi)]
        if banda.size >= 2 and banda.sum() > 0:   # banda vacía o en silencio: no pesa
            peso = float(banda.sum())
            suma, pesos = suma + min(float(np.exp(np.mean(np.log(banda + 1e-20))))
                                     / float(banda.mean()), 1.0) * peso, pesos + peso
    return 0.0 if pesos <= 0 else float(np.clip(1.0 - suma / pesos, 0.0, 1.0))


def _flujo(mono, sr):
    """Envolvente de ataques: subidas de la energía en dB entre cuadros de 10 ms."""
    n = max(1, int(round(CUADRO_S * sr)))
    m = len(mono) // n
    pot = np.mean(np.square(mono[:m * n].reshape(m, n).astype("float64")), axis=1)
    return np.maximum(0.0, np.diff(10.0 * np.log10(np.maximum(pot, 1e-12))))


def _autocorr(flujo, centro_s):
    """Autocorrelación normalizada del flujo en 6 s centrados, para 0,33 a 1,0 s."""
    ks = np.arange(int(round(LAG_MIN_S / CUADRO_S)), int(round(LAG_MAX_S / CUADRO_S)) + 1)
    retardos = ks * CUADRO_S
    mitad, c = int(round(CONTEXTO_S / 2 / CUADRO_S)), int(round(centro_s / CUADRO_S))
    x = flujo[max(0, c - mitad):c + mitad]
    base = float(np.dot(x, x)) if x.size else 0.0
    if base <= 0 or x.size <= ks[-1]:
        return retardos, np.zeros(retardos.size)
    return retardos, np.array([float(np.dot(x[:-k], x[k:])) / base for k in ks])


def _tramos(idx, t, ventana_s, min_tramo_s):
    """Ventanas con música seguidas (se unen huecos de hasta 1 s) que duran lo pedido."""
    grupos = [g for g in np.split(idx, np.nonzero(np.diff(t[idx]) > ventana_s
                                                  + HUECO_MAX_S)[0] + 1) if g.size]
    return [g for g in grupos if t[g[-1]] + ventana_s - t[g[0]] >= min_tramo_s]


def analizar(resto_ruta, voz_ruta, salida, ventana_s=VENTANA_S, min_tramo_s=MIN_TRAMO_S):
    for ruta in (resto_ruta, voz_ruta):
        if not ruta.is_file():
            raise ErrorMusica(f"no existe el archivo: {ruta}")
    resto, sr_r = _leer(resto_ruta)
    voz, sr_v = _leer(voz_ruta)
    dur = (len(resto) / sr_r, len(voz) / sr_v)
    if abs(dur[0] - dur[1]) > DUR_MAX_DIF_S:
        raise ErrorMusica("las pistas duran distinto: %.2f s y %.2f s" % dur)
    dur = min(dur)

    en_r, t = _ventanas(resto, sr_r, ventana_s)
    en_v, _ = _ventanas(voz, sr_v, ventana_s)
    m = min(len(en_r), len(en_v))
    if not m:
        raise ErrorMusica("las pistas son más cortas que una ventana")
    en_r, en_v, t = en_r[:m], en_v[:m], t[:m]

    resto_db, voz_db = _db(en_r), _db(en_v)
    voz_ref = float(np.percentile(voz_db, VOZ_REF_PCT))
    suficiente = ((resto_db > voz_ref - NIVEL_BAJO_VOZ_REF_DB)
                  & (resto_db > voz_db - NIVEL_BAJO_VOZ_VENTANA_DB))

    flujo, retardos = _flujo(resto, sr_r), np.empty(0)
    tonal, pulso, autocorr = np.zeros(m), np.zeros(m), {}
    for i in np.nonzero(suficiente)[0]:
        tonal[i] = _tonal(resto, sr_r, float(t[i]), ventana_s)
        retardos, valores = _autocorr(flujo, float(t[i]) + ventana_s / 2)
        pulso[i] = float(np.clip(valores.max(), 0.0, 1.0)) if valores.size else 0.0
        if tonal[i] >= TONAL_MIN or pulso[i] >= PULSO_MIN:
            autocorr[int(i)] = valores
    grupos = _tramos(sorted(autocorr), t, ventana_s, min_tramo_s)
    dentro = [i for g in grupos for i in g]  # el hueco unido no entra: no tiene datos
    suma = sum(autocorr[i] for i in dentro) if dentro else None
    tempo = (round(60.0 / float(retardos[int(np.argmax(suma))]), 1)
             if suma is not None and suma.max() > 0 else None)

    def _niveles(indices):
        """(dB del resto con voz, dB en pausas) en esas ventanas; `None` si falta un grupo."""
        con = [en_r[i] for i in indices if voz_db[i] > voz_ref - VOZ_CON_DB]
        pau = [en_r[i] for i in indices if voz_db[i] < voz_ref - VOZ_PAUSA_DB]
        c, p = _mezcla_db(con), _mezcla_db(pau)
        return (None, None) if c is None or p is None else (c, p)

    def _tramo(g):
        nivel = _mezcla_db(en_r[g])
        return {"desde_s": round(float(t[g[0]]), 2), "tonal": round(float(np.mean(tonal[g])), 2),
                "hasta_s": round(float(t[g[-1]] + ventana_s), 2),
                "pulso": round(float(np.max(pulso[g])), 2),
                "nivel_dbfs": round(nivel, 1),
                "bajo_la_voz_db": round(voz_ref - nivel, 1)}

    tramos = [_tramo(g) for g in grupos]
    cubierto = sum(tr["hasta_s"] - tr["desde_s"] for tr in tramos)
    con, en_pausas = _niveles(dentro)
    resultado = {
        "resto": str(resto_ruta), "voz": str(voz_ruta), "duracion_s": round(dur, 3),
        "voz_ref_dbfs": round(voz_ref, 1), "tramos": tramos, "tempo_bpm": tempo,
        "cobertura": round(cubierto / dur, 3), "hay_musica": cubierto / dur >= COBERTURA_MIN,
        "bajo_la_voz": (None if con is None else {"con_voz_dbfs": round(con, 1),
                                                  "en_pausas_dbfs": round(en_pausas, 1),
                                                  "ducking_db": round(en_pausas - con, 1)}),
        "constantes": {"nivel_bajo_voz_ref_db": NIVEL_BAJO_VOZ_REF_DB,
                       "nivel_bajo_voz_ventana_db": NIVEL_BAJO_VOZ_VENTANA_DB,
                       "tonal_min": TONAL_MIN, "pulso_min": PULSO_MIN,
                       "cobertura_min": COBERTURA_MIN},
    }
    salida.parent.mkdir(parents=True, exist_ok=True)
    salida.write_text(json.dumps(resultado, indent=2, ensure_ascii=False) + "\n",
                      encoding="utf-8")
    return resultado


def main(argv=None):
    args = sys.argv[1:] if argv is None else argv
    if len(args) < 3:
        print("uso: musica.py <resto.wav> <voz.wav> <salida.json> [--ventana] [--min_tramo]",
              file=sys.stderr)
        return 1
    opciones = dict(zip(args[3::2], args[4::2]))
    try:
        r = analizar(Path(args[0]), Path(args[1]), Path(args[2]),
                     float(opciones.get("--ventana", VENTANA_S)),
                     float(opciones.get("--min_tramo", MIN_TRAMO_S)))
    except (ErrorMusica, OSError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    print(f"OK hay_musica={'true' if r['hay_musica'] else 'false'} "
          f"cobertura={r['cobertura']:.2f} tramos={len(r['tramos'])} "
          f"tempo={r['tempo_bpm'] if r['tempo_bpm'] is not None else 'null'} -> {args[2]}")
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    sys.exit(main())
