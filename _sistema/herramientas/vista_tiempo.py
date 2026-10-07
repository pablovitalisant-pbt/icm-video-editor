"""Tira de cuadros, onda del audio y palabras de un tramo de un video (S-096).

Uso:
    python vista_tiempo.py <video> <desde> <hasta> <salida.png>
        [--cuadros 10] [--palabras <json>] [--marcas <t1,t2,...>] [--titulo <texto>]

Se mira un tramo del video ya renderizado: N cuadros repartidos en el tramo, la
envolvente del audio y las palabras dichas, en una sola imagen.
"""

import argparse
import io
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ANCHO_CUADRO, SEPARACION = 320, 6
ALTO_ONDA, ALTO_EJE, ALTO_RENGLON, RENGLONES = 140, 22, 22, 3
HUECO, FUENTE = 0.4, 18
FONDO, FONDO_ONDA, FONDO_HUECO = (24, 24, 28), (14, 14, 18), (46, 46, 58)
ONDA, TEXTO, ROJO = (90, 190, 255), (235, 235, 235), (255, 0, 0)


def _ffprobe(video):
    """(duracion del contenedor, fps); ValueError si no se puede leer."""
    r = subprocess.run(["ffprobe", "-v", "error", "-of", "json", "-show_entries",
                        "format=duration:stream=codec_type,r_frame_rate", str(video)],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    try:
        datos = json.loads(r.stdout) if r.returncode == 0 else {}
        duracion = float(datos["format"]["duration"])
        if duracion <= 0:
            raise ValueError
    except (KeyError, TypeError, ValueError):
        raise ValueError(f"no se puede leer el video: {video}")
    fps = 30.0
    for pista in datos.get("streams", []):
        if pista.get("codec_type") == "video" and "/" in str(pista.get("r_frame_rate", "")):
            num, _, den = str(pista["r_frame_rate"]).partition("/")
            fps = float(num) / float(den) if float(den or 0) else fps
            break
    return duracion, fps


def _tiempos(desde, hasta, n, fps):
    if n == 1:
        return [(desde + hasta) / 2]
    paso = (hasta - 1 / fps - desde) / (n - 1)
    return [desde + i * paso for i in range(n)]


def _un_cuadro(video, t):
    """PNG del cuadro en t (bytes) o None. La busqueda va antes de -i."""
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", str(video), "-frames:v", "1",
                        "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True)
    return r.stdout or None


def _cuadros(video, tiempos, desde, fps):
    imagenes = []
    for t in tiempos:
        datos = _un_cuadro(video, t) or (_un_cuadro(video, t - 1 / fps) if t > desde else None)
        if datos:
            img = Image.open(io.BytesIO(datos)).convert("RGB")
        else:
            img = imagenes[-1].copy() if imagenes else Image.new("RGB", (ANCHO_CUADRO, 180))
        alto = max(2, round(img.height * ANCHO_CUADRO / img.width))
        imagenes.append(img.resize((ANCHO_CUADRO, alto + alto % 2), Image.LANCZOS))
    return imagenes


def _envolvente(video, desde, hasta, ancho):
    """Valor absoluto maximo por columna, normalizado; None si no hay audio."""
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{desde:.3f}", "-t", f"{hasta - desde:.3f}",
                        "-i", str(video), "-ac", "1", "-ar", "8000", "-f", "f32le", "-"],
                       capture_output=True)
    muestras = np.frombuffer(r.stdout, dtype="<f4")
    if muestras.size == 0:
        return None
    env = np.zeros(ancho, dtype="float32")
    np.maximum.at(env, np.arange(muestras.size) * ancho // muestras.size, np.abs(muestras))
    return env / env.max() if env.max() > 0 else env


def _palabras(origen, desde, hasta):
    if origen is None:
        return []
    ruta = Path(origen)
    if not ruta.exists():
        raise ValueError(f"--palabras no existe: {origen}")
    try:
        datos = json.loads(ruta.read_text(encoding="utf-8"))
    except (OSError, ValueError, UnicodeDecodeError):
        raise ValueError(f"--palabras no es JSON: {origen}")
    if isinstance(datos, dict):
        claves, lista = ("texto", "montaje_inicio", "montaje_fin"), datos.get("palabras") or []
    elif isinstance(datos, list):
        claves, lista = ("texto", "inicio", "fin"), datos
    else:
        claves, lista = (), []
    pares = [tuple(w.get(c) for c in claves) for w in lista if isinstance(w, dict)]
    if not pares:
        raise ValueError(f"--palabras no trae palabras: {origen}")
    dichas = []
    for texto, inicio, fin in pares:
        try:
            inicio, fin = float(inicio), float(fin)
        except (TypeError, ValueError):
            continue
        if texto and fin > desde and inicio < hasta:
            dichas.append((str(texto), inicio, fin))
    return sorted(dichas, key=lambda w: w[1])


def _fuente():
    """Fuente con tildes, ñ y guion largo; la de Pillow no los trae."""
    for ruta in ("C:/Windows/Fonts/segoeui.ttf", "C:/Windows/Fonts/arial.ttf"):
        if Path(ruta).exists():
            return ImageFont.truetype(ruta, FUENTE)
    return ImageFont.load_default(size=FUENTE)


def vista(video, desde, hasta, salida, cuadros=10, palabras=None, marcas=None, titulo=None):
    """Dibuja el tramo y devuelve {"salida", "desde", "hasta", "cuadros", "marcas"}."""
    video = Path(video)
    duracion, fps = _ffprobe(video)
    try:
        desde, hasta = float(desde), float(hasta)
    except (TypeError, ValueError):
        raise ValueError(f"tramo inválido: {desde}-{hasta}")
    desde, hasta = min(max(0.0, desde), duracion), min(max(0.0, hasta), duracion)
    if hasta - desde < 0.1:
        raise ValueError(f"tramo vacío: {desde}-{hasta}")
    if not 1 <= int(cuadros) <= 24:
        raise ValueError(f"--cuadros fuera de rango (1 a 24): {cuadros}")
    dentro = []
    for marca in marcas or []:
        try:
            t = float(marca)
        except (TypeError, ValueError):
            raise ValueError(f"--marcas no son números: {marca}")
        if desde <= t <= hasta:
            dentro.append(t)
    marcas, dichas = dentro, _palabras(palabras, desde, hasta)

    tiempos = _tiempos(desde, hasta, int(cuadros), fps)
    imagenes = _cuadros(video, tiempos, desde, fps)
    n, largo = len(tiempos), hasta - desde
    ancho = n * ANCHO_CUADRO + (n - 1) * SEPARACION
    alto_cuadro = max(im.height for im in imagenes)
    y_tira = 30 if titulo else 0
    y_onda = y_tira + alto_cuadro + ALTO_RENGLON
    y_palabras = y_onda + ALTO_ONDA + ALTO_EJE
    alto = y_palabras + (RENGLONES * ALTO_RENGLON if dichas else 0)
    img = Image.new("RGB", (ancho, alto), FONDO)
    dibujo, fuente = ImageDraw.Draw(img), _fuente()

    if titulo:
        dibujo.text((8, 6), f"{titulo} · {desde:.2f}–{hasta:.2f} s", fill=TEXTO, font=fuente)
    paso = (hasta - 1 / fps - desde) / (n - 1) if n > 1 else largo
    for i, im in enumerate(imagenes):
        x = i * (ANCHO_CUADRO + SEPARACION)
        img.paste(im, (x, y_tira))
        dibujo.text((x + 4, y_tira + im.height + 2), f"{tiempos[i]:.2f}", fill=TEXTO, font=fuente)
    for marca in marcas:
        i = min(range(n), key=lambda k: abs(tiempos[k] - marca))
        if abs(tiempos[i] - marca) < paso / 2:
            x = i * (ANCHO_CUADRO + SEPARACION)
            dibujo.rectangle([x, y_tira, x + ANCHO_CUADRO - 1, y_tira + alto_cuadro - 1],
                             outline=ROJO, width=4)

    dibujo.rectangle([0, y_onda, ancho - 1, y_onda + ALTO_ONDA - 1], fill=FONDO_ONDA)
    centro = y_onda + ALTO_ONDA // 2
    for (_, _, fin), (_, inicio, _) in zip(dichas, dichas[1:]):
        if inicio - fin >= HUECO:
            dibujo.rectangle([int((fin - desde) / largo * ancho), y_onda,
                              int((inicio - desde) / largo * ancho), y_onda + ALTO_ONDA - 1], fill=FONDO_HUECO)
    env = _envolvente(video, desde, hasta, ancho)
    if env is None:
        dibujo.text((8, y_onda + 6), "sin audio", fill=TEXTO, font=fuente)
    else:
        tope = ALTO_ONDA // 2 - 2
        for x in range(ancho):
            a = float(env[x]) * tope
            dibujo.line([(x, centro - a), (x, centro + a)], fill=ONDA)
    for segundo in range(int(desde) + 1, int(hasta) + 1):
        x = int((segundo - desde) / largo * ancho)
        dibujo.line([(x, y_onda + ALTO_ONDA - 8), (x, y_onda + ALTO_ONDA - 1)], fill=TEXTO)
        dibujo.text((x + 2, y_onda + ALTO_ONDA + 1), str(segundo), fill=TEXTO, font=fuente)

    fin_renglon = [None] * RENGLONES
    for texto, inicio, _ in dichas:
        x = int((inicio - desde) / largo * ancho)
        k = 0
        while k < RENGLONES and fin_renglon[k] is not None and x < fin_renglon[k]:
            k += 1
        if k == RENGLONES:
            continue
        dibujo.text((x, y_palabras + k * ALTO_RENGLON), texto, fill=TEXTO, font=fuente)
        fin_renglon[k] = x + dibujo.textlength(texto, font=fuente)
    for marca in marcas:
        x = min(ancho - 1, int((marca - desde) / largo * ancho))
        dibujo.line([(x, y_onda), (x, alto - 1)], fill=ROJO, width=2)

    salida = Path(salida)
    salida.parent.mkdir(parents=True, exist_ok=True)
    img.save(salida, "PNG")
    return {"salida": str(salida), "desde": desde, "hasta": hasta, "cuadros": tiempos, "marcas": marcas}


def main(argv=None):
    analizador = argparse.ArgumentParser(description="Vista de un tramo: cuadros, onda y palabras.")
    for nombre in ("video", "desde", "hasta", "salida"):
        analizador.add_argument(nombre)
    analizador.add_argument("--cuadros", type=int, default=10)
    for nombre in ("--palabras", "--marcas", "--titulo"):
        analizador.add_argument(nombre)
    args = analizador.parse_args(argv)
    try:
        datos = vista(args.video, args.desde, args.hasta, args.salida, cuadros=args.cuadros,
                      palabras=args.palabras, marcas=args.marcas.split(",") if args.marcas else None,
                      titulo=args.titulo)
    except ValueError as error:
        print(error)
        return 2
    print(f"OK {datos['salida']}: {len(datos['cuadros'])} cuadros, {datos['desde']}-{datos['hasta']} s")
    return 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
