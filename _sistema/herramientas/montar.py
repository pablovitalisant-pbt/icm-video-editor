"""El video base del montaje (B08): los segmentos de la lista de cortes pegados en orden,
en la orientación en que se ven (FFmpeg rota solo), a cuadros por segundo constantes y con
el audio sin clics en los cortes. Sobre este archivo trabaja Remotion: un solo video que
empieza en 0 y cuyos tiempos son los del montaje. NO decide los cortes (eso es S-027).
Cada segmento puede traer `archivo` y salir de ese clip; el raw va como `-` si todos lo
traen (S-162).
Uso: python montar.py <raw> <cortes.json> <salida.mp4> [--fps 30] [--crf 16] [--fundido_ms 8]
     [--tamano 1080x1920]"""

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


def _filtro(segmentos, fuentes, fps, fundido_ms, velocidad, salida):
    """Una sola pasada. Cada fuente va a --fps constantes y al tamaño de salida (ya rotada:
    la rotación es metadata y FFmpeg la aplica al decodificar; escalada sin deformar y con
    lo que sobra en negro), y cada segmento se recorta de su fuente por tiempo con sus
    tiempos en 0. El segmento de una fuente sin audio lleva silencio. Los `concat` de todos
    y, con velocidad ≠ 1, el video acelerado con `setpts` y el audio con `atempo` (que
    conserva el tono). El `fps` va dos veces a propósito: el primero pone a la fuente en la
    rejilla de los segmentos, y el del final limpia la duración que arrastran los cuadros
    que `concat` clona (con --fps distinto del raw la salida salía con cuadros irregulares).
    `segmentos`: (desde, hasta, índice de su fuente); `salida`: (ancho, alto, canales)."""
    ancho, alto, canales = salida
    capa = "stereo" if canales == 2 else "mono"
    # Cuántos segmentos salen de cada fuente: `split` explícito cuando son varios (reusar
    # la etiqueta después de `scale` deja a FFmpeg sin poder dividir el flujo).
    usos = {}
    for _, _, fuente in segmentos:
        usos[fuente] = usos.get(fuente, 0) + 1
    partes = []
    for i in range(len(fuentes)):
        cadena = ("[%d:v]fps=%d,scale=%d:%d:force_original_aspect_ratio=decrease:"
                  "force_divisible_by=2,pad=%d:%d:(ow-iw)/2:(oh-ih)/2:color=black,setsar=1"
                  % (i, fps, ancho, alto, ancho, alto))
        if usos.get(i, 0) > 1:
            partes.append(cadena + ",split=%d%s" % (usos[i], "".join(
                "[f%d_%d]" % (i, k) for k in range(usos[i]))))
        else:
            partes.append(cadena + "[f%d]" % i)
    siguiente = {}
    for i, (desde, hasta, fuente) in enumerate(segmentos):
        k = siguiente.get(fuente, 0)
        siguiente[fuente] = k + 1
        entra = "[f%d_%d]" % (fuente, k) if usos[fuente] > 1 else "[f%d]" % fuente
        f0, f1 = _cuadros(desde, hasta, fps)
        a, b = f0 / fps, f1 / fps
        duracion = b - a
        fundido = min(fundido_ms / 1000.0, duracion / 2.0)
        partes.append("%strim=start=%.6f:end=%.6f,setpts=PTS-STARTPTS[v%d]"
                      % (entra, a, b, i))
        if fuentes[fuente]["con_audio"]:
            cola = "" if fundido <= 0 else (",afade=t=in:st=0:d=%.4f,afade=t=out:st=%.4f:d=%.4f"
                                            % (fundido, duracion - fundido, fundido))
            partes.append("[%d:a]atrim=start=%.6f:end=%.6f,asetpts=PTS-STARTPTS%s,"
                          "aformat=sample_rates=48000:channel_layouts=%s[a%d]"
                          % (fuente, a, b, cola, capa, i))
        else:
            partes.append("anullsrc=r=48000:cl=%s,atrim=start=%.6f:end=%.6f,"
                          "asetpts=PTS-STARTPTS[a%d]" % (capa, a, b, i))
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


def _render(fuentes, salida, filtro, crf, en_archivo):
    orden = ["ffmpeg", "-y", "-v", "error", "-nostdin"]
    for ruta in fuentes:
        orden += ["-i", str(ruta)]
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
        archivo = segmento.get("archivo")
        if archivo is not None and not isinstance(archivo, str):
            raise ErrorMontar(f"segmento mal armado: 'archivo' no es una ruta: {archivo}")
        limpios.append((desde, hasta, archivo or None))
    return limpios


