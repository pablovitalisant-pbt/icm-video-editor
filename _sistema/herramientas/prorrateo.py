"""El prorrateo de un plan de suscripción (S-149): qué % de su ventana de límite usó la corrida de
un video y cuánto costó eso. Lo llama `costo.py`; la ventana y los mensajes vienen de S-147 y S-148.
Como módulo: prorrateo_de(plan, mensajes, declarado, planes, otras, compartidas, avisos) -> dict."""

MINUTOS_MES = 43830                    # un mes de 30,44 días: la base del prorrateo


class ErrorProrrateo(Exception):
    """Un `--limite` que no se puede usar."""


def pct_del_registro(con_pct, plan, avisos):
    """El % usado: se suman las subidas de `limite_pct` entre un mensaje y el siguiente. Si el
    límite se reinició, la subida de ese paso es el `limite_pct` del segundo (lo del reinicio)."""
    pct = 0.0
    for antes, ahora in zip(con_pct, con_pct[1:]):
        if ahora.get("limite_reinicio") != antes.get("limite_reinicio"):
            pct += ahora["limite_pct"]
            avisos.append(f"el límite de {plan} se reinició durante la corrida")
        elif ahora["limite_pct"] >= antes["limite_pct"]:
            pct += ahora["limite_pct"] - antes["limite_pct"]
        else:
            avisos.append(f"el % de {plan} bajó sin reinicio")
    return pct


def prorrateo_de(plan, mensajes, declarado, planes, otras, compartidas, avisos):
    """El % de la ventana del plan que usó la corrida y lo que costó, o `sin_dato` si no hay %."""
    con_pct = [m for m in mensajes if m["_plan"] == plan and m.get("limite_pct") is not None]
    usd_mes = (planes.get(plan) or {}).get("usd_mes") or 0
    pct, ventana, fuente = None, None, "sin_dato"
    if con_pct:                                        # (a) los % que trae el propio registro
        fuente, pct = "registro", pct_del_registro(con_pct, plan, avisos)
        con_ventana = [m for m in con_pct if m.get("limite_ventana_min")]
        ventana = con_ventana[-1]["limite_ventana_min"] if con_ventana else None
    elif declarado.get("plan") == plan:                # (b) lo declarado con `--limite`
        if plan not in planes:
            raise ErrorProrrateo(f"plan desconocido: {plan}")
        try:
            antes, despues = float(declarado.get("antes") or 0), float(declarado.get("despues") or 0)
        except ValueError as exc:
            raise ErrorProrrateo(f"--limite: antes y despues tienen que ser números: {exc}")
        if despues < antes:
            raise ErrorProrrateo(f"--limite: despues ({despues:g}) es menor que antes ({antes:g})")
        fuente, pct = "declarado", despues - antes
    ventana = ventana or (planes.get(plan) or {}).get("ventana_min")
    compartido = bool(con_pct) and (otras > 0 or bool(compartidas))
    if compartido and otras > 0:
        avisos.append(f"el % de {plan} incluye otras sesiones que corrieron en la misma ventana:"
                      " el prorrateo es un máximo")
    usd = None if pct is None or not ventana else usd_mes * (pct / 100) * (ventana / MINUTOS_MES)
    return {"fuente": fuente if usd is not None else "sin_dato", "pct_usado": pct,
            "ventana_min": ventana, "usd_mes": usd_mes, "usd": usd, "compartido": compartido}
