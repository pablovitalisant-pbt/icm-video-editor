"""revisar_kit.py (S-051, S-052, S-060, S-062) — un gráfico usa del kit solo lo que existe.

Un `var(--nombre)` que no está en el kit no da error: lint y check pasan y el
navegador usa el valor por defecto. Esto lo dice antes del render, en un
proyecto HyperFrames del ICM (B10b, G02, U02).

Controles sobre `index.html` y `compositions/*.html`:
variable (S-051), clase (S-051), color (S-052: ningún color escrito a mano),
marca (S-060: `data-layout-allow-overflow`/`-occlusion` no se permiten),
icono (S-060: cada pictograma usado existe en `iconos/iconos.svg`),
dibujo (S-062: cada pictograma que el plan pide está en su gráfico y mide lo
que el kit exige, `--dibujo-min`) y
prohibido (S-078: nada que dependa del reloj, del azar o de lo ya pintado).
Con `--check` se suman los hallazgos de `hyperframes check --json` (S-060):
todos cuentan, de cualquier severidad.

Uso: python revisar_kit.py <carpeta del proyecto> [--check <check.json>] [--salida <archivo.json>]
Sale 0 si no hay problemas, 1 si hay y 2 si la carpeta no es un proyecto (o el
`--check` no trae un JSON con `layout`).
"""

import argparse
import difflib
import json
import re
import sys
from pathlib import Path

CORTE = 0.6                                     # parecido mínimo para sugerir
COMENTARIO = re.compile(r"/\*.*?\*/|<!--.*?-->", re.S)
# --x: valor / "--x": valor. El valor no cruza línea, `}` ni comilla: si no, una
# declaración se come a la siguiente (S-052).
DECLARA = re.compile(r"(--[A-Za-z0-9_-]+)\s*['\"]?\s*:\s*([^;\n}\"']*)")
SETPROP = re.compile(r"setProperty\(\s*['\"](--[A-Za-z0-9_-]+)")
USA_VAR = re.compile(r"var\(\s*(--[A-Za-z0-9_-]+)")             # con o sin reserva
CLASE_KIT = re.compile(r"\.(k-[A-Za-z0-9_-]+)")
CLASE_HTML = re.compile(r"class\s*=\s*(['\"])(.*?)\1", re.S)

# --- color escrito a mano (S-052) ---
# `#` + 3, 4, 6 u 8 dígitos, que no sea una entidad HTML (`&#8226;`) ni un
# selector (`#bad-g1`, `url(#abc-grad)`): después no puede seguir letra, dígito, - ni _.
HEX = re.compile(r"(?<!&)#([0-9a-fA-F]{8}|[0-9a-fA-F]{6}|[0-9a-fA-F]{4}|[0-9a-fA-F]{3})"
                 r"(?![0-9A-Za-z_-])")
VALOR_HEX = re.compile(r"#(?:[0-9a-fA-F]{8}|[0-9a-fA-F]{6}|[0-9a-fA-F]{4}|[0-9a-fA-F]{3})")
FUNCION = re.compile(r"(?<![A-Za-z0-9_-])(rgba|rgb|hsla|hsl)\(")     # `xrgb(` no cuenta
NOMBRE = re.compile(
    r"(?<![A-Za-z0-9_-])"
    r"(background-color|border-color|stop-color|backgroundColor|borderColor"
    r"|fill|stroke|color|background)\s*[=:]\s*[\"']?\s*"
    r"(white|black|red|green|blue|yellow|orange|purple|pink|gray|grey)(?![A-Za-z0-9_-])")
NOMBRES_HEX = {"white": "#FFFFFF", "black": "#000000"}   # los demás nombres: sin sugerencia