def _sonda(ruta):
    """Lo que ffprobe dice de la fuente: su tamaño como se ve (la rotación de la metadata
    aplicada) y si trae audio, con sus canales."""
    proceso = subprocess.run(["ffprobe", "-v", "error", "-print_format", "json",
                              "-show_streams", str(ruta)], capture_output=True)
    if proceso.returncode != 0:
        raise ErrorMontar(f"ffprobe no pudo leer la fuente {ruta}: "
                          + proceso.stderr.decode("utf-8", "replace").strip()[:200])
    pistas = json.loads(proceso.stdout.decode("utf-8", "replace")).get("streams") or []
    video = next((s for s in pistas if s.get("codec_type") == "video"), None)
    if video is None:
        raise ErrorMontar(f"la fuente no tiene pista de video: {ruta}")
    rotacion = 0
    for dato in video.get("side_data_list") or []:
        if "rotation" in dato:
            rotacion = int(float(dato["rotation"]))
    ancho, alto = int(video["width"]), int(video["height"])
    if abs(rotacion) % 180 == 90:
        ancho, alto = alto, ancho
    audios = [s for s in pistas if s.get("codec_type") == "audio"]
    canales = int(audios[0].get("channels") or 1) if audios else 0
    return {"ancho": ancho, "alto": alto, "con_audio": bool(audios), "canales": canales}


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="El video base del montaje con la lista de cortes (B08).")
    parser.add_argument("raw")
    parser.add_argument("cortes")
    parser.add_argument("salida")
    parser.add_argument("--fps", type=int, default=30)
    parser.add_argument("--crf", type=int, default=16)
    parser.add_argument("--fundido_ms", type=float, default=8.0)
    parser.add_argument("--tamano")
    args = parser.parse_args(argv)

    # El raw puede no existir si todos los segmentos dicen su `archivo` (S-162).
    raw = None if args.raw == "-" else Path(args.raw)
    cortes, salida = Path(args.cortes), Path(args.salida)
    try:
        if raw is not None and not raw.is_file():
            raise ErrorMontar(f"no existe el archivo: {raw}")
        if not cortes.is_file():
            raise ErrorMontar(f"no existe el archivo: {cortes}")
        try:
            datos = json.loads(cortes.read_text(encoding="utf-8"))
        except (OSError, ValueError) as exc:
            raise ErrorMontar(f"no se pudo leer la lista de cortes: {cortes}: {exc}") from exc
        segmentos = _segmentos(datos)
        fuentes, indices, plan = [], {}, []
        for k, (desde, hasta, archivo) in enumerate(segmentos, 1):
            if archivo is None:
                if raw is None:
                    raise ErrorMontar(f"el segmento {k} no dice de qué archivo sale")
                ruta = raw
            else:
                ruta = Path(archivo)
            clave = str(ruta)
            if clave not in indices:
                if not ruta.is_file():
                    raise ErrorMontar(f"no existe el archivo: {ruta}")
                indices[clave] = len(fuentes)
                fuentes.append(dict(archivo=clave, segmentos=0, **_sonda(ruta)))
            fuentes[indices[clave]]["segmentos"] += 1
            plan.append((desde, hasta, indices[clave]))
        if args.tamano:
            try:
                ancho, alto = (int(x) for x in args.tamano.lower().split("x"))
            except ValueError as exc:
                raise ErrorMontar(f"--tamano no es ANCHOxALTO: {args.tamano}") from exc
        else:
            ancho, alto = fuentes[0]["ancho"], fuentes[0]["alto"]
        canales = 2 if any(f["canales"] >= 2 for f in fuentes) else 1
        velocidad = float((datos.get("resumen") or {}).get("velocidad") or 1.0)
        salida.parent.mkdir(parents=True, exist_ok=True)
        _render([f["archivo"] for f in fuentes], salida,
                _filtro(plan, fuentes, args.fps, args.fundido_ms, velocidad,
                        (ancho, alto, canales)), args.crf, len(plan) > MAX_EN_LINEA)
        # Lo que se corta: la suma de los segmentos, ya en la rejilla de cuadros y al ritmo
        # del montaje (dividida por la velocidad, S-116).
        cortado = sum(f1 - f0 for f0, f1 in
                      (_cuadros(a, b, args.fps) for a, b, _ in segmentos)) / args.fps / velocidad
        medidas = _medir(salida, cortado, args.fps)
    except ErrorMontar as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    if velocidad != 1.0:
        medidas["velocidad"] = velocidad
    medidas["archivo"] = str(raw) if raw is not None else "-"
    medidas["cortes"] = args.cortes
    medidas["salida"] = args.salida
    medidas["segmentos"] = len(segmentos)
    medidas["fuentes"] = [{k: f[k] for k in ("archivo", "segmentos", "con_audio", "ancho",
                                             "alto")} for f in fuentes]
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
