"""Cutaways de motion-broll sobre el video (S-166): cada clip a pantalla completa en su
ventana, con transición corta de entrada y salida, sin tocar el audio ni la duración.
Uso: python cutaways.py <video.mp4> <cutaways.json> <salida.mp4> [--transicion-s 0.25]"""

import argparse
import json
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path

TIPOS = ("fundido", "zoom", "barrido", "desenfoque", "corte")
ALFA = ("fundido", "zoom", "desenfoque")


class ErrorCutaway(Exception):
    pass


def _ffprobe(ruta, entradas):
    r = subprocess.run(["ffprobe", "-v", "error"] + entradas + ["-of", "json", str(ruta)],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    try:
        return json.loads(r.stdout or "{}")
    except ValueError:
        raise ErrorCutaway(f"no se pudo leer el video: {ruta}")


def datos_video(ruta, etiqueta):
    """Ancho, alto, fps y duración del video, o ErrorCutaway con el motivo."""
    if not ruta.is_file():
        raise ErrorCutaway(f"no existe el archivo: {ruta}")
    d = _ffprobe(ruta, ["-select_streams", "v:0", "-show_entries",
                        "stream=width,height,r_frame_rate,duration:format=duration"])
    if not d.get("streams"):
        raise ErrorCutaway(f"{etiqueta} sin pista de video: {ruta}")
    p = d["streams"][0]
    try:
        num, den = str(p["r_frame_rate"]).split("/")
        fps, ancho, alto = float(num) / float(den), int(p["width"]), int(p["height"])
        duracion = float((d.get("format") or {}).get("duration") or p["duration"])
        if min(fps, ancho, alto, duracion) <= 0:
            raise ValueError
    except (KeyError, ValueError, ZeroDivisionError, TypeError):
        raise ErrorCutaway(f"{etiqueta} con pista de video ilegible: {ruta}")
    c = _ffprobe(ruta, ["-select_streams", "v:0", "-count_packets",   # cuadros de la pista,
                        "-show_entries", "stream=nb_read_packets"])    # no del contenedor
    cuadros = int(c["streams"][0]["nb_read_packets"])
    return {"ruta": ruta, "ancho": ancho, "alto": alto, "fps": fps, "cuadros": cuadros,
            "fps_txt": p["r_frame_rate"], "duracion": duracion}


def leer_cutaways(ruta_json, base, transicion):
    """Valida el JSON contra el video base y devuelve los clips ordenados."""
    if transicion < 0:
        raise ErrorCutaway(f"--transicion-s no puede ser negativo: {transicion}")
    try:
        bruto = json.loads(ruta_json.read_text(encoding="utf-8"))["clips"]
        if not isinstance(bruto, list):
            raise TypeError
    except (ValueError, KeyError, TypeError, OSError) as exc:
        raise ErrorCutaway(f"cutaways.json ilegible: {ruta_json} ({exc})")
    clips = []
    for i, c in enumerate(bruto, 1):
        nombre = f"clip {i}"
        try:
            archivo = str(c["archivo"])
            desde, hasta = float(c["desde"]), float(c["hasta"])
            entrada, salida = c.get("entrada", "zoom"), c.get("salida", "zoom")
        except (KeyError, TypeError, ValueError):
            raise ErrorCutaway(f"{nombre}: faltan archivo, desde o hasta")
        if entrada not in TIPOS or salida not in TIPOS:
            raise ErrorCutaway(f"{nombre} ({archivo}): transición desconocida "
                               f"(usa {'|'.join(TIPOS)})")
        ruta = Path(archivo)
        if not ruta.is_absolute():
            ruta = ruta_json.parent / ruta
        v = datos_video(ruta, f"{nombre} ({archivo})")
        if hasta <= desde:
            raise ErrorCutaway(f"{nombre} ({archivo}): hasta ({hasta:g}) no es mayor "
                               f"que desde ({desde:g})")
        if desde < 0 or hasta > base["duracion"] + 1e-3:
            raise ErrorCutaway(f"{nombre} ({archivo}): la ventana {desde:g}-{hasta:g} s "
                               f"queda fuera del video ({base['duracion']:.3f} s)")
        clips.append({"nombre": nombre, "archivo": archivo, "ruta": ruta,
                      "desde": desde, "hasta": hasta, "entrada": entrada,
                      "salida": salida, "d": min(transicion, (hasta - desde) / 3),
                      "duracion_clip": v["duracion"],
                      "relleno": max(0.0, hasta - desde - v["duracion"])})
    clips.sort(key=lambda c: c["desde"])
    for a, b in zip(clips, clips[1:]):
        if b["desde"] < a["hasta"] - 1e-6:
            raise ErrorCutaway(f"los clips {a['nombre']} ({a['archivo']}) y "
                               f"{b['nombre']} ({b['archivo']}) se pisan")
    return clips


def _rampa(c, entra):
    """Progreso 0→1 de la entrada (entra=True) o de la salida, acotado."""
    ini = c["desde"] if entra else c["hasta"] - c["d"]
    return f"min(1,max(0,(t-{ini:.6f})/{c['d']:.6f}))"


def filtro(clips, ancho, alto, fps_txt):
    """filter_complex: el base y cada clip normalizado, superpuesto en su ventana."""
    partes = [f"[0:v]setpts=PTS-STARTPTS,fps={fps_txt},setsar=1[b0]"]
    actual = "b0"
    for i, c in enumerate(clips, 1):
        desde, hasta, d, ent, sal = c["desde"], c["hasta"], c["d"], c["entrada"], c["salida"]
        if d == 0:
            ent = sal = "corte"
        # tpad: si el clip es más corto que la ventana se mantiene el último cuadro, y así
        # la salida (fade/zoom) tiene cuadros a los que aplicarse
        cadena = (f"[{i}:v]setpts=PTS-STARTPTS,tpad=stop_mode=clone:stop_duration={hasta - desde:.6f},"
                  f"trim=duration={hasta - desde:.6f},"
                  f"fps={fps_txt},scale={ancho}:{alto}:force_original_aspect_ratio=increase,"
                  f"crop={ancho}:{alto},setsar=1,setpts=PTS+{desde:.6f}/TB")
        if "zoom" in (ent, sal):    # entra 0,92→1 y sale 1→1,06
            k = (f"(0.92+0.08*{_rampa(c, True)})" if ent == "zoom" else "1") + "*" +                 (f"(1+0.06*{_rampa(c, False)})" if sal == "zoom" else "1")
            cadena += f",scale=w='trunc({ancho}*({k})/2)*2':h=-2:eval=frame"
        cadena += ",format=rgba"
        if ent in ALFA:
            cadena += f",fade=t=in:st={desde:.6f}:d={d:.6f}:alpha=1"
        if sal in ALFA:
            cadena += f",fade=t=out:st={hasta - d:.6f}:d={d:.6f}:alpha=1"
        partes.append(cadena + f"[c{i}]")
        if "desenfoque" in (ent, sal):    # el base desenfocado aparece/desaparece debajo del clip
            di, do = (d if ent == "desenfoque" else 0.001), (d if sal == "desenfoque" else 0.001)
            partes.append(
                f"[{actual}]split=2[bm{i}][bs{i}];"
                f"[bs{i}]gblur=sigma=12:steps=1,format=rgba,"
                f"fade=t=in:st={desde:.6f}:d={di:.6f}:alpha=1,"
                f"fade=t=out:st={hasta - do if sal == 'desenfoque' else hasta:.6f}:d={do:.6f}:alpha=1[bl{i}];"
                f"[bm{i}][bl{i}]overlay[bp{i}]")
            actual = f"bp{i}"
        y = "0"
        if "barrido" in (ent, sal):    # entra desde abajo y sale hacia arriba
            e = f"H*(1-{_rampa(c, True)})" if ent == "barrido" else "0"
            o = f"-H*{_rampa(c, False)}" if sal == "barrido" else "0"
            y = f"if(lt(t,{desde:.6f}+{d:.6f}),{e},if(gt(t,{hasta:.6f}-{d:.6f}),{o},0))"
        partes.append(f"[{actual}][c{i}]overlay=x='(W-w)/2':y='(H-h)/2+({y})':"
                      f"enable='gte(t,{desde:.6f})*lt(t,{hasta:.6f})'[b{i}]")
        actual = f"b{i}"
    partes.append(f"[{actual}]format=yuv420p[vout]")
    return ";".join(partes)


def render(base, clips, salida):
    """Una pasada de FFmpeg: filter_complex (o archivo de filtro con más de 20 clips)."""
    if not salida.parent.is_dir():
        raise ErrorCutaway(f"no existe la carpeta de la salida: {salida.parent}")
    grafo = filtro(clips, base["ancho"], base["alto"], base["fps_txt"])
    temporal = salida.with_name("parcial_" + salida.name)   # termina en .mp4: FFmpeg deduce el formato
    script = None
    cmd = ["ffmpeg", "-y", "-v", "error", "-i", str(base["ruta"])]
    cmd += [x for c in clips for x in ("-i", str(c["ruta"]))]
    if len(clips) > 20:
        fd, nombre = tempfile.mkstemp(prefix="cutaways ", suffix=".txt")
        os.close(fd)
        script = Path(nombre)
        script.write_text(grafo + "\n", encoding="utf-8")
        cmd += ["-filter_complex_script", str(script)]
    else:
        cmd += ["-filter_complex", grafo]
    cmd += ["-map", "[vout]", "-map", "0:a?", "-c:v", "libx264", "-crf", "16",
            "-preset", "veryfast", "-pix_fmt", "yuv420p", "-r", base["fps_txt"],
            "-fps_mode", "cfr", "-frames:v", str(base["cuadros"]), "-c:a", "copy", str(temporal)]
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8",
                           errors="replace")
        if r.returncode != 0:
            raise ErrorCutaway("FFmpeg falló: " + " | ".join(r.stderr.strip().splitlines()[-3:]))
        os.replace(temporal, salida)      # si algo falla no queda media salida
    finally:
        if script is not None:
            script.unlink(missing_ok=True)
        temporal.unlink(missing_ok=True)
    d = _ffprobe(salida, ["-select_streams", "v:0", "-count_frames",
                          "-show_entries", "stream=nb_read_frames"])
    try:
        return int(d["streams"][0]["nb_read_frames"])
    except (KeyError, IndexError, ValueError):
        raise ErrorCutaway(f"no se pudo contar los cuadros de la salida: {salida}")


