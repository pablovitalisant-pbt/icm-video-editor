"""armar_plan.py (S-037) — de los momentos visuales al plan de `Montaje` (B06-B07).

El agente ancla cada aparición a una PALABRA dicha, no a un segundo escrito a mano; acá el
ancla se resuelve contra los tiempos reales del montaje (`cortes.json` de `cortes.py`) y
salen las props de `Montaje` (S-029), los efectos que come `mezclar.py` (S-035) y
`EDIT_PLAN.md` para leerlo. NO renderiza.

Uso: python armar_plan.py <visual-moments.json> <cortes.json> <style-system.json> <carpeta>
     [--marca <marca.json>]: colores y letras de la marca encima del estilo (S-127).
Escribe plan.json, efectos.json y EDIT_PLAN.md. Sale 1, sin escribir nada, si el plan no
cierra (y los dice todos juntos).
"""

import argparse
import json
import sys
import unicodedata
from pathlib import Path

ADELANTO_S = -0.1       # el cambio va ~0,1 s antes de la palabra (EDITING_STYLE §2)
TOL_S = 0.2             # margen del ancla contra el tiempo pedido
# Componentes con reloj propio: `inicio_s` = `desde` de la capa; los de salida, `salida_s`.
CON_INICIO_S = {"Brillo", "Contador", "Escalonado", "Lienzo", "MaquinaEscribir", "Marca",
                "Pop", "RotuloEnlace", "TarjetaTitulo"}
CON_SALIDA_S = {"Contador", "FraseClave", "RotuloEnlace", "TarjetaTitulo"}
CON_HIJOS = {"Lienzo", "Pop", "Escalonado"}     # llevan capas anidadas en `props.hijos`
REGISTRO = CON_INICIO_S | CON_SALIDA_S | CON_HIJOS | {"Lista", "Flujo", "DosColumnas"}

# S-119: los movimientos de la persona (A-041).
TIPOS_ZOOM = {"suave", "golpe"}
TIPOS_CAMARA = {"empuje", "paneo", "temblor"}
DIRECCIONES = {"izquierda", "derecha"}
ORIGEN_Y_POR_DEFECTO = 0.35     # la altura de los ojos en reel

# S-120: las transiciones entre bloques (A-041).
TIPOS_TRANSICION = {"destello", "fundido_negro", "desenfoque", "zoom", "barrido"}
DUR_TRANSICION = {"destello": 0.2, "fundido_negro": 0.4, "desenfoque": 0.3,
                  "zoom": 0.3, "barrido": 0.25}
LUZ_VENTANA_S = 0.3             # la luz ocupa centro ± esto (S-120)


def _rango(valor, bajo, alto, defecto, contexto, que, res):
    """Un numero dentro de [bajo, alto]; si no, error (y el valor por defecto)."""
    if not isinstance(valor, (int, float)) or isinstance(valor, bool):
        res.errores.append(f"{contexto}: {que} no es un numero: {valor!r}")
        return defecto
    if not bajo <= valor <= alto:
        res.errores.append(f"{contexto}: {que} {valor:g} fuera de [{bajo:g}, {alto:g}]")
    return float(valor)


def _pisados(ventanas, res, quien):
    """`ventanas` son (etiqueta, inicio_s, hasta_s): dos que se solapan son un error."""
    orden = sorted(ventanas, key=lambda v: v[1])
    for anterior, actual in zip(orden, orden[1:]):
        if actual[1] < anterior[2]:
            res.errores.append(f"{quien} {actual[0]}: se pisa con el {anterior[0]} "
                               f"({anterior[1]:g}-{anterior[2]:g} y {actual[1]:g}-{actual[2]:g})")


def _fin(ventana, clave, contexto, res):
    """La ventana tiene que durar algo: `hasta_s` despues de su inicio."""
    if ventana["hasta_s"] <= ventana[clave]:
        res.errores.append(f"{contexto}: 'hasta_s' ({ventana['hasta_s']:g}) no es mayor "
                           f"que '{clave}' ({ventana[clave]:g})")


class ErrorPlan(Exception):
    pass


def normalizar(texto):
    """Minúsculas, sin tildes ni puntuación: '¡Artífice, NO!' → 'artificeno'."""
    return "".join(c for c in unicodedata.normalize("NFD", str(texto).lower()) if c.isalnum())


