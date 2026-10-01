"""Tests de S-040: tratamiento "tarjetas" (B11 ronda 1).

Lógica pura: `src/logica/tarjetas.ts` no es un módulo de React; se corre tal cual con
`node` (type stripping de Node 22) a través de `tests/tarjetas_check.mjs`, que imprime
un JSON con los casos y las aserciones viven acá.
Visuales: `npx remotion still` + Pillow, contra el render real de las composiciones.
"""

import json
import re
import subprocess
import unittest
from pathlib import Path

from PIL import Image, ImageChops

from estilo_fijo import props_fijos

RAIZ = Path(__file__).resolve().parents[1]
CHECK = RAIZ / "tests" / "tarjetas_check.mjs"
COMPONENTES = RAIZ / "src" / "componentes"
SALIDA = RAIZ / "out"
PUBLIC_DIR = "../../estilos/servicios-digitales-pbt/marca"

# S-044: el tratamiento tarjetas se prueba con el estilo fijo "tarjetas"; la comparación
# sin tratamiento (panel sin `fondo`) usa el estilo fijo "texto".
PROPS_TARJETAS = props_fijos("demo-composicion-tarjetas.json", "tarjetas")
PROPS_COMPOSICION = props_fijos("demo-composicion.json", "texto")
PROPS_FRASE = props_fijos("demo-frase.json", "tarjetas")
# `demo-frase-peso.json` solo se diferenciaba en `estilo.tipografias.titulos.peso` (400), que
# `props_fijos` reemplaza: la variante de peso se vuelve a aplicar con `cambios`.
PROPS_FRASE_PESO = props_fijos(
    "demo-frase-peso.json", "tarjetas",
    cambios=lambda p: p["estilo"]["tipografias"]["titulos"].update({"peso": 400}),
)

# Del style-system.json de servicios-digitales-pbt (A07/A-016).
FONDO_OSCURO = "#111111"
FONDO_CLARO = "#F9F9F9"
ACENTO_PRINCIPAL = "#F26522"
ACENTO_SECUNDARIO = "#E1BFB3"
TEXTO_SOBRE_ACENTO = "#111111"
TEXTO_SOBRE_OSCURO = "#FFFFFF"

# Cuadros de las demos (30 fps).
CUADRO_PESO = 45   # 1,5 s: la frase entera
CUADRO_PANEL = 90  # 3 s: panel puesto y ya sin renglones (ni tarjeta ni rótulo todavía)
CUADRO_ROTULO = 140  # 4,67 s: rótulo entero y asentado (salida_s = 5)

CENTRO_ROTULO_Y = 1150
SOMBRA_PX = 10
ZONA_X = (65, 1015)
ZONA_Y1 = 1250
BANDA_ROTULO = (0, 1000, 1080, 1250)

# El cuadrado blanco de los "ojos" de la persona sustituta, ya desplazada por el panel:
# cae dentro de la banda del rótulo. Se pinta con el color de la persona para medir solo el rótulo.
OJOS = (480, 1070, 600, 1180)


def rgb(hexadecimal):
    h = hexadecimal.lstrip("#")
    return tuple(int(h[i : i + 2], 16) for i in (0, 2, 4))


def subproceso(*args, **kwargs):
    return subprocess.run(list(args), cwd=str(RAIZ), capture_output=True, text=True,
                          encoding="utf-8", errors="replace", **kwargs)


def remotion(*args, timeout=900):
    return subproceso("cmd", "/c", "npx", "remotion", *args, "--public-dir=" + PUBLIC_DIR, timeout=timeout)


def remotion_ok(*args, timeout=900):
    r = remotion(*args, timeout=timeout)
    if r.returncode != 0:
        raise AssertionError(
            "remotion falló (%s):\n%s\n%s" % (r.returncode, (r.stdout or "")[-3000:], (r.stderr or "")[-3000:])
        )
    return r


