"""Dice si el kit de motion graphics esta instalado, en su version fija (S-165).

El kit vive fuera del ICM, en `motion-graphics`; este modulo lo encuentra en
este orden: `--raiz`, la variable `MG_ROOT` del proceso, la de usuario de
Windows y la carpeta Documentos real (API de Windows, no `~\\Documents`). No
cambia nada: no hace checkout ni instala.
"""

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

KIT_JSON = Path(__file__).resolve().parents[1] / "kit" / "kit.json"
PERFIL_JSON = KIT_JSON.parent / "perfil.json"


def perfil(ruta=None):
    """El perfil del equipo (S-174); {} si falta o no es JSON."""
    try:
        return json.loads(Path(ruta or PERFIL_JSON).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def documentos():
    """Carpeta Documentos real del usuario (puede estar en OneDrive)."""
    if os.name != "nt":
        return None
    try:
        import ctypes
        from ctypes import wintypes

        class GUID(ctypes.Structure):
            _fields_ = [("d1", wintypes.DWORD), ("d2", wintypes.WORD),
                        ("d3", wintypes.WORD), ("d4", ctypes.c_ubyte * 8)]

        # FOLDERID_Documents {FDD39AD0-238F-46AF-ADB4-6C85480369C7}
        carpeta = GUID(0xFDD39AD0, 0x238F, 0x46AF,
                       (ctypes.c_ubyte * 8)(0xAD, 0xB4, 0x6C, 0x85,
                                            0x48, 0x03, 0x69, 0xC7))
        ruta = ctypes.c_wchar_p()
        ctypes.windll.ole32.CoInitialize(None)
        try:
            fallo = ctypes.windll.shell32.SHGetKnownFolderPath(
                ctypes.byref(carpeta), 0, None, ctypes.byref(ruta))
            return Path(ruta.value) if fallo == 0 else None
        finally:
            ctypes.windll.ole32.CoTaskMemFree(
                ctypes.cast(ruta, ctypes.c_void_p))
    except Exception:
        return None


def mg_root_usuario():
    """MG_ROOT del usuario de Windows (registro HKCU\\Environment)."""
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment") as clave:
            return winreg.QueryValueEx(clave, "MG_ROOT")[0]
    except OSError:
        return None


def raiz_del_kit(indicada=None):
    if indicada:
        return Path(indicada)
    for valor in (os.environ.get("MG_ROOT"), mg_root_usuario()):
        if valor:
            return Path(os.path.expandvars(valor))
    return (documentos() or Path.home()) / "motion-graphics"


def _git(carpeta, *args):
    """Salida de git, "" si fallo, None si git no esta en PATH."""
    ejecutable = shutil.which("git")
    if not ejecutable:
        return None
    hecho = subprocess.run([ejecutable, "-C", str(carpeta), *args],
                           capture_output=True, text=True, encoding="utf-8",
                           errors="replace")
    return hecho.stdout.strip() if hecho.returncode == 0 else ""


def _tiene_playwright(carpeta):
    """Playwright en su carpeta o en la carpeta que indique su SKILL.md."""
    candidatas = [carpeta / "node_modules" / "playwright"]
    try:
        texto = (carpeta / "SKILL.md").read_text(encoding="utf-8")
    except OSError:
        texto = ""
    for hallado in re.finditer(r"[^\s`\"'()]+node_modules", texto):
        candidatas.append(carpeta / hallado.group(0) / "playwright")
    return any(candidata.is_dir() for candidata in candidatas)


def revisar(raiz, sin_musica=False):
    try:
        kit = json.loads(KIT_JSON.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {"ok": False, "raiz": str(raiz), "commit_fijo": None,
                "commit_instalado": None, "herramientas": {},
                "problemas": [f"FALTA {KIT_JSON}: corre el instalador del ICM"]}

    fijo = kit["commit"]
    herramientas = {nombre: None for nombre in kit.get("herramientas", {})}
    problemas = []
    instalado = ""

    if not raiz.is_dir():
        problemas.append(f"FALTA el kit en {raiz}: corre el instalador del ICM")
        return {"ok": False, "raiz": str(raiz), "commit_fijo": fijo,
                "commit_instalado": None, "herramientas": herramientas,
                "problemas": problemas}

    skill = raiz / "skill"
    if not skill.is_dir():
        problemas.append(f"FALTA el kit en {raiz}: corre el instalador del ICM")
    else:
        obtenido = _git(skill, "rev-parse", "HEAD")
        if obtenido is None:
            problemas.append("FALTA git: corre el instalador del ICM")
        elif not obtenido:
            problemas.append(
                f"VERSION sin commit distinta de la fija {fijo}: "
                "corre el instalador del ICM")
        else:
            instalado = obtenido
            if obtenido != fijo:
                problemas.append(
                    f"VERSION {obtenido} distinta de la fija {fijo}: "
                    "corre el instalador del ICM")

    for nombre, relativa in kit.get("herramientas", {}).items():
        carpeta = raiz / Path(relativa)
        if not (carpeta / "SKILL.md").is_file():
            if not (sin_musica and nombre == "acestep"):
                problemas.append(f"FALTA {nombre}")
            continue
        herramientas[nombre] = str(carpeta)
        if nombre == "motion-broll" and not _tiene_playwright(carpeta):
            problemas.append("FALTA Playwright de motion-broll")

    return {"ok": not problemas, "raiz": str(raiz), "commit_fijo": fijo,
            "commit_instalado": instalado or None,
            "herramientas": herramientas, "problemas": problemas}


def principal(argv=None):
    analizador = argparse.ArgumentParser(
        description="Comprueba el kit de motion graphics en su version fija.")
    grupo = analizador.add_mutually_exclusive_group(required=True)
    grupo.add_argument("--verificar", action="store_true")
    grupo.add_argument("--ruta", metavar="HERRAMIENTA")
    grupo.add_argument("--json", action="store_true")
    analizador.add_argument("--raiz")
    analizador.add_argument("--perfil")
    args = analizador.parse_args(argv)
    raiz = raiz_del_kit(args.raiz)

    if args.ruta:
        try:
            kit = json.loads(KIT_JSON.read_text(encoding="utf-8"))
            relativa = kit["herramientas"][args.ruta]
        except (OSError, ValueError, KeyError):
            print(f"FALTA {args.ruta}: no esta en kit.json", file=sys.stderr)
            return 1
        carpeta = raiz / Path(relativa)
        if not (carpeta / "SKILL.md").is_file():
            print(f"FALTA {args.ruta}", file=sys.stderr)
            return 1
        print(carpeta.resolve())
        return 0

    datos = revisar(raiz, sin_musica=not perfil(args.perfil).get("musica_ia", True))
    if args.json:
        print(json.dumps(datos, ensure_ascii=False, indent=2))
        return 0 if datos["ok"] else 1

    if datos["ok"]:
        print(f"OK kit {datos['commit_instalado'][:8]} en {datos['raiz']}")
    for problema in datos["problemas"]:
        print(problema)
    return 0 if datos["ok"] else 1


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    sys.exit(principal())
