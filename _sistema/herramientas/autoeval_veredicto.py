"""Veredicto de la última pasada de autoevaluación (S-098)."""
import json
from pathlib import Path

RAIZ = "graficos/autoeval"
TOPE = 3
MAXIMO_PROBLEMAS = 5
MINIMO_TEXTO = 10
TIPOS_BORDE = ("salto", "pico_audio", "tapado", "desfasado")
TIPOS_MUESTRA = ("color", "legibilidad", "coherencia")


class Forma(Exception):
    pass


def _leer(ruta, nombre):
    if not ruta.exists():
        raise Forma(f"falta {nombre}")
    try:
        return json.loads(ruta.read_text(encoding="utf-8"))
    except (OSError, ValueError, UnicodeDecodeError):
        raise Forma(f"{nombre} no es JSON")


def _pasada(carpeta):
    base = carpeta / RAIZ
    numeros = []
    if base.is_dir():
        numeros = sorted(int(hijo.name[1:]) for hijo in base.glob("p*")
                         if hijo.name[1:].isdigit() and (hijo / "puntos.json").exists())
    if not numeros:
        raise Forma("no hay pasadas armadas")
    return numeros[-1], base / f"p{numeros[-1]}"


def _escribir(ruta, datos):
    ruta.write_text(json.dumps(datos, ensure_ascii=False, indent=2), encoding="utf-8")


def _juicios(revision, nombre, grupo, claves, tipos):
    if not isinstance(revision, dict) or not isinstance(revision.get(grupo), dict):
        raise Forma(f"{nombre}: falta {grupo}")
    juicios = revision[grupo]
    for clave in claves:
        if clave not in juicios:
            raise Forma(f"{nombre}: falta la clave {clave} en {grupo}")
    for clave in juicios:
        if clave not in claves:
            raise Forma(f"{nombre}: sobra la clave {clave} en {grupo}")
    for clave in claves:
        juicio = juicios[clave]
        if juicio is None:
            raise Forma(f"{nombre}: la clave {clave} de {grupo} sigue en null")
        if not isinstance(juicio, dict) or not isinstance(juicio.get("ok"), bool):
            raise Forma(f"{nombre}: ok de {grupo}/{clave} no es true/false")
        if juicio["ok"]:
            continue
        if juicio.get("falla") not in tipos:
            raise Forma(f"{nombre}: falla de {grupo}/{clave} fuera de {list(tipos)}")
        if not isinstance(juicio.get("que"), str) or len(juicio["que"]) < MINIMO_TEXTO:
            raise Forma(f"{nombre}: que de {grupo}/{clave} es corto")
    return juicios


def _texto(valor):
    return isinstance(valor, str) and len(valor) >= MINIMO_TEXTO


def _critico(ruta, nombre):
    datos = _leer(ruta, nombre)
    if not isinstance(datos, dict):
        raise Forma(f"{nombre} no es un objeto")
    if datos.get("quien") not in ("aparte", "mismo"):
        raise Forma(f"{nombre}: quien no es aparte ni mismo")
    if not _texto(datos.get("veredicto")):
        raise Forma(f"{nombre}: veredicto corto")
    problemas = datos.get("problemas")
    if not isinstance(problemas, list):
        raise Forma(f"{nombre}: problemas no es una lista")
    for posicion, problema in enumerate(problemas, 1):
        if not isinstance(problema, dict):
            raise Forma(f"{nombre}: el problema {posicion} no es un objeto")
        t = problema.get("t")
        if isinstance(t, bool) or not isinstance(t, (int, float)):
            raise Forma(f"{nombre}: el problema {posicion} no trae t numérico")
        for clave in ("que", "arreglo"):
            if not _texto(problema.get(clave)):
                raise Forma(f"{nombre}: {clave} del problema {posicion} es corto")
        evidencia = problema.get("evidencia")
        if not isinstance(evidencia, str) or not (ruta.parent / evidencia).exists():
            raise Forma(f"{nombre}: la evidencia del problema {posicion} no existe")
    return datos


