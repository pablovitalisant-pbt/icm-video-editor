"""El corte apaisado pasado a vertical (S-102): 1080 × 1920, cuadro por cuadro, con el
encuadre que ya tiene cada toma (`encuadres.json`: su `modo` y su `persona`) y la geometría
de `encuadre_logica.py`. Lo que sigue del ICM (voz, mezcla, render de la persona) recibe un
vertical como si el material hubiera sido vertical.
FFmpeg decodifica a `rawvideo rgb24`, Python compone y FFmpeg codifica; el audio del corte
se copia sin tocar y nunca hay cuadros en disco.
Uso: python reencuadre.py <corte apaisado.mp4> <cortes.json> <encuadres.json> <salida.mp4>"""

import json
import subprocess
import sys
import time
from pathlib import Path

import cv2
import numpy as np

from encuadre_logica import LIENZO_ALTO, LIENZO_ANCHO, ventanas

SIGMA_FONDO = 40         # el desenfoque del fondo en `completo`
OSCURO_FONDO = 0.6       # cuánto se oscurece el fondo en `completo`
OCTAVO = 8               # el gaussiano se hace a un octavo y se vuelve a subir: a tamaño
#                          completo un sigma de 40 cuesta ~1 s por cuadro


class ErrorReencuadre(Exception):
    """Falla esperada: una línea por stderr y código 2."""


def _fraccion(texto):
    """'30/1' o '30000/1001' a float; 0.0 si no es un número."""
    try:
        arriba, _, abajo = str(texto).partition("/")
        return float(arriba) / float(abajo or 1)
    except (TypeError, ValueError):
        return 0.0


def _medida(corte):
    """El ancho, el alto y los fps del corte."""
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_streams",
                        "-of", "json", str(corte)], capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    try:
        pista = json.loads(r.stdout)["streams"][0]
        ancho, alto = int(pista["width"]), int(pista["height"])
    except (ValueError, KeyError, IndexError, TypeError) as exc:
        raise ErrorReencuadre(f"no se pudo leer el corte {corte}: "
                              + r.stderr.strip()[:200]) from exc
    fps = _fraccion(pista.get("r_frame_rate"))
    if not ancho or not alto or not fps:
        raise ErrorReencuadre(f"el corte no dice su medida o sus fps: {corte}")
    return ancho, alto, fps


