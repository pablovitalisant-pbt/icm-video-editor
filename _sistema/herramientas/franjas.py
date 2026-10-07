"""franjas.py (S-093) — el control: un bloque de un gráfico no queda medio vacío.

Abre cada gráfico solo, en el segundo en que ya está completo, y mide cuánto de cada bloque
pintado son franjas de lado a lado sin nada adentro. Se mide en el navegador, donde cada
elemento dice su caja: con píxeles no se puede (una tarjeta girada, un degradado o una pieza
de interfaz los confunden).

Uso: python franjas.py <carpeta del proyecto> [--salida <archivo.json>]
Sale 0 si ningún bloque queda medio vacío, 1 si alguno, 2 si no se pudo medir.
"""

import argparse
import json
import os
import re
import subprocess
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))

from capa_final import MOTOR, MOTOR_ENTORNO      # noqa: E402
from qa_graficos import t_lleno_de               # noqa: E402

CAJAS = AQUI.parent / "hyperframes" / "cajas.mjs"
LIENZO_POR_DEFECTO = (1080, 1920)

FRANJA_MAX = 0.15        # lo que puede quedar vacío de un bloque, del área del lienzo
BLOQUE_MIN = 0.02        # menos que esto del lienzo no es un bloque, es un detalle
ANCHO_LUGAR = 0.95       # el que va de borde a borde es el fondo del lugar, no un bloque
REPOSO = 0.9             # los ejemplos de un estilo: se mira antes de que arranque la salida


class ErrorDeMedida(Exception):
    """No se pudo medir: código 2."""


def _cruce(c, b, eje):
    return max(0, min(c[f"{eje}1"], b[f"{eje}1"]) - max(c[f"{eje}0"], b[f"{eje}0"]))


def _adentro(c, b):
    """Al menos la mitad del área de la caja cae adentro del bloque."""
    return 2 * _cruce(c, b, "x") * _cruce(c, b, "y") >= (c["x1"] - c["x0"]) * (c["y1"] - c["y0"])


def _tapado(cajas, b, eje):
    """Cuántos px del eje toca alguna de las cajas, recortadas al bloque y unidas:
    dos que se pisan no cuentan dos veces."""
    tramos = sorted((max(c[f"{eje}0"], b[f"{eje}0"]), min(c[f"{eje}1"], b[f"{eje}1"]))
                    for c in cajas)
    total, fin = 0, b[f"{eje}0"]
    for desde, hasta in tramos:
        if hasta > fin:
            total += hasta - max(desde, fin)
            fin = hasta
    return total


def medir_grafico(datos, lienzo):
    """Un diccionario por bloque juzgado, del más vacío al menos."""
    ancho_l, alto_l = lienzo
    area_l = ancho_l * alto_l
    bloques = datos.get("bloques") or []
    contenido = datos.get("contenido") or []
    juzgados = []
    for b in bloques:
        ancho, alto = b["x1"] - b["x0"], b["y1"] - b["y0"]
        if ancho >= ANCHO_LUGAR * ancho_l or ancho * alto < BLOQUE_MIN * area_l:
            continue
        cajas = list(contenido) + [o for o in bloques if o is not b
                                   and (o["x1"] - o["x0"]) * (o["y1"] - o["y0"]) < ancho * alto]
        dentro = [c for c in cajas if _adentro(c, b)]
        vacio_alto = alto - _tapado(dentro, b, "y")
        vacio_ancho = ancho - _tapado(dentro, b, "x")
        franja = max(vacio_alto * ancho, vacio_ancho * alto) / area_l
        juzgados.append({"nombre": b["nombre"],
                         "caja": {"x0": b["x0"], "y0": b["y0"], "x1": b["x1"], "y1": b["y1"]},
                         "vacio_alto_px": vacio_alto, "vacio_ancho_px": vacio_ancho,
                         "franja": round(franja, 4), "ok": franja < FRANJA_MAX})
    juzgados.sort(key=lambda d: d["franja"], reverse=True)
    return juzgados


def _numero(texto, nombre, defecto):
    m = re.search(rf'{nombre}="([^"]+)"', texto)
    return float(m.group(1)) if m else float(defecto)


def _pedido(proyecto):
    """Los pares (id, t) y el lienzo. `ErrorDeMedida` si el proyecto no sirve."""
    if not proyecto.is_dir() or not (proyecto / "compositions").is_dir():
        raise ErrorDeMedida(f"no es un proyecto de gráficos: {proyecto}")
    paquetes = proyecto / "paquetes.json"
    if paquetes.is_file():
        try:
            datos = json.loads(paquetes.read_text(encoding="utf-8"))
            graficos = datos["graficos"]
            lienzo = (int(datos["lienzo"]["ancho"]), int(datos["lienzo"]["alto"]))
        except (KeyError, TypeError, ValueError, OSError) as exc:
            raise ErrorDeMedida(f"paquetes.json no sirve: {exc}")
        pedidos = [(str(g["id"]), t_lleno_de(g) - float(g["desde_s"])) for g in graficos]
    else:
        pedidos, lienzo = [], LIENZO_POR_DEFECTO
        for i, ruta in enumerate(sorted((proyecto / "compositions").glob("*.html"))):
            texto = ruta.read_text(encoding="utf-8")
            if i == 0:
                lienzo = (int(_numero(texto, "data-width", 1080)),
                          int(_numero(texto, "data-height", 1920)))
            pedidos.append((ruta.stem, max(_numero(texto, "data-duration", 0) - REPOSO, 0.0)))
    if not pedidos:
        raise ErrorDeMedida("el proyecto no trae ningún gráfico")
    return pedidos, lienzo


