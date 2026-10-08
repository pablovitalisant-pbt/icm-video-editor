"""Tests de S-119: los movimientos de la persona en `Montaje` (zooms nuevos y camara).

Todo es visual: `npx remotion still` sobre la composicion `Montaje` + Pillow, como
`test_persona.py` / `test_montaje.py`. El video base es sintetico (FFmpeg): un rectangulo
acento_secundario 1080x1920 con un cuadrado blanco de 100 px centrado en (540, 672)
(= 0,35 del alto: los ojos en reel, el `origen_y` por defecto). El cuadrado mide la
escala y su centro mide el desplazamiento.

El plan de la demo es props/demo-movimiento.json (sin encuadre que estorbe: escala 1,0
en todo el reel); cada test le pisa `zooms` o `camara`.
"""

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np
from PIL import Image

from estilo_fijo import props_fijos

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

RAIZ = Path(__file__).resolve().parents[1]
PROPS_REL = props_fijos("demo-movimiento.json", "texto")  # S-044: estilo fijo, no el real
PROPS = RAIZ / PROPS_REL
SALIDA = RAIZ / "out"

# Del estilo FIJO de prueba (tests/estilos/texto.json): los tests no se atan al estilo real.
FIJO = json.loads((RAIZ / "tests" / "estilos" / "texto.json").read_text(encoding="utf-8"))
ZOOM_EFASIS = FIJO["animacion"]["zoom_enfasis"]

ACENTO_SECUNDARIO = "#E1BFB3"

DURACION_S = 6
CENTRO_X = 540
CENTRO_Y = 672  # 0,35 * 1920
LADO_CUADRADO = 100
ESQUINAS = ((2, 2), (1077, 2), (2, 1917), (1077, 1917))

_PUB = Path(tempfile.mkdtemp(prefix="movimiento-publico-"))
_STILLS = {}

MARCA = RAIZ.parents[1] / "marcas" / "servicios-digitales-pbt"


def _video():
    """La persona sintetica: rectangulo del color de la persona con un cuadrado blanco.
    Los archivos de marca se copian al lado (las fuentes del estilo se sirven de ahi)."""
    subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-f", "lavfi",
         "-i", "color=c=0xE1BFB3:s=1080x1920:r=30:d=%d" % DURACION_S,
         "-vf", "drawbox=x=%d:y=%d:w=%d:h=%d:color=white:t=fill"
                % (CENTRO_X - LADO_CUADRADO // 2, CENTRO_Y - LADO_CUADRADO // 2,
                   LADO_CUADRADO, LADO_CUADRADO),
         "-c:v", "libx264", "-pix_fmt", "yuv420p", "-an",
         str(_PUB / "corte.mp4")],
        check=True,
    )
    shutil.copytree(MARCA, _PUB, dirs_exist_ok=True)


def setUpModule():
    _video()


def tearDownModule():
    shutil.rmtree(_PUB, ignore_errors=True)


def rgb(hexadecimal):
    h = hexadecimal.lstrip("#")
    return tuple(int(h[i : i + 2], 16) for i in (0, 2, 4))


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
    """demo-movimiento.json (estilo fijo) con claves pisadas; la deja en out/."""
    plan = json.loads(PROPS.read_text(encoding="utf-8"))
    plan.update(cambios)
    SALIDA.mkdir(exist_ok=True)
    destino = SALIDA / (nombre + ".json")
    destino.write_text(json.dumps(plan, ensure_ascii=False, indent=1), encoding="utf-8")
    return "out/" + destino.name


def still(cuadro, props=None, nombre=None):
    """Un cuadro del plan de la demo (con cache) o de una variante."""
    clave = (nombre or "demo", cuadro)
    if clave not in _STILLS:
        SALIDA.mkdir(exist_ok=True)
        destino = SALIDA / ("movimiento-%s-%d.png" % (nombre or "demo", cuadro))
        if destino.exists():
            destino.unlink()
        remotion("still", "Montaje", "out/" + destino.name, "--frame=%d" % cuadro,
                 "--props=" + (props or PROPS_REL))
        _STILLS[clave] = Image.open(destino).convert("RGB")
    return _STILLS[clave]


def blanco(pixel):
    return min(pixel) >= 200


def fila_blanca(im, y):
    """(ancho, centro_x) del tramo blanco de la fila `y`; (0, None) si no hay."""
    px = im.load()
    xs = [x for x in range(im.width) if blanco(px[x, y])]
    return (0, None) if not xs else (max(xs) - min(xs) + 1, (min(xs) + max(xs)) / 2)


def centro_cuadrado(im):
    """Centro (x, y) del cuadrado blanco medido por sus pixeles."""
    a = np.asarray(im, dtype="int16")
    m = a.min(axis=2) >= 200
    ys, xs = np.nonzero(m)
    return float(xs.mean()), float(ys.mean())


