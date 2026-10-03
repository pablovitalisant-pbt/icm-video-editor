"""Dónde está la cara de la persona en el raw y cuánto se mueve (B03): mide el encuadre
que necesitan `Encuadre` y `DisenoPanel` (los ojos a tal altura). Usa el detector YuNet de
OpenCV, que ve caras de ~10 a ~300 px: por eso achica el cuadro antes de mirarlo y después
devuelve las coordenadas a tamaño completo.
Uso: python rostro.py <video> <salida.json> [--desde S] [--hasta S] [--cada 0.5]
     [--ancho 540] [--modelo <onnx>]"""

import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path

import cv2
import numpy as np

MODELO = Path(__file__).resolve().parent / "modelos" / "face_detection_yunet_2026may.onnx"
URL_MODELO = ("https://media.githubusercontent.com/media/opencv/opencv_zoo/main/models/"
              "face_detection_yunet/face_detection_yunet_2026may.onnx")
UMBRAL_CARA = 0.7


class ErrorRostro(Exception):
    """Falla esperada: se avisa por stderr, se sale con código 1 y NO se escribe la salida."""


def visible(video):
    """(ancho, alto) del video tal como se ve, con la rotación de metadata ya aplicada."""
    r = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_streams", "-of", "json",
         str(video)],
        capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode != 0:
        raise ErrorRostro(f"no se pudo leer el video {video}: {r.stderr.strip()[:200]}")
    try:
        pistas = json.loads(r.stdout).get("streams") or []
    except ValueError as exc:
        raise ErrorRostro(f"ffprobe no devolvió JSON: {exc}")
    if not pistas:
        raise ErrorRostro(f"el archivo no tiene pista de video: {video}")
    pista = pistas[0]
    ancho, alto = int(pista["width"]), int(pista["height"])
    giro = 0
    for lado in pista.get("side_data_list") or []:
        if "rotation" in lado:
            giro = int(round(float(lado["rotation"]))) % 360
    if giro in (90, 270):
        ancho, alto = alto, ancho
    return ancho, alto


def cuadros(video, desde, hasta, cada, ancho, alto_escalado):
    """Cuadros del tramo, ya rotados y achicados, de a uno (nunca el video entero en RAM).
    Una sola pasada de FFmpeg: `fps` elige cada cuánto y `scale` achica a `ancho` px.
    La muestra `i` es el cuadro que el video muestra en `desde + i × cada`: `round=up`
    toma el último cuadro con tiempo ≤ ese momento (con el redondeo por defecto, la
    muestra de 1,0 s caía en el cuadro de ~0,23 s después) y `start_time=0` evita que
    se pierda la primera muestra cuando el primer cuadro no cae justo en 0 (S-053)."""
    cmd = ["ffmpeg", "-v", "error"]
    if desde is not None:
        cmd += ["-ss", str(desde)]
    if hasta is not None:
        cmd += ["-to", str(hasta)]
    cmd += ["-i", str(video),
            "-vf", f"fps=1/{cada}:round=up:start_time=0,scale={ancho}:{alto_escalado}",
            "-f", "rawvideo", "-pix_fmt", "bgr24", "-"]
    tam = ancho * alto_escalado * 3
    # El stderr de FFmpeg va a un archivo temporal: leerlo después de stdout se traba si
    # el proceso llena el caño mientras esperamos cuadros.
    with tempfile.TemporaryFile() as errores:
        proceso = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=errores)
        try:
            while True:
                crudo = proceso.stdout.read(tam)
                if len(crudo) < tam:      # se acabó el tramo (o quedó un cuadro cortado)
                    break
                yield np.frombuffer(crudo, dtype=np.uint8).reshape(alto_escalado, ancho, 3)
            proceso.stdout.close()
            proceso.wait()
        finally:
            if proceso.poll() is None:
                proceso.kill()
        if proceso.returncode != 0:
            errores.seek(0)
            raise ErrorRostro("ffmpeg falló: "
                              + errores.read().decode("utf-8", "replace").strip()[:300])