def recolectar(proyecto, lienzo, pedidos, tiempo=180):
    """Corre `cajas.mjs` con el navegador que da el motor y devuelve su lista `graficos`."""
    entorno = {**os.environ, **MOTOR_ENTORNO}
    motor = subprocess.run(["node", str(MOTOR), "browser", "path"], capture_output=True,
                           text=True, encoding="utf-8", errors="replace", env=entorno,
                           timeout=120)
    lineas = [l.strip() for l in (motor.stdout or "").splitlines() if l.strip()]
    if motor.returncode != 0 or not lineas:
        raise ErrorDeMedida("el motor no da la ruta del navegador")
    args = ["node", str(CAJAS), str(proyecto), lineas[-1], f"{lienzo[0]}x{lienzo[1]}"]
    args += [f"{i}={t:.3f}" for i, t in pedidos]
    try:
        r = subprocess.run(args, capture_output=True, text=True, encoding="utf-8",
                           errors="replace", env=entorno, timeout=tiempo)
    except subprocess.TimeoutExpired:
        raise ErrorDeMedida("cajas.mjs pasó el tiempo máximo")
    if r.returncode != 0:
        raise ErrorDeMedida(f"cajas.mjs salió con código {r.returncode}")
    try:
        return json.loads(r.stdout)["graficos"]
    except (ValueError, KeyError, TypeError):
        raise ErrorDeMedida("cajas.mjs no devolvió un JSON de gráficos")


_DE_FABRICA = recolectar


def _porciento(franja):
    return f"{franja * 100:.1f}".replace(".", ",")


def revisar(proyecto, salida=None, recolectar=None):
    """Mide todos los gráficos del proyecto. Devuelve 0, 1 o 2."""
    proyecto = Path(proyecto)
    try:
        pedidos, lienzo = _pedido(proyecto)
        datos = (recolectar or _DE_FABRICA)(proyecto, lienzo, pedidos)
    except ErrorDeMedida as exc:
        print(f"ERROR: {exc}", flush=True)
        return 2
    por_id = {str(d.get("id")): d for d in datos}
    graficos, fallas = [], 0
    for id, t in pedidos:
        d = por_id.get(id) or {"t": t, "error": "no se midió", "bloques": [], "contenido": []}
        if d.get("error"):
            print(f"{id}: NO SE PUDO MEDIR: {d['error']}", flush=True)
            fallas += 1
            graficos.append({"id": id, "t": d.get("t", t), "ok": False,
                             "error": d["error"], "bloques": []})
            continue
        bloques = medir_grafico(d, lienzo)
        malos = [b for b in bloques if not b["ok"]]
        if not bloques:
            print(f"{id}: OK (sin bloques)", flush=True)
        elif not malos:
            print(f"{id}: OK ({len(bloques)} bloques; el más vacío, {bloques[0]['nombre']}, "
                  f"{_porciento(bloques[0]['franja'])} %)", flush=True)
        for b in malos:
            ancho = b["caja"]["x1"] - b["caja"]["x0"]
            alto = b["caja"]["y1"] - b["caja"]["y0"]
            por_alto = b["vacio_alto_px"] * ancho >= b["vacio_ancho_px"] * alto
            vacio = b["vacio_alto_px"] if por_alto else b["vacio_ancho_px"]
            lado = alto if por_alto else ancho
            print(f"{id}: FALLA {b['nombre']} ({ancho}×{alto} px) está medio vacío: {vacio} "
                  f"de sus {lado} px de {'alto' if por_alto else 'ancho'} no tienen nada "
                  f"adentro, {_porciento(b['franja'])} % del lienzo (máximo 15 %). Un bloque "
                  "mide lo que mide su contenido más su aire: achicar el bloque hasta lo que "
                  "tiene adentro, o agrandar los dibujos y las letras hasta llenarlo. No se "
                  "arregla con otro bloque, una banda ni una línea de relleno.", flush=True)
        if malos:
            fallas += 1
        graficos.append({"id": id, "t": d.get("t", t), "ok": not malos,
                         "error": None, "bloques": bloques})
    if fallas:
        print(f"FALLA {fallas} de {len(pedidos)} gráficos", flush=True)
    else:
        print(f"OK {len(pedidos)} gráficos: ningún bloque medio vacío", flush=True)
    if salida:
        Path(salida).write_text(json.dumps(
            {"ok": not fallas, "maximo": FRANJA_MAX, "graficos": graficos},
            ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return 1 if fallas else 0


def main(argv=None):
    ap = argparse.ArgumentParser(description="¿Algún bloque de un gráfico queda medio vacío?")
    ap.add_argument("proyecto")
    ap.add_argument("--salida")
    args = ap.parse_args(argv)
    return revisar(args.proyecto, args.salida)


if __name__ == "__main__":
    sys.exit(main())
