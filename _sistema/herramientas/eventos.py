"""Eventos visuales de un video (A04): cortes, animaciones y tramos quietos, con hojas
antes/después para clasificarlos mirando. Usa el filtro scdet de FFmpeg. Uso:
python eventos.py <video> <carpeta> [--transcript <whisperx.json>] [--umbral 4.0]
[--desde S] [--hasta S] [--ancho 320]
"""

import argparse
import json
import re
import shutil
import statistics
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw

UMBRAL, ANCHO, ANCHO_CUADRO = 4.0, 320, 240
QUIETO_PUNTAJE, QUIETO_MIN_S, JUNTOS_S, PAUSA_S = 0.01, 0.5, 0.25, 0.15
PARES_POR_FILA, FILAS, MARGEN, HUECO, ALTO_ETIQUETA = 3, 8, 8, 4, 18
RAW = "puntajes.raw.txt"
PUNTAJE = re.compile(r"pts_time:(-?[\d.]+).*?scd\.score=(-?[\d.]+)", re.S)


class ErrorEventos(Exception):
    """Falla esperada: stderr, código 1, sin eventos.json."""


def _correr(args, cwd=None):
    try:
        return subprocess.run(args, cwd=cwd, capture_output=True, text=True,
                              encoding="utf-8", errors="replace")
    except OSError as exc:  # ffmpeg/ffprobe no están en el PATH
        raise ErrorEventos(f"no se pudo ejecutar {args[0]}: {exc}") from exc


def _medir(ruta, carpeta, desde, hasta, umbral, ancho):
    """Puntaje scdet de cada cuadro: [(t_s del video original, puntaje)].
    Con -ss antes de -i los tiempos arrancan en 0, por eso se les suma `desde`."""
    crudo = carpeta / RAW
    crudo.unlink(missing_ok=True)
    args = ["ffmpeg", "-v", "error", "-ss", f"{desde}", "-to", f"{hasta}", "-i",
            str(ruta), "-an", "-vf",
            f"scale={ancho}:-2,scdet=threshold={umbral},metadata=print:file={RAW}",
            "-f", "null", "-"]
    # cwd = carpeta de salida: así el archivo del filtro no lleva ':' ni '\' en la ruta.
    r = _correr(args, cwd=carpeta)
    if r.returncode != 0 or not crudo.is_file():
        raise ErrorEventos(f"FFmpeg falló analizando {ruta}: {r.stderr.strip()}")
    texto = crudo.read_text(encoding="utf-8", errors="replace")
    crudo.unlink(missing_ok=True)
    return [(round(float(t) + desde, 6), float(p)) for t, p in PUNTAJE.findall(texto)]


def _eventos(puntajes, umbral):
    """Cuadros sobre el umbral; los separados por ≤ 0,25 s forman un solo evento."""
    grupos = []
    for t, puntaje in puntajes:
        if puntaje < umbral:
            continue
        if grupos and t - grupos[-1][-1][0] <= JUNTOS_S:
            grupos[-1].append((t, puntaje))
        else:
            grupos.append([(t, puntaje)])
    eventos = []
    for n, grupo in enumerate(grupos, 1):
        pico = max(grupo, key=lambda f: f[1])
        eventos.append({"n": n, "inicio_s": grupo[0][0], "fin_s": grupo[-1][0],
                        "pico_s": pico[0], "pico": pico[1], "n_cuadros": len(grupo),
                        "clase": "corte" if len(grupo) == 1 else "animacion"})
    return eventos


def _quietos(puntajes):
    """Tramos de cuadros seguidos con puntaje < 0,01 que duran ≥ 0,5 s."""
    tramos, actual = [], []
    for t, puntaje in puntajes + [(None, 1.0)]:  # centinela: cierra el último tramo
        if t is not None and puntaje < QUIETO_PUNTAJE:
            actual.append(t)
        elif actual:
            tramos.append(actual)
            actual = []
    return [{"inicio_s": g[0], "fin_s": g[-1], "dur_s": d}
            for g in tramos if (d := round(g[-1] - g[0], 6)) >= QUIETO_MIN_S]