def cara_de(cuadro, detector, ancho_video, alto_video):
    """La cara más grande del cuadro (o None), en píxeles del video a tamaño completo.
    Los 5 puntos de YuNet vienen en el orden: ojo derecho de la persona, ojo izquierdo,
    nariz, comisura derecha, comisura izquierda."""
    alto, ancho = cuadro.shape[:2]
    detector.setInputSize((ancho, alto))
    _, caras = detector.detect(cuadro)
    if caras is None or len(caras) == 0:
        return None
    caja = max(caras, key=lambda c: float(c[2]) * float(c[3]))
    escala_x, escala_y = ancho_video / ancho, alto_video / alto
    punto = lambda k: [round(float(caja[4 + 2 * k]) * escala_x, 2),
                       round(float(caja[5 + 2 * k]) * escala_y, 2)]
    return {"x": round(float(caja[0]) * escala_x, 2),
            "y": round(float(caja[1]) * escala_y, 2),
            "ancho": round(float(caja[2]) * escala_x, 2),
            "alto": round(float(caja[3]) * escala_y, 2),
            "ojo_der": punto(0), "ojo_izq": punto(1), "nariz": punto(2),
            "boca_der": punto(3), "boca_izq": punto(4),
            "confianza": round(float(caja[14]), 3),
            "caras_extra": len(caras) - 1}


def medio(cara, eje):
    """El punto entre los ojos, en x o en y."""
    return (cara["ojo_der"][eje] + cara["ojo_izq"][eje]) / 2


def resumen_de(muestras):
    """Medianas y movimiento de la cara en todo el tramo; sin caras, todo en None."""
    caras = [m["cara"] for m in muestras if m["cara"] is not None]
    if not caras:
        return {"muestras": len(muestras), "con_cara": 0, "sin_cara": len(muestras),
                "ojos_y_mediana": None, "ojos_x_mediana": None, "ojos_y_p10_p90": None,
                "alto_cara_mediana": None, "movimiento_px": None}
    ojos_x = [medio(c, 0) for c in caras]
    ojos_y = [medio(c, 1) for c in caras]
    p10, p90 = np.percentile(ojos_y, [10, 90])
    return {"muestras": len(muestras), "con_cara": len(caras),
            "sin_cara": len(muestras) - len(caras),
            "ojos_y_mediana": round(float(np.median(ojos_y)), 2),
            "ojos_x_mediana": round(float(np.median(ojos_x)), 2),
            "ojos_y_p10_p90": [round(float(p10), 2), round(float(p90), 2)],
            "alto_cara_mediana": round(float(np.median([c["alto"] for c in caras])), 2),
            "movimiento_px": {"x": round(float(np.std(ojos_x)), 2),
                              "y": round(float(np.std(ojos_y)), 2)}}


def analizar(video, modelo, desde=None, hasta=None, cada=0.5, ancho=540):
    ancho_video, alto_video = visible(video)
    # ponytail: alto par para que los 3 bytes por píxel caigan justos; la diferencia de
    # relación de aspecto es de medio píxel.
    escalado = max(2, round(alto_video * ancho / ancho_video / 2) * 2)
    detector = cv2.FaceDetectorYN.create(str(modelo), "", (ancho, escalado), UMBRAL_CARA)
    muestras = []
    for i, cuadro in enumerate(cuadros(video, desde, hasta, cada, ancho, escalado)):
        muestras.append({"t": round((desde or 0.0) + i * cada, 3),
                         "cara": cara_de(cuadro, detector, ancho_video, alto_video)})
    return {"archivo": str(video), "video": {"ancho": ancho_video, "alto": alto_video},
            "desde": desde, "hasta": hasta, "cada": cada,
            "muestras": muestras, "resumen": resumen_de(muestras)}


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Dónde está la cara de la persona en el raw (B03).")
    parser.add_argument("video")
    parser.add_argument("salida")
    parser.add_argument("--desde", type=float)
    parser.add_argument("--hasta", type=float)
    parser.add_argument("--cada", type=float, default=0.5)
    parser.add_argument("--ancho", type=int, default=540)
    parser.add_argument("--modelo", default=str(MODELO))
    args = parser.parse_args(argv)

    try:
        if not Path(args.modelo).is_file():
            raise ErrorRostro(
                f"no está el modelo de caras: {args.modelo}\n"
                "Bajalo (229.738 bytes) a _sistema/herramientas/modelos/ con:\n"
                f'  Invoke-WebRequest "{URL_MODELO}" -OutFile '
                '"_sistema\\herramientas\\modelos\\face_detection_yunet_2026may.onnx"')
        if not Path(args.video).is_file():
            raise ErrorRostro(f"no existe el archivo: {args.video}")
        resultado = analizar(args.video, args.modelo, args.desde, args.hasta, args.cada,
                             args.ancho)
    except ErrorRostro as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    salida = Path(args.salida)
    salida.parent.mkdir(parents=True, exist_ok=True)
    salida.write_text(json.dumps(resultado, indent=2, ensure_ascii=False) + "\n",
                      encoding="utf-8")
    print(f"OK {args.salida}")
    print(json.dumps(resultado["resumen"], ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    sys.exit(main())
