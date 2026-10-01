"""Tests de S-013: primitivas de gráficos Lienzo, Pop, Escalonado, MaquinaEscribir y Brillo (A08).

Lógica pura: `src/logica/animacion.ts` no es un módulo de React, así que se corre
tal cual con `node` (type stripping de Node 22). El contrato no permite agregar un
archivo puente, así que el guion va embebido acá y se le pasa a `node --eval` con
`--input-type=module` (import dinámico por URL `file://` del `.ts`).
Visuales: `npx remotion still` + Pillow, contra el render real de `DemoGraficos`.
"""

import json
import subprocess
import unittest
from pathlib import Path

from PIL import Image, ImageChops, ImageStat

from estilo_fijo import props_fijos

RAIZ = Path(__file__).resolve().parents[1]
PROPS_REL = props_fijos("demo-graficos.json", "texto")  # S-044: estilo fijo, no el real
PROPS = RAIZ / PROPS_REL
MODULO = RAIZ / "src" / "logica" / "animacion.ts"
SALIDA = RAIZ / "out"
PUBLIC_DIR = "../../estilos/servicios-digitales-pbt/marca"

# Del style-system.json de servicios-digitales-pbt (A07/A-016).
FONDO_OSCURO = "#111111"
ACENTO_PRINCIPAL = "#F26522"
ACENTO_SECUNDARIO = "#E1BFB3"
TEXTO_SOBRE_OSCURO = "#FFFFFF"

# Reparto vertical de la demo (1080 x 1920): título en y 500, círculo en y 850,
# lista de 3 renglones de 56 px centrada en y 1100 -> 1016..1184.
BANDA_TITULO = (0, 400, 1080, 620)
BANDA_CIRCULO = (0, 700, 1080, 1000)
RENGLONES = [(0, 1016, 1080, 1072), (0, 1072, 1080, 1128), (0, 1128, 1080, 1184)]
RECT_BRILLO = RENGLONES[1]  # el brillo señala el renglón 2
ZONA_X = (65, 1015)  # zona_segura x0/x1

# La tarjeta acento_secundario (700 x 90) detrás del renglón 2, centrada en x y con
# el pie en el pie del renglón 2 (y 1128): de y 1038 a 1128.
TARJETA = (190, 1038, 890, 1128)

# Cuadros de la demo (30 fps): 3 = 0,1 s (nada); 20 y 60 el título escribiéndose;
# 19 = 0,633 s (~60 % del pop que va de 0,5 a 0,75) y 30 ya asentado;
# 45 = 1,5 s (lista a medias) y 75 = 2,5 s (las 3); 84 = 2,8 s (brillo a mitad
# del barrido de 2,6 a 3,2) y 110 = 3,67 s (barrido terminado).
CUADRO_FONDO = 3
CUADRO_TITULO_MITAD = 20
CUADRO_TITULO_FIN = 60
CUADRO_POP_MITAD = 19
CUADRO_POP_FIN = 30
CUADRO_LISTA_UNA = 45
CUADRO_LISTA_TRES = 75
CUADRO_BRILLO = 84
CUADRO_SIN_BRILLO = 110


def rgb(hexadecimal):
    h = hexadecimal.lstrip("#")
    return tuple(int(h[i : i + 2], 16) for i in (0, 2, 4))


