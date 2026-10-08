"""S-112: el video editado medido contra los rangos del estilo de edición.

Uso: python fidelidad.py <carpeta del video> <medidas.json> [--estilo <style-system.json>]
La carpeta es la del video (con `render/candidato.mp4`, `montaje/cortes.json` y
`montaje/mezcla.wav.json`); `medidas.json` es el del estilo de edición del video.
Escribe `fidelidad/fidelidad.json` y sale con 0 si todo está dentro de la banda.
"""

import json
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from voz import _habla, _huecos, _pausas  # noqa: E402  (misma definición que las referencias)

EVENTOS = Path(__file__).resolve().parent / "eventos.py"
# S-121: el color de la persona lo mide color.py (proceso aparte, misma línea de comandos).
COLOR_PY = Path(__file__).resolve().parent / "color.py"
COLOR = ("luma_media", "contraste", "saturacion", "temperatura", "tinte", "vineta")
TOLERANCIA_COLOR = 0.03
TOLERANCIA_REL, TOLERANCIA_DB = 0.15, 1.5
# S-113: con una sola referencia la banda es un punto; cada unidad tiene un mínimo.
MINIMOS = {"_s": 0.1, "_pct": 3.0, "_por_min": 1.0, "habla.palabras_por_s": 0.1}
DB = ("voz.lufs", "final.lufs")
ORDEN = [
    "ritmo.eventos_por_min",
    "ritmo.mediana_entre_eventos_s",
    "habla.palabras_por_s",
    "habla.tiempo_hablando_pct",
    "habla.pausa_mediana_s",
    "habla.pausa_p90_s",
    "habla.pausas_mas_03_por_min",
    "voz.lufs",
    "efectos.por_min",
    "final.lufs",
]


class ErrorFidelidad(Exception):
    """Falla esperada: stderr, código 2, sin escribir fidelidad.json."""


def _r3(x):
    return None if x is None else round(float(x), 3)


def _num(x):
    """Número con coma decimal, como las demás herramientas."""
    return "-" if x is None else f"{float(x):.3f}".replace(".", ",")


def _dato(obj, *claves):
    for c in claves:
        if not isinstance(obj, dict) or c not in obj:
            return None
        obj = obj[c]
    return obj


def _json(ruta, que):
    if not ruta.is_file():
        raise ErrorFidelidad(f"no existe {que}: {ruta}")
    try:
        return json.loads(ruta.read_text(encoding="utf-8"))
    except (ValueError, UnicodeDecodeError) as exc:
        raise ErrorFidelidad(f"no es JSON {que}: {ruta}: {exc}") from exc