class TestMovimiento(unittest.TestCase):
    def test_1_el_golpe_arranca_en_su_escala_y_fuera_de_la_ventana_vuelve_a_1(self):
        props = plan_variante("mov-golpe", {"zooms": [
            {"inicio_s": 1.0, "hasta_s": 3.0, "origen_y": 0.35, "escala": 1.3, "tipo": "golpe"}]})
        for cuadro, esperado, tol, quien in (
                (29, LADO_CUADRADO, 5, "antes de la ventana"),
                (30, 130, 6, "el primer cuadro de la ventana"),
                (95, LADO_CUADRADO, 5, "despues de la ventana")):
            ancho, _ = fila_blanca(still(cuadro, props, "mov-golpe"), CENTRO_Y)
            self.assertAlmostEqual(ancho, esperado, delta=tol,
                                   msg="el cuadro %d (%s) mide %s px" % (cuadro, quien, ancho))

    def test_2_el_zoom_suave_va_de_1_a_la_escala_con_la_curva_del_enfasis(self):
        escala = ZOOM_EFASIS["escala_final"]
        props = plan_variante("mov-suave", {"zooms": [
            {"inicio_s": 1.0, "hasta_s": 3.0, "origen_y": 0.35, "escala": escala,
             "tipo": "suave"}]})
        medio = round((1.0 + ZOOM_EFASIS["s"] / 2) * 30)  # mitad de la animacion
        ancho_medio, _ = fila_blanca(still(medio, props, "mov-suave"), CENTRO_Y)
        ancho_final, _ = fila_blanca(still(60, props, "mov-suave"), CENTRO_Y)
        esperado_medio = LADO_CUADRADO * (1 + (escala - 1) * (1 - 0.5 ** 3))
        self.assertAlmostEqual(ancho_medio, esperado_medio, delta=6,
                               msg="a mitad del zoom suave el cuadrado mide %s px" % ancho_medio)
        self.assertGreater(ancho_medio, LADO_CUADRADO + 3, "el zoom suave no crecio nada")
        self.assertAlmostEqual(ancho_final, LADO_CUADRADO * escala, delta=5,
                               msg="al final de la animacion el cuadrado mide %s px" % ancho_final)

    def test_3_el_empuje_crece_de_a_poco(self):
        props = plan_variante("mov-empuje", {"camara": [
            {"tipo": "empuje", "desde_s": 1.0, "hasta_s": 5.0, "intensidad": 1.0,
             "direccion": "derecha", "origen_y": 0.35}]})
        ancho_25, _ = fila_blanca(still(60, props, "mov-empuje"), CENTRO_Y)   # t = 2,0 s
        ancho_75, _ = fila_blanca(still(120, props, "mov-empuje"), CENTRO_Y)  # t = 4,0 s
        self.assertGreater(ancho_25, LADO_CUADRADO, "el empuje no empezo a crecer")
        self.assertLess(ancho_25, ancho_75, "el empuje no crece: %s al 25 %% y %s al 75 %%"
                        % (ancho_25, ancho_75))

    def test_4_el_paneo_a_la_derecha_mueve_el_cuadrado_sin_dejar_bordes(self):
        props = plan_variante("mov-paneo", {"camara": [
            {"tipo": "paneo", "desde_s": 1.0, "hasta_s": 5.0, "intensidad": 1.0,
             "direccion": "derecha", "origen_y": 0.35}]})
        persona = rgb(ACENTO_SECUNDARIO)
        centros = {}
        for cuadro in (60, 120):  # u = 0,25 y 0,75
            im = still(cuadro, props, "mov-paneo")
            _, centros[cuadro] = fila_blanca(im, CENTRO_Y)
            px = im.load()
            for xy in ESQUINAS:
                self.assertTrue(
                    all(abs(a - b) <= 12 for a, b in zip(px[xy], persona)),
                    "el cuadro %d del paneo deja un borde vacio en %s: %s" % (cuadro, xy, px[xy]))
        self.assertLess(centros[60], centros[120] - 10,
                        "el paneo a la derecha no movio el cuadrado: %s y %s"
                        % (centros[60], centros[120]))

    def test_5_el_temblor_mueve_cuadro_a_cuadro_y_es_determinista(self):
        props = plan_variante("mov-temblor", {"camara": [
            {"tipo": "temblor", "desde_s": 1.0, "hasta_s": 5.0, "intensidad": 1.0,
             "direccion": "derecha", "origen_y": 0.35}]})
        centros = [centro_cuadrado(still(c, props, "mov-temblor")) for c in (60, 61, 62, 63)]
        redondeados = {(round(x * 2) / 2, round(y * 2) / 2) for x, y in centros}
        self.assertGreater(len(redondeados), 1,
                           "el temblor no mueve el cuadrado entre cuadros seguidos: %s" % centros)

        # El mismo cuadro, renderizado otra vez, da la misma imagen (todo es funcion de `t`).
        otra = SALIDA / "movimiento-temblor-60-bis.png"
        if otra.exists():
            otra.unlink()
        remotion("still", "Montaje", "out/" + otra.name, "--frame=60", "--props=" + props)
        a = np.asarray(still(60, props, "mov-temblor"), dtype="int16")
        b = np.asarray(Image.open(otra).convert("RGB"), dtype="int16")
        self.assertTrue(np.array_equal(a, b), "el mismo cuadro del temblor salio distinto")

    def test_6_dos_zooms_que_se_pisan_rompen_el_render_con_el_mensaje(self):
        props = plan_variante("mov-pisados", {"zooms": [
            {"inicio_s": 1.0, "hasta_s": 3.0, "origen_y": 0.35, "escala": 1.2, "tipo": "suave"},
            {"inicio_s": 2.0, "hasta_s": 4.0, "origen_y": 0.35, "escala": 1.2, "tipo": "suave"}]})
        r = remotion("still", "Montaje", "out/mov-pisados.png", "--frame=90",
                     "--props=" + props, esperar_fallo=True)
        salida = (r.stdout or "") + (r.stderr or "")
        self.assertNotEqual(r.returncode, 0, "dos zooms pisados no rompieron el render:\n%s"
                            % salida[-2000:])
        self.assertIn("zoom", salida.lower(), "el error no nombra los zooms:\n%s" % salida[-2000:])
        self.assertIn("pisan", salida.lower(), "el error no dice que se pisan:\n%s" % salida[-2000:])


if __name__ == "__main__":
    unittest.main(verbosity=2)
