"""qa_graficos.py (S-050) — control con números de la capa de gráficos (B10b).

Mide `capa.webm` (con transparencia) contra lo que `paquetes.json` dice de cada gráfico:
que se vea algo, que no tape los rasgos de la cara, que tenga fondo donde corresponde,
que el contenido quede dentro de la zona segura y que aproveche el lugar que tiene.

Uso: python qa_graficos.py <capa.webm> <paquetes.json> <salida.json> [--cada 0.5]
Sale 0 si todo pasa, 1 si algo falla y 2 si la capa no se puede leer.
"""

import argparse
import json
import subprocess
import sys
from pathlib import Path

import numpy as np

ESCALA = 0.5                            # se mide a media escala del lienzo
ALFA_DIBUJADO, ALFA_OPACO = 40, 250     # por encima de esto el píxel está dibujado / es opaco
BORDE = 24                              # salto de luminancia (0-255) que separa el contenido del fondo
MARGEN_BORDE = 6                        # px a media escala del límite de la región que no cuentan
MIN_BORDE_FILA = 3                      # píxeles de borde que hacen que una fila o columna cuente
TOLERANCIA_PX = 12                      # px del lienzo que el contenido puede salirse
MIN_VISIBLE, MIN_CARA = 0.005, 0.03     # algo dibujado en el lienzo / rasgos tapados
MIN_FONDO, MIN_FONDO_PANEL = 0.98, 0.95
PANTALLA = (0.70, 0.75)                 # ancho y alto mínimos del contenido (zona pantalla, S-065)
PANEL = (0.70, 0.55)                    # ídem dentro del panel
LIBRE = (0.50, 0.50)                    # ídem dentro de cada rectángulo libre
AGRANDAR = "agrandar los dibujos y las letras, no el bloque que los contiene"   # S-094
AGRANDAR_ALTO = ("agrandar los dibujos y las letras y repartirlos en todo el alto de la "
                 "zona segura; un bloque vacío más grande no lo arregla")


class ErrorCapa(Exception):
    """La capa no se puede leer: mensaje por stderr y código 2."""


def _px(v, escala):
    return int(round(v * escala))


def _corte(forma, rect, escala):
    """`rect` (px del lienzo) recortado al cuadro chico: (x0, y0, x1, y1) o None si no lo toca."""
    x0, y0 = max(0, _px(rect["x0"], escala)), max(0, _px(rect["y0"], escala))
    x1, y1 = min(forma[1], _px(rect["x1"], escala)), min(forma[0], _px(rect["y1"], escala))
    return (x0, y0, x1, y1) if x1 > x0 and y1 > y0 else None


def _caja(mask, escala, dx=0, dy=0):
    """Caja de los píxeles marcados (más el desplazamiento de la máscara), en px del lienzo."""
    ys, xs = np.nonzero(mask)
    if len(xs) == 0:
        return None
    f = 1.0 / escala
    return {"x0": round(float(xs.min() + dx) * f), "y0": round(float(ys.min() + dy) * f),
            "x1": round(float(xs.max() + 1 + dx) * f), "y1": round(float(ys.max() + 1 + dy) * f)}


def dibujado(rgba):
    return rgba[..., 3] > ALFA_DIBUJADO


def opaco(rgba):
    return rgba[..., 3] >= ALFA_OPACO


def _en(mask, rect, escala):
    """El trozo de `mask` dentro de `rect` (px del lienzo) y su esquina: (trozo, x, y) o None."""
    c = _corte(mask.shape, rect, escala)
    return None if c is None else (mask[c[1]:c[3], c[0]:c[2]], c[0], c[1])


def fraccion_en(mask, rect, escala):
    """Fracción de los píxeles de `rect` (px del lienzo) marcados en `mask`."""
    t = _en(mask, rect, escala)
    return 0.0 if t is None else float(t[0].mean())


def caja_en(mask, rect, escala):
    """Caja de lo marcado dentro de `rect`, en px del lienzo. None si no hay nada."""
    t = _en(mask, rect, escala)
    return None if t is None else _caja(t[0], escala, t[1], t[2])


def luminancia(rgba):
    """La luminancia (0-255) de cada píxel de un cuadro RGB(A)."""
    return rgba[..., :3].astype(np.float32) @ np.array([0.299, 0.587, 0.114], dtype=np.float32)