def _eventos(candidato, carpeta_eventos):
    """El eventos.json del candidato: el que hay si es posterior, si no uno nuevo."""
    salida = carpeta_eventos / "eventos.json"
    if salida.is_file() and salida.stat().st_mtime > candidato.stat().st_mtime:
        return _json(salida, "el eventos del candidato")
    r = subprocess.run([sys.executable, str(EVENTOS), str(candidato), str(carpeta_eventos)],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode != 0:
        lineas = [ln for ln in r.stderr.splitlines() if ln.strip()]
        raise ErrorFidelidad(f"eventos.py falló: {lineas[-1] if lineas else 'sin salida'}")
    return _json(salida, "el eventos del candidato")


def medidas_video(carpeta, cortes, mezcla):
    """Las medidas del video editado, con las definiciones de las referencias."""
    segmentos = cortes.get("segmentos") or []
    if not segmentos:
        raise ErrorFidelidad("cortes.json no trae segmentos")
    dur = float(segmentos[-1]["montaje_hasta"])
    palabras = sorted((float(p["montaje_inicio"]), float(p["montaje_fin"]))
                      for p in cortes.get("palabras") or [])
    habla, pausas = _habla(palabras), _pausas(_huecos(palabras))
    eventos = _dato(_eventos((carpeta / "render" / "candidato.mp4").resolve(),
                             carpeta / "fidelidad" / "eventos"), "resumen") or {}
    efectos = mezcla.get("efectos")
    return dur, {
        "ritmo.eventos_por_min": eventos.get("eventos_por_minuto"),
        "ritmo.mediana_entre_eventos_s": eventos.get("mediana_entre_eventos_s"),
        "habla.palabras_por_s": habla["palabras_por_s"],
        "habla.tiempo_hablando_pct": habla["tiempo_hablando_pct"],
        "habla.pausa_mediana_s": pausas["mediana_entre_palabras_s"],
        "habla.pausa_p90_s": pausas["p90_entre_palabras_s"],
        "habla.pausas_mas_03_por_min": (None if dur <= 0
                                        else _r3(pausas["n_mas_03"] / dur * 60)),
        "voz.lufs": _dato(mezcla, "voz", "integrado_lufs"),
        "efectos.por_min": None if dur <= 0 or not isinstance(efectos, list) \
            else _r3(len(efectos) / dur * 60),
        "final.lufs": _dato(mezcla, "mezcla", "integrado_lufs"),
    }


def _tolerancia(nombre, mediana):
    """S-113: el 15 % de la mediana, nunca por debajo del mínimo de su unidad.
    S-121: las `color.*` tienen además un mínimo de 0,03."""
    if nombre in DB:
        return TOLERANCIA_DB
    if nombre.startswith("color."):
        return _r3(max(TOLERANCIA_REL * abs(mediana), TOLERANCIA_COLOR))
    minimo = max((v for c, v in MINIMOS.items() if nombre.endswith(c)
                  or nombre.endswith(c.lstrip("_"))), default=0.0)
    return _r3(max(TOLERANCIA_REL * abs(mediana), minimo))


def _comparar(valor, estilo, nombre):
    """Estado de una medida contra la banda del estilo; sin dato, no compara."""
    if not isinstance(estilo, dict) or not estilo.get("n"):
        return None, None, None, None, "sin_dato_estilo"
    minimo, maximo, mediana = estilo.get("min"), estilo.get("max"), estilo.get("mediana")
    if minimo is None or maximo is None or mediana is None:
        return None, None, None, None, "sin_dato_estilo"
    tolerancia = _tolerancia(nombre, mediana)
    banda = [_r3(minimo - tolerancia), _r3(maximo + tolerancia)]
    if valor is None:
        return None, minimo, maximo, tolerancia, "sin_dato_video"
    if valor < banda[0]:
        return banda, minimo, maximo, tolerancia, "bajo"
    if valor > banda[1]:
        return banda, minimo, maximo, tolerancia, "sobre"
    return banda, minimo, maximo, tolerancia, "dentro"


def _musica(medidas, mezcla):
    hay = _dato(medidas, "musica", "hay")
    video = mezcla.get("musica") is not None
    if hay == "empate":
        return hay, video, "sin_comparar", None
    if hay is True and not video:
        return hay, video, "fuera", "el estilo lleva música y el video no"
    if hay is False and video:
        return hay, video, "fuera", "el estilo no lleva música y el video sí"
    return hay, video, "dentro" if hay in (True, False) else "sin_comparar", None


def _color(carpeta, medidas):
    """S-121: las `color.*` del corte, medidas con color.py (o reusando su color.json).
    Solo cuando el estilo trae alguna `color.*` con dato; sin corte-voz.mp4, todas null."""
    if not any(_dato(medidas, "metricas", f"color.{n}", "n") for n in COLOR):
        return {}
    corte = (carpeta / "montaje" / "corte-voz.mp4").resolve()
    if not corte.is_file():
        return {f"color.{n}": None for n in COLOR}
    salida = carpeta / "fidelidad" / "color.json"
    if not (salida.is_file() and salida.stat().st_mtime > corte.stat().st_mtime):
        r = subprocess.run([sys.executable, str(COLOR_PY), "--medir", str(corte), str(salida)],
                           capture_output=True, text=True, encoding="utf-8", errors="replace")
        if r.returncode != 0:
            lineas = [ln for ln in r.stderr.splitlines() if ln.strip()]
            raise ErrorFidelidad(f"color.py falló: {lineas[-1] if lineas else 'sin salida'}")
    medido = _json(salida, "el color del corte").get("medidas") or {}
    return {f"color.{n}": medido.get(n) for n in COLOR}


def _formato(carpeta):
    """El formato del video (`video.md`); `reel` salvo que diga `largo`."""
    v = carpeta / "video.md"
    if v.is_file():
        for linea in v.read_text(encoding="utf-8", errors="replace").splitlines():
            if re.search(r"formato\s*:\s*`?largo", linea, re.I):
                return "largo"
    return "reel"


def _subtitulos(carpeta, estilo):
    """S-121: si el estilo pide subtítulos y el video los trae (`graficos/subtitulos.json`)."""
    if estilo is None:
        return {"estilo": False, "video": None, "estado": "sin_comparar"}, None
    sub = _dato(estilo, "formatos", _formato(carpeta), "subtitulos")
    if not isinstance(sub, dict) or sub.get("activo") is False:
        return {"estilo": False, "video": None, "estado": "dentro"}, None
    ruta = carpeta / "graficos" / "subtitulos.json"
    bloques = 0
    if ruta.is_file():
        try:
            lista = _json(ruta, "los subtítulos del video").get("bloques")
            bloques = len(lista) if isinstance(lista, list) else 0
        except ErrorFidelidad:
            bloques = 0
    if not bloques:
        return {"estilo": True, "video": None, "estado": "fuera"}, \
            "subtitulos: el estilo los lleva y el video no"
    return {"estilo": True, "video": bloques, "estado": "dentro"}, None


def medir(carpeta, medidas_ruta, estilo_ruta=None):
    if not carpeta.is_dir():
        raise ErrorFidelidad(f"no existe la carpeta del video: {carpeta}")
    candidato = (carpeta / "render" / "candidato.mp4").resolve()
    if not candidato.is_file():
        raise ErrorFidelidad(f"no existe el candidato: {candidato}")
    cortes = _json(carpeta / "montaje" / "cortes.json", "el cortes.json")
    mezcla = _json(carpeta / "montaje" / "mezcla.wav.json", "el mezcla.wav.json")
    medidas = _json(medidas_ruta, "el medidas.json")
    estilo = _json(estilo_ruta, "el style-system.json") if estilo_ruta else None

    dur, valores = medidas_video(carpeta, cortes, mezcla)
    valores.update(_color(carpeta, medidas))
    orden = ORDEN + [n for n in valores if n.startswith("color.")]

    metricas, fuera = {}, []
    for nombre in orden:
        banda, minimo, maximo, tolerancia, estado = _comparar(
            valores.get(nombre), _dato(medidas, "metricas", nombre), nombre)
        metricas[nombre] = {"video": _r3(valores.get(nombre)), "min": _r3(minimo),
                            "max": _r3(maximo), "banda": banda,
                            "tolerancia": tolerancia, "estado": estado}
        if estado in ("bajo", "sobre") and banda:
            fuera.append(f"{nombre}: {valores[nombre]:.3f} {estado} la banda "
                         f"{banda[0]:.3f}–{banda[1]:.3f}")

    hay, video_musica, estado_musica, texto = _musica(medidas, mezcla)
    if texto:
        fuera.append(texto)

    subtitulos, texto_sub = _subtitulos(carpeta, estilo)
    if texto_sub:
        fuera.append(texto_sub)

    for nombre in orden:
        m = metricas[nombre]
        if m["estado"] == "sin_dato_estilo":
            print(f"{nombre} sin dato del estilo")
        elif m["estado"] == "sin_dato_video":
            print(f"{nombre} sin dato del video")
        else:
            print(f"{nombre} {_num(m['video'])} · banda {_num(m['banda'][0])}–"
                  f"{_num(m['banda'][1])} · "
                  f"{m['estado'] if m['estado'] == 'dentro' else m['estado'].upper()}")
    print(f"musica: estilo {hay} · video {'con musica' if video_musica else 'sin musica'}"
          f" · {estado_musica.upper() if estado_musica != 'dentro' else 'dentro'}")
    print(f"subtitulos: estilo {subtitulos['estilo']} · "
          f"{subtitulos['video'] if subtitulos['video'] is not None else 'sin bloques'}"
          f" · {subtitulos['estado'].upper() if subtitulos['estado'] != 'dentro' else 'dentro'}")

    salida = carpeta / "fidelidad" / "fidelidad.json"
    salida.parent.mkdir(parents=True, exist_ok=True)
    salida.write_text(json.dumps({
        "medidas": str(medidas_ruta), "duracion_s": _r3(dur),
        "tolerancia": {"relativa": TOLERANCIA_REL, "db": TOLERANCIA_DB,
                       "minimos": MINIMOS},
        "metricas": metricas,
        "musica": {"estilo": hay, "video": video_musica, "estado": estado_musica},
        "subtitulos": subtitulos,
        "fuera": fuera}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    if fuera:
        print(f"FUERA {len(fuera)}")
        return 1
    print("FIEL")
    return 0


def main(argv=None):
    args = sys.argv[1:] if argv is None else argv
    estilo = None
    if "--estilo" in args:
        i = args.index("--estilo")
        if i + 1 >= len(args):
            print("uso: fidelidad.py <carpeta del video> <medidas.json> "
                  "[--estilo <style-system.json>]", file=sys.stderr)
            return 2
        estilo = Path(args[i + 1])
        args = args[:i] + args[i + 2:]
    if len(args) != 2:
        print("uso: fidelidad.py <carpeta del video> <medidas.json> "
              "[--estilo <style-system.json>]", file=sys.stderr)
        return 2
    try:
        return medir(Path(args[0]), Path(args[1]), estilo)
    except ErrorFidelidad as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2
    except (OSError, KeyError, TypeError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    sys.exit(main())
