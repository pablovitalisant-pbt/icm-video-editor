"""armar_graficos.py (S-048) — de los momentos visuales al proyecto HyperFrames de los gráficos (A-022/A-023).

Por cada momento con `grafico` calcula lo que el autor necesita para escribir su pieza
(cuándo empieza y termina, en qué segundo cae cada golpe y cada palabra, dónde está la
cara y qué zona queda libre) y arma el proyecto HyperFrames: `index.html`, `paquetes.json`,
`index.motion.json`, el esqueleto de cada `compositions/<id>.html` y la copia de `kit/`.
No diseña nada.

Uso: python armar_graficos.py <visual-moments.json> <cortes.json> <rostro-persona.json>
     <style-system.json> <carpeta del kit del estilo de graficos> <carpeta de salida>
El quinto argumento es el kit del estilo de graficos (estilos/graficos/<slug>/kit: ahi
estan base.css y vendor/gsap.min.js), no la carpeta del estilo.
Sale 1, sin escribir nada, si el plan no cierra (y los dice todos juntos).
"""

import argparse
import json
import re
import shutil
import sys
from pathlib import Path

from armar_plan import Resolutor, normalizar

ADELANTO_S = -0.1        # el cambio va ~0,1 s antes de la palabra, igual que armar_plan.py
DURACION_MIN_S = 0.8     # un gráfico más corto no se lee
MARGEN_PX = 40           # aire entre los rasgos y la zona libre
ALTO_MIN_PX = 120        # una banda más baja que esto no sirve
MAX_PRIMER_GOLPE_S = 0.5  # más tarde, el gráfico aparece vacío (S-054)
MIN_ULTIMO_GOLPE_S = 1.5  # después del último golpe la ventana sigue al menos esto (S-058)
TOL_VENTANA_PANEL_S = 0.05  # con panel, la ventana del gráfico es la del momento (S-054)
TOL_DICHO_S = 0.6        # lo que se lee puede entrar hasta esto antes de decirse (S-058)
PREFIJO_MIN = 5          # con esta longitud de prefijo común, dos palabras son la misma (S-058)
LARGO_MIN_PALABRA = 4    # más corta que esto no es palabra significativa (S-058)
ZONAS = ("banda", "pantalla")
ID_OK = re.compile(r"[a-z0-9-]+")
# Los pictogramas del proyecto (S-057), calculados desde la ubicación de este script.
ICONOS = Path(__file__).resolve().parent.parent / "hyperframes" / "iconos" / "iconos.svg"


class ErrorGraficos(Exception):
    pass


def _num(v):
    return round(float(v), 3)


