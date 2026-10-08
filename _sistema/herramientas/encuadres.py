"""Cada toma del material (cada unidad del habla partida en los cortes de plano), cuántas
personas hay en ella, dónde está cada una cuadro a cuadro y cuánto mueve la boca (S-100).
Es la base para encuadrar el vertical toma por toma. Las caras las ve YuNet sobre cada
cuadro medido y, por cara, el MediaPipe Face Landmarker en modo imagen sobre el recorte de
esa cara agrandado 60 % por lado (encuentra las dos personas de un plano, que el Landmarker
en modo video no veía: S-103), a `--fps` cuadros por segundo y 960 px de ancho, una pasada
por toma (nunca el video entero en memoria). La parte pura (tomas, personas, votos) está en
`encuadres_medida.py`.
Cada toma sale con su propuesta de encuadre (`encuadre_logica.py`), que el agente puede
cambiar a mano en el archivo (el `modo` y la `persona`), y con una hoja para mirarla.
Uso: python encuadres.py <raw> <unidades.json> <salida.json> [--eventos <eventos.json>]
     [--fps 10] [--hoja <png>] [--solo-hoja]"""

import argparse, io, json, subprocess, sys, tempfile  # noqa: E401
from pathlib import Path

import numpy as np

from encuadre_logica import ojos_lienzo, proponer, se_sale, ventanas
from encuadres_medida import seguir, tomas, votos

ANCHO_MEDIDA, FPS = 960, 10
ALTO_MIN = 0.08          # cara más baja que esta fracción del alto del raw: se descarta
ANCHO_HOJA, CELDAS, ALTO_TEXTO = 480, 6, 26   # hoja: celda de 480 px, 6 por fila, con renglón
COLORES = [(220, 0, 0), (0, 110, 230), (0, 160, 0)]   # un color por ventana
MODELO = Path(__file__).resolve().parent / "modelos" / "face_landmarker.task"
MODELO_YUNET = Path(__file__).resolve().parent / "modelos" / "face_detection_yunet_2026may.onnx"
UMBRAL_YUNET, AGRANDA = 0.6, 0.6   # puntaje mínimo de YuNet; recorte agrandado por lado


class ErrorEncuadres(Exception):
    """Falla esperada: una línea por stderr y código 2."""


def visible(video):
    """(ancho, alto) del material tal como se ve, con la rotación de metadata aplicada."""
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_streams",
                        "-of", "json", str(video)], capture_output=True, text=True, errors="replace",
                       encoding="utf-8")
    try:
        pista = json.loads(r.stdout)["streams"][0]
        ancho, alto = int(pista["width"]), int(pista["height"])
    except (ValueError, KeyError, IndexError, TypeError):
        raise ErrorEncuadres(f"no se pudo leer el material {video}: {r.stderr.strip()[:200]}")
    giro = next((int(round(float(s["rotation"]))) % 360
                 for s in pista.get("side_data_list") or [] if "rotation" in s), 0)
    return (alto, ancho) if giro in (90, 270) else (ancho, alto)


_lm, _det = None, None


def _landmarker():
    """El Face Landmarker en modo imagen, uno solo por corrida: se le pide una cara por vez,
    sobre el recorte de esa cara."""
    global _lm
    if _lm is None:
        if not MODELO.is_file():
            raise ErrorEncuadres(f"falta el modelo de caras: {MODELO}")
        from mediapipe.tasks import python as mp_python
        from mediapipe.tasks.python import vision
        _lm = vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(
            base_options=mp_python.BaseOptions(model_asset_path=str(MODELO)),
            running_mode=vision.RunningMode.IMAGE, num_faces=1, output_face_blendshapes=True))
    return _lm


def _yunet(ancho, alto):
    """El detector de caras YuNet, uno solo por corrida."""
    global _det
    if _det is None:
        import cv2
        if not MODELO_YUNET.is_file():
            raise ErrorEncuadres(f"falta el modelo de caras: {MODELO_YUNET}")
        _det = cv2.FaceDetectorYN.create(str(MODELO_YUNET), "", (ancho, alto), UMBRAL_YUNET)
    return _det


