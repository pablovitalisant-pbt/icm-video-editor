"""Tests de la demo t8 de tecnicas (S-080): entrar, salir y quedarse, con resortes.

Los archivos se leen como texto: es una demo de HyperFrames y lo que se controla
es lo que dice su codigo (que los resortes se usen, que no haya fundidos ni nada
que dependa del reloj), sin abrir el navegador.
"""

import json
import re
import unittest
from pathlib import Path

ICM = Path(__file__).resolve().parents[3]
TECNICAS = ICM / "_sistema" / "hyperframes" / "tecnicas"
T8 = TECNICAS / "compositions" / "t8.html"

# Las siete capas que ya estaban en index.html, con sus atributos (S-080).
CAPAS_ANTES = [
    ("t1", "0"), ("t2", "4.5"), ("t3", "9"), ("t4", "13.5"),
    ("t5", "18"), ("t6", "22.5"), ("t7", "27"),
]

# Las comprobaciones de index.motion.json antes de t8, tal cual estaban.
ASSERTIONS_ANTES = [
    {"kind": "appearsBy", "selector": "#t1-g1", "bySec": 0.7},
    {"kind": "appearsBy", "selector": "#t1-g2", "bySec": 0.95},
    {"kind": "appearsBy", "selector": "#t1-g4", "bySec": 2.25},
    {"kind": "appearsBy", "selector": "#t2-g1", "bySec": 5.2},
    {"kind": "appearsBy", "selector": "#t2-g2", "bySec": 6.68},
    {"kind": "appearsBy", "selector": "#t3-g1", "bySec": 9.7},
    {"kind": "appearsBy", "selector": "#t3-g2", "bySec": 10.0},
    {"kind": "appearsBy", "selector": "#t5-g1", "bySec": 18.75},
    {"kind": "appearsBy", "selector": "#t5-g2", "bySec": 19.35},
    {"kind": "appearsBy", "selector": "#t5-g3", "bySec": 19.95},
    {"kind": "appearsBy", "selector": "#t7-g1", "bySec": 27.7},
    {"kind": "appearsBy", "selector": "#t7-g2", "bySec": 28.85},
    {"kind": "appearsBy", "selector": "#t7-g3", "bySec": 29.7},
]

# Los seis golpes de t8: 31,5 + su segundo + 0,25 (S-080).
ASSERTIONS_T8 = [
    {"kind": "appearsBy", "selector": "#t8-g1", "bySec": 32.05},
    {"kind": "appearsBy", "selector": "#t8-g2", "bySec": 33.05},
    {"kind": "appearsBy", "selector": "#t8-g3", "bySec": 34.05},
    {"kind": "appearsBy", "selector": "#t8-g4", "bySec": 35.25},
    {"kind": "appearsBy", "selector": "#t8-g5", "bySec": 36.55},
    {"kind": "appearsBy", "selector": "#t8-g6", "bySec": 37.75},
]

# Lo que el render no puede reproducir porque salta de cuadro en cuadro (S-078).
PROHIBIDOS = [
    (re.compile(r"(?<![\w.#])transition(?:-[a-z-]+)?\s*:"), "transition:"),
    (re.compile(r"@keyframes\b"), "@keyframes"),
    (re.compile(r"setTimeout\("), "setTimeout"),
    (re.compile(r"setInterval\("), "setInterval"),
    (re.compile(r"requestAnimationFrame\("), "requestAnimationFrame"),
    (re.compile(r"Math\.random\("), "Math.random"),
    (re.compile(r"\bDate\b"), "Date"),
    (re.compile(r"['\"]?repeat['\"]?\s*:\s*-1\b"), "repeat: -1"),
    (re.compile(r"(?<![\w.#])will-change\s*:"), "will-change"),
    (re.compile(r"translate3d\("), "translate3d"),
    (re.compile(r"translateZ\("), "translateZ"),
]


def _leer(ruta):
    return ruta.read_text(encoding="utf-8")


def _objetos(texto):
    """El contenido de cada objeto literal { ... } del texto, con llaves balanceadas."""
    for m in re.finditer(r"\{", texto):
        prof = 0
        for j in range(m.start(), len(texto)):
            if texto[j] == "{":
                prof += 1
            elif texto[j] == "}":
                prof -= 1
                if prof == 0:
                    yield texto[m.start() + 1:j]
                    break


def _claves(objeto):
    """Las claves de primer nivel de un objeto literal de JS."""
    partes, prof, comilla, actual = [], 0, None, []
    for c in objeto:
        if comilla:
            actual.append(c)
            if c == comilla:
                comilla = None
        elif c in "\"'":
            comilla = c
            actual.append(c)
        elif c in "{[(":
            prof += 1
            actual.append(c)
        elif c in "}])":
            prof -= 1
            actual.append(c)
        elif c == "," and prof == 0:
            partes.append("".join(actual))
            actual = []
        else:
            actual.append(c)
    partes.append("".join(actual))
    return [p.split(":")[0].strip().strip("\"'") for p in partes if p.strip()]


