"""Arma la pasada de autoevaluación de un candidato (S-097).

python autoeval.py <carpeta del video> --pasada <N>
"""
import argparse
import json
import statistics
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image

from autoeval_veredicto import veredicto
from vista_tiempo import vista

MAXIMO_PASADAS = 3
SEPARACION_GRUPO = 0.5
MARGEN_BORDE = 1.5
MARGEN_MUESTRA = 1.0
SEGUNDOS_MUESTRA = 2.0
MINIMO_TRAMO = 1.0
TOLERANCIA_DURACION = 0.1
PICO_ALTO = -1.0
CAIDA_TRAMO = 10.0
TOLERANCIA_T = 0.01
TOLERANCIA_MEDIA = 0.5
TOLERANCIA_PIXEL = 48
TOPE_CAMBIADOS = 0.001


def _correr(programa, orden):
    return subprocess.run([programa] + orden, capture_output=True, text=True,
                          encoding="utf-8", errors="replace")


def _numero(linea, marca):
    try:
        return round(float(linea.split(marca)[1].split()[0]), 1)
    except (IndexError, ValueError):
        return None


def _datos(ruta, nombre, claves):
    if not ruta.exists():
        raise ValueError(f"falta {nombre}")
    try:
        datos = json.loads(ruta.read_text(encoding="utf-8"))
    except (OSError, ValueError, UnicodeDecodeError):
        raise ValueError(f"{nombre} no es JSON")
    for clave in claves:
        if not isinstance(datos, dict) or clave not in datos:
            raise ValueError(f"{nombre} no trae {clave}")
    return datos


def _duracion(video):
    salida = _correr("ffprobe", ["-v", "error", "-show_entries", "format=duration",
                                 "-of", "json", str(video)]).stdout
    try:
        return float(json.loads(salida)["format"]["duration"])
    except (ValueError, KeyError, TypeError):
        raise ValueError(f"no se pudo leer la duración: {video.name}")


def _tiene_audio(video):
    return bool(_correr("ffprobe", ["-v", "error", "-select_streams", "a",
                                    "-show_entries", "stream=index", "-of", "csv=p=0",
                                    str(video)]).stdout.strip())


def _sonoridad(video):
    lineas = _correr("ffmpeg", ["-i", str(video), "-af", "ebur128=peak=true", "-f", "null",
                                "-"]).stderr.splitlines()
    corte = next((i for i, linea in enumerate(lineas) if linea.rstrip().endswith("Summary:")), 0)
    lufs = pico = None
    for linea in lineas[corte:]:
        if lufs is None and "I:" in linea and "LUFS" in linea:
            lufs = _numero(linea, "I:")
        elif pico is None and "Peak:" in linea:
            pico = _numero(linea, "Peak:")
    return lufs, pico


def _rms(video, desde, hasta):
    lineas = _correr("ffmpeg", ["-v", "info", "-ss", f"{desde:.3f}", "-t", f"{hasta - desde:.3f}",
                                "-i", str(video), "-af", "astats", "-f", "null", "-"]).stderr.splitlines()
    general = False
    for linea in lineas:
        if linea.rstrip().endswith("Overall"):
            general = True
        elif general and "RMS level dB:" in linea:
            return _numero(linea, "RMS level dB:")
    return None


def _tres(valor):
    return round(float(valor), 3)


def _bordes(cortes, paquetes, duracion):
    crudos = []
    for k, segmento in enumerate(cortes["segmentos"][1:], start=1):
        desde, hasta = float(segmento["montaje_desde"]), float(segmento["montaje_hasta"])
        crudos.append((desde, f"corte-{k}",
                       f"corte {segmento['corte_antes']}, tramo {desde:g} → {hasta:g}"))
    for grafico in paquetes["graficos"]:
        ident = grafico["id"]
        crudos.append((float(grafico["desde_s"]), f"{ident}-entra", f"grafico {ident} entra"))
        if duracion - float(grafico["hasta_s"]) >= 0.05:
            crudos.append((float(grafico["hasta_s"]), f"{ident}-sale", f"grafico {ident} sale"))
    crudos.sort(key=lambda borde: borde[0])

    golpes = [float(golpe["t"]) for grafico in paquetes["graficos"]
              for golpe in grafico.get("golpes") or []]
    grupos = []
    for crudo in crudos:
        if grupos and crudo[0] - grupos[-1][-1][0] < SEPARACION_GRUPO:
            grupos[-1].append(crudo)
        else:
            grupos.append([crudo])

    bordes = []
    for numero, grupo in enumerate(grupos, start=1):
        desde = max(0.0, grupo[0][0] - MARGEN_BORDE)
        hasta = min(duracion, grupo[-1][0] + MARGEN_BORDE)
        marcas = [borde[0] for borde in grupo] + [t for t in golpes if desde <= t <= hasta]
        bordes.append({"id": "+".join(borde[1] for borde in grupo), "nn": f"{numero:02d}",
                       "t": grupo[0][0], "desde": desde, "hasta": hasta,
                       "que": [borde[2] for borde in grupo], "marcas": sorted(set(marcas)),
                       "imagen": f"bordes/{numero:02d}.png"})
    return bordes


