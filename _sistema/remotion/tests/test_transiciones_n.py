"""Tests de S-120: las transiciones nuevas de `Montaje` (destello, fundido a negro,
desenfoque, zoom de paso y barrido).

Todo es visual: `npx remotion still` sobre la composicion `Montaje` + Pillow. El video
base es el `corte.mp4` sintetico de `test_montaje.py` (testsrc2: barras de color
verticales de 180 px, 1080x1920 30 fps). La carpeta publica lleva ademas marca/ (las
fuentes del estilo fijo). El plan de la demo es props/demo-transiciones-n.json (escala
1,0 en todo el reel); cada test le pisa `transiciones`.
"""

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np
from PIL import Image, ImageStat

from estilo_fijo import props_fijos

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

RAIZ = Path(__file__).resolve().parents[1]
PROPS_REL = props_fijos("demo-transiciones-n.json", "texto")  # S-044: estilo fijo, no el real
PROPS = RAIZ / PROPS_REL
SALIDA = RAIZ / "out"
MARCA = RAIZ.parents[1] / "marcas" / "servicios-digitales-pbt"

DURACION_S = 6
CENTRO_S = 3.0
CUADRO_CENTRO = 90   # 3,0 s
CUADRO_30 = 30       # 1,0 s, fuera de toda ventana de la demo
# Barras de testsrc2 (rojo|verde|amarillo|azul|magenta|cian), 180 px cada una a escala 1,0.
BORDE_VERDE_X = 180

_PUB = Path(tempfile.mkdtemp(prefix="transiciones-n-publico-"))
_STILLS = {}


def _medios():
    """El `corte.mp4` sintetico (testsrc2, como test_montaje.py) y marca/ al lado."""
    subprocess.run(
        ["ffmpeg", "-y", "-v", "error",
         "-f", "lavfi", "-i", "testsrc2=size=1080x1920:rate=30:duration=6",
         "-c:v", "libx264", "-pix_fmt", "yuv420p", "-an",
         str(_PUB / "corte.mp4")],
        check=True,
    )
    shutil.copytree(MARCA, _PUB, dirs_exist_ok=True)


def setUpModule():
    _medios()


def tearDownModule():
    shutil.rmtree(_PUB, ignore_errors=True)


def remotion(*args, timeout=900, esperar_fallo=False):
    r = subprocess.run(
        ["cmd", "/c", "npx", "remotion", *args, "--public-dir=" + str(_PUB)],
        cwd=str(RAIZ),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=timeout,
    )
    if not esperar_fallo and r.returncode != 0:
        raise AssertionError(
            "remotion fallo (%s):\n%s\n%s"
            % (r.returncode, (r.stdout or "")[-3000:], (r.stderr or "")[-3000:])
        )
    return r


def plan_variante(nombre, cambios):
    """demo-transiciones-n.json (estilo fijo) con claves pisadas; la deja en out/."""
    plan = json.loads(PROPS.read_text(encoding="utf-8"))
    plan.update(cambios)
    SALIDA.mkdir(exist_ok=True)
    destino = SALIDA / (nombre + ".json")
    destino.write_text(json.dumps(plan, ensure_ascii=False, indent=1), encoding="utf-8")
    return "out/" + destino.name


def still(cuadro, props=None, nombre=None):
    """Un cuadro del plan (con cache): el de la demo o el de una variante."""
    clave = (nombre or "demo", cuadro)
    if clave not in _STILLS:
        SALIDA.mkdir(exist_ok=True)
        destino = SALIDA / ("transn-%s-%d.png" % (nombre or "demo", cuadro))
        if destino.exists():
            destino.unlink()
        remotion("still", "Montaje", "out/" + destino.name, "--frame=%d" % cuadro,
                 "--props=" + (props or PROPS_REL))
        _STILLS[clave] = Image.open(destino).convert("RGB")
    return _STILLS[clave]


def media(im):
    return ImageStat.Stat(im.convert("L")).mean[0]


def varianza_laplaciano(im):
    """Varianza del laplaciano (nitidez): baja cuando el cuadro esta borroso."""
    a = np.asarray(im.convert("L"), dtype="float64")
    lap = (-4 * a[1:-1, 1:-1] + a[:-2, 1:-1] + a[2:, 1:-1]
           + a[1:-1, :-2] + a[1:-1, 2:])
    return float(lap.var())


def borde_verde(im):
    """Primer x (desde la izquierda) con la columna verde dominante.

    Se promedian las filas (a lo alto de la barra) para que los elementos que se mueven
    en testsrc2 no tapen la franja verde en una fila suelta: sirve igual con el cuadro
    desplazado o escalado."""
    col = np.asarray(im, dtype="float64").mean(axis=0)
    for x in range(im.width):
        r, g, b = col[x]
        if g > 150 and g - r > 60 and g - b > 60:
            return x
    return None