def _recorte(imagen, fila):
    """El recorte de la caja de YuNet agrandada `AGRANDA` del ancho y del alto por cada lado,
    dentro del cuadro medido: `(x0, y0, x1, y1)` y el recorte."""
    alto, ancho = imagen.shape[:2]
    x, y, w, h = (float(fila[i]) for i in range(4))
    x0, y0 = max(0, int(x - AGRANDA * w)), max(0, int(y - AGRANDA * h))
    x1 = min(ancho, int(round(x + w * (1 + AGRANDA))))
    y1 = min(alto, int(round(y + h * (1 + AGRANDA))))
    return x0, y0, x1, y1, np.ascontiguousarray(imagen[y0:y1, x0:x1])


def _boca(resultado, y0, alto, escala_y):
    """Lo que el Landmarker da sobre el recorte: los ojos (puntos 33 y 263) y la mezcla
    `jawOpen`, en px del raw. Sin puntos: `(None, None)`, o sea ese cuadro sin dato."""
    if not resultado.face_landmarks:
        return None, None
    puntos = resultado.face_landmarks[0]
    ojos = (y0 + (puntos[33].y + puntos[263].y) * alto / 2) * escala_y
    mezclas = (resultado.face_blendshapes or [[]])[0]
    return ojos, float(next((m.score for m in mezclas if m.category_name == "jawOpen"), 0.0))


def _cara(fila, escala_x, escala_y, ojos, boca):
    """Una cara medida en px del raw: la caja y los ojos de YuNet; si el Landmarker le dio
    puntos en el recorte, la `boca` y los ojos de esos puntos, y si no, `boca` null."""
    x, y, w, h = (float(fila[i]) for i in range(4))
    x0, y0, x1, y1 = x * escala_x, y * escala_y, (x + w) * escala_x, (y + h) * escala_y
    if ojos is None:      # sin puntos: los dos ojos de YuNet (columnas 5 y 7 de su fila)
        ojos = (float(fila[5]) + float(fila[7])) / 2 * escala_y
    return {"x": round((x0 + x1) / 2), "x0": round(x0), "x1": round(x1), "y0": round(y0),
            "y1": round(y1), "alto": round(y1 - y0), "ojos_y": round(ojos), "boca": boca}


def detectar(raw, toma, fps=FPS):
    """Los cuadros medidos de una toma: por cara, su caja, centro x, alto, ojos y boca."""
    import mediapipe as mp
    ancho, alto = visible(raw)
    alto_m = max(2, int(round(alto * ANCHO_MEDIDA / ancho)) // 2 * 2)
    escala_x, escala_y = ancho / ANCHO_MEDIDA, alto / alto_m
    desde, hasta = float(toma["desde"]), float(toma["hasta"])
    cmd = ["ffmpeg", "-v", "error", "-ss", f"{desde:.3f}", "-to", f"{hasta:.3f}", "-i", str(raw),
           "-vf", f"fps={fps},scale={ANCHO_MEDIDA}:{alto_m}", "-f", "rawvideo", "-pix_fmt",
           "rgb24", "-"]
    tam, lm, medidos = ANCHO_MEDIDA * alto_m * 3, _landmarker(), []
    detector = _yunet(ANCHO_MEDIDA, alto_m)
    detector.setInputSize((ANCHO_MEDIDA, alto_m))
    with tempfile.TemporaryFile() as errores:
        proceso = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=errores)
        try:
            i = 0
            while True:
                crudo = proceso.stdout.read(tam)
                if len(crudo) < tam:
                    break
                imagen = np.frombuffer(crudo, dtype=np.uint8).reshape(alto_m, ANCHO_MEDIDA, 3)
                t = desde + i / fps
                _, filas = detector.detect(np.ascontiguousarray(imagen[:, :, ::-1]))  # YuNet, en BGR
                caras = []
                for fila in ([] if filas is None else sorted(filas, key=lambda f: float(f[0]))):
                    _, y0, _, y1, recorte = _recorte(imagen, fila)
                    ojos, boca = _boca(lm.detect(
                        mp.Image(image_format=mp.ImageFormat.SRGB, data=recorte)),
                        y0, y1 - y0, escala_y)
                    caras.append(_cara(fila, escala_x, escala_y, ojos, boca))
                medidos.append({"t": round(t, 3), "caras": [c for c in caras if c["alto"] >= ALTO_MIN * alto]})
                i += 1
        finally:
            proceso.stdout.close()
        errores.seek(0)
        aviso = errores.read().decode("utf-8", "replace").strip()
        proceso.wait()
    if proceso.returncode != 0 and not medidos:
        raise ErrorEncuadres(f"FFmpeg no pudo leer la toma {desde}-{hasta} s: {aviso[:200]}")
    return medidos