def _json(ruta, clave):
    try:
        datos = json.loads(Path(ruta).read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise ErrorReencuadre(f"no se pudo leer {ruta}: {exc}") from exc
    if not isinstance(datos, dict) or not isinstance(datos.get(clave), list) or not datos[clave]:
        raise ErrorReencuadre(f"{ruta} no tiene '{clave}'")
    return datos


def _segmentos(datos):
    """(montaje_desde, montaje_hasta, raw_desde) de cada segmento, en orden."""
    salida = []
    for s in datos["segmentos"]:
        try:
            salida.append((float(s["montaje_desde"]), float(s["montaje_hasta"]),
                           float(s["raw_desde"])))
        except (TypeError, KeyError, ValueError) as exc:
            raise ErrorReencuadre(f"segmento mal armado: {s}") from exc
    return sorted(salida)


def _crudo(segmentos, t):
    """El segundo del material que corresponde a un segundo del corte."""
    for desde, hasta, raw in segmentos:
        if desde <= t < hasta:
            return raw + (t - desde)
    desde, hasta, raw = segmentos[-1]          # el borde final del corte
    return raw + min(max(t, desde), hasta) - desde


def _toma(tomas, crudo):
    """La toma que contiene ese segundo del material; si ninguna, la más cercana."""
    for toma in tomas:
        if float(toma["desde"]) <= crudo < float(toma["hasta"]):
            return toma
    return min(tomas, key=lambda x: max(float(x["desde"]) - crudo, crudo - float(x["hasta"]),
                                        0.0))


def _cubrir(cuadro):
    """El cuadro escalado para cubrir el lienzo, recortado al centro."""
    alto, ancho = cuadro.shape[:2]
    escala = max(LIENZO_ANCHO / ancho, LIENZO_ALTO / alto)
    grande = cv2.resize(cuadro, (max(LIENZO_ANCHO, round(ancho * escala)),
                                 max(LIENZO_ALTO, round(alto * escala))))
    x, y = (grande.shape[1] - LIENZO_ANCHO) // 2, (grande.shape[0] - LIENZO_ALTO) // 2
    return grande[y:y + LIENZO_ALTO, x:x + LIENZO_ANCHO]


def _desenfocar(fondo):
    """Un gaussiano grande, hecho a un octavo y vuelto a subir."""
    alto, ancho = fondo.shape[:2]
    chico = cv2.resize(fondo, (max(1, ancho // OCTAVO), max(1, alto // OCTAVO)),
                       interpolation=cv2.INTER_AREA)
    chico = cv2.GaussianBlur(chico, (0, 0), SIGMA_FONDO / OCTAVO)
    return cv2.resize(chico, (ancho, alto), interpolation=cv2.INTER_LINEAR)


def _recorte(cuadro, w):
    return cuadro[w["y"]:w["y"] + w["h"], w["x"]:w["x"] + w["w"]]


def componer(cuadro, toma, ancho, alto, crudo):
    """El cuadro del lienzo según el modo de la toma, y el modo que se usó de verdad."""
    modo, persona = toma.get("modo") or "completo", toma.get("persona")
    w = ventanas(toma, modo, persona, ancho, alto, t=crudo)
    if modo in ("una", "habla") and w:
        return cv2.resize(_recorte(cuadro, w[0]), (LIENZO_ANCHO, LIENZO_ALTO)), modo
    if modo == "apilado" and w:
        lienzo = np.zeros((LIENZO_ALTO, LIENZO_ANCHO, 3), dtype=np.uint8)
        for v in w:
            y, banda = v["destino"]["y"], v["destino"]["h"]
            lienzo[y:y + banda] = cv2.resize(_recorte(cuadro, v), (LIENZO_ANCHO, banda))
        return lienzo, modo
    destino = ventanas(toma, "completo", None, ancho, alto)[0]["destino"]
    y, banda = destino["y"], destino["h"]
    lienzo = (_desenfocar(_cubrir(cuadro)) * OSCURO_FONDO).astype(np.uint8)
    lienzo[y:y + banda] = cv2.resize(cuadro, (LIENZO_ANCHO, banda))
    return lienzo, "completo"


def _render(corte, salida, segmentos, tomas, ancho, alto, ancho_m, alto_m, fps):
    """Una pasada por tubería: FFmpeg decodifica, Python compone y FFmpeg codifica."""
    lector = subprocess.Popen(["ffmpeg", "-v", "error", "-i", str(corte), "-f", "rawvideo",
                               "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE,
                              stderr=subprocess.PIPE)
    escritor = subprocess.Popen(
        ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s",
         f"{LIENZO_ANCHO}x{LIENZO_ALTO}", "-r", str(fps), "-i", "-", "-i", str(corte),
         "-map", "0:v", "-map", "1:a?", "-c:v", "libx264", "-crf", "18", "-preset", "medium",
         "-pix_fmt", "yuv420p", "-c:a", "copy", "-movflags", "+faststart", str(salida)],
        stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    tam = ancho * alto * 3
    cuadros, por_modo, usadas, sale = 0, {m: 0 for m in ("una", "habla", "apilado",
                                                         "completo")}, [], []
    try:
        while True:
            crudo = lector.stdout.read(tam)
            if len(crudo) < tam:
                break
            cuadro = np.frombuffer(crudo, dtype=np.uint8).reshape(alto, ancho, 3)
            segundo = _crudo(segmentos, cuadros / fps)
            toma = _toma(tomas, segundo)
            lienzo, modo = componer(cuadro, toma, ancho_m, alto_m, segundo)
            escritor.stdin.write(lienzo.tobytes())
            cuadros += 1
            por_modo[modo] += 1
            if toma["n"] not in usadas:
                usadas.append(toma["n"])
            if toma.get("se_sale") and toma["n"] not in sale:
                sale.append(toma["n"])
    except (BrokenPipeError, OSError) as exc:
        raise ErrorReencuadre(f"FFmpeg cortó la tubería: {exc}") from exc
    finally:
        lector.stdout.close()
        escritor.stdin.close()
        lector.wait()
        escritor.wait()
    if lector.returncode != 0:
        raise ErrorReencuadre("FFmpeg no pudo leer el corte: "
                              + lector.stderr.read().decode("utf-8", "replace")[:200])
    if escritor.returncode != 0:
        raise ErrorReencuadre("FFmpeg no pudo escribir la salida: "
                              + escritor.stderr.read().decode("utf-8", "replace")[:200])
    if not cuadros:
        raise ErrorReencuadre("el corte no tiene ningún cuadro que reencuadrar")
    return {"cuadros": cuadros, "fps": round(fps, 3), "duracion_s": round(cuadros / fps, 3),
            "segundos": {m: round(por_modo[m] / fps, 3) for m in por_modo},
            "tomas_usadas": usadas, "se_sale": sale}


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) != 4:
        print("ERROR: uso: reencuadre.py <corte.mp4> <cortes.json> <encuadres.json> "
              "<salida.mp4>", file=sys.stderr)
        return 2
    corte, cortes, encuadres, salida = (Path(a) for a in argv)
    try:
        for ruta in (corte, cortes, encuadres):
            if not ruta.is_file():
                raise ErrorReencuadre(f"no existe el archivo: {ruta}")
        ancho, alto, fps = _medida(corte)
        if alto > ancho:
            raise ErrorReencuadre("el corte ya es vertical: no hace falta reencuadrar")
        segmentos = _segmentos(_json(cortes, "segmentos"))
        datos = _json(encuadres, "tomas")
        ancho_m, alto_m = int(datos["ancho"]), int(datos["alto"])
        if (ancho, alto) != (ancho_m, alto_m):
            raise ErrorReencuadre(f"el corte mide {ancho}x{alto} y los encuadres se midieron "
                                  f"sobre {ancho_m}x{alto_m}: no se pueden recortar")
        salida.parent.mkdir(parents=True, exist_ok=True)
        empezo = time.time()
        medidas = _render(corte, salida, segmentos, datos["tomas"], ancho, alto, ancho_m,
                          alto_m, fps)
        medidas["segundos_render"] = round(time.time() - empezo, 2)
    except ErrorReencuadre as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2
    except (TypeError, KeyError, ValueError) as exc:
        print(f"ERROR: los encuadres están mal armados: {exc}", file=sys.stderr)
        return 2

    Path(str(salida) + ".json").write_text(
        json.dumps(medidas, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"OK {salida}: {medidas['cuadros']} cuadros, {medidas['duracion_s']:.1f} s; "
          + ", ".join(f"{m} {medidas['segundos'][m]:.1f} s" for m in ("una", "habla",
                                                                     "apilado", "completo")))
    if medidas["se_sale"]:
        print("AVISO: la persona se sale de su ventana en las tomas "
              + ", ".join(str(n) for n in medidas["se_sale"]))
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    sys.exit(main())
