"""Movimiento de un video (S-073, S-074): mide cuadro a cuadro y deja los números y las
imágenes para mirarlo (tiras de 12 cuadros seguidos en los momentos más rápidos y una
hoja de cuadros). Con `--paquetes` (lo que se sabe de los gráficos del video: cada uno
con su ventana y sus golpes) contesta, por golpe, si cambió algo, cuándo se lee y cómo
entra; y por gráfico, cuánto queda quieto, cómo sale y cuál es su lugar. Uso:
python movimiento.py <video> <carpeta> [--rapidos 2] [--hoja-max 120]
                     [--paquetes paquetes.json] [--telefono candidato.mp4]
                     [--franjas franjas.json]
"""

import argparse
import json
import math
import statistics
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

LADO, UMBRAL_MIN, VECES = 180, 0.02, 2.5      # lado corto de medición; piso del umbral
VENTANA, JUNTOS, SEPARACION_S = 12, 3, 0.5    # cuadros por ventana; unión; separación
ANCHO_TIRA, ANCHO_HOJA = {True: 320, False: 480}, {True: 180, False: 320}
FILA_HOJA, HUECO, ALTO_ETIQUETA, GRIS = {True: 10, False: 6}, 4, 18, (128, 128, 128)
GOLPE_ANTES_S, GOLPE_DESPUES_S, COLCHON_S = 0.1, 1.0, 0.35  # ventana de cada golpe
SALIDA_ANTES_S, TELEFONO_ANCHO, TELEFONO_FILA = 0.6, 360, 6
TARDE_MS, QUIETO_S, FUNDIDO_S = 150, 2.0, 0.15              # umbrales de los hallazgos
A_MEDIO, ALFA_MIN, P_MIN = 0.6, 40, 12                      # píxel "a medio camino"
AREA_MIN = 0.003                                            # 0,3 % del cuadro: se lee
AREA_QUIETO = 0.001                                         # 0,1 %: el cuadro cambió
VACIO_S = 1.0                                               # el lugar vacío cuenta desde acá
CELDAS, CELDA_MIN, CELDAS_VACIO = 3, 0.02, 6                # 3x3; celda usada; vacío
FONDO_DIF, ALFA_CONTENIDO = 24, 128                         # contenido; alfa que no lo es
TRAMO_S = 0.5                                               # margen del tramo del lugar
REGLAS = 2                                                  # versión de las reglas de la crítica


class ErrorMovimiento(Exception):
    """Falla esperada: mensaje por stderr, código 2, sin metricas.json."""


def _brillo(cuadro):
    """p = luminancia · alfa / 255."""
    f = cuadro[..., :3].astype(np.float32)
    return (0.299 * f[..., 0] + 0.587 * f[..., 1] + 0.114 * f[..., 2]) * cuadro[..., 3] / 255.0


def energia(anterior, actual):
    """Media de |p_k − p_(k−1)| más media de |a_k − a_(k−1)|, con p = luminancia · a/255."""
    alfa = np.abs(actual[..., 3].astype(np.float32) - anterior[..., 3].astype(np.float32))
    return float(np.abs(_brillo(actual) - _brillo(anterior)).mean() + alfa.mean())


def eventos(E, fps, umbral):
    """Tramos con E ≥ umbral; los separados por menos de 3 cuadros son uno solo, que va
    del primer cuadro del primero al último del segundo."""
    tramos, inicio = [], None
    for k, e in enumerate(E):
        if e >= umbral and inicio is None:
            inicio = k
        elif e < umbral and inicio is not None:
            tramos.append([inicio, k - 1])
            inicio = None
    if inicio is not None:
        tramos.append([inicio, len(E) - 1])
    unidos = []
    for a, b in tramos:
        if unidos and a - unidos[-1][1] - 1 < JUNTOS:
            unidos[-1][1] = b
        else:
            unidos.append([a, b])
    return [{"t": round(a / fps, 3), "dura_ms": round((b - a + 1) * 1000.0 / fps, 3),
             "energia": round(float(max(E[a:b + 1])), 6)} for a, b in unidos]


def quieto_mas_largo(cambios, ini, fin, fps):
    """El tramo más largo sin ningún cuadro con cambio entre `ini` y `fin`: los dos
    extremos son bordes y solo cuentan los cambios estrictamente entre ellos. El tramo
    arranca en el cuadro siguiente al último cambio y llega hasta el cambio siguiente,
    así que `desde_s` se cuenta desde `ini`. Con `fin` ≤ `ini`: 0 y 0.

    Límite que se acepta: un cambio de color parejo y muy lento, de menos de 12 niveles
    en total, no cuenta como cambio (un píxel cuenta como cambiado si su p cambió más de
    P_MIN de luminancia).
    """
    if fin <= ini:
        return {"segundos": 0.0, "desde_s": 0.0}
    puntos = [ini - 1] + [k for k in cambios if ini <= k <= fin] + [fin + 1]
    mejor = (0.0, 0.0)
    for a, b in zip(puntos, puntos[1:]):
        ini_t, fin_t = a + 1, b - 1
        if fin_t >= ini_t and (fin_t + 1 - ini_t) / fps > mejor[0]:
            mejor = ((fin_t + 1 - ini_t) / fps, (ini_t - ini) / fps)
    return {"segundos": round(mejor[0], 3), "desde_s": round(mejor[1], 3)}


