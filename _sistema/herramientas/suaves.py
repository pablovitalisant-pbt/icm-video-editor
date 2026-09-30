"""Cambios visuales suaves (A04 paso 4): los que quedan por debajo del umbral de eventos.py
— picos aislados, rampas graduales, paneles que se arman de a poco, brillos — con hojas
antes/después para clasificarlos mirando. Lee la salida de eventos.py. Uso:
python suaves.py <video> <carpeta_eventos> [--transcript <whisperx.json>]
"""

import argparse
import json
import sys
from pathlib import Path

import eventos  # misma carpeta: _correr, _anotar, ErrorEventos y la geometría de las hojas
from PIL import Image, ImageDraw

PICO_MIN, VECINO_FACTOR, PICO_LEJOS_S = 1.5, 0.35, 0.5
VENTANA_S, GRADUAL_SUMA_MIN, GRADUAL_LEJOS_S = 0.5, 6.0, 0.6
PICO_PAUSA_S, GRADUAL_PAUSA_S = 0.12, 0.1
ANCHO_CUADRO, PARES_POR_FILA, FILAS = (eventos.ANCHO_CUADRO, eventos.PARES_POR_FILA,
                                       eventos.FILAS)
MARGEN, HUECO, ALTO_ETIQUETA = eventos.MARGEN, eventos.HUECO, eventos.ALTO_ETIQUETA

CRITERIOS = {
    "pico_min_puntaje": PICO_MIN, "pico_vecino_factor": VECINO_FACTOR,
    "pico_lejos_evento_s": PICO_LEJOS_S, "gradual_ventana_s": VENTANA_S,
    "gradual_suma_min": GRADUAL_SUMA_MIN, "gradual_lejos_s": GRADUAL_LEJOS_S,
    "pico_pausa_s": PICO_PAUSA_S, "gradual_pausa_s": GRADUAL_PAUSA_S,
}


def _leer(carpeta):
    """Lo que dejó eventos.py: [(t_s, puntaje)], umbral y los inicios de evento."""
    csv, js = carpeta / "puntajes.csv", carpeta / "eventos.json"
    if not csv.is_file() or not js.is_file():
        raise eventos.ErrorEventos(
            f"faltan puntajes.csv o eventos.json en {carpeta}: corre eventos.py primero")
    puntajes = [tuple(map(float, linea.split(",")))
                for linea in csv.read_text(encoding="utf-8").splitlines()[1:] if linea.strip()]
    datos = json.loads(js.read_text(encoding="utf-8"))
    return puntajes, datos.get("umbral", eventos.UMBRAL), list(datos.get("eventos") or [])


def _fps(puntajes):
    """Del propio CSV: no hace falta volver a preguntarle al video."""
    if len(puntajes) < 2 or puntajes[-1][0] <= puntajes[0][0]:
        raise eventos.ErrorEventos("puntajes.csv no tiene cuadros suficientes")
    return len(puntajes) / (puntajes[-1][0] - puntajes[0][0])


def _picos(puntajes, umbral, inicios):
    """Cuadro suelto entre 1,5 y el umbral, mucho más alto que sus 2 vecinos de cada lado
    (si no hay 4 vecinos —bordes— no cuenta) y a más de 0,5 s de todo evento."""
    picos = []
    for i, (t, p) in enumerate(puntajes):
        if not PICO_MIN <= p < umbral or i < 2 or i + 2 >= len(puntajes):
            continue
        vecinos = (puntajes[i - 2][1], puntajes[i - 1][1],
                   puntajes[i + 1][1], puntajes[i + 2][1])
        if any(v >= VECINO_FACTOR * p for v in vecinos):
            continue
        if any(abs(t - ini) <= PICO_LEJOS_S for ini in inicios):
            continue
        picos.append({"tipo": "pico", "t": t, "puntaje": p})
    return picos


def _graduales(puntajes, umbral, ventana, inicios):
    """Ventana de `ventana` cuadros cuya suma llega a 6 sin que ninguno toque el umbral (una
    rampa, un panel que se arma, un brillo), lejos de eventos y de picos. De izquierda a
    derecha; al encontrar una se salta la ventana entera (no se solapan)."""
    graduales, i = [], 0
    while i + ventana <= len(puntajes):
        bloque = puntajes[i:i + ventana]
        suma = sum(p for _, p in bloque)
        if (suma >= GRADUAL_SUMA_MIN and all(p < umbral for _, p in bloque)
                and all(abs(bloque[0][0] - x) > GRADUAL_LEJOS_S for x in inicios)):
            graduales.append({"tipo": "gradual", "t": bloque[0][0],
                              "t_fin": bloque[-1][0], "suma": round(suma, 6)})
            i += ventana
        else:
            i += 1
    return graduales


def _jpg(carpeta, n, sufijo):
    with Image.open(carpeta / "cuadros" / f"s{n}_{sufijo}.jpg") as im:
        return im.convert("RGB")