def _leer(ruta, que):
    if not Path(ruta).is_file():
        raise ErrorGraficos(f"no existe el archivo de {que}: {ruta}")
    try:
        return json.loads(Path(ruta).read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise ErrorGraficos(f"no se pudo leer {que}: {ruta}: {exc}") from exc


def _union(cajas):
    """Caja que contiene todas las caras, en px enteros."""
    return {"x0": round(min(c["x"] for c in cajas)),
            "y0": round(min(c["y"] for c in cajas)),
            "x1": round(max(c["x"] + c["ancho"] for c in cajas)),
            "y1": round(max(c["y"] + c["alto"] for c in cajas))}


def _rasgos(cajas):
    """Unión de la zona de rasgos de cada cara: ojos y comisuras con margen (la misma que
    mide `qa_cara.py`: 0,15 del ancho a los costados, 0,12 arriba y 0,06 abajo)."""
    zonas = []
    for c in cajas:
        xs = [c[k][0] for k in ("ojo_der", "ojo_izq", "boca_der", "boca_izq")]
        ys = [c[k][1] for k in ("ojo_der", "ojo_izq", "boca_der", "boca_izq")]
        zonas.append((min(xs) - 0.15 * c["ancho"], min(ys) - 0.12 * c["alto"],
                      max(xs) + 0.15 * c["ancho"], max(ys) + 0.06 * c["alto"]))
    return {"x0": round(min(z[0] for z in zonas)), "y0": round(min(z[1] for z in zonas)),
            "x1": round(max(z[2] for z in zonas)), "y1": round(max(z[3] for z in zonas))}


def _libre(zona_segura, rasgos):
    """Bandas de la zona segura que no tocan los rasgos, con `MARGEN_PX` de aire."""
    if rasgos is None:
        return [{"nombre": "todo", "x0": zona_segura["x0"], "y0": zona_segura["y0"],
                 "x1": zona_segura["x1"], "y1": zona_segura["y1"],
                 "alto": zona_segura["y1"] - zona_segura["y0"]}]
    libres = []
    for nombre, y0, y1 in (("arriba", zona_segura["y0"], rasgos["y0"] - MARGEN_PX),
                           ("abajo", rasgos["y1"] + MARGEN_PX, zona_segura["y1"])):
        if y1 - y0 >= ALTO_MIN_PX:
            libres.append({"nombre": nombre, "x0": zona_segura["x0"], "y0": y0,
                           "x1": zona_segura["x1"], "y1": y1, "alto": y1 - y0})
    return libres


def _tiempos_momentos(res, momentos, duracion):
    """`desde` y `hasta` de cada momento, como los resuelve `armar_plan.py`."""
    desde = [res.tiempo(m["desde"], f"momento {m.get('n', i + 1)}", 0.0, "desde")
             if m.get("desde") is not None else 0.0 for i, m in enumerate(momentos)]
    hasta = []
    for i, m in enumerate(momentos):
        if m.get("hasta") is not None:
            hasta.append(res.tiempo(m["hasta"], f"momento {m.get('n', i + 1)}", desde[i], "hasta"))
        else:
            hasta.append(desde[i + 1] if i + 1 < len(momentos) else duracion)
    return desde, hasta


def _significativas(texto):
    """Las palabras del `texto` que se pueden buscar en la voz: normalizadas, de 4+ letras."""
    return [p for p in (normalizar(t) for t in str(texto).split())
            if len(p) >= LARGO_MIN_PALABRA]


def _se_dice(una, otra):
    """Coincide exacta o comparte `PREFIJO_MIN` letras de prefijo (`programador`/`programadores`)."""
    return una == otra or (len(una) >= PREFIJO_MIN and len(otra) >= PREFIJO_MIN
                           and una[:PREFIJO_MIN] == otra[:PREFIJO_MIN])


def _revisar_texto(n, gid, golpes, desde, hasta, palabras, errores):
    """Lo que se lee no entra antes de decirse (S-058): el golpe no puede adelantarse a la
    palabra que nombra. Si ninguna palabra del `texto` se dice en la ventana, no se controla."""
    dichas = [p for p in palabras if desde <= p.get("montaje_inicio", -1e9) <= hasta + 1]
    for go in golpes:
        signif = _significativas(go.get("texto", ""))
        if not signif:
            continue
        coincidencias = [(p["montaje_inicio"], w) for p in dichas for w in signif
                         if _se_dice(w, normalizar(p.get("texto") or ""))]
        if not coincidencias:
            continue
        t_dicho, palabra = min(coincidencias)
        t = desde + go["t"]
        if t < t_dicho - TOL_DICHO_S:
            errores.append(
                f'momento {n} ({gid}) golpe {go["n"]}: muestra "{go["texto"]}" a los '
                f'{t:.2f} s y "{palabra}" se dice a {t_dicho:.2f} s: entra '
                f'{t_dicho - t:.2f} s antes de que se nombre. Anclar el golpe a esa '
                "palabra; si es el primer golpe, la ventana empieza ahí")


def _un_grafico(res, g, n, desde, hasta, m, palabras, muestras, fmt, errores):
    gid = str(g.get("id") or f"g{int(n):02d}")
    ctx = f"gráfico {gid}"
    if not ID_OK.fullmatch(gid):
        errores.append(f"{ctx}: id inválido (solo [a-z0-9-])")
    if not g.get("idea"):
        errores.append(f"{ctx}: falta 'idea'")
    if not g.get("forma"):
        errores.append(f"{ctx}: falta 'forma'")
    if not g.get("golpes"):
        errores.append(f"{ctx}: falta al menos un golpe")
    zona = g.get("zona", "banda")
    if zona not in ZONAS:
        errores.append(f"{ctx}: zona desconocida: {zona!r}")
    desde_momento, hasta_momento = desde, hasta
    desde = res.tiempo(g["desde"], ctx, desde, "desde") if g.get("desde") is not None else desde
    hasta = res.tiempo(g["hasta"], ctx, desde, "hasta") if g.get("hasta") is not None else hasta
    dur = _num(hasta - desde)
    if hasta <= desde:
        errores.append(f"{ctx}: 'hasta' ({hasta:g}) no es mayor que 'desde' ({desde:g})")
    elif dur < DURACION_MIN_S:
        errores.append(f"{ctx}: dura {dur:g} s (menos de {DURACION_MIN_S:g} s)")

    crudos = []
    for k, go in enumerate(g.get("golpes") or []):
        en = go.get("en")
        t_glob = res.tiempo(en, f"{ctx} golpe {k + 1}", desde, "en")
        if t_glob < desde - 1e-6 or t_glob > hasta + 1e-6:
            errores.append(f"{ctx}: el golpe {k + 1} ({t_glob:g} s) cae fuera de la ventana "
                           f"({desde:g}-{hasta:g} s)")
        if "texto" not in go:
            errores.append(f"momento {n} ({gid}) golpe {k + 1}: falta 'texto' (las palabras "
                           'que se leen en pantalla en ese golpe; "" si no muestra palabras)')
        crudos.append((_num(t_glob - desde),
                       en.get("palabra") if isinstance(en, dict) else None,
                       go.get("que", ""), go.get("texto") or ""))
    crudos.sort(key=lambda x: x[0])
    golpes = [{"n": j, "t": t, "palabra": palabra, "que": que, "texto": texto,
               "selector": f"#{gid}-g{j}"}
              for j, (t, palabra, que, texto) in enumerate(crudos, start=1)]
    _revisar_texto(n, gid, golpes, desde, hasta, palabras, errores)
    if golpes and golpes[0]["t"] > MAX_PRIMER_GOLPE_S:
        errores.append(f"momento {n} ({gid}): el primer golpe llega {golpes[0]['t']:g} s "
                       f"después de que empieza la ventana (máximo {MAX_PRIMER_GOLPE_S:g} s): "
                       "empezar la ventana en la palabra de ese golpe o agregar un golpe "
                       "al inicio")

    dichas = sorted((p for p in palabras if desde <= p.get("montaje_inicio", -1e9) <= hasta),
                    key=lambda p: p["montaje_inicio"])
    dichas = [{"texto": p.get("texto"), "t": _num(p["montaje_inicio"] - desde),
               "fin": _num(p.get("montaje_fin", p["montaje_inicio"]) - desde)}
              for p in dichas]

    # La ventana es [desde, hasta): una muestra justo en `hasta` ya es del momento
    # siguiente (`Montaje` corta la persona en `t < hasta_s`, S-053).
    cajas = [mu["cara"] for mu in muestras
             if mu.get("cara") and desde <= mu.get("t", -1) < hasta]
    cara = _union(cajas) if cajas else None
    rasgos = _rasgos(cajas) if cajas else None
    zs = fmt.get("zona_segura") or {}
    libre = _libre(zs, rasgos) if zs else []

    panel, panel_fondo = None, None
    if m.get("paneles"):
        if (abs(desde - desde_momento) > TOL_VENTANA_PANEL_S
                or abs(hasta - hasta_momento) > TOL_VENTANA_PANEL_S):
            errores.append(f"momento {n} ({gid}): con panel la ventana del gráfico es la del "
                           f"momento ({desde_momento:g}-{hasta_momento:g} s): quitar 'desde' y "
                           "'hasta' del gráfico y mover el momento si hace falta")
        p_fmt = fmt.get("panel") or {}
        if "y" in p_fmt and "margen_x" in p_fmt:
            panel = {"x0": p_fmt["margen_x"], "y0": p_fmt["y"][0],
                     "x1": fmt.get("ancho", 0) - p_fmt["margen_x"], "y1": p_fmt["y"][1]}
            # El fondo cubre desde el borde de arriba del lienzo, a todo el ancho (S-059):
            # si no, sobre el gráfico queda a la vista una franja del fondo de `Montaje`.
            panel_fondo = {"x0": 0, "y0": 0, "x1": fmt.get("ancho", 0), "y1": p_fmt["y"][1]}
        else:
            errores.append(f"{ctx}: el momento tiene paneles y formatos.{m.get('_formato')} "
                           "no tiene 'panel'")

    return {"id": gid, "momento": n, "funcion": m.get("funcion", ""),
            "texto_hablado": m.get("texto_hablado", ""), "idea": g.get("idea", ""),
            "forma": g.get("forma", ""), "contenido": g.get("contenido") or [],
            "zona": zona, "desde_s": _num(desde), "hasta_s": _num(hasta), "duracion_s": dur,
            "archivo": f"compositions/{gid}.html", "golpes": golpes, "palabras": dichas,
            "cara": cara, "rasgos": rasgos, "libre": libre, "panel": panel,
            "panel_fondo": panel_fondo}


def _mensaje_ultimo_golpe(g, con_panel, graficos, duracion):
    """El problema del último golpe tarde (S-055) con lo que hace falta para corregirlo
    (S-056): la palabra, el segundo, el fin de la ventana y hasta dónde puede llegar el
    'hasta'. `None` si el golpe alcanza a leerse."""
    if not g["golpes"]:
        return None
    ultimo = g["golpes"][-1]
    falta = _num(g["duracion_s"] - ultimo["t"])
    if falta >= MIN_ULTIMO_GOLPE_S - 1e-6:
        return None
    palabra = f'"{ultimo["palabra"]}", ' if ultimo.get("palabra") else ""
    t = _num(g["desde_s"] + ultimo["t"])
    texto = (f'momento {g["momento"]} ({g["id"]}): el último golpe ({palabra}{t:.2f} s) '
             f'queda a {falta:.2f} s del fin de la ventana ({g["hasta_s"]:.2f} s; '
             f'mínimo {MIN_ULTIMO_GOLPE_S:g} s): no alcanza a leerse.')
    if con_panel:
        return texto + (" Con panel la ventana es la del momento: correr el fin del momento "
                        "(y el inicio del siguiente) o anclar el golpe a una palabra anterior")
    siguiente = min((x["desde_s"] for x in graficos if x["desde_s"] >= g["hasta_s"] - 1e-9),
                    default=None)
    if siguiente is None:
        return texto + (f" Alargar el 'hasta' del gráfico (el video termina en "
                        f"{duracion:.2f} s) o anclar el golpe a una palabra anterior")
    return texto + (f" El gráfico siguiente empieza en {siguiente:.2f} s: el 'hasta' de este "
                    f"puede llegar a {siguiente - 0.3:.2f} s; si con eso no alcanza, anclar "
                    "el golpe a una palabra anterior")


def _armar_todo(datos, cortes, rostro, estilo):
    """El plan resuelto y TODOS los problemas, sin lanzar: `--revisar` los informa (S-058)."""
    errores = []
    formato = datos.get("formato")
    fmt = (estilo.get("formatos") or {}).get(formato) or {}
    if not isinstance(fmt.get("zona_segura"), dict):
        errores.append(f"formatos.{formato} no tiene 'zona_segura'")
    duracion = float(cortes["resumen"]["duracion_s"])
    palabras = cortes.get("palabras") or []
    muestras = rostro.get("muestras") or []
    momentos = datos.get("momentos") or []
    res = Resolutor(palabras, float(datos.get("adelanto", ADELANTO_S)))
    desde_m, hasta_m = _tiempos_momentos(res, momentos, duracion)

    vistos, graficos, ultimos = set(), [], []
    for i, m in enumerate(momentos):
        g = m.get("grafico")
        if not g:
            continue
        n = m.get("n", i + 1)
        m["_formato"] = formato
        grafico = _un_grafico(res, g, n, desde_m[i], hasta_m[i], m, palabras, muestras, fmt,
                              errores)
        if grafico["id"] in vistos:
            errores.append(f"gráfico {grafico['id']}: id repetido")
        vistos.add(grafico["id"])
        if grafico["hasta_s"] > duracion:
            errores.append(f"gráfico {grafico['id']}: pasa el final del video "
                           f"({grafico['hasta_s']:g} > {duracion:g})")
        graficos.append(grafico)
        ultimos.append((grafico, bool(m.get("paneles"))))

    graficos.sort(key=lambda g: g["desde_s"])
    for a, b in zip(graficos, graficos[1:]):
        if b["desde_s"] < a["hasta_s"]:
            errores.append(f"gráfico {b['id']}: se pisa con el {a['id']} "
                           f"({b['desde_s']:g} < {a['hasta_s']:g})")
    # El mensaje del último golpe necesita los gráficos resueltos y ordenados (para saber
    # cuál viene después), así que va acá y no en `_un_grafico` (S-056).
    for grafico, panel in ultimos:
        mensaje = _mensaje_ultimo_golpe(grafico, panel, graficos, duracion)
        if mensaje:
            errores.append(mensaje)
    errores += res.errores
    resuelto = {"video": datos.get("video"), "formato": formato,
                "lienzo": {"ancho": fmt["ancho"], "alto": fmt["alto"], "fps": fmt["fps"]},
                "duracion_s": duracion, "zona_segura": fmt["zona_segura"], "graficos": graficos}
    return resuelto, errores


def armar(datos, cortes, rostro, estilo):
    resuelto, errores = _armar_todo(datos, cortes, rostro, estilo)
    if errores:
        raise ErrorGraficos("\n".join(errores))
    return resuelto


def _fondo(g, ancho):
    """El elemento de fondo del esqueleto y su regla CSS, o ("", "") si el gráfico no lleva
    (S-059: con panel el fondo llega al borde de arriba del lienzo; zona `pantalla`, todo el
    lienzo). El contenido sigue dentro de `panel`/`zona_segura`."""
    gid = g["id"]
    if g.get("panel_fondo"):
        pf = g["panel_fondo"]
        return (f"    <!-- fondo del panel: darle el color de fondo del estilo; no se anima "
                f"(está entero del primer cuadro al último); el contenido va dentro de panel -->\n"
                f'    <div id="{gid}-fondo"></div>\n',
                f'    [data-composition-id="{gid}"] #{gid}-fondo {{ position: absolute; '
                f'left: 0; top: 0; width: {ancho:g}px; height: {pf["y1"]:g}px; }}\n')
    if g["zona"] == "pantalla":
        return ('    <!-- fondo a pantalla completa: darle el color de fondo del estilo -->\n'
                f'    <div id="{gid}-fondo"></div>\n',
                f'    [data-composition-id="{gid}"] #{gid}-fondo {{ position: absolute; '
                f'inset: 0; }}\n')
    return "", ""


def _esqueleto(g, ancho, alto):
    gid = g["id"]
    fondo, regla = _fondo(g, ancho)
    return f"""<template id="{gid}-template">
  <div id="root" data-composition-id="{gid}" data-width="{ancho}" data-height="{alto}" data-duration="{g['duracion_s']:.3f}">
    <!-- {gid}: {g['idea']} | forma: {g['forma']} -->
{fondo}    <style>
{regla}    </style>
    <script src="estilo/vendor/gsap.min.js"></script>
    <script>
      (function () {{
        var tl = gsap.timeline({{ paused: true }});
        window.__timelines = window.__timelines || {{}};
        window.__timelines["{gid}"] = tl;
      }})();
    </script>
  </div>
</template>
"""


def _index_html(res):
    ancho, alto = res["lienzo"]["ancho"], res["lienzo"]["alto"]
    capas = "\n".join(
        f'      <div id="{g["id"]}-capa" class="capa" data-composition-id="{g["id"]}"'
        f' data-composition-src="compositions/{g["id"]}.html" data-start="{g["desde_s"]:.3f}"'
        f' data-duration="{g["duracion_s"]:.3f}" data-track-index="1"></div>'
        for g in res["graficos"])
    return f"""<!doctype html>
<html lang="es">
  <head>
    <meta charset="UTF-8">
    <link rel="stylesheet" href="estilo/base.css">
    <script src="estilo/vendor/gsap.min.js"></script>
    <style>
      html, body {{ margin: 0; width: {ancho}px; height: {alto}px; overflow: hidden; background: transparent; }}
      #root {{ position: relative; width: {ancho}px; height: {alto}px; overflow: hidden; }}
      .capa {{ position: absolute; top: 0; left: 0; width: 100%; height: 100%; pointer-events: none; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-width="{ancho}" data-height="{alto}" data-start="0" data-duration="{res['duracion_s']:.3f}">
{capas}
      <script>window.__timelines = window.__timelines || {{}}; window.__timelines["main"] = gsap.timeline({{ paused: true }});</script>
    </div>
  </body>
</html>
"""


def _con_duracion(texto, gid, nueva):
    """Cambia SOLO el `data-duration` del elemento `<gid>`; lo demás del archivo queda igual."""
    m = re.search(r'<[^>]*data-composition-id="' + re.escape(gid) + r'"[^>]*>', texto)
    if not m:
        return texto, None
    etiqueta = m.group(0)
    d = re.search(r'data-duration="([^"]*)"', etiqueta)
    if not d:
        return texto, None
    try:
        vieja = float(d.group(1))
    except ValueError:
        return texto, None
    if abs(vieja - nueva) < 5e-4:
        return texto, None
    nueva_etiqueta = etiqueta[:d.start(1)] + f"{nueva:.3f}" + etiqueta[d.end(1):]
    return texto[:m.start()] + nueva_etiqueta + texto[m.end():], f"{vieja:g}"


def check_at(graficos):
    """Los segundos donde se mira el video con `hyperframes check` (S-059): por cada golpe,
    0,45 s después de que entra, y 0,45 s antes de que el gráfico sale. Los golpes a menos de
    0,05 s del fin se descartan (el gráfico ya no está completo). Dos decimales, ordenados,
    sin repetir."""
    tiempos = []
    for g in graficos:
        for go in g["golpes"]:
            t = g["desde_s"] + go["t"] + 0.45
            if t <= g["hasta_s"] - 0.05:
                tiempos.append(t)
        tiempos.append(g["hasta_s"] - 0.45)
    return ",".join(f"{t:.2f}" for t in sorted({round(t, 2) for t in tiempos}))


def _escribir(res, salida, kit, kit_pasado, iconos):
    salida.mkdir(parents=True, exist_ok=True)
    shutil.copytree(kit, salida / "estilo", dirs_exist_ok=True)
    avisos = []
    # Los pictogramas del proyecto (S-057), para que `<use href="iconos/iconos.svg#i-...">`
    # funcione en el proyecto copiado. Se pisan en cada corrida: la fuente manda.
    if iconos.is_file():
        (salida / "iconos").mkdir(exist_ok=True)
        shutil.copyfile(iconos, salida / "iconos" / "iconos.svg")
    else:
        avisos.append(f"AVISO sin pictogramas: falta {iconos}")
    comps = salida / "compositions"
    comps.mkdir(exist_ok=True)
    ancho, alto = res["lienzo"]["ancho"], res["lienzo"]["alto"]
    for g in res["graficos"]:
        ruta = comps / f"{g['id']}.html"
        if not ruta.exists():
            ruta.write_text(_esqueleto(g, ancho, alto), encoding="utf-8")
            continue
        texto = ruta.read_text(encoding="utf-8")
        nuevo, vieja = _con_duracion(texto, g["id"], g["duracion_s"])
        if nuevo != texto:
            ruta.write_text(nuevo, encoding="utf-8")
            avisos.append(f"AVISO {g['id']}: duración {vieja} → {g['duracion_s']:.3f}")
    ids = {g["id"] for g in res["graficos"]}
    avisos += [f"AVISO sobra compositions/{p.name}"
               for p in sorted(comps.glob("*.html")) if p.stem not in ids]
    (salida / "index.html").write_text(_index_html(res), encoding="utf-8")
    paquetes = {"check_at": check_at(res["graficos"]),
                "video": res["video"], "formato": res["formato"], "lienzo": res["lienzo"],
                "duracion_s": res["duracion_s"], "zona_segura": res["zona_segura"],
                "estilo_graficos": kit_pasado, "graficos": res["graficos"]}
    (salida / "paquetes.json").write_text(
        json.dumps(paquetes, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    motion = {"duration": res["duracion_s"],
              "assertions": [{"kind": "appearsBy", "selector": go["selector"],
                              "bySec": _num(g["desde_s"] + go["t"] + 0.4)}
                             for g in res["graficos"] for go in g["golpes"]]}
    (salida / "index.motion.json").write_text(
        json.dumps(motion, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return avisos


def _revisar(archivos):
    """Valida el plan en B06 sin rostro, sin kit y sin escribir nada (S-058)."""
    if len(archivos) != 3:
        print("ERROR: --revisar usa <visual-moments.json> <cortes.json> <style-system.json>",
              file=sys.stderr)
        return 1
    try:
        datos = _leer(archivos[0], "los momentos visuales")
        cortes = _leer(archivos[1], "los cortes")
        estilo = _leer(archivos[2], "el estilo")
        res, errores = _armar_todo(datos, cortes, {"muestras": []}, estilo)
    except (ErrorGraficos, KeyError, TypeError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    for g in res["graficos"]:
        print(f'{g["id"]} {g["desde_s"]:.3f}-{g["hasta_s"]:.3f} s '
              f'({g["duracion_s"]:.3f} s, {len(g["golpes"])} golpes)')
        for go in g["golpes"]:
            ancla = f'"{go["palabra"]}"' if go.get("palabra") else "—"
            print(f'    {g["desde_s"] + go["t"]:.2f} s  {ancla:<15}'
                  f'{go["texto"] or "—":<13}← {go["que"]}')
    for error in errores:
        print(error)
    if errores:
        print(f"FALLA {len(errores)} problemas")
        return 1
    print(f"OK {len(res['graficos'])} gráficos")
    return 0


def main(argv=None):
    p = argparse.ArgumentParser(
        description="Los momentos visuales → proyecto HyperFrames de los gráficos (A-023).")
    p.add_argument("archivos", nargs="+", metavar="ARCHIVO",
                   help="modo normal: <momentos> <cortes> <rostro> <estilo> <kit> <salida>, "
                        "donde <kit> es la carpeta del kit del estilo de gráficos "
                        "(estilos/graficos/<slug>/kit: ahí están base.css y "
                        "vendor/gsap.min.js), no la carpeta del estilo; "
                        "con --revisar: <momentos> <cortes> <estilo>")
    p.add_argument("--revisar", action="store_true",
                   help="valida el plan sin rostro, sin kit y sin escribir nada (B06)")
    p.add_argument("--iconos", metavar="ARCHIVO",
                   help="el iconos.svg del proyecto que se copia al proyecto de salida "
                        f"(por defecto {ICONOS})")
    args = p.parse_args(argv)
    if args.revisar:
        return _revisar(args.archivos)
    if len(args.archivos) != 6:
        print("ERROR: se esperan <momentos> <cortes> <rostro> <estilo> <kit> <salida> "
              "(o --revisar <momentos> <cortes> <estilo>)", file=sys.stderr)
        return 1
    momentos, ruta_cortes, ruta_rostro, ruta_estilo, kit, salida = args.archivos
    try:
        datos = _leer(momentos, "los momentos visuales")
        cortes = _leer(ruta_cortes, "los cortes")
        rostro = _leer(ruta_rostro, "el rostro de la persona")
        estilo = _leer(ruta_estilo, "el estilo")
        for falta in ("base.css", "vendor/gsap.min.js"):
            if not (Path(kit) / falta).is_file():
                # Si pasaron la carpeta del estilo (con `kit/` adentro), decirlo.
                if falta == "base.css" and (Path(kit) / "kit" / falta).is_file():
                    raise ErrorGraficos(
                        f"falta {Path(kit) / falta}: el quinto argumento es la carpeta "
                        f"del kit ({Path(kit) / 'kit'})")
                raise ErrorGraficos(f"falta {Path(kit) / falta}")
        res = armar(datos, cortes, rostro, estilo)
    except (ErrorGraficos, KeyError, TypeError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    avisos = _escribir(res, Path(salida), Path(kit), kit,
                       Path(args.iconos) if args.iconos else ICONOS)
    for g in res["graficos"]:
        print(f'{g["id"]} {g["desde_s"]:.3f}-{g["hasta_s"]:.3f} s '
              f'({g["duracion_s"]:.3f} s, {len(g["golpes"])} golpes)')
    for aviso in avisos:
        print(aviso)
    print(f'check --at {check_at(res["graficos"])}')
    print(f"OK {salida}")
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    sys.exit(main())