class Resolutor:
    """Resuelve anclas contra `cortes.palabras`, juntando los errores en vez de cortar."""

    def __init__(self, palabras, adelanto):
        self.palabras = palabras
        self.adelanto = adelanto
        self.errores = []

    def palabra(self, texto, desde):
        """La palabra dicha igual (normalizada) más temprana en/después de `desde` − TOL.
        `cortes.palabras` NO viene ordenado por tiempo de montaje (el hook es el tramo 1 del
        script aunque en el raw esté al final), así que se elige por tiempo, no por lista."""
        clave = normalizar(texto)
        candidatas = [p for p in self.palabras
                      if normalizar(p.get("texto")) == clave
                      and p.get("montaje_inicio", -1e9) >= desde - TOL_S]
        return min(candidatas, key=lambda p: p["montaje_inicio"]) if candidatas else None

    def tiempo(self, valor, contexto, base=0.0, etiqueta="ancla"):
        """Un tiempo del plan: número (segundos) o ancla {palabra, desde_s?} → su segundo."""
        if isinstance(valor, (int, float)) and not isinstance(valor, bool):
            return float(valor)
        if not isinstance(valor, dict) or "palabra" not in valor:
            self.errores.append(f"{contexto}: {etiqueta} mal formada: {valor!r}")
            return 0.0
        desde = float(valor.get("desde_s", base))
        p = self.palabra(valor["palabra"], desde)
        if p is None:
            self.errores.append(f"{contexto}: no se encontró la palabra "
                                f"'{valor['palabra']}' desde {desde:g} s")
            return 0.0
        return round(max(0.0, p["montaje_inicio"] + self.adelanto), 3)

    def dichas(self, texto, base, contexto):
        """'La inteligencia artificial' → una entrada por palabra, con su `montaje_inicio`
        exacto (sin adelanto: la frase entra con la palabra). La búsqueda avanza en orden,
        así un texto repetido toma las apariciones de la voz una tras otra."""
        dichas, cursor = [], base
        for palabra in str(texto).split():
            p = self.palabra(palabra, cursor)
            if p is None:
                self.errores.append(f"{contexto}: no se encontró la palabra '{palabra}'")
                continue
            dichas.append({"texto": palabra, "inicio_s": p["montaje_inicio"]})
            cursor = p["montaje_fin"]
        return dichas


def _aparece(res, item, base, contexto):
    if isinstance(item, dict) and "aparece" in item:
        item["aparece_s"] = res.tiempo(item.pop("aparece"), contexto, base, "aparece")


def _props(res, comp, props, contexto, desde, hasta, base):
    if comp == "FraseClave":
        for linea in ("chica", "fuerte"):
            if isinstance(props.get(linea), str):
                props[linea] = res.dichas(props[linea], desde, contexto)
        props["salida_s"] = hasta
    elif comp in ("Lista", "Flujo"):
        for item in props.get("items" if comp == "Lista" else "pasos") or []:
            _aparece(res, item, base, contexto)
    elif comp == "DosColumnas":
        for lado in ("izquierda", "derecha"):
            col = props.get(lado)
            if not isinstance(col, dict):
                continue
            if "titulo_aparece" in col:
                col["titulo_aparece_s"] = res.tiempo(col.pop("titulo_aparece"),
                                                     f"{contexto} {lado}", base,
                                                     "titulo_aparece")
            for item in col.get("items") or []:
                _aparece(res, item, base, contexto)
    if comp in CON_HIJOS:
        props["hijos"] = _capas(res, props.get("hijos"), f"{contexto} hijo", desde, hasta, base)
    if comp in CON_INICIO_S:
        props["inicio_s"] = desde
    if comp in CON_SALIDA_S and comp != "FraseClave":
        props["salida_s"] = hasta
    return props


def _capa(res, capa, contexto, desde_m, hasta_m, base):
    """Una capa del plan con sus tiempos y props resueltos, o None si no es del registro."""
    comp = capa.get("componente")
    if comp not in REGISTRO:
        res.errores.append(f"{contexto}: componente desconocido: {comp!r}")
        return None
    desde = res.tiempo(capa["desde"], contexto, base, "desde") \
        if capa.get("desde") is not None else desde_m
    hasta = res.tiempo(capa["hasta"], contexto, base, "hasta") \
        if capa.get("hasta") is not None else hasta_m
    props = _props(res, comp, dict(capa.get("props") or {}), contexto, desde, hasta, base)
    plan = {"componente": comp, "desde_s": desde, "hasta_s": hasta, "props": props}
    if "caja" in capa:                             # S-038: la posicion va tal cual al plan
        plan["caja"] = capa["caja"]
    return plan