def _muestras(duracion):
    puntos = [("inicio", 0.0, SEGUNDOS_MUESTRA), ("fin", duracion, SEGUNDOS_MUESTRA),
              ("medio-1", duracion * 0.25, MARGEN_MUESTRA),
              ("medio-2", duracion * 0.5, MARGEN_MUESTRA),
              ("medio-3", duracion * 0.75, MARGEN_MUESTRA)]
    return [{"id": ident, "desde": max(0.0, centro - margen),
             "hasta": min(duracion, centro + margen), "imagen": f"muestras/{ident}.png"}
            for ident, centro, margen in puntos]


def _escribir(ruta, datos):
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_text(json.dumps(datos, ensure_ascii=False, indent=2), encoding="utf-8")


def _iguales(una, otra):
    """Las dos imágenes miden lo mismo y cambian menos de lo que tolera la herencia (S-135)."""
    if not una.exists() or not otra.exists():
        return False
    try:
        with Image.open(una) as a, Image.open(otra) as b:
            x = np.asarray(a.convert("RGB"), dtype=np.int16)
            y = np.asarray(b.convert("RGB"), dtype=np.int16)
    except OSError:
        return False
    if x.shape != y.shape:
        return False
    cambio = np.abs(x - y)
    return (float(cambio.mean()) <= TOLERANCIA_MEDIA
            and float((cambio.max(axis=2) > TOLERANCIA_PIXEL).mean()) <= TOPE_CAMBIADOS)


def _mismo_borde(previos, ident, t):
    return next((previo for previo in previos
                 if previo.get("id") == ident and isinstance(previo.get("t"), (int, float))
                 and abs(float(previo["t"]) - t) <= TOLERANCIA_T), None)


def _heredadas(carpeta, numero, base, bordes, muestras):
    """Lo que no cambió y en la pasada anterior estaba bien hereda su ok (S-135)."""
    anterior = carpeta / "graficos" / "autoeval" / f"p{numero - 1}"
    nombre = f"graficos/autoeval/p{numero - 1}"
    puntos = _datos(anterior / "puntos.json", f"{nombre}/puntos.json", ["bordes", "muestras"])
    revision = _datos(anterior / "revision.json", f"{nombre}/revision.json", [])
    resultado = {"bordes": {}, "muestras": {}}
    for grupo, entradas, clave, previas in (
            ("bordes", bordes, "nn", puntos["bordes"]),
            ("muestras", muestras, "id", puntos["muestras"])):
        juicios = revision.get(grupo) or {}
        for entrada in entradas:
            if not (juicios.get(entrada[clave]) or {}).get("ok"):
                continue
            if grupo == "bordes":
                previo = _mismo_borde(previas, entrada["id"], entrada["t"])
            else:
                previo = next((p for p in previas if p.get("id") == entrada["id"]), None)
            if previo and _iguales(base / entrada["imagen"], anterior / previo["imagen"]):
                resultado[grupo][entrada[clave]] = {"ok": True, "heredado": f"p{numero - 1}"}
    return resultado


def _pasada(carpeta, numero):
    if not 1 <= numero <= MAXIMO_PASADAS:
        raise ValueError(f"la autoevaluación tiene máximo {MAXIMO_PASADAS} pasadas")
    previa = carpeta / "graficos" / "autoeval" / f"p{numero - 1}" / "revision.json"
    if numero > 1 and not previa.exists():
        raise ValueError(f"falta la pasada {numero - 1}")
    base = carpeta / "graficos" / "autoeval" / f"p{numero}"
    (base / "bordes").mkdir(parents=True, exist_ok=True)
    (base / "muestras").mkdir(parents=True, exist_ok=True)
    return base