def props_sin_panel_fondo():
    """La composición con el estilo fijo "texto", que no trae `formatos.reel.panel.fondo`.

    Cubre el camino de reserva del panel (fondo_oscuro) cuando el estilo no define el token
    (S-040 4). Sale de `props_fijos` (S-044), no del estilo real.
    """
    props = json.loads((RAIZ / PROPS_COMPOSICION).read_text(encoding="utf-8"))
    props["estilo"]["formatos"]["reel"]["panel"].pop("fondo", None)
    SALIDA.mkdir(exist_ok=True)
    destino = SALIDA / "props-composicion-sin-panel-fondo.json"
    destino.write_text(json.dumps(props, ensure_ascii=False, indent=1), encoding="utf-8")
    return "out/" + destino.name


def still(nombre, composicion, frame, props):
    destino = SALIDA / nombre
    if destino.exists():
        destino.unlink()
    remotion_ok("still", composicion, "out/" + nombre, "--frame=%d" % frame, "--props=" + props)
    return Image.open(destino).convert("RGB")


def mascara(im, color, tol):
    """Píxeles a menos de `tol` de `color` por canal."""
    fondo = Image.new("RGB", im.size, color)
    return ImageChops.difference(im, fondo).convert("L").point(lambda v: 255 if v <= tol else 0, mode="L")


def cuenta(im, color, tol):
    return mascara(im, color, tol).histogram()[255]


def caja(im, color, tol):
    return mascara(im, color, tol).getbbox()


def cerca(im, xy, color, tol):
    return all(abs(a - b) <= tol for a, b in zip(im.getpixel(xy), color))


def medir(im, color, tol, rect, hueco=None):
    """Cuenta de píxeles de `color` dentro de `rect` (coords absolutas), sin mirar `hueco`.

    `hueco` sale del área contada: es la persona sustituta de la demo (su cuadrado de "ojos"
    es blanco y no es parte del rótulo), no la pieza que se está probando.
    """
    m = mascara(im, color, tol).crop(rect)
    area = m.width * m.height
    if hueco:
        h = (
            max(hueco[0] - rect[0], 0),
            max(hueco[1] - rect[1], 0),
            min(hueco[2] - rect[0], m.width),
            min(hueco[3] - rect[1], m.height),
        )
        if h[2] > h[0] and h[3] > h[1]:
            m.paste(0, h)
            area -= (h[2] - h[0]) * (h[3] - h[1])
    return m.histogram()[255], area


