"""El color de la imagen de la persona en un video (S-117): mide cuadros donde se ve a la
persona y da números comparables entre una referencia y el raw; y el filtro que lleva el
color del corte al del estilo (S-118).

`color.py --medir <video> <salida.json> [--desde S] [--hasta S] [--muestras N] [--todo]`
`color.py --igualar <video> <objetivo.json> <filtro.json> [--fuerza K] [--todo]`
`color.py --aplicar <video> <filtro.json> <salida.mp4>`

Los cuadros se leen por tubería de FFmpeg (no `cv2.VideoCapture`: OpenCV no abre rutas no
ASCII en Windows) y la rotación de metadata queda aplicada. La cara la ve YuNet
(`modelos/face_detection_yunet_2026may.onnx`). Cada medida es la mediana entre los cuadros
servidos. Sin `--todo`, las cuentas van dentro del rectángulo de la persona.
"""

import argparse
import json
import subprocess
import sys
from pathlib import Path

import numpy as np

MODELO = Path(__file__).resolve().parent / "modelos" / "face_detection_yunet_2026may.onnx"
ANCHO = 360
UMBRAL_CARA = 0.6
ALTO_MIN = 0.08
MEDIDAS = ("luma_media", "luma_p05", "luma_p95", "contraste", "saturacion", "temperatura",
           "tinte", "vineta", "piel_luma")
MUESTRAS_IGUALAR = 24
NEUTRO = {"B": 0.0, "C": 1.0, "S": 1.0, "T": 0.0, "G": 0.0, "V": 0.0}
LIMITES = {"B": (-0.2, 0.2), "C": (0.7, 1.5), "S": (0.5, 1.8), "T": (-0.25, 0.25),
           "G": (-0.25, 0.25), "V": (0.0, 1.0)}
VINETA_MIN = 0.95                   # por debajo de esto hay viñeta que buscar (S-122)
DE_MEDIDA = {"luma_media": "B", "contraste": "C", "saturacion": "S", "temperatura": "T",
             "tinte": "G", "vineta": "V"}
TOLERANCIA = {"luma_media": 0.02, "contraste": 0.03, "saturacion": 0.02, "temperatura": 0.01,
              "tinte": 0.01, "vineta": 0.03}
PASO = 0.8                          # cuánto del error se corrige en cada vuelta


class ErrorColor(Exception):
    pass


def _duracion(video):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                        "-of", "json", str(video)], capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    try:
        return float(json.loads(r.stdout)["format"]["duration"])
    except (ValueError, KeyError, TypeError):
        raise ErrorColor(f"no se puede leer el video: {video}")


def _fps(video):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                        "stream=r_frame_rate", "-of", "json", str(video)], capture_output=True,
                       text=True, encoding="utf-8", errors="replace")
    try:
        num, den = json.loads(r.stdout)["streams"][0]["r_frame_rate"].split("/")
        return float(num) / float(den) or 24.0
    except (ValueError, IndexError, KeyError, TypeError, ZeroDivisionError):
        return 24.0


def _tiene_audio(video):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries",
                        "stream=codec_type", "-of", "json", str(video)], capture_output=True,
                       text=True, encoding="utf-8", errors="replace")
    try:
        return bool(json.loads(r.stdout).get("streams"))
    except (ValueError, TypeError):
        return False


def _cuadro(video, t):
    """El cuadro del instante `t`, a `ANCHO` de ancho sin deformar, `HxWx3` RGB, o None."""
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", str(video),
                        "-frames:v", "1", "-vf", f"scale={ANCHO}:-1", "-f", "rawvideo",
                        "-pix_fmt", "rgb24", "-"], capture_output=True)
    crudo = r.stdout
    if len(crudo) < ANCHO * 3:
        return None
    alto = len(crudo) // (ANCHO * 3)
    return np.frombuffer(crudo[:alto * ANCHO * 3], np.uint8).reshape(alto, ANCHO, 3)


