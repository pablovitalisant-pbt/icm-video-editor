"""Tests de qa_graficos.py (S-050): control con números de la capa de gráficos (B10b).

La medición es pura (cuadros RGBA de numpy) y no necesita medios: `medir_grafico` recibe
un lector `t -> cuadro`. El humo arma una capa sintética con transparencia con FFmpeg.
El filtro del contrato (`color=black@0.0` + `drawbox`) NO deja alfa (sale yuv420p, alfa 0
en todo el cuadro): se reemplaza `drawbox` por `geq` sobre `format=rgba`, y lo mismo da
transparencia real. Carpeta temporal con tildes, ñ y espacios.
"""

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np

RAIZ = Path(__file__).resolve().parents[1]          # _sistema/herramientas
ICM = RAIZ.parents[1]                                # raíz del ICM
QA = RAIZ / "qa_graficos.py"
sys.path.insert(0, str(RAIZ))

import qa_graficos  # noqa: E402

ESCALA = 0.5
ANCHO, ALTO = 1080, 1920
W, H = int(ANCHO * ESCALA), int(ALTO * ESCALA)        # 540 × 960
ZONA = {"x0": 65, "x1": 1015, "y0": 270, "y1": 1250}  # 950 × 980
LIENZO = {"ancho": ANCHO, "alto": ALTO, "fps": 30}
LIBRE = [{"nombre": "abajo", "x0": 65, "y0": 1070, "x1": 1015, "y1": 1250}]  # 950 × 180


def lienzo(alpha=0, color=(0, 0, 0)):
    im = np.zeros((H, W, 4), dtype=np.uint8)
    im[..., :3] = color
    im[..., 3] = alpha
    return im


def bloque(im, rect, color, alpha=255):
    """Pinta un rectángulo en px del LIENZO (1080 × 1920) sobre el cuadro chico."""
    x0, y0, x1, y1 = (int(round(v * ESCALA)) for v in rect)
    im[y0:y1, x0:x1, :3] = color
    im[y0:y1, x0:x1, 3] = alpha


def grafico(id="g01", zona="banda", desde=0.0, hasta=4.0, golpes=None, rasgos=None,
            libre=None, panel=None, panel_fondo=None):
    return {"id": id, "zona": zona, "desde_s": desde, "hasta_s": hasta,
            "golpes": golpes if golpes is not None else [{"t": 0.0}],
            "rasgos": rasgos, "libre": libre, "panel": panel, "panel_fondo": panel_fondo}


def medir(im, g, cada=0.5):
    return qa_graficos.medir_grafico(lambda t: im, g, ZONA, LIENZO, cada, ESCALA)


def control(resultado, nombre):
    for c in resultado["controles"]:
        if c["nombre"] == nombre:
            return c
    raise AssertionError(f"no hay control {nombre!r}: {[c['nombre'] for c in resultado['controles']]}")


class TestCara(unittest.TestCase):
    """1. Un bloque sobre los rasgos falla; el mismo bloque debajo pasa."""

    RASGOS = {"x0": 200, "y0": 400, "x1": 800, "y1": 900}

    def test_bloque_sobre_los_rasgos_falla(self):
        im = lienzo()
        bloque(im, (100, 600, 900, 700), (255, 0, 0))     # 600 × 100 de 600 × 500 = 20 %
        c = control(medir(im, grafico(rasgos=self.RASGOS, libre=LIBRE)), "cara")
        self.assertFalse(c["ok"])
        self.assertAlmostEqual(c["medido"]["max"], 0.20, delta=0.02)
        self.assertIsInstance(c["medido"]["t"], float)    # el segundo donde peor tapa

    def test_bloque_debajo_de_los_rasgos_pasa(self):
        im = lienzo()
        bloque(im, (100, 1000, 900, 1100), (255, 0, 0))   # los rasgos terminan en y 900
        c = control(medir(im, grafico(rasgos=self.RASGOS, libre=LIBRE)), "cara")
        self.assertTrue(c["ok"])
        self.assertEqual(c["medido"]["max"], 0.0)


class TestSinCara(unittest.TestCase):
    """Con `rasgos` null (o zona pantalla) el control no existe."""

    def test_no_se_mide(self):
        r = medir(lienzo(alpha=255), grafico(zona="pantalla", rasgos=None, libre=LIBRE))
        nombres = [c["nombre"] for c in r["controles"]]
        self.assertNotIn("cara", nombres)
        r2 = medir(lienzo(), grafico(rasgos=None, libre=LIBRE))
        self.assertNotIn("cara", [c["nombre"] for c in r2["controles"]])


