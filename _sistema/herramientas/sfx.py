"""Sonidos que no son voz (A05): impactos, whooshes, tics, clicks, foley de la pista "resto"
que deja Demucs. Los mide (inicio, duración, banda), los relaciona con los cambios de imagen
y las palabras (eventos.py), y arma hojas de espectrogramas para clasificarlos mirando. Uso:
python sfx.py <resto.wav> <carpeta> [--eventos <c>] [--transcript <json>] [--umbral 18]
"""

import argparse
import json
import statistics
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")  # sin ventana: solo se guardan PNG
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import soundfile as sf  # noqa: E402

import eventos  # misma carpeta: _anotar (regla de palabras) y ErrorEventos

VENTANA_S, SUBIDA_DB = 0.05, 10.0   # ventana de análisis sin solapar; "no hay sonido" ≤ 10 dB
ATRAS_S, TOPE_DUR_S, SALTAR_VENTANAS, CERCA_S = 0.3, 3.0, 6, 1.0  # subida atrás, tope, salto, cercanía
HOJA_S, MARGEN_HOJA_S, COLUMNAS, FILAS, NFFT = 1.5, 0.3, 4, 6, 1024
BANDAS = {"sub": (20, 150), "medio": (150, 3000), "agudo": (3000, 16000)}
UMBRAL = 18.0
BLOQUE = 1 << 20  # muestras por lectura: 10 min a 44,1 kHz no entran 2 veces en memoria


def _leer(ruta):
    """Mono float32 (promedio de canales), por bloques: nunca hay 2 copias en memoria."""
    with sf.SoundFile(str(ruta)) as f:
        sr, mono, leidos = f.samplerate, np.empty(len(f), dtype="float32"), 0
        while leidos < len(mono):
            bloque = f.read(BLOQUE, dtype="float32", always_2d=True)
            if not len(bloque):
                break
            mono[leidos:leidos + len(bloque)] = bloque.mean(axis=1)
            leidos += len(bloque)
    return mono[:leidos], sr


def _energias(mono, sr):
    """Energía en dB por ventana de 50 ms (Hann, FFT): total y por banda; `base` = mediana
    de la total, el piso del archivo."""
    n = int(round(VENTANA_S * sr))
    m = len(mono) // n
    if m < 3:
        raise eventos.ErrorEventos(f"audio demasiado corto: {len(mono) / sr:.2f} s")
    mag = np.abs(np.fft.rfft(mono[:m * n].reshape(m, n) * np.hanning(n), axis=1))
    frec = np.fft.rfftfreq(n, 1 / sr)
    db = lambda suma: 20 * np.log10(suma + 1e-9)  # noqa: E731
    total = db(mag.sum(axis=1))
    bandas = {nombre: db(mag[:, (frec >= lo) & (frec <= hi)].sum(axis=1))
              for nombre, (lo, hi) in BANDAS.items()}
    return total, bandas, float(np.median(total))


def _candidatos(sobre, umbral):
    """Ventanas sobre el umbral que son máximo local (≥ sus 2 vecinos; fuera del audio cuenta
    como -inf, así la primera y la última también pueden serlo). Tras aceptar una se saltan
    6 ventanas (0,3 s): un golpe con cola es un solo sonido."""
    ext = np.concatenate(([-np.inf], sobre, [-np.inf]))
    indices, i = [], 0
    while i < len(sobre):
        if ext[i + 1] > umbral and ext[i + 1] >= ext[i] and ext[i + 1] >= ext[i + 2]:
            indices.append(i)
            i += SALTAR_VENTANAS + 1
            continue
        i += 1
    return indices


def _sonido(n, i, sobre, bandas, m):
    """Un candidato: pico, banda dominante, inicio (se sube desde ≤ 10 dB hasta 0,3 s atrás)
    y duración hasta que vuelve a ≤ 10 dB (tope 3 s)."""
    atras, j = int(round(ATRAS_S / VENTANA_S)), i
    while j >= max(0, i - atras) and sobre[j] > SUBIDA_DB:
        j -= 1
    inicio, k = min(i, j + 1), i + 1
    while k < m and sobre[k] > SUBIDA_DB:
        k += 1
    return {"n": n, "pico_s": round(i * VENTANA_S, 6),
            "sobre_base_db": round(float(sobre[i]), 3),
            "banda": max(BANDAS, key=lambda b: bandas[b][i]),
            "inicio_s": round(inicio * VENTANA_S, 6),
            "dur_s": round(min((k - inicio) * VENTANA_S, TOPE_DUR_S), 6)}


def _cambios(carpeta):
    """Cambios de imagen de eventos.py (y de suaves.py si está), {origen, n, t} por tiempo."""
    json_ = carpeta / "eventos.json"
    if not json_.is_file():
        raise eventos.ErrorEventos(f"falta eventos.json en {carpeta}: corre eventos.py primero")
    cambios = [{"origen": "evento", "n": e["n"], "t": e["inicio_s"]} for e in
               json.loads(json_.read_text(encoding="utf-8")).get("eventos") or []]
    suaves = carpeta / "suaves.json"
    if suaves.is_file():
        cambios += [{"origen": "suave", "n": c["n"], "t": c["t"]} for c in
                    json.loads(suaves.read_text(encoding="utf-8")).get("suaves") or []]
    return sorted(cambios, key=lambda c: c["t"])