def _anotar(eventos, transcript):
    """Palabras vecinas del inicio de cada evento; sin transcripción, quedan en None."""
    palabras = []
    if transcript:
        datos = json.loads(Path(transcript).read_text(encoding="utf-8"))
        palabras = sorted((w for s in datos.get("segments") or []
                           for w in (s.get("words") or [])
                           if w.get("start") is not None and w.get("word")),
                          key=lambda w: w["start"])
    for ev in eventos:
        ini = ev["inicio_s"]
        antes = [w for w in palabras if w["start"] <= ini]
        despues = [w for w in palabras if w["start"] > ini]
        ev["palabra_antes"] = antes[-1]["word"] if antes else None
        ev["palabra_despues"] = despues[0]["word"] if despues else None
        ev["delta_palabra_ms"] = (round((min(palabras, key=lambda w: abs(w["start"] - ini))
                                         ["start"] - ini) * 1000) if palabras else None)


def _jpg(carpeta, n, sufijo):
    with Image.open(carpeta / "cuadros" / f"e{n}_{sufijo}.jpg") as im:
        return im.convert("RGB")


def _contactos(eventos, video, carpeta, ultimo):
    """Un cuadro 0,15 s antes y otro después de cada evento, en <carpeta>/cuadros/.
    `ultimo` = último t_s con cuadro real: pedir un instante más allá no da cuadro (S-004)."""
    cuadros = carpeta / "cuadros"
    cuadros.mkdir()
    for ev in eventos:
        for sufijo, t in (("a", max(0.0, ev["inicio_s"] - PAUSA_S)),
                          ("d", max(0.0, min(ev["fin_s"] + PAUSA_S, ultimo - 0.05)))):
            destino = cuadros / f"e{ev['n']}_{sufijo}.jpg"
            r = _correr(["ffmpeg", "-y", "-v", "error", "-ss", f"{t:.6f}", "-i",
                         str(video), "-frames:v", "1", "-vf",
                         f"scale={ANCHO_CUADRO}:-2", str(destino)], cwd=carpeta)
            if r.returncode != 0 or not destino.is_file():
                raise ErrorEventos(f"FFmpeg no pudo sacar el cuadro {destino.name}")


