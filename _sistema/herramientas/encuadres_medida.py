"""La parte pura de `encuadres.py` (S-100): las tomas de un material y, sobre cuadros ya
medidos, las personas de una toma, dónde está cada una y quién mueve la boca. No abre el
video: se prueba con cuadros armados a mano."""

import statistics

# cuánto puede saltar el centro x de una persona, borde que no parte, toma corta,
# presencia mínima, cuadros mínimos de boca, ventana mínima
SALTO, BORDE, MIN_TOMA, MIN_PRESENCIA, MIN_CUADROS, MIN_VENTANA = .25, .15, .3, .3, 5, .5


def tomas(unidades, cortes):
    """Las unidades partidas en los cortes de plano; una toma corta se une a la vecina."""
    cortes = sorted(float(c) for c in cortes)
    salida = []
    for u in unidades:
        desde, hasta = float(u["desde"]), float(u["hasta"])
        bordes = [desde] + [c for c in cortes if desde + BORDE < c < hasta - BORDE] + [hasta]
        trozos = []
        for a, b in zip(bordes, bordes[1:]):
            corto = b - a < MIN_TOMA or (trozos and trozos[-1][1] - trozos[-1][0] < MIN_TOMA)
            if trozos and corto:
                trozos[-1][1] = b
            elif b > a:
                trozos.append([a, b])
        plano = min(int(u["n"]), len(cortes) + 1)
        for a, b in trozos:
            salida.append({"n": len(salida) + 1, "unidad": u["n"], "plano": plano,
                           "desde": round(a, 3), "hasta": round(b, 3)})
    return salida


def _pct(valores, p):
    orden = sorted(valores)
    return orden[min(len(orden) - 1, int(round(p * (len(orden) - 1))))]


def _mov(pares):
    """Desviación de las diferencias de boca entre los pares de cuadros seguidos de la
    persona donde los dos tienen dato, de todos los tramos: un cuadro con `boca` null (o
    uno que no está) no entra en ninguna diferencia, pero tampoco tira el resto. None si
    quedan menos de MIN_CUADROS - 1 diferencias."""
    dif = [b - a for (i1, a), (i2, b) in zip(pares, pares[1:])
           if i2 == i1 + 1 and a is not None and b is not None]
    return statistics.pstdev(dif) if len(dif) >= MIN_CUADROS - 1 else None


def seguir(cuadros, ancho_raw):
    """Las personas de una toma, de izquierda a derecha, con su x, su cara y su boca."""
    gente = []
    for indice, cuadro in enumerate(cuadros):
        usadas = set()
        for cara in sorted(cuadro["caras"], key=lambda c: c["x"]):
            cerca = [i for i, p in enumerate(gente)
                     if i not in usadas and abs(cara["x"] - p["_x"]) < SALTO * ancho_raw]
            elegida = min(cerca, key=lambda i: abs(cara["x"] - gente[i]["_x"])) if cerca else None
            if elegida is None:
                gente.append({"_x": 0.0, "_filas": []})
                elegida = len(gente) - 1
            gente[elegida]["_x"] = cara["x"]
            gente[elegida]["_filas"].append((indice, cara))
            usadas.add(elegida)
    salida = []
    for persona in gente:
        filas = persona["_filas"]
        if len(filas) < MIN_PRESENCIA * len(cuadros):
            continue
        caras, x = [c for _, c in filas], [c["x"] for _, c in filas]
        p05, p50, p95 = (_pct(x, q) for q in (0.05, 0.5, 0.95))
        salida.append({
            "presencia": round(len(filas) / len(cuadros), 3),
            "x": [[cuadros[i]["t"], c["x"]] for i, c in filas],
            "x_p05": p05, "x_p50": p50, "x_p95": p95,
            "ancho_p50": _pct([c["x1"] - c["x0"] for c in caras], 0.5),
            "alto_p50": _pct([c["alto"] for c in caras], 0.5),
            "ojos_y_p50": _pct([c["ojos_y"] for c in caras], 0.5),
            "y0_p50": _pct([c["y0"] for c in caras], 0.5),
            "boca_mov": _mov([(i, c["boca"]) for i, c in filas]), "_filas": filas})
    salida.sort(key=lambda p: p["x_p50"])
    for i, persona in enumerate(salida):
        persona["id"] = f"p{i + 1}"
    return salida


def votos(cuadros, personas):
    """Por ventana de 1 s, quién mueve más la boca; empate o una sola persona: nadie."""
    if not cuadros or not personas:
        return {"ventanas": 0}
    ventanas = {}
    for i, cuadro in enumerate(cuadros):
        ventanas.setdefault(int(cuadro["t"] - cuadros[0]["t"]), []).append(i)
    cuenta, contadas = {p["id"]: 0 for p in personas}, 0
    for clave in sorted(ventanas):
        indices = ventanas[clave]
        if cuadros[indices[-1]]["t"] - cuadros[indices[0]]["t"] < MIN_VENTANA:
            continue
        dentro, movido = set(indices), {}
        for persona in personas:
            pares = [(i, c["boca"]) for i, c in persona["_filas"] if i in dentro]
            mov = _mov(pares)
            if len(pares) > 1 and mov is not None:
                movido[persona["id"]] = mov
        contadas += 1
        orden = sorted(movido.values(), reverse=True)
        if len(orden) > 1 and orden[0] > orden[1]:
            cuenta[max(movido, key=movido.get)] += 1
    return {**cuenta, "ventanas": contadas}
