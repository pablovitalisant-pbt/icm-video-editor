"""La voz del corte a la sonoridad del estilo (B11): paso alto, compresor (solo si hace
falta) y `loudnorm` en dos pasadas, sin tocar el video (`-c:v copy`). Al terminar mide la
salida y escribe <salida>.json con lo que entró, lo que salió, el objetivo, la rama usada y
si cumple. NO arma el montaje (eso es S-028) ni mezcla música o efectos: solo deja la voz en
el punto del estilo.
Uso: python master_voz.py <entrada> <salida> [--lufs -16.7] [--lra 4] [--lra_min 3]
     [--tp -1.0]"""

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

SR = 48000
MIN_HZ = 70.0            # paso alto: fuera el ruido de sala por debajo de la voz
MARGENES_DB = (6.0, 12.0, 18.0, 24.0)   # umbral del compresor por debajo de la sonoridad
#                          medida: cuanto más chico, menos empareja. Se prueban en orden y
#                          se para en el primero que deje el LRA en el rango; el último es el
#                          que aplastaba la voz del piloto (S-030 midió LRA 1,3 con 20 dB)
RATIO = 3.0
ATAQUE_MS = 10.0
RELAX_MS = 150.0
CON_VIDEO = {".mp4", ".mov", ".mkv"}
TOL_LUFS = 0.5           # el contrato: integrado a ±0,5 LU del objetivo
TOL_LRA = 0.5            # el contrato: LRA entre el piso − 0,5 y el objetivo + 0,5
COLA = 400               # caracteres de stderr que se guardan en el mensaje de error
SIN_COMPRESOR = "sin_compresor"      # la entrada ya viene en el rango
CON_COMPRESOR = "compresor"          # la entrada viene con más rango: se empareja
BAJO_PISO = "entrada_bajo_lra"       # la entrada ya viene por debajo del piso: no se expande


class ErrorMaster(Exception):
    pass


def _correr(orden):
    return subprocess.run(orden, capture_output=True)


def _texto(bruto):
    return bruto.decode("utf-8", "replace")


def _pistas(ruta):
    """(tiene video, tiene audio, duración del audio en segundos o None)."""
    proceso = _correr(["ffprobe", "-v", "error", "-print_format", "json", "-show_streams",
                       str(ruta)])
    if proceso.returncode != 0:
        raise ErrorMaster("ffprobe no pudo leer la entrada: "
                          + _texto(proceso.stderr).strip()[:COLA])
    pistas = json.loads(_texto(proceso.stdout)).get("streams", [])
    audio = next((p for p in pistas if p.get("codec_type") == "audio"), None)
    try:
        duracion = float(audio["duration"]) if audio and audio.get("duration") else None
    except ValueError:
        duracion = None
    return (any(p.get("codec_type") == "video" for p in pistas), audio is not None,
            duracion)


def _medir(ruta):
    """El bloque Summary de ebur128: integrado (LUFS), LRA (LU) y pico verdadero (dBTP)."""
    proceso = _correr(["ffmpeg", "-nostats", "-i", str(ruta), "-map", "0:a:0",
                       "-af", "ebur128=peak=true", "-f", "null", "-"])
    resumen = _texto(proceso.stderr).rsplit("Summary:", 1)[-1] if proceso.returncode == 0 else ""
    patrones = {"integrado_lufs": r"I:\s*(-?[\d.]+)\s*LUFS",
                "rango_lra": r"LRA:\s*(-?[\d.]+)\s*LU",
                "pico_verdadero_dbtp": r"Peak:\s*(-?[\d.]+)\s*dBFS"}
    hallados = {clave: re.search(patron, resumen) for clave, patron in patrones.items()}
    if not all(hallados.values()):
        raise ErrorMaster(f"no se pudo medir la sonoridad de {ruta}")
    return {clave: float(h.group(1)) for clave, h in hallados.items()}


