#!/usr/bin/env python
"""estilos.py (S-110): la lista de estilos listos y el estado de un estilo."""

import argparse
import json
import re
import sys
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

ETAPAS = [("A01", "ingesta.json"), ("A02", "analisis/reference-technical.json"),
          ("A03", "analisis/reference-transcript.json"), ("A04", "analisis/reference-visual.json"),
          ("A05", "analisis/reference-audio.json"), ("A06", "analisis/reference-narrative.json")]
FECHA = re.compile(r"^\d{4}-\d{2}-\d{2}")
SIN_FRONTMATTER = "estilo.md sin frontmatter"


def leer_estilo(carpeta):
    """El frontmatter de estilo.md, o (None, motivo)."""
    try:
        lineas = (carpeta / "estilo.md").read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError:
        return None, SIN_FRONTMATTER
    if not lineas or lineas[0].strip() != "---":
        return None, SIN_FRONTMATTER
    try:
        fin = next(i for i in range(1, len(lineas)) if lineas[i].strip() == "---")
    except StopIteration:
        return None, SIN_FRONTMATTER
    datos, clave = {}, None
    for linea in lineas[1:fin]:
        if linea.startswith("- ") and clave:
            datos[clave].append(linea[2:].strip())
        elif ":" in linea:
            k, _, v = linea.partition(":")
            k, v = k.strip(), v.strip()
            clave, datos[k] = (k, []) if not v else (None, v)
    return datos, None


def refs_de(d):
    refs = d.get("referencias")
    if refs is None:
        una = d.get("referencia")
        return [una] if isinstance(una, str) and una else []
    return [refs] if isinstance(refs, str) else [r for r in refs if r]


def fecha_de(d):
    a = d.get("aprobado")
    return a[:10] if isinstance(a, str) and FECHA.match(a) else None


def plural(n):
    return "1 referencia" if n == 1 else f"{n} referencias"


def ultimo(ruta):
    return str(ruta).replace("\\", "/").rstrip("/").split("/")[-1]


def lista(raiz):
    edicion, graficos, sin_terminar, motor_anterior = [], [], [], []
    for carpeta in sorted((raiz / "estilos" / "edicion").glob("*/")):
        datos, motivo = leer_estilo(carpeta)
        fecha = fecha_de(datos) if datos else None
        if datos is None or not fecha:
            sin_terminar.append((carpeta.name, "edicion", motivo or "sin aprobado"))
        elif not (carpeta / "style-system.json").exists():
            sin_terminar.append((carpeta.name, "edicion", "sin style-system.json"))
        else:
            edicion.append({"slug": carpeta.name, "nombre": datos.get("nombre") or carpeta.name,
                            "referencias": refs_de(datos), "aprobado": fecha})
    for carpeta in sorted((raiz / "estilos" / "graficos").glob("*/")):
        datos, motivo = leer_estilo(carpeta)
        fecha = fecha_de(datos) if datos else None
        if datos is None or not fecha:
            sin_terminar.append((carpeta.name, "graficos", motivo or "sin aprobado"))
        elif not str(datos.get("motor") or "").startswith("seek"):
            motor_anterior.append(carpeta.name)
        else:
            graficos.append({"slug": carpeta.name, "nombre": datos.get("nombre") or carpeta.name,
                             "referencias": refs_de(datos), "aprobado": fecha})
    for grupo in (edicion, graficos):
        grupo.sort(key=lambda e: e["slug"])
        grupo.sort(key=lambda e: e["aprobado"], reverse=True)
    return edicion, graficos, sin_terminar, motor_anterior


def imprimir_lista(raiz, como_json):
    edicion, graficos, sin_terminar, motor_anterior = lista(raiz)
    if como_json:
        print(json.dumps({"edicion": edicion, "graficos": graficos, "motor_anterior": motor_anterior,
                          "sin_terminar": [{"slug": s, "bloque": b, "motivo": m} for s, b, m in sin_terminar]},
                         ensure_ascii=False))
        return
    def grupo(titulo, items):
        filas = [f"{i}. {e['nombre']} ({e['slug']}) · {plural(len(e['referencias']))} · aprobado {e['aprobado']}"
                 for i, e in enumerate(items, 1)]
        return [titulo] + (filas or ["(ninguno)"])
    out = grupo("ESTILOS DE EDICIÓN", edicion) + grupo("ESTILOS DE GRÁFICOS", graficos)
    if sin_terminar:
        out.append("SIN TERMINAR")
        out += [f"- {s} ({b}): {m}" for s, b, m in sorted(sin_terminar, key=lambda x: (x[1], x[0]))]
    if motor_anterior:
        out += ["MOTOR ANTERIOR (no se usan)", "- " + ", ".join(motor_anterior)]
    print("\n".join(out))