def _yu(alto):
    import cv2
    if not MODELO.is_file():
        raise ErrorColor(f"falta el modelo de caras: {MODELO}")
    det = cv2.FaceDetectorYN.create(str(MODELO), "", (ANCHO, alto), UMBRAL_CARA)
    det.setInputSize((ANCHO, alto))
    return det


def _cara(det, cuadro):
    """La fila de la cara más grande que sirve (puntaje y alto mínimos), o None."""
    _, filas = det.detect(cuadro[:, :, ::-1])          # YuNet, en BGR
    if filas is None:
        return None
    alto = cuadro.shape[0]
    buenas = [f for f in filas
              if float(f[-1]) >= UMBRAL_CARA and float(f[3]) >= ALTO_MIN * alto]
    return max(buenas, key=lambda f: float(f[3]), default=None)


def _region(cara, alto, ancho):
    """El rectángulo de la persona: 3 × el ancho de la cara y 4 × su alto, centrado en ella y
    recortado al cuadro. Devuelve (x, y, ancho, alto) en píxeles del cuadro medido."""
    x, y, w, h = (float(cara[i]) for i in range(4))
    cx, cy = x + w / 2, y + h / 2
    x0, x1 = max(0, int(round(cx - 1.5 * w))), min(ancho, int(round(cx + 1.5 * w)))
    y0, y1 = max(0, int(round(cy - 2 * h))), min(alto, int(round(cy + 2 * h)))
    return x0, y0, x1 - x0, y1 - y0


