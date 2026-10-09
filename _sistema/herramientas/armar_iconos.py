"""arma_iconos.py (S-057): el vocabulario de pictogramas de los gráficos.

De los SVG de `@phosphor-icons/core` (MIT) arma un `iconos-<peso>.svg` por peso (`thin`,
`light`, `regular`, `bold`, `fill` y `duotone`; `iconos.svg` es el `duotone`) con un
`<symbol id="i-<nombre>">` por pictograma (para usar con `<use href="iconos/iconos.svg#i-x"/>`)
y un `CATALOGO.txt` de una línea por pictograma para buscar por Grep.

El relleno y la línea salen de variables de CSS (`--icono-relleno`, `--icono-linea`), así el
pictograma toma los colores del estilo sin copiar sus trazos. El atributo `d` no se toca.

Solo biblioteca estándar. Uso:
    python armar_iconos.py [--paquete <carpeta>] [--metadatos <archivo.json>] [--salida <carpeta>]
"""

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent          # _sistema
PAQUETE_POR_DEFECTO = RAIZ / "hyperframes" / "node_modules" / "@phosphor-icons" / "core"
SALIDA_POR_DEFECTO = RAIZ / "hyperframes" / "iconos"

PATH_RE = re.compile(r"<path\b([^>]*?)/?>", re.S)
D_RE = re.compile(r'\bd="([^"]*)"')
OPACIDAD_RE = re.compile(r'\bopacity="([^"]*)"')

LINEA = 'fill="var(--icono-linea, currentColor)"'
RELLENO = 'fill="var(--icono-relleno, none)"'

# Los seis pesos del paquete y el sufijo de sus archivos (`regular` va sin sufijo).
PESOS = ("thin", "light", "regular", "bold", "fill", "duotone")
SUFIJO = {peso: ("" if peso == "regular" else f"-{peso}") for peso in PESOS}


def leer_svg(ruta):
    """Los `<path>` del archivo, en orden, como (d, es_relleno). [] si no se puede leer."""
    try:
        texto = ruta.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return []
    paths = []
    for attrs in PATH_RE.findall(texto):
        m = D_RE.search(attrs)
        if not m:
            continue
        op = OPACIDAD_RE.search(attrs)
        paths.append((m.group(1), bool(op) and op.group(1).strip() == "0.2"))
    return paths


def metadatos_del_paquete(paquete):
    """La lista `icons` del paquete, corriendo node con la carpeta de trabajo correcta."""
    carpeta = paquete.resolve()
    while carpeta != carpeta.parent and not (carpeta / "node_modules").is_dir():
        carpeta = carpeta.parent
    cmd = ["node", "-e",
           "import('@phosphor-icons/core').then(m=>console.log(JSON.stringify(m.icons)))"]
    r = subprocess.run(cmd, cwd=str(carpeta), capture_output=True, text=True,
                       encoding="utf-8")
    if r.returncode != 0:
        print(r.stderr.strip() or "node falló", file=sys.stderr)
        raise SystemExit(2)
    return json.loads(r.stdout)


def version_del_paquete(paquete):
    try:
        return json.loads((paquete / "package.json").read_text(encoding="utf-8"))["version"]
    except (OSError, ValueError, KeyError):
        return "?"


def texto_iconos(pictogramas, con_relleno=True):
    """El SVG del peso: solo `duotone` tiene zona de relleno; en los demás todo es línea."""
    partes = ['<svg xmlns="http://www.w3.org/2000/svg">']
    for nombre, paths in pictogramas:
        partes.append(f'<symbol id="i-{nombre}" viewBox="0 0 256 256">')
        for d, es_relleno in paths:
            partes.append(f'<path d="{d}" {RELLENO if con_relleno and es_relleno else LINEA}/>')
        partes.append("</symbol>")
    partes.append("</svg>")
    return "\n".join(partes) + "\n"


def del_peso(carpeta, peso, nombres):
    """Los (nombre, paths) del peso: un nombre entra solo si su archivo existe."""
    salida = []
    for nombre in nombres:
        paths = leer_svg(carpeta / f"{nombre}{SUFIJO[peso]}.svg")
        if paths:
            salida.append((nombre, paths))
    return salida


def texto_catalogo(pictogramas, version, por_nombre):
    lineas = [
        "# Catálogo de pictogramas de los gráficos: qué es cada cosa que un gráfico puede nombrar.",
        f"# Phosphor Icons {version} (MIT), peso duotone. Buscar por lo que es la cosa.",
        '# Usar: <use href="iconos/iconos.svg#i-<nombre>"/>; hay un archivo por peso'
        ' (iconos-<peso>.svg)',
    ]
    for nombre, _ in pictogramas:
        meta = por_nombre.get(nombre, {})
        categorias = ",".join(meta.get("categories", []))
        tags = ",".join(t for t in meta.get("tags", []) if not t.startswith("*"))
        lineas.append(f"{nombre} | {categorias} | {tags}")
    return "\n".join(lineas) + "\n"


def escribir(ruta, texto):
    with open(ruta, "w", encoding="utf-8", newline="\n") as f:
        f.write(texto)


def main(argv=None):
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")   # las rutas traen tildes y ñ
    ap = argparse.ArgumentParser(description="Arma el iconos.svg y el CATALOGO.txt de los gráficos.")
    ap.add_argument("--paquete", type=Path, default=PAQUETE_POR_DEFECTO)
    ap.add_argument("--metadatos", type=Path, default=None)
    ap.add_argument("--salida", type=Path, default=SALIDA_POR_DEFECTO)
    args = ap.parse_args(argv)

    duotone = args.paquete / "assets" / "duotone"
    if not duotone.is_dir():
        print(f"Falta la carpeta {duotone}", file=sys.stderr)
        return 2

    pictogramas = []
    for ruta in sorted(duotone.glob("*-duotone.svg")):
        paths = leer_svg(ruta)
        if not paths:
            print(f"AVISO sin <path>, no entra: {ruta.name}")
            continue
        pictogramas.append((ruta.name[: -len("-duotone.svg")], paths))
    pictogramas.sort(key=lambda p: p[0])

    if not pictogramas:
        print(f"No hay pictogramas en {duotone}", file=sys.stderr)
        return 2

    if args.metadatos is not None:
        lista = json.loads(args.metadatos.read_text(encoding="utf-8"))
    else:
        lista = metadatos_del_paquete(args.paquete)
    por_nombre = {m["name"]: m for m in lista if isinstance(m, dict) and "name" in m}

    args.salida.mkdir(parents=True, exist_ok=True)
    nombres = [nombre for nombre, _ in pictogramas]
    conteos = []
    for peso in PESOS:
        if peso == "duotone":
            del_actual = pictogramas
        else:
            carpeta = args.paquete / "assets" / peso
            if not carpeta.is_dir():
                print(f"AVISO falta la carpeta {carpeta}, sigo sin el peso {peso}")
                conteos.append(f"{peso} 0")
                continue
            del_actual = del_peso(carpeta, peso, nombres)
        escribir(args.salida / f"iconos-{peso}.svg",
                 texto_iconos(del_actual, con_relleno=peso == "duotone"))
        conteos.append(f"{peso} {len(del_actual)}")
    escribir(args.salida / "iconos.svg", texto_iconos(pictogramas))
    escribir(args.salida / "CATALOGO.txt",
             texto_catalogo(pictogramas, version_del_paquete(args.paquete), por_nombre))
    print(f"OK {len(pictogramas)} pictogramas → {args.salida} "
          f"(pesos: {', '.join(conteos)})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