# --- disposición, marcas y pictogramas (S-060) ---
# Las marcas que tapan un hallazgo del check. `data-layout-allow-overlap` no
# está: un sticker sobre otro es una decisión, no un problema escondido.
MARCAS = {
    "data-layout-allow-overflow":
        "el texto tiene que entrar en su bloque; agrandar el bloque o achicar la letra",
    "data-layout-allow-occlusion":
        "el texto no se puede tapar con una marca; subirlo o correr lo que lo tapa",
}
MARCA = re.compile(r"\b(" + "|".join(MARCAS) + r")\b")
USO_ICONO = re.compile(r"(?:xlink:)?href\s*=\s*(['\"])iconos/iconos\.svg#(i-[A-Za-z0-9_-]+)\1")
ID_ICONO = re.compile(r"""id\s*=\s*["'](i-[A-Za-z0-9_-]+)["']""")
CAMPOS_JSON = ("archivo", "tipo", "nombre", "sugerencia", "veces")

# --- lo que el render no puede reproducir (S-078) ---
# El render pinta cada cuadro por separado: nada puede depender del reloj, del
# azar ni de lo que se pintó antes. Cada aparición es un problema; `nombre` es lo
# que se informa (None = lo que captura el paréntesis del patrón) y el texto dice
# qué usar en su lugar. La palabra suelta en un comentario o en un texto visible
# no cuenta: el texto ya llega sin comentarios y las propiedades piden sus `:`.
PROHIBIDOS = (
    (re.compile(r"(?<![\w.#])(transition(?:-[a-z-]+)?)\s*:"), None,
     "animar con la línea de tiempo de GSAP"),
    (re.compile(r"(?<![\w.#])(animation(?:-[a-z-]+)?)\s*:"), None,
     "animar con la línea de tiempo de GSAP"),
    (re.compile(r"(@keyframes)\b"), None,
     "animar con la línea de tiempo de GSAP"),
    (re.compile(r"(setTimeout\()"), None,
     "poner el cambio en la línea de tiempo, en su segundo"),
    (re.compile(r"(setInterval\()"), None,
     "poner el cambio en la línea de tiempo, en su segundo"),
    (re.compile(r"(requestAnimationFrame\()"), None,
     "poner el cambio en la línea de tiempo, en su segundo"),
    (re.compile(r"(Math\.random\()"), None, "un valor fijo escrito en el gráfico"),
    (re.compile(r"(Date\.now\()"), None, "el tiempo de la línea de tiempo"),
    (re.compile(r"(new Date\()"), None, "el tiempo de la línea de tiempo"),
    (re.compile(r"['\"]?repeat['\"]?\s*:\s*-1\b"), "repeat: -1",
     "una cantidad fija de repeticiones que termina antes de la salida"),
    (re.compile(r"(?<![\w.#])(will-change)\s*:"), None,
     "transformaciones 2D (x, y, scale, rotation)"),
    (re.compile(r"(translate3d\()"), None,
     "transformaciones 2D (x, y, scale, rotation)"),
    (re.compile(r"(translateZ\()"), None,
     "transformaciones 2D (x, y, scale, rotation)"),
)


def hallazgos_prohibidos(texto):
    """(posición, nombre, sugerencia) de cada aparición, en orden de aparición (S-078)."""
    return sorted((m.start(), nombre or m.group(1), sugerencia)
                  for patron, nombre, sugerencia in PROHIBIDOS
                  for m in patron.finditer(texto))

# --- los pictogramas que pide el plan (S-062) ---
# Solo un `<use>` del proyecto: un `href` en otro elemento no dibuja el pictograma.
USE_ICONO = re.compile(
    r"<use\b[^>]*?(?:xlink:)?href\s*=\s*(['\"])iconos/iconos\.svg#(i-[A-Za-z0-9_-]+)\1", re.S)
SVG_ABRE = re.compile(r"<svg\b[^>]*>", re.S)                 # atributos en varias líneas
ANCHO = re.compile(r"(?<![A-Za-z0-9_-])width\s*=\s*['\"]?\s*([0-9.]+)(?:px)?")
ALTO = re.compile(r"(?<![A-Za-z0-9_-])height\s*=\s*['\"]?\s*([0-9.]+)(?:px)?")
NUMERO = re.compile(r"\s*([0-9.]+)")


class NoEsProyecto(Exception):
    """La carpeta no es un proyecto HyperFrames: mensaje por stderr y código 2."""


