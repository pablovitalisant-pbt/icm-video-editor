"""Inventario de la carpeta del raw (B01): la recorre SIN tocar nada y escribe, por archivo,
el tipo, el tamaño, la ficha técnica de videos y audios (tecnico.describir), el tamaño de las
imágenes y los avisos para el agente (v2 §10 pasos 25-26; C-2, C-5).
Uso: python inventario.py <carpeta> <salida.json>"""

import argparse
import json
import sys
from pathlib import Path

from PIL import Image

from tecnico import ErrorTecnico, describir

# ponytail: extensión -> tipo, en el orden del contrato; "otro" es el resto.
TIPOS = {"video": {".mp4", ".mov", ".mkv", ".webm", ".avi", ".m4v", ".mts"},
         "audio": {".wav", ".mp3", ".m4a", ".aac", ".flac", ".ogg"},
         "imagen": {".png", ".jpg", ".jpeg", ".webp", ".gif"},
         "documento": {".md", ".txt", ".pdf", ".docx", ".pptx", ".key", ".srt", ".vtt"}}


class ErrorInventario(Exception):
    """Falla esperada: se avisa por stderr, se sale con código 1 y NO se escribe el JSON."""


def tipo_de(ruta):
    extension = ruta.suffix.lower()
    for tipo, extensiones in TIPOS.items():
        if extension in extensiones:
            return tipo
    return "otro"


def _entrada(ruta, base):
    entrada = {"ruta": ruta.relative_to(base).as_posix(), "tipo": tipo_de(ruta),
               "tamano_bytes": ruta.stat().st_size}
    try:
        if entrada["tipo"] in ("video", "audio"):
            entrada["ficha"] = describir(ruta)
        elif entrada["tipo"] == "imagen":
            with Image.open(ruta) as imagen:  # solo lee la cabecera: no carga el bitmap
                entrada["ancho"], entrada["alto"] = imagen.size
    except (ErrorTecnico, OSError, ValueError) as exc:
        entrada["error"] = str(exc)
    return entrada


def _duracion(entrada):
    ficha = entrada.get("ficha") or {}
    return ((ficha.get("video") or {}).get("duracion_s")
            or (ficha.get("contenedor") or {}).get("duracion_s") or 0.0)


def _avisos(entradas):
    """Textos para el agente; cada uno nombra el archivo (C-5)."""
    avisos = []
    videos = [e for e in entradas if e["tipo"] == "video" and "error" not in e]
    for entrada in entradas:
        if "error" in entrada:
            avisos.append(f"{entrada['ruta']}: no se pudo leer ({entrada['error']})")
            continue
        if entrada["tipo"] == "video":
            ficha = entrada.get("ficha") or {}
            video = ficha.get("video")
            if video is None:
                continue
            if (ficha.get("tiempo") or {}).get("base") == "vfr":
                avisos.append(f"{entrada['ruta']}: frame rate variable, puede haber cuadros "
                              "repetidos o faltantes")
            if video.get("rotacion"):
                avisos.append(f"{entrada['ruta']}: rotación {video['rotacion']} en metadata "
                              "(las dimensiones de la ficha ya están corregidas)")
            if not ficha.get("audio"):
                avisos.append(f"{entrada['ruta']}: sin pista de audio")
    if len(videos) > 1:
        avisos.append(f"más de un video ({len(videos)}): pueden ser varias cámaras o tomas; "
                      "sincronizar antes de transcribir (C-5)")
    if videos:
        for entrada in entradas:
            if entrada["tipo"] == "audio" and "error" not in entrada:
                avisos.append(f"{entrada['ruta']}: audio suelto junto a videos, puede ser "
                              "audio grabado aparte (C-5)")
    return avisos


def inventario(carpeta, salida):
    if not carpeta.is_dir():
        raise ErrorInventario(f"no existe la carpeta: {carpeta}")
    destino = salida.resolve()
    archivos = sorted(
        (p for p in carpeta.rglob("*") if p.is_file() and p.resolve() != destino),
        key=lambda p: p.relative_to(carpeta).as_posix())
    if not archivos:
        raise ErrorInventario(f"la carpeta no tiene archivos que inventariar: {carpeta}")

    entradas = [_entrada(p, carpeta) for p in archivos]
    resumen = {tipo: sum(1 for e in entradas if e["tipo"] == tipo)
               for tipo in (*TIPOS, "otro")}
    resumen["duracion_video_s"] = round(
        sum(_duracion(e) for e in entradas if e["tipo"] == "video"), 3)
    datos = {"carpeta": str(carpeta.resolve()), "archivos": entradas,
             "resumen": resumen, "avisos": _avisos(entradas)}

    salida.parent.mkdir(parents=True, exist_ok=True)
    salida.write_text(json.dumps(datos, indent=2, ensure_ascii=False) + "\n",
                      encoding="utf-8")
    return datos


def main(argv=None):
    parser = argparse.ArgumentParser(description="Inventario de la carpeta del raw (B01).")
    parser.add_argument("carpeta")
    parser.add_argument("salida")
    args = parser.parse_args(argv)
    try:
        datos = inventario(Path(args.carpeta), Path(args.salida))
    except ErrorInventario as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    print(f"OK {args.salida}")
    print(json.dumps(datos["resumen"], ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    sys.exit(main())