class TestFondo(unittest.TestCase):
    """2. Lienzo opaco entero pasa; lienzo transparente con dos figuras falla."""

    def test_opaco_pasa(self):
        im = lienzo(alpha=255, color=(20, 20, 20))
        bloque(im, (300, 600, 800, 1000), (200, 40, 40))
        c = control(medir(im, grafico(zona="pantalla", libre=LIBRE)), "fondo")
        self.assertTrue(c["ok"])
        self.assertAlmostEqual(c["medido"], 1.0, delta=0.01)

    def test_transparente_con_figuras_falla(self):
        im = lienzo(alpha=0)
        bloque(im, (100, 200, 300, 400), (255, 0, 0))
        bloque(im, (700, 1200, 900, 1400), (0, 255, 0))
        c = control(medir(im, grafico(zona="pantalla", libre=LIBRE)), "fondo")
        self.assertFalse(c["ok"])
        self.assertLess(c["medido"], 0.10)


class TestTamanoPantalla(unittest.TestCase):
    """3. El contenido tiene que aprovechar la zona segura; el fondo no cuenta.

    S-065: en `pantalla` el mínimo de alto pasó de 50 % a 75 % (el de ancho sigue en 70 %).
    """

    def test_30_por_ciento_del_ancho_falla(self):
        im = lienzo(alpha=255, color=(30, 30, 30))
        bloque(im, (400, 600, 400 + 285, 1000), (240, 240, 240))    # 285/950 = 30 %
        c = control(medir(im, grafico(zona="pantalla", libre=LIBRE)), "tamano")
        self.assertFalse(c["ok"])
        self.assertLess(c["medido"]["ancho"], 0.5)

    def test_80_por_60_falla_por_el_alto(self):
        """S-065, S-094: ya no pasa; el aviso dice qué agrandar y que un bloque vacío más
        grande no lo arregla."""
        im = lienzo(alpha=255, color=(30, 30, 30))
        bloque(im, (160, 300, 160 + 760, 300 + 588), (240, 240, 240))   # 760/950, 588/980
        c = control(medir(im, grafico(zona="pantalla", libre=LIBRE)), "tamano")
        self.assertFalse(c["ok"])
        self.assertAlmostEqual(c["medido"]["alto"], 0.60, delta=0.01)
        self.assertEqual(c["detalle"],
                         "el contenido ocupa 60 % del alto de la zona segura (mínimo 75 %): "
                         "agrandar los dibujos y las letras y repartirlos en todo el alto de "
                         "la zona segura; un bloque vacío más grande no lo arregla")

    def test_80_por_76_pasa(self):
        im = lienzo(alpha=255, color=(30, 30, 30))
        bloque(im, (160, 300, 160 + 760, 300 + 745), (240, 240, 240))   # 760/950, 745/980
        c = control(medir(im, grafico(zona="pantalla", libre=LIBRE)), "tamano")
        self.assertTrue(c["ok"])
        self.assertEqual(c["esperado"], {"ancho": 0.7, "alto": 0.75})


class TestTamanoBanda(unittest.TestCase):
    """4. Cada rectángulo libre con algo dibujado adentro tiene que estar aprovechado."""

    def test_60_por_60_pasa(self):
        im = lienzo()
        bloque(im, (200, 1080, 200 + 570, 1080 + 108), (255, 0, 0))     # 570/950, 108/180
        self.assertTrue(control(medir(im, grafico(libre=LIBRE)), "tamano")["ok"])

    def test_20_por_60_falla(self):
        im = lienzo()
        bloque(im, (200, 1080, 200 + 190, 1080 + 108), (255, 0, 0))     # 190/950 = 20 %
        self.assertFalse(control(medir(im, grafico(libre=LIBRE)), "tamano")["ok"])

    def test_nada_en_ningun_libre_falla(self):
        c = control(medir(lienzo(), grafico(libre=LIBRE)), "tamano")
        self.assertFalse(c["ok"])
        self.assertIn("zona libre", c["detalle"])


class TestZonaSegura(unittest.TestCase):
    """5. 40 px afuera falla; 8 px (dentro de la tolerancia de 12) pasa."""

    def test_40_px_afuera_falla(self):
        im = lienzo()
        bloque(im, (25, 1080, 600, 1188), (255, 0, 0))      # zona segura empieza en x 65
        c = control(medir(im, grafico(libre=LIBRE)), "zona_segura")
        self.assertFalse(c["ok"])
        self.assertAlmostEqual(c["medido"], 40, delta=1)

    def test_8_px_afuera_pasa(self):
        im = lienzo()
        bloque(im, (57, 1080, 600, 1188), (255, 0, 0))
        self.assertTrue(control(medir(im, grafico(libre=LIBRE)), "zona_segura")["ok"])