def sin_comentarios(texto):
    """Un nombre dentro de un comentario no cuenta ni como definición ni como uso."""
    return COMENTARIO.sub(" ", texto)


def leer(ruta):
    return sin_comentarios(ruta.read_text(encoding="utf-8-sig"))    # con o sin BOM


def kit(carpeta):
    """Lo que existe: variables (en orden, con su valor) y clases k- de estilo/*.css."""
    variables, clases = {}, set()
    for css in sorted((carpeta / "estilo").glob("*.css")):
        texto = leer(css)
        for m in DECLARA.finditer(texto):
            variables.setdefault(m.group(1), m.group(2).strip())
        clases |= {m.group(1) for m in CLASE_KIT.finditer(texto)}
    return variables, clases


def sugerir(nombre, candidatos):
    cerca = difflib.get_close_matches(nombre, sorted(candidatos), n=1, cutoff=CORTE)
    return cerca[0] if cerca else None


def hex_normal(valor):
    """`#abc` y `#aabbcc` son el mismo color; se muestra en mayúsculas."""
    digitos = valor[1:]
    if len(digitos) in (3, 4):
        digitos = "".join(c * 2 for c in digitos)
    return "#" + digitos.upper()


def sugerir_color(nombre, variables_kit):
    """Las variables del kit que valen ese color, en el orden del kit."""
    if nombre.startswith("#"):
        valor = nombre                                   # ya viene normalizado
    else:
        valor = NOMBRES_HEX.get(nombre)
    if not valor:
        return None
    iguales = [n for n, v in variables_kit.items()
               if VALOR_HEX.fullmatch(v) and hex_normal(v) == valor]
    return " o ".join(f"var({n})" for n in iguales) or None


def anotar_color(vistos, pos, nombre):
    """Una vez por archivo y color, contando las apariciones; el orden es el de aparición."""
    if nombre in vistos:
        vistos[nombre][1] += 1
    else:
        vistos[nombre] = [pos, 1]


def revisar(archivo, variables_kit, clases_kit):
    """Problemas de un archivo, en orden de aparición, uno por nombre (o por color)."""
    texto = leer(archivo)
    propias = {m.group(1) for m in DECLARA.finditer(texto)}
    propias |= {m.group(1) for m in SETPROP.finditer(texto)}

    hallados, vistos, usadas_var, usadas_clase = [], set(), set(), set()
    for m in USA_VAR.finditer(texto):
        nombre = m.group(1)
        usadas_var.add(nombre)
        if nombre not in variables_kit and nombre not in propias and nombre not in vistos:
            vistos.add(nombre)
            hallados.append((m.start(), "variable", nombre, 1))
    for m in CLASE_HTML.finditer(texto):
        for clase in m.group(2).split():
            if not clase.startswith("k-"):
                continue
            usadas_clase.add(clase)
            if clase not in clases_kit and clase not in vistos:
                vistos.add(clase)
                hallados.append((m.start(), "clase", clase, 1))

    colores = {}
    for m in HEX.finditer(texto):
        anotar_color(colores, m.start(), hex_normal("#" + m.group(1)))
    for m in FUNCION.finditer(texto):
        anotar_color(colores, m.start(), m.group(1) + "(")
    for m in NOMBRE.finditer(texto):
        anotar_color(colores, m.start(), m.group(2))
    for nombre, (pos, veces) in colores.items():
        hallados.append((pos, "color", nombre, veces))

    prohibidos, sugerencias_prohibidas = {}, {}
    for pos, nombre, sugerencia in hallazgos_prohibidos(texto):
        sugerencias_prohibidas[nombre] = sugerencia
        if nombre in prohibidos:
            prohibidos[nombre][1] += 1
        else:
            prohibidos[nombre] = [pos, 1]
    for nombre, (pos, veces) in prohibidos.items():
        hallados.append((pos, "prohibido", nombre, veces))

    problemas = []
    for _, tipo, nombre, veces in sorted(hallados):
        if tipo == "color":
            sugerencia = sugerir_color(nombre, variables_kit)
        elif tipo == "prohibido":
            sugerencia = sugerencias_prohibidas[nombre]
        else:
            candidatos = variables_kit if tipo == "variable" else clases_kit
            sugerencia = sugerir(nombre, candidatos)
        problemas.append({
            "archivo": archivo.name,
            "tipo": tipo,
            "nombre": nombre,
            "sugerencia": sugerencia,
            "veces": veces,
        })

    # las marcas que tapan un hallazgo del check (S-060), una vez por atributo
    marcas = {}
    for m in MARCA.finditer(texto):
        marcas[m.group(1)] = marcas.get(m.group(1), 0) + 1
    for nombre, veces in marcas.items():
        problemas.append({
            "archivo": archivo.name,
            "tipo": "marca",
            "nombre": nombre,
            "sugerencia": None,
            "veces": veces,
        })

    iconos = [m.group(2) for m in USO_ICONO.finditer(texto)]
    return (problemas, usadas_var & variables_kit.keys(),
            usadas_clase & clases_kit, iconos)


