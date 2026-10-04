"""critica.py (S-075): la compuerta de las vueltas de crítica de los gráficos.

No opina sobre la crítica: comprueba que esté bien hecha (cada nota con su evidencia, los
topes que fijan los hallazgos medidos, los arreglos de la vuelta anterior comprobados) y
dice si se sigue, si falta otra vuelta o si se llegó al máximo.

Uso:  python critica.py <critica.json> [--min 3] [--max 5]
"""

import argparse
import json
import re
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

CRITERIOS = ["idea", "legibilidad", "movimiento", "ritmo", "look",
             "sincronia", "composicion", "terminacion"]
# tipo de hallazgo en metricas.json -> (criterio que topea, tope de nota)
TOPES = {"fundido": ("movimiento", 6), "tarde": ("sincronia", 6),
         "sin_cambio": ("sincronia", 6), "quieto": ("ritmo", 7)}
REF_GRAFICO = re.compile(r"g\d+")
REF_SEGUNDO = re.compile(r"\d+[.,]\d+\s*s")
LARGO_EVIDENCIA = 20
MAX_PROBLEMAS = 3


def nota_de(notas, criterio):
    """La nota entera del criterio, o None si falta o no es un entero válido."""
    n = notas.get(criterio) if isinstance(notas, dict) else None
    v = n.get("nota") if isinstance(n, dict) else None
    return v if isinstance(v, int) and not isinstance(v, bool) else None


def revisa_notas(v, base, errores):
    n, notas = v.get("n"), v.get("notas")
    if not isinstance(notas, dict):
        errores.append(f"vuelta {n}: falta la tabla de notas de los 8 criterios")
        return
    for c in CRITERIOS:
        if c not in notas:
            errores.append(f"vuelta {n}: falta el criterio {c}")
    for c in notas:
        if c not in CRITERIOS:
            errores.append(f"vuelta {n}: sobra el criterio {c}")
    for c in CRITERIOS:
        par = notas.get(c)
        if not isinstance(par, dict):
            continue
        nota, ev = par.get("nota"), par.get("evidencia")
        if not isinstance(nota, int) or isinstance(nota, bool) or not 1 <= nota <= 10:
            errores.append(f"vuelta {n}: criterio {c}: la nota {nota!r} no es un entero "
                           f"de 1 a 10")
        if not isinstance(ev, str) or len(ev) < LARGO_EVIDENCIA:
            errores.append(f"vuelta {n}: criterio {c}: falta la evidencia (dónde se ve, "
                           f"{LARGO_EVIDENCIA} caracteres o más)")
        elif not (REF_GRAFICO.search(ev) or REF_SEGUNDO.search(ev)
                  or any(t and (base / t).is_file() for t in re.split(r"[\s,;()\[\]]+", ev))):
            errores.append(f"vuelta {n}: criterio {c}: la evidencia no nombra un gráfico, "
                           f"un segundo ni un archivo")


def lee_hallazgos(v, base, errores):
    n, rev = v.get("n"), v.get("revisado")
    if not isinstance(rev, str) or not rev.strip():
        errores.append(f"vuelta {n}: falta revisado, la carpeta de lo que se miró")
        return []
    met = base / rev / "metricas.json"
    if not (base / rev).is_dir() or not met.is_file():
        errores.append(f"vuelta {n}: revisado {rev}: no existe o no trae metricas.json")
        return []
    try:
        datos = json.loads(met.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, UnicodeDecodeError, OSError):
        errores.append(f"vuelta {n}: revisado {rev}: metricas.json no es JSON válido")
        return []
    h = datos.get("hallazgos") if isinstance(datos, dict) else None
    if not isinstance(h, list):
        errores.append(f"vuelta {n}: revisado {rev}: metricas.json no trae hallazgos")
        return []
    return h


def revisa_topes(v, hallazgos, errores):
    n, notas = v.get("n"), v.get("notas")
    for tipo, (criterio, tope) in TOPES.items():
        malos = [h for h in hallazgos if isinstance(h, dict) and h.get("tipo") == tipo]
        nota = nota_de(notas, criterio)
        if malos and nota is not None and nota > tope:
            quienes = ", ".join(f"{h.get('grafico')} golpe {h.get('golpe')}" for h in malos)
            errores.append(f"vuelta {n}: la nota {nota} de {criterio} supera el tope "
                           f"{tope}: hay {len(malos)} hallazgos {tipo} ({quienes})")