class TestPanel(unittest.TestCase):
    """6. Con panel mandan el panel: su fondo y su tamaño."""

    PANEL = {"x0": 100, "y0": 1000, "x1": 980, "y1": 1240}   # 880 × 240

    def test_panel_lleno_y_contenido_grande_pasa(self):
        im = lienzo()
        bloque(im, (100, 1000, 980, 1240), (30, 30, 30))                    # fondo del panel
        bloque(im, (140, 1040, 140 + 704, 1040 + 144), (240, 240, 240))     # 80 % × 60 %
        r = medir(im, grafico(panel=self.PANEL))
        self.assertTrue(control(r, "fondo_panel")["ok"])
        self.assertTrue(control(r, "tamano")["ok"])
        self.assertNotIn("zona_segura", [c["nombre"] for c in r["controles"]])

    def test_panel_a_medias_y_contenido_chico_falla(self):
        im = lienzo()
        bloque(im, (100, 1000, 540, 1240), (30, 30, 30))                    # mitad del panel
        bloque(im, (120, 1040, 120 + 352, 1040 + 144), (240, 240, 240))     # 40 % del ancho
        r = medir(im, grafico(panel=self.PANEL))
        self.assertFalse(control(r, "fondo_panel")["ok"])
        self.assertFalse(control(r, "tamano")["ok"])


class TestFondoPanelEnTodaLaVentana(unittest.TestCase):
    """8. El fondo del panel se mide en toda la ventana (S-054), no en un solo cuadro.

    La ventana va de 10,0 a 14,0 s con `--cada 0.5`: los cuadros son 10,05, 10,5, 11,0,
    11,5, 12,0, 12,5, 13,0, 13,5 y 13,9 (el primero y el último son los de los bordes).
    """

    PANEL = {"x0": 100, "y0": 1000, "x1": 980, "y1": 1240}   # 880 × 240

    def leer(self, descubiertos):
        """El panel cubierto con su contenido, salvo en los segundos de `descubiertos`."""
        def _leer(t):
            im = lienzo()
            bloque(im, (100, 1000, 980, 1240), (30, 30, 30))                  # fondo del panel
            bloque(im, (140, 1040, 844, 1184), (240, 240, 240))               # contenido
            if round(t, 3) in descubiertos:
                bloque(im, (100, 1000, 980, 1240), (0, 0, 0), alpha=0)        # panel descubierto
            return im
        return _leer

    def medir(self, descubiertos, cada=0.5):
        g = grafico(id="g08", desde=10.0, hasta=14.0, panel=self.PANEL)
        return qa_graficos.medir_grafico(self.leer(descubiertos), g, ZONA, LIENZO, cada, ESCALA)

    def test_tiempos_de_la_ventana_sin_repetir(self):
        g = grafico(id="g08", desde=13.4, hasta=17.6)
        self.assertEqual(qa_graficos.tiempos_panel(g, 0.5),
                         [13.45, 13.9, 14.4, 14.9, 15.4, 15.9, 16.4, 16.9, 17.4, 17.5])

    def test_cubierto_en_todos_los_cuadros_pasa(self):
        c = control(self.medir(set()), "fondo_panel")
        self.assertTrue(c["ok"])
        self.assertEqual(c["medido"], {"min": 1.0, "t": 10.05})

    def test_descubierto_solo_en_el_primer_cuadro_falla(self):
        c = control(self.medir({10.05}), "fondo_panel")
        self.assertFalse(c["ok"])
        self.assertEqual(c["medido"], {"min": 0.0, "t": 10.05})
        self.assertIn("a los 10.1 s el panel tiene 0 % cubierto", c["detalle"])

    def test_descubierto_solo_en_el_ultimo_cuadro_falla(self):
        c = control(self.medir({13.9}), "fondo_panel")
        self.assertFalse(c["ok"])
        self.assertEqual(c["medido"], {"min": 0.0, "t": 13.9})
        self.assertIn("a los 13.9 s el panel tiene 0 % cubierto", c["detalle"])