GUION = """
const {escalaPop, escalaAsentamiento, opacidadPop, caracteresVisibles} = await import(%s);

const POP_INICIO = 0.5, POP_S = 0.25, POP_MAX = 1.1;
const muestrasPop = [];
for (let i = 0; i <= 200; i++) {
  const t = POP_INICIO + (i / 200) * POP_S;
  muestrasPop.push([t, escalaPop(t, POP_INICIO, POP_S, POP_MAX)]);
}

const AS_S = 0.4, AS_ESCALA = 1.05;
const muestrasAs = [];
for (let i = 0; i <= 200; i++) {
  const t = (i / 200) * AS_S;
  muestrasAs.push([t, escalaAsentamiento(t, 0, AS_S, AS_ESCALA)]);
}

const MAQ_CPS = 25, MAQ_TOTAL = 19;
const muestrasMaq = [];
for (let i = 0; i <= 200; i++) {
  const t = (i / 200) * 1.5;
  muestrasMaq.push([t, caracteresVisibles(t, 0.2, MAQ_CPS, MAQ_TOTAL)]);
}

console.log(JSON.stringify({
  pop: {
    antes: escalaPop(0.4, POP_INICIO, POP_S, POP_MAX),
    inicio: escalaPop(POP_INICIO, POP_INICIO, POP_S, POP_MAX),
    fin: escalaPop(POP_INICIO + POP_S, POP_INICIO, POP_S, POP_MAX),
    muy_despues: escalaPop(9, POP_INICIO, POP_S, POP_MAX),
    escala_max: POP_MAX,
    mitad_s: POP_INICIO + 0.6 * POP_S,
    opacidad_inicio: opacidadPop(POP_INICIO, POP_INICIO, POP_S),
    opacidad_tercio: opacidadPop(POP_INICIO + POP_S / 3, POP_INICIO, POP_S),
    muestras: muestrasPop
  },
  asentamiento: {
    inicio: escalaAsentamiento(0, 0, AS_S, AS_ESCALA),
    fin: escalaAsentamiento(AS_S, 0, AS_S, AS_ESCALA),
    muy_despues: escalaAsentamiento(9, 0, AS_S, AS_ESCALA),
    escala_inicial: AS_ESCALA,
    muestras: muestrasAs
  },
  maquina: {
    antes: caracteresVisibles(0.19, 0.2, MAQ_CPS, MAQ_TOTAL),
    a_los_0_2: caracteresVisibles(0.2, 0, MAQ_CPS, MAQ_TOTAL),
    a_los_0_4: caracteresVisibles(0.4, 0.2, MAQ_CPS, MAQ_TOTAL),
    total: caracteresVisibles(0.2 + MAQ_TOTAL / MAQ_CPS + 0.01, 0.2, MAQ_CPS, MAQ_TOTAL),
    muy_despues: caracteresVisibles(9, 0.2, MAQ_CPS, MAQ_TOTAL),
    total_caracteres: MAQ_TOTAL,
    muestras: muestrasMaq
  }
}));
"""


def logica():
    """Corre `animacion.ts` con node y devuelve el JSON con los casos de la lógica pura."""
    r = subprocess.run(
        ["node", "--no-warnings", "--input-type=module", "-e", GUION % repr(MODULO.as_uri())],
        cwd=str(RAIZ),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=120,
    )
    if r.returncode != 0:
        raise AssertionError(
            "node no pudo correr animacion.ts (%s):\n%s\n%s"
            % (r.returncode, (r.stdout or "")[-2000:], (r.stderr or "")[-2000:])
        )
    return json.loads(r.stdout.strip())


def remotion(*args, timeout=900):
    """Corre `npx remotion ...` con cwd = _sistema/remotion. Devuelve el resultado crudo."""
    return subprocess.run(
        ["cmd", "/c", "npx", "remotion", *args, "--public-dir=" + PUBLIC_DIR],
        cwd=str(RAIZ),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=timeout,
    )


def remotion_ok(*args, timeout=900):
    r = remotion(*args, timeout=timeout)
    if r.returncode != 0:
        raise AssertionError(
            "remotion falló (%s):\n%s\n%s"
            % (r.returncode, (r.stdout or "")[-3000:], (r.stderr or "")[-3000:])
        )
    return r


def still(nombre, frame, props=PROPS_REL):
    destino = SALIDA / nombre
    if destino.exists():
        destino.unlink()
    remotion_ok("still", "DemoGraficos", "out/" + nombre, "--frame=%d" % frame, "--props=" + props)
    return Image.open(destino).convert("RGB")


def mascara(im, color, tol, cerca):
    """Píxeles a menos de `tol` de luminancia de `color` (cerca) o a más (cerca=False)."""
    fondo = Image.new("RGB", im.size, color)
    diferencia = ImageChops.difference(im, fondo).convert("L")
    return diferencia.point(lambda v: 255 if (v <= tol) == cerca else 0, mode="L")


def cuenta(im, color, tol, cerca=True):
    return mascara(im, color, tol, cerca).histogram()[255]


def caja(im, color, tol, cerca=True):
    """Bounding box de los píxeles parecidos a `color`, o None si no hay ninguno."""
    return mascara(im, color, tol, cerca).getbbox()


def visible(im, banda, color, tol=60):
    """Píxeles de `color` dentro de la banda (x0, y0, x1, y1)."""
    return cuenta(im.crop(banda), rgb(color), tol)


def luz(im, banda, umbral=60):
    """Píxeles claramente iluminados: por encima del fondo #111111 (luminancia 17)."""
    return sum(im.crop(banda).convert("L").histogram()[umbral + 1 :])


def brillo(im, banda):
    return ImageStat.Stat(im.crop(banda)).mean[0]


def pixel_cerca(im, xy, color, tol):
    return all(abs(a - b) <= tol for a, b in zip(im.getpixel(xy), rgb(color)))


def primera_columna_clara(im, y, x0, x1, umbral=210):
    """x de la primera columna con luminancia > `umbral` en la fila `y`, o None."""
    gris = im.convert("L")
    for x in range(x0, x1):
        if gris.getpixel((x, y)) > umbral:
            return x
    return None