def mascara_borde(rgba, rect, escala):
    """Los píxeles de borde (S-067) dentro de `rect` (px del lienzo), en el cuadro chico entero.

    El fondo es parte del look y no tiene por qué ser liso: el contenido es donde la imagen
    cambia de golpe, sobre la luminancia de los píxeles opacos. No cuentan el límite de la
    región ni las filas y columnas con menos de `MIN_BORDE_FILA` píxeles de borde (un punto
    suelto de ruido no agranda la caja)."""
    forma = rgba.shape[:2]
    fuera = np.zeros(forma, dtype=bool)
    c = _corte(forma, rect, escala)
    if c is None:
        return fuera
    x0, y0, x1, y1 = c
    op = opaco(rgba[y0:y1, x0:x1])
    lum = luminancia(rgba[y0:y1, x0:x1])
    # Un salto contra lo transparente no es un borde del contenido: los dos píxeles van opacos.
    cambio = np.zeros(op.shape, dtype=np.float32)
    con = op[:, :-1] & op[:, 1:]
    cambio[:, :-1] = np.where(con, np.abs(lum[:, :-1] - lum[:, 1:]), 0.0)
    con = op[:-1, :] & op[1:, :]
    np.maximum(cambio[:-1, :], np.where(con, np.abs(lum[:-1, :] - lum[1:, :]), 0.0),
               out=cambio[:-1, :])
    borde = cambio > BORDE
    m = MARGEN_BORDE
    if borde.shape[0] > 2 * m and borde.shape[1] > 2 * m:
        borde[:m, :] = borde[-m:, :] = borde[:, :m] = borde[:, -m:] = False
    filas = borde.sum(axis=1) >= MIN_BORDE_FILA
    cols = borde.sum(axis=0) >= MIN_BORDE_FILA
    borde &= filas[:, None] | cols[None, :]
    fuera[y0:y1, x0:x1] = borde
    return fuera


def rect_fondo(g, lienzo):
    """Panel si hay, lienzo entero en zona pantalla, y None en banda sin panel (todo contenido)."""
    if g.get("panel"):
        return g["panel"]
    if g["zona"] == "pantalla":
        return {"x0": 0, "y0": 0, "x1": lienzo["ancho"], "y1": lienzo["alto"]}
    return None


def rect_fondo_panel(g):
    """Lo que el fondo del panel tiene que cubrir (S-059): `panel_fondo` si el paquete lo trae
    (del borde de arriba del lienzo, a todo el ancho); si no (paquetes viejos), `panel`."""
    return g.get("panel_fondo") or g["panel"]


def mascara_contenido(rgba, g, lienzo, escala):
    """Dibujados que son contenido: con fondo, los bordes (S-067); sin fondo, todos."""
    rect = rect_fondo(g, lienzo)
    return dibujado(rgba) if rect is None else mascara_borde(rgba, rect, escala)


def t_lleno_de(g):
    """El cuadro donde ya está todo a la vista: ni sin golpes, ni con la salida encima."""
    ultimo = max((float(go["t"]) for go in g.get("golpes") or []), default=0.0)
    return min(float(g["hasta_s"]) - 0.45, float(g["desde_s"]) + ultimo + 0.6)


def ventana_cara(g, cada):
    """Los segundos en que se vigila la cara: de `desde + 0,2` a `hasta − 0,45`, cada `cada`."""
    t, fin, ts = float(g["desde_s"]) + 0.2, float(g["hasta_s"]) - 0.45, []
    while t <= fin + 1e-9:
        ts.append(round(t, 3))
        t += cada
    return ts


def tiempos_panel(g, cada):
    """Los segundos en que se vigila el fondo del panel (S-054): el arranque de la ventana
    (`desde + 0,05`), uno cada `cada` desde `desde + cada`, y el último (`hasta − 0,1`).
    Ordenados, sin repetir y ninguno después de `hasta − 0,1`."""
    desde, fin = float(g["desde_s"]), float(g["hasta_s"]) - 0.1
    ts = [round(desde + 0.05, 3)]
    t = desde + cada
    while t <= fin + 1e-9:
        ts.append(round(t, 3))
        t += cada
    ts.append(round(fin, 3))
    vistos, unicos = set(), []
    for x in sorted(ts):
        if x <= fin + 1e-9 and x not in vistos:
            vistos.add(x)
            unicos.append(x)
    return unicos