def main(argv=None):
    p = argparse.ArgumentParser(description="Cutaways de motion-broll (S-166).")
    p.add_argument("video")
    p.add_argument("json")
    p.add_argument("salida")
    p.add_argument("--transicion-s", type=float, default=0.25)
    a = p.parse_args(argv)
    try:
        inicio = time.perf_counter()
        base = datos_video(Path(a.video), "el video")
        clips = leer_cutaways(Path(a.json), base, a.transicion_s)
        salida = Path(a.salida)
        cuadros = render(base, clips, salida)
        fps = base["fps"]
        datos = {"cuadros": cuadros, "fps": int(fps) if fps.is_integer() else round(fps, 3),
                 "duracion_s": round(cuadros / fps, 3),
                 "clips": [{**{k: c[k] for k in ("archivo", "desde", "hasta", "entrada", "salida")},
                            "duracion_clip_s": round(c["duracion_clip"], 3),
                            "relleno_s": round(c["relleno"], 3)} for c in clips],
                 "segundos_render": round(time.perf_counter() - inicio, 3)}
        Path(str(salida) + ".json").write_text(
            json.dumps(datos, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"OK {cuadros} cuadros, {len(clips)} clip(s): {salida}")
        return 0
    except ErrorCutaway as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    sys.exit(main())
