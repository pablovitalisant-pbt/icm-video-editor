"""Tests de encuadres.py (S-100): cada toma del material, cuántas personas hay, dónde está
cada una y cuánto mueve la boca.

Las caras son cuadros armados acá (nunca material de Pablo): la detección se reemplaza
por una función propia. Medios sintéticos con FFmpeg (`testsrc2`), en una carpeta
temporal con tildes, ñ y espacios.

Lo que estos tests fijan de `encuadres.py` (lo que su sección de _sistema/herramientas
no dice con nombre):
- `tomas(unidades, cortes) -> [ {n, unidad, plano, desde, hasta} ]`, `cortes` es la lista
  de segundos de los cortes de plano.
- `detectar(raw, toma, fps) -> [ {t, caras: [ {x, y0, y1, x0, x1, alto, ojos_y, boca} ]} ]`.
- `seguir(cuadros, ancho_raw) -> personas`, cada una con `id` (`p1`, `p2`...).
- `votos(cuadros, personas) -> {"p1": N, ..., "ventanas": N}`.
- `main(argv=None) -> int`; llama a `detectar` como global del módulo (así se reemplaza).
- En la salida, `cuadros` es la cantidad de cuadros medidos de la toma (las posiciones
  están en `personas[].x`).
- `detectar` busca las caras con YuNet y los puntos con el Face Landmarker en modo imagen;
  los dos se piden a `_yunet(ancho, alto)` y `_landmarker()` (globales del módulo, así se
  reemplazan por dobles). Una cara sin puntos sale con `boca` null (S-103).
- El alto de la hoja es `filas × alto de celda` (6 celdas por fila), sin sobrante (S-103).
"""

import contextlib
import io
import json
import subprocess
import sys
import tempfile
import types
import unittest
from pathlib import Path

import numpy as np

RAIZ = Path(__file__).resolve().parents[1]      # _sistema/herramientas
ICM = RAIZ.parents[1]
sys.path.insert(0, str(RAIZ))

import encuadres  # noqa: E402

ANCHO = 1920


def ffmpeg(args):
    r = subprocess.run(["ffmpeg", "-y", "-v", "error"] + args, capture_output=True,
                       text=True, encoding="utf-8", errors="replace")
    if r.returncode != 0:
        raise RuntimeError("ffmpeg falló: " + r.stderr)


def cara(x, boca=0.2, alto=300, ojos_y=200):
    """Una cara medida: caja alrededor de (`x`, 100), centro `x`, alto `alto`."""
    return {"x": x, "x0": x - alto // 4, "x1": x + alto // 4, "y0": 100,
            "y1": 100 + alto, "alto": alto, "ojos_y": ojos_y, "boca": boca}


def cuadros(caras_por_cuadro, fps=10, t0=0.0):
    """Lista de cuadros medida a mano: `caras_por_cuadro` es una lista de listas de caras."""
    return [{"t": round(t0 + i / fps, 3), "caras": cs}
            for i, cs in enumerate(caras_por_cuadro)]


def personas_por_id(personas):
    return {p["id"]: p for p in personas}


class TestTomas(unittest.TestCase):

    def test_cortes_partido_y_bordes(self):
        unidades = [{"n": 1, "texto": "a", "desde": 0.0, "hasta": 3.0},
                    {"n": 2, "texto": "b", "desde": 3.5, "hasta": 6.0},
                    {"n": 3, "texto": "c", "desde": 7.0, "hasta": 9.0}]
        t = encuadres.tomas(unidades, [4.8, 8.95])
        self.assertEqual([(x["desde"], x["hasta"]) for x in t],
                         [(0.0, 3.0), (3.5, 4.8), (4.8, 6.0), (7.0, 9.0)])
        self.assertEqual([x["plano"] for x in t], [1, 2, 2, 3])  # 8,95 está a 0,05 del borde
        self.assertEqual([x["unidad"] for x in t], [1, 2, 2, 3])
        self.assertEqual([x["n"] for x in t], [1, 2, 3, 4])

    def test_unidad_corta_no_se_parte(self):
        unidades = [{"n": 4, "texto": "d", "desde": 10.0, "hasta": 10.2}]
        t = encuadres.tomas(unidades, [10.1])
        self.assertEqual(len(t), 1)
        self.assertEqual((t[0]["desde"], t[0]["hasta"]), (10.0, 10.2))

    def test_toma_de_menos_de_0_3_se_une(self):
        # Un corte a 0,2 s del arranque: la toma corta es la primera y se une a la siguiente.
        primera = [{"n": 1, "texto": "a", "desde": 0.0, "hasta": 2.0}]
        t = encuadres.tomas(primera, [0.2])
        self.assertEqual([(x["desde"], x["hasta"]) for x in t], [(0.0, 2.0)])
        # Y una corta al final se une a la anterior.
        segunda = [{"n": 2, "texto": "b", "desde": 3.0, "hasta": 5.0}]
        t = encuadres.tomas(segunda, [4.8])
        self.assertEqual([(x["desde"], x["hasta"]) for x in t], [(3.0, 5.0)])


