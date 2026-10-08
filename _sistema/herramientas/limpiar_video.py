"""Borra los intermedios pesados de un video entregado y aprobado (A-035, S-092): solo lo
que las etapas vuelven a generar desde el material original; el plan, los textos, el código
de los gráficos y `final/` quedan. Por defecto no borra: lista. Solo biblioteca estándar.

    python limpiar_video.py <carpeta del video> [--aplicar]
"""

import argparse
import json
import os
import stat
import sys
from datetime import datetime
from pathlib import Path

MB = 1048576                                     # 1 MB
MEDIOS = {".mp4", ".mov", ".mkv", ".webm", ".wav", ".mp3", ".m4a", ".aac",
          ".png", ".jpg", ".jpeg"}
REPARSE = getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0)

# Carpeta, recursiva, extensiones (None = todas), prefijos del nombre con su etapa,
# etapa del resto, y nombres exactos que entran aunque su extensión no sea de medios.
REGLAS = [
    ("render/publico", True, None, {}, "B10", frozenset()),
    ("render", True, MEDIOS, {"candidato": "B10b"}, "B10", frozenset()),
    ("montaje", True, MEDIOS, {"corte-voz": "B09", "mezcla": "B09"}, "B08", frozenset()),
    ("graficos/critica", True, MEDIOS, {}, "B10c", frozenset()),
    ("graficos/autoeval", True, MEDIOS, {}, "B10c", frozenset()),
    ("fidelidad", True, MEDIOS, {}, "B10c", frozenset()),
    ("graficos/.fondo", True, None, {}, "B10b", frozenset()),
    ("graficos", False, {".webm", ".mp4", ".mov", ".png", ".jpg"}, {}, "B10b",
     frozenset({"capa.webm.json"})),
]


def es_enlace(p):
    """Un enlace simbólico o una unión de directorio: no es un archivo ni una carpeta real."""
    if p.is_symlink():
        return True
    # Una unión no la ve `is_symlink()`: se mira el punto de reanálisis, que es lo que la
    # distingue de una carpeta real y lo que impide seguirla hacia afuera del video.
    return bool(getattr(os.lstat(p), "st_file_attributes", 0) & REPARSE)


def etapa_de(rel):
    """La etapa que vuelve a generar ese archivo, o None si ninguna regla lo toca."""
    partes = rel.split("/")
    nombre = partes[-1].lower()
    for carpeta, recursiva, medios, prefijos, etapa, nombres in REGLAS:
        trozos = carpeta.split("/")
        if len(partes) <= len(trozos):
            continue
        if partes[:len(trozos)] != trozos or (not recursiva and len(partes) > len(trozos) + 1):
            continue
        if nombre in nombres:
            return etapa
        if medios is not None and Path(nombre).suffix not in medios:
            continue
        for prefijo, otra in prefijos.items():
            if nombre.startswith(prefijo):
                return otra
        return etapa
    return None


def recorrer(carpeta):
    """Los archivos a borrar (ruta relativa, etapa, ruta) y los enlaces saltados."""
    hallados, saltados = [], []
    for raiz, carpetas, archivos in os.walk(carpeta):
        for nombre in list(carpetas):
            if es_enlace(Path(raiz) / nombre):             # unión o enlace: no se sigue
                saltados.append((Path(raiz) / nombre).relative_to(carpeta).as_posix())
                carpetas.remove(nombre)
        for nombre in archivos:
            p = Path(raiz) / nombre
            if es_enlace(p):                               # no se borra ni se sigue
                saltados.append(p.relative_to(carpeta).as_posix())
                continue
            rel = p.relative_to(carpeta).as_posix()
            etapa = etapa_de(rel)
            if etapa:
                hallados.append((rel, etapa, p))
    return sorted(hallados), sorted(saltados)


def podar(carpeta, rel):
    """De `rel` dentro del video, las carpetas que quedaron vacías y ella misma."""
    raiz = carpeta / rel
    if not raiz.is_dir() or es_enlace(raiz):
        return

    def vaciar(d):
        for hija in [p for p in d.iterdir() if p.is_dir() and not es_enlace(p)]:
            vaciar(hija)                                   # de adentro hacia afuera
            try:
                hija.rmdir()
            except OSError:
                pass

    vaciar(raiz)
    try:
        raiz.rmdir()
    except OSError:
        pass