def svg_que_contiene(texto, pos):
    """La etiqueta `<svg ...>` de apertura más cercana antes de `pos` (o None)."""
    etiqueta = None
    for m in SVG_ABRE.finditer(texto):
        if m.start() >= pos:
            break
        etiqueta = m.group(0)
    return etiqueta


def medida_dibujo(etiqueta):
    """(ancho, alto) en px de una etiqueta `<svg>`, o None si le falta alguno."""
    if not etiqueta:
        return None
    ancho, alto = ANCHO.search(etiqueta), ALTO.search(etiqueta)
    return (float(ancho.group(1)), float(alto.group(1))) if ancho and alto else None


def minimo_dibujo(variables_kit):
    """`--dibujo-min` del kit en px, o None si el kit no lo declara."""
    m = NUMERO.match(variables_kit.get("--dibujo-min") or "")
    return float(m.group(1)) if m else None


def numero_px(valor):
    return f"{valor:g}"


def problema_dibujo(archivo, icono, mensaje):
    return {"archivo": archivo, "tipo": "dibujo", "nombre": icono,
            "sugerencia": None, "veces": 1, "_mensaje": mensaje}


def revisar_dibujo(archivo, texto, usos, icono, golpe, minimo):
    """Un problema (o ninguno) por el pictograma que el plan pide en un golpe (S-062)."""
    posiciones = [pos for pos, nombre in usos if nombre == icono]
    if not posiciones:
        return [problema_dibujo(
            archivo, icono,
            f"falta el pictograma {icono} que el plan pide en el golpe {golpe}")]
    medidas = [medida_dibujo(svg_que_contiene(texto, pos)) for pos in posiciones]
    medidas = [m for m in medidas if m]
    if not medidas:
        return [problema_dibujo(
            archivo, icono, f"el pictograma {icono} no tiene width y height en su <svg>")]
    if minimo is not None:
        mayor = max(min(ancho, alto) for ancho, alto in medidas)   # alcanza con un uso grande
        if mayor < minimo:
            return [problema_dibujo(
                archivo, icono,
                f"el pictograma {icono} mide {numero_px(mayor)} px "
                f"(mínimo {numero_px(minimo)} px: --dibujo-min del kit)")]
    return []


def problemas_dibujo(carpeta, variables_kit):
    """Los pictogramas que pide el plan: están en su gráfico y no son miniaturas (S-062).

    Solo corre si el proyecto trae `paquetes.json` con `pictogramas` en los golpes
    (los paquetes anteriores a S-061 no los traen). Los usos que el plan no pide
    no se miden.
    """
    paquetes = carpeta / "paquetes.json"
    if not paquetes.is_file():
        return []
    try:
        datos = json.loads(paquetes.read_text(encoding="utf-8-sig"))
    except (OSError, json.JSONDecodeError):
        return []                       # sin paquete legible no hay plan que controlar
    minimo = minimo_dibujo(variables_kit)

    problemas = []
    for grafico in datos.get("graficos") or []:
        golpes = [(g.get("n"), g["pictogramas"]) for g in grafico.get("golpes") or []
                  if "pictogramas" in g]
        if not golpes:
            continue
        archivo = carpeta / "compositions" / Path(str(grafico.get("archivo") or "")).name
        if not archivo.is_file():
            continue
        texto = leer(archivo)
        usos = [(m.start(), m.group(2)) for m in USE_ICONO.finditer(texto)]
        for n, nombres in golpes:
            if isinstance(nombres, str):        # el plan escribe una lista; una cadena suelta se lee igual
                nombres = [nombres] if nombres else []
            for nombre in nombres:
                problemas += revisar_dibujo(archivo.name, texto, usos,
                                            "i-" + str(nombre), n, minimo)
    return problemas