def _fallas(puntos, juicios_bordes, juicios_muestras, criticos):
    fallas = []
    for borde in puntos.get("bordes") or []:
        juicio = juicios_bordes.get(borde.get("nn"))
        if juicio and not juicio["ok"]:
            fallas.append({"origen": "borde", "id": borde["nn"], "borde": borde.get("id"),
                           "falla": juicio["falla"], "que": juicio["que"]})
    for muestra in puntos.get("muestras") or []:
        juicio = juicios_muestras.get(muestra.get("id"))
        if juicio and not juicio["ok"]:
            fallas.append({"origen": "muestra", "id": muestra["id"], "falla": juicio["falla"],
                           "que": juicio["que"]})
    for medida in (puntos.get("medidas") or {}).get("fallas") or []:
        fallas.append({"origen": "medida", "id": medida.get("tipo"), "tipo": medida.get("tipo"),
                       "que": medida.get("que")})
    for posicion, problema in enumerate(criticos[:MAXIMO_PROBLEMAS], 1):
        fallas.append({"origen": "critico", "id": posicion, "t": problema["t"],
                       "que": problema["que"], "arreglo": problema["arreglo"]})
    return fallas


def _linea(falla):
    if falla["origen"] == "critico":
        return f"critico {falla['id']} {falla['t']}: {falla['que']} → {falla['arreglo']}"
    if falla["origen"] == "medida":
        return f"medida {falla['tipo']}: {falla['que']}"
    return f"{falla['origen']} {falla['id']} {falla['falla']}: {falla['que']}"


def veredicto(carpeta_cruda):
    carpeta = Path(carpeta_cruda)
    try:
        if not carpeta.is_dir():
            raise Forma(f"no existe la carpeta del video: {carpeta_cruda}")
        numero, base = _pasada(carpeta)
        nombre_puntos = f"{RAIZ}/p{numero}/puntos.json"
        puntos = _leer(base / "puntos.json", nombre_puntos)
        if not isinstance(puntos, dict):
            raise Forma(f"{nombre_puntos} no es un objeto")
        claves_bordes = [borde.get("nn") for borde in puntos.get("bordes") or []]
        claves_muestras = [muestra.get("id") for muestra in puntos.get("muestras") or []]

        nombre_revision = f"{RAIZ}/p{numero}/revision.json"
        revision = _leer(base / "revision.json", nombre_revision)
        juicios_bordes = _juicios(revision, nombre_revision, "bordes", claves_bordes, TIPOS_BORDE)
        juicios_muestras = _juicios(revision, nombre_revision, "muestras", claves_muestras,
                                    TIPOS_MUESTRA)

        quien, criticos = None, []
        if numero == 1:
            nombre_critico = f"{RAIZ}/p1/critico.json"
            datos = _critico(base / "critico.json", nombre_critico)
            quien, criticos = datos["quien"], datos["problemas"]
    except Forma as error:
        print(error)
        return 2

    fallas = _fallas(puntos, juicios_bordes, juicios_muestras, criticos)
    if not fallas:
        print(f"LISTO pasada {numero}: sin fallas")
        etiqueta, codigo = "LISTO", 0
    elif numero < TOPE:
        print(f"ARREGLAR pasada {numero}: {len(fallas)} fallas")
        etiqueta, codigo = "ARREGLAR", 1
    else:
        print(f"TOPE pasada {numero}: {len(fallas)} fallas quedan para la revisión de Pablo")
        etiqueta, codigo = "TOPE", 0
    for falla in fallas:
        print(_linea(falla))
    if quien == "mismo":
        print("AVISO: el crítico fue el mismo agente que corrige")
    _escribir(carpeta / RAIZ / "veredicto.json",
              {"pasada": numero, "veredicto": etiqueta, "fallas": fallas, "critico": quien})
    return codigo