def _hueco(evs, duracion):
    """La mayor espera entre un evento y el siguiente, contando el 0 y el final."""
    puntos = [0.0] + [e["t"] for e in evs] + [duracion]
    segundos, desde = max((b - a, a) for a, b in zip(puntos, puntos[1:]))
    return {"segundos": round(segundos, 3), "desde_s": round(desde, 3)}


def _rapidos(E, fps, umbral, cuantos):
    """Los `cuantos` momentos de más movimiento: máximos de la suma de E en ventanas de
    12 cuadros, a 0,5 s o más uno del otro. Cada cuadro cuenta como mucho 3 veces la
    mediana de los E activos (los que llegan al umbral): así un corte seco de un cuadro
    —el fondo de un gráfico que entra o sale— pesa como 3 cuadros de movimiento medio y
    un movimiento de 10 cuadros le gana. Vacío si no hay ningún cuadro activo."""
    activos = [e for e in E if e >= umbral]
    if not activos:
        return []
    tope = 3 * statistics.median(activos)
    sumas = sorted(((sum(min(e, tope) for e in E[i:i + VENTANA]), i)
                    for i in range(len(E))), key=lambda t: -t[0])
    elegidos = []
    for suma, i in sumas:
        if suma <= 0:
            break
        if all(abs(i - j) / fps >= SEPARACION_S for _, j in elegidos):
            elegidos.append((suma, i))
            if len(elegidos) == cuantos: break
    return sorted(round(i / fps, 3) for _, i in elegidos)


def _correr(args, texto=True):
    """Corre un proceso y devuelve el resultado; OSError se vuelve ErrorMovimiento.
    `texto=False` cuando la salida son cuadros (bytes) y no hay que decodificarla."""
    opciones = {"text": True, "encoding": "utf-8", "errors": "replace"} if texto else {}
    try:
        return subprocess.run(args, capture_output=True, **opciones)
    except OSError as exc:
        raise ErrorMovimiento(f"no se pudo ejecutar {args[0]}: {exc}") from exc


def _ficha(video):
    """códec, ancho, alto, fps (avg_frame_rate a 3 decimales) y duración."""
    if not video.is_file():
        raise ErrorMovimiento(f"no existe {video}")
    r = _correr(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                 "stream=codec_name,width,height,avg_frame_rate:format=duration",
                 "-of", "json", str(video)])
    try:
        datos = json.loads(r.stdout)
        pista = datos["streams"][0]
        num, _, den = (pista.get("avg_frame_rate") or "").partition("/")
        fps = round(float(num) / float(den), 3)
        ancho, alto = int(pista["width"]), int(pista["height"])
        duracion = float(datos["format"]["duration"])
        if fps <= 0 or ancho <= 0 or alto <= 0:
            raise ValueError
    except (ValueError, KeyError, IndexError, ZeroDivisionError, TypeError):
        raise ErrorMovimiento(f"no se pudo leer {video}") from None
    return pista.get("codec_name"), ancho, alto, fps, duracion


def _base(video, codec):
    """La cabecera de FFmpeg; VP9 se lee con libvpx-vp9, antes de `-i` (después sería una
    opción de salida)."""
    vp9 = ["-c:v", "libvpx-vp9"] if codec == "vp9" else []
    return ["ffmpeg", "-v", "error"] + vp9 + ["-i", str(video)]


def _por_ancho(ancho, alto, w):
    """El ancho pedido, el alto proporcional."""
    return w, max(2, round(alto * w / ancho))


def _medida(ancho, alto, lado):
    """El lado corto en `lado` px, el otro proporcional y par."""
    otro = max(2, round(max(ancho, alto) * lado / min(ancho, alto))) // 2 * 2
    return (lado, otro) if ancho <= alto else (otro, lado)