class TestTarjetasLogica(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        SALIDA.mkdir(exist_ok=True)
        r = subproceso("node", str(CHECK))
        if r.returncode != 0:
            raise AssertionError("tarjetas_check.mjs falló:\n%s\n%s" % ((r.stdout or "")[-3000:], (r.stderr or "")[-3000:]))
        cls.d = json.loads(r.stdout)

    def test_1_tratamiento_con_y_sin_la_clave(self):
        self.assertEqual(self.d["tratamiento"]["tarjetas"], "tarjetas")
        self.assertEqual(self.d["tratamiento"]["texto"], "texto")
        self.assertEqual(self.d["tratamiento"]["sin_clave"], "texto")

    def test_2_estilo_tarjeta_clara_y_de_acento(self):
        clara = self.d["tarjeta_titulos"]
        self.assertEqual(clara["backgroundColor"], FONDO_CLARO)
        self.assertEqual(clara["color"], "#1A1C1C")
        self.assertEqual(clara["border"], "4px solid " + FONDO_OSCURO)
        self.assertEqual(clara["borderRadius"], 16)
        self.assertEqual(clara["boxShadow"], "10px 10px 0 " + FONDO_OSCURO)
        self.assertEqual(clara["padding"], "18px 32px 6px 32px")  # relleno_titulos_px
        self.assertEqual(clara["boxSizing"], "border-box")
        self.assertEqual(clara["transform"], "rotate(1.5deg)")

        acento = self.d["tarjeta_acento"]
        self.assertEqual(acento["backgroundColor"], ACENTO_PRINCIPAL)
        self.assertEqual(acento["color"], TEXTO_SOBRE_ACENTO)

        # Re llano de texto y sin `i`: sin giro.
        texto = self.d["tarjeta_texto"]
        self.assertEqual(texto["padding"], "12px 28px 12px 12px")  # relleno_texto_px
        self.assertNotIn("transform", texto)

    def test_3_los_giros_rotan_por_giros_deg(self):
        # giros_deg = [1.5, -1, 2, -1.5]; i = 4 vuelve al primero.
        self.assertEqual(self.d["tarjeta_giros"], ["rotate(1.5deg)", "rotate(-1deg)", "rotate(1.5deg)"])

    def test_4_pildora_y_apagado(self):
        pildora = self.d["pildora"]
        self.assertEqual(pildora["backgroundColor"], FONDO_OSCURO)
        self.assertEqual(pildora["color"], TEXTO_SOBRE_OSCURO)
        self.assertEqual(pildora["borderRadius"], 999)
        self.assertEqual(pildora["padding"], "12px 32px")
        self.assertEqual(pildora["transform"], "rotate(-2deg)")

        apagado = self.d["apagado"]
        self.assertEqual(apagado["backgroundColor"], "#EDEDED")
        self.assertEqual(apagado["color"], "#595959")
        self.assertEqual(apagado["border"], "4px dashed #BDBDBD")
        self.assertNotIn("boxShadow", apagado)
        self.assertNotIn("transform", apagado)

    def test_5_el_token_que_falta_se_nombra(self):
        self.assertIn("texto_sobre_acento", self.d["error_texto_sobre_acento"] or "")
        self.assertIn("tarjetas", self.d["error_tarjetas"] or "")


class TestTarjetasComponentes(unittest.TestCase):
    def test_6_ningun_peso_numerico_escrito_en_los_componentes(self):
        prohibidos = (
            ("fontWeight", re.compile(r"fontWeight:\s*\d")),
            ("peso={n}", re.compile(r"peso=\{\s*\d")),
            ("medir(n)", re.compile(r"medir\([^)]*,\s*\d+(?:\.\d+)?\s*,")),
        )
        for archivo in sorted(COMPONENTES.rglob("*.tsx")):
            texto = archivo.read_text(encoding="utf-8")
            for nombre, patron in prohibidos:
                hallado = patron.search(texto)
                if hallado:
                    self.fail("%s tiene un peso numerico (%s): %s" % (archivo.name, nombre, hallado.group(0)))

    def test_7_el_peso_de_titulos_cambia_los_pixeles_de_acento(self):
        fuerte = still("tarj-peso-700.png", "DemoFrase", CUADRO_PESO, PROPS_FRASE)
        normal = still("tarj-peso-400.png", "DemoFrase", CUADRO_PESO, PROPS_FRASE_PESO)
        a = cuenta(fuerte, rgb(ACENTO_PRINCIPAL), 12)
        b = cuenta(normal, rgb(ACENTO_PRINCIPAL), 12)
        self.assertGreater(b, 0, "no hay acento_principal en el cuadro 45")
        self.assertGreaterEqual(
            a, b * 1.15, "el peso 700 no da al menos 15 %% mas de acento que 400: %d vs %d" % (a, b)
        )

    def test_8_el_panel_usa_panel_fondo_si_el_token_existe(self):
        con = still("tarj-panel-tarjetas.png", "DemoComposicion", CUADRO_PANEL, PROPS_TARJETAS)
        sin = still("tarj-panel-hoy.png", "DemoComposicion", CUADRO_PANEL, props_sin_panel_fondo())
        self.assertTrue(
            cerca(con, (540, 600), rgb(FONDO_CLARO), 4), "el panel no es fondo_claro: %s" % (con.getpixel((540, 600)),)
        )
        self.assertTrue(
            cerca(sin, (540, 600), rgb(FONDO_OSCURO), 4),
            "el panel sin el token no es fondo_oscuro: %s" % (sin.getpixel((540, 600)),),
        )

    def test_9_el_rotulo_en_tarjetas_tiene_tarjeta_de_acento_pildora_y_sombra(self):
        im = still("tarj-rotulo.png", "DemoComposicion", CUADRO_ROTULO, PROPS_TARJETAS)
        banda = im.crop(BANDA_ROTULO)

        local = caja(banda, rgb(ACENTO_PRINCIPAL), 12)
        self.assertIsNotNone(local, "no hay tarjeta de acento en el rótulo")
        rect = (local[0], local[1] + BANDA_ROTULO[1], local[2], local[3] + BANDA_ROTULO[1])

        # Todo dentro de la zona segura.
        self.assertGreaterEqual(rect[0], ZONA_X[0], "la tarjeta se sale por la izquierda: %s" % (rect,))
        self.assertLessEqual(rect[2], ZONA_X[1], "la tarjeta se sale por la derecha: %s" % (rect,))
        self.assertLessEqual(rect[3], ZONA_Y1, "la tarjeta baja de 1250: %s" % (rect,))

        acento, area = medir(im, rgb(ACENTO_PRINCIPAL), 12, rect)
        self.assertGreaterEqual(acento / area, 0.5, "menos del 50 %% de la tarjeta es acento")
        letra, _ = medir(im, rgb(TEXTO_SOBRE_ACENTO), 40, rect)
        self.assertGreaterEqual(letra / area, 0.03, "no se ve la letra sobre el acento")
        # El cuadrado blanco de los "ojos" de la persona sustituta no es letra: se excluye.
        blanco, _ = medir(im, rgb(TEXTO_SOBRE_OSCURO), 6, rect, OJOS)
        self.assertEqual(blanco, 0, "hay letra blanca pura en la tarjeta")

        # Sombra dura (fondo_oscuro) a la derecha y debajo. La tarjeta está girada, así que los
        # bordes se miden sobre una fila y una columna que la cruzan, no sobre su caja envolvente.
        yc = rect[1] + (rect[3] - rect[1]) // 2
        xc = rect[0] + (rect[2] - rect[0]) // 2
        fila = mascara(im, rgb(ACENTO_PRINCIPAL), 12).crop((0, yc, 1080, yc + 1)).getbbox()
        columna = mascara(im, rgb(ACENTO_PRINCIPAL), 12).crop((xc, 0, xc + 1, 1920)).getbbox()
        self.assertIsNotNone(fila, "la fila %d no cruza la tarjeta" % yc)
        self.assertIsNotNone(columna, "la columna %d no cruza la tarjeta" % xc)
        derecha, abajo = fila[2] - 1, columna[3] - 1
        for dx in range(2, SOMBRA_PX):
            self.assertTrue(
                cerca(im, (derecha + dx, yc), rgb(FONDO_OSCURO), 12), "no hay sombra a la derecha (+%d)" % dx
            )
        for dy in range(2, SOMBRA_PX):
            self.assertTrue(
                cerca(im, (xc, abajo + dy), rgb(FONDO_OSCURO), 12), "no hay sombra debajo (+%d)" % dy
            )

        # La píldora del logo, arriba de la tarjeta, en fondo_oscuro y dentro de la zona.
        arriba = im.crop((0, 900, 1080, rect[1]))
        pil = caja(arriba, rgb(FONDO_OSCURO), 12)
        self.assertIsNotNone(pil, "no hay píldora del logo arriba de la tarjeta")
        self.assertGreaterEqual(pil[0], ZONA_X[0], "la píldora se sale por la izquierda: %s" % (pil,))
        self.assertLessEqual(pil[2], ZONA_X[1], "la píldora se sale por la derecha: %s" % (pil,))


if __name__ == "__main__":
    unittest.main(verbosity=2)