def _capas(res, items, contexto, desde, hasta, base):
    return [c for c in (_capa(res, it, f"{contexto} {k} ({it.get('componente')})",
                              desde, hasta, base)
                        for k, it in enumerate(items or [])) if c]


def _mmss(t):
    return f"{int(t // 60):02d}:{t % 60:05.2f}".replace(".", ",")


def _edit_plan(datos, momentos, cambios, efectos_total):
    lineas = [f"# EDIT_PLAN — {datos['video']} ({datos['estilo']}, {datos['formato']})", "",
              "| # | desde-hasta | función | texto hablado | capas | efectos | motivo |",
              "|---|---|---|---|---|---|---|"]
    for m in momentos:
        capas = "; ".join(filter(None, [
            "; ".join(f"{c['componente']} {_mmss(c['desde_s'])}-{_mmss(c['hasta_s'])}"
                      for c in m["_capas"]),
            m.get("_broll", "")]))
        efs = "; ".join(f"{e['tipo']} {_mmss(e['t'])}" for e in m["_efectos"])
        lineas.append(f"| {m['_n']} | {_mmss(m['_desde'])}-{_mmss(m['_hasta'])} | "
                      f"{m.get('funcion', '')} | {m.get('texto_hablado', '')} | {capas} | "
                      f"{efs} | {m.get('motivo', '')} |")
    duracion = datos["_duracion"]
    lineas += ["", "## Resumen", f"- Duración: {duracion:.2f} s".replace(".", ","),
               (f"- Cambios de imagen: {cambios} "
                f"({duracion / cambios:.2f} s por cambio)".replace(".", ",") if cambios
                else "- Cambios de imagen: 0"),
               f"- Efectos: {efectos_total}"]
    return "\n".join(lineas) + "\n"


def _con_marca(estilo, marca):
    # S-127: copia del estilo con los colores por rol y las letras de la marca encima. Cada
    # color es {"hex": ...} o un texto; de una tipografía con familia y archivo se toman
    # familia, archivo y rango_peso; peso/pesos/mayusculas quedan los del estilo.
    nuevo = json.loads(json.dumps(estilo))
    for rol, valor in (marca.get("colores") or {}).items():
        hex_ = valor.get("hex") if isinstance(valor, dict) else valor
        if hex_:
            nuevo.setdefault("colores", {})[rol] = hex_
    for cual in ("titulos", "texto"):
        tip = (marca.get("tipografias") or {}).get(cual)
        if not (isinstance(tip, dict) and tip.get("familia")):
            continue
        if not tip.get("archivo"):
            print(f"AVISO marca: {cual} sin archivo; queda la del estilo", file=sys.stderr)
            continue
        destino = (nuevo.get("tipografias") or {}).get(cual) or {}
        destino.update({k: tip[k] for k in ("familia", "archivo", "rango_peso") if k in tip})
        nuevo.setdefault("tipografias", {})[cual] = destino
    return nuevo