def _medir(video, codec, fps, w, h, quiero=None, lugares=()):
    """Un cuadro por vez por la tubería: E (E[0] = 0), cuadros, si hay alfa, el error,
    los cuadros pedidos en `quiero` (las ventanas que hay que mirar, a tamaño de
    medición: nunca el video entero), los cuadros con cambio del método del ancla y, por
    cada lugar de `lugares`, el tramo más largo con el lugar vacío.

    El ancla es el primer cuadro y pasa a serlo cada cuadro k cuya área cambiada contra
    el ancla llega a AREA_QUIETO: un movimiento lento y continuo, que de un cuadro al
    siguiente casi no se nota, junta cambio hasta cruzar ese 0,1 % y cuenta. Solo se
    tiene un cuadro de ancla en memoria."""
    args = _base(video, codec) + [
        "-vf", f"fps={fps},scale={w}:{h}:flags=area", "-f", "rawvideo",
        "-pix_fmt", "rgba", "-"]
    proceso = subprocess.Popen(args, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    E, anterior, cuadros, alfa, n, guardados = [0.0], None, 0, False, w * h * 4, {}
    ancla, cambios, vacios = None, [], {}
    try:
        while True:
            b = proceso.stdout.read(n)
            if len(b) < n:
                break
            cuadro = np.frombuffer(b, np.uint8).reshape(h, w, 4)
            alfa = alfa or bool(cuadro[..., 3].min() < 255)
            if anterior is not None:
                E.append(energia(anterior, cuadro))
            if ancla is None:
                ancla = cuadro
            elif area_cambiada(ancla, cuadro) >= AREA_QUIETO:
                cambios.append(cuadros)
                ancla = cuadro
            for clave, caja, ini, fin in lugares:
                if not ini <= cuadros <= fin:
                    continue
                v = vacios.setdefault(clave, {"mejor": 0, "desde": None, "racha": 0})
                if vacio_en(cuadro, caja):
                    if not v["racha"]:
                        v["racha_ini"] = cuadros
                    v["racha"] += 1
                    if v["racha"] > v["mejor"]:
                        v["mejor"], v["desde"] = v["racha"], v["racha_ini"]
                else:
                    v["racha"] = 0
            if quiero and cuadros in quiero:
                guardados[cuadros] = cuadro
            anterior, cuadros = cuadro, cuadros + 1
    finally:
        proceso.stdout.close()
        error = proceso.stderr.read().decode("utf-8", "replace")
        proceso.stderr.close()
        proceso.wait()
    return E, cuadros, alfa, error, guardados, cambios, vacios


def _pedir(video, codec, fps, expr, ancho, alto):
    """Segunda pasada: FFmpeg trae solo los cuadros que marca `expr`, a tamaño miniatura.
    La expresión nunca lleva un término por cuadro (con 120 términos `eq` FFmpeg no
    inicializa el filtro y devolvía nada en silencio): van tramos `between` o un `mod`.
    Si FFmpeg falla, se levanta ErrorMovimiento en vez de seguir con la salida vacía."""
    args = _base(video, codec) + [
        "-vf", f"fps={fps},scale={ancho}:{alto}:flags=area,select={expr}",
        "-fps_mode", "passthrough", "-f", "rawvideo", "-pix_fmt", "rgba", "-"]
    r = _correr(args, texto=False)
    if r.returncode:
        fallas = r.stderr.decode("utf-8", "replace").strip().splitlines()
        raise ErrorMovimiento(f"no se pudieron traer los cuadros de {video.name}: "
                              f"{fallas[-1] if fallas else r.returncode}")
    n = ancho * alto * 4
    return [np.frombuffer(r.stdout[i:i + n], np.uint8).reshape(alto, ancho, 4)
            for i in range(0, len(r.stdout) - n + 1, n)]


def _miniatura(cuadro):
    """El cuadro compuesto sobre gris (así una capa transparente se ve)."""
    imagen = Image.new("RGBA", (cuadro.shape[1], cuadro.shape[0]), GRIS + (255,))
    imagen.alpha_composite(Image.fromarray(cuadro, "RGBA"))
    return imagen.convert("RGB")


def _armar(cuadros, etiquetas, por_fila, carpeta, nombre):
    """Pega las miniaturas con su rótulo debajo; la primera arranca en (0, 0)."""
    ancho, alto = cuadros[0].width, cuadros[0].height
    columnas = min(por_fila, len(cuadros))
    filas = -(-len(cuadros) // por_fila)
    hoja = Image.new("RGB", (columnas * ancho + (columnas - 1) * HUECO,
                             filas * (alto + ALTO_ETIQUETA) + (filas - 1) * HUECO),
                     (255, 255, 255))
    lapiz = ImageDraw.Draw(hoja)
    for i, (cuadro, texto) in enumerate(zip(cuadros, etiquetas)):
        x = (i % por_fila) * (ancho + HUECO)
        y = (i // por_fila) * (alto + ALTO_ETIQUETA + HUECO)
        hoja.paste(cuadro, (x, y))
        lapiz.text((x + 2, y + alto + 2), texto, fill=(0, 0, 0))
    hoja.save(carpeta / nombre, quality=90)
    return nombre


def clasificar(cuadros, fps):
    """Cómo entra (o sale) una ventana: los cuadros RGBA, del "antes" al "después", dan
    `corte` (2 cuadros o menos con cambio), `movimiento` o `fundido` (0,15 s o más de
    cuadros seguidos con el 60 % de los píxeles que cambiaron a medio camino)."""
    if len(cuadros) < 2:
        return "corte"
    pasos = [energia(cuadros[k], cuadros[k + 1]) for k in range(len(cuadros) - 1)]
    maximo = max(pasos)
    if maximo <= 0:
        return "corte"
    activos = [k for k, e in enumerate(pasos) if e >= 0.1 * maximo]
    if len(activos) <= 2:
        return "corte"
    antes, despues = cuadros[activos[0]], cuadros[activos[-1] + 1]
    base_a, base_p = antes[..., 3].astype(np.float32), _brillo(antes)
    d_alfa = despues[..., 3].astype(np.float32) - base_a
    d_p = _brillo(despues) - base_p
    con_alfa = np.abs(d_alfa) > ALFA_MIN
    cambiados = con_alfa | (~con_alfa & (np.abs(d_p) > P_MIN))
    if not cambiados.any():
        return "movimiento"
    seguidos = mejor = 0
    for cuadro in cuadros[activos[0] + 1:activos[-1] + 2]:
        qa = ((cuadro[..., 3].astype(np.float32) - base_a)
              / np.where(np.abs(d_alfa) > 0, d_alfa, 1))
        qp = (_brillo(cuadro) - base_p) / np.where(np.abs(d_p) > 0, d_p, 1)
        q = np.clip(np.where(con_alfa, qa, qp), 0, 1)
        medio = cambiados & (q > 0.15) & (q < 0.85)
        seguidos = seguidos + 1 if medio.sum() >= A_MEDIO * cambiados.sum() else 0
        mejor = max(mejor, seguidos)
    return "fundido" if mejor >= math.ceil(FUNDIDO_S * fps) else "movimiento"


def area_cambiada(base, cuadro):
    """La fracción de píxeles que cambiaron contra `base` (0 a 1), con la misma regla de
    píxel cambiado que `clasificar`: su alfa cambió más de ALFA_MIN, o si no su p más de
    P_MIN."""
    d_alfa = cuadro[..., 3].astype(np.float32) - base[..., 3].astype(np.float32)
    con_alfa = np.abs(d_alfa) > ALFA_MIN
    d_p = _brillo(cuadro) - _brillo(base)
    return float((con_alfa | (~con_alfa & (np.abs(d_p) > P_MIN))).mean())


def _lee_ms(T, fin, fps, guardados):
    """Cuándo se ve lo primero del golpe: el primer cuadro, después de T, cuya área
    cambiada contra el cuadro de antes de T (`r`, el último que no pasa de T) llega a 0,3 %
    del cuadro, o a la mitad de lo que llega a cambiar si es menos. None si no hay cuadro
    de referencia guardado o si ningún píxel cambió: ahí el que llama usa el pico."""
    r = math.floor(T * fps + 1e-6)
    base = next((guardados[k] for k in range(r, -1, -1) if k in guardados), None)
    if base is None:
        return None
    areas = [(k, area_cambiada(base, guardados[k]))
             for k in range(r + 1, fin + 1) if k in guardados]
    final = max((a for _, a in areas), default=0.0)
    if final <= 0:
        return None
    tope = min(AREA_MIN, final / 2)
    return round((next(k for k, a in areas if a >= tope) - T * fps) * 1000 / fps)


def _paquetes(ruta):
    """Los gráficos y la zona segura de `paquetes.json`; lo demás se ignora."""
    if not ruta.is_file():
        raise ErrorMovimiento(f"no existe {ruta}")
    try:
        datos = json.loads(ruta.read_text(encoding="utf-8"))
        graficos = datos["graficos"]
        if not isinstance(graficos, list):
            raise ValueError
    except (ValueError, KeyError, TypeError):
        raise ErrorMovimiento(f"no se pudo leer {ruta}: le falta `graficos`") from None
    return graficos, datos.get("zona_segura")


def _franjas(ruta):
    """Los bloques medidos de `franjas.json` por id de gráfico. Si el archivo no existe,
    no es JSON o no trae la lista `graficos`: el error de siempre."""
    try:
        datos = json.loads(ruta.read_text(encoding="utf-8"))
        graficos = datos["graficos"]
        if not isinstance(graficos, list):
            raise ValueError
    except (OSError, ValueError, KeyError, TypeError):
        raise ErrorMovimiento(f"no se pudo leer {ruta}: le falta `graficos`") from None
    return {str(g.get("id")): g for g in graficos if isinstance(g, dict)}


def _bloques(entrada):
    """Los bloques de un gráfico para `metricas.json`: `ancho` y `alto` de la caja,
    `vacio` (la parte más vacía de sus dos ejes, 2 decimales) y `franja`. Un bloque sin
    alto o sin ancho se salta. None si el gráfico no está en el archivo o trae `error`."""
    if not isinstance(entrada, dict) or entrada.get("error"):
        return None
    salida = []
    for b in entrada.get("bloques") or []:
        caja = b.get("caja") or {}
        ancho = (caja.get("x1") or 0) - (caja.get("x0") or 0)
        alto = (caja.get("y1") or 0) - (caja.get("y0") or 0)
        if not ancho or not alto:
            continue
        vacio = max((b.get("vacio_alto_px") or 0) / alto,
                    (b.get("vacio_ancho_px") or 0) / ancho)
        salida.append({"nombre": b.get("nombre"), "ancho": ancho, "alto": alto,
                       "vacio": round(vacio, 2), "franja": b.get("franja")})
    return salida


def _texto(valor, por_defecto):
    """El texto tal como viene de `paquetes.json`, o el valor por defecto si falta."""
    return valor if isinstance(valor, str) else por_defecto


def _caja(datos, ancho, alto):
    """Los cuatro bordes de una caja, o None si no los trae."""
    if isinstance(datos, dict) and all(isinstance(datos.get(k), (int, float))
                                       and not isinstance(datos.get(k), bool)
                                       for k in ("x0", "y0", "x1", "y1")):
        return datos
    return None


def _caja_px(caja):
    """La caja de `_lugar` con los nombres de las cajas de `paquetes.json`, o None."""
    return None if caja is None else {"x0": caja[0], "y0": caja[1], "x1": caja[2],
                                      "y1": caja[3]}


def _lugar(g, zona_segura, ancho, alto, w, h):
    """El lugar del gráfico a tamaño de medición: su `panel` recortado al cuadro; si no
    tiene y su zona es `pantalla`, la `zona_segura` de arriba (o el cuadro entero); si no
    (una banda sin panel: va sobre la persona), no se mide."""
    caja = _caja(g.get("panel"), ancho, alto)
    if caja is None:
        if g.get("zona") != "pantalla":
            return None
        caja = _caja(zona_segura, ancho, alto) or {"x0": 0, "y0": 0, "x1": ancho, "y1": alto}
    sx, sy = w / ancho, h / alto
    x0 = max(0, min(w, round(caja["x0"] * sx)))
    x1 = max(0, min(w, round(caja["x1"] * sx)))
    y0 = max(0, min(h, round(caja["y0"] * sy)))
    y1 = max(0, min(h, round(caja["y1"] * sy)))
    return (x0, y0, x1, y1) if x1 > x0 and y1 > y0 else None


def _tramo_vacio(g, fps):
    """Los cuadros del tramo del lugar: del primer golpe + 0,5 s a `hasta_s` − 0,5 s.
    None si no hay golpes o el tramo queda vacío."""
    if not g["golpes"]:
        return None
    ini = round((g["desde_s"] + g["golpes"][0]["t"] + TRAMO_S) * fps)
    fin = round((g["hasta_s"] - TRAMO_S) * fps)
    return (ini, fin) if fin >= ini else None


def vacio_en(cuadro, caja):
    """Si el lugar de ese cuadro está vacío: el fondo es el color más frecuente (los tres
    canales de a 16 niveles; su color, el promedio de ese grupo), un píxel es contenido si
    algún canal se aparta del fondo más de 24 y su alfa llega a 128, y el lugar (3 × 3
    celdas iguales) está vacío si quedan 6 celdas usadas o menos, con el 2 % o más de sus
    píxeles de contenido."""
    x0, y0, x1, y1 = caja
    trozo = cuadro[y0:y1, x0:x1]
    alto, ancho = trozo.shape[:2]
    if alto < CELDAS or ancho < CELDAS:
        return False
    rgb = trozo[..., :3].astype(np.uint16)
    claves = (rgb[..., 0] // 16) * 256 + (rgb[..., 1] // 16) * 16 + (rgb[..., 2] // 16)
    grupo = claves == int(np.argmax(np.bincount(claves.ravel(), minlength=4096)))
    fondo = rgb[grupo].mean(axis=0)
    dif = np.abs(rgb.astype(np.float32) - fondo).max(axis=2)
    contenido = (dif > FONDO_DIF) & (trozo[..., 3] >= ALFA_CONTENIDO)
    cortes_y = [round(j * alto / CELDAS) for j in range(CELDAS + 1)]
    cortes_x = [round(i * ancho / CELDAS) for i in range(CELDAS + 1)]
    usadas = 0
    for j in range(CELDAS):
        for i in range(CELDAS):
            celda = contenido[cortes_y[j]:cortes_y[j + 1], cortes_x[i]:cortes_x[i + 1]]
            if celda.size and celda.mean() >= CELDA_MIN:
                usadas += 1
    return usadas <= CELDAS_VACIO


def _ventana(g, j, fps):
    """La ventana del golpe j: (primero, último) en cuadros, y su T en segundos."""
    T = g["desde_s"] + g["golpes"][j]["t"]
    fin = min(T + GOLPE_DESPUES_S, g["hasta_s"] - COLCHON_S)
    if j + 1 < len(g["golpes"]):
        fin = min(fin, g["desde_s"] + g["golpes"][j + 1]["t"] - 1.0 / fps)
    return round((T - GOLPE_ANTES_S) * fps), round(fin * fps), T


def _ventana_salida(g, fps):
    """La ventana de salida del gráfico: (primero, último) en cuadros."""
    return round((g["hasta_s"] - SALIDA_ANTES_S) * fps), round(g["hasta_s"] * fps) + 1


def _quiero(graficos, fps):
    """Los cuadros que hay que guardar para clasificar: las ventanas de cada golpe y de
    cada salida, con un cuadro de margen a cada lado."""
    dentro = set()
    for g in graficos:
        tramos = [_ventana(g, j, fps)[:2] for j in range(len(g["golpes"]))]
        tramos.append(_ventana_salida(g, fps))
        for ini, fin in tramos:
            dentro.update(range(max(0, ini - 1), max(fin + 1, ini) + 2))
    return dentro


def _traer(video, codec, fps, indices, ancho, alto):
    """Los cuadros de esos índices en una sola pasada. Van en grupos de a 12: un término
    por cuadro rompe el filtro cuando son muchos."""
    grupos = []
    for k in sorted(set(indices)):
        if not grupos or k > grupos[-1] + VENTANA - 1:
            grupos.append(k)
    expr = "+".join(f"between(n\\,{g}\\,{g + VENTANA - 1})" for g in grupos)
    elegidos = sorted({k for g in grupos for k in range(g, g + VENTANA)})
    quiero = set(indices)
    return {k: c for k, c in zip(elegidos, _pedir(video, codec, fps, expr, ancho, alto))
            if k in quiero}


def _de_grafico(g, E, fps, umbral, guardados, cuadros, cambios, vacio=None, lugar=None,
                bloques=None):
    """Los golpes, el tramo quieto y la salida de un gráfico.

    `lee_ms` es el primer cuadro, después de T, en que se ve lo primero del golpe: la
    fracción de píxeles cambiados contra el cuadro de antes de T llega al 0,3 % del cuadro
    (o a la mitad de lo que llega a cambiar, si es menos). Límite que se acepta: si otra
    cosa se mueve en la ventana después de T (lo que entró en el golpe anterior y todavía
    se asienta), cuenta como cambio. `pico_ms` dice cuándo llega el movimiento más fuerte
    (el primer cuadro con E ≥ 50 % del máximo de la ventana) y no da hallazgos."""
    def vivos_en(ini, fin):
        return [k for k in range(ini, fin + 1) if E[k] >= 0.1 * tope]

    golpes = []
    for j, go in enumerate(g["golpes"]):
        ini, fin, T = _ventana(g, j, fps)
        ini, fin = max(0, ini), min(cuadros - 1, max(fin, ini))
        vals = E[ini:fin + 1]
        tope = max(vals) if len(vals) else 0.0
        tira = f"{g['id']}-g{go['n']}.jpg"
        if tope < umbral:
            golpes.append({"n": go["n"], "t": round(T, 3),
                           "palabra": _texto(go.get("palabra"), None),
                           "texto": _texto(go.get("texto"), None), "cambio": False,
                           "inicio_ms": None, "lee_ms": None, "pico_ms": None,
                           "dura_ms": None, "entrada": None, "tira": tira})
            continue
        vivos = vivos_en(ini, fin)
        justos = [k for k in range(ini, fin + 1) if E[k] >= 0.5 * tope] or vivos
        vistos = [guardados[k] for k in range(ini - 1, fin + 2) if k in guardados]
        pico = round((justos[0] - T * fps) * 1000 / fps)
        lee = _lee_ms(T, fin, fps, guardados)
        golpes.append({"n": go["n"], "t": round(T, 3),
                       "palabra": _texto(go.get("palabra"), None),
                       "texto": _texto(go.get("texto"), None), "cambio": True,
                       "inicio_ms": round((vivos[0] - T * fps) * 1000 / fps),
                       "lee_ms": pico if lee is None else lee, "pico_ms": pico,
                       "dura_ms": round((vivos[-1] - vivos[0] + 1) * 1000 / fps),
                       "entrada": clasificar(vistos, fps) if len(vistos) > 1 else None,
                       "tira": tira})

    primero = round((g["desde_s"] + g["golpes"][0]["t"]) * fps) if g["golpes"] else None
    ultimo = min(max(round((g["hasta_s"] - COLCHON_S) * fps), primero + 1), cuadros - 1) \
        if primero is not None else None
    tramo = None if primero is None else quieto_mas_largo(cambios, primero, ultimo, fps)
    # quieto_max mide desde el arranque de la ventana; acá se pasa a segundos del video
    quieto = None if tramo is None else tramo["segundos"]
    quieto_desde = None if tramo is None else round(primero / fps + tramo["desde_s"], 3)

    ini, fin = _ventana_salida(g, fps)
    ini, fin = max(0, ini), min(cuadros - 1, max(fin, ini))
    tope = max(E[ini:fin + 1]) if fin >= ini else 0.0
    if tope < umbral:
        salida = {"tipo": "ninguna", "dura_ms": None}
    else:
        vivos = vivos_en(ini, fin)
        vistos = [guardados[k] for k in range(ini - 1, fin + 2) if k in guardados]
        salida = {"tipo": clasificar(vistos, fps) if len(vistos) > 1 else "ninguna",
                  "dura_ms": round((vivos[-1] - vivos[0] + 1) * 1000 / fps)}
    vacio_max = None if vacio is None else round(vacio["mejor"] / fps, 3)
    vacio_desde = None if vacio is None else round(
        (vacio["desde"] if vacio["desde"] is not None
         else round((g["desde_s"] + g["golpes"][0]["t"] + TRAMO_S) * fps)) / fps, 3)
    return {"id": g["id"], "idea": _texto(g.get("idea"), ""),
            "texto_hablado": _texto(g.get("texto_hablado"), ""),
            "forma": _texto(g.get("forma"), ""),
            "zona": _texto(g.get("zona"), ""), "quieto_max_s": quieto,
            "quieto_desde_s": quieto_desde, "vacio_max_s": vacio_max,
            "vacio_desde_s": vacio_desde, "salida": salida, "golpes": golpes,
            "lugar": lugar, "bloques": bloques}


def _hallazgos(hechos, fuentes):
    """Lo que no cumple, con el gráfico, el golpe, el segundo y qué hacer."""
    fuera = []
    for g, fuente in zip(hechos, fuentes):
        for go in g["golpes"]:
            donde = f"{g['id']} golpe {go['n']} ({go['t']} s)"
            if not go["cambio"]:
                fuera.append({"grafico": g["id"], "golpe": go["n"], "tipo": "sin_cambio",
                              "grave": True,
                              "mensaje": f"{donde}: no cambia nada en pantalla; revisar el golpe"})
            elif go["lee_ms"] > TARDE_MS:
                fuera.append({"grafico": g["id"], "golpe": go["n"], "tipo": "tarde",
                              "grave": True,
                              "mensaje": f"{donde}: se lee {go['lee_ms']} ms después de su "
                                         f"segundo: lo primero que entra tiene que arrancar en "
                                         f"su segundo y leerse en 150 ms"})
            elif go["entrada"] == "fundido":
                fuera.append({"grafico": g["id"], "golpe": go["n"], "tipo": "fundido",
                              "grave": True,
                              "mensaje": f"{donde}: entra por fundido; que entre con movimiento"})
        if g["quieto_max_s"] is not None and g["quieto_max_s"] > QUIETO_S:
            fuera.append({"grafico": g["id"], "golpe": None, "tipo": "quieto", "grave": False,
                          "mensaje": f"{g['id']}: queda {g['quieto_max_s']} s sin cambiar desde "
                                     f"el segundo {g['quieto_desde_s']}: darle el reposo de su "
                                     f"estilo (DESIGN.md sección 7) o acercar los golpes"})
        if g["vacio_max_s"] is not None and g["vacio_max_s"] > VACIO_S:
            fuera.append({"grafico": g["id"], "golpe": None, "tipo": "vacio", "grave": False,
                          "mensaje": f"{g['id']}: un tercio o más de su lugar queda vacío "
                                     f"{g['vacio_max_s']} s desde el segundo "
                                     f"{g['vacio_desde_s']}: que lo primero que entra llene "
                                     f"el lugar o que el lugar ya traiga dibujada su "
                                     f"estructura (_sistema/hyperframes/CONTEXT.md, "
                                     f"\"Entrar, salir y quedarse\")"})
        if g["salida"]["tipo"] == "fundido":
            fuera.append({"grafico": g["id"], "golpe": None, "tipo": "fundido", "grave": True,
                          "mensaje": f"{g['id']} salida ({fuente['hasta_s']} s): sale por fundido; "
                                     f"que salga de un cuadro"})
    return fuera


def _telefono(video, ficha, graficos, carpeta):
    """`telefono.jpg`: por golpe, el cuadro del video candidato en T + 0,5 s."""
    codec, ancho, alto, fps, _ = ficha
    w, h = _por_ancho(ancho, alto, TELEFONO_ANCHO)
    puntos = {}
    for g in graficos:
        for go in g["golpes"]:
            segundo = min(g["desde_s"] + go["t"] + 0.5, g["hasta_s"] - 0.05)
            puntos[(g["id"], go["n"], segundo)] = round(segundo * fps)
    traidos = _traer(video, codec, fps, set(puntos.values()), w, h)
    cuadros, etiquetas = [], []
    for (gid, n, segundo), k in sorted(puntos.items(), key=lambda p: p[1]):
        if k in traidos:
            cuadros.append(_miniatura(traidos[k]))
            etiquetas.append(f"{gid}-g{n} {segundo:.1f}s")
    if cuadros:
        _armar(cuadros, etiquetas, TELEFONO_FILA, carpeta, "telefono.jpg")


def medir(video, carpeta, rapidos, hoja_max, paquetes=None, telefono=None, franjas=None):
    if telefono is not None and paquetes is None:
        raise ErrorMovimiento("--telefono necesita --paquetes")
    if franjas is not None and paquetes is None:
        raise ErrorMovimiento("--franjas necesita --paquetes")
    codec, ancho, alto, fps, duracion = _ficha(video)
    graficos, zona_segura = _paquetes(paquetes) if paquetes is not None else (None, None)
    ficha_telefono = _ficha(telefono) if telefono is not None else None
    por_id = _franjas(franjas) if franjas is not None else {}
    w, h = _medida(ancho, alto, LADO)
    lugares = []
    for g in graficos or ():
        tramo = _tramo_vacio(g, fps)
        caja = _lugar(g, zona_segura, ancho, alto, w, h) if tramo else None
        if caja:
            lugares.append((g["id"], caja, max(0, tramo[0]), tramo[1]))
    E, cuadros, con_alfa, error, guardados, cambios, vacios = _medir(
        video, codec, fps, w, h, _quiero(graficos, fps) if graficos is not None else None,
        lugares)
    if not cuadros:
        raise ErrorMovimiento(f"no se pudo leer {video}: {error.strip()}")
    umbral = max(UMBRAL_MIN, VECES * statistics.median(E))
    evs = eventos(E, fps, umbral)
    vertical = alto > ancho
    carpeta.mkdir(parents=True, exist_ok=True)

    tiras = []
    indices_rapidos = _rapidos(E, fps, umbral, rapidos)
    if indices_rapidos:
        ancho_tira, alto_tira = _por_ancho(ancho, alto, ANCHO_TIRA[vertical])
        inicios = [min(max(0, round(t * fps) - 3), max(0, cuadros - VENTANA))
                   for t in indices_rapidos]
        pedidos = sorted({k for ini in inicios for k in range(ini, ini + VENTANA)})
        expr = "+".join(f"between(n\\,{i}\\,{i + VENTANA - 1})" for i in inicios)
        traidos = dict(zip(pedidos, _pedir(video, codec, fps, expr,
                                           ancho_tira, alto_tira)))
        for n, ini in enumerate(inicios, 1):
            ks = [k for k in range(ini, ini + VENTANA) if k in traidos]
            tiras.append(_armar([_miniatura(traidos[k]) for k in ks],
                                [f"c{k} {k / fps:.3f}s" for k in ks],
                                6, carpeta, f"tira_rapido_{n}.jpg"))

    paso = max(1, round(max(0.5, duracion / hoja_max) * fps))
    indices_hoja = list(range(0, cuadros, paso))
    ancho_hoja, alto_hoja = _por_ancho(ancho, alto, ANCHO_HOJA[vertical])
    traidos = _pedir(video, codec, fps, f"not(mod(n\\,{paso}))", ancho_hoja, alto_hoja)
    hoja = _armar([_miniatura(c) for c in traidos],
                  [f"{k / fps:.3f}s" for k in indices_hoja],
                  FILA_HOJA[vertical], carpeta, "hoja.jpg") if traidos else ""

    datos = {"video": video.name, "fps": fps, "duracion_s": round(duracion, 3),
             "reglas": REGLAS,
             "cuadros": cuadros, "ancho": ancho, "alto": alto, "con_alfa": con_alfa,
             "umbral": round(umbral, 6), "eventos": evs,
             "quieto_max": quieto_mas_largo(cambios, 0, cuadros - 1, fps),
             "hueco_max": _hueco(evs, duracion),
             "rapidos": indices_rapidos, "tiras": tiras, "hoja": hoja}
    if graficos is None:
        (carpeta / "metricas.json").write_text(
            json.dumps(datos, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"OK {cuadros} cuadros, {len(evs)} eventos, "
              f"quieto máximo {datos['quieto_max']['segundos']} s: {carpeta}")
        return 0

    datos["zona_segura"] = _caja(zona_segura, ancho, alto)
    datos["graficos"] = [_de_grafico(g, E, fps, umbral, guardados, cuadros, cambios,
                                     vacios.get(g["id"]),
                                     _caja_px(_lugar(g, zona_segura, ancho, alto,
                                                     ancho, alto)),
                                     _bloques(por_id.get(str(g["id"]))))
                         for g in graficos]
    datos["hallazgos"] = _hallazgos(datos["graficos"], graficos)
    (carpeta / "metricas.json").write_text(
        json.dumps(datos, ensure_ascii=False, indent=2), encoding="utf-8")

    ancho_tira, alto_tira = _por_ancho(ancho, alto, ANCHO_TIRA[vertical])
    inicios = {}
    for g in graficos:
        for go in g["golpes"]:
            inicios[(g["id"], go["n"])] = max(0, round((g["desde_s"] + go["t"]) * fps) - 2)
    indices = {k for ini in inicios.values() for k in range(ini, ini + VENTANA)}
    traidos = _traer(video, codec, fps, indices, ancho_tira, alto_tira)
    for (gid, n), ini in inicios.items():
        ks = [k for k in range(ini, ini + VENTANA) if k in traidos]
        if ks:
            _armar([_miniatura(traidos[k]) for k in ks],
                   [f"c{k} {k / fps:.3f}s" for k in ks], 6, carpeta, f"{gid}-g{n}.jpg")
    if ficha_telefono is not None:
        _telefono(telefono, ficha_telefono, graficos, carpeta)

    for h in datos["hallazgos"]:
        print(h["mensaje"])
    graves = sum(1 for h in datos["hallazgos"] if h["grave"])
    if datos["hallazgos"]:
        print(f"{len(datos['hallazgos'])} hallazgos ({graves} graves)")
    else:
        print(f"OK {len(datos['graficos'])} gráficos, "
              f"{sum(len(g['golpes']) for g in datos['graficos'])} golpes")
    return 1 if graves else 0


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    analizador = argparse.ArgumentParser(description="Mide el movimiento de un video.")
    analizador.add_argument("video")
    analizador.add_argument("carpeta")
    analizador.add_argument("--rapidos", type=int, default=2)
    analizador.add_argument("--hoja-max", type=int, default=120, dest="hoja_max")
    analizador.add_argument("--paquetes")
    analizador.add_argument("--telefono")
    analizador.add_argument("--franjas")
    args = analizador.parse_args()
    try:
        return medir(Path(args.video), Path(args.carpeta), args.rapidos, args.hoja_max,
                     Path(args.paquetes) if args.paquetes else None,
                     Path(args.telefono) if args.telefono else None,
                     Path(args.franjas) if args.franjas else None)
    except ErrorMovimiento as exc:
        print(f"movimiento.py: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
