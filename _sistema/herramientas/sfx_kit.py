"""sfx_kit.py (S-031, S-039, S-069) — genera la biblioteca de efectos de sonido (B11,
EDITING_STYLE §9). Es global: cualquier estilo puede usar los sonidos de cualquier otro.

Los sonidos del referente no se pueden usar (son de otro): por defecto se sintetizan con
numpy y soundfile, con semilla fija (son de la biblioteca, sin licencias, y se regeneran
iguales). Si en la carpeta hay un `fuentes.json`, cada sonido que aparezca ahí se toma de
un archivo real (MP3/WAV) en vez de sintetizarse, con su fuente y licencia anotadas en
kit.json; los demás siguen sintetizados y salen byte a byte iguales que con la misma semilla.
Desde S-069 el nombre puede ser cualquiera con el patrón `^[a-z][a-z0-9_]*$`: los que no son
de los 7 son sonidos nuevos, tomados del archivo.

Uso:
    python _sistema/herramientas/sfx_kit.py <carpeta_salida> [--semilla 7]

Escribe 48 kHz, 24 bits, mono: los 7 de siempre (golpe_grave, drop, ping, click, tics,
whoosh, cierre) y cada nombre extra de `fuentes.json`, todos con el pico en -3 dBFS y sin
corriente continua, más kit.json (tipo, duración, pico, banda, `mas_fuerte_en_s`, `nivel_db`,
`pico_en_golpe` y descripción de cada uno).

S-079: una entrada de `fuentes.json` puede traer `"pico_en_golpe": true` (el sonido sube hacia
su golpe y su punto más fuerte no está al principio); así lo lee `mezclar.py` para colocarlo.

S-171: los originales (Pixabay, Mixkit) no van en git. Si falta uno, se baja de su `fuente.url`
una vez; si no baja, un nombre de los 7 usa su sintetizado (`"origen"` lo dice en kit.json) y
uno nuevo se omite con el aviso `FALTA <nombre>: <url>`. `--sin-red` no intenta bajar nada.
"""

import argparse
import json
import re
import subprocess
import sys
import urllib.request
from pathlib import Path

import numpy as np
import soundfile as sf

SR = 48000
PICO = 10 ** (-3 / 20)                     # -3 dBFS
NIVEL_DB = -14.0                           # nivel por defecto del catálogo, respecto de la voz

NOMBRES = ("golpe_grave", "drop", "ping", "click", "tics", "whoosh", "cierre")
PATRON = re.compile(r"^[a-z][a-z0-9_]*$")  # S-069: los nombres que acepta fuentes.json
AGENTE = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
          "(KHTML, like Gecko) Chrome/124.0 Safari/537.36")  # S-171: algunos servidores niegan otro
ORIGEN_SINTETIZADO = "sintetizado (falta el original)"


class ErrorSfx(Exception):
    """Entrada inválida: no se escribe nada (ni WAV ni kit.json)."""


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


def _mas_fuerte_en_s(x, ventana_s=0.05):
    """Inicio, en segundos, de la ventana de 50 ms con más energía (RMS). Sirve para alinear
    un sonido que crece. Redondeado a 2 decimales (S-069)."""
    v = int(ventana_s * SR)
    if len(x) <= v:
        return 0.0
    rms = [np.sqrt(np.mean(x[i:i + v] ** 2)) for i in range(0, len(x) - v + 1, v)]
    return round(float(np.argmax(rms)) * ventana_s, 2)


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


def _leer_fuentes(carpeta):
    """Las entradas de fuentes.json (vacío si no hay), validando nombres y forma."""
    ruta = carpeta / "fuentes.json"
    if not ruta.exists():
        return {}
    try:
        datos = json.loads(ruta.read_text(encoding="utf-8"))
    except (ValueError, OSError) as e:
        raise ErrorSfx(f"fuentes.json mal formado ({ruta}): {e}")
    if not isinstance(datos, dict):
        raise ErrorSfx(f"fuentes.json mal formado ({ruta}): se esperaba un objeto")
    for nombre, entrada in datos.items():
        # S-069: cualquier nombre con el patrón es un sonido más del kit (biblioteca global).
        if not PATRON.match(nombre):
            raise ErrorSfx(f"fuentes.json: '{nombre}' no es un nombre válido "
                           f"(se esperaba {PATRON.pattern})")
        if not isinstance(entrada, dict) or not entrada.get("archivo"):
            raise ErrorSfx(f"fuentes.json: '{nombre}' sin 'archivo'")
    return datos


