"""El video base del montaje (B08): los segmentos de la lista de cortes pegados en orden,
en la orientación en que se ven (FFmpeg rota solo), a cuadros por segundo constantes y con
el audio sin clics en los cortes. Sobre este archivo trabaja Remotion: un solo video que
empieza en 0 y cuyos tiempos son los del montaje. NO decide los cortes (eso es S-027).
Uso: python montar.py <raw> <cortes.json> <salida.mp4> [--fps 30] [--crf 16] [--fundido_ms 8]"""

import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from segmentos import ErrorSegmentos as ErrorMontar  # noqa: E402

MAX_EN_LINEA = 150     # más segmentos que esto y el filtro va a un archivo: la línea de
#                        comandos de Windows corta en 32.767 caracteres (200 segmentos
#                        son ~39.000) y `CreateProcess` falla con "nombre demasiado largo".
MAX_DESVIO_CUADROS = 2  # cuánto puede mentir la duración de la salida contra la esperada
MAX_DESVIO_AV = 1       # cuánto pueden diferir el video y el audio entre sí


def _cuadros(desde, hasta, fps):
    """El segmento pegado a la rejilla de cuadros: [F0, F1) con F = tiempo × fps, nunca
    menos de un cuadro. Un corte no puede caer entre dos cuadros, y recién con los dos
    bordes en la rejilla el video y el audio del segmento duran lo mismo (si no, el
    `concat` rellena el lado corto con silencio y el montaje se desincroniza)."""
    inicio = round(desde * fps)
    return inicio, max(round(hasta * fps), inicio + 1)


def _filtro(segmentos, fps, fundido_ms, velocidad=1.0):
    """Una sola pasada: el raw a --fps constantes (y ya rotado: la rotación es metadata y
    FFmpeg la aplica al decodificar), cada segmento recortado por tiempo con sus tiempos en
    0, los `concat` de todos y, con velocidad ≠ 1, el video acelerado con `setpts` y el
    audio con `atempo` (que conserva el tono). El `fps` va dos veces a propósito: el primero
    pone al raw en la rejilla de los segmentos, y el del final limpia la duración que
    arrastran los cuadros que `concat` clona (con --fps distinto del raw la salida salía con
    cuadros irregulares)."""
    partes = ["[0:v]fps=%d[cfr]" % fps]
    for i, (desde, hasta) in enumerate(segmentos):
        f0, f1 = _cuadros(desde, hasta, fps)
        a, b = f0 / fps, f1 / fps
        duracion = b - a
        fundido = min(fundido_ms / 1000.0, duracion / 2.0)
        partes.append("[cfr]trim=start=%.6f:end=%.6f,setpts=PTS-STARTPTS[v%d]" % (a, b, i))
        cola = "" if fundido <= 0 else (",afade=t=in:st=0:d=%.4f,afade=t=out:st=%.4f:d=%.4f"
                                        % (fundido, duracion - fundido, fundido))
        partes.append("[0:a]atrim=start=%.6f:end=%.6f,asetpts=PTS-STARTPTS%s[a%d]"
                      % (a, b, cola, i))
    # La etiqueta del audio cambia con la velocidad para poder insertar el `atempo` y seguir
    # dejando el audio final en [outa] (el mapa de `_render` no cambia).
    etiqueta_a = "ca" if velocidad != 1.0 else "outa"
    partes.append("".join("[v%d][a%d]" % (i, i) for i in range(len(segmentos)))
                  + "concat=n=%d:v=1:a=1[cv][%s]" % (len(segmentos), etiqueta_a))
    if velocidad != 1.0:
        partes.append("[cv]setpts=PTS/%s,fps=%d[outv]" % ("%g" % velocidad, fps))
        partes.append("[ca]atempo=%s[outa]" % ("%g" % velocidad))
    else:
        partes.append("[cv]fps=%d[outv]" % fps)
    return ";".join(partes)


def _render(raw, salida, filtro, crf, en_archivo):
    orden = ["ffmpeg", "-y", "-v", "error", "-nostdin", "-i", str(raw)]
    temporal = None
    if en_archivo:
        archivo = tempfile.NamedTemporaryFile("w", suffix=".filtro.txt", delete=False,
                                              encoding="utf-8")
        archivo.write(filtro)
        archivo.close()
        temporal = Path(archivo.name)
        orden += ["-filter_complex_script", str(temporal)]
    else:
        orden += ["-filter_complex", filtro]
    orden += ["-map", "[outv]", "-map", "[outa]", "-c:v", "libx264", "-preset", "medium",
              "-crf", str(crf), "-pix_fmt", "yuv420p", "-c:a", "aac", "-ar", "48000",
              "-b:a", "256k", "-movflags", "+faststart", str(salida)]
    try:
        proceso = subprocess.run(orden, capture_output=True)
    finally:
        if temporal is not None:
            temporal.unlink(missing_ok=True)
    if proceso.returncode != 0:
        error = proceso.stderr.decode("utf-8", "replace").strip()[:400]
        raise ErrorMontar(f"ffmpeg no pudo montar el corte: {error}")


def _fraccion(texto):
    """'30/1' o '30000/1001' a float; None si no es un número."""
    try:
        arriba, _, abajo = str(texto).partition("/")
        return float(arriba) / float(abajo or 1)
    except (TypeError, ValueError):
        return None


