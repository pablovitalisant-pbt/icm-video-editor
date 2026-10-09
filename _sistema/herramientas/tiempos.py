"""Cuánto tarda cada etapa, sin contar la espera de la respuesta de la persona (S-130).
Cada etapa anota `inicio` y `fin`; una pausa para preguntar, `espera` y `sigue`. Todo va a
`<carpeta_video>/tiempos.tsv`, y `--resumen` arma `tiempos.json` y la tabla de cada etapa.
Uso: python tiempos.py <carpeta_video> inicio|fin|espera|sigue <etapa> [nota] | --resumen"""

import json
import os
import sys
from datetime import datetime
from pathlib import Path


class ErrorTiempos(Exception):
    """Un uso o un orden de eventos que no se puede anotar."""


def ahora():
    fijado = os.environ.get("TIEMPOS_AHORA")
    if not fijado:
        return datetime.now()
    try:
        return datetime.fromisoformat(fijado)
    except ValueError:
        raise ErrorTiempos(f"TIEMPOS_AHORA no es un ISO: {fijado}")


def leer(ruta):
    """El .tsv en orden: (instante, evento, etapa, nota)."""
    if not ruta.is_file():
        return []
    filas = []
    for linea in ruta.read_text(encoding="utf-8").splitlines()[1:]:
        campos = (linea.split("\t") + ["", "", "", ""])[:4]
        if campos[0]:
            filas.append((datetime.fromisoformat(campos[0]), *campos[1:]))
    return filas


def anotar(carpeta, evento, etapa, nota):
    ruta = carpeta / "tiempos.tsv"
    suyos = [ev for _, ev, e, _ in leer(ruta) if e == etapa]
    abierta = bool(suyos) and suyos[-1] in ("inicio", "espera", "sigue")
    espera = bool(suyos) and suyos[-1] == "espera"
    if evento == "inicio" and abierta:
        raise ErrorTiempos(f"{etapa} ya tiene un inicio abierto")
    if evento != "inicio" and not abierta:
        raise ErrorTiempos(f"{etapa} no tiene un inicio abierto")
    if evento == "sigue" and not espera:
        raise ErrorTiempos(f"{etapa} no tiene una espera abierta")
    if evento in ("espera", "fin") and espera:
        raise ErrorTiempos(f"{etapa} tiene una espera abierta (falta su sigue)")
    instante = ahora().isoformat(timespec="seconds")
    if not ruta.is_file():
        carpeta.mkdir(parents=True, exist_ok=True)
        ruta.write_text("instante\tevento\tetapa\tnota\n", encoding="utf-8")
    with ruta.open("a", encoding="utf-8", newline="") as archivo:
        archivo.write(f"{instante}\t{evento}\t{etapa}\t{nota}\n")
    print(f"OK {evento} {etapa} {instante}")
    return 0


def resumen(carpeta):
    filas = leer(carpeta / "tiempos.tsv")
    if not filas:
        raise ErrorTiempos(f"no hay tiempos en {carpeta}")
    etapas, abiertas, esperas = [], {}, {}
    for instante, evento, etapa, _ in filas:
        if evento == "inicio":
            actual = {"etapa": etapa, "inicio": instante, "fin": None, "espera_s": 0.0,
                      "vuelta": sum(1 for e in etapas if e["etapa"] == etapa) + 1}
            etapas.append(actual)
            abiertas[etapa] = actual
            esperas.pop(etapa, None)
        elif evento == "espera":
            esperas[etapa] = instante
        elif evento == "sigue":
            abiertas[etapa]["espera_s"] += (instante - esperas.pop(etapa)).total_seconds()
        else:
            abiertas.pop(etapa)["fin"] = instante
            esperas.pop(etapa, None)
    ultimo, primero = filas[-1][0], filas[0][0]
    for etapa, desde in esperas.items():
        abiertas[etapa]["espera_s"] += (ultimo - desde).total_seconds()
    for e in etapas:
        e["total_s"] = ((e["fin"] or ultimo) - e["inicio"]).total_seconds()
        e["trabajo_s"] = e["total_s"] - e["espera_s"]
        e["inicio"] = e["inicio"].isoformat(timespec="seconds")
        e["fin"] = e["fin"].isoformat(timespec="seconds") if e["fin"] else None
    total = (ultimo - primero).total_seconds()
    espera = sum(e["espera_s"] for e in etapas)
    (carpeta / "tiempos.json").write_text(json.dumps(
        {"etapas": etapas, "total_s": total, "espera_s": espera, "trabajo_s": total - espera},
        indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"{'etapa':<9}{'vuelta':>7}{'trabajo':>9}{'espera':>8}")
    for e in etapas:
        nombre = e["etapa"] + (" (abierta)" if e["fin"] is None else "")
        print(f"{nombre:<9}{e['vuelta']:>7}{e['trabajo_s'] / 60:>8.1f}{e['espera_s'] / 60:>8.1f}")
    print(f"Total: {(total - espera) / 60:.1f} min de trabajo + {espera / 60:.1f} min de espera")
    return 0


def main():
    if len(sys.argv) < 3:
        raise ErrorTiempos("uso: tiempos.py <carpeta_video> inicio|fin|espera|sigue <etapa> [nota] | --resumen")
    carpeta, resto = Path(sys.argv[1]), sys.argv[2:]
    if resto[0] == "--resumen":
        return resumen(carpeta)
    if resto[0] not in ("inicio", "fin", "espera", "sigue") or len(resto) < 2 or not resto[1]:
        raise ErrorTiempos(f"evento desconocido: {' '.join(resto)}")
    return anotar(carpeta, resto[0], resto[1], " ".join(resto[2:]))


if __name__ == "__main__":
    for flujo in (sys.stdout, sys.stderr):
        flujo.reconfigure(encoding="utf-8")
    try:
        sys.exit(main())
    except ErrorTiempos as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        sys.exit(2)
