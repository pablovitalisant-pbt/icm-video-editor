"""Ficha técnica de un video en JSON: contenedor, pistas, dimensiones con rotación, fps,
si el frame rate es constante, loudness y la regla tiempo -> cuadro (A02, B01).
Uso: python tecnico.py <video> <salida.json> [--frames]"""

import argparse
import json
import math
import re
import subprocess
import sys
from fractions import Fraction
from pathlib import Path


class ErrorTecnico(Exception):
    """Falla esperada: se avisa por stderr, se sale con código 1 y NO se escribe el JSON."""


def _correr(args):
    try:
        return subprocess.run(args, capture_output=True, text=True,
                              encoding="utf-8", errors="replace")
    except OSError as exc:  # ffprobe/ffmpeg no están en el PATH
        raise ErrorTecnico(f"no se pudo ejecutar {args[0]}: {exc}") from exc


def _ffprobe(ruta, paquetes=False):
    cmd = (["ffprobe", "-v", "error", "-show_streams", "-show_format"]
           + (["-count_packets"] if paquetes else []) + ["-of", "json", str(ruta)])
    r = _correr(cmd)
    if r.returncode != 0:
        raise ErrorTecnico(f"ffprobe falló sobre {ruta}: {r.stderr.strip()}")
    try:
        return json.loads(r.stdout)
    except ValueError as exc:  # salida vacía o truncada
        raise ErrorTecnico(f"ffprobe no devolvió JSON para {ruta}: {exc}") from exc


def _num(valor, cast=float):
    try:
        return cast(valor)
    except (TypeError, ValueError):
        return None


def _fraccion(texto):
    """r_frame_rate / avg_frame_rate ('30000/1001', '30/1', '0/0') como Fraction positiva."""
    try:
        f = Fraction(texto)
    except (TypeError, ValueError, ZeroDivisionError):
        return None
    return f if f > 0 else None


def _rotacion(pista):
    """Rotación de la display matrix, normalizada a 0, 90, 180 o 270."""
    for dato in pista.get("side_data_list") or []:
        if isinstance(dato, dict) and "rotation" in dato:
            return int(round(float(dato["rotation"]))) % 360
    return 0


def _n_frames(pista, ruta):
    """nb_frames de la pista; si el contenedor no lo trae, se cuentan los paquetes."""
    declarado = _num(pista.get("nb_frames"), int)
    if declarado:
        return declarado
    videos = [s for s in _ffprobe(ruta, paquetes=True).get("streams", [])
              if s.get("codec_type") == "video"]
    return _num(videos[0].get("nb_read_packets"), int) if videos else 0


def _loudness(ruta, indice_audio):
    """Bloque Summary de ebur128: I (LUFS), LRA (LU) y el pico verdadero (dBFS)."""
    r = _correr(["ffmpeg", "-nostats", "-i", str(ruta), "-map", f"0:{indice_audio}",
                 "-af", "ebur128=peak=true", "-f", "null", "-"])
    resumen = r.stderr.rsplit("Summary:", 1)[-1] if r.returncode == 0 else ""
    patrones = {"integrado_lufs": r"I:\s*(-?[\d.]+)\s*LUFS",
                "rango_lra": r"LRA:\s*(-?[\d.]+)\s*LU",
                "pico_verdadero_dbtp": r"Peak:\s*(-?[\d.]+)\s*dBFS"}
    hallados = {clave: re.search(patron, resumen) for clave, patron in patrones.items()}
    if not all(hallados.values()):
        return None
    return {clave: _num(h.group(1)) for clave, h in hallados.items()}


def _tiempos_cuadros(ruta):
    """pts_time de todos los cuadros de video, ordenados (orden de presentación)."""
    r = _correr(["ffprobe", "-v", "error", "-select_streams", "v:0",
                 "-show_entries", "packet=pts_time", "-of", "csv=p=0", str(ruta)])
    if r.returncode != 0:
        raise ErrorTecnico(f"ffprobe no pudo leer los tiempos de {ruta}: {r.stderr.strip()}")
    tiempos = (_num(linea) for linea in r.stdout.splitlines() if linea.strip())
    return sorted(t for t in tiempos if t is not None)