class TestSeguir(unittest.TestCase):

    def test_dos_personas_quietas(self):
        cs = cuadros([[cara(450), cara(1280)]] * 30)
        p = personas_por_id(encuadres.seguir(cs, ANCHO))
        self.assertEqual(sorted(p), ["p1", "p2"])
        self.assertAlmostEqual(p["p1"]["x_p50"], 450.0, delta=1)
        self.assertAlmostEqual(p["p2"]["x_p50"], 1280.0, delta=1)
        self.assertEqual(p["p1"]["presencia"], 1.0)
        self.assertEqual(p["p2"]["presencia"], 1.0)
        self.assertEqual(len(p["p1"]["x"]), 30)

    def test_una_persona_que_se_mueve(self):
        cs = cuadros([[cara(800 + round(i * 200 / 29))] for i in range(30)])
        p = personas_por_id(encuadres.seguir(cs, ANCHO))
        self.assertEqual(sorted(p), ["p1"])
        self.assertLess(p["p1"]["x_p05"], 850)
        self.assertGreater(p["p1"]["x_p95"], 950)
        self.assertAlmostEqual(p["p1"]["x_p50"], 900.0, delta=15)

    def test_cara_que_aparece_poco_se_descarta(self):
        cs = cuadros([[cara(450)]] * 5 + [[] for _ in range(25)])
        self.assertEqual(encuadres.seguir(cs, ANCHO), [])


class TestBoca(unittest.TestCase):

    def _dos(self, boca1, boca2, segundos=8, fps=10):
        cs = [{"t": round(i / fps, 3), "caras": [cara(450, boca1(i)), cara(1280, boca2(i))]}
              for i in range(segundos * fps)]
        personas = personas_por_id(encuadres.seguir(cs, ANCHO))
        return personas, encuadres.votos(cs, encuadres.seguir(cs, ANCHO))

    def test_votos_los_da_quien_mueve_la_boca(self):
        # p1 alterna 0,1/0,5; p2 casi quieta: p1 gana las 8 ventanas de 1 s.
        personas, votos = self._dos(lambda i: 0.1 if i % 2 else 0.5,
                                    lambda i: 0.2 + 0.001 * (i % 3))
        self.assertGreater(personas["p1"]["boca_mov"], 0.3)
        self.assertLess(personas["p2"]["boca_mov"], 0.01)
        self.assertEqual(votos["ventanas"], 8)
        self.assertEqual(votos["p1"], 8)
        self.assertEqual(votos.get("p2", 0), 0)

    def test_votos_empatados_nadie_gana(self):
        _, votos = self._dos(lambda i: 0.1 if i % 2 else 0.5, lambda i: 0.1 if i % 2 else 0.5)
        self.assertEqual(votos["ventanas"], 8)
        self.assertFalse(any(v for k, v in votos.items() if k != "ventanas"))

    def test_boca_mov_nulo_con_pocos_cuadros(self):
        cs = cuadros([[cara(450, 0.1)], [cara(450, 0.5)], [cara(450, 0.1)]])
        p = personas_por_id(encuadres.seguir(cs, ANCHO))
        self.assertIsNone(p["p1"]["boca_mov"])


