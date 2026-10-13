"""Cuánto costó editar un video (S-149): de la primera instrucción a la aprobación de B11, a precio
de API y lo que de verdad se pagó, por modelo y por etapa. La ventana y los mensajes salen de
`tiempos.json` (S-147) y `registros.py` (S-148); el prorrateo de los planes, de `prorrateo.py`.
Como programa: `costo.py videos\\<id> [opciones]` deja `videos\\<id>\\costo.json` (opciones: `--help`)."""

import argparse
import fnmatch
import json
import sys
from datetime import timezone
from pathlib import Path

from prorrateo import ErrorProrrateo, prorrateo_de
from registros import ErrorRegistros, instante, leer_registros

TOKENS = ("entrada", "cache_escritura_5m", "cache_escritura_1h", "cache_lectura", "salida")
DEFECTO = "_sistema/costos/costos.json"


class ErrorCosto(Exception):
    """Un uso o un archivo que no se puede leer."""


def opciones(argv):
    """Las opciones de la línea de comandos (S-149, contrato)."""
    ap = argparse.ArgumentParser(prog="costo.py", description=__doc__.splitlines()[0])
    ap.add_argument("carpeta", help="la carpeta del video, `videos\\<id>`")
    ap.add_argument("--costos", default=DEFECTO, help="los precios, las cuentas y los planes")
    ap.add_argument("--registro", action="append", help="una sesión del registro (se puede repetir)")
    ap.add_argument("--declarar", nargs="+", metavar="clave=valor", help="los tokens que declara"
                    " el agente: modelo, entrada, cache_lectura, cache_escritura, salida")
    ap.add_argument("--modelo", default="", help="con qué modelo estimar si no hay registro")
    ap.add_argument("--limite", nargs="+", metavar="clave=valor",
                    help="el %% del plan: plan, antes, despues")
    return ap.parse_args(argv)


def pares(valores):
    """Los `clave=valor` de una opción, a un diccionario."""
    return {clave: dato for clave, _, dato in (str(v).partition("=") for v in valores or [])}


def ventana_de(tiempos):
    """`desde` (el pedido) y `hasta` (la aprobación de B11, o el último fin anotado)."""
    etapas, aprobado = tiempos.get("etapas") or [], tiempos.get("aprobado")
    desde = tiempos.get("pedido") or (etapas[0].get("inicio") if etapas else None)
    hasta = aprobado or next((e["fin"] for e in reversed(etapas) if e.get("fin")), None)
    if not desde or not hasta:
        raise ErrorCosto("tiempos.json no tiene la ventana: falta el pedido o el fin de una etapa")
    return desde, hasta, bool(aprobado)


def usd_de(mensaje, precios, cuando):
    """El costo del mensaje (tokens × precio, × punta) y si fue en punta: `None` si no tiene precio."""
    tabla = precios.get(mensaje["modelo"])
    if tabla is None:
        return None, False
    punta, hora = tabla.get("punta") or {}, cuando.astimezone(timezone.utc)
    dias = punta.get("dias")
    en_punta = bool(punta.get("multiplicador")) and (dias is None or hora.weekday() in dias) and any(
        d <= hora.hour < h for d, h in punta.get("horas_utc") or [])
    factor = (punta.get("multiplicador") or 1) if en_punta else 1
    return (sum((mensaje.get(c) or 0) * (tabla.get(c) or 0) for c in TOKENS) / 1_000_000 * factor,
            factor > 1)


def preparar(mensajes, precios, cuentas):
    """Cada mensaje con su modelo de la tabla, su costo, si fue en punta y de qué cuenta es."""
    for m in mensajes:
        if m["modelo"] not in precios:               # el modelo de un mensaje se busca por su alias
            m["modelo"] = next((n for n, t in precios.items()
                                if m["modelo"] in (t.get("alias") or [])), m["modelo"])
        m["_cuando"] = instante(m["t"])
        m["_usd"], punta = usd_de(m, precios, m["_cuando"])
        m["_punta"] = False if m.get("_declarado") else punta     # lo declarado nunca va en punta
        m["_pago"], m["_plan"] = regla_de(m["modelo"], cuentas)


def agrupar(mensajes):
    """`por_modelo`: los tokens y el costo de cada modelo (None si su modelo no tiene precio)."""
    filas = {}
    for m in mensajes:
        f = filas.setdefault(m["modelo"], {"mensajes": 0, **dict.fromkeys(TOKENS, 0), "en_punta": 0,
                                           "pago": m["_pago"], "usd_api": 0.0, "_sin_precio": False})
        f["mensajes"], f["en_punta"] = f["mensajes"] + 1, f["en_punta"] + m["_punta"]
        for clave in TOKENS:
            f[clave] += m.get(clave) or 0
        f["_sin_precio"] = f["_sin_precio"] or m["_usd"] is None
        f["usd_api"] += m["_usd"] or 0
    for f in filas.values():
        f["usd_api"] = None if f.pop("_sin_precio") else f["usd_api"]
    return filas