def _cadena(medido_lufs, margen_db=None):
    """Paso alto y, si `margen_db` no es None, compresor. El umbral va en amplitud y relativo
    a la sonoridad medida de la entrada (acompressor solo lo acepta entre 0,0009766 y 1, o
    sea −60 a 0 dB), y el `loudnorm` que sigue pone la ganancia: aquí no hace falta `makeup`."""
    paso_alto = "highpass=f=%.0f" % MIN_HZ
    if margen_db is None:
        return paso_alto
    umbral = 10.0 ** (max(-60.0, min(0.0, medido_lufs - margen_db)) / 20.0)
    return (paso_alto + ",acompressor=threshold=%.8f:ratio=%.1f:attack=%.1f:release=%.1f"
            ":makeup=1" % (umbral, RATIO, ATAQUE_MS, RELAX_MS))


def _loudnorm_medido(entrada, filtro):
    """Primera pasada: lo que mide `loudnorm` de la señal ya pasada por la cadena."""
    proceso = _correr(["ffmpeg", "-nostats", "-i", str(entrada), "-map", "0:a:0",
                       "-af", filtro, "-f", "null", "-"])
    texto = _texto(proceso.stderr)
    bloque = re.search(r"\{[^{}]*\}", texto.rsplit("Parsed_loudnorm", 1)[-1])
    if proceso.returncode != 0 or bloque is None:
        raise ErrorMaster("loudnorm no pudo medir la entrada: " + texto.strip()[-COLA:])
    return json.loads(bloque.group(0))


def _render(entrada, salida, filtro, video):
    orden = ["ffmpeg", "-y", "-v", "error", "-nostdin", "-i", str(entrada),
             "-filter_complex", filtro]
    if video:
        # El video sale tal cual entró (mismo códec, mismos cuadros, misma duración).
        orden += ["-map", "0:v:0", "-map", "[outa]", "-c:v", "copy", "-c:a", "aac",
                  "-ar", str(SR), "-b:a", "256k", "-movflags", "+faststart"]
    else:
        orden += ["-map", "[outa]", "-c:a", "pcm_s16le"]
    orden.append(str(salida))
    proceso = _correr(orden)
    if proceso.returncode != 0:
        raise ErrorMaster("ffmpeg no pudo masterizar: " + _texto(proceso.stderr).strip()[:COLA])


def _masterizar(entrada, salida, cadena, args, duracion_audio, video):
    """`loudnorm` en dos pasadas (mide y luego aplica) y devuelve lo que quedó en la salida.
    La segunda pasada con los valores medidos y `linear=true` es una sola ganancia, sin tocar
    la dinámica otra vez; si `loudnorm` no puede —el pico se le iría del objetivo— avisa por
    stderr y sigue en modo dinámico, que sí empareja (y por eso se mide la salida: el LRA que
    entrega el modo dinámico es el que decide si el margen del compresor sirvió).
    `loudnorm` deja el último paquete del AAC con un salto de reloj de ~90 ms: la señal
    decodificada es la misma y no hay desfase, pero el contenedor dice que el audio dura
    0,1 s más y eso descuadra el video (montar.py avisa a partir de un cuadro). El `atrim`
    recorta el audio a lo que duraba el de la entrada; el video no se toca."""
    pedido = "I=%.1f:LRA=%.1f:TP=%.1f" % (args.lufs, args.lra, args.tp)
    p1 = _loudnorm_medido(entrada, f"{cadena},loudnorm={pedido}:print_format=json")
    cola = "" if duracion_audio is None else ",atrim=duration=%.6f" % duracion_audio
    filtro = ("%s,loudnorm=%s:measured_I=%s:measured_LRA=%s:measured_TP=%s"
              ":measured_thresh=%s:offset=%s:linear=true%s[outa]"
              % (cadena, pedido, p1["input_i"], p1["input_lra"], p1["input_tp"],
                 p1["input_thresh"], p1["target_offset"], cola))
    salida.parent.mkdir(parents=True, exist_ok=True)
    _render(entrada, salida, filtro, video)
    # El pico se mide sobre el archivo final: el AAC lo puede subir al codificar.
    return _medir(salida)


