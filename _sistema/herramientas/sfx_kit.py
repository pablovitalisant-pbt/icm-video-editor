"""sfx_kit.py (S-031) — genera el kit de efectos de sonido del estilo (B11, EDITING_STYLE §9).

Los sonidos del referente no se pueden usar (son de otro): acá se sintetizan con numpy y
soundfile, con semilla fija. Son del estilo, sin licencias, y se regeneran iguales.

Uso:
    python _sistema/herramientas/sfx_kit.py <carpeta_salida> [--semilla 7]

Escribe 48 kHz, 24 bits, mono: golpe_grave, drop, ping, click, tics, whoosh y cierre,
todos con el pico en -3 dBFS y sin corriente continua, más kit.json (tipo, duración,
pico, banda y descripción de cada uno).
"""

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import soundfile as sf

SR = 48000
PICO = 10 ** (-3 / 20)                     # -3 dBFS


def _barrido(n, f_ini, f_fin):
    """Corte que barre exponencialmente de f_ini a f_fin a lo largo de n muestras."""
    return f_ini * (f_fin / f_ini) ** (np.arange(n) / max(n - 1, 1))


def _pasa_bajos(x, fc):
    """Filtro de un polo (una pasada) con corte fc: un escalar o un valor por muestra."""
    a = 1.0 - np.exp(-2.0 * np.pi * np.asarray(fc, dtype=float) / SR)
    coef = np.broadcast_to(a, np.shape(x)).tolist()
    y, estado = [0.0] * len(x), 0.0
    for i, v in enumerate(np.asarray(x, dtype=float).tolist()):
        estado += coef[i] * (v - estado)
        y[i] = estado
    return np.asarray(y)


def _pasa_altos(x, fc):
    """Complemento del pasa bajos: quita la corriente continua por construcción."""
    return x - _pasa_bajos(x, fc)


def _fundido(x, ms=10):
    """Fundido de salida lineal: sin clic al final."""
    n = min(int(SR * ms / 1000), len(x))
    x = np.asarray(x, dtype=float).copy()
    x[-n:] *= np.linspace(1.0, 0.0, n)
    return x


def _cierra(x, fundido=True):
    """Fundido, sin corriente continua, normalizado al pico (-3 dBFS)."""
    x = _fundido(x) if fundido else np.asarray(x, dtype=float)
    x = x - x.mean()
    return x / np.abs(x).max() * PICO


def _banda(x):
    """Banda (5 %-95 % de la energía) donde está la mayor parte de la energía, en Hz."""
    p = np.abs(np.fft.rfft(x * np.hanning(len(x)))) ** 2
    f = np.fft.rfftfreq(len(x), 1 / SR)
    c = np.cumsum(p) / p.sum()
    return [int(f[np.searchsorted(c, 0.05)]), int(f[np.searchsorted(c, 0.95)])]


def golpe_grave(rng, dur=0.30):
    """Seno que cae de 110 a 45 Hz con caída exponencial + un clic grave muy corto."""
    n = int(SR * dur)
    t = np.arange(n) / SR
    fase = 2 * np.pi * np.cumsum(_barrido(n, 110.0, 45.0)) / SR
    env = np.exp(-t / 0.06) * np.minimum(t / 0.003, 1.0)
    nc = int(0.003 * SR)
    clic = _pasa_bajos(rng.standard_normal(nc), 150.0) * np.linspace(1.0, 0.0, nc)
    x = np.sin(fase) * env
    x[:nc] += clic / np.abs(clic).max() * 0.6
    return x, "Golpe grave: impacto de ~0,3 s (20-150 Hz); abre cortes a otro tipo de imagen y entradas de gráfico."


def drop(rng, dur=2.70):
    """Barrido de ruido de 6 kHz a 200 Hz (0,6 s) que termina en un retumbo de 45 Hz."""
    n, n_bar = int(SR * dur), int(0.60 * SR)
    ruido = _pasa_bajos(rng.standard_normal(n_bar), _barrido(n_bar, 6000.0, 200.0))
    tr = np.arange(n - n_bar) / SR
    x = np.zeros(n)
    x[:n_bar] = ruido / np.abs(ruido).max()
    x[n_bar:] = np.sin(2 * np.pi * 45.0 * tr) * np.exp(-tr / 0.4) * np.minimum(tr / 0.01, 1.0)
    return x, "Drop con retumbo: barrido de agudo a grave (0,6 s) que queda como retumbo de 45 Hz (~2,1 s); una vez, en la frase más fuerte del gancho."