class TestLineaDeComandos(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.dir = Path(tempfile.mkdtemp(prefix="encuadres ~ ñ "))
        cls.raw = cls.dir / "material ñ.mp4"
        ffmpeg(["-f", "lavfi", "-i", "testsrc2=s=1920x1080:r=30", "-t", "3",
                "-c:v", "libx264", "-pix_fmt", "yuv420p", str(cls.raw)])
        cls.unidades = cls.dir / "unidades ñ.json"
        cls.unidades.write_text(json.dumps({"unidades": [
            {"n": 1, "texto": "a", "desde": 0.0, "hasta": 3.0}]}, ensure_ascii=False),
            encoding="utf-8")

    def correr(self, args, detectar):
        # main() tiene que llamar a `encuadres.detectar`, no a una copia local.
        original = encuadres.detectar
        encuadres.detectar = detectar
        out = io.StringIO()
        try:
            with contextlib.redirect_stdout(out):
                codigo = encuadres.main(args)
        finally:
            encuadres.detectar = original
        return codigo, out.getvalue()

    def test_humo(self):
        salida = self.dir / "salida ñ.json"
        visto = []

        def falso(raw, toma, fps):
            visto.append((Path(raw).name, toma["desde"], toma["hasta"], fps))
            return cuadros([[cara(450, 0.1)], [cara(450, 0.5)], [cara(450, 0.1)]],
                           fps=int(fps))

        codigo, texto = self.correr([str(self.raw), str(self.unidades), str(salida)], falso)
        self.assertEqual(codigo, 0)
        self.assertTrue(texto.startswith("OK "), texto)
        self.assertIn(str(salida), texto)
        datos = json.loads(salida.read_text(encoding="utf-8"))
        self.assertEqual((datos["ancho"], datos["alto"]), (1920, 1080))
        self.assertEqual(datos["fps"], 10)
        self.assertEqual(len(datos["tomas"]), 1)
        toma = datos["tomas"][0]
        for clave in ("n", "unidad", "plano", "desde", "hasta", "cuadros", "personas",
                      "votos"):
            self.assertIn(clave, toma)
        self.assertEqual((toma["desde"], toma["hasta"]), (0.0, 3.0))
        self.assertEqual(toma["cuadros"], 3)
        self.assertEqual(visto[0][1:], (0.0, 3.0, 10.0))  # una pasada por toma, con --fps
        self.assertEqual(personas_por_id(toma["personas"])["p1"]["x_p50"], 450)

    def test_rotacion_90_ancho_y_alto_como_se_ven(self):
        girada = self.dir / "girada ñ.mp4"
        ffmpeg(["-display_rotation", "90", "-i", str(self.raw), "-c", "copy", str(girada)])
        salida = self.dir / "salida-rot.json"
        codigo, _ = self.correr([str(girada), str(self.unidades), str(salida)],
                                lambda raw, toma, fps: [])
        self.assertEqual(codigo, 0)
        datos = json.loads(salida.read_text(encoding="utf-8"))
        self.assertEqual((datos["ancho"], datos["alto"]), (1080, 1920))

    def test_carpeta_con_espacio_tilde_y_ene(self):
        carpeta = self.dir / "carpeta con tilde ñ"
        carpeta.mkdir(exist_ok=True)
        salida = carpeta / "salida.json"
        codigo, texto = self.correr([str(self.raw), str(self.unidades), str(salida)],
                                    lambda raw, toma, fps: [])
        self.assertEqual(codigo, 0)
        self.assertIn("OK ", texto)
        self.assertTrue(salida.is_file())

    def test_errores_codigo_2(self):
        salida = self.dir / "no-deberia-existir.json"
        casos = [
            [str(self.dir / "no existe.mp4"), str(self.unidades), str(salida)],
            [str(self.raw), str(self.dir / "sin-unidades.json"), str(salida)],
        ]
        (self.dir / "sin-unidades.json").write_text('{"resumen": {}}', encoding="utf-8")
        eventos = self.dir / "eventos.json"
        eventos.write_text('{"video": "x"}', encoding="utf-8")
        casos.append([str(self.raw), str(self.unidades), str(salida), "--eventos", str(eventos)])
        for args in casos:
            with self.subTest(args=args):
                err = io.StringIO()
                with contextlib.redirect_stderr(err):
                    codigo, _ = self.correr(args, lambda raw, toma, fps: [])
                self.assertEqual(codigo, 2)
                self.assertEqual(len(err.getvalue().strip().splitlines()), 1)


class TestPropuesta(unittest.TestCase):
    """Lo que S-101 agrega a `encuadres.py`: la propuesta de encuadre de cada toma, el cambio
    a mano que sobrevive a otra medición y la hoja sin volver a medir."""

    @classmethod
    def setUpClass(cls):
        cls.dir = Path(tempfile.mkdtemp(prefix="encuadre propuesta ~ ñ "))
        cls.raw = cls.dir / "material ñ.mp4"
        ffmpeg(["-f", "lavfi", "-i", "testsrc2=s=1920x1080:r=30", "-t", "3",
                "-c:v", "libx264", "-pix_fmt", "yuv420p", str(cls.raw)])
        cls.unidades = cls.dir / "unidades.json"
        cls.unidades.write_text(json.dumps({"unidades": [
            {"n": 1, "texto": "a", "desde": 0.0, "hasta": 3.0}]}, ensure_ascii=False),
            encoding="utf-8")

    def correr(self, args, detectar):
        original = encuadres.detectar
        encuadres.detectar = detectar
        out = io.StringIO()
        try:
            with contextlib.redirect_stdout(out):
                codigo = encuadres.main(args)
        finally:
            encuadres.detectar = original
        return codigo, out.getvalue()

    def una_persona(self, raw, toma, fps):
        return cuadros([[cara(450, 0.1)], [cara(450, 0.5)], [cara(450, 0.1)]], fps=int(fps))

    def medir(self, nombre):
        salida = self.dir / nombre
        codigo, texto = self.correr([str(self.raw), str(self.unidades), str(salida)],
                                    self.una_persona)
        self.assertEqual(codigo, 0)
        return salida, texto

    def test_las_tomas_traen_la_propuesta(self):
        salida, texto = self.medir("salida-propuesta.json")
        toma = json.loads(salida.read_text(encoding="utf-8"))["tomas"][0]
        for clave in ("propuesta", "modo", "persona", "ojos_lienzo", "se_sale"):
            self.assertIn(clave, toma)
        self.assertEqual(set(list(toma)[-5:]),  # las claves nuevas van al final (JSON estable)
                         {"propuesta", "modo", "persona", "ojos_lienzo", "se_sale"})
        self.assertEqual(toma["modo"], toma["propuesta"]["modo"])
        self.assertEqual(toma["persona"], toma["propuesta"]["persona"])
        self.assertEqual((toma["modo"], toma["persona"]), ("una", "p1"))
        self.assertTrue(toma["propuesta"]["motivo"])
        self.assertIsInstance(toma["se_sale"], bool)
        self.assertIsNotNone(toma["ojos_lienzo"])
        self.assertTrue(any(l.startswith("encuadres:") for l in texto.splitlines()), texto)

    def test_el_cambio_a_mano_se_conserva(self):
        salida, _ = self.medir("salida-mano.json")
        datos = json.loads(salida.read_text(encoding="utf-8"))
        self.assertEqual(datos["tomas"][0]["modo"], "una")
        datos["tomas"][0]["modo"] = "apilado"          # lo cambió alguien a mano
        salida.write_text(json.dumps(datos, ensure_ascii=False), encoding="utf-8")
        self.medir("salida-mano.json")
        toma = json.loads(salida.read_text(encoding="utf-8"))["tomas"][0]
        self.assertEqual(toma["modo"], "apilado")
        self.assertEqual(toma["persona"], "p1")
        self.assertEqual(toma["propuesta"]["modo"], "una")   # la propuesta se recalcula igual
        self.assertIn("ojos_lienzo", toma)
        self.assertIn("se_sale", toma)

    def test_solo_hoja_no_mide_y_hace_la_hoja(self):
        salida, _ = self.medir("salida-hoja.json")
        hoja = self.dir / "hoja ñ.png"

        def no_medir(*a, **k):
            raise AssertionError("--solo-hoja no debe medir: llamó a detectar")

        codigo, _ = self.correr([str(self.raw), str(self.unidades), str(salida),
                                 "--solo-hoja", "--hoja", str(hoja)], no_medir)
        self.assertEqual(codigo, 0)
        self.assertTrue(hoja.is_file())
        toma = json.loads(salida.read_text(encoding="utf-8"))["tomas"][0]
        self.assertIn("ojos_lienzo", toma)
        self.assertIn("se_sale", toma)
        from PIL import Image
        with Image.open(hoja) as imagen:
            self.assertLessEqual(imagen.width, 6 * 480)   # filas de 6 celdas de 480 px
            self.assertGreater(imagen.height, 0)


class TestBocaNula(unittest.TestCase):
    """S-103: una cara sin puntos del Face Landmarker sale con `boca` null. Un cuadro con
    `boca` null no es un valor (no entra en las diferencias), pero tampoco tira el resto:
    `boca_mov` junta las diferencias de todos los pares de cuadros seguidos de la persona
    donde los dos tienen dato, de todos los tramos; con menos de 4 diferencias, null."""

    def _una(self, bocas, fps=10):
        cs = [{"t": round(i / fps, 3), "caras": [cara(450, b)]} for i, b in enumerate(bocas)]
        return cs, personas_por_id(encuadres.seguir(cs, ANCHO))

    def test_los_tramos_se_juntan(self):
        # Tres tramos de 3, 3 y 2 cuadros con dato: 2 + 2 + 1 = 5 diferencias, de todos los
        # tramos, así que hay `boca_mov` (con el tramo más largo solo habría 2).
        bocas = [0.1, 0.5, 0.1, None, 0.1, 0.5, 0.1, None, 0.1, 0.5]
        _, personas = self._una(bocas)
        self.assertIsNotNone(personas["p1"]["boca_mov"])
        self.assertGreater(personas["p1"]["boca_mov"], 0.3)

    def test_con_menos_de_4_diferencias_da_nulo(self):
        # Tres diferencias en total (2 de un tramo de 3 cuadros + 1 de un tramo de 2): no
        # alcanzan las 4.
        bocas = [0.1, 0.5, 0.1, None, 0.1, 0.5]
        _, personas = self._una(bocas)
        self.assertIsNone(personas["p1"]["boca_mov"])

    def test_cinco_cuadros_seguidos_con_dato_dan_valor(self):
        bocas = [0.1 if i % 2 else 0.5 for i in range(5)] + [None] * 5
        _, personas = self._una(bocas)
        self.assertAlmostEqual(personas["p1"]["boca_mov"], 0.4, delta=1e-6)

    def test_el_cuadro_sin_dato_no_entra_como_valor(self):
        # 9 cuadros con dato (8 diferencias de ±0,4: desviación 0,4) y 3 sin dato; uno de
        # los sin dato cae dentro de la única ventana de votos. Si el null entrara como un
        # valor (0, por ejemplo), la desviación no daría 0,4.
        bocas = [0.1 if i % 2 else 0.5 for i in range(9)] + [None] * 3
        cs, personas = self._una(bocas)
        self.assertAlmostEqual(personas["p1"]["boca_mov"], 0.4, delta=1e-6)
        votos = encuadres.votos(cs, encuadres.seguir(cs, ANCHO))   # tampoco revienta acá
        self.assertEqual(votos["ventanas"], 1)


class TestHoja(unittest.TestCase):
    """S-103: la hoja mide filas × alto de celda. Con 7 tomas son 2 filas de 6."""

    @classmethod
    def setUpClass(cls):
        cls.dir = Path(tempfile.mkdtemp(prefix="hoja alta ~ ñ "))
        cls.raw = cls.dir / "material ñ.mp4"
        ffmpeg(["-f", "lavfi", "-i", "testsrc2=s=1920x1080:r=30", "-t", "3",
                "-c:v", "libx264", "-pix_fmt", "yuv420p", str(cls.raw)])
        cls.unidades = cls.dir / "unidades.json"
        cls.unidades.write_text(json.dumps({"unidades": [
            {"n": i + 1, "texto": f"u{i + 1}", "desde": round(i * 0.42, 3),
             "hasta": round((i + 1) * 0.42, 3)} for i in range(7)]}, ensure_ascii=False),
            encoding="utf-8")

    def una_persona(self, raw, toma, fps):
        return cuadros([[cara(450, 0.1)], [cara(450, 0.5)], [cara(450, 0.1)]], fps=int(fps))

    def test_el_alto_es_el_de_las_filas_que_usa(self):
        salida, hoja = self.dir / "salida-hoja-alta.json", self.dir / "hoja alta ñ.png"
        original = encuadres.detectar
        encuadres.detectar = self.una_persona
        out = io.StringIO()
        try:
            with contextlib.redirect_stdout(out):
                codigo = encuadres.main([str(self.raw), str(self.unidades), str(salida),
                                         "--hoja", str(hoja)])
        finally:
            encuadres.detectar = original
        self.assertEqual(codigo, 0, out.getvalue())
        self.assertEqual(len(json.loads(salida.read_text(encoding="utf-8"))["tomas"]), 7)
        from PIL import Image
        with Image.open(hoja) as imagen:
            self.assertEqual(imagen.width, 6 * 480)
            # el cuadro a 480 de ancho del material (1920x1080) más el renglón, por 2 filas
            self.assertEqual(imagen.height,
                             2 * (round(1080 * 480 / 1920) + encuadres.ALTO_TEXTO))


class DetectorFalso:
    """YuNet: dos caras fijas del cuadro medido (960 de ancho), con sus dos ojos cada una."""

    CARAS = ((300, 200), (640, 200))       # x, y de la caja, de 200 x 200, en el cuadro medido

    def __init__(self):
        self.tam = self.visto = None

    def setInputSize(self, tam):
        self.tam = tuple(tam)

    def detect(self, cuadro):
        alto, ancho = cuadro.shape[:2]
        self.visto = (ancho, alto)
        filas = [[x, y, 200, 200, x + 60, y + 20, x + 140, y + 24, x + 100, y + 100,
                  x + 60, y + 170, x + 140, y + 170, 0.9] for x, y in self.CARAS]
        return 1, np.array(filas, dtype=np.float32)


class LandmarkerFalso:
    """Face Landmarker en modo imagen: da puntos en una cara sí y en la siguiente no."""

    def __init__(self):
        self.llamadas, self.tamanos = 0, []

    def detect(self, imagen):
        self.tamanos.append(tuple(imagen.numpy_view().shape[:2]))
        self.llamadas += 1
        if self.llamadas % 2 == 0:
            return types.SimpleNamespace(face_landmarks=[], face_blendshapes=[])
        puntos = [types.SimpleNamespace(x=0.0, y=0.0)] * 478
        puntos[33], puntos[263] = (types.SimpleNamespace(x=0.25, y=0.25),
                                   types.SimpleNamespace(x=0.75, y=0.25))
        mezclas = [types.SimpleNamespace(category_name="jawOpen", score=0.42)]
        return types.SimpleNamespace(face_landmarks=[puntos], face_blendshapes=[mezclas])


class TestDetectarConDobles(unittest.TestCase):
    """S-103: `detectar` busca las caras con YuNet sobre el cuadro medido (960 de ancho) y,
    por cara, los puntos del Face Landmarker en modo imagen sobre el recorte de la caja
    agrandada 60 % por lado. La cara sin puntos sale con `boca` null y con los ojos de YuNet,
    llevados a px del raw."""

    @classmethod
    def setUpClass(cls):
        cls.dir = Path(tempfile.mkdtemp(prefix="detectar caras ~ ñ "))
        cls.raw = cls.dir / "material ñ.mp4"
        ffmpeg(["-f", "lavfi", "-i", "testsrc2=s=1920x1080:r=30", "-t", "1",
                "-c:v", "libx264", "-pix_fmt", "yuv420p", str(cls.raw)])

    def medir(self):
        detector, landmarker = DetectorFalso(), LandmarkerFalso()
        originales = (encuadres._yunet, encuadres._landmarker)
        encuadres._yunet = lambda ancho, alto: detector
        encuadres._landmarker = lambda: landmarker
        try:
            medidos = encuadres.detectar(self.raw, {"desde": 0.0, "hasta": 1.0}, 10)
        finally:
            encuadres._yunet, encuadres._landmarker = originales
        return medidos, detector, landmarker

    def test_dos_caras_y_la_segunda_sin_puntos(self):
        medidos, detector, _ = self.medir()
        self.assertEqual(detector.visto, (960, 540))
        self.assertGreaterEqual(len(medidos), 8)
        for cuadro in medidos:
            self.assertEqual(len(cuadro["caras"]), 2, cuadro)
        uno, dos = medidos[0]["caras"]
        # la caja y el centro salen de YuNet, en px del raw (1920x1080)
        self.assertEqual((uno["x0"], uno["x1"], uno["y0"], uno["y1"]), (600, 1000, 400, 800))
        self.assertEqual((uno["x"], uno["alto"]), (800, 400))
        self.assertEqual(dos["x"], 1480)
        self.assertEqual(uno["boca"], 0.42)          # el jawOpen del recorte
        self.assertEqual(uno["ojos_y"], 380)         # los puntos 33 y 263, en px del raw
        self.assertIsNone(dos["boca"])               # sin puntos: sin boca
        self.assertEqual(dos["ojos_y"], 444)         # los dos ojos de YuNet, en px del raw

    def test_el_recorte_agranda_60_por_ciento_por_lado(self):
        _, _, landmarker = self.medir()
        # caja de 200 x 200 en el cuadro medido, agrandada 0,6 × 200 por lado: 440 x 440
        self.assertTrue(landmarker.tamanos)
        self.assertEqual(set(landmarker.tamanos), {(440, 440)})


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    unittest.main()
