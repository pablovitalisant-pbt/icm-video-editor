"""recorte.py (S-128): la silueta (alfa) de la persona y su contorno, una sola vez por video.

Corre RobustVideoMatting en CPU, cuadro por cuadro por una tubería de FFmpeg (nunca el video
entero en RAM), y deja `alfa.mp4` (blanco = persona) y `contorno.mp4` (la silueta engordada
`--borde` px), dos videos de luma del largo del video.

Uso: python recorte.py <video> <carpeta_salida> [--borde 12] [--ratio 0.25] [--hasta S]
"""

import argparse
import json
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import cv2
import numpy as np

RAIZ = Path(__file__).resolve().parent          # _sistema/herramientas
TERCEROS = RAIZ / "terceros"                    # el código del modelo
PESOS = RAIZ / "modelos" / "rvm_mobilenetv3.pth"
BORDE, RATIO = 12, 0.25
PISO, BANDA = 0.35, 0.3                         # alfa = clip((a − 0.35) / 0.3, 0, 1)
CMP4 = ["-c:v", "libx264", "-crf", "14", "-pix_fmt", "yuv420p", "-an"]


def contorno_de(alfa, borde):
    """La silueta engordada `borde` px (núcleo elíptico), unida (máximo) con el alfa."""
    alfa = alfa.astype(np.float32)
    if borde <= 0:
        return alfa
    nucleo = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * borde + 1, 2 * borde + 1))
    return np.maximum(cv2.dilate((alfa > 0.5).astype(np.float32), nucleo), alfa)


def ficha(video):
    """(ancho, alto, fps, fps de texto) del video como se ve, con la rotación aplicada."""
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                        "stream=width,height,r_frame_rate:stream_side_data=rotation", "-of",
                        "json", str(video)], capture_output=True, text=True, encoding="utf-8")
    pista = json.loads(r.stdout)["streams"][0]
    ancho, alto = pista["width"], pista["height"]
    lado = pista.get("side_data_list") or [{}]
    if abs(int(float(lado[0].get("rotation", 0)))) in (90, 270):
        ancho, alto = alto, ancho
    texto = pista["r_frame_rate"]
    return ancho, alto, float(texto.split("/")[0]) / float(texto.split("/")[1]), texto


def cargar_modelo():
    """El modelo con los pesos de PESOS. Importa torch recién acá (tarda ~2 s)."""
    sys.path.insert(0, str(TERCEROS))
    import torch
    from rvm import MattingNetwork

    torch.set_num_threads(max(1, (os.cpu_count() or 2) // 2))
    modelo = MattingNetwork("mobilenetv3").eval()
    modelo.load_state_dict(torch.load(PESOS, map_location="cpu"))
    return torch, modelo


def recortar(video, salida, borde, ratio, hasta):
    ancho, alto, fps, fps_texto = ficha(video)
    limite = None if hasta is None else max(1, int(round(hasta * fps)))
    entrada = ["-f", "rawvideo", "-pix_fmt", "gray", "-s", "%dx%d" % (ancho, alto),
               "-r", fps_texto, "-i", "-"]
    salida.mkdir(parents=True, exist_ok=True)
    tubos = [subprocess.Popen(["ffmpeg", "-y", "-v", "error"] + entrada + CMP4 + [str(salida / n)],
                              stdin=subprocess.PIPE) for n in ("alfa.mp4", "contorno.mp4")]
    torch, modelo = cargar_modelo()
    t0, cuadros = time.monotonic(), 0
    with tempfile.TemporaryFile() as errores:
        lectura = subprocess.Popen(["ffmpeg", "-v", "error", "-i", str(video), "-f", "rawvideo",
                                    "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE,
                                   stderr=errores)
        with torch.inference_mode():
            memoria = [None] * 4
            while limite is None or cuadros < limite:
                datos = lectura.stdout.read(ancho * alto * 3)
                if not datos:
                    break
                x = np.frombuffer(datos, np.uint8).reshape(alto, ancho, 3).copy()
                x = torch.from_numpy(x).permute(2, 0, 1).float().div(255).unsqueeze(0)
                _, pha, *memoria = modelo(x, *memoria, downsample_ratio=ratio)
                alfa = np.clip((pha[0, 0].numpy() - PISO) / BANDA, 0, 1).astype(np.float32)
                for tubo, capa in zip(tubos, (alfa, contorno_de(alfa, borde))):
                    tubo.stdin.write((capa * 255).round().astype(np.uint8).tobytes())
                cuadros += 1
        lectura.stdout.close()
        lectura.wait()
        errores.seek(0)
        texto = errores.read().decode("utf-8", "replace")
    for tubo in tubos:
        tubo.stdin.close()
        tubo.wait()
    if cuadros == 0:
        return _error("FFmpeg no entregó cuadros de %s: %s" % (video, texto[-300:].strip()))

    segundos = time.monotonic() - t0
    estat = Path(video).stat()
    datos = {"video": {"ruta": str(Path(video).resolve()), "tamano": estat.st_size,
                       # S-133: milisegundos, la misma unidad que el mtimeMs del motor
                       "fecha": estat.st_mtime_ns / 1e6},
             "fps": fps, "cuadros": cuadros, "ancho": ancho, "alto": alto, "borde": borde,
             "ratio": ratio, "hasta": hasta, "segundos": round(cuadros / fps, 3),
             "ms_por_cuadro": round(1000 * segundos / cuadros, 1)}
    (salida / "recorte.json").write_text(json.dumps(datos, ensure_ascii=False, indent=2),
                                         encoding="utf-8")
    print("OK recorte %s: %d cuadros en %.1f s (%.0f ms por cuadro)" % (
        salida, cuadros, segundos, datos["ms_por_cuadro"]))
    return 0


def _error(mensaje):
    print("ERROR: " + mensaje, file=sys.stderr)
    return 2


def main(argv):
    ap = argparse.ArgumentParser(description="La silueta y el contorno de la persona (S-128).")
    ap.add_argument("video")
    ap.add_argument("carpeta_salida")
    ap.add_argument("--borde", type=int, default=BORDE)
    ap.add_argument("--ratio", type=float, default=RATIO)
    ap.add_argument("--hasta", type=float, default=None)
    args = ap.parse_args(argv)

    video, salida = Path(args.video), Path(args.carpeta_salida)
    if not video.is_file():
        return _error("no existe el video: %s" % video)
    if args.borde < 0:
        return _error("--borde no puede ser negativo: %d" % args.borde)

    ya = salida / "recorte.json"
    if ya.is_file():
        try:
            previo = json.loads(ya.read_text(encoding="utf-8"))
        except ValueError:
            previo = {}
        # S-133: mismo criterio que el motor (ruta, tamano y fecha en ms, con 1 ms de margen)
        estat, v = video.stat(), previo.get("video", {})
        igual = (v.get("ruta") == str(video.resolve())
                 and v.get("tamano") == estat.st_size
                 and abs(v.get("fecha", 0) - estat.st_mtime_ns / 1e6) < 1
                 and previo.get("borde") == args.borde
                 and previo.get("ratio") == args.ratio
                 and previo.get("hasta") == args.hasta)
        if igual and all((salida / n).is_file() for n in ("alfa.mp4", "contorno.mp4")):
            print("OK ya estaba %s" % salida)
            return 0
    if not PESOS.is_file():
        return _error("faltan los pesos del modelo: %s" % PESOS)
    return recortar(video, salida, args.borde, args.ratio, args.hasta)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    sys.exit(main(sys.argv[1:]))