def ping(rng, dur=0.25):
    """Tono corto y limpio de 1.600 Hz con su armónico suave, caída exponencial."""
    t = np.arange(int(SR * dur)) / SR
    env = np.exp(-t / 0.045) * np.minimum(t / 0.002, 1.0)
    x = (np.sin(2 * np.pi * 1600.0 * t) + 0.3 * np.sin(2 * np.pi * 3200.0 * t)) * env
    return x, "Ping: tono corto y limpio (1.600 Hz con su armónico), ~0,25 s; al aparecer una frase clave o una cifra."


def click(rng, dur=0.003):
    """Tic agudo muy corto: 3 ms de ruido filtrado por encima de 4 kHz."""
    n = int(SR * dur)
    x = _pasa_altos(rng.standard_normal(n), 4000.0) * np.hanning(n)
    return x, "Click: tic agudo muy corto (3 ms, ruido sobre 4 kHz); al aparecer una frase clave o una cifra."


def tics(rng, dur=1.0, cuantos=12):
    """Tics agudos seguidos: 12 clicks en 1,0 s."""
    n, nc = int(SR * dur), int(0.004 * SR)
    x = np.zeros(n)
    for k in range(cuantos):
        i = int(round(k * (dur / cuantos) * SR))
        c = _pasa_altos(rng.standard_normal(nc), 5000.0) * np.hanning(nc)
        x[i:i + nc] += c / np.abs(c).max() * (0.9 if k % 2 else 1.0)
    return x, "Tics de contador: 12 tics agudos seguidos en ~1 s; mientras corre un contador."


def whoosh(rng, dur=0.35):
    """Ráfaga de ruido con paso de banda que barre de ~800 Hz a ~5 kHz, envolvente de campana."""
    n = int(SR * dur)
    ruido = rng.standard_normal(n)
    banda = _pasa_bajos(ruido, _barrido(n, 2000.0, 8000.0)) - _pasa_bajos(ruido, _barrido(n, 800.0, 4000.0))
    env = np.sin(np.pi * np.arange(n) / n) ** 2
    return banda / np.abs(banda).max() * env, "Whoosh: ráfaga corta de ruido agudo (paso de banda que barre de ~800 Hz a ~5 kHz), 0,35 s; al volver de gráficos o b-roll a la persona."


def cierre(rng, dur=0.25):
    """Aleteo agudo corto: 3 pulsos de ~3 kHz de 40 ms."""
    n, npulso = int(SR * dur), int(0.040 * SR)
    x = np.zeros(n)
    for k in range(3):
        i = int(round(k * 0.075 * SR))
        x[i:i + npulso] += np.sin(2 * np.pi * 3000.0 * np.arange(npulso) / SR) * np.hanning(npulso)
    return x, "Cierre: aleteo agudo corto (3 pulsos de ~3 kHz), ~0,25 s; con el fundido final."


def generar(carpeta, semilla=7):
    """Escribe los 7 WAV y kit.json en la carpeta. Devuelve el diccionario del kit.json."""
    carpeta = Path(carpeta)
    carpeta.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(semilla)
    piezas = [("golpe_grave", golpe_grave), ("drop", drop), ("ping", ping),
              ("click", click), ("tics", tics), ("whoosh", whoosh), ("cierre", cierre)]
    archivos = {}
    for nombre, sintetizar in piezas:
        x, descripcion = sintetizar(rng)
        x = _cierra(x, fundido=nombre not in ("click", "tics"))
        sf.write(str(carpeta / f"{nombre}.wav"), x, SR, subtype="PCM_24")
        archivos[nombre] = {
            "tipo": nombre,
            "duracion_s": round(len(x) / SR, 3),
            "pico_dbfs": round(float(20 * np.log10(np.abs(x).max())), 2),
            "banda_hz": _banda(x),
            "descripcion": descripcion,
        }
    (carpeta / "kit.json").write_text(
        json.dumps({"semilla": semilla, "sample_rate": SR, "archivos": archivos},
                   ensure_ascii=False, indent=2), encoding="utf-8")
    return archivos


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser(description="Genera el kit de efectos de sonido del estilo (B11).")
    p.add_argument("carpeta")
    p.add_argument("--semilla", type=int, default=7, help="semilla de la síntesis (7 por defecto)")
    a = p.parse_args()
    archivos = generar(a.carpeta, a.semilla)
    print(f"OK {len(archivos)} sonidos -> {Path(a.carpeta) / 'kit.json'}")


if __name__ == "__main__":
    main()