def anotar(carpeta, borrados, total):
    """Agrega una entrada al final de `limpieza.json`, sin tocar las anteriores."""
    ruta = carpeta / "limpieza.json"
    datos = (json.loads(ruta.read_text(encoding="utf-8")) if ruta.is_file()
             else {"video": carpeta.name, "limpiezas": []})
    datos["limpiezas"].append({"fecha": datetime.now().strftime("%Y-%m-%dT%H:%M:%S"),
                               "archivos": len(borrados), "bytes": total,
                               "borrados": borrados})
    ruta.write_text(json.dumps(datos, ensure_ascii=False, indent=2), encoding="utf-8")


def entregado(carpeta):
    """El motivo por el que no se puede limpiar, o None si el video está entregado."""
    final = carpeta / "final"
    if not (final / "FINAL.mp4").is_file():
        return "falta final/FINAL.mp4"
    if (final / "FINAL.mp4").stat().st_size == 0:
        return "final/FINAL.mp4 está vacío"
    if not (final / "REPORTE.md").is_file():
        return "falta final/REPORTE.md"
    if not (final / "qa-final.json").is_file():
        return "falta final/qa-final.json"
    try:
        datos = json.loads((final / "qa-final.json").read_text(encoding="utf-8"))
    except (ValueError, OSError):
        return "final/qa-final.json no es JSON válido"
    if not isinstance(datos, dict) or datos.get("ok") is not True:
        return 'final/qa-final.json no trae "ok": true'
    return None


def main(argv=None):
    parser = argparse.ArgumentParser(description="Limpia los intermedios de un video entregado.")
    parser.add_argument("carpeta", help="carpeta del video")
    parser.add_argument("--aplicar", action="store_true", help="borra (sin esto, solo lista)")
    args = parser.parse_args(argv)

    carpeta = Path(args.carpeta)
    if not carpeta.is_dir() or not (carpeta / "video.md").is_file():
        print("ERROR: no es la carpeta de un video: %s" % args.carpeta)
        return 2
    motivo = entregado(carpeta)
    if motivo:
        print("NO SE PUEDE LIMPIAR: %s" % motivo)
        return 1
    if args.aplicar and (carpeta / "limpieza.json").is_file():
        try:
            json.loads((carpeta / "limpieza.json").read_text(encoding="utf-8"))
        except (ValueError, OSError):
            print("NO SE PUEDE LIMPIAR: limpieza.json no es JSON válido")
            return 1

    hallados, saltados = recorrer(carpeta)
    for rel in saltados:
        print("SALTADO (enlace): %s" % rel)

    if not hallados:
        print("NADA QUE LIMPIAR")
        return 0

    if not args.aplicar:
        total = 0
        for rel, etapa, p in hallados:
            tam = p.stat().st_size
            total += tam
            print("%.1f MB  %s  (%s)" % (tam / MB, rel, etapa))
        print("SE PUEDE LIMPIAR: %d archivos, %.1f MB (con --aplicar)" % (len(hallados), total / MB))
        return 0

    borrados, total, fallos = [], 0, 0
    for rel, etapa, p in hallados:
        try:
            tam = p.stat().st_size
            p.unlink()
        except OSError as e:
            fallos += 1
            print("NO SE PUDO BORRAR: %s: %s" % (rel, e.strerror or e))
            continue
        borrados.append({"ruta": rel, "bytes": tam, "regenera": etapa})
        total += tam
    for rel in ("render/publico", "graficos/.fondo"):
        podar(carpeta, rel)
    if borrados:
        anotar(carpeta, borrados, total)
    if fallos:
        print("LIMPIEZA INCOMPLETA: %d borrados, %d sin borrar" % (len(borrados), fallos))
        return 1
    print("OK limpiado: %d archivos, %.1f MB; queda final/FINAL.mp4" % (len(borrados), total / MB))
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