class TestGraficos(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        SALIDA.mkdir(exist_ok=True)
        cls.logica = logica()

    def test_1_curvas_del_pop_y_del_asentamiento(self):
        p = self.logica["pop"]
        self.assertEqual(p["antes"], 0, "el pop se ve antes de su inicio: %s" % p["antes"])
        self.assertAlmostEqual(p["inicio"], 0, places=6, msg="el pop no arranca en 0")
        self.assertAlmostEqual(p["fin"], 1, places=6, msg="el pop no termina en 1: %s" % p["fin"])
        self.assertAlmostEqual(p["muy_despues"], 1, places=6, msg="el pop no queda en 1 despues")

        t_max, v_max = max(p["muestras"], key=lambda m: m[1])
        self.assertLess(
            abs(t_max - p["mitad_s"]),
            0.05,
            "el maximo del pop no esta al ~60 %% del tiempo: t=%s (se esperaba %s)" % (t_max, p["mitad_s"]),
        )
        self.assertAlmostEqual(v_max, p["escala_max"], places=3, msg="el maximo no es escala_max: %s" % v_max)
        for t, v in p["muestras"]:
            self.assertLessEqual(v, p["escala_max"] + 1e-9, "el pop se pasa de escala_max en t=%s: %s" % (t, v))
            self.assertGreaterEqual(v, 0, "escala negativa en t=%s: %s" % (t, v))

        self.assertEqual(p["opacidad_inicio"], 0, "el pop no arranca transparente")
        self.assertEqual(p["opacidad_tercio"], 1, "la opacidad del pop no llega a 1 en el primer tercio")

        a = self.logica["asentamiento"]
        self.assertAlmostEqual(a["inicio"], a["escala_inicial"], places=6, msg="no arranca en escala_inicial")
        self.assertAlmostEqual(a["fin"], 1, places=6, msg="el asentamiento no termina en 1: %s" % a["fin"])
        self.assertAlmostEqual(a["muy_despues"], 1, places=6, msg="el asentamiento no queda en 1")
        for t, v in a["muestras"]:
            self.assertGreaterEqual(v, 1, "el asentamiento baja de 1 en t=%s: %s" % (t, v))
            self.assertLessEqual(v, a["escala_inicial"] + 1e-9, "el asentamiento se pasa en t=%s: %s" % (t, v))

    def test_2_caracteres_de_la_maquina_de_escribir(self):
        m = self.logica["maquina"]
        self.assertEqual(m["antes"], 0, "hay caracteres antes del inicio: %s" % m["antes"])
        self.assertEqual(m["a_los_0_2"], 5, "a los 0,2 s con 25 c/s no hay 5 caracteres: %s" % m["a_los_0_2"])
        self.assertEqual(m["a_los_0_4"], 5, "con inicio 0,2 a los 0,4 s no hay 5 caracteres: %s" % m["a_los_0_4"])
        self.assertEqual(m["total"], m["total_caracteres"], "no llega al total: %s" % m["total"])
        self.assertEqual(m["muy_despues"], m["total_caracteres"], "se pasa del total despues")

        for t, n in m["muestras"]:
            self.assertGreaterEqual(n, 0, "caracteres negativos en t=%s: %s" % (t, n))
            self.assertLessEqual(n, m["total_caracteres"], "mas caracteres que el total en t=%s: %s" % (t, n))
        for (t1, n1), (t2, n2) in zip(m["muestras"], m["muestras"][1:]):
            self.assertGreaterEqual(n2, n1, "los caracteres bajaron de t=%s (%s) a t=%s (%s)" % (t1, n1, t2, n2))

    def test_3_cuadro_3_fondo_oscuro_sin_acento(self):
        im = still("graficos-3.png", CUADRO_FONDO)
        self.assertGreater(
            cuenta(im, rgb(FONDO_OSCURO), 6), 0.98 * im.width * im.height, "el fondo no cubre la pantalla"
        )
        self.assertEqual(cuenta(im, rgb(ACENTO_PRINCIPAL), 12), 0, "hay acento_principal antes del titulo")

    def test_4_el_titulo_crece_sin_correrse(self):
        im20 = still("graficos-20.png", CUADRO_TITULO_MITAD)
        im60 = still("graficos-60.png", CUADRO_TITULO_FIN)
        c20 = caja(im20.crop(BANDA_TITULO), rgb(ACENTO_PRINCIPAL), 12)
        c60 = caja(im60.crop(BANDA_TITULO), rgb(ACENTO_PRINCIPAL), 12)
        self.assertIsNotNone(c20, "no hay titulo en el cuadro 20")
        self.assertIsNotNone(c60, "no hay titulo en el cuadro 60")

        ancho20, ancho60 = c20[2] - c20[0], c60[2] - c60[0]
        self.assertGreater(ancho60, ancho20, "el titulo no crece: %s vs %s" % (ancho20, ancho60))
        self.assertLessEqual(
            abs(c20[0] - c60[0]), 4, "el titulo se corre al escribirse: %s vs %s" % (c20, c60)
        )

    def test_5_el_circulo_es_mas_ancho_en_el_pico_del_pop(self):
        im19 = still("graficos-19.png", CUADRO_POP_MITAD)
        im30 = still("graficos-30.png", CUADRO_POP_FIN)
        c19 = caja(im19.crop(BANDA_CIRCULO), rgb(ACENTO_SECUNDARIO), 12)
        c30 = caja(im30.crop(BANDA_CIRCULO), rgb(ACENTO_SECUNDARIO), 12)
        self.assertIsNotNone(c19, "no hay circulo en el cuadro 19")
        self.assertIsNotNone(c30, "no hay circulo en el cuadro 30")
        self.assertGreater(
            c19[2] - c19[0], c30[2] - c30[0], "el circulo no esta en su pico en el cuadro 19: %s vs %s" % (c19, c30)
        )

    def test_6_los_renglones_entran_escalonados(self):
        im45 = still("graficos-45.png", CUADRO_LISTA_UNA)
        self.assertGreater(visible(im45, RENGLONES[0], TEXTO_SOBRE_OSCURO), 0, "no se ve el renglon 1 en el cuadro 45")
        self.assertEqual(
            visible(im45, RENGLONES[2], TEXTO_SOBRE_OSCURO), 0, "el renglon 3 ya se ve en el cuadro 45"
        )

        im75 = still("graficos-75.png", CUADRO_LISTA_TRES)
        for i, renglon in enumerate(RENGLONES):
            self.assertGreater(
                visible(im75, renglon, TEXTO_SOBRE_OSCURO), 0, "no se ve el renglon %d en el cuadro 75" % (i + 1)
            )

    def test_7_el_brillo_pasa_sobre_la_tarjeta_del_renglon_2(self):
        im84 = still("graficos-84.png", CUADRO_BRILLO)
        im110 = still("graficos-110.png", CUADRO_SIN_BRILLO)
        self.assertGreater(
            brillo(im84, TARJETA), brillo(im110, TARJETA), "el brillo no aclara la tarjeta del renglon 2"
        )

        # Dentro del rectangulo del brillo pero fuera de la tarjeta, el fondo oscuro sigue igual.
        for xy in ((1000, 1080), (1000, 1100)):
            self.assertTrue(
                pixel_cerca(im84, xy, FONDO_OSCURO, 6),
                "el brillo pinto de gris el fondo oscuro en %s: %s" % (xy, im84.getpixel(xy)),
            )

        # Los bordes de la franja estan inclinados: la columna mas a la izquierda aclarada
        # cambia de x entre la fila de arriba y la de abajo de la tarjeta.
        x_arriba = primera_columna_clara(im84, TARJETA[1] + 2, TARJETA[0], TARJETA[2])
        x_abajo = primera_columna_clara(im84, TARJETA[1] + 32, TARJETA[0], TARJETA[2])
        self.assertIsNotNone(x_arriba, "el brillo no aclara la tarjeta en la fila de arriba")
        self.assertIsNotNone(x_abajo, "el brillo no aclara la tarjeta en la fila de abajo")
        self.assertGreater(
            abs(x_arriba - x_abajo), 6, "los bordes de la franja no estan inclinados: %s vs %s" % (x_arriba, x_abajo)
        )

        # Fuera del rectangulo no se ve: el renglon 3 (mas abajo) queda igual.
        abajo84 = luz(im84, (0, 1132, 1080, 1180))
        abajo110 = luz(im110, (0, 1132, 1080, 1180))
        self.assertLessEqual(
            abs(abajo84 - abajo110), 0.05 * max(abajo110, 1), "el brillo se sale del rectangulo: %s vs %s" % (abajo84, abajo110)
        )

    def test_8_el_titulo_del_cuadro_60_entra_en_la_zona_segura(self):
        im = still("graficos-60.png", CUADRO_TITULO_FIN)
        titulo = caja(im.crop(BANDA_TITULO), rgb(ACENTO_PRINCIPAL), 12)
        self.assertIsNotNone(titulo, "no hay titulo en el cuadro 60")
        izquierda, _, derecha, _ = titulo
        self.assertGreaterEqual(izquierda, ZONA_X[0], "el titulo se sale por la izquierda: %s" % (titulo,))
        self.assertLessEqual(derecha, ZONA_X[1] + 1, "el titulo se sale por la derecha: %s" % (titulo,))


if __name__ == "__main__":
    unittest.main(verbosity=2)