def _decodificar(ruta):
    """Decodifica un archivo a mono 48 kHz float con FFmpeg."""
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(ruta), "-ac", "1",
                        "-ar", str(SR), "-f", "f32le", "-"], capture_output=True)
    if r.returncode != 0 or not r.stdout:
        raise ErrorSfx(f"FFmpeg no lee el archivo: {ruta}")
    return np.frombuffer(r.stdout, dtype="<f4").astype(float)


def _de_archivo(carpeta, entrada):
    """Señal 48 kHz mono lista (sin silencio inicial, sin CC, con tope y fundidos)."""
    ruta = carpeta / entrada["archivo"]
    if not ruta.exists():
        url = (entrada.get("fuente") or {}).get("url")
        raise ErrorSfx(f"no existe el archivo {ruta}" + (f" (fuente: {url})" if url else ""))
    x = _decodificar(ruta)
    pico = np.abs(x).max() if len(x) else 0.0
    if pico <= 0:
        raise ErrorSfx(f"el archivo es todo silencio (o está vacío): {ruta}")
    if entrada.get("quitar_silencio", True):
        x = x[np.argmax(np.abs(x) >= pico * 10 ** (-40 / 20)):]  # silencio del principio
    if entrada.get("desde_s"):
        x = x[int(round(float(entrada["desde_s"]) * SR)):]
    if not len(x):
        raise ErrorSfx(f"el archivo queda vacío después de desde_s: {ruta}")
    x = x - x.mean()
    max_s = entrada.get("max_s")
    if max_s and len(x) > max_s * SR:
        n = int(round(max_s * SR))
        f = min(int(0.3 * SR), int(max_s / 4 * SR))
        x = x[:n].copy()
        x[-f:] *= np.linspace(1.0, 0.0, f)
    x = _fundido(x, 5)
    return x / np.abs(x).max() * PICO


def _bajar(url, destino):
    """S-171: baja `url` a `destino` una vez (30 s, User-Agent de navegador). Si falla la red o
    lo que baja no es audio (Cloudflare contesta 200 con una página), lo deja como estaba y
    devuelve False. Escribe a un `.parcial` y lo renombra: nunca deja un original a medias."""
    destino.parent.mkdir(parents=True, exist_ok=True)
    try:
        pedido = urllib.request.Request(url, headers={"User-Agent": AGENTE})
        with urllib.request.urlopen(pedido, timeout=30) as r:
            datos = r.read()
    except Exception:  # red, 403, Cloudflare, tiempo: se cae al sintetizado
        return False
    parcial = destino.with_name(destino.name + ".parcial")
    try:
        parcial.write_bytes(datos)
        x = _decodificar(parcial)
        valido = len(x) and float(np.abs(x).max()) > 0
    except (OSError, ErrorSfx):
        valido = False
    if not valido:
        parcial.unlink(missing_ok=True)
        return False
    parcial.replace(destino)
    return True