class TestFondoPanelDelLienzo(unittest.TestCase):
    """9. Con `panel_fondo` (S-059) el fondo del panel se mide de y 0 a `panel.y1`, a todo el
    ancho del lienzo; sin la clave (paquetes viejos) se mide `panel` como antes."""

    PANEL = {"x0": 100, "y0": 1000, "x1": 980, "y1": 1240}      # 880 × 240
    FONDO = {"x0": 0, "y0": 0, "x1": 1080, "y1": 1240}          # 1080 × 1240

    def im_fondo_solo_del_panel(self):
        im = lienzo()
        bloque(im, (100, 1000, 980, 1240), (30, 30, 30))                  # solo el panel
        bloque(im, (140, 1040, 844, 1184), (240, 240, 240))               # contenido
        return im

    def test_fondo_solo_del_panel_falla_con_el_rectangulo_medido(self):
        c = control(medir(self.im_fondo_solo_del_panel(),
                          grafico(panel=self.PANEL, panel_fondo=self.FONDO)), "fondo_panel")
        self.assertFalse(c["ok"])
        self.assertIn("el fondo cubre", c["detalle"])
        self.assertIn("de x 0-1080, y 0-1240", c["detalle"])
        self.assertIn("el fondo del panel va desde el borde de arriba del lienzo, a todo el "
                      "ancho, entero del primer cuadro al último", c["detalle"])

    def test_fondo_hasta_arriba_pasa(self):
        im = lienzo()
        bloque(im, (0, 0, 1080, 1240), (30, 30, 30))                      # el fondo entero
        bloque(im, (140, 1040, 844, 1184), (240, 240, 240))
        r = medir(im, grafico(panel=self.PANEL, panel_fondo=self.FONDO))
        self.assertTrue(control(r, "fondo_panel")["ok"])
        self.assertEqual(control(r, "fondo_panel")["medido"]["min"], 1.0)

    def test_paquete_sin_panel_fondo_mide_panel_como_antes(self):
        im = lienzo()
        bloque(im, (100, 1000, 980, 1240), (30, 30, 30))
        bloque(im, (140, 1040, 844, 1184), (240, 240, 240))
        c = control(medir(im, grafico(panel=self.PANEL)), "fondo_panel")
        self.assertTrue(c["ok"])
        self.assertIn("el panel tiene", c["detalle"])

    def test_tamano_sigue_midiendose_contra_panel(self):
        """El fondo llega hasta arriba, pero el contenido se mide contra `panel`."""
        im = lienzo()
        bloque(im, (0, 0, 1080, 1240), (30, 30, 30))
        bloque(im, (120, 1040, 120 + 352, 1040 + 144), (240, 240, 240))   # 40 % del ancho
        c = control(medir(im, grafico(panel=self.PANEL, panel_fondo=self.FONDO)), "tamano")
        self.assertFalse(c["ok"])
        self.assertLess(c["medido"]["ancho"], 0.5)