def regla_de(modelo, cuentas):
    """Si ese modelo se paga por API o es de un plan, y de cuál: la primera regla que calza."""
    regla = next((r for r in cuentas if fnmatch.fnmatch(modelo, str(r.get("modelo")))), {})
    return regla.get("pago") or "api", regla.get("plan")


def suma(por_modelo, pago=None):
    """Lo que suman los modelos con precio (y, si se pide, solo los de ese tipo de pago)."""
    return sum(f["usd_api"] for f in por_modelo.values()
               if f["usd_api"] is not None and (pago is None or f["pago"] == pago))


def declarado_mensaje(dado, hasta):
    """El mensaje que arma lo declarado por el agente: en la hora `hasta` y sin punta."""
    return {"t": hasta, "modelo": dado.get("modelo") or "", "entrada": entero(dado.get("entrada")),
            "cache_escritura_5m": entero(dado.get("cache_escritura")), "cache_escritura_1h": 0,
            "cache_lectura": entero(dado.get("cache_lectura")), "salida": entero(dado.get("salida")),
            **dict.fromkeys(("limite_pct", "limite_ventana_min", "limite_reinicio")),
            "_declarado": True}


def entero(valor):
    """Un número de tokens, o 0 si no se entiende."""
    try:
        return int(float(valor))
    except (TypeError, ValueError):
        return 0


def por_etapa(etapas, mensajes):
    """Los mensajes de cada etapa de `tiempos.json`, en su orden; los sueltos, a `sin etapa`."""
    filas = {(e.get("etapa"), e.get("vuelta")): {"etapa": e.get("etapa"), "vuelta": e.get("vuelta"),
                                                "mensajes": 0, "usd_api": 0.0} for e in etapas}
    sueltos = {"etapa": "sin etapa", "vuelta": None, "mensajes": 0, "usd_api": 0.0}
    for m in mensajes:
        destino = next((filas[(e.get("etapa"), e.get("vuelta"))] for e in etapas
                        if e.get("inicio") and instante(e["inicio"]) <= m["_cuando"]
                        and (not e.get("fin") or m["_cuando"] < instante(e["fin"]))), sueltos)
        destino["mensajes"] += 1
        destino["usd_api"] += m["_usd"] or 0
    return list(filas.values()) + ([sueltos] if sueltos["mensajes"] else [])


def minutos_trabajo(tiempos):
    """Los minutos de trabajo de la ventana: lo que anotó `tiempos.py`, o lo que suman las etapas."""
    bloque = tiempos.get("hasta_aprobacion") or {}
    if bloque:
        return (bloque.get("trabajo_s") or 0) / 60
    return sum((instante(e["fin"]) - instante(e["inicio"])).total_seconds()
               for e in tiempos.get("etapas") or [] if e.get("inicio") and e.get("fin")) / 60


def dinero(valor):
    """Un monto en USD: 2 decimales, o 4 si es menor que 0,01."""
    return f"{valor:.2f}" if abs(valor) >= 0.01 else f"{valor:.4f}"


def imprimir(salida):
    """La consola: el total, una línea por modelo y por etapa, los planes y los avisos."""
    total = ("sin dato" if salida["usd_api"] is None
             else f"{dinero(salida['usd_api'])} USD a precio de API")
    print(f"Costo ({salida['fuente']}): {total}; pagado {dinero(salida['usd_pagado'])} USD")
    for nombre, f in salida["por_modelo"].items():
        punta = f", {f['en_punta']} en punta" if f["en_punta"] else ""
        detalle = ("sin precio" if f["usd_api"] is None
                   else f"{dinero(f['usd_api'])} USD ({f['pago']}{punta})")
        print(f"  {nombre}   {f['mensajes']} mensajes  {detalle}")
    for etapa in salida["por_etapa"]:
        if etapa["mensajes"]:
            print(f"  {etapa['etapa']}   {dinero(etapa['usd_api'])}")
    for plan, p in salida["prorrateo"].items():
        print(f"  plan {plan}: " + ("sin dato del %: usa --limite" if p["usd"] is None else
              f"{p['pct_usado']:.1f} % de la ventana de {p['ventana_min'] / 1440:g} días"
              f" = {dinero(p['usd'])} USD ({p['fuente']})"))
    for aviso in salida["avisos"]:
        print(f"AVISO {aviso}")


