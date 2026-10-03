#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Control mecanico de la regla A-007: comprobado = integrado.

Dice, sin interpretacion, si el ICM tiene algo marcado como terminado que no
quedo integrado. Solo lee. Uso:

    python _construccion/verificar.py [--raiz <carpeta>]
"""
import argparse
import re
import subprocess
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")

SECCIONES = ("Entradas", "Proceso", "Salidas", "Revisión", "Medido")
EXTENSIONES = (".py", ".ps1", ".js", ".mjs", ".ts", ".tsx")
ESTADOS = {"plan", "en curso", "documentada"}
RE_ID = re.compile(r"^(S00|[ABGMU][0-9]{2}b?)$")


def celdas_etapas(texto_estado):
    """Filas de la seccion '## Etapas'. Lanza ValueError si falta."""
    m = re.search(r"^##[ \t]+Etapas[ \t]*$(.*?)(?=^##[ \t]|\Z)",
                  texto_estado, re.MULTILINE | re.DOTALL)
    if not m:
        raise ValueError("ESTADO.md sin sección '## Etapas'")
    filas = []
    for linea in m.group(1).splitlines():
        if not linea.lstrip().startswith("|"):
            continue
        celdas = [c.strip().strip("`").strip() for c in linea.strip().strip("|").split("|")]
        if len(celdas) != 4 or not RE_ID.match(celdas[0]):
            continue  # encabezado, fila |---| o tabla ajena (ej. Slices)
        filas.append(celdas)
    return filas


def secciones_de(texto):
    return [m.group(1) for m in re.finditer(r"^##[ \t]+(.+?)[ \t]*$", texto, re.MULTILINE)]


def scripts_citados(texto):
    for bloque in re.findall(r"`([^`]+)`", texto):
        for token in bloque.split():
            if token.endswith(EXTENSIONES) and not any(c in token for c in "<>*") \
                    and "NNN" not in token:
                yield token


def revisar(raiz):
    errores, avisos = [], []

    estado_path = raiz / "_construccion" / "ESTADO.md"
    if not estado_path.is_file():
        return [f"ERROR: falta {estado_path}"], avisos
    try:
        filas = celdas_etapas(estado_path.read_text(encoding="utf-8"))
    except ValueError as e:
        return [f"ERROR: {e}"], avisos

    claude_path = raiz / "CLAUDE.md"
    claude = claude_path.read_text(encoding="utf-8") if claude_path.is_file() else ""

    documentadas = {}
    for id_, _, _, estado_crudo in filas:
        estado = estado_crudo.lower()
        documentadas[id_] = estado
        if estado not in ESTADOS:
            errores.append(f"ERROR {id_}: estado desconocido '{estado_crudo}'")
            continue

        if id_ == "S00":
            if estado == "documentada":
                ctx = raiz / "_sistema" / "herramientas" / "CONTEXT.md"
                if not ctx.is_file():
                    errores.append("ERROR S00: falta _sistema/herramientas/CONTEXT.md")
                elif "Medido" not in [s[:6] for s in secciones_de(ctx.read_text(encoding="utf-8"))]:
                    errores.append("ERROR S00: _sistema/herramientas/CONTEXT.md sin sección 'Medido'")
            continue

        if estado != "documentada":
            continue

        carpetas = [p for p in raiz.glob(f"etapas/{id_}_*") if p.is_dir()]
        if len(carpetas) != 1:
            errores.append(f"ERROR {id_}: falta etapas/{id_}_*/CONTEXT.md" if not carpetas
                           else f"ERROR {id_}: hay {len(carpetas)} carpetas etapas/{id_}_*")
        else:
            carpeta = carpetas[0]
            ctx = carpeta / "CONTEXT.md"
            if not ctx.is_file():
                errores.append(f"ERROR {id_}: falta etapas/{id_}_*/CONTEXT.md")
            else:
                texto = ctx.read_text(encoding="utf-8")
                encabezados = secciones_de(texto)
                for seccion in SECCIONES:
                    if not any(h.startswith(seccion) for h in encabezados):
                        errores.append(f"ERROR {id_}: CONTEXT.md sin sección '{seccion}'")
                for token in scripts_citados(texto):
                    rel = token.replace("\\", "/")
                    if not (raiz / rel).exists() and not (carpeta / rel).exists():
                        errores.append(f"ERROR {id_}: no existe el script '{token}'")

        if f"etapas/{id_}_" not in claude:
            errores.append(f"ERROR {id_}: documentada pero no enrutada en CLAUDE.md")

    for id_ in re.findall(r"etapas/(S00|[ABGMU][0-9]{2}b?)_", claude):
        if documentadas.get(id_) != "documentada":
            errores.append(f"ERROR {id_}: enrutada en CLAUDE.md antes de estar documentada")

    if (raiz / ".git").exists():
        r = subprocess.run(["git", "-C", str(raiz), "status", "--porcelain"],
                           capture_output=True, text=True, encoding="utf-8")
        n = len([l for l in r.stdout.splitlines() if l.strip()]) if r.returncode == 0 else 0
        if n:
            avisos.append(f"AVISO: cambios sin commit: {n} archivos")

    return errores, avisos


def main():
    parser = argparse.ArgumentParser(description="Control mecánico de A-007.")
    parser.add_argument("--raiz", default=str(Path(__file__).resolve().parent.parent),
                        help="carpeta del ICM (por defecto la padre de _construccion)")
    raiz = Path(parser.parse_args().raiz)

    errores, avisos = revisar(raiz)
    for linea in errores + avisos:
        print(linea)
    if errores:
        print(f"FALLA: {len(errores)} errores")
        return 1
    print("OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