def _anotar_cambios(sonidos, cambios):
    """Cambio visual más cercano a cada inicio; a más de 1 s no es "cercano" y queda null."""
    for s in sonidos:
        c = min(cambios, key=lambda c: abs(c["t"] - s["inicio_s"])) if cambios else None
        s["evento_cercano"] = c if c and abs(c["t"] - s["inicio_s"]) <= CERCA_S else None
        s["delta_evento_ms"] = (round((c["t"] - s["inicio_s"]) * 1000)
                                if s["evento_cercano"] else None)


def _hojas(sonidos, mono, sr, carpeta):
    """Una celda por sonido: espectrograma (eje de frecuencia logarítmico) de 1,5 s desde
    0,3 s antes del inicio, con una línea en el inicio. 24 por hoja (4 columnas × 6 filas)."""
    hojas, por_hoja = carpeta / "hojas", COLUMNAS * FILAS
    hojas.mkdir(parents=True, exist_ok=True)
    for indice, inicio in enumerate(range(0, len(sonidos), por_hoja), 1):
        figura, ejes = plt.subplots(FILAS, COLUMNAS, figsize=(COLUMNAS * 3.4, FILAS * 2.2))
        celdas, bloque = list(ejes.ravel()), sonidos[inicio:inicio + por_hoja]
        for eje, s in zip(celdas, bloque):
            desde = max(0.0, s["inicio_s"] - MARGEN_HOJA_S)
            a = int(round(desde * sr))
            eje.specgram(mono[a:a + int(round(HOJA_S * sr))], NFFT=NFFT, Fs=sr,
                         noverlap=NFFT // 2, cmap="magma")
            eje.set_yscale("log")
            eje.set_ylim(20, 16000)
            eje.axvline(s["inicio_s"] - desde, color="cyan", linewidth=0.8)
            palabra = f'"{s["palabra_despues"]}"' if s["palabra_despues"] else "-"
            ev = f'(ev {s["evento_cercano"]["n"]})' if s["evento_cercano"] else ""
            eje.set_title(f'#{s["n"]} {s["inicio_s"]:.2f}s {s["banda"]} '
                          f'+{s["sobre_base_db"]:.1f} {palabra} {ev}'.strip(), fontsize=6)
            eje.tick_params(labelsize=5)
        for eje in celdas[len(bloque):]: eje.axis("off")
        figura.tight_layout()
        figura.savefig(hojas / f"sfx_{indice:02d}.png", dpi=90)
        plt.close(figura)


def analizar(ruta, carpeta, eventos_dir=None, transcript=None, umbral=UMBRAL):
    if not ruta.is_file():
        raise eventos.ErrorEventos(f"no existe el archivo: {ruta}")
    carpeta.mkdir(parents=True, exist_ok=True)
    try:
        mono, sr = _leer(ruta)
    except Exception as exc:  # vacío, corrupto, formato que soundfile no lee
        raise eventos.ErrorEventos(f"no se pudo leer {ruta}: {exc}") from exc
    total, bandas, base = _energias(mono, sr)  # audio corto: su propio ErrorEventos
    (carpeta / "sfx.json").unlink(missing_ok=True)  # idempotencia: se rehace solo lo propio
    for viejo in (carpeta / "hojas").glob("sfx_*.png"):  # (el glob de una carpeta que no
        viejo.unlink()                                   # existe no da nada)
    sobre = total - base
    sonidos = [_sonido(n, i, sobre, bandas, len(total))
               for n, i in enumerate(_candidatos(sobre, umbral), 1)]
    _anotar_cambios(sonidos, _cambios(Path(eventos_dir)) if eventos_dir else [])
    eventos._anotar(sonidos, transcript)  # misma regla de palabras que eventos.py
    if sonidos:
        _hojas(sonidos, mono, sr, carpeta)
    deltas = [s["delta_evento_ms"] for s in sonidos if s["delta_evento_ms"] is not None]
    resultado = {
        "archivo": str(ruta.resolve()), "umbral": umbral, "base_db": round(base, 3),
        "bandas": {b: list(r) for b, r in BANDAS.items()},
        "sonidos": sonidos,
        "resumen": {
            "n": len(sonidos),
            "por_banda": {b: sum(s["banda"] == b for s in sonidos) for b in BANDAS},
            "con_evento_cercano": sum(s["evento_cercano"] is not None for s in sonidos),
            "en_primeros_35s": sum(s["inicio_s"] < 35 for s in sonidos),
            "mediana_delta_evento_ms": (round(statistics.median(deltas), 1)
                                        if deltas else None),
        },
        "hojas": sorted(p.relative_to(carpeta).as_posix()
                        for p in (carpeta / "hojas").glob("sfx_*.png")),
    }
    (carpeta / "sfx.json").write_text(
        json.dumps(resultado, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return resultado


def main(argv=None):
    parser = argparse.ArgumentParser(description="Efectos de sonido de una pista sin voz.")
    parser.add_argument("resto")
    parser.add_argument("salida")
    parser.add_argument("--eventos")
    parser.add_argument("--transcript")
    parser.add_argument("--umbral", type=float, default=UMBRAL)
    args = parser.parse_args(argv)
    try:
        r = analizar(Path(args.resto), Path(args.salida), args.eventos, args.transcript,
                     args.umbral)
    except eventos.ErrorEventos as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    print(f"OK {r['resumen']['n']} sonidos -> {Path(args.salida) / 'sfx.json'}")
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    sys.exit(main())