def estado_edicion(raiz, slug, carpeta, datos):
    refs = refs_de(datos)
    out, pendiente = [f"{slug} (edicion) · {plural(len(refs))}"], None
    for ref in refs:
        falta = next(((e, a) for e, a in ETAPAS if not (raiz / ref / a).exists()), None)
        if falta:
            out.append(f"- {ref}: falta {falta[0]} ({falta[1]})")
            pendiente = pendiente or (ref, falta[0])
        else:
            out.append(f"- {ref}: A01-A06 listas")
    medidas = carpeta / "medidas.json"
    junta_falta = not medidas.exists()
    junta_vieja, faltan = False, []
    if not junta_falta:
        try:
            mrefs = [ultimo(r) for r in (json.loads(medidas.read_text(encoding="utf-8")).get("referencias") or [])]
        except Exception:
            mrefs = []
        faltan = sorted({ultimo(r) for r in refs} - set(mrefs))
        junta_vieja = set(mrefs) != {ultimo(r) for r in refs}
    junta_mal = junta_falta or junta_vieja
    if junta_falta:
        out.append("Estilo: falta medidas.json")
    elif junta_vieja:
        out.append(f"Estilo: medidas.json desactualizado (faltan: {', '.join(faltan)})")
    a07 = (carpeta / "EDITING_STYLE.md").exists()
    a08 = (carpeta / "style-system.json").exists()
    aprobado = fecha_de(datos) is not None
    if junta_mal:
        out.append("Estilo: A07, A08 y aprobado pendientes (junta desactualizada)")
    else:
        if not a07:
            out.append("Estilo: falta EDITING_STYLE.md")
        if not a08:
            out.append("Estilo: falta style-system.json")
        if not aprobado:
            out.append("Estilo: falta aprobado")
    if pendiente:
        sig = f"{pendiente[1]} con {pendiente[0]}"
    elif not refs:
        sig = "A01"
    elif junta_mal:
        sig = "junta"
    elif not a07:
        sig = "A07"
    elif not a08:
        sig = "A08"
    elif not aprobado:
        sig = "aprobado"
    else:
        sig = "nada, el estilo está listo"
    out.append(f"SIGUIENTE: {sig}")
    return out


def estado_graficos(slug, carpeta, datos):
    refs = refs_de(datos)
    out, falta_ref = [f"{slug} (graficos) · {plural(len(refs))}"], None
    for ref in refs:
        ruta = carpeta / ref
        llena = ruta.exists() and ((ruta.is_dir() and any(ruta.iterdir()))
                                   or (ruta.is_file() and ruta.stat().st_size > 0))
        out.append(f"- {ref}: la referencia está" if llena else f"- {ref}: la referencia no existe")
        falta_ref = falta_ref or (ref if not llena else None)
    guia = carpeta / "guia.md"
    guia_ok = guia.exists() and all(r in guia.read_text(encoding="utf-8", errors="replace") for r in refs)
    muestra = carpeta / "muestra"
    muestra_ok = muestra.is_dir() and any(muestra.iterdir())
    if not refs or falta_ref or not guia.exists():
        sig = "G01"
    elif not guia_ok:
        sig = "G01 de nuevo"
    elif not muestra_ok:
        sig = "G02"
    elif fecha_de(datos) is None:
        sig = "aprobado"
    else:
        sig = "nada, el estilo está listo"
    out.append(f"SIGUIENTE: {sig}")
    return out


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--lista", action="store_true")
    p.add_argument("--json", action="store_true")
    p.add_argument("--estado")
    p.add_argument("--raiz", default=".")
    args = p.parse_args()
    raiz = Path(args.raiz).resolve()
    estilos = raiz / "estilos"
    if args.estado:
        ed, gr = estilos / "edicion" / args.estado, estilos / "graficos" / args.estado
        out = []
        if (ed / "estilo.md").exists():
            datos, _ = leer_estilo(ed)
            out += estado_edicion(raiz, args.estado, ed, datos or {})
        if (gr / "estilo.md").exists():
            datos, _ = leer_estilo(gr)
            out += estado_graficos(args.estado, gr, datos or {})
        if not out:
            return 2
        print("\n".join(out))
        return 0
    if args.lista and estilos.exists():
        imprimir_lista(raiz, args.json)
        return 0
    return 2


if __name__ == "__main__":
    sys.exit(main())