def leer_cuadro(capa, t, ancho, alto):
    """Un cuadro RGBA a media escala, por tubería. El `-c:v libvpx-vp9` ANTES de `-i` es
    obligatorio: el decodificador vp9 por defecto pierde la transparencia."""
    w, h = _px(ancho, ESCALA), _px(alto, ESCALA)
    cmd = ["ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-c:v", "libvpx-vp9", "-i", str(capa),
           "-frames:v", "1", "-vf", f"scale={w}:{h}", "-f", "rawvideo", "-pix_fmt", "rgba", "-"]
    r = subprocess.run(cmd, capture_output=True)
    if r.returncode != 0 or len(r.stdout) < w * h * 4:
        ultimas = "\n".join(r.stderr.decode("utf-8", "replace").strip().splitlines()[-5:])
        raise ErrorCapa(f"no se pudo leer el cuadro {t:g} de la capa: {ultimas}")
    return np.frombuffer(r.stdout[:w * h * 4], dtype=np.uint8).reshape(h, w, 4)


def _control(nombre, ok, medido, esperado, detalle):
    return {"nombre": nombre, "ok": bool(ok), "medido": medido, "esperado": esperado,
            "detalle": detalle}


def _mins(mins):
    return {"ancho": mins[0], "alto": mins[1]}


def _provecho(caja, rect, mins, quien):
    """¿El contenido llena `rect`? (ok, medido, detalle)."""
    if caja is None:
        return False, {"ancho": 0.0, "alto": 0.0}, "no hay contenido que medir: revisar la pieza"
    a = (caja["x1"] - caja["x0"]) / (rect["x1"] - rect["x0"])
    h = (caja["y1"] - caja["y0"]) / (rect["y1"] - rect["y0"])
    d = (f"ocupa {a * 100:.0f} % del ancho {quien} y {h * 100:.0f} % del alto (mínimo "
         f"{mins[0] * 100:.0f} % y {mins[1] * 100:.0f} %): {AGRANDAR}")
    return a >= mins[0] and h >= mins[1], {"ancho": round(a, 3), "alto": round(h, 3)}, d


def _libres(cont, libres, escala):
    """El contenido tiene que llenar cada rectángulo libre donde tenga algo dibujado."""
    medido, fallas = [], []
    for libre in libres:
        caja = caja_en(cont, libre, escala)
        if caja is None:
            continue
        a = (caja["x1"] - caja["x0"]) / (libre["x1"] - libre["x0"])
        h = (caja["y1"] - caja["y0"]) / (libre["y1"] - libre["y0"])
        medido.append({"libre": libre["nombre"], "ancho": round(a, 3), "alto": round(h, 3)})
        if a < LIBRE[0] or h < LIBRE[1]:
            fallas.append(f'la zona libre "{libre["nombre"]}" ocupa {a * 100:.0f} % del ancho y '
                          f"{h * 100:.0f} % del alto (mínimo 50 % y 50 %): {AGRANDAR}")
    if not medido:
        return False, medido, "el gráfico no está en una zona libre: moverlo a una banda libre"
    return not fallas, medido, "; ".join(fallas) or f"aprovecha {len(medido)} zona(s) libre(s)"