def generar(carpeta, semilla=7, red=True):
    """Escribe los WAV y kit.json en la carpeta. Devuelve (archivos, cuántos de archivo)."""
    carpeta = Path(carpeta)
    fuentes = _leer_fuentes(carpeta)
    rng = np.random.default_rng(semilla)
    piezas = [("golpe_grave", golpe_grave), ("drop", drop), ("ping", ping),
              ("click", click), ("tics", tics), ("whoosh", whoosh), ("cierre", cierre)]
    sintetizados = [nombre for nombre, _ in piezas]
    # S-069: los 7 sintetizados y, después, cualquier otro nombre de fuentes.json.
    orden = sintetizados + [n for n in fuentes if n not in sintetizados]
    senales, meta, de_archivo = {}, {}, 0
    # Primero todo en memoria: si algo falla, no se escribe nada.
    for nombre, sintetizar in piezas:
        x, descripcion = sintetizar(rng)          # el rng se consume siempre, en el mismo orden
        entrada = fuentes.get(nombre)
        origen = None
        if entrada:
            descripcion = entrada.get("descripcion", descripcion)
            ruta = carpeta / entrada["archivo"]
            url = (entrada.get("fuente") or {}).get("url")
            if not ruta.exists() and red and url:
                _bajar(url, ruta)
            if ruta.exists():
                x = _de_archivo(carpeta, entrada)
                de_archivo += 1
            else:  # S-171: sin original y sin red, el sintetizado del mismo nombre
                x = _cierra(x, fundido=nombre not in ("click", "tics"))
                origen = ORIGEN_SINTETIZADO
        else:
            x = _cierra(x, fundido=nombre not in ("click", "tics"))
        senales[nombre] = x
        meta[nombre] = {"descripcion": descripcion,
                        "fuente": entrada.get("fuente") if entrada else None,
                        "origen": origen}
    for nombre in orden[len(piezas):]:
        entrada = fuentes[nombre]
        ruta = carpeta / entrada["archivo"]
        url = (entrada.get("fuente") or {}).get("url")
        if not ruta.exists() and red and url:
            _bajar(url, ruta)
        if not ruta.exists():  # S-171: sin original ni sintetizado, se omite y se avisa
            print(f"FALTA {nombre}: {url or entrada['archivo']}")
            continue
        senales[nombre] = _de_archivo(carpeta, entrada)
        meta[nombre] = {"descripcion": entrada.get("descripcion", f"Sonido de archivo: {nombre}"),
                        "fuente": entrada.get("fuente"), "origen": None}
        de_archivo += 1
    orden = [n for n in orden if n in senales]

    carpeta.mkdir(parents=True, exist_ok=True)
    archivos = {}
    for nombre in orden:
        x = senales[nombre]
        sf.write(str(carpeta / f"{nombre}.wav"), x, SR, subtype="PCM_24")
        entrada = {
            "tipo": nombre,
            "duracion_s": round(len(x) / SR, 3),
            "pico_dbfs": round(float(20 * np.log10(np.abs(x).max())), 2),
            "banda_hz": _banda(x),
            "mas_fuerte_en_s": _mas_fuerte_en_s(x),
            "nivel_db": float(fuentes.get(nombre, {}).get("nivel_db", NIVEL_DB)),
            # S-079: si el sonido sube hacia su golpe (los sintetizados no), lo dice la entrada.
            "pico_en_golpe": bool(fuentes.get(nombre, {}).get("pico_en_golpe", False)),
            "descripcion": meta[nombre]["descripcion"],
        }
        if meta[nombre]["fuente"]:
            entrada["fuente"] = meta[nombre]["fuente"]
        if meta[nombre]["origen"]:
            entrada["origen"] = meta[nombre]["origen"]
        archivos[nombre] = entrada
    (carpeta / "kit.json").write_text(
        json.dumps({"semilla": semilla, "sample_rate": SR, "archivos": archivos},
                   ensure_ascii=False, indent=2), encoding="utf-8")
    return archivos, de_archivo


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser(description="Genera el kit de efectos de sonido del estilo (B11).")
    p.add_argument("carpeta")
    p.add_argument("--semilla", type=int, default=7, help="semilla de la síntesis (7 por defecto)")
    p.add_argument("--sin-red", action="store_true",
                   help="no baja originales que falten (S-171)")
    a = p.parse_args()
    try:
        archivos, de_archivo = generar(a.carpeta, a.semilla, red=not a.sin_red)
    except ErrorSfx as e:
        print(f"ERROR: {e}", file=sys.stderr)
        return 1
    print(f"OK {len(archivos)} sonidos ({de_archivo} de archivo) -> {Path(a.carpeta) / 'kit.json'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
