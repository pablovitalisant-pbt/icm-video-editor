"""Tests de franjas.py (S-093): un bloque no queda medio vacío.

La medida es pura (`medir_grafico(datos, lienzo)`): se prueba con cajas armadas a mano y
un doble de `recolectar`, sin navegador. Los últimos tests abren el navegador de verdad con
un proyecto mínimo en una carpeta temporal (con espacio, tilde y ñ) y se saltan si `node` o
el navegador del motor no están. Nunca material real de Pablo.
"""

import contextlib
import hashlib
import io
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]              # _sistema/herramientas
ICM = RAIZ.parents[1]                                    # raíz del ICM
FRANJAS = RAIZ / "franjas.py"
MOTOR = ICM / "_sistema/hyperframes/node_modules/hyperframes/bin/hyperframes.mjs"
GSAP = ICM / "_sistema/hyperframes/node_modules/gsap/dist/gsap.min.js"

sys.path.insert(0, str(RAIZ))
try:
    import franjas
except Exception:                                        # en la fase de rojo todavía no está
    franjas = None

LIENZO = (1080, 1920)
AREA = LIENZO[0] * LIENZO[1]


# --- piezas de la medida -------------------------------------------------------------------

def caja(x0, y0, x1, y1, tipo="dibujo"):
    return {"tipo": tipo, "x0": x0, "y0": y0, "x1": x1, "y1": y1}


def marco(nombre, x0, y0, x1, y1):
    return {"nombre": nombre, "x0": x0, "y0": y0, "x1": x1, "y1": y1}


def medida(id, bloques, contenido, t=1.0, error=None):
    return {"id": id, "t": t, "error": error, "bloques": bloques, "contenido": contenido}


def medir(datos, lienzo=LIENZO):
    return franjas.medir_grafico(datos, lienzo)


def por_nombre(lista, nombre):
    for b in lista:
        if b["nombre"] == nombre:
            return b
    raise AssertionError(f"no está {nombre}; hay {[b['nombre'] for b in lista]}")


def grafico(id, desde_s, hasta_s, golpes=()):
    return {"id": id, "desde_s": desde_s, "hasta_s": hasta_s,
            "golpes": [{"t": t} for t in golpes]}


def proyecto(carpeta, graficos, lienzo=LIENZO):
    """Un proyecto de gráficos en miniatura: la carpeta con `compositions/` y `paquetes.json`."""
    p = Path(carpeta)
    (p / "compositions").mkdir(parents=True, exist_ok=True)
    (p / "paquetes.json").write_text(
        json.dumps({"lienzo": {"ancho": lienzo[0], "alto": lienzo[1]}, "graficos": graficos},
                   ensure_ascii=False, indent=2), encoding="utf-8")
    return p


def doble(datos_por_id, registro=None):
    """El doble de `recolectar`: devuelve las cajas pedidas, en el orden pedido."""
    def f(proyecto, lienzo, pedidos):
        if registro is not None:
            registro.append((str(proyecto), lienzo, list(pedidos)))
        return [dict(datos_por_id[i], t=t) for i, t in pedidos]
    return f


def correr_revisar(proy, datos_por_id, salida=None, registro=None, recolectar=None):
    """Corre `revisar` con el doble y devuelve (código, lo impreso)."""
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        codigo = franjas.revisar(proy, salida=salida,
                                 recolectar=recolectar or doble(datos_por_id, registro))
    return codigo, buf.getvalue()


def leer_salida(ruta):
    return json.loads(Path(ruta).read_text(encoding="utf-8"))


def afirmar_pedidos(caso, pedidos, esperados):
    """Los pares `(id, t)`, comparando el segundo con la precisión del motor (3 decimales):
    `t_lleno_de` devuelve 2.0999999999999996 donde la cuenta da 2,1."""
    caso.assertEqual([i for i, _ in pedidos], [i for i, _ in esperados])
    for (_, t), (_, e) in zip(pedidos, esperados):
        caso.assertAlmostEqual(t, e, places=3)


def bloque_lleno(nombre, x0, y0, x1, y1):
    """Un bloque con su contenido adentro, con el aire parejo: nunca falla."""
    return marco(nombre, x0, y0, x1, y1), caja(x0 + 20, y0 + 20, x1 - 20, y1 - 20, "imagen")