class TestFondoNoLiso(unittest.TestCase):
    """10. S-067: el contenido se mide igual sobre un fondo liso, degradado o con resplandor.

    El fondo es parte del look (un estilo copiado de un video de producto): la medición no puede
    depender de que el fondo sea de un solo color. El contenido con fondo son los píxeles donde la
    imagen cambia de golpe (borde), no los que se apartan de un color de fondo.
    """

    BLOQUES = ((200, 400, 700, 900), (300, 1200, 900, 1500))
    CAJA = {"x0": 200, "y0": 400, "x1": 900, "y1": 1500}
    LIENZO_RECT = {"x0": 0, "y0": 0, "x1": ANCHO, "y1": ALTO}

    def gris(self):
        im = np.zeros((H, W, 4), dtype=np.uint8)
        im[..., :3] = (30, 30, 30)
        im[..., 3] = 255
        return im

    def degradado(self):
        """Opaco, de (11,16,32) arriba a (27,42,107) abajo: menos de 1 nivel por píxel."""
        im = np.zeros((H, W, 4), dtype=np.uint8)
        f = np.linspace(0.0, 1.0, H)[:, None]
        for c, (a, b) in enumerate(zip((11, 16, 32), (27, 42, 107))):
            im[..., c] = np.round(a + (b - a) * f).astype(np.uint8)
        im[..., 3] = 255
        return im

    def resplandor(self, im, niveles=40, radio=300):
        """Suma una gaussiana suave (radio `radio` px del lienzo, hasta `niveles`) al fondo."""
        ys, xs = np.mgrid[0:H, 0:W]
        s = radio * ESCALA / 3.0
        g = niveles * np.exp(-((ys - H / 2.0) ** 2 + (xs - W / 2.0) ** 2) / (2.0 * s * s))
        im[..., :3] = np.clip(im[..., :3].astype(np.float32) + g[..., None], 0, 255).astype(np.uint8)
        return im

    def caja(self, im, g):
        cont = qa_graficos.mascara_contenido(im, g, LIENZO, ESCALA)
        return qa_graficos.caja_en(cont, self.LIENZO_RECT, ESCALA)

    def assertCaja(self, caja, esperada, delta=2):
        self.assertIsNotNone(caja, f"no hay contenido: se esperaba {esperada}")
        for k, v in esperada.items():
            self.assertAlmostEqual(caja[k], v, delta=delta, msg=f"{k}: {caja} vs {esperada}")

    def test_degradado_con_dos_bloques_mide_los_bloques(self):
        """1. El fondo degradado no es contenido: la caja es la de los bloques, no el lienzo."""
        im = self.degradado()
        for r in self.BLOQUES:
            bloque(im, r, (240, 240, 240))
        self.assertCaja(self.caja(im, grafico(zona="pantalla")), self.CAJA)

    def test_resplandor_sin_contenido_no_tiene_contenido(self):
        """2. Un resplandor suave no inventa contenido."""
        self.assertIsNone(self.caja(self.resplandor(self.degradado()), grafico(zona="pantalla")))

    def test_fondo_liso_da_la_misma_caja_que_antes(self):
        """3. Regresión: con fondo liso la caja es la misma que daba el método por color (S-050)."""
        im = self.gris()
        for r in self.BLOQUES:
            bloque(im, r, (240, 240, 240))
        self.assertCaja(self.caja(im, grafico(zona="pantalla")), self.CAJA)

    def test_limite_del_fondo_del_panel_no_es_contenido(self):
        """4. Guarda: el salto de opaco a transparente dentro del panel no es borde."""
        panel = {"x0": 100, "y0": 1000, "x1": 980, "y1": 1240}
        fondo = {"x0": 0, "y0": 0, "x1": 1080, "y1": 1150}      # el fondo termina dentro del panel
        im = np.zeros((H, W, 4), dtype=np.uint8)
        corte = int(round(1150 * ESCALA))
        im[:corte, :, :3] = (60, 60, 60)
        im[:corte, :, 3] = 255
        bloque(im, (140, 1020, 844, 1140), (240, 240, 240))
        self.assertCaja(self.caja(im, grafico(panel=panel, panel_fondo=fondo)),
                        {"x0": 140, "y0": 1020, "x1": 844, "y1": 1140})

    def test_pixel_suelto_de_ruido_no_agranda_la_caja(self):
        """5. Un píxel suelto lejos del contenido no agranda la caja."""
        im = self.gris()
        bloque(im, self.BLOQUES[0], (240, 240, 240))
        y, x = int(round(1800 * ESCALA)), int(round(1000 * ESCALA))
        im[y, x, :3] = (255, 255, 255)
        im[y, x, 3] = 255
        self.assertCaja(self.caja(im, grafico(zona="pantalla")),
                        {"x0": 200, "y0": 400, "x1": 700, "y1": 900})

    def test_tarjeta_de_bajo_contraste_con_texto_si_tiene_caja(self):
        """Riesgo de falso negativo: la tarjeta gris oscuro no es borde, el texto blanco sí."""
        im = np.zeros((H, W, 4), dtype=np.uint8)
        im[..., :3] = (18, 18, 18)
        im[..., 3] = 255
        bloque(im, (200, 400, 900, 1000), (36, 36, 36))          # 18 de salto: no es borde
        bloque(im, (300, 560, 800, 640), (240, 240, 240))        # el texto
        self.assertCaja(self.caja(im, grafico(zona="pantalla")),
                        {"x0": 300, "y0": 560, "x1": 800, "y1": 640})


