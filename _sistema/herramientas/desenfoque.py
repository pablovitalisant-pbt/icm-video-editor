"""Desenfoque de movimiento de la capa de gráficos (S-081): promedia los subcuadros de
una capa renderizada a un múltiplo de los cuadros por segundo finales, para que un
movimiento rápido deje estela en vez de saltar. Lo que está quieto queda igual de nítido.
Uso: python desenfoque.py <capa.webm> <salida.webm> [--fps 30] [--obturador 180]"""

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

import numpy as np

# Decodificar y codificar VP9 con transparencia: libvpx-vp9 antes de -i al leer, y
# -auto-alt-ref 0 al escribir (si no, el alfa se pierde).
VP9 = ["-c:v", "libvpx-vp9", "-pix_fmt", "yuva420p", "-auto-alt-ref", "0",
       "-b:v", "0", "-crf", "24"]


class ErrorDesenfoque(Exception):
    pass


def promediar(cuadros):
    """Cuadros RGBA apilados → un cuadro RGBA uint8. El alfa se promedia y el color se
    divide por el alfa promedio: un borde que se mueve conserva su color, no se oscurece."""
    pila = np.asarray(cuadros, dtype=np.float64)
    alfa = pila[..., 3].mean(axis=0)
    color = (pila[..., :3] * pila[..., 3:4]).mean(axis=0)
    salida = np.zeros(pila.shape[1:], np.uint8)
    con = alfa > 0
    rgb = np.rint(color / np.where(con, alfa, 1.0)[..., None])
    rgb[~con] = 0.0
    salida[..., :3] = rgb.clip(0, 255).astype(np.uint8)
    salida[..., 3] = np.rint(alfa).clip(0, 255).astype(np.uint8)
    return salida


def medir(ruta):
    """Ancho, alto y cuadros por segundo de la capa."""
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0",
                        "-show_entries", "stream=width,height,r_frame_rate",
                        "-of", "json", str(ruta)],
                       capture_output=True, text=True, encoding="utf-8",
                       errors="replace")
    try:
        pista = json.loads(r.stdout)["streams"][0]
        ancho, alto = int(pista["width"]), int(pista["height"])
        numerador, denominador = pista["r_frame_rate"].split("/")
        fps_entrada = float(numerador) / float(denominador)
    except (ValueError, KeyError, IndexError, ZeroDivisionError, TypeError):
        raise ErrorDesenfoque(f"la entrada no tiene una pista de video legible: {ruta}")
    if r.returncode != 0 or ancho <= 0 or alto <= 0 or fps_entrada <= 0:
        raise ErrorDesenfoque(f"la entrada no tiene una pista de video legible: {ruta}")
    return ancho, alto, fps_entrada


def leer_cuadros(ruta, ancho, alto):
    """Decodifica la capa por tubería, de a un cuadro: nunca el video entero en memoria."""
    proceso = subprocess.Popen(
        ["ffmpeg", "-v", "error", "-c:v", "libvpx-vp9", "-i", str(ruta),
         "-f", "rawvideo", "-pix_fmt", "rgba", "-"],
        stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    tamano = ancho * alto * 4
    try:
        while True:
            bloque = proceso.stdout.read(tamano)
            if len(bloque) < tamano:
                break
            yield np.frombuffer(bloque, np.uint8).reshape(alto, ancho, 4)
    finally:
        proceso.stdout.close()
        proceso.stderr.close()
        proceso.wait()


def abrir_escritor(destino, ancho, alto, fps):
    """Codificador VP9 con transparencia que recibe los cuadros por tubería."""
    return subprocess.Popen(
        ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgba",
         "-s", f"{ancho}x{alto}", "-r", str(fps), "-i", "-", *VP9,
         "-f", "webm", str(destino)],
        stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)


def desenfocar(entrada, salida, fps, obturador):
    if not entrada.is_file():
        raise ErrorDesenfoque(f"no existe la entrada: {entrada}")
    if not salida.parent.is_dir():
        raise ErrorDesenfoque(f"no existe la carpeta de la salida: {salida.parent}")
    if not 1 <= obturador <= 360:
        raise ErrorDesenfoque(f"el obturador va de 1 a 360, no {obturador}")

    ancho, alto, fps_entrada = medir(entrada)
    subcuadros = fps_entrada / fps
    if subcuadros < 1 or abs(subcuadros - round(subcuadros)) > 1e-6:
        raise ErrorDesenfoque(
            f"la entrada tiene {fps_entrada:g} fps y la salida pide {fps:g} fps: "
            f"{fps_entrada:g}/{fps:g} no da un número entero de subcuadros")
    subcuadros = int(round(subcuadros))
    usados = max(1, min(subcuadros, round(subcuadros * obturador / 360)))

    temporal = salida.with_name(salida.name + ".parcial")
    escritor, grupo, cuadros = None, [], 0
    try:
        for cuadro in leer_cuadros(entrada, ancho, alto):
            grupo.append(cuadro)
            if len(grupo) == subcuadros:
                if escritor is None:
                    escritor = abrir_escritor(temporal, ancho, alto, fps)
                escritor.stdin.write(promediar(grupo[:usados]).tobytes())
                grupo = []          # los K cuadros del grupo no se acumulan
                cuadros += 1
        if escritor is None:
            raise ErrorDesenfoque(f"la entrada no da ningún cuadro: {entrada}")
        escritor.stdin.close()
        if escritor.wait() != 0:
            raise ErrorDesenfoque(f"no se pudo escribir la salida: {salida}")
        escritor = None
        os.replace(temporal, salida)      # si algo falla no queda media salida
    except Exception:
        if escritor is not None:
            try:
                escritor.stdin.close()
            except OSError:
                pass
            escritor.kill()
            escritor.wait()
        temporal.unlink(missing_ok=True)
        raise

    datos = {"entrada": str(entrada),
             "fps_entrada": int(fps_entrada) if float(fps_entrada).is_integer()
             else round(fps_entrada, 3),
             "fps": fps, "subcuadros": subcuadros, "usados": usados,
             "obturador": obturador, "cuadros": cuadros, "ancho": ancho,
             "alto": alto, "duracion_s": round(cuadros / fps, 3)}
    Path(str(salida) + ".json").write_text(
        json.dumps(datos, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"OK {cuadros} cuadros a {fps:g} fps "
          f"({usados} de {subcuadros} subcuadros): {salida}")
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Desenfoque de movimiento de la capa de gráficos (S-081).")
    parser.add_argument("entrada")
    parser.add_argument("salida")
    parser.add_argument("--fps", type=float, default=30)
    parser.add_argument("--obturador", type=int, default=180)
    args = parser.parse_args(argv)

    try:
        return desenfocar(Path(args.entrada), Path(args.salida),
                          args.fps, args.obturador)
    except ErrorDesenfoque as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    sys.exit(main())