# --- la medida (tests 1 a 8) ---------------------------------------------------------------

class TestMedida(unittest.TestCase):

    def test_01_humo(self):
        """El caso real: la tarjeta del cierre, con el enlace adentro."""
        with tempfile.TemporaryDirectory() as tmp:
            proy = proyecto(tmp, [grafico("g01", 10, 16, (0, 1.5)),
                                  grafico("g02", 20, 23)])
            m1, c1 = bloque_lleno("#g01-tarjeta", 80, 300, 1000, 1200)
            d = {
                "g01": medida("g01", [m1], [c1]),
                "g02": medida("g02",
                              [marco("#g10-tarjeta", 80, 309, 1000, 1209),
                               marco("#g10-enlace", 80, 734, 1000, 948)],
                              [caja(370, 572, 710, 674, "imagen"),
                               caja(125, 807, 955, 875, "texto")]),
            }
            sal = Path(tmp) / "salida.json"
            reg = []
            codigo, texto = correr_revisar(proy, d, salida=sal, registro=reg)

            self.assertEqual(reg[0][1], LIENZO)
            afirmar_pedidos(self, reg[0][2], [("g01", 2.1), ("g02", 0.6)])

            self.assertEqual(codigo, 1)
            self.assertIn("g01: OK", texto)
            self.assertIn(
                "g02: FALLA #g10-tarjeta (920×900 px) está medio vacío: 584 de sus 900 px "
                "de alto no tienen nada adentro, 25,9 % del lienzo (máximo 15 %).", texto)
            self.assertNotIn("FALLA #g10-enlace", texto)
            self.assertEqual(texto.strip().splitlines()[-1], "FALLA 1 de 2 gráficos")

            dato = leer_salida(sal)
            self.assertFalse(dato["ok"])
            self.assertEqual(dato["maximo"], 0.15)
            g02 = [g for g in dato["graficos"] if g["id"] == "g02"][0]
            self.assertFalse(g02["ok"])
            self.assertEqual(g02["bloques"][0]["franja"], 0.2591)
            self.assertEqual(g02["bloques"][0]["vacio_alto_px"], 584)
            enlace = por_nombre(g02["bloques"], "#g10-enlace")
            self.assertTrue(enlace["ok"])

    def test_02_la_suma_no_la_franja_mas_grande(self):
        """Tres franjas vacías de 100 px, con dos contenidos entre ellas: 300, no 100."""
        bloques = medir(medida("g", [marco("#t", 0, 0, 800, 600)],
                               [caja(0, 100, 800, 300), caja(0, 400, 800, 500)]))
        self.assertEqual(por_nombre(bloques, "#t")["vacio_alto_px"], 300)

    def test_03_el_otro_eje(self):
        """Contenido que ocupa todo el alto y media izquierda: manda el ancho."""
        bloques = medir(medida("g", [marco("#t", 0, 0, 1000, 1000)],
                               [caja(0, 0, 500, 1000)]))
        b = por_nombre(bloques, "#t")
        self.assertEqual(b["vacio_alto_px"], 0)
        self.assertEqual(b["vacio_ancho_px"], 500)

        with tempfile.TemporaryDirectory() as tmp:
            proy = proyecto(tmp, [grafico("g01", 0, 4)])
            d = {"g01": medida("g01", [marco("#t", 0, 0, 1000, 1000)],
                               [caja(0, 0, 500, 1000)])}
            codigo, texto = correr_revisar(proy, d)
            self.assertEqual(codigo, 1)
            self.assertIn("FALLA #t (1000×1000 px)", texto)
            self.assertIn("de ancho no tienen nada adentro", texto)

    def test_04_pisan_sobresalen_y_la_mitad(self):
        # dos cajas que se pisan: la unión, no la suma
        bloques = medir(medida("g", [marco("#t", 0, 0, 800, 600)],
                               [caja(0, 100, 400, 300), caja(200, 100, 600, 300)]))
        b = por_nombre(bloques, "#t")
        self.assertEqual(b["vacio_alto_px"], 400)
        self.assertEqual(b["vacio_ancho_px"], 200)
        # una caja que sobresale: se recorta al bloque
        bloques = medir(medida("g", [marco("#t", 0, 0, 800, 600)],
                               [caja(-100, 0, 400, 600)]))
        b = por_nombre(bloques, "#t")
        self.assertEqual(b["vacio_alto_px"], 0)
        self.assertEqual(b["vacio_ancho_px"], 400)
        # menos de la mitad adentro: no es de ese bloque
        bloques = medir(medida("g", [marco("#t", 0, 0, 800, 600)],
                               [caja(700, 0, 1000, 100)]))
        self.assertEqual(por_nombre(bloques, "#t")["vacio_alto_px"], 600)
        # la mitad justa: sí
        bloques = medir(medida("g", [marco("#t", 0, 0, 800, 600)],
                               [caja(600, 0, 1000, 100)]))
        self.assertEqual(por_nombre(bloques, "#t")["vacio_alto_px"], 500)

    def test_05_el_fondo_del_lugar_no_se_juzga(self):
        for ancho, juzgado in ((1080, False), (1026, False), (1025, True)):
            bloques = medir(medida("g", [marco("#fondo", 0, 0, ancho, 960)], []))
            self.assertEqual(bool(bloques), juzgado, f"ancho {ancho}")

        with tempfile.TemporaryDirectory() as tmp:
            proy = proyecto(tmp, [grafico("g01", 0, 4)])
            d = {"g01": medida("g01", [marco("#fondo", 0, 0, 1025, 960)], [])}
            codigo, texto = correr_revisar(proy, d)
            self.assertEqual(codigo, 1)
            self.assertIn("FALLA #fondo (1025×960 px)", texto)

    def test_06_el_bloque_chico_no_se_juzga_pero_es_contenido(self):
        bloques = medir(medida("g", [marco("#grande", 0, 0, 800, 600),
                                     marco("#chico", 0, 0, 100, 100)], []))
        self.assertEqual(len(bloques), 1)
        b = por_nombre(bloques, "#grande")
        self.assertEqual(b["vacio_alto_px"], 500)
        self.assertEqual(b["vacio_ancho_px"], 700)

    def test_07_el_borde_del_tope(self):
        chico = (1000, 1000)
        falla = medir(medida("g", [marco("#t", 0, 0, 500, 300)], []), chico)
        self.assertFalse(por_nombre(falla, "#t")["ok"])
        self.assertEqual(por_nombre(falla, "#t")["franja"], 0.15)
        pasa = medir(medida("g", [marco("#t", 0, 0, 500, 299)], []), chico)
        self.assertTrue(por_nombre(pasa, "#t")["ok"])

    def test_08_dos_del_mismo_tamano_apilados(self):
        bloques = medir(medida("g", [marco("#tarjeta", 0, 0, 800, 600),
                                     marco("#brillo", 0, 0, 800, 600)], []))
        self.assertEqual(len(bloques), 2)
        for b in bloques:
            self.assertEqual(b["vacio_alto_px"], 600)
            self.assertFalse(b["ok"])


