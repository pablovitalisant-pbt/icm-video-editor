"""Reescribe la clave `estilo` de cada `props/*.json` con el style-system de un estilo (S-017).

    python props/sincronizar.py <slug>

Para que los props de demo (S-010 a S-016) no queden desactualizados respecto del
estilo (A-011) y sirvan para mirar cualquier estilo del repositorio. Sin argumento, o
con un slug que no existe, termina con error y no toca ningún archivo.
"""

import json
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]  # _sistema/remotion
ICM = RAIZ.parents[1]
PROPS = RAIZ / "props"
ESTILOS = ICM / "estilos" / "edicion"


def main(argv):
    if len(argv) != 2:
        print("uso: sincronizar.py <slug>", file=sys.stderr)
        return 2

    style_system = ESTILOS / argv[1] / "style-system.json"
    if not style_system.is_file():
        print("no existe el estilo: %s" % style_system, file=sys.stderr)
        return 2
    estilo = json.loads(style_system.read_text(encoding="utf-8"))

    # Se leen todos antes de escribir ninguno: un props roto no deja la carpeta a medias.
    archivos = sorted(PROPS.glob("*.json"))
    datos = [(p, json.loads(p.read_text(encoding="utf-8"))) for p in archivos]

    for props, contenido in datos:
        contenido["estilo"] = estilo
        props.write_text(json.dumps(contenido, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print("estilo de %s: %s" % (props.name, argv[1]))
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    raise SystemExit(main(sys.argv))