class TestTransicionesN(unittest.TestCase):
    def test_4_destello_en_su_centro_suben_las_luces(self):
        props = plan_variante("transn-destello", {"transiciones": [
            {"tipo": "destello", "centro_s": CENTRO_S, "dur_s": 0.2,
             "direccion": "izquierda"}]})
        con = media(still(CUADRO_CENTRO, props, "transn-destello"))
        sin = media(still(CUADRO_CENTRO))
        self.assertGreater(con, sin + 0.5,
                           "el destello no subio la luma: %.2f vs %.2f" % (con, sin))

    def test_5_fundido_negro_en_su_centro_tapa_todo(self):
        props = plan_variante("transn-fundido", {"transiciones": [
            {"tipo": "fundido_negro", "centro_s": CENTRO_S, "dur_s": 0.4,
             "direccion": "izquierda"}]})
        tono = media(still(CUADRO_CENTRO, props, "transn-fundido"))
        self.assertLess(tono, 0.05, "el fundido a negro no tapo todo: luma %.3f" % tono)

    def test_6_desenfoque_en_su_centro_pierde_nitidez(self):
        props = plan_variante("transn-desenfoque", {"transiciones": [
            {"tipo": "desenfoque", "centro_s": CENTRO_S, "dur_s": 0.3,
             "direccion": "izquierda"}]})
        con = varianza_laplaciano(still(CUADRO_CENTRO, props, "transn-desenfoque"))
        sin = varianza_laplaciano(still(CUADRO_CENTRO))
        self.assertLess(con, 0.5 * sin,
                        "el desenfoque no bajo la nitidez: %.1f vs %.1f" % (con, sin))

    def test_7_zoom_en_su_centro_agranda_el_cuadro(self):
        props = plan_variante("transn-zoom", {"transiciones": [
            {"tipo": "zoom", "centro_s": CENTRO_S, "dur_s": 0.3,
             "direccion": "izquierda"}]})
        borde = borde_verde(still(CUADRO_CENTRO, props, "transn-zoom"))
        self.assertIsNotNone(borde, "el cuadro del zoom no tiene barras verdes")
        escala = (540 - borde) / (540 - BORDE_VERDE_X)
        self.assertAlmostEqual(escala, 1.15, delta=0.04,
                               msg="el zoom no agrando 1,15x: borde verde en %s (escala %.3f)"
                                   % (borde, escala))

    def test_8_barrido_a_la_izquierda_sale_y_vuelve_del_otro_lado(self):
        """Barrido de 1 s centrado en 3,0 s: en el cuadro 81 (x = -0,6) la imagen se fue a
        la izquierda; en el 99 (x = +0,6) entra desde la derecha. El borde rojo->verde
        (180 px a escala 1,0) se corre ~151 px a cada lado."""
        props = plan_variante("transn-barrido", {"transiciones": [
            {"tipo": "barrido", "centro_s": CENTRO_S, "dur_s": 1.0,
             "direccion": "izquierda"}]})
        izq = borde_verde(still(81, props, "transn-barrido"))
        der = borde_verde(still(99, props, "transn-barrido"))
        self.assertIsNotNone(izq, "el barrido antes del centro no tiene barras verdes")
        self.assertIsNotNone(der, "el barrido despues del centro no tiene barras verdes")
        self.assertLess(izq, BORDE_VERDE_X - 80,
                        "antes del centro la imagen no salio a la izquierda: borde en %s" % izq)
        self.assertGreater(der, BORDE_VERDE_X + 80,
                           "despues del centro la imagen no entra desde la derecha: borde en %s" % der)

    def test_9_fuera_de_la_ventana_el_cuadro_es_identico(self):
        props = plan_variante("transn-fuera", {"transiciones": [
            {"tipo": "destello", "centro_s": CENTRO_S, "dur_s": 0.2,
             "direccion": "izquierda"}]})
        fuera = np.asarray(still(CUADRO_30, props, "transn-fuera"), dtype="int16")
        base = np.asarray(still(CUADRO_30), dtype="int16")
        self.assertTrue(np.array_equal(fuera, base),
                        "un cuadro fuera de la ventana cambio con la transicion")
        # La ventana de la demo cubre el cuadro 90: ahi el cuadro SI tiene que cambiar
        # (si no, la igualdad de arriba valdria por no pasar nada).
        dentro = np.asarray(still(CUADRO_CENTRO, props, "transn-fuera"), dtype="int16")
        centro = np.asarray(still(CUADRO_CENTRO), dtype="int16")
        self.assertFalse(np.array_equal(dentro, centro),
                         "el destello no cambio el cuadro de su centro")


if __name__ == "__main__":
    unittest.main(verbosity=2)