def _ficha_video(pista, n_frames):
    guardado_ancho = _num(pista.get("width"), int) or 0
    guardado_alto = _num(pista.get("height"), int) or 0
    rotacion = _rotacion(pista)
    ancho, alto = ((guardado_alto, guardado_ancho) if rotacion in (90, 270)
                   else (guardado_ancho, guardado_alto))
    nominal, promedio = pista.get("r_frame_rate"), pista.get("avg_frame_rate")
    f_nominal, f_promedio = _fraccion(nominal), _fraccion(promedio)
    cfr = f_nominal is not None and f_nominal == f_promedio
    fps = round(float(f_promedio), 6) if f_promedio is not None else None
    divisor = (math.gcd(ancho, alto) or 1) if ancho and alto else 0
    ficha = {"index": pista.get("index"), "codec": pista.get("codec_name"),
             "perfil": pista.get("profile"), "pix_fmt": pista.get("pix_fmt"),
             "ancho_guardado": guardado_ancho, "alto_guardado": guardado_alto,
             "rotacion": rotacion, "ancho": ancho, "alto": alto,
             "relacion_aspecto": (f"{ancho // divisor}:{alto // divisor}" if divisor else None),
             "fps_nominal": nominal, "fps_promedio": promedio, "fps": fps, "cfr": cfr,
             "n_frames": n_frames, "duracion_s": _num(pista.get("duration")),
             "bitrate_bps": _num(pista.get("bit_rate"), int)}
    return ficha, cfr, fps


def _ficha_audio(pista, ruta, indice):
    return {"index": indice, "codec": pista.get("codec_name"),
            "sample_rate": _num(pista.get("sample_rate"), int),
            "canales": _num(pista.get("channels"), int),
            "layout": pista.get("channel_layout"),
            "bitrate_bps": _num(pista.get("bit_rate"), int),
            "duracion_s": _num(pista.get("duration")), "loudness": _loudness(ruta, indice)}


def _ruta_frames(salida):
    base = salida.name[:-5] if salida.name.endswith(".json") else salida.name
    return salida.parent / (base + ".frames.csv")


def describir(ruta):
    """Ficha de un medio como dict. No escribe nada: la usan `ficha` e inventario.py."""
    if not ruta.is_file():
        raise ErrorTecnico(f"no existe el archivo: {ruta}")
    datos = _ffprobe(ruta)
    pistas = datos.get("streams") or []
    if not pistas:
        raise ErrorTecnico(f"el archivo no tiene pistas de medios: {ruta}")
    videos = [s for s in pistas if s.get("codec_type") == "video"]
    audios = [s for s in pistas if s.get("codec_type") == "audio"]
    formato = datos.get("format") or {}

    ficha_video = ficha_audio = None
    cfr, fps = False, None
    if videos:
        ficha_video, cfr, fps = _ficha_video(videos[0], _n_frames(videos[0], ruta))
    if audios:
        ficha_audio = _ficha_audio(audios[0], ruta, audios[0].get("index"))

    resultado = {
        "archivo": ruta.name,
        "ruta": str(ruta.resolve()),
        "tamano_bytes": ruta.stat().st_size,
        "contenedor": {"formato": formato.get("format_name"),
                       "duracion_s": _num(formato.get("duration")),
                       "bitrate_bps": _num(formato.get("bit_rate"), int),
                       "n_pistas": _num(formato.get("nb_streams"), int)},
        "pistas": [{"index": s.get("index"), "tipo": s.get("codec_type"),
                    "codec": s.get("codec_name"),
                    "duracion_s": _num(s.get("duration"))} for s in pistas],
        "video": ficha_video,
        "audio": ficha_audio,
        "tiempo": {"base": "cfr" if cfr else "vfr", "fps": fps,
                   "regla": "cuadro = floor(t * fps)", "archivo_frames": None},
    }
    return resultado


def ficha(ruta, salida, forzar_frames):
    resultado = describir(ruta)
    video = resultado["video"]
    con_frames = bool(video) and (forzar_frames or not video["cfr"])
    salida.parent.mkdir(parents=True, exist_ok=True)
    if con_frames:
        resultado["tiempo"]["regla"] = ("cuadro = el de t_s más cercano sin pasarse, "
                                        "en archivo_frames")
        resultado["tiempo"]["archivo_frames"] = _ruta_frames(salida).name
        filas = ["cuadro,t_s"] + [f"{i},{t:.6f}"
                                  for i, t in enumerate(_tiempos_cuadros(ruta))]
        _ruta_frames(salida).write_text("\n".join(filas) + "\n", encoding="utf-8")
    salida.write_text(json.dumps(resultado, indent=2, ensure_ascii=False) + "\n",
                      encoding="utf-8")


def main(argv=None):
    parser = argparse.ArgumentParser(description="Ficha técnica de un video en JSON.")
    parser.add_argument("video")
    parser.add_argument("salida")
    parser.add_argument("--frames", action="store_true",
                        help="escribe el CSV de tiempos aunque el video sea CFR")
    args = parser.parse_args(argv)
    try:
        ficha(Path(args.video), Path(args.salida), args.frames)
    except ErrorTecnico as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    print(f"OK {args.salida}")
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    sys.exit(main())
