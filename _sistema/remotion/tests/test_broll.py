"""Tests de S-154: el b-roll a pantalla completa en `Montaje` (A-050).

`Montaje` sobre un plan armado con `props_fijos("demo-montaje.json", "texto")` y medios
sintéticos: una persona de un color liso y un b-roll de otro (`ffmpeg -f lavfi color`), en
una carpeta temporal que se pasa con `--public-dir` junto con la marca (las fuentes).
La ventana del b-roll es [1, 2) s: el cuadro 45 (1,5 s) cae dentro y el 75 (2,5 s) fuera.
"""

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from PIL import Image

from estilo_fijo import props_fijos

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

RAIZ = Path(__file__).resolve().parents[1]
SALIDA = RAIZ / "out"
MARCA = RAIZ.parents[1] / "marcas" / "servicios-digitales-pbt"
PROPS_REL = props_fijos("demo-montaje.json", "texto")  # S-044: estilo fijo, no el real
PROPS = RAIZ / PROPS_REL

PERSONA = (0, 0, 255)   # azul liso
BROLL = (255, 0, 0)     # rojo liso
CENTRO = (540, 960)
CUADRO_DENTRO = 45      # 1,5 s: dentro de [1, 2)
CUADRO_FUERA = 75       # 2,5 s: fuera
CUADRO_CORTO = 52       # 1,733 s: el clip corto (0,5 s) ya termino y se sostiene su cuadro

_PUB = Path(tempfile.mkdtemp(prefix="broll-publico-"))


def _medios():
    """Persona azul de 4 s, b-roll rojo de 1 s y la marca (fuentes) en la carpeta pública."""
    subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-f", "lavfi",
         "-i", "color=c=0x0000FF:size=1080x1920:rate=30:duration=4",
         "-c:v", "libx264", "-pix_fmt", "yuv420p", str(_PUB / "persona.mp4")],
        check=True,
    )
    (_PUB / "broll").mkdir(parents=True, exist_ok=True)
    for nombre, segundos in (("m2.mp4", 1), ("m3.mp4", 0.5)):
        subprocess.run(
            ["ffmpeg", "-y", "-v", "error", "-f", "lavfi",
             "-i", "color=c=0xFF0000:size=1080x1920:rate=30:duration=%s" % segundos,
             "-c:v", "libx264", "-pix_fmt", "yuv420p", str(_PUB / "broll" / nombre)],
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


def props_variante(nombre, broll=None, solo_persona=False):
    """El plan de la demo reducido a la persona sola, con la ventana de b-roll [1, 2) s."""
    plan = json.loads(PROPS.read_text(encoding="utf-8"))
    plan.update({
        "video": {"archivo": "persona.mp4", "duracion_s": 4},
        "audio": None,
        "encuadre": {"origen_y": 0.35, "cortes": [{"en": 0, "escala": 1.0}]},
        "zoom": None, "zooms": [], "camara": [], "transiciones": [],
        "paneles": [], "capas": [], "luz": None, "fundido": None,
        "entrada_desenfoque": False, "solo_persona": solo_persona,
    })
    if broll is not None:
        plan["broll"] = broll
    SALIDA.mkdir(exist_ok=True)
    destino = SALIDA / (nombre + ".json")
    destino.write_text(json.dumps(plan, ensure_ascii=False, indent=1), encoding="utf-8")
    return "out/" + destino.name


def still(nombre, props_rel, cuadro):
    destino = SALIDA / (nombre + ".png")
    if destino.exists():
        destino.unlink()
    remotion("still", "Montaje", "out/" + destino.name, "--frame=%d" % cuadro,
             "--props=" + props_rel)
    return Image.open(destino).convert("RGB")


def cerca(pixel, color, tol=30):
    return all(abs(a - b) <= tol for a, b in zip(pixel, color))


class TestBrollMontaje(unittest.TestCase):
    def test_1_en_la_ventana_se_ve_el_broll_y_fuera_la_persona(self):
        """S-154: dentro de la ventana el centro es del color del b-roll; fuera, de la
        persona. Con `solo_persona: true` el b-roll se sigue dibujando."""
        ventana = [{"src": "broll/m2.mp4", "desde_s": 1.0, "hasta_s": 2.0}]
        dentro = still("broll-dentro", props_variante("broll-dentro", ventana), CUADRO_DENTRO)
        pixel = dentro.getpixel(CENTRO)
        self.assertTrue(cerca(pixel, BROLL), "el cuadro %d no tiene el b-roll en el centro: %s"
                        % (CUADRO_DENTRO, pixel))

        fuera = still("broll-fuera", props_variante("broll-fuera", ventana), CUADRO_FUERA)
        pixel = fuera.getpixel(CENTRO)
        self.assertTrue(cerca(pixel, PERSONA), "el cuadro %d no tiene la persona en el centro: %s"
                        % (CUADRO_FUERA, pixel))

        solo = still("broll-solo",
                     props_variante("broll-solo", ventana, solo_persona=True), CUADRO_DENTRO)
        pixel = solo.getpixel(CENTRO)
        self.assertTrue(cerca(pixel, BROLL),
                        "con solo_persona el cuadro %d no tiene el b-roll: %s"
                        % (CUADRO_DENTRO, pixel))

    def test_3_un_clip_mas_corto_que_su_ventana_sostiene_el_ultimo_cuadro(self):
        """S-154: el clip dura 0,5 s y la ventana 1 s; pasada su duración se sigue viendo
        su último cuadro (no se cuela la persona)."""
        corto = still("broll-corto",
                      props_variante("broll-corto", [{"src": "broll/m3.mp4",
                                                      "desde_s": 1.0, "hasta_s": 2.0}]),
                      CUADRO_CORTO)
        pixel = corto.getpixel(CENTRO)
        self.assertTrue(cerca(pixel, BROLL),
                        "el cuadro %d no sostiene el último cuadro del b-roll corto: %s"
                        % (CUADRO_CORTO, pixel))
        # Al revés: un clip de 1 s con ventana de 0,5 s se corta en `hasta_s`.
        largo = still("broll-largo",
                      props_variante("broll-largo", [{"src": "broll/m2.mp4",
                                                      "desde_s": 1.0, "hasta_s": 1.5}]),
                      50)  # 1,667 s
        pixel = largo.getpixel(CENTRO)
        self.assertTrue(cerca(pixel, PERSONA),
                        "el cuadro 50 sigue mostrando el b-roll después de hasta_s: %s" % (pixel,))

    def test_2_un_broll_mal_formado_rompe_el_render_nombrando_broll(self):
        """S-154: `hasta_s` no mayor que `desde_s` en `plan.broll` es un error claro."""
        props = props_variante("broll-roto",
                               [{"src": "broll/m2.mp4", "desde_s": 2.0, "hasta_s": 1.0}])
        r = remotion("still", "Montaje", "out/broll-roto.png", "--frame=%d" % CUADRO_DENTRO,
                     "--props=" + props, esperar_fallo=True)
        self.assertNotEqual(r.returncode, 0, "el b-roll mal formado no rompio el render")
        salida = (r.stdout or "") + (r.stderr or "")
        self.assertIn("broll", salida.lower(), "el error no nombra el b-roll:\n%s" % salida[-2000:])


if __name__ == "__main__":
    unittest.main(verbosity=2)