def medir_grafico(leer, g, zona_segura, lienzo, cada, escala=ESCALA):
    """Los controles de un gráfico. `leer(t)` devuelve su cuadro RGBA a media escala."""
    t = t_lleno_de(g)
    rgba = leer(t)
    dib = dibujado(rgba)
    cont = mascara_contenido(rgba, g, lienzo, escala)
    caja = _caja(cont, escala)
    controles = []

    frac = float(dib.mean())
    controles.append(_control("visible", frac > MIN_VISIBLE, round(frac, 4), MIN_VISIBLE,
        f"no hay nada dibujado ({frac * 100:.1f} % del lienzo, mínimo 0,5 %): revisar la pieza"))

    if g["zona"] == "banda" and g.get("rasgos"):
        ventana = ventana_cara(g, cada)
        peor, t_peor = 0.0, (ventana[0] if ventana else None)
        for tt in ventana:
            f = fraccion_en(dibujado(leer(tt)), g["rasgos"], escala)
            peor, t_peor = (f, tt) if f > peor else (peor, t_peor)
        en = f" en {t_peor:.1f} s" if t_peor is not None else ""
        controles.append(_control("cara", peor <= MIN_CARA, {"max": round(peor, 4), "t": t_peor},
            MIN_CARA, f"tapa {peor * 100:.0f} % de los rasgos{en} (máximo 3 %): correr el gráfico"))

    if g["zona"] == "pantalla":
        lleno = float(opaco(rgba).mean())
        controles.append(_control("fondo", lleno >= MIN_FONDO, round(lleno, 4), MIN_FONDO,
            f"solo {lleno * 100:.0f} % del lienzo es opaco (mínimo 98 %): falta el fondo a pantalla"))

    if g.get("panel"):
        # El fondo va entero de punta a punta: se mide en toda la ventana, no en un cuadro.
        rect = rect_fondo_panel(g)
        peor, t_peor = 1.0, None
        for tt in tiempos_panel(g, cada):
            f = fraccion_en(opaco(leer(tt)), rect, escala)
            if f < peor or t_peor is None:
                peor, t_peor = f, tt
        en = f"a los {t_peor:.1f} s" if t_peor is not None else "en toda la ventana"
        if g.get("panel_fondo"):
            detalle = (f"a los {t_peor:.1f} s el fondo cubre {peor * 100:.0f} % de "
                       f"x {rect['x0']:g}-{rect['x1']:g}, y {rect['y0']:g}-{rect['y1']:g} "
                       "(mínimo 95 %): el fondo del panel va desde el borde de arriba del "
                       "lienzo, a todo el ancho, entero del primer cuadro al último")
        else:
            detalle = (f"{en} el panel tiene {peor * 100:.0f} % cubierto (mínimo 95 %): el "
                       "fondo del panel va entero desde el primer cuadro hasta el último de la "
                       "ventana, sin animarlo")
        controles.append(_control("fondo_panel", peor >= MIN_FONDO_PANEL,
            {"min": round(peor, 4), "t": t_peor}, MIN_FONDO_PANEL, detalle))
        ok, medido, detalle = _provecho(caja, g["panel"], PANEL, "del panel")
    else:
        if caja is None:
            controles.append(_control("zona_segura", False, None, TOLERANCIA_PX,
                "no hay contenido que medir: revisar la pieza"))
        else:
            fuera = max(zona_segura["x0"] - caja["x0"], caja["x1"] - zona_segura["x1"],
                        zona_segura["y0"] - caja["y0"], caja["y1"] - zona_segura["y1"], 0)
            controles.append(_control("zona_segura", fuera <= TOLERANCIA_PX, round(fuera),
                TOLERANCIA_PX, f"se sale de la zona segura por {fuera:.0f} px (tolerancia "
                f"{TOLERANCIA_PX} px): moverlo adentro"))
        if g["zona"] == "pantalla":
            ok, medido, detalle = _provecho(caja, zona_segura, PANTALLA, "de la zona segura")
            if not ok and caja is not None and medido["alto"] < PANTALLA[1]:
                # S-065, S-094: el aviso por alto dice qué agrandar y que un bloque vacío
                # más grande no lo arregla.
                detalle = (f"el contenido ocupa {medido['alto'] * 100:.0f} % del alto de la zona "
                           f"segura (mínimo {PANTALLA[1] * 100:.0f} %): {AGRANDAR_ALTO}")
        else:
            ok, medido, detalle = _libres(cont, g.get("libre") or [], escala)

    mins = PANEL if g.get("panel") else (PANTALLA if g["zona"] == "pantalla" else LIBRE)
    controles.append(_control("tamano", ok, medido, _mins(mins), detalle))
    return {"id": g["id"], "zona": g["zona"], "t_lleno": round(t, 3),
            "ok": all(c["ok"] for c in controles), "controles": controles}


def main(argv=None):
    p = argparse.ArgumentParser(
        description="¿La capa de gráficos dice lo que paquetes.json promete? (B10b, S-050).")
    p.add_argument("capa")
    p.add_argument("paquetes")
    p.add_argument("salida")
    p.add_argument("--cada", type=float, default=0.5)
    args = p.parse_args(argv)
    capa, pq, salida = Path(args.capa), Path(args.paquetes), Path(args.salida)

    try:
        if not capa.is_file():
            raise ErrorCapa(f"no existe la capa: {capa}")
        datos = json.loads(pq.read_text(encoding="utf-8"))
        li = datos["lienzo"]
        zs = datos.get("zona_segura") or {"x0": 0, "y0": 0, "x1": li["ancho"], "y1": li["alto"]}
        leer = lambda t: leer_cuadro(capa, t, li["ancho"], li["alto"])
        graf = [medir_grafico(leer, g, zs, li, args.cada) for g in datos.get("graficos") or []]
    except (ErrorCapa, OSError, ValueError, KeyError, TypeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2

    res = {"capa": str(capa), "paquetes": str(pq), "ok": all(g["ok"] for g in graf),
           "graficos": graf}
    salida.parent.mkdir(parents=True, exist_ok=True)
    salida.write_text(json.dumps(res, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    if res["ok"]:
        print(f'OK {len(graf)} gráficos')
        return 0
    for g in graf:
        for c in g["controles"]:
            if not c["ok"]:
                print(f'{g["id"]} {c["nombre"]}: {c["detalle"]}')
    return 1


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    sys.exit(main())