def leer_check(ruta):
    """El JSON de `check --json`: puede traer líneas de log antes o después."""
    try:
        texto = Path(ruta).read_text(encoding="utf-8-sig")
    except OSError as e:
        raise NoEsProyecto(f"no se pudo leer {ruta}: {e}")
    desde, hasta = texto.find("{"), texto.rfind("}")
    if desde < 0 or hasta < desde:
        raise NoEsProyecto(f"{ruta} no trae el JSON de check")
    try:
        datos = json.loads(texto[desde:hasta + 1])
    except json.JSONDecodeError as e:
        raise NoEsProyecto(f"{ruta} no trae el JSON de check: {e}")
    if not isinstance(datos, dict) or "layout" not in datos:
        raise NoEsProyecto(f"{ruta} no trae un JSON de check con 'layout'")
    return datos


def problemas_check(datos):
    """Cada hallazgo de `layout` (de cualquier severidad) y de `runtime` es un problema."""
    problemas, vistos = [], {}
    for h in datos["layout"].get("findings") or []:
        archivo = Path(str(h.get("sourceFile") or "")).name or "index.html"
        texto, selector = h.get("text"), h.get("selector")
        asunto = texto or selector or "?"
        clave = (archivo, h.get("code"), asunto)
        if clave in vistos:
            vistos[clave]["veces"] += 1
            continue
        p = {"archivo": archivo, "tipo": "disposicion", "nombre": h.get("code"),
             "sugerencia": h.get("fixHint"), "veces": 1,
             "_asunto": asunto, "_segundo": h.get("time") or 0,
             "_entrecomillado": texto is not None}
        vistos[clave] = p
        problemas.append(p)
    for h in (datos.get("runtime") or {}).get("findings") or []:
        problemas.append({
            "archivo": Path(str(h.get("sourceFile") or "")).name or "index.html",
            "tipo": "pagina", "nombre": h.get("code"), "sugerencia": None, "veces": 1,
            "_mensaje": h.get("message") or ""})
    return problemas


def texto_problema(p):
    if p["tipo"] == "disposicion":
        asunto = f'"{p["_asunto"]}"' if p["_entrecomillado"] else p["_asunto"]
        cola = f": {p['sugerencia']}" if p["sugerencia"] else ""
        return f"{p['archivo']}: {p['nombre']} en {asunto} ({p['_segundo']:.2f} s){cola}"
    if p["tipo"] == "pagina":
        return f"{p['archivo']}: {p['nombre']}: {p['_mensaje']}"
    if p["tipo"] == "marca":
        cuanto = "1 vez" if p["veces"] == 1 else f"{p['veces']} veces"
        return f"{p['archivo']}: {p['nombre']} no se permite ({cuanto}): {MARCAS[p['nombre']]}"
    if p["tipo"] == "prohibido":
        cuanto = "1 vez" if p["veces"] == 1 else f"{p['veces']} veces"
        return (f"{p['archivo']}: {p['nombre']} no se permite ({cuanto}): "
                f"{p['sugerencia']}")
    if p["tipo"] == "dibujo":
        return f"{p['archivo']}: {p['_mensaje']}"
    if p["tipo"] == "icono":
        if p["archivo"] is None:
            return f"falta {p['nombre']} en el proyecto"
        cola = f" (¿{p['sugerencia']}?)" if p["sugerencia"] else ""
        return f"{p['archivo']}: el pictograma {p['nombre']} no existe{cola}"
    if p["tipo"] == "color":
        cuanto = "1 vez" if p["veces"] == 1 else f"{p['veces']} veces"
        cola = f"usar {p['sugerencia']}" if p["sugerencia"] else "no es un color del kit"
        return f"{p['archivo']}: color escrito a mano {p['nombre']} ({cuanto}): {cola}"
    nombre = f"var({p['nombre']})" if p["tipo"] == "variable" else f"la clase {p['nombre']}"
    cola = f" (¿{p['sugerencia']}?)" if p["sugerencia"] else ""
    return f"{p['archivo']}: {nombre} no existe en el kit{cola}"