def _en_rango(lra, args):
    """El LRA que el contrato considera dentro del objetivo."""
    return args.lra_min - TOL_LRA <= lra <= args.lra + TOL_LRA


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="La voz a la sonoridad del estilo (B11).")
    parser.add_argument("entrada")
    parser.add_argument("salida")
    parser.add_argument("--lufs", type=float, default=-16.7)
    parser.add_argument("--lra", type=float, default=4.0)
    parser.add_argument("--lra_min", type=float, default=3.0)
    parser.add_argument("--tp", type=float, default=-1.0)
    args = parser.parse_args(argv)

    entrada, salida = Path(args.entrada), Path(args.salida)
    objetivo = {"lufs": args.lufs, "lra": args.lra, "tp": args.tp}
    try:
        if not entrada.is_file():
            raise ErrorMaster(f"no existe el archivo: {entrada}")
        tiene_video, tiene_audio, duracion_audio = _pistas(entrada)
        if not tiene_audio:
            raise ErrorMaster(f"la entrada no tiene audio: {entrada}")
        medido = _medir(entrada)
        video = tiene_video and salida.suffix.lower() in CON_VIDEO

        def pasar(margen_db):
            return _masterizar(entrada, salida, _cadena(medido["integrado_lufs"], margen_db),
                               args, duracion_audio, video)

        # La compresión es la necesaria para entrar en el rango, nada más: si la entrada ya
        # está dentro no se toca la dinámica, y si está por debajo no se expande (sería
        # inventar señal). Por encima del techo se busca el margen de umbral más chico que
        # deje la salida en el rango.
        aviso = None
        margen_db = None
        if medido["rango_lra"] < args.lra_min:
            rama = BAJO_PISO
            aviso = ("la entrada ya viene por debajo del piso (LRA %.2f < %.1f LU): no se "
                     "expande" % (medido["rango_lra"], args.lra_min))
            salida_medida = pasar(None)
        elif medido["rango_lra"] <= args.lra:
            rama = SIN_COMPRESOR
            salida_medida = pasar(None)
        else:
            rama = CON_COMPRESOR
            for margen in MARGENES_DB:
                medida = pasar(margen)
                if margen_db is None or (abs(medida["rango_lra"] - args.lra)
                                         < abs(salida_medida["rango_lra"] - args.lra)):
                    margen_db, salida_medida = margen, medida
                if _en_rango(medida["rango_lra"], args):
                    break
            if not _en_rango(salida_medida["rango_lra"], args):
                # Ninguno entró: queda el que más se acerque, que no es el último escrito.
                salida_medida = pasar(margen_db)
    except ErrorMaster as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    cumple = (abs(salida_medida["integrado_lufs"] - args.lufs) <= TOL_LUFS
              and salida_medida["rango_lra"] <= args.lra + TOL_LRA
              # Por debajo del piso solo si la entrada ya venía así.
              and (salida_medida["rango_lra"] >= args.lra_min - TOL_LRA
                   or medido["rango_lra"] < args.lra_min)
              and salida_medida["pico_verdadero_dbtp"] <= args.tp)
    datos = {"archivo_entrada": str(entrada), "archivo_salida": str(salida),
             "objetivo": objetivo, "entrada": medido, "salida": salida_medida,
             "rama": rama, "margen_db": margen_db, "aviso": aviso, "cumple": cumple}
    Path(str(salida) + ".json").write_text(
        json.dumps(datos, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    if not cumple:
        print("ERROR: la salida no llega al objetivo: integrado %.2f LUFS, LRA %.2f LU, pico "
              "%.2f dBTP contra %s; la salida queda para mirar"
              % (salida_medida["integrado_lufs"], salida_medida["rango_lra"],
                 salida_medida["pico_verdadero_dbtp"], objetivo), file=sys.stderr)
        return 1

    print(f"OK {args.salida}")
    print(json.dumps({k: salida_medida[k] for k in ("integrado_lufs", "rango_lra",
                                                    "pico_verdadero_dbtp")},
                     ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    sys.exit(main())