def _cuadros(candidatos, video, carpeta, ultimo):
    """Pico → antes y después a ±0,12 s; gradual → inicio y fin + 0,1 s. Nunca más allá del
    último instante medido: ahí FFmpeg ya no da cuadro (S-004)."""
    cuadros = carpeta / "cuadros"
    cuadros.mkdir(exist_ok=True)
    for c in candidatos:
        par = ((c["t"] - PICO_PAUSA_S, c["t"] + PICO_PAUSA_S) if c["tipo"] == "pico"
               else (c["t"], c["t_fin"] + GRADUAL_PAUSA_S))
        for sufijo, t in zip(("a", "d"), par):
            destino = cuadros / f"s{c['n']}_{sufijo}.jpg"
            r = eventos._correr(["ffmpeg", "-y", "-v", "error", "-ss",
                                 f"{max(0.0, min(t, ultimo)):.6f}", "-i", str(video),
                                 "-frames:v", "1", "-vf", f"scale={ANCHO_CUADRO}:-2",
                                 str(destino)], cwd=carpeta)
            if r.returncode != 0 or not destino.is_file():
                raise eventos.ErrorEventos(f"FFmpeg no pudo sacar el cuadro {destino.name}")


def _hojas(candidatos, carpeta):
    """Mismo formato que las hojas de eventos.py: 3 pares antes|después por fila, 24 por hoja."""
    hojas = carpeta / "hojas"
    hojas.mkdir(exist_ok=True)
    ancho_celda, por_hoja = ANCHO_CUADRO * 2 + HUECO, PARES_POR_FILA * FILAS
    for indice, inicio in enumerate(range(0, len(candidatos), por_hoja), 1):
        bloque = candidatos[inicio:inicio + por_hoja]
        pares = [(c, _jpg(carpeta, c["n"], "a"), _jpg(carpeta, c["n"], "d")) for c in bloque]
        filas = (len(pares) + PARES_POR_FILA - 1) // PARES_POR_FILA
        alto_fila = ALTO_ETIQUETA + max(im.height for _, a, d in pares for im in (a, d))
        lienzo = Image.new("RGB", (MARGEN * 2 + PARES_POR_FILA * ancho_celda
                                   + (PARES_POR_FILA - 1) * HUECO,
                                   MARGEN * 2 + filas * (alto_fila + HUECO) - HUECO), "white")
        lapiz = ImageDraw.Draw(lienzo)
        for i, (c, antes, despues) in enumerate(pares):
            x = MARGEN + (i % PARES_POR_FILA) * (ancho_celda + HUECO)
            y = MARGEN + (i // PARES_POR_FILA) * (alto_fila + HUECO)
            punto = f"{c['puntaje']:.1f}" if c["tipo"] == "pico" else f"{c['suma']:.1f}"
            clase = "pico" if c["tipo"] == "pico" else "grad"
            titulo = f"#{c['n']} {c['t']:.2f}s {clase} p={punto}"
            lapiz.text((x, y), (f"{titulo} {c['palabra_despues']}"
                                if c["palabra_despues"] else titulo), fill="black")
            lienzo.paste(antes, (x, y + ALTO_ETIQUETA))
            lienzo.paste(despues, (x + ANCHO_CUADRO + HUECO, y + ALTO_ETIQUETA))
        lienzo.save(hojas / f"suaves_{indice:02d}.png")


def analizar(video, carpeta, transcript=None):
    if not video.is_file():
        raise eventos.ErrorEventos(f"no existe el archivo: {video}")
    video = video.resolve()   # ffmpeg corre con cwd = carpeta de salida
    carpeta = carpeta.resolve()
    puntajes, umbral, lista = _leer(carpeta)
    ventana = round(VENTANA_S * _fps(puntajes))
    inicios = [e["inicio_s"] for e in lista]
    picos = _picos(puntajes, umbral, inicios)
    candidatos = sorted(picos + _graduales(puntajes, umbral, ventana, inicios + [c["t"] for c in picos]),
                        key=lambda c: c["t"])
    for n, c in enumerate(candidatos, 1):
        c["n"], c["inicio_s"] = n, c["t"]
    eventos._anotar(candidatos, transcript)  # misma regla que eventos.py, sobre el inicio
    for c in candidatos:
        del c["inicio_s"]

    # Idempotencia: se rehace solo lo propio; glob sobre una carpeta que no existe no da nada.
    (carpeta / "suaves.json").unlink(missing_ok=True)
    for patron in ("cuadros/s*.jpg", "hojas/suaves_*.png"):
        for viejo in carpeta.glob(patron):
            viejo.unlink()

    if candidatos:
        _cuadros(candidatos, video, carpeta, puntajes[-1][0])
        _hojas(candidatos, carpeta)

    resultado = {
        "video": str(video), "umbral": umbral,
        "criterios": dict(CRITERIOS, gradual_ventana_cuadros=ventana),
        "suaves": candidatos,
        "resumen": {"n": len(candidatos),
                    "n_picos": sum(c["tipo"] == "pico" for c in candidatos),
                    "n_graduales": sum(c["tipo"] == "gradual" for c in candidatos)},
        "hojas": sorted(p.relative_to(carpeta).as_posix()
                        for p in (carpeta / "hojas").glob("suaves_*.png")),
    }
    (carpeta / "suaves.json").write_text(
        json.dumps(resultado, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return resultado


def main(argv=None):
    parser = argparse.ArgumentParser(description="Cambios visuales suaves de un video.")
    parser.add_argument("video")
    parser.add_argument("salida")
    parser.add_argument("--transcript")
    args = parser.parse_args(argv)
    try:
        r = analizar(Path(args.video), Path(args.salida), args.transcript)
    except eventos.ErrorEventos as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    print(f"OK {r['resumen']['n']} suaves ({r['resumen']['n_picos']} picos, "
          f"{r['resumen']['n_graduales']} graduales) -> {Path(args.salida) / 'suaves.json'}")
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    sys.exit(main())