def _twins_de_solo_opacidad(texto):
    """La duración de cada objeto de variables que solo cambia la opacidad."""
    for objeto in _objetos(texto):
        claves = set(_claves(objeto))
        if "duration" not in claves or claves - {"opacity", "duration"}:
            continue
        m = re.search(r"\bduration\s*:\s*([0-9]*\.?[0-9]+)", objeto)
        if m:
            yield float(m.group(1))


class TecnicasT8(unittest.TestCase):

    EXISTE = T8.exists()

    def setUp(self):
        self.html = _leer(T8) if self.EXISTE else ""

    def test_1_es_un_solo_template_con_raiz_t8(self):
        self.assertEqual(self.html.count("<template"), 1)
        self.assertIn('<template id="t8-template">', self.html)
        self.assertIn('data-composition-id="t8"', self.html)
        self.assertIn('data-width="1080"', self.html)
        self.assertIn('data-height="1920"', self.html)
        self.assertIn('data-duration="8"', self.html)

    def test_2_estan_los_seis_golpes(self):
        for n in range(1, 7):
            self.assertIn(f'id="t8-g{n}"', self.html)

    def test_3_carga_gsap_y_despues_resortes(self):
        self.assertIn("estilo/vendor/gsap.min.js", self.html)
        self.assertIn("estilo/vendor/resortes.js", self.html)
        i_gsap = self.html.index("estilo/vendor/gsap.min.js")
        i_resortes = self.html.index("estilo/vendor/resortes.js")
        self.assertLess(i_gsap, i_resortes)
        self.assertGreaterEqual(self.html.count("Resortes.hacia("), 6)

    def test_4_sin_curvas_de_rebote_escritas_a_mano(self):
        self.assertTrue(self.EXISTE, "falta compositions/t8.html")
        for curva in ("back.", "elastic", "bounce"):
            self.assertNotIn(curva, self.html)

    def test_5_ningun_twin_de_solo_opacidad_mayor_a_007(self):
        self.assertTrue(self.EXISTE, "falta compositions/t8.html")
        largos = [d for d in _twins_de_solo_opacidad(self.html) if d > 0.07]
        self.assertEqual(largos, [], f"tweens de solo opacidad demasiado largos: {largos}")

    def test_6_nada_de_lo_prohibido(self):
        self.assertTrue(self.EXISTE, "falta compositions/t8.html")
        hallados = [nombre for patron, nombre in PROHIBIDOS if patron.search(self.html)]
        self.assertEqual(hallados, [])

    def test_7_ningun_color_escrito_a_mano(self):
        self.assertTrue(self.EXISTE, "falta compositions/t8.html")
        hallados = re.findall(r"#[0-9a-fA-F]{3,8}\b|\brgba?\(|\bhsla?\(", self.html)
        self.assertEqual(hallados, [])

    def test_8_index_monta_t8_sin_tocar_las_siete_de_antes(self):
        html = _leer(TECNICAS / "index.html")
        self.assertRegex(
            html,
            r'<div id="t8-capa"[^>]*data-composition-id="t8"[^>]*'
            r'data-composition-src="compositions/t8.html"[^>]*'
            r'data-start="31\.5"[^>]*data-duration="8"',
        )
        self.assertRegex(
            html,
            r'id="root"[^>]*data-composition-id="main"[^>]*data-duration="39\.5"',
        )
        i_gsap = html.index("estilo/vendor/gsap.min.js")
        i_resortes = html.index("estilo/vendor/resortes.js")
        self.assertLess(i_gsap, i_resortes)
        for nombre, inicio in CAPAS_ANTES:
            linea = (
                f'<div id="{nombre}-capa" class="capa" data-composition-id="{nombre}" '
                f'data-composition-src="compositions/{nombre}.html" data-start="{inicio}" '
                f'data-duration="4" data-track-index="1"></div>'
            )
            self.assertIn(linea, html)

    def test_9_motion_json_duracion_y_seis_comprobaciones_nuevas(self):
        motion = json.loads(_leer(TECNICAS / "index.motion.json"))
        self.assertEqual(motion["duration"], 39.5)
        assertions = motion["assertions"]
        self.assertEqual(assertions[:len(ASSERTIONS_ANTES)], ASSERTIONS_ANTES)
        self.assertEqual(assertions[len(ASSERTIONS_ANTES):], ASSERTIONS_T8)


if __name__ == "__main__":
    unittest.main()