def _medidas(video, cortes, paquetes, duracion):
    esperada = float(paquetes["duracion_s"])
    diferencia = duracion - esperada
    lufs, pico = _sonoridad(video) if _tiene_audio(video) else (None, None)
    tramos = []
    for segmento in cortes["segmentos"]:
        desde, hasta = float(segmento["montaje_desde"]), float(segmento["montaje_hasta"])
        rms = _rms(video, desde, hasta) if hasta - desde >= MINIMO_TRAMO else None
        if rms is not None:
            tramos.append({"desde": _tres(desde), "hasta": _tres(hasta), "rms_db": rms})

    fallas = []
    if abs(diferencia) > TOLERANCIA_DURACION:
        fallas.append({"tipo": "duracion", "que": f"dura {duracion:.3f} s y se esperaban "
                       f"{esperada:.3f} s (diferencia {diferencia:+.3f} s)"})
    if pico is not None and pico > PICO_ALTO:
        fallas.append({"tipo": "pico", "que": f"pico verdadero {pico:.1f} dBTP, sobre {PICO_ALTO:.1f}"})
    if tramos:
        mediana = statistics.median([tramo["rms_db"] for tramo in tramos])
        for tramo in tramos:
            if tramo["rms_db"] <= mediana - CAIDA_TRAMO:
                caida = mediana - tramo["rms_db"]
                fallas.append({"tipo": "tramo_bajo", "que": f"tramo {tramo['desde']:g}-"
                               f"{tramo['hasta']:g} s: RMS {tramo['rms_db']:.1f} dB, {caida:.1f} dB "
                               f"bajo la mediana {mediana:.1f} dB"})
    return {"duracion_s": _tres(duracion), "duracion_esperada_s": _tres(esperada),
            "diferencia_s": _tres(diferencia), "lufs": lufs, "pico_dbtp": pico,
            "tramos": tramos, "fallas": fallas}


def _argumentos(argv):
    analizador = argparse.ArgumentParser(description="Pasada de autoevaluación del candidato.")
    analizador.add_argument("carpeta")
    grupo = analizador.add_mutually_exclusive_group(required=True)
    grupo.add_argument("--pasada", type=int)
    grupo.add_argument("--veredicto", action="store_true")
    return analizador.parse_args(argv)


def main(argv=None):
    args = _argumentos(argv)
    if args.veredicto:
        return veredicto(args.carpeta)
    try:
        carpeta = Path(args.carpeta)
        if not carpeta.is_dir():
            raise ValueError(f"no existe la carpeta del video: {args.carpeta}")
        paquetes_ruta = carpeta / "graficos" / "paquetes.json"
        cortes_ruta = carpeta / "montaje" / "cortes.json"
        paquetes = _datos(paquetes_ruta, "graficos/paquetes.json", ["duracion_s", "graficos"])
        cortes = _datos(cortes_ruta, "montaje/cortes.json", ["segmentos", "palabras"])
        video = carpeta / "render" / "candidato.mp4"
        if not video.exists():
            raise ValueError("falta render/candidato.mp4")
        duracion = _duracion(video)
        base = _pasada(carpeta, args.pasada)

        bordes = _bordes(cortes, paquetes, duracion)
        for borde in bordes:
            vista(video, borde["desde"], borde["hasta"], base / borde["imagen"], cuadros=10,
                  palabras=cortes_ruta, marcas=borde["marcas"], titulo=borde["id"])
            borde.update({clave: _tres(borde[clave]) for clave in ("t", "desde", "hasta")})
            borde["marcas"] = [_tres(marca) for marca in borde["marcas"]]
        muestras = _muestras(duracion)
        for muestra in muestras:
            vista(video, muestra["desde"], muestra["hasta"], base / muestra["imagen"],
                  cuadros=6, palabras=cortes_ruta)
            muestra.update({clave: _tres(muestra[clave]) for clave in ("desde", "hasta")})
        medidas = _medidas(video, cortes, paquetes, duracion)
        heredadas = ({"bordes": {}, "muestras": {}} if args.pasada == 1
                     else _heredadas(carpeta, args.pasada, base, bordes, muestras))

        escrito = {"video": carpeta.name, "pasada": args.pasada,
                   "candidato": "render/candidato.mp4", "bordes": bordes,
                   "muestras": muestras, "medidas": medidas}
        if args.pasada > 1:
            escrito["heredados"] = [clave for grupo in ("bordes", "muestras")
                                    for clave in heredadas[grupo]]
        _escribir(base / "puntos.json", escrito)
        if not (base / "revision.json").exists():
            _escribir(base / "revision.json",
                      {"bordes": {b["nn"]: heredadas["bordes"].get(b["nn"]) for b in bordes},
                       "muestras": {m["id"]: heredadas["muestras"].get(m["id"])
                                    for m in muestras}})
    except ValueError as error:
        print(error)
        return 2

    print(f"OK pasada {args.pasada}: {len(bordes)} bordes, {len(muestras)} muestras, "
          f"{len(medidas['fallas'])} fallas medidas")
    if args.pasada > 1:
        total = len(bordes) + len(muestras)
        heredados = len(heredadas["bordes"]) + len(heredadas["muestras"])
        print(f"heredados: {heredados} de {total} (miran: {total - heredados})")
    for falla in medidas["fallas"]:
        print(f"{falla['tipo']}: {falla['que']}")
    return 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
