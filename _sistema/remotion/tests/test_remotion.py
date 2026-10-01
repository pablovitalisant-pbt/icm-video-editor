"""Tests de S-010: proyecto Remotion base (A08).

No hay medio de entrada: el render es determinista y sale de los props del estilo.
Cada test llama a la CLI de Remotion de verdad, desde `_sistema/remotion`.
"""

import json
import subprocess
import unittest
from pathlib import Path

from PIL import Image

from estilo_fijo import props_fijos

RAIZ = Path(__file__).resolve().parents[1]
PROPS_REL = props_fijos("prueba.json", "texto")  # S-044: estilo fijo, no el real
PROPS = RAIZ / PROPS_REL
SALIDA = RAIZ / "out"
PUBLIC_DIR = "../../estilos/servicios-digitales-pbt/marca"

# Del style-system.json de servicios-digitales-pbt (A07/A-016).
FONDO_OSCURO = "#111111"
ACENTO_PRINCIPAL = "#F26522"
BANDA_Y = (1000, 1240)


def rgb(hexadecimal):
    h = hexadecimal.lstrip("#")
    return tuple(int(h[i : i + 2], 16) for i in (0, 2, 4))


def parecido(a, b, tolerancia):
    return all(abs(x - y) <= tolerancia for x, y in zip(a, b))


def remotion(*args, timeout=900):
    """Corre `npx remotion ...` con cwd = _sistema/remotion. Falla el test si sale mal."""
    r = subprocess.run(
        ["cmd", "/c", "npx", "remotion", *args, "--public-dir=" + PUBLIC_DIR],
        cwd=str(RAIZ),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=timeout,
    )
    if r.returncode != 0:
        raise AssertionError(
            "remotion falló (%s):\n%s\n%s"
            % (r.returncode, (r.stdout or "")[-3000:], (r.stderr or "")[-3000:])
        )
    return r


def ffprobe(archivo, *args):
    r = subprocess.run(
        ["ffprobe", "-v", "error", "-of", "json", *args, str(archivo)],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    if r.returncode != 0:
        raise AssertionError("ffprobe falló: " + (r.stderr or "")[-2000:])
    return json.loads(r.stdout)


def props_con(nombre, cambios):
    """La prueba con estilo fijo, con `texto` y/o colores pisados; ruta relativa a RAIZ."""
    props = json.loads(PROPS.read_text(encoding="utf-8"))
    if "texto" in cambios:
        props["texto"] = cambios["texto"]
    props["estilo"]["colores"].update({k: v for k, v in cambios.items() if k != "texto"})
    SALIDA.mkdir(exist_ok=True)
    destino = SALIDA / (nombre + ".json")
    destino.write_text(json.dumps(props, ensure_ascii=False, indent=1), encoding="utf-8")
    return destino.relative_to(RAIZ).as_posix()


def still(nombre, props):
    destino = SALIDA / nombre
    if destino.exists():
        destino.unlink()
    remotion("still", "Prueba", "out/" + nombre, "--frame=30", "--props=" + props)
    return Image.open(destino).convert("RGB")


class TestRemotionBase(unittest.TestCase):
    def test_1_render_1080x1920_30fps_60cuadros_h264(self):
        destino = SALIDA / "prueba.mp4"
        if destino.exists():
            destino.unlink()
        remotion("render", "Prueba", "out/prueba.mp4", "--props=" + PROPS_REL)
        self.assertTrue(destino.exists(), "no se generó out/prueba.mp4")

        datos = ffprobe(
            destino,
            "-select_streams", "v:0",
            "-count_frames",
            "-show_entries", "stream=width,height,codec_name,avg_frame_rate,nb_read_frames",
        )
        v = datos["streams"][0]
        self.assertEqual((v["width"], v["height"]), (1080, 1920))
        self.assertEqual(v["codec_name"], "h264")
        num, den = v["avg_frame_rate"].split("/")
        self.assertAlmostEqual(int(num) / int(den), 30.0, places=3)
        self.assertLessEqual(abs(int(v["nb_read_frames"]) - 60), 1, "no tiene 60 cuadros (±1)")

    def test_2_still_fondo_del_estilo_y_texto_en_la_banda(self):
        im = still("prueba.png", PROPS_REL)
        self.assertEqual(im.size, (1080, 1920))
        self.assertTrue(
            parecido(im.getpixel((20, 20)), rgb(FONDO_OSCURO), 6),
            "el fondo no es fondo_oscuro: %s" % (im.getpixel((20, 20)),),
        )

        banda = im.crop((0, BANDA_Y[0], 1080, BANDA_Y[1] + 1))
        acento = rgb(ACENTO_PRINCIPAL)
        pintados = sum(n for n, c in banda.getcolors(maxcolors=1_000_000) if parecido(c, acento, 12))
        self.assertGreater(pintados, 0, "no hay píxeles de acento_principal en la banda y %s" % (BANDA_Y,))

    def test_3_texto_con_tildes_y_enie(self):
        props = props_con("props-tildes", {"texto": "ÑANDÚ ACCIÓN"})
        im = still("prueba-tildes.png", props)
        self.assertEqual(im.size, (1080, 1920))

    def test_4_los_colores_salen_del_estilo_no_del_codigo(self):
        props = props_con("props-azul", {"fondo_oscuro": "#0000FF"})
        im = still("prueba-azul.png", props)
        self.assertTrue(
            parecido(im.getpixel((20, 20)), (0, 0, 255), 6),
            "el fondo no siguió al estilo: %s" % (im.getpixel((20, 20)),),
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