def _hojas(eventos, carpeta):
    """Grilla de 3 pares (antes | después) por fila, 8 filas = 24 eventos por hoja."""
    hojas, por_hoja = carpeta / "hojas", PARES_POR_FILA * FILAS
    hojas.mkdir()
    ancho_celda = ANCHO_CUADRO * 2 + HUECO
    for indice, inicio in enumerate(range(0, len(eventos), por_hoja), 1):
        bloque = eventos[inicio:inicio + por_hoja]
        pares = [(ev, _jpg(carpeta, ev["n"], "a"), _jpg(carpeta, ev["n"], "d"))
                 for ev in bloque]
        filas = (len(pares) + PARES_POR_FILA - 1) // PARES_POR_FILA
        alto_fila = ALTO_ETIQUETA + max(im.height for _, a, d in pares for im in (a, d))
        lienzo = Image.new("RGB", (MARGEN * 2 + PARES_POR_FILA * ancho_celda
                                   + (PARES_POR_FILA - 1) * HUECO,
                                   MARGEN * 2 + filas * (alto_fila + HUECO) - HUECO),
                           "white")
        lapiz = ImageDraw.Draw(lienzo)
        for i, (ev, antes, despues) in enumerate(pares):
            x = MARGEN + (i % PARES_POR_FILA) * (ancho_celda + HUECO)
            y = MARGEN + (i // PARES_POR_FILA) * (alto_fila + HUECO)
            titulo = f"#{ev['n']} {ev['inicio_s']:.2f}s p={ev['pico']:.1f}"
            lapiz.text((x, y), (f"{titulo} {ev['palabra_despues']}"
                                if ev["palabra_despues"] else titulo), fill="black")
            lienzo.paste(antes, (x, y + ALTO_ETIQUETA))
            lienzo.paste(despues, (x + ANCHO_CUADRO + HUECO, y + ALTO_ETIQUETA))
        lienzo.save(hojas / f"eventos_{indice:02d}.png")


def analizar(video, carpeta, transcript=None, umbral=UMBRAL, desde=0.0, hasta=None,
             ancho=ANCHO):
    if not video.is_file():
        raise ErrorEventos(f"no existe el archivo: {video}")
    video = video.resolve()  # ffmpeg corre con cwd = carpeta de salida
    # Y por lo mismo: sin resolver, ffmpeg busca el destino relativo dentro de carpeta.
    carpeta = carpeta.resolve()
    r = _correr(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                 "-of", "default=nw=1:nk=1", str(video)])
    try:
        hasta = float(r.stdout.strip()) if hasta is None else float(hasta)
    except ValueError as exc:
        raise ErrorEventos(f"ffprobe no dio duración: {r.stderr.strip()}") from exc
    carpeta.mkdir(parents=True, exist_ok=True)
    for nombre in ("cuadros", "hojas"):  # idempotencia: se rehace desde cero
        shutil.rmtree(carpeta / nombre, ignore_errors=True)
    (carpeta / "eventos.json").unlink(missing_ok=True)

    puntajes = _medir(video, carpeta, desde, hasta, umbral, ancho)
    (carpeta / "puntajes.csv").write_text(
        "\n".join(["t_s,puntaje"] + [f"{t},{p}" for t, p in puntajes]) + "\n",
        encoding="utf-8")
    eventos = _eventos(puntajes, umbral)
    quietos = _quietos(puntajes)
    _anotar(eventos, transcript)
    # Tope de los cuadros: el último t_s medido (cuadro real), no la duración del
    # contenedor: un audio más largo que el video infla esa duración (S-004).
    _contactos(eventos, video, carpeta, puntajes[-1][0] if puntajes else 0.0)
    _hojas(eventos, carpeta)

    intervalos = [b["inicio_s"] - a["inicio_s"] for a, b in zip(eventos, eventos[1:])]
    analizado = max(0.0, hasta - desde)
    resultado = {
        "video": str(video), "desde": desde, "hasta": hasta, "umbral": umbral,
        "n_cuadros_medidos": len(puntajes), "eventos": eventos, "quietos": quietos,
        "resumen": {
            "n_eventos": len(eventos), "n_quietos": len(quietos),
            "n_cortes": sum(e["clase"] == "corte" for e in eventos),
            "n_animaciones": sum(e["clase"] == "animacion" for e in eventos),
            "eventos_por_minuto": (round(len(eventos) / (analizado / 60), 3)
                                   if analizado else None),
            "mediana_entre_eventos_s": (round(statistics.median(intervalos), 3)
                                        if intervalos else None),
            "s_quietos": round(sum(q["dur_s"] for q in quietos), 3)},
        "hojas": sorted(p.relative_to(carpeta).as_posix()
                        for p in (carpeta / "hojas").glob("*.png")),
    }
    (carpeta / "eventos.json").write_text(
        json.dumps(resultado, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return resultado


def main(argv=None):
    parser = argparse.ArgumentParser(description="Eventos visuales de un video.")
    parser.add_argument("video")
    parser.add_argument("salida")
    parser.add_argument("--transcript")
    parser.add_argument("--umbral", type=float, default=UMBRAL)
    parser.add_argument("--desde", type=float, default=0.0)
    parser.add_argument("--hasta", type=float)
    parser.add_argument("--ancho", type=int, default=ANCHO)
    args = parser.parse_args(argv)
    try:
        r = analizar(Path(args.video), Path(args.salida), args.transcript, args.umbral,
                     args.desde, args.hasta, args.ancho)
    except ErrorEventos as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    print(f"OK {r['resumen']['n_eventos']} eventos, {r['resumen']['n_quietos']} "
          f"tramos quietos -> {Path(args.salida) / 'eventos.json'}")
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    sys.exit(main())