def revisa_problemas(v, errores):
    """Devuelve los problemas de la vuelta (los que la siguiente tiene que arreglar)."""
    n, notas = v.get("n"), v.get("notas")
    problemas = v.get("problemas", [])
    if not isinstance(problemas, list):
        errores.append(f"vuelta {n}: problemas no es una lista")
        return []
    bajas = [c for c in CRITERIOS if (nota_de(notas, c) or 8) < 8]
    if bajas and not 1 <= len(problemas) <= MAX_PROBLEMAS:
        errores.append(f"vuelta {n}: con las notas {', '.join(bajas)} bajo 8 hacen falta "
                       f"de 1 a {MAX_PROBLEMAS} problemas (hay {len(problemas)})")
    elif len(problemas) > MAX_PROBLEMAS:
        errores.append(f"vuelta {n}: hay {len(problemas)} problemas; se anotan hasta "
                       f"{MAX_PROBLEMAS} por vuelta")
    for i, p in enumerate(problemas, 1):
        if not isinstance(p, dict) or not p.get("grafico") or not p.get("que") \
                or not p.get("causa"):
            errores.append(f"vuelta {n}: problema {i}: le falta grafico, que o causa")
    return problemas


def revisa_arreglos(v, previos, base, errores):
    n, arreglos = v.get("n"), v.get("arreglos", [])
    if not isinstance(arreglos, list):
        errores.append(f"vuelta {n}: arreglos no es una lista")
        return
    if n == 1:
        if arreglos:
            errores.append("vuelta 1: arreglos: no van en la primera vuelta")
        return
    if not arreglos:
        if previos:
            errores.append(f"vuelta {n}: arreglos: la vuelta anterior anotó {len(previos)} "
                           f"problemas y no hay ninguno")
        return
    vistos = []
    for a in arreglos:
        p = a.get("problema") if isinstance(a, dict) else None
        if not isinstance(p, int) or isinstance(p, bool):
            errores.append(f"vuelta {n}: arreglos: uno no dice a qué problema responde")
            continue
        vistos.append(p)
        if not a.get("que"):
            errores.append(f"vuelta {n}: arreglos: al arreglo {p} le falta qué se cambió")
        comp = a.get("comprobado")
        if not isinstance(comp, str) or not (base / comp).is_file():
            errores.append(f"vuelta {n}: arreglos: el comprobado del arreglo {p} ({comp}) "
                           f"no existe")
    esperados = list(range(1, len(previos) + 1))
    if sorted(vistos) != esperados:
        errores.append(f"vuelta {n}: arreglos: van los problemas {sorted(vistos)} y la "
                       f"vuelta anterior anotó {esperados}")


def main():
    ap = argparse.ArgumentParser(description="Comprueba las vueltas de crítica de los "
                                             "gráficos de un video y da el veredicto.")
    ap.add_argument("critica", help="critica.json con las vueltas")
    ap.add_argument("--min", type=int, default=3, help="vueltas que pide SIGUE")
    ap.add_argument("--max", type=int, default=5, help="vueltas que pide TOPE")
    args = ap.parse_args()

    ruta = Path(args.critica)
    base = ruta.parent
    if not ruta.is_file():
        print(f"{ruta.name} no existe: {ruta}")
        return 2
    try:
        datos = json.loads(ruta.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, UnicodeDecodeError, OSError):
        print(f"{ruta.name} no es JSON válido: {ruta}")
        return 2
    vueltas = datos.get("vueltas") if isinstance(datos, dict) else None
    if not isinstance(vueltas, list) or not vueltas:
        print(f"{ruta.name} no trae vueltas con al menos una")
        return 2

    errores = []
    for i, v in enumerate(vueltas, 1):
        if not isinstance(v, dict) or v.get("n") != i:
            viene = v.get("n") if isinstance(v, dict) else v
            errores.append(f"vuelta {i}: las vueltas van 1, 2, 3... sin saltos "
                           f"(viene {viene!r})")
    previos = []
    for v in vueltas:
        if isinstance(v, dict):
            revisa_notas(v, base, errores)
            revisa_topes(v, lee_hallazgos(v, base, errores), errores)
            revisa_arreglos(v, previos, base, errores)
            previos = revisa_problemas(v, errores)
    if errores:
        for e in errores:
            print(e)
        return 2

    for v in vueltas:
        pares = ", ".join(f"{c} {nota_de(v.get('notas'), c)}" for c in CRITERIOS)
        print(f"vuelta {v.get('n')}: {pares}")
    ult = vueltas[-1]
    notas = ult.get("notas")
    bajo8 = [(c, nota_de(notas, c)) for c in CRITERIOS if (nota_de(notas, c) or 8) < 8]
    total = len(vueltas)
    quedan = ", ".join(f"{c} {n}" for c, n in bajo8)
    if total >= args.min and not bajo8:
        print(f"SIGUE: {total} vueltas; las 8 notas en 8 o más.")
        return 0
    if total >= args.max and bajo8:
        print(f"TOPE: {total} vueltas; quedan bajo 8: {quedan}. Van a la parada de revisión.")
        return 0
    partes = []
    if total < args.min:
        partes.append(f"van {total} de {args.min} vueltas")
    if bajo8:
        partes.append(f"bajo 8: {quedan}")
    print("OTRA VUELTA: " + "; ".join(partes))
    return 1


if __name__ == "__main__":
    sys.exit(main())
