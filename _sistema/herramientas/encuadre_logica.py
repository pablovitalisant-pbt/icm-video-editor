"""La geometría del encuadre vertical (S-101): con lo que mide `encuadres.py`, qué modo le
toca a cada toma y qué ventana del raw va a cada lugar del lienzo de 1080 × 1920. Lógica
pura, sin FFmpeg ni MediaPipe: la usan la medición, la hoja de revisión y el render (S-102),
así la geometría tiene una sola fuente."""

LIENZO_ANCHO, LIENZO_ALTO = 1080, 1920
DOS_TERCIOS = 2 / 3      # votos sobre las ventanas que hacen ganadora a una persona
BOCA_VECES = 1.5         # veces que tiene que mover la boca sobre cada otra (con 1 ventana)
ALTO_CARA = 2.6          # veces el alto medido de la cara, en la ventana apilada
OJOS = 0.4               # dónde quedan los ojos dentro de la ventana apilada
MEDIA_VENTANA = 0.5      # rango de x (y segundos alrededor de `t`) que deja la ventana fija


def proponer(toma):
    """El modo de encuadre de una toma medida, la persona encuadrada y por qué."""
    personas = toma.get("personas") or []
    if not personas:
        return {"modo": "completo", "persona": None, "motivo": "nadie en cuadro"}
    if len(personas) == 1:
        return {"modo": "una", "persona": personas[0]["id"], "motivo": "una sola persona"}
    votos = toma.get("votos") or {}
    ventanas = votos.get("ventanas") or 0
    ganadora = max(personas, key=lambda p: votos.get(p["id"], 0))
    suyos = votos.get(ganadora["id"], 0)
    if ventanas >= 2:
        if suyos >= DOS_TERCIOS * ventanas:
            return {"modo": "habla", "persona": ganadora["id"],
                    "motivo": f"{ganadora['id']} gana {suyos} de {ventanas}"}
    elif _boca(ganadora) > 0 and all(_boca(ganadora) >= BOCA_VECES * _boca(o)
                                     for o in personas if o is not ganadora):
        return {"modo": "habla", "persona": ganadora["id"],
                "motivo": f"{ganadora['id']} mueve la boca {_boca(ganadora):.2f}"}
    return {"modo": "apilado", "persona": None, "motivo": f"sin ganador: {suyos} de {ventanas}"}


def ventanas(toma, modo, persona, ancho, alto, t=None):
    """Las ventanas del raw que van al lienzo: `{x, y, w, h}` en px del raw y `destino`
    (`{y, h}`) en px del lienzo."""
    if modo == "completo":
        return [_completo(ancho, alto)]
    if modo == "apilado":
        return _apilado(toma, ancho, alto)
    p = _persona(toma, persona)
    return [_una(p, ancho, alto, t)] if p else []


def ojos_lienzo(toma, modo, persona, ancho, alto):
    """Dónde quedan los ojos de la persona encuadrada, en px del lienzo (None en `completo`)."""
    if modo == "completo":
        return None
    v = (ventanas(toma, modo, persona, ancho, alto) or [None])[0]
    gente = toma.get("personas") or []
    p = _persona(toma, persona) if modo in ("una", "habla") else min(
        gente, key=lambda q: q["x_p50"], default=None)
    if not v or not p:
        return None
    return (p["ojos_y_p50"] - v["y"]) * v["destino"]["h"] / v["h"]


def se_sale(toma, modo, persona, ancho, alto):
    """True si, con la ventana fija de una sola persona, alguna cara medida se sale."""
    if modo not in ("una", "habla"):
        return False
    p = _persona(toma, persona)
    if not p:
        return False
    w = _ancho_ventana(alto)
    if p["x_p95"] - p["x_p05"] > MEDIA_VENTANA * w:
        return False                     # la ventana sigue a la persona: va con ella
    x, mitad = _dentro(p["x_p50"], w, ancho), p["ancho_p50"] / 2
    return any(centro - mitad < x or centro + mitad > x + w for _, centro in p["x"])


def _boca(persona):
    return persona.get("boca_mov") or 0.0


def _persona(toma, id_):
    return next((p for p in toma.get("personas") or [] if p["id"] == id_), None)


def _ancho_ventana(alto):
    """El ancho de la ventana de una sola persona: entero hacia abajo, nunca pasa de 9:16."""
    return int(alto * LIENZO_ANCHO / LIENZO_ALTO)


def _dentro(centro, tamano, total):
    """El borde de una ventana de `tamano` centrada en `centro`, sin salirse de `total`."""
    return min(max(round(centro - tamano / 2), 0), total - tamano)


def _centro(p, w, t):
    """Dónde se centra la ventana: el centro medido, o la media de ±0,5 s alrededor de `t`."""
    if t is None or p["x_p95"] - p["x_p05"] <= MEDIA_VENTANA * w:
        return p["x_p50"]
    cerca = [x for instante, x in p["x"] if abs(instante - t) <= MEDIA_VENTANA]
    return sum(cerca) / len(cerca) if cerca else p["x_p50"]


def _una(p, ancho, alto, t=None):
    w = _ancho_ventana(alto)
    return {"x": _dentro(_centro(p, w, t), w, ancho), "y": 0, "w": w, "h": alto,
            "destino": {"y": 0, "h": LIENZO_ALTO}}


def _completo(ancho, alto):
    """El raw entero, centrado en el lienzo (el fondo desenfocado lo hace el render)."""
    alto_destino = round(alto * LIENZO_ANCHO / ancho)
    return {"x": 0, "y": 0, "w": ancho, "h": alto,
            "destino": {"y": round((LIENZO_ALTO - alto_destino) / 2), "h": alto_destino}}


def _bandas(n):
    """Las bandas del lienzo de arriba abajo: alto 1920 / n y la última se lleva el resto."""
    banda = round(LIENZO_ALTO / n)
    return [(i * banda, banda if i < n - 1 else LIENZO_ALTO - banda * (n - 1))
            for i in range(n)]


def _apilado(toma, ancho, alto):
    """Una ventana por persona, de izquierda a derecha y de arriba abajo."""
    gente = sorted(toma.get("personas") or [], key=lambda p: p["x_p50"])
    salida = []
    for (y_destino, banda), p in zip(_bandas(len(gente)), gente):
        aspecto = LIENZO_ANCHO / banda
        h = min(alto, round(ALTO_CARA * p["alto_p50"]))
        w = round(h * aspecto)
        while w > ancho and h > 1:       # si no entra a lo ancho, se achica el alto
            h, w = h - 1, round((h - 1) * aspecto)
        salida.append({"x": _dentro(p["x_p50"], w, ancho),
                       "y": min(max(round(p["ojos_y_p50"] - OJOS * h), 0), alto - h),
                       "w": w, "h": h, "destino": {"y": y_destino, "h": banda}})
    return salida