# --- el control (tests 9 a 13) -------------------------------------------------------------

def html_minimo(id, duracion, ancho=1080, alto=1920):
    return (f'<template id="{id}-template">\n'
            f'  <div id="root" data-composition-id="{id}" data-width="{ancho}" '
            f'data-height="{alto}" data-duration="{duracion}"></div>\n</template>\n')


class TestControl(unittest.TestCase):

    def test_09_sin_paquetes(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            (p / "compositions").mkdir()
            (p / "compositions" / "e2.html").write_text(html_minimo("e2", 5), encoding="utf-8")
            (p / "compositions" / "e1.html").write_text(html_minimo("e1", 0.5), encoding="utf-8")
            m1, c1 = bloque_lleno("#e1-tarjeta", 80, 300, 1000, 1200)
            m2, c2 = bloque_lleno("#e2-tarjeta", 80, 300, 1000, 1200)
            reg = []
            codigo, texto = correr_revisar(
                p, {"e1": medida("e1", [m1], [c1]), "e2": medida("e2", [m2], [c2])},
                registro=reg)
            self.assertEqual(reg[0][1], LIENZO)
            afirmar_pedidos(self, reg[0][2], [("e1", 0.0), ("e2", 4.1)])
            self.assertEqual(codigo, 0)

    def test_10_grafico_que_no_se_pudo_medir(self):
        with tempfile.TemporaryDirectory() as tmp:
            proy = proyecto(tmp, [grafico("g01", 0, 4)])
            sal = Path(tmp) / "salida.json"
            d = {"g01": medida("g01", [], [], t=0.6, error="sin timeline")}
            codigo, texto = correr_revisar(proy, d, salida=sal)
            self.assertEqual(codigo, 1)
            self.assertIn("g01: NO SE PUDO MEDIR: sin timeline", texto)
            self.assertIn("FALLA 1 de 1", texto.strip().splitlines()[-1])
            dato = leer_salida(sal)
            self.assertFalse(dato["ok"])
            self.assertEqual(dato["graficos"][0]["error"], "sin timeline")

    def test_11_codigo_2(self):
        with tempfile.TemporaryDirectory() as tmp:
            raiz = Path(tmp)
            sal = raiz / "salida.json"

            # 1. la carpeta no existe
            codigo, texto = correr_revisar(raiz / "no está", {})
            self.assertEqual(codigo, 2)
            self.assertIn("ERROR: ", texto)

            # 2. la carpeta no trae compositions/
            vacia = raiz / "sin composiciones"
            vacia.mkdir()
            codigo, texto = correr_revisar(vacia, {}, salida=sal)
            self.assertEqual(codigo, 2)
            self.assertIn("ERROR: ", texto)

            # 3. paquetes.json roto
            roto = proyecto(raiz / "roto", [grafico("g01", 0, 4)])
            (roto / "paquetes.json").write_text("{no es json", encoding="utf-8")
            codigo, _ = correr_revisar(roto, {}, salida=sal)
            self.assertEqual(codigo, 2)

            # 4. paquetes.json sin gráficos
            sin = proyecto(raiz / "sin graficos", [])
            codigo, _ = correr_revisar(sin, {}, salida=sal)
            self.assertEqual(codigo, 2)

            # 5. el que mide no pudo medir
            bueno = proyecto(raiz / "bueno", [grafico("g01", 0, 4)])

            def revienta(proyecto, lienzo, pedidos):
                raise franjas.ErrorDeMedida("no se pudo medir")

            codigo, texto = correr_revisar(bueno, {}, salida=sal, recolectar=revienta)
            self.assertEqual(codigo, 2)
            self.assertIn("ERROR: ", texto)

            self.assertFalse(sal.exists())

            # y por consola, con los argumentos de verdad
            r = subprocess.run([sys.executable, str(FRANJAS), str(raiz / "no está"),
                                "--salida", str(sal)],
                               capture_output=True, text=True, encoding="utf-8",
                               errors="replace")
            self.assertEqual(r.returncode, 2)
            self.assertTrue(r.stdout.startswith("ERROR: "), r.stdout)
            self.assertFalse(sal.exists())

    def test_12_rutas_e_idempotencia(self):
        with tempfile.TemporaryDirectory() as tmp:
            proy = proyecto(Path(tmp) / "video ñandú á", [grafico("g01", 10, 16, (0, 1.5))])
            m, c = bloque_lleno("#g01-tarjeta", 80, 300, 1000, 1200)
            d = {"g01": medida("g01", [m], [c])}
            sal = Path(tmp) / "salida con tilde.json"
            c1, _ = correr_revisar(proy, d, salida=sal)
            h1 = hashlib.sha256(sal.read_bytes()).hexdigest()
            c2, _ = correr_revisar(proy, d, salida=sal)
            h2 = hashlib.sha256(sal.read_bytes()).hexdigest()
            self.assertEqual((c1, h1), (c2, h2))

    def test_13_todos_bien(self):
        with tempfile.TemporaryDirectory() as tmp:
            proy = proyecto(tmp, [grafico("g01", 10, 16), grafico("g02", 20, 23)])
            d = {}
            for id in ("g01", "g02"):
                m, c = bloque_lleno(f"#{id}-tarjeta", 80, 300, 1000, 1200)
                d[id] = medida(id, [m], [c])
            sal = Path(tmp) / "salida.json"
            codigo, texto = correr_revisar(proy, d, salida=sal)
            self.assertEqual(codigo, 0)
            self.assertEqual(texto.strip().splitlines()[-1],
                             "OK 2 gráficos: ningún bloque medio vacío")
            self.assertIn("el más vacío", texto)
            self.assertTrue(leer_salida(sal)["ok"])


# --- con el navegador de verdad (tests 14 a 19) --------------------------------------------

def _navegador():
    if not shutil.which("node") or not MOTOR.is_file():
        return ""
    try:
        r = subprocess.run(["node", str(MOTOR), "browser", "path"], capture_output=True,
                           text=True, encoding="utf-8", errors="replace", timeout=120)
    except Exception:
        return ""
    if r.returncode != 0:
        return ""
    lineas = [l.strip() for l in (r.stdout or "").splitlines() if l.strip()]
    ruta = lineas[-1] if lineas else ""
    return ruta if ruta and Path(ruta).is_file() else ""


NAVEGADOR = _navegador()


def plantilla(id, cuerpo, duracion=4, script=None):
    tl = script if script is not None else (
        'window.__timelines = window.__timelines || {};\n'
        f'window.__timelines["{id}"] = gsap.timeline({{ paused: true }});')
    return (f'<template id="{id}-template">\n'
            f'  <div id="root" data-composition-id="{id}" data-width="1080" '
            f'data-height="1920" data-duration="{duracion}">\n'
            f'    {cuerpo}\n'
            f'    <style>[data-composition-id="{id}"] {{ font-family: sans-serif; }}</style>\n'
            f'    <script>{tl}</script>\n'
            f'  </div>\n</template>\n')


def proyecto_navegador(carpeta, composiciones):
    p = Path(carpeta)
    (p / "compositions").mkdir(parents=True, exist_ok=True)
    (p / "estilo" / "vendor").mkdir(parents=True, exist_ok=True)
    (p / "estilo" / "base.css").write_text("* { box-sizing: border-box; }\n"
                                           ":root { --tinta: #111111; }\n", encoding="utf-8")
    shutil.copyfile(GSAP, p / "estilo" / "vendor" / "gsap.min.js")
    for id, html in composiciones.items():
        (p / "compositions" / f"{id}.html").write_text(html, encoding="utf-8")
    return p


def correr_cli(proy, salida=None, tiempo=300):
    args = [sys.executable, str(FRANJAS), str(proy)]
    if salida is not None:
        args += ["--salida", str(salida)]
    r = subprocess.run(args, capture_output=True, text=True, encoding="utf-8",
                       errors="replace", timeout=tiempo)
    return r.returncode, r.stdout


CUERPO_A4 =('<div id="a4-tarjeta" style="position:absolute;left:140px;top:560px;width:800px;'
             'height:800px;background:#ffffff">'
             '<svg id="a4-svg" width="700" height="700" '
             'style="position:absolute;left:50px;top:50px">'
             '<rect id="a4-rect" width="700" height="700" fill="#111111"/></svg></div>')
GUION_A4 = ('window.__timelines = window.__timelines || {};\n'
            'var tl = gsap.timeline({ paused: true });\n'
            'tl.fromTo("#a4-svg", { opacity: 0 }, { opacity: 1, duration: 0.1 }, 3.5);\n'
            'window.__timelines["a4"] = tl;')

COMPOSICIONES = {
    "a1": plantilla("a1", '<div id="a1-tarjeta" style="position:absolute;left:140px;top:560px;'
                          'width:800px;height:800px;background:#ffffff;'
                          'border:2px solid #111111;padding:20px">'
                          '<div id="a1-texto" style="font-size:40px">Hola</div></div>'),
    "a2": plantilla("a2", '<div id="a2-tarjeta" style="position:absolute;left:140px;top:560px;'
                          'padding:40px;background:#ffffff">'
                          '<div id="a2-texto" style="font-size:60px">Hola mundo</div></div>'),
    "a3": plantilla("a3", '<div id="a3-tarjeta" style="position:absolute;left:140px;top:800px;'
                          'width:800px;height:300px;background:#ffffff">'
                          '<div id="a3-linea" style="width:100%;text-align:center;font-size:40px">'
                          'Hola</div></div>'),
    "a4": plantilla("a4", CUERPO_A4, duracion=4, script=GUION_A4),
    "a5": plantilla("a5", CUERPO_A4.replace("a4", "a5"), duracion=5,
                    script=GUION_A4.replace("a4", "a5")),
    "a6": plantilla("a6", '<div id="a6-tarjeta" style="position:absolute;left:140px;top:560px;'
                          'width:800px;height:800px;background:#ffffff">'
                          '<div id="a6-tenue" style="width:600px;height:600px;background:#ff0000;'
                          'opacity:0.2"></div></div>'
                          '<div id="a6-degradado" style="position:absolute;left:140px;top:1400px;'
                          'width:800px;height:800px;'
                          'background-image:linear-gradient(#ffffff,#eeeeee)"></div>'),
}

CUERPO_B2 = ('<div id="b2-tarjeta" style="position:absolute;left:140px;top:560px;width:800px;'
             'height:800px;background:#ffffff">'
             '<div id="b2-texto" style="position:absolute;left:100px;top:100px;'
             'font-size:60px">Hola</div></div>')


@unittest.skipUnless(NAVEGADOR, "sin node o sin el navegador del motor")
class TestNavegador(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory(prefix="franjas navegador")
        base = Path(cls.tmp.name) / "proyecto ñandú á"
        cls.proy = proyecto_navegador(base, COMPOSICIONES)
        cls.sal = Path(cls.tmp.name) / "salida.json"
        cls.codigo, cls.texto = correr_cli(cls.proy, cls.sal)
        cls.dato = leer_salida(cls.sal)
        cls.por_id = {g["id"]: g for g in cls.dato["graficos"]}

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_14_una_tarjeta_grande_casi_vacia_falla(self):
        a1 = self.por_id["a1"]
        self.assertFalse(a1["ok"])
        b = por_nombre(a1["bloques"], "#a1-tarjeta")
        self.assertFalse(b["ok"])
        self.assertGreater(b["vacio_alto_px"], 600)

    def test_15_una_tarjeta_del_tamano_de_su_texto_pasa(self):
        a2 = self.por_id["a2"]
        self.assertTrue(a2["ok"], self.texto)
        self.assertTrue(a2["bloques"], "la tarjeta no se juzgó")
        for b in a2["bloques"]:
            self.assertTrue(b["ok"])

    def test_16_el_texto_se_mide_por_sus_letras(self):
        a3 = self.por_id["a3"]
        b = por_nombre(a3["bloques"], "#a3-tarjeta")
        self.assertGreater(b["vacio_ancho_px"], 500)

    def test_17_lo_que_no_entro_no_cuenta(self):
        a4 = self.por_id["a4"]
        self.assertFalse(a4["ok"])
        self.assertFalse(por_nombre(a4["bloques"], "#a4-tarjeta")["ok"])
        a5 = self.por_id["a5"]
        self.assertTrue(a5["ok"], self.texto)
        # el rect entró: la tarjeta queda con su aire (si no contara, sería 800)
        self.assertLess(por_nombre(a5["bloques"], "#a5-tarjeta")["vacio_alto_px"], 200)

    def test_18_degradado_si_tenue_no(self):
        a6 = self.por_id["a6"]
        nombres = [b["nombre"] for b in a6["bloques"]]
        self.assertIn("#a6-degradado", nombres)
        self.assertNotIn("#a6-tenue", nombres)
        self.assertEqual(por_nombre(a6["bloques"], "#a6-tarjeta")["vacio_alto_px"], 800)

    def test_19_sin_linea_de_tiempo(self):
        with tempfile.TemporaryDirectory(prefix="franjas navegador") as tmp:
            proy = proyecto_navegador(Path(tmp) / "sin línea ñ", {
                "b1": plantilla("b1", CUERPO_B2.replace("b2", "b1"), script=""),
                "b2": plantilla("b2", CUERPO_B2),
            })
            sal = Path(tmp) / "salida.json"
            codigo, texto = correr_cli(proy, sal)
            self.assertEqual(codigo, 1)
            self.assertIn("b1: NO SE PUDO MEDIR: sin timeline", texto)
            self.assertNotIn("b2: NO SE PUDO MEDIR", texto)
            dato = leer_salida(sal)
            b1 = [g for g in dato["graficos"] if g["id"] == "b1"][0]
            self.assertEqual(b1["error"], "sin timeline")
            self.assertFalse(b1["ok"])


if __name__ == "__main__":
    unittest.main()