def armar(datos, cortes, estilo, marca=None):
    """Los tres archivos de salida: (plan de Montaje, efectos de mezclar, EDIT_PLAN.md)."""
    if not isinstance(datos.get("momentos"), list) or not datos["momentos"]:
        raise ErrorPlan("visual-moments.json no tiene 'momentos'")
    momentos = datos["momentos"]
    if marca:
        estilo = _con_marca(estilo, marca[0])
    duracion = float(cortes["resumen"]["duracion_s"])
    datos["_duracion"] = duracion
    res = Resolutor(cortes.get("palabras") or [], float(datos.get("adelanto", ADELANTO_S)))
    # S-049: `solo_persona` (A-023) sale en el plan tal cual; sin la clave o en `false` el
    # plan es el de siempre (no lleva la clave).
    solo_persona = datos.get("solo_persona", False)
    if not isinstance(solo_persona, bool):
        res.errores.append("solo_persona tiene que ser true o false")

    # 1) los tiempos de cada momento; `hasta` por defecto es el `desde` del siguiente.
    for i, m in enumerate(momentos):
        m["_n"] = m.get("n", i + 1)
        # ponytail: un ancla de momento sin `desde_s` no tiene momento que la contenga; va 0.
        m["_desde"] = res.tiempo(m["desde"], f"momento {m['_n']}", 0.0, "desde") \
            if m.get("desde") is not None else 0.0
    for i, m in enumerate(momentos):
        m["_hasta"] = res.tiempo(m["hasta"], f"momento {m['_n']}", m["_desde"], "hasta") \
            if m.get("hasta") is not None else \
            (momentos[i + 1]["_desde"] if i + 1 < len(momentos) else duracion)

    # 2) capas, paneles y efectos, en el orden de los momentos.
    capas, paneles, efectos = [], [], []
    for m in momentos:
        base, ctx = m["_desde"], f"momento {m['_n']}"
        m["_capas"] = _capas(res, m.get("capas"), ctx, m["_desde"], m["_hasta"], base)
        capas += m["_capas"]
        for panel in m.get("paneles") or []:
            paneles.append({"desde_s": m["_desde"], "hasta_s": m["_hasta"],
                            "capas": _capas(res, panel.get("capas"), f"{ctx} panel",
                                            m["_desde"], m["_hasta"], base),
                            **({"persona_ojos_y": panel["persona_ojos_y"]}
                               if "persona_ojos_y" in panel else {})})
        m["_efectos"] = [{"tipo": e["tipo"], "t": res.tiempo(e["en"], ctx, base, "en")}
                         for e in m.get("efectos") or []]
        efectos += m["_efectos"]

    # 3) el encuadre, el zoom y la luz (anclas de nivel de video).
    encuadre = {"origen_y": datos["encuadre"]["origen_y"],
                "cortes": [{"desde_s": res.tiempo(c["en"], "encuadre", 0.0, "en"),
                            "escala": c["escala"]}
                           for c in datos["encuadre"]["cortes"]]}
    zoom = None
    if datos.get("zoom"):
        zoom = {"inicio_s": res.tiempo(datos["zoom"]["en"], "zoom", 0.0, "en"),
                "hasta_s": res.tiempo(datos["zoom"]["hasta"], "zoom", 0.0, "hasta"),
                "origen_y": datos["zoom"]["origen_y"]}
    luz = {"centro_s": res.tiempo(datos["luz"]["en"], "luz", 0.0, "en")} \
        if datos.get("luz") else None

    # 3b) S-119: los zooms repetidos y los movimientos de camara (anclas como la del zoom).
    escala_enfasis = estilo["animacion"]["zoom_enfasis"]["escala_final"]
    zooms = []
    for i, z in enumerate(datos.get("zooms") or []):
        ctx = f"zoom {i}"
        tipo = z.get("tipo", "suave")
        if tipo not in TIPOS_ZOOM:
            res.errores.append(f"{ctx}: tipo desconocido: {tipo!r}")
        zz = {"inicio_s": res.tiempo(z["en"], ctx, 0.0, "en"),
              "hasta_s": res.tiempo(z["hasta"], ctx, 0.0, "hasta"),
              "origen_y": _rango(z.get("origen_y", ORIGEN_Y_POR_DEFECTO), 0, 1,
                                 ORIGEN_Y_POR_DEFECTO, ctx, "origen_y", res),
              "escala": _rango(z.get("escala", escala_enfasis), 1.0, 1.6,
                               escala_enfasis, ctx, "escala", res),
              "tipo": tipo}
        _fin(zz, "inicio_s", ctx, res)
        zooms.append(zz)
    camara = []
    for i, c in enumerate(datos.get("camara") or []):
        ctx = f"camara {i}"
        tipo = c.get("tipo")
        if tipo not in TIPOS_CAMARA:
            res.errores.append(f"{ctx}: tipo desconocido: {tipo!r}")
        direccion = c.get("direccion", "derecha")
        if direccion not in DIRECCIONES:
            res.errores.append(f"{ctx}: direccion desconocida: {direccion!r}")
        cc = {"tipo": tipo,
              "desde_s": res.tiempo(c["desde"], ctx, 0.0, "desde"),
              "hasta_s": res.tiempo(c["hasta"], ctx, 0.0, "hasta"),
              "intensidad": _rango(c.get("intensidad", 0.5), 0, 1, 0.5, ctx, "intensidad", res),
              "direccion": direccion,
              "origen_y": _rango(c.get("origen_y", ORIGEN_Y_POR_DEFECTO), 0, 1,
                                 ORIGEN_Y_POR_DEFECTO, ctx, "origen_y", res)}
        _fin(cc, "desde_s", ctx, res)
        camara.append(cc)
    # El `zoom` de siempre cuenta para el piso: dos vigentes a la vez no tienen sentido.
    _pisados([("zoom", zoom["inicio_s"], zoom["hasta_s"])] if zoom else [], res, "zoom")
    _pisados([(f"zoom {i}", z["inicio_s"], z["hasta_s"]) for i, z in enumerate(zooms)], res, "zoom")
    _pisados([(f"camara {i}", c["desde_s"], c["hasta_s"]) for i, c in enumerate(camara)],
             res, "camara")
    zooms.sort(key=lambda z: z["inicio_s"])
    camara.sort(key=lambda c: c["desde_s"])

    # 3c) S-120: las transiciones entre bloques; su centro es el corte.
    transiciones = []
    for i, tr in enumerate(datos.get("transiciones") or []):
        ctx = f"transicion {i}"
        tipo = tr.get("tipo")
        if tipo not in TIPOS_TRANSICION:
            res.errores.append(f"{ctx}: tipo desconocido: {tipo!r}")
        direccion = tr.get("direccion", "izquierda")
        if direccion not in DIRECCIONES:
            res.errores.append(f"{ctx}: direccion desconocida: {direccion!r}")
        transiciones.append({"tipo": tipo,
                             "centro_s": res.tiempo(tr["en"], ctx, 0.0, "en"),
                             "dur_s": _rango(tr.get("dur_s", DUR_TRANSICION.get(tipo, 0.3)),
                                             0.1, 1.0, DUR_TRANSICION.get(tipo, 0.3),
                                             ctx, "dur_s", res),
                             "direccion": direccion})
    transiciones.sort(key=lambda tr: tr["centro_s"])
    ventanas_tr = [(f"transicion {i}", tr["centro_s"] - tr["dur_s"] / 2,
                    tr["centro_s"] + tr["dur_s"] / 2)
                   for i, tr in enumerate(transiciones)]
    if luz:
        ventanas_tr.append(("luz", luz["centro_s"] - LUZ_VENTANA_S,
                            luz["centro_s"] + LUZ_VENTANA_S))
    _pisados(ventanas_tr, res, "transicion")
    for i, tr in enumerate(transiciones):
        if tr["centro_s"] - tr["dur_s"] / 2 < 0 or tr["centro_s"] + tr["dur_s"] / 2 > duracion:
            res.errores.append(f"transicion {i}: la ventana "
                               f"[{tr['centro_s'] - tr['dur_s'] / 2:g}, "
                               f"{tr['centro_s'] + tr['dur_s'] / 2:g}] se sale "
                               f"de [0, {duracion:g}] s")

    # 3d) S-154: el b-roll de cada momento (A-050). Sin ninguno, el plan no lleva la clave.
    broll = []
    for m in momentos:
        b = m.get("broll")
        if not b:
            continue
        ctx = f"b-roll del momento {m['_n']}"
        if not isinstance(b, dict):
            res.errores.append(f"{ctx}: 'broll' no es un objeto")
            continue
        desde = res.tiempo(b["desde"], ctx, m["_desde"], "desde") \
            if b.get("desde") is not None else m["_desde"]
        hasta = res.tiempo(b["hasta"], ctx, m["_desde"], "hasta") \
            if b.get("hasta") is not None else m["_hasta"]
        if hasta <= desde:
            res.errores.append(f"{ctx}: 'hasta' ({hasta:g}) no es mayor que "
                               f"'desde' ({desde:g})")
        if desde < 0 or hasta > duracion:
            res.errores.append(f"{ctx}: la ventana [{desde:g}, {hasta:g}] se sale "
                               f"de [0, {duracion:g}] s")
        broll.append({"src": f"broll/m{m['_n']}.mp4", "desde_s": desde, "hasta_s": hasta})
        m["_broll"] = (f"b-roll {b.get('tipo', '')} {_mmss(desde)}-{_mmss(hasta)} s: "
                       f"{b.get('que', '')}")

    # 4) validación: todos los errores juntos, y sin escribir nada.
    for i, m in enumerate(momentos[1:], start=1):
        if m["_desde"] < momentos[i - 1]["_hasta"]:
            res.errores.append(f"momento {m['_n']}: se pisa con el {momentos[i - 1]['_n']} "
                               f"({m['_desde']:g} < {momentos[i - 1]['_hasta']:g})")
    for lista in (capas, *[p["capas"] for p in paneles]):
        for c in lista:
            ctx = f"capa {c['componente']} [{c['desde_s']:g}, {c['hasta_s']:g}]"
            if c["hasta_s"] <= c["desde_s"]:
                res.errores.append(f"{ctx}: 'hasta_s' ({c['hasta_s']:g}) no es mayor que "
                                   f"'desde_s' ({c['desde_s']:g})")
            if c["desde_s"] < 0 or c["hasta_s"] > duracion:
                res.errores.append(f"{ctx}: se sale de [0, {duracion:g}] s")
    if res.errores:
        raise ErrorPlan("\n".join(res.errores))

    plan = {"estilo": estilo, "formato": datos["formato"],
            "video": {"archivo": datos["video_archivo"], "duracion_s": duracion},
            "audio": {"archivo": datos["audio_archivo"]} if datos.get("audio_archivo") else None,
            "encuadre": encuadre, "zoom": zoom, "zooms": zooms, "camara": camara,
            "transiciones": transiciones, "paneles": paneles, "capas": capas,
            "luz": luz,
            # ponytail: el fundido es el cierre del reel (v2 §15); `true` = al final.
            "fundido": {"fin_s": duracion} if datos.get("fundido") else None,
            "entrada_desenfoque": bool(datos.get("entrada_desenfoque", False))}
    if broll:
        plan["broll"] = broll
    if solo_persona:
        plan["solo_persona"] = True
    if marca:
        plan["marca"] = marca[1]
    return plan, {"efectos": efectos}, _edit_plan(datos, momentos, len(encuadre["cortes"]),
                                                  len(efectos))