def _medidas(cuadro, cara, todo=False):
    """Las medidas del cuadro, en 0 a 1. Con `--todo` o sin cara, sobre el cuadro entero; sin
    `--todo` y con cara, dentro del rectángulo de la persona (la viñeta sigue siendo del
    cuadro entero, y es null en los cuadros donde ese rectángulo no cubre la mitad)."""
    import cv2
    alto, ancho = cuadro.shape[:2]
    region = None if (todo or cara is None) else _region(cara, alto, ancho)
    x0, y0, ancho_z, alto_z = region or (0, 0, ancho, alto)
    zona = cuadro[y0:y0 + alto_z, x0:x0 + ancho_z]
    im = zona.astype(np.float32) / 255.0
    r, g, b = im[:, :, 0], im[:, :, 1], im[:, :, 2]
    yf = (0.2126 * cuadro[:, :, 0] + 0.7152 * cuadro[:, :, 1]
          + 0.0722 * cuadro[:, :, 2]).astype(np.float32) / 255.0
    y = yf[y0:y0 + alto_z, x0:x0 + ancho_z]
    s_ = cv2.cvtColor(zona, cv2.COLOR_RGB2HSV)[:, :, 1].astype(np.float32) / 255.0
    p05, p95 = float(np.percentile(y, 5)), float(np.percentile(y, 95))
    vineta = None
    if region is None or ancho_z * alto_z >= 0.5 * ancho * alto:
        e = max(1, int(0.15 * ancho))
        esquinas = np.concatenate([yf[:e, :e].ravel(), yf[:e, -e:].ravel(),
                                   yf[-e:, :e].ravel(), yf[-e:, -e:].ravel()])
        centro = yf[alto // 4:alto - alto // 4, ancho // 4:ancho - ancho // 4]
        medio = float(centro.mean())
        vineta = float(esquinas.mean() / medio) if medio > 1e-6 else None   # negro: no hay
    piel = None
    if cara is not None:
        x, yy, w, h = (float(cara[i]) for i in range(4))
        cx, cy = x + w / 2, yy + h / 2
        xa, xb = max(0, int(cx - 0.3 * w)), min(ancho, int(round(cx + 0.3 * w)))
        ya, yb = max(0, int(cy - 0.3 * h)), min(alto, int(round(cy + 0.3 * h)))
        if xb > xa and yb > ya:
            piel = float(yf[ya:yb, xa:xb].mean())
    return {"luma_media": float(y.mean()), "luma_p05": p05, "luma_p95": p95,
            "contraste": p95 - p05, "saturacion": float(s_.mean()),
            "temperatura": float(r.mean() - b.mean()),
            "tinte": float(g.mean() - (r.mean() + b.mean()) / 2),
            "vineta": vineta, "piel_luma": piel,
            "region": None if region is None else list(region)}


def _mediana(cuadros, clave):
    vals = [c[clave] for c in cuadros if c[clave] is not None]
    return float(np.median(vals)) if vals else None


def _redondo(valor):
    return None if valor is None else round(valor, 4)


def _num(valor):
    return "—" if valor is None else f"{valor:.3f}".replace(".", ",")


def _texto_filtro(p):
    """El filtro para `-vf` de FFmpeg. La temperatura y el tinte van con ganancias por canal
    (`colorchannelmixer`), que sí mueven un gris neutro (S-122)."""
    texto = (f"eq=brightness={p['B']:.4f}:contrast={p['C']:.4f}:saturation={p['S']:.4f},"
             f"colorchannelmixer=rr={1 + p['T']:.4f}:gg={1 + p['G']:.4f}:bb={1 - p['T']:.4f}")
    if p["V"] > 0:
        texto += f",vignette=angle={p['V']:.4f}"
    return texto


def _medir(video, salida, desde, hasta, muestras, todo):
    duracion = _duracion(video)
    hasta = duracion if hasta is None else hasta
    paso = (hasta - desde) / muestras
    instantes = [round(desde + (i + 0.5) * paso, 3) for i in range(muestras)]
    det, servidos, por = None, [], []
    for t in instantes:
        cuadro = _cuadro(video, t)
        cara = None
        if cuadro is not None and not todo:
            det = det or _yu(cuadro.shape[0])
            cara = _cara(det, cuadro)
        if cuadro is None or (not todo and cara is None):
            por.append({"t": t, "persona": False, "region": None,
                        **{k: None for k in MEDIDAS}})
            continue
        m = _medidas(cuadro, cara, todo)
        region = m.pop("region")
        servidos.append(m)
        por.append({"t": t, "persona": True, "region": region,
                    **{k: _redondo(m[k]) for k in MEDIDAS}})
    medidas = {k: _mediana(servidos, k) for k in MEDIDAS} if servidos else None
    datos = {"video": str(video), "duracion_s": round(duracion, 4), "muestras": muestras,
             "con_persona": len(servidos),
             "medidas": None if medidas is None else {k: _redondo(v) for k, v in medidas.items()},
             "por_cuadro": por}
    salida.parent.mkdir(parents=True, exist_ok=True)
    salida.write_text(json.dumps(datos, ensure_ascii=False, indent=2, allow_nan=False) + "\n",
                      encoding="utf-8")
    if not servidos:
        print("SIN PERSONA")
        return 0
    print(f"luma {_num(medidas['luma_media'])} · contraste {_num(medidas['contraste'])} · "
          f"saturación {_num(medidas['saturacion'])} · temperatura {_num(medidas['temperatura'])} · "
          f"tinte {_num(medidas['tinte'])} · viñeta {_num(medidas['vineta'])} · "
          f"piel {_num(medidas['piel_luma'])} · {len(servidos)} de {muestras} cuadros")
    print("OK")
    return 0


def _objetivo_de(ruta):
    """Las seis medidas que se buscan: `color.objetivo` si está, si no `medidas`, si no las
    claves de arriba. Una que falte o sea null queda en None."""
    datos = json.loads(Path(ruta).read_text(encoding="utf-8"))
    fuente = datos.get("color") if isinstance(datos.get("color"), dict) else None
    fuente = fuente.get("objetivo") if isinstance(fuente, dict) else None
    fuente = fuente or datos.get("medidas") or datos
    return {k: (float(fuente[k]) if isinstance(fuente, dict) and fuente.get(k) is not None
                else None) for k in DE_MEDIDA}


def _cuadros_igualar(video, todo):
    """Los cuadros que `--medir` elegiría: los que tienen persona, o todos con `--todo`."""
    duracion = _duracion(video)
    instantes = [round((i + 0.5) * duracion / MUESTRAS_IGUALAR, 3)
                 for i in range(MUESTRAS_IGUALAR)]
    det, servidos = None, []
    for t in instantes:
        cuadro = _cuadro(video, t)
        cara = None
        if cuadro is not None and not todo:
            det = det or _yu(cuadro.shape[0])
            cara = _cara(det, cuadro)
        if cuadro is not None and (todo or cara is not None):
            servidos.append((cuadro, cara))
    return servidos


def _filtrar(planos, filtro):
    """Todos los cuadros con el filtro puesto, en una sola llamada de FFmpeg."""
    alto, ancho = planos[0].shape[:2]
    crudo = b"".join(c.tobytes() for c in planos)
    r = subprocess.run(["ffmpeg", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                        "-s", f"{ancho}x{alto}", "-i", "-", "-vf", filtro, "-f", "rawvideo",
                        "-pix_fmt", "rgb24", "-"], input=crudo, capture_output=True)
    tam = alto * ancho * 3
    salida = r.stdout
    if len(salida) < tam * len(planos):
        raise ErrorColor("FFmpeg no devolvió los cuadros del filtro")
    return [np.frombuffer(salida[i * tam:(i + 1) * tam], np.uint8).reshape(alto, ancho, 3)
            for i in range(len(planos))]


def _medir_con(planos, caras, p, todo):
    """Las medidas de los cuadros con el filtro `p` puesto (sin filtro si es el neutro)."""
    if p == NEUTRO:
        filtrados = planos
    else:
        filtrados = _filtrar(planos, _texto_filtro(p))
    cuadros = [_medidas(f, cara, todo) for f, cara in zip(filtrados, caras)]
    return {k: _mediana(cuadros, k) for k in MEDIDAS}


def _corregir(param, valor, medido, objetivo):
    """Un paso hacia el objetivo, sin salir del rango. Brillo, temperatura, tinte y viñeta en
    proporción a su error; contraste y saturación, multiplicando (son un factor). La viñeta va
    al revés: más ángulo, menos viñeta."""
    bajo, alto = LIMITES[param]
    if param in ("C", "S"):
        nuevo = valor * (objetivo / medido) if medido > 1e-3 else valor
    elif param == "V":
        nuevo = valor + PASO * (medido - objetivo)
    else:
        nuevo = valor + PASO * (objetivo - medido)
    return min(alto, max(bajo, nuevo))


def _igualar(video, objetivo_json, filtro_json, fuerza, todo):
    objetivo = _objetivo_de(objetivo_json)
    if objetivo["vineta"] is not None and objetivo["vineta"] >= VINETA_MIN:
        objetivo["vineta"] = None   # sin viñeta que buscar: no cuenta ni en la parada (S-122)
    if all(v is None for v in objetivo.values()):
        raise ErrorColor(f"{objetivo_json} no trae ninguna medida de color")
    servidos = _cuadros_igualar(video, todo)
    if not servidos:
        print("SIN PERSONA")
        return 1
    planos, caras = [c[0] for c in servidos], [c[1] for c in servidos]
    antes = _medir_con(planos, caras, dict(NEUTRO), todo)
    p, vueltas = dict(NEUTRO), 0
    while vueltas < 8:
        vueltas += 1
        medido = _medir_con(planos, caras, p, todo)
        falta = False
        for medida, valor in objetivo.items():
            if valor is None or medido[medida] is None:
                continue
            error = valor - medido[medida]
            if abs(error) > TOLERANCIA[medida]:
                falta = True
            param = DE_MEDIDA[medida]
            p[param] = _corregir(param, p[param], medido[medida], valor)
        if not falta:
            break
    p = {k: round(NEUTRO[k] + fuerza * (p[k] - NEUTRO[k]), 4) for k in NEUTRO}
    filtro = _texto_filtro(p)
    despues = _medir_con(planos, caras, p, todo)
    buscados = {DE_MEDIDA[m] for m, v in objetivo.items() if v is not None}
    en_limite = [k for k in ("B", "C", "S", "T", "G", "V")
                 if k in buscados and (abs(p[k] - LIMITES[k][0]) < 1e-6
                                       or abs(p[k] - LIMITES[k][1]) < 1e-6)]
    datos = {"video": str(video), "objetivo": {k: _redondo(v) for k, v in objetivo.items()},
             "antes": {k: _redondo(antes[k]) for k in DE_MEDIDA},
             "despues": {k: _redondo(despues[k]) for k in DE_MEDIDA},
             "parametros": {k: round(p[k], 4) for k in ("B", "C", "S", "T", "G", "V")},
             "filtro": filtro, "vueltas": vueltas, "en_limite": en_limite, "fuerza": fuerza}
    salida = Path(filtro_json)
    salida.parent.mkdir(parents=True, exist_ok=True)
    salida.write_text(json.dumps(datos, ensure_ascii=False, indent=2, allow_nan=False) + "\n",
                      encoding="utf-8")
    for medida, valor in objetivo.items():
        if valor is not None:
            print(f"{medida} {_num(antes[medida])} → {_num(despues[medida])} "
                  f"(objetivo {_num(valor)})")
    print(filtro)
    print("OK")
    return 0


def _aplicar(video, filtro_json, salida):
    datos = json.loads(Path(filtro_json).read_text(encoding="utf-8"))
    filtro = datos.get("filtro")
    if not filtro:
        raise ErrorColor(f"no hay filtro en {filtro_json}")
    if video.resolve() == salida.resolve():
        print("ERROR: la salida no puede ser el mismo archivo que la entrada", file=sys.stderr)
        return 2
    antes, fps = _duracion(video), _fps(video)
    salida.parent.mkdir(parents=True, exist_ok=True)
    r = subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(video), "-vf", filtro,
                        "-c:v", "libx264", "-crf", "16", "-preset", "medium", "-pix_fmt",
                        "yuv420p", "-c:a", "copy", "-movflags", "+faststart", str(salida)],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode != 0:
        raise ErrorColor(f"FFmpeg falló: {(r.stderr or '').strip()[:200]}")
    despues = _duracion(salida)
    if not _tiene_audio(salida):
        print("ERROR: la salida quedó sin audio", file=sys.stderr)
        return 1
    if abs(despues - antes) > 1 / fps + 1e-3:
        print(f"ERROR: la salida dura {despues:.3f} s y la entrada {antes:.3f} s",
              file=sys.stderr)
        return 1
    print(f"OK {salida} · {despues:.3f} s")
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="El color de la imagen de la persona (S-117) y su filtro (S-118).")
    parser.add_argument("--medir", action="store_true")
    parser.add_argument("--igualar", action="store_true")
    parser.add_argument("--aplicar", action="store_true")
    parser.add_argument("--desde", type=float, default=0.0)
    parser.add_argument("--hasta", type=float)
    parser.add_argument("--muestras", type=int, default=48)
    parser.add_argument("--todo", action="store_true")
    parser.add_argument("--fuerza", type=float, default=1.0)
    parser.add_argument("resto", nargs="*")
    args = parser.parse_args(argv)

    if sum([args.medir, args.igualar, args.aplicar]) != 1:
        print("ERROR: se usa --medir, --igualar o --aplicar, uno solo", file=sys.stderr)
        return 2
    esperados = 2 if args.medir else 3
    if len(args.resto) != esperados:
        print(f"ERROR: se esperan {esperados} rutas después de la opción", file=sys.stderr)
        return 2
    if not 0.0 <= args.fuerza <= 1.0:
        print("ERROR: --fuerza va de 0 a 1", file=sys.stderr)
        return 2

    try:
        if args.medir:
            return _medir(Path(args.resto[0]), Path(args.resto[1]), args.desde, args.hasta,
                          args.muestras, args.todo)
        if args.igualar:
            return _igualar(Path(args.resto[0]), Path(args.resto[1]), Path(args.resto[2]),
                            args.fuerza, args.todo)
        return _aplicar(Path(args.resto[0]), Path(args.resto[1]), Path(args.resto[2]))
    except (ErrorColor, OSError, ValueError, KeyError, TypeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