def _json(ruta, clave):
    try:
        datos = json.loads(Path(ruta).read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise ErrorEncuadres(f"no se pudo leer el archivo {clave}: {exc}")
    if not isinstance(datos, dict) or not isinstance(datos.get(clave), list):
        raise ErrorEncuadres(f"el JSON no tiene '{clave}': {ruta}")
    return datos[clave]


def _lectura(ruta):
    """Una medición anterior tal cual, para releerla o para no pisar un cambio a mano."""
    try:
        with open(ruta, encoding="utf-8") as archivo:
            datos = json.load(archivo)
        if not isinstance(datos, dict) or not isinstance(datos.get("tomas"), list):
            raise ValueError("no tiene 'tomas'")
        int(datos["ancho"]), int(datos["alto"])
        return datos
    except (OSError, ValueError, KeyError, TypeError) as exc:
        raise ErrorEncuadres(f"no se pudo leer la medición anterior: {exc}")


def _clave(toma):
    """Con qué se reconoce una toma entre dos corridas: su número y su tramo."""
    return (toma["n"], round(float(toma["desde"]), 3), round(float(toma["hasta"]), 3))


def _antes(ruta):
    """Las tomas de una medición anterior, por clave (vacío si no hay archivo legible)."""
    try:
        return {_clave(t): t for t in _lectura(ruta)["tomas"]}
    except (ErrorEncuadres, KeyError, ValueError, TypeError):
        return {}


def _encuadre(toma, ancho, alto, previa=None):
    """La propuesta de encuadre de una toma medida y lo que se guarda con ella. Si la medición
    anterior de la misma toma traía un `modo` o una `persona` distintos de su propuesta (los
    cambió alguien a mano), se conservan."""
    propuesta = proponer(toma)
    modo, persona = propuesta["modo"], propuesta["persona"]
    suya = (previa or {}).get("propuesta") or {}
    if suya and (previa["modo"] != suya["modo"] or previa["persona"] != suya["persona"]):
        modo, persona = previa["modo"], previa["persona"]
    return {"propuesta": propuesta, "modo": modo, "persona": persona,
            "ojos_lienzo": ojos_lienzo(toma, modo, persona, ancho, alto),
            "se_sale": se_sale(toma, modo, persona, ancho, alto)}


def _cuadro(raw, instante):
    """El cuadro de un instante del material, a 480 px de ancho, como imagen."""
    from PIL import Image
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{max(instante, 0):.3f}", "-i",
                        str(raw), "-frames:v", "1", "-vf", f"scale={ANCHO_HOJA}:-1", "-f",
                        "image2", "-c:v", "png", "-"], capture_output=True)
    if not r.stdout:
        raise ErrorEncuadres(f"FFmpeg no pudo sacar el cuadro de {instante:.2f} s: "
                             + r.stderr.decode("utf-8", "replace").strip()[:200])
    return Image.open(io.BytesIO(r.stdout)).convert("RGB")


def _celda(raw, toma, ancho, alto):
    """El cuadro del medio de una toma con sus ventanas dibujadas y su renglón debajo."""
    from PIL import Image, ImageDraw, ImageFont
    instante = (float(toma["desde"]) + float(toma["hasta"])) / 2
    cuadro, escala = _cuadro(raw, instante), ANCHO_HOJA / ancho
    dibujo = ImageDraw.Draw(cuadro)
    for i, v in enumerate(ventanas(toma, toma["modo"], toma["persona"], ancho, alto, t=instante)):
        dibujo.rectangle([v["x"] * escala, v["y"] * escala, (v["x"] + v["w"]) * escala,
                          (v["y"] + v["h"]) * escala], outline=COLORES[i % len(COLORES)], width=3)
    celda = Image.new("RGB", (ANCHO_HOJA, cuadro.height + ALTO_TEXTO), "white")
    celda.paste(cuadro, (0, 0))
    persona = f" {toma['persona']}" if toma.get("persona") else ""
    ImageDraw.Draw(celda).text((6, cuadro.height + 6),
                               f"{toma['n']} · {toma['modo']}{persona} · "
                               + (toma.get("propuesta") or {}).get("motivo", ""),
                               fill=(200, 0, 0) if toma.get("se_sale") else (0, 0, 0),
                               font=ImageFont.load_default(size=14))
    return celda