def principal(argv=None):
    parser = argparse.ArgumentParser(description="Revisa que un gráfico use solo lo que hay en el kit.")
    parser.add_argument("carpeta", help="carpeta del proyecto HyperFrames")
    parser.add_argument("--check", help="salida JSON de `hyperframes check`")
    parser.add_argument("--salida", help="escribe el resultado en este JSON")
    args = parser.parse_args(argv)

    carpeta = Path(args.carpeta)
    if not (carpeta / "estilo" / "base.css").is_file():
        raise NoEsProyecto(f"no es un proyecto HyperFrames: falta {carpeta / 'estilo' / 'base.css'}")
    archivos = [carpeta / "index.html"]
    comps = sorted((carpeta / "compositions").glob("*.html"))
    if not comps:
        raise NoEsProyecto(f"no es un proyecto HyperFrames: no hay {carpeta / 'compositions'}/*.html")
    archivos += comps

    variables_kit, clases_kit = kit(carpeta)
    svg_iconos = carpeta / "iconos" / "iconos.svg"
    ids_iconos = set(ID_ICONO.findall(leer(svg_iconos))) if svg_iconos.is_file() else None

    problemas, usadas_var, usadas_clase = [], set(), set()
    usos_iconos = {}                       # archivo → pictogramas usados, en orden
    for archivo in archivos:
        propios, var, clase, iconos = revisar(archivo, variables_kit, clases_kit)
        problemas += propios
        usadas_var |= var
        usadas_clase |= clase
        if iconos:
            usos_iconos[archivo.name] = list(dict.fromkeys(iconos))

    if usos_iconos and ids_iconos is None:
        problemas.append({"archivo": None, "tipo": "icono", "nombre": "iconos/iconos.svg",
                          "sugerencia": None, "veces": 1})
    elif usos_iconos:
        for nombre_archivo, nombres in usos_iconos.items():
            for icono in nombres:
                if icono not in ids_iconos:
                    cerca = difflib.get_close_matches(icono, sorted(ids_iconos),
                                                      n=3, cutoff=CORTE)
                    problemas.append({"archivo": nombre_archivo, "tipo": "icono",
                                      "nombre": icono, "sugerencia": ", ".join(cerca) or None,
                                      "veces": 1})

    problemas += problemas_dibujo(carpeta, variables_kit)

    if args.check:
        problemas += problemas_check(leer_check(args.check))

    for p in problemas:
        print(texto_problema(p))
    if problemas:
        print(f"FALLA {len(problemas)} problemas en {len({p['archivo'] for p in problemas})} archivos")
    else:
        pictogramas = {i for nombres in usos_iconos.values() for i in nombres}
        print(f"OK {len(archivos)} archivos: usan {len(usadas_var)} variables "
              f"y {len(usadas_clase)} clases del kit, {len(pictogramas)} pictogramas")

    if args.salida:
        salida = Path(args.salida)
        salida.parent.mkdir(parents=True, exist_ok=True)
        salida.write_text(
            json.dumps({
                "proyecto": str(carpeta),
                "ok": not problemas,
                "archivos": len(archivos),
                "problemas": [{k: p[k] for k in CAMPOS_JSON} for p in problemas],
            }, indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8")

    return 1 if problemas else 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    try:
        sys.exit(principal())
    except NoEsProyecto as e:
        print(f"FALLA {e}", file=sys.stderr)
        sys.exit(2)
