"""critica.py (S-085, S-088): la compuerta de las vueltas de crítica de los gráficos.

Las notas las pone el lector, en un archivo por vuelta (`<revisado>/lector.json`); esta
herramienta comprueba la forma de los dos archivos, calcula la nota que vale de cada
criterio (la del lector, bajada a los topes de las fallas vistas, de los hallazgos medidos
y de los problemas que siguen) y da el veredicto. Nadie corrige una nota a mano; esta
herramienta no escribe nada.

En una vuelta medida con las reglas nuevas (`reglas` en `metricas.json`), además, una nota
bajo 8 tiene que apoyarse en algo visto, el `donde` de una falla vista tiene que nombrar un
archivo de la vuelta, y la falla 17 tiene que mostrar la tira de dos gráficos distintos.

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
TOPES_HALLAZGO = {"fundido": ("movimiento", 6), "tarde": ("sincronia", 6),
                  "sin_cambio": ("sincronia", 6), "quieto": ("ritmo", 7),
                  "vacio": ("composicion", 7)}
# número de falla conocida -> (criterio que topea, tope de nota)
TOPES_FALLA = {1: ("sincronia", 6), 2: ("movimiento", 6), 3: ("sincronia", 7),
               4: ("composicion", 7), 5: ("ritmo", 7), 6: ("terminacion", 7),
               7: ("idea", 7), 8: ("idea", 6), 9: ("composicion", 7),
               10: ("composicion", 7), 11: ("terminacion", 7), 12: ("movimiento", 7),
               13: ("ritmo", 7), 14: ("composicion", 7), 15: ("look", 7),
               16: ("terminacion", 7), 17: ("ritmo", 7), 18: ("legibilidad", 6),
               19: ("movimiento", 7), 20: ("look", 6)}
FALLAS_VALIDAS = {str(i) for i in range(1, 21)}
REF_GRAFICO = re.compile(r"g\d+")
REF_SEGUNDO = re.compile(r"\d+[.,]\d+\s*s")
LARGO_EVIDENCIA, LARGO_DONDE, MAX_PROBLEMAS = 20, 10, 3


def lee_json(ruta):
    """El contenido del archivo, o None si no se puede leer o no es JSON."""
    try:
        return json.loads(ruta.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, UnicodeDecodeError, OSError):
        return None


def nota_de(notas, c):
    """La nota entera del criterio, o None si falta o no es un entero válido."""
    n = notas.get(c) if isinstance(notas, dict) else None
    v = n.get("nota") if isinstance(n, dict) else None
    return v if isinstance(v, int) and not isinstance(v, bool) else None


def es_nueva(datos):
    """Una vuelta es nueva si su metricas.json trae `reglas` con un entero de 2 o más."""
    r = datos.get("reglas") if isinstance(datos, dict) else None
    return isinstance(r, int) and not isinstance(r, bool) and r >= 2


def trozos(donde):
    """El donde partido por espacios, comas, punto y coma, dos puntos, paréntesis y
    corchetes; sin los trozos vacíos y sin el punto final de cada uno."""
    return [t[:-1] if t.endswith(".") else t
            for t in re.split(r"[\s,;:()\[\]]+", donde) if t]


def archivo_de(trozo, rev, base):
    """El trozo como archivo de la vuelta que existe (`<rev>/<nombre>` o `<nombre>` solo),
    o None. La barra puede venir con `/` o con `\\`."""
    nombre = trozo.replace("\\", "/")
    prefijo = rev.replace("\\", "/") + "/"
    if nombre.startswith(prefijo):
        nombre = nombre[len(prefijo):]
    return nombre if nombre and (base / rev / nombre).is_file() else None


def revisa_reglas_nuevas(n, archivo, lector, rev, datos, base, prev, hallazgos, errores):
    """S-088, en una vuelta nueva: cada nota del lector bajo 8 se apoya en una falla vista
    de ese criterio, en un hallazgo medido que lo topea o en un problema que sigue; el
    donde de una falla vista nombra un archivo de la vuelta; y la falla 17 nombra la tira
    de un golpe de cada uno de los dos gráficos que repiten."""
    fallas = lector.get("fallas") or {}
    apoyos = set()
    for k, f in (fallas.items() if isinstance(fallas, dict) else ()):
        if isinstance(f, dict) and f.get("se_ve") is True and k in FALLAS_VALIDAS:
            apoyos.add(TOPES_FALLA[int(k)][0])
    for tipo, (crit, _) in TOPES_HALLAZGO.items():
        if any(isinstance(h, dict) and h.get("tipo") == tipo for h in hallazgos):
            apoyos.add(crit)
    for a in lector.get("anteriores") or []:
        if not (isinstance(a, dict) and a.get("sigue") is True):
            continue
        i = a.get("problema")
        if isinstance(i, int) and not isinstance(i, bool) and 1 <= i <= len(prev[1]):
            p = prev[1][i - 1]
            if isinstance(p, dict) and p.get("criterio") in CRITERIOS:
                apoyos.add(p["criterio"])
    for c in CRITERIOS:
        x = nota_de(lector.get("notas"), c)
        if x is None or x >= 8 or c in apoyos:
            continue
        lista = ", ".join(str(k) for k in sorted(k for k, (cr, _) in TOPES_FALLA.items()
                                                if cr == c))
        errores.append(f"vuelta {n}: {archivo}: criterio {c}: la nota {x} es menor que 8 y "
                       f"no hay ninguna falla vista de ese criterio (fallas {lista}): se "
                       f"marca la falla que se ve o la nota es 8 o más")

    tiras = {}
    for g in datos.get("graficos") or []:
        for go in (g.get("golpes") or []) if isinstance(g, dict) else []:
            t = go.get("tira") if isinstance(go, dict) else None
            if isinstance(t, str) and t:
                tiras.setdefault(t, g.get("id"))
    for k in sorted(FALLAS_VALIDAS, key=int):
        f = fallas.get(k) if isinstance(fallas, dict) else None
        if not (isinstance(f, dict) and f.get("se_ve") is True
                and isinstance(f.get("donde"), str)):
            continue
        nombres = [a for a in (archivo_de(t, rev, base) for t in trozos(f["donde"])) if a]
        if k == "17":
            if len({tiras[a] for a in nombres if a in tiras}) < 2:
                errores.append(
                    f"vuelta {n}: {archivo}: la falla 17: el donde tiene que nombrar la "
                    f"tira de un golpe de cada uno de los dos gráficos que repiten (dos "
                    f"gráficos distintos, {rev}/<grafico>-g<n>.jpg)")
        elif not nombres:
            errores.append(
                f"vuelta {n}: {archivo}: la falla {k}: el donde no nombra ningún archivo "
                f"de esta vuelta que exista ({rev}/<grafico>-g<n>.jpg, "
                f"{rev}/telefono.jpg...)")


def revisa_notas(n, archivo, notas, base, errores):
    if not isinstance(notas, dict):
        errores.append(f"vuelta {n}: {archivo}: falta la tabla de notas de los 8 criterios")
        return
    for c in CRITERIOS:
        if c not in notas:
            errores.append(f"vuelta {n}: {archivo}: falta el criterio {c}")
    for c in notas:
        if c not in CRITERIOS:
            errores.append(f"vuelta {n}: {archivo}: sobra el criterio {c}")
    for c in CRITERIOS:
        par = notas.get(c)
        if not isinstance(par, dict):
            continue
        nota, ev = par.get("nota"), par.get("evidencia")
        if not isinstance(nota, int) or isinstance(nota, bool) or not 1 <= nota <= 10:
            errores.append(f"vuelta {n}: {archivo}: criterio {c}: la nota {nota!r} no es un entero de 1 a 10")
        if not isinstance(ev, str) or len(ev) < LARGO_EVIDENCIA:
            errores.append(f"vuelta {n}: {archivo}: criterio {c}: falta la evidencia (dónde se ve, {LARGO_EVIDENCIA} caracteres o más)")
        elif not (REF_GRAFICO.search(ev) or REF_SEGUNDO.search(ev)
                  or any(t and (base / t).is_file() for t in re.split(r"[\s,;()\[\]]+", ev))):
            errores.append(f"vuelta {n}: {archivo}: criterio {c}: la evidencia no nombra un gráfico, un segundo ni un archivo")


def revisa_fallas(n, archivo, fallas, errores):
    if not isinstance(fallas, dict):
        errores.append(f"vuelta {n}: {archivo}: falta la tabla de las 20 fallas")
        return
    for k in sorted(FALLAS_VALIDAS, key=int):
        f = fallas.get(k)
        if k not in fallas:
            errores.append(f"vuelta {n}: {archivo}: falta la falla {k}")
        elif not isinstance(f, dict):
            errores.append(f"vuelta {n}: {archivo}: la falla {k} no dice si se ve")
        elif not isinstance(f.get("se_ve"), bool):
            errores.append(f"vuelta {n}: {archivo}: la falla {k}: se_ve {f.get('se_ve')!r} no es true ni false")
        elif not isinstance(f.get("donde"), str) or len(f["donde"]) < LARGO_DONDE:
            errores.append(f"vuelta {n}: {archivo}: la falla {k}: falta el donde "
                           f"(dónde se miró para descartarla, {LARGO_DONDE} caracteres o más)")
    for k in fallas:
        if k not in FALLAS_VALIDAS:
            errores.append(f"vuelta {n}: {archivo}: sobra la falla {k}")


def revisa_problemas_forma(n, archivo, problemas, errores):
    """Comprueba cada problema; cuántos hay se mira con las notas que valen ya calculadas."""
    if not isinstance(problemas, list):
        errores.append(f"vuelta {n}: {archivo}: problemas no es una lista")
        return []
    for i, p in enumerate(problemas, 1):
        if not isinstance(p, dict) or not p.get("grafico") or not p.get("que") or not p.get("causa"):
            errores.append(f"vuelta {n}: {archivo}: problema {i}: le falta grafico, que o causa")
        elif p.get("criterio") not in CRITERIOS:
            errores.append(f"vuelta {n}: {archivo}: problema {i}: criterio {p.get('criterio')!r} no es de los ocho")
    return problemas


def cubre(n, archivo, lista, previos, errores):
    """La lista cubre exactamente los problemas 1..k de la vuelta anterior."""
    vistos = [a.get("problema") for a in lista if isinstance(a, dict)]
    vistos = [p for p in vistos if isinstance(p, int) and not isinstance(p, bool)]
    if len(vistos) != len(lista):
        errores.append(f"vuelta {n}: {archivo}: uno no dice a qué problema responde")
    esperados = list(range(1, len(previos) + 1))
    if sorted(vistos) != esperados:
        errores.append(f"vuelta {n}: {archivo}: van los problemas {sorted(vistos)} y la vuelta anterior anotó {esperados}")


def revisa_anteriores(n, archivo, anteriores, previos, base, errores):
    if anteriores is None:
        anteriores = []
    if not isinstance(anteriores, list):
        errores.append(f"vuelta {n}: {archivo}: anteriores no es una lista")
        return
    if n == 1:
        if anteriores:
            errores.append(f"vuelta {n}: {archivo}: no van en la primera vuelta")
        return
    for a in anteriores:
        if not isinstance(a, dict):
            errores.append(f"vuelta {n}: {archivo}: uno no es un objeto")
            continue
        p, donde = a.get("problema"), a.get("donde")
        if not isinstance(a.get("sigue"), bool):
            errores.append(f"vuelta {n}: {archivo}: el problema {p}: sigue {a.get('sigue')!r} no es true ni false")
        if not isinstance(donde, str) or not (base / donde).is_file():
            errores.append(f"vuelta {n}: {archivo}: el donde del problema {p} ({donde}) no existe")
    cubre(n, archivo, anteriores, previos, errores)


def revisa_arreglos(n, arreglos, previos, errores):
    if arreglos is None:
        arreglos = []
    if not isinstance(arreglos, list):
        errores.append(f"vuelta {n}: critica.json: arreglos no es una lista")
        return
    if n == 1:
        if arreglos:
            errores.append(f"vuelta {n}: critica.json: arreglos: no van en la primera vuelta")
        return
    for a in arreglos:
        if isinstance(a, dict) and not a.get("que"):
            errores.append(f"vuelta {n}: critica.json: arreglos: al arreglo {a.get('problema')} le falta qué se cambió")
    cubre(n, "critica.json: arreglos", arreglos, previos, errores)


def nota_que_vale(criterio, lector, hallazgos, anteriores, prev):
    """(nota que vale, texto del tope que la dejó más abajo o None)."""
    nota = nota_de(lector.get("notas"), criterio)
    if nota is None:
        return None, None
    topes = []                      # (valor, texto)
    fallas = lector.get("fallas")
    if isinstance(fallas, dict):
        for k, f in fallas.items():
            if isinstance(f, dict) and f.get("se_ve") is True:
                crit, tope = TOPES_FALLA.get(int(k) if k in FALLAS_VALIDAS else 0, (None, 0))
                if crit == criterio:
                    topes.append((tope, f"falla {k}"))
    for tipo, (crit, tope) in TOPES_HALLAZGO.items():
        malos = [h for h in hallazgos if isinstance(h, dict) and h.get("tipo") == tipo]
        if crit == criterio and malos:
            topes.append((tope, f"{len(malos)} hallazgo{'s' if len(malos) != 1 else ''} {tipo}"))
    for a in anteriores or []:
        if not (isinstance(a, dict) and a.get("sigue") is True):
            continue
        i = a.get("problema")
        if isinstance(i, int) and 1 <= i <= len(prev[1]):
            p = prev[1][i - 1]
            if isinstance(p, dict) and p.get("criterio") == criterio and prev[0].get(criterio) is not None:
                topes.append((prev[0][criterio], f"el problema {i} de la vuelta anterior sigue"))
    if not topes:
        return nota, None
    valor, texto = min(topes, key=lambda t: t[0])
    return (min(nota, valor), texto) if valor < nota else (nota, None)


def procesa_vuelta(n, v, base, errores, prev):
    """(notas que valen, problemas del lector, líneas de notas bajadas, si juzgó el mismo)."""
    if "notas" in v or "problemas" in v:
        errores.append(f"vuelta {n}: las notas y los problemas van en {v.get('revisado')}/lector.json, no en critica.json")
    rev = v.get("revisado")
    if not (isinstance(rev, str) and rev.strip()):
        errores.append(f"vuelta {n}: falta revisado, la carpeta de lo que se miró")
        return {}, [], [], False
    met, archivo = base / rev / "metricas.json", f"{rev}/lector.json"
    datos, hallazgos = (lee_json(met) if met.is_file() else None), []
    if not met.is_file():
        errores.append(f"vuelta {n}: revisado {rev}: no existe o no trae metricas.json")
    elif datos is None:
        errores.append(f"vuelta {n}: revisado {rev}: metricas.json no es JSON válido")
    elif not isinstance(datos.get("hallazgos"), list):
        errores.append(f"vuelta {n}: revisado {rev}: metricas.json no trae hallazgos")
    else:
        hallazgos = datos["hallazgos"]
    lr = base / rev / "lector.json"
    lector = lee_json(lr)
    if not lr.is_file():
        errores.append(f"vuelta {n}: falta {archivo} (lo escribe el lector)")
    elif lector is None:
        errores.append(f"vuelta {n}: {archivo}: no es JSON válido")
    elif not isinstance(lector, dict):
        errores.append(f"vuelta {n}: {archivo}: no es un objeto")
        lector = None
    revisa_arreglos(n, v.get("arreglos"), prev[1], errores)
    if lector is None:
        return {}, [], [], False
    if lector.get("quien") not in ("aparte", "mismo"):
        errores.append(f"vuelta {n}: {archivo}: quien {lector.get('quien')!r} no es aparte ni mismo")
    revisa_fallas(n, archivo, lector.get("fallas"), errores)
    revisa_notas(n, archivo, lector.get("notas"), base, errores)
    problemas = revisa_problemas_forma(n, archivo, lector.get("problemas"), errores)
    revisa_anteriores(n, f"{archivo}: anteriores", lector.get("anteriores"), prev[1], base, errores)
    if es_nueva(datos):
        revisa_reglas_nuevas(n, archivo, lector, rev, datos, base, prev, hallazgos, errores)

    efectivas, bajadas = {}, []
    if isinstance(lector.get("notas"), dict):
        for c in CRITERIOS:
            valor, motivo = nota_que_vale(c, lector, hallazgos, lector.get("anteriores"), prev)
            if valor is not None:
                efectivas[c] = valor
                if motivo:
                    bajadas.append(f"  {c}: {nota_de(lector['notas'], c)} → {valor} ({motivo})")
    if isinstance(lector.get("problemas"), list):
        bajas = [c for c in CRITERIOS if (efectivas.get(c) or 8) < 8]
        vistas = any(isinstance(f, dict) and f.get("se_ve") is True for f in (lector.get("fallas") or {}).values())
        if len(problemas) > MAX_PROBLEMAS:
            errores.append(f"vuelta {n}: {archivo}: hay {len(problemas)} problemas; se anotan hasta {MAX_PROBLEMAS} por vuelta")
        elif (bajas or vistas) and not problemas:
            errores.append(f"vuelta {n}: {archivo}: con notas bajo 8 o fallas vistas hacen falta de 1 a {MAX_PROBLEMAS} problemas")
    return efectivas, problemas, bajadas, lector.get("quien") == "mismo"


def main():
    ap = argparse.ArgumentParser(description="Comprueba las vueltas de crítica de los gráficos de un video y da el veredicto.")
    ap.add_argument("critica", help="critica.json con las vueltas")
    ap.add_argument("--min", type=int, default=3, help="vueltas que pide SIGUE")
    ap.add_argument("--max", type=int, default=5, help="vueltas que pide TOPE")
    args = ap.parse_args()

    ruta = Path(args.critica)
    base = ruta.parent
    if not ruta.is_file():
        print(f"{ruta.name} no existe: {ruta}")
        return 2
    datos = lee_json(ruta)
    if datos is None:
        print(f"{ruta.name} no es JSON válido: {ruta}")
        return 2
    vueltas = datos.get("vueltas") if isinstance(datos, dict) else None
    if not isinstance(vueltas, list) or not vueltas:
        print(f"{ruta.name} no trae vueltas con al menos una")
        return 2

    errores, salidas, prev = [], [], ({}, [])
    for i, v in enumerate(vueltas, 1):
        if not isinstance(v, dict) or v.get("n") != i:
            viene = v.get("n") if isinstance(v, dict) else v
            errores.append(f"vuelta {i}: las vueltas van 1, 2, 3... sin saltos (viene {viene!r})")
        else:
            ef, problemas, bajadas, mismo = procesa_vuelta(i, v, base, errores, prev)
            salidas.append((i, ef, bajadas, mismo))
            prev = (ef, problemas)
    if errores:
        for e in errores:
            print(e)
        return 2

    for i, ef, bajadas, mismo in salidas:
        print(f"vuelta {i}: " + ", ".join(f"{c} {ef.get(c)}" for c in CRITERIOS))
        for linea in bajadas:
            print(linea)
        if mismo:
            print(f"AVISO: la vuelta {i} la juzgó el mismo que corrige")
    ult, total = salidas[-1][1], len(vueltas)
    bajo8 = [(c, ult[c]) for c in CRITERIOS if (ult.get(c) or 8) < 8]
    quedan = ", ".join(f"{c} {n}" for c, n in bajo8)
    if total >= args.min and not bajo8:
        print(f"SIGUE: {total} vueltas; las 8 notas en 8 o más.")
        return 0
    if total >= args.max and bajo8:
        print(f"TOPE: {total} vueltas; quedan bajo 8: {quedan}. Van a la parada de revisión.")
        return 0
    partes = [f"van {total} de {args.min} vueltas"] if total < args.min else []
    if bajo8:
        partes.append(f"bajo 8: {quedan}")
    print("OTRA VUELTA: " + "; ".join(partes))
    return 1


if __name__ == "__main__":
    sys.exit(main())