def _medir(salida, esperada, fps):
    """Lo que quedó en el archivo, medido con ffprobe."""
    proceso = subprocess.run(["ffprobe", "-v", "error", "-print_format", "json", "-show_format",
                              "-show_streams", str(salida)], capture_output=True)
    if proceso.returncode != 0:
        raise ErrorMontar("ffprobe no pudo leer la salida: "
                          + proceso.stderr.decode("utf-8", "replace").strip()[:200])
    datos = json.loads(proceso.stdout.decode("utf-8", "replace"))
    pistas = datos.get("streams") or []
    video = next((s for s in pistas if s.get("codec_type") == "video"), None)
    audio = next((s for s in pistas if s.get("codec_type") == "audio"), None)
    if video is None or audio is None:
        raise ErrorMontar(f"la salida no tiene video y audio: {salida}")
    total = float(datos["format"]["duration"])
    duracion_video = float(video.get("duration") or total)
    duracion_audio = float(audio.get("duration") or total)
    cuadros = video.get("nb_frames")
    cuadros = int(cuadros) if str(cuadros).isdigit() else round(duracion_video * fps)
    return {
        "duracion_video_s": round(duracion_video, 4),
        "duracion_audio_s": round(duracion_audio, 4),
        "cuadros": cuadros,
        "fps": _fraccion(video.get("r_frame_rate")) or float(fps),
        "ancho": video.get("width"), "alto": video.get("height"),
        "duracion_esperada_s": round(esperada, 4),
        "diferencia_s": round(duracion_video - esperada, 4),
        "desvio_audio_s": round(duracion_video - duracion_audio, 4),
    }


def _segmentos(datos):
    if not isinstance(datos, dict) or not isinstance(datos.get("segmentos"), list):
        raise ErrorMontar("la lista de cortes no tiene 'segmentos'")
    if not datos["segmentos"]:
        raise ErrorMontar("la lista de cortes no tiene ningún segmento")
    limpios = []
    for segmento in datos["segmentos"]:
        try:
            desde, hasta = float(segmento["raw_desde"]), float(segmento["raw_hasta"])
        except (TypeError, KeyError, ValueError) as exc:
            raise ErrorMontar(f"segmento mal armado: {segmento}") from exc
        if hasta <= desde:
            raise ErrorMontar(f"segmento mal armado: 'raw_hasta' ({hasta}) no es mayor que "
                              f"'raw_desde' ({desde})")
        limpios.append((desde, hasta))
    return limpios


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="El video base del montaje con la lista de cortes (B08).")
    parser.add_argument("raw")
    parser.add_argument("cortes")
    parser.add_argument("salida")
    parser.add_argument("--fps", type=int, default=30)
    parser.add_argument("--crf", type=int, default=16)
    parser.add_argument("--fundido_ms", type=float, default=8.0)
    args = parser.parse_args(argv)

    raw, cortes, salida = Path(args.raw), Path(args.cortes), Path(args.salida)
    try:
        for ruta in (raw, cortes):
            if not ruta.is_file():
                raise ErrorMontar(f"no existe el archivo: {ruta}")
        try:
            datos = json.loads(cortes.read_text(encoding="utf-8"))
        except (OSError, ValueError) as exc:
            raise ErrorMontar(f"no se pudo leer la lista de cortes: {cortes}: {exc}") from exc
        segmentos = _segmentos(datos)
        velocidad = float((datos.get("resumen") or {}).get("velocidad") or 1.0)
        salida.parent.mkdir(parents=True, exist_ok=True)
        _render(raw, salida, _filtro(segmentos, args.fps, args.fundido_ms, velocidad), args.crf,
                len(segmentos) > MAX_EN_LINEA)
        # Lo que se corta: la suma de los segmentos, ya en la rejilla de cuadros y al ritmo
        # del montaje (dividida por la velocidad, S-116).
        cortado = sum(f1 - f0 for f0, f1 in
                      (_cuadros(a, b, args.fps) for a, b in segmentos)) / args.fps / velocidad
        medidas = _medir(salida, cortado, args.fps)
    except ErrorMontar as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    if velocidad != 1.0:
        medidas["velocidad"] = velocidad
    medidas["archivo"] = str(raw)
    medidas["cortes"] = args.cortes
    medidas["salida"] = args.salida
    medidas["segmentos"] = len(segmentos)
    Path(str(salida) + ".json").write_text(
        json.dumps(medidas, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    desvio_av = abs(medidas["desvio_audio_s"]) * args.fps
    desvio_duracion = abs(medidas["diferencia_s"]) * args.fps
    if desvio_av > MAX_DESVIO_AV:
        print("ERROR: el video y el audio no coinciden: %.4f s contra %.4f s (%.1f cuadros "
              "a %d fps); la salida queda para mirar" % (medidas["duracion_video_s"],
                                                         medidas["duracion_audio_s"], desvio_av,
                                                         args.fps), file=sys.stderr)
        return 1
    if desvio_duracion > MAX_DESVIO_CUADROS:
        print("ERROR: dura %.4f s contra los %.4f s cortados (%.1f cuadros a %d fps); "
              "la salida queda para mirar" % (medidas["duracion_video_s"],
                                              medidas["duracion_esperada_s"], desvio_duracion,
                                              args.fps), file=sys.stderr)
        return 1

    print(f"OK {args.salida}")
    print(json.dumps({k: medidas[k] for k in ("duracion_video_s", "cuadros", "fps", "ancho",
                                              "alto", "diferencia_s")}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    sys.exit(main())