class TestHumo(unittest.TestCase):
    """7. Capa sintética con transparencia + `paquetes.json` chico, y un no-video."""

    @classmethod
    def setUpClass(cls):
        cls.dir = Path(tempfile.mkdtemp(prefix="qa-graficos ~ ñ "))
        cls.capa = cls.dir / "capa ñ.webm"
        # Caja de 460 × 200 a media escala = 920 × 400 px del lienzo, en y 1200-1598.
        filtro = ("color=c=red:s=540x960:r=30:d=3,format=rgba,"
                  "geq=r='r(X,Y)':g='g(X,Y)':b='b(X,Y)':"
                  "a='if(between(X,40,499)*between(Y,600,799),255,0)',format=yuva420p")
        subprocess.run(
            ["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", filtro,
             "-c:v", "libvpx-vp9", "-pix_fmt", "yuva420p", "-auto-alt-ref", "0", str(cls.capa)],
            check=True, timeout=300,
        )
        cls.paquetes = cls.dir / "paquetes.json"
        cls.paquetes.write_text(json.dumps({
            "lienzo": LIENZO,
            "zona_segura": {"x0": 65, "x1": 1015, "y0": 270, "y1": 1700},
            "graficos": [{
                "id": "g01", "zona": "banda", "desde_s": 0.0, "hasta_s": 3.0,
                "golpes": [{"t": 0.5}], "rasgos": None,
                "libre": [{"nombre": "abajo", "x0": 80, "y0": 1200, "x1": 998, "y1": 1598}],
                "panel": None,
            }],
        }, ensure_ascii=False), encoding="utf-8")

    def test_humo_de_punta_a_punta(self):
        salida = self.dir / "qa-graficos.json"
        r = subprocess.run(
            [sys.executable, str(QA), str(self.capa), str(self.paquetes), str(salida),
             "--cada", "1"],
            capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=600,
        )
        self.assertIn(r.returncode, (0, 1), r.stdout + r.stderr)
        j = json.loads(salida.read_text(encoding="utf-8"))
        self.assertEqual(j["capa"], str(self.capa))
        self.assertEqual(len(j["graficos"]), 1)
        self.assertEqual(j["graficos"][0]["id"], "g01")
        self.assertEqual(j["ok"], r.returncode == 0)
        self.assertEqual(j["ok"], all(c["ok"] for c in j["graficos"][0]["controles"]))
        self.assertTrue(j["ok"], r.stdout + r.stderr)
        self.assertIn("OK 1 gráficos", r.stdout)

    def test_archivo_que_no_es_video(self):
        falso = self.dir / "no-es-video.webm"
        shutil.copyfile(self.paquetes, falso)
        r = subprocess.run(
            [sys.executable, str(QA), str(falso), str(self.paquetes),
             str(self.dir / "x.json"), "--cada", "1"],
            capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=300,
        )
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn("ERROR", r.stderr)


class TestAvisosDeTamano(unittest.TestCase):
    """11. S-094: cuando el contenido no llena su lugar, el aviso dice qué agrandar (los
    dibujos y las letras, no el bloque que los contiene), con los mismos números."""

    PANEL = {"x0": 100, "y0": 1000, "x1": 980, "y1": 1240}   # 880 × 240
    FINAL = "agrandar los dibujos y las letras, no el bloque que los contiene"
    ALTO = ("agrandar los dibujos y las letras y repartirlos en todo el alto de la zona "
            "segura; un bloque vacío más grande no lo arregla")

    def test_panel_sin_llenar(self):
        im = lienzo()
        bloque(im, (100, 1000, 980, 1240), (30, 30, 30))                    # fondo entero
        bloque(im, (120, 1040, 120 + 352, 1040 + 144), (240, 240, 240))     # 40 % del ancho
        c = control(medir(im, grafico(panel=self.PANEL)), "tamano")
        self.assertFalse(c["ok"])
        self.assertAlmostEqual(c["medido"]["ancho"], 0.40, delta=0.01)
        self.assertTrue(c["detalle"].endswith(self.FINAL), c["detalle"])

    def test_zona_libre_sin_llenar(self):
        im = lienzo()
        bloque(im, (200, 1080, 200 + 190, 1080 + 108), (255, 0, 0))         # 190/950 = 20 %
        c = control(medir(im, grafico(libre=LIBRE)), "tamano")
        self.assertFalse(c["ok"])
        self.assertAlmostEqual(c["medido"][0]["ancho"], 0.20, delta=0.01)
        self.assertTrue(c["detalle"].endswith(self.FINAL), c["detalle"])

    def test_pantalla_bajo_de_alto(self):
        im = lienzo(alpha=255, color=(30, 30, 30))
        bloque(im, (160, 300, 160 + 760, 300 + 588), (240, 240, 240))       # 760/950, 588/980
        c = control(medir(im, grafico(zona="pantalla", libre=LIBRE)), "tamano")
        self.assertFalse(c["ok"])
        self.assertAlmostEqual(c["medido"]["alto"], 0.60, delta=0.01)
        self.assertTrue(c["detalle"].endswith(self.ALTO), c["detalle"])


if __name__ == "__main__":
    unittest.main()