def _leer(ruta, que):
    if not Path(ruta).is_file():
        raise ErrorPlan(f"no existe el archivo de {que}: {ruta}")
    try:
        return json.loads(Path(ruta).read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise ErrorPlan(f"no se pudo leer {que}: {ruta}: {exc}") from exc


def main(argv=None):
    p = argparse.ArgumentParser(description="Los momentos visuales → plan de Montaje (B06-B07).")
    p.add_argument("momentos")
    p.add_argument("cortes")
    p.add_argument("estilo")
    p.add_argument("salida")
    p.add_argument("--marca", help="marca.json de la marca del video (S-127)")
    args = p.parse_args(argv)
    marca = None
    if args.marca:                                  # S-127: ilegible o no objeto → 2, sin plan
        try:
            datos_marca = json.loads(Path(args.marca).read_text(encoding="utf-8"))
            if not isinstance(datos_marca, dict):
                raise ValueError("no es un objeto JSON")
        except (OSError, ValueError) as exc:
            print(f"ERROR marca: {args.marca}: {exc}", file=sys.stderr)
            return 2
        marca = (datos_marca, str(Path(args.marca).parent))
    try:
        plan, efectos, edit = armar(_leer(args.momentos, "los momentos visuales"),
                                    _leer(args.cortes, "los cortes"),
                                    _leer(args.estilo, "el estilo"), marca)
    except (ErrorPlan, KeyError, TypeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    salida = Path(args.salida)
    salida.mkdir(parents=True, exist_ok=True)
    (salida / "plan.json").write_text(json.dumps(plan, indent=2, ensure_ascii=False) + "\n",
                                      encoding="utf-8")
    (salida / "efectos.json").write_text(json.dumps(efectos, indent=2, ensure_ascii=False) + "\n",
                                         encoding="utf-8")
    (salida / "EDIT_PLAN.md").write_text(edit, encoding="utf-8")
    print(f"OK {args.salida}")
    print(json.dumps({"capas": len(plan["capas"]), "paneles": len(plan["paneles"]),
                      "efectos": len(efectos["efectos"])}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    sys.exit(main())