def main():
    args = opciones(sys.argv[1:])
    carpeta, ruta_costos = Path(args.carpeta), Path(args.costos)
    apuntes = carpeta / "tiempos.json"
    if not apuntes.is_file():
        raise ErrorCosto("falta tiempos.json: corre tiempos.py --resumen")
    try:
        tiempos, config = (json.loads(p.read_text(encoding="utf-8")) for p in (apuntes, ruta_costos))
    except (OSError, ValueError) as exc:
        raise ErrorCosto(f"no se puede leer {apuntes} o {ruta_costos}: {exc}")
    precios, cuentas = config.get("precios") or {}, config.get("cuentas") or []
    planes, tasas = config.get("planes") or {}, config.get("tasas") or {}
    desde, hasta, aprobado = ventana_de(tiempos)
    id_video = carpeta.name
    avisos = [] if aprobado else [f"sin aprobación de B11: la ventana termina en {hasta}"]
    leido = leer_registros(id_video, desde, hasta, str(ruta_costos), args.registro)
    if leido["criterio"] == "nombra" and leido["sesiones"]:
        avisos.append("sesiones elegidas porque nombran el video (ninguna corrió tiempos.py):"
                      " el costo puede incluir trabajo de otros videos")
    modelo = args.modelo
    if leido["mensajes"]:
        fuente, mensajes = "registro", leido["mensajes"]
    elif args.declarar:
        fuente, mensajes = "declarado", [declarado_mensaje(pares(args.declarar), hasta)]
    elif modelo in tasas:
        fuente, mensajes = "estimado", []
    else:
        fuente, mensajes = "sin_dato", []
    preparar(mensajes, precios, cuentas)
    por_modelo = agrupar(mensajes)
    avisos += [f"modelo sin precio: {nombre}" for nombre, f in por_modelo.items()
               if f["usd_api"] is None]
    compartidas = [s for s in leido["sesiones"] if s["mensajes"] and len(s["videos"]) > 1]
    avisos += [f"sesión compartida: {s['ruta']} trabajó también "
               f"{', '.join(sorted(set(s['videos']) - {id_video}))}" for s in compartidas]
    limite = pares(args.limite)
    # El plan del que se habla sin registro: el de `--limite` y, si se estima, el del `--modelo`.
    pago_modelo, plan_modelo = regla_de(modelo, cuentas) if fuente == "estimado" else ("api", None)
    planes_usados = {m["_plan"] for m in mensajes if m["_pago"] == "plan" and m["_plan"]}
    planes_usados |= {p for p in (limite.get("plan"), plan_modelo) if p}
    prorrateo = {plan: prorrateo_de(plan, mensajes, limite, planes,
                                    leido["otras_sesiones"]["n"], compartidas, avisos)
                 for plan in sorted(planes_usados)}
    minutos = minutos_trabajo(tiempos)
    usd_api = None if fuente == "sin_dato" else suma(por_modelo)
    usd_pagado = suma(por_modelo, "api") + sum(
        p["usd"] for p in prorrateo.values() if p["usd"] is not None)
    rango = None
    if fuente == "estimado":
        usd_api = minutos * (tasas[modelo].get("usd_por_min") or 0)
        margen = tasas[modelo].get("margen") or 0
        rango = [usd_api * (1 - margen), usd_api * (1 + margen)]
        if pago_modelo == "api":           # de un plan, lo pagado es el prorrateo (o 0 sin %)
            usd_pagado = usd_api
    elif fuente == "sin_dato":
        avisos.append("no hay registro del programa ni gasto declarado ni tasa"
                      + (f" para {modelo}" if modelo else ""))
    salida = {"fuente": fuente, "ventana": {"desde": desde, "hasta": hasta, "aprobado": aprobado},
              "sesiones": leido["sesiones"], "por_modelo": por_modelo, "usd_api": usd_api,
              "usd_plan_equivalente": (usd_api if fuente == "estimado" and pago_modelo == "plan"
                                       else suma(por_modelo, "plan")), "prorrateo": prorrateo,
              "usd_pagado": usd_pagado, "por_etapa": por_etapa(tiempos.get("etapas") or [], mensajes),
              "avisos": avisos}
    if fuente == "registro" and minutos:
        salida["usd_por_min_trabajo"] = {n: f["usd_api"] / minutos for n, f in por_modelo.items()
                                         if f["usd_api"] is not None}
    if rango is not None:
        salida["rango_usd"] = rango
    (carpeta / "costo.json").write_text(
        json.dumps(salida, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    imprimir(salida)
    return 0


if __name__ == "__main__":
    for flujo in (sys.stdout, sys.stderr):
        flujo.reconfigure(encoding="utf-8")
    try:
        sys.exit(main())
    except (ErrorCosto, ErrorProrrateo, ErrorRegistros) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        sys.exit(2)