def hoja(raw, tomas_medidas, ancho, alto, destino):
    """La hoja para mirar: una celda por toma, en filas de 6, con el cuadro del medio, cada
    ventana dibujada y, debajo, el número, el modo y el motivo (en rojo si la cara se sale)."""
    from PIL import Image
    celdas = [_celda(raw, t, ancho, alto) for t in tomas_medidas]
    if not celdas:
        raise ErrorEncuadres("no hay tomas para la hoja")
    alto_celda = max(c.height for c in celdas)          # la celda ya trae su renglón
    filas = -(-len(celdas) // CELDAS)                   # redondeo hacia arriba
    salida = Image.new("RGB", (ANCHO_HOJA * CELDAS, alto_celda * filas), "white")
    for i, celda in enumerate(celdas):
        salida.paste(celda, ((i % CELDAS) * ANCHO_HOJA, (i // CELDAS) * alto_celda))
    destino.parent.mkdir(parents=True, exist_ok=True)
    salida.save(destino)


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Tomas, personas, quién habla y la propuesta de encuadre (S-100, S-101).")
    for nombre in ("raw", "unidades", "salida"):
        parser.add_argument(nombre)
    parser.add_argument("--eventos")
    parser.add_argument("--fps", type=float, default=FPS)
    parser.add_argument("--hoja", help="PNG con una celda por toma para mirar los encuadres")
    parser.add_argument("--solo-hoja", action="store_true",
                        help="no mide: relee la salida, recalcula ojos_lienzo y se_sale, "
                             "y rehace la hoja")
    args = parser.parse_args(argv)

    try:
        salida = Path(args.salida)
        if args.solo_hoja:
            if not args.hoja:
                raise ErrorEncuadres("--solo-hoja necesita --hoja <png>")
            datos = _lectura(salida)
            ancho, alto, salidas = int(datos["ancho"]), int(datos["alto"]), datos["tomas"]
            for toma in salidas:      # el modo y la persona que tenga el archivo mandan
                toma["ojos_lienzo"] = ojos_lienzo(toma, toma["modo"], toma["persona"],
                                                  ancho, alto)
                toma["se_sale"] = se_sale(toma, toma["modo"], toma["persona"], ancho, alto)
            salida.write_text(json.dumps(datos, indent=2, ensure_ascii=False) + "\n",
                              encoding="utf-8")
            crudo = datos["raw"]
        else:
            raw = Path(args.raw)
            if not raw.is_file():
                raise ErrorEncuadres(f"no existe el material: {raw}")
            unidades = _json(args.unidades, "unidades")
            cortes = sorted({float(e["pico_s"]) for e in _json(args.eventos, "eventos")
                             if e.get("clase") == "corte" and "pico_s" in e}) if args.eventos else []
            ancho, alto = visible(raw)
            previas = _antes(salida)
            salidas = []
            for toma in tomas(unidades, cortes):
                medidos = detectar(raw, toma, args.fps)
                personas = seguir(medidos, ancho)
                medida = {**toma, "cuadros": len(medidos), "votos": votos(medidos, personas),
                          "personas": [{k: v for k, v in p.items() if k != "_filas"}
                                       for p in personas]}
                medida.update(_encuadre(medida, ancho, alto, previas.get(_clave(toma))))
                salidas.append(medida)
            salida.parent.mkdir(parents=True, exist_ok=True)
            salida.write_text(json.dumps({"raw": str(raw), "ancho": ancho, "alto": alto,
                                          "fps": args.fps, "tomas": salidas},
                                         indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
            crudo = str(raw)
        if args.hoja:
            hoja(Path(crudo), salidas, ancho, alto, Path(args.hoja))
    except ErrorEncuadres as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2

    cuenta = [sum(min(len(t["personas"]), 3) == n for t in salidas) for n in range(4)]
    print(f"OK {salida}: {len(salidas)} tomas, {len({t['plano'] for t in salidas})} planos; "
          "personas por toma: " + ", ".join(f"{n} → {c}" for n, c in enumerate(cuenta)))
    modos = {m: sum(t["modo"] == m for t in salidas) for m in ("una", "habla", "apilado",
                                                               "completo")}
    print("encuadres: " + ", ".join(f"{m} {modos[m]}" for m in modos)
          + f"; se sale en {sum(bool(t['se_sale']) for t in salidas)} tomas")
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    sys.exit(main())
