"""Tests de armar_graficos.py (S-048): de los momentos visuales al proyecto HyperFrames.

Todo sintético: `cortes.json`, `rostro-persona.json`, el `style-system.json` y el kit del
estilo de gráficos se escriben en una carpeta temporal con espacios, tildes y ñ. Nada de
videos ni del estilo real.
"""

import contextlib
import io
import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
ARMAR = RAIZ / "armar_graficos.py"
# La biblioteca de resortes del proyecto (S-077): la fuente que `armar_graficos.py` copia.
RESORTES = (Path(__file__).resolve().parents[3] / "_sistema" / "hyperframes"
            / "movimiento" / "resortes.js")
sys.path.insert(0, str(RAIZ))
from armar_plan import Resolutor  # noqa: E402  (el resolvedor que el contrato manda reusar)

DURACION = 25.0
ADELANTO = -0.1
# montaje_inicio = segundos del ancla pedida + 0,1 (el adelanto corre el tiempo 0,1 s atrás).
PALABRAS = [
    ("tenías", 5.0, 5.4),        # señuelo: queda antes de la ventana del gráfico
    ("tenías", 11.6, 12.0),
    ("dos", 13.1, 13.5),
    ("aprendías", 14.1, 14.6),
    ("software", 16.0, 16.5),
    ("fin", 17.1, 17.5),         # para acortar la ventana del gráfico en el test 4
    ("y", 18.1, 18.4),
]
ESTILO = {"estilo": "demo", "formatos": {"reel": {
    "ancho": 1080, "alto": 1920, "fps": 30,
    "zona_segura": {"x0": 65, "x1": 1015, "y0": 270, "y1": 1250},
    "panel": {"y": [270, 960], "margen_x": 65}}}}


def cortes_json():
    return {"palabras": [{"texto": t, "montaje_inicio": i, "montaje_fin": f, "tramo": 1}
                         for t, i, f in PALABRAS],
            "segmentos": [], "resumen": {"duracion_s": DURACION}}


SIN_PICTOGRAMA = object()   # para probar el golpe al que le falta la clave (opcional desde S-066)


def golpe(t, texto="", pictograma=SIN_PICTOGRAMA, que="aparece"):
    """Un golpe suelto para los tests de pictogramas (S-061)."""
    g = {"en": t, "que": que, "texto": texto}
    if pictograma is not SIN_PICTOGRAMA:
        g["pictograma"] = pictograma
    return g


def g_03(**cambios):
    # El primer golpe cae en la primera palabra de la ventana (regla S-054): la ventana
    # empieza en "tenías" (11.5 s) y el golpe es el suyo, así que su `t` relativo es 0,0.
    # `pictograma` es opcional desde S-066: uno de los dos golpes lo lleva.
    g = {"id": "g03", "idea": "antes solo había dos caminos", "forma": "bifurcacion",
         "contenido": ["una idea", "camino 1", "camino 2"],
         "golpes": [{"en": {"palabra": "tenías", "desde_s": 11.5}, "que": "aparece",
                     "texto": "", "pictograma": "clock"},
                    {"en": {"palabra": "aprendías", "desde_s": 14.0}, "que": "camino 1",
                     "texto": "", "pictograma": ""}]}
    g.update(cambios)
    return g


def g_04(**cambios):
    g = {"id": "g04", "idea": "hoy se cambia", "forma": "lista",
         "golpes": [{"en": 18.5, "que": "el cambio", "texto": "", "pictograma": "clock"}]}
    g.update(cambios)
    return g


def m1(grafico=None, hasta=None):
    return {"n": 1, "desde": {"palabra": "tenías", "desde_s": 11.5},
            "hasta": {"palabra": "y", "desde_s": 18.0} if hasta is None else hasta,
            "funcion": "CONTEXTO", "texto_hablado": "antes solo había dos caminos",
            "grafico": g_03() if grafico is None else grafico}


def m2(grafico=None, desde=None, hasta=22.0):
    return {"n": 2, "desde": {"palabra": "y", "desde_s": 18.0} if desde is None else desde,
            "hasta": hasta, "funcion": "CTA", "texto_hablado": "hoy se cambia",
            "grafico": g_04() if grafico is None else grafico}


def m3():
    return {"n": 3, "desde": 22.0, "hasta": 24.0, "funcion": "CIERRE", "texto_hablado": "fin"}


def vm(momentos):
    return {"video": "demo", "formato": "reel", "adelanto": ADELANTO, "momentos": momentos}


def plan(golpes, forma="rotulo", zona="banda", paneles=False, gid="g07"):
    """Un video de un solo gráfico (19,5-24,9 s) para los tests de pictogramas (S-061).
    La ventana deja el primer golpe a 0,2 s del inicio y sitio de sobra para el último."""
    g = {"id": gid, "idea": "una idea", "forma": forma, "zona": zona, "golpes": golpes}
    m = {"n": 1, "desde": 19.5, "hasta": 24.9, "funcion": "CONTEXTO",
         "texto_hablado": "una idea", "grafico": g}
    if paneles:
        m["paneles"] = [{"capas": []}]
    return vm([m, m3()])


def cara(cx, cy, ancho, alto, ojos_y, boca_y, dx=0):
    """Una caja de cara con ojos y comisuras; `dx` corre la boca en x."""
    return {"x": cx, "y": cy, "ancho": ancho, "alto": alto,
            "ojo_der": [cx + 100, ojos_y], "ojo_izq": [cx + 300, ojos_y],
            "boca_der": [cx + 120 + dx, boca_y], "boca_izq": [cx + 280 + dx, boca_y]}


class ArmarGraficos(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="gráficos ñ á "))
        self.cortes = self.tmp / "cortes.json"
        self.cortes.write_text(json.dumps(cortes_json(), ensure_ascii=False), encoding="utf-8")
        self.estilo = self.tmp / "style-system.json"
        self.estilo.write_text(json.dumps(ESTILO, ensure_ascii=False), encoding="utf-8")
        self.estilo_g = self.tmp / "estilo graficos ñ"
        self.kit = self.estilo_g / "kit"
        (self.kit / "vendor").mkdir(parents=True)
        (self.kit / "base.css").write_text("/* base */\n", encoding="utf-8")
        (self.kit / "vendor" / "gsap.min.js").write_text("// gsap\n", encoding="utf-8")
        # El catálogo de pictogramas de prueba (S-061), con BOM, un comentario y una línea
        # vacía, como el real. Se pasa con `--catalogo` para no depender del del proyecto.
        self.catalogo = self.tmp / "CATALOGO ñ.txt"
        self.catalogo.write_text(
            "# catálogo de prueba\n"
            "clock | system | times,timer\n"
            "\n"
            "clock-countdown | system | countdown\n"
            "code | technology | snippets\n"
            "user | people | person\n",
            encoding="utf-8-sig")

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def escribir_estilo_md(self, contenido, encoding="utf-8"):
        """El `estilo.md` del estilo de gráficos, al lado de la carpeta del kit (S-066).
        `newline=""` para que un `\\r\\n` escrito a mano quede tal cual."""
        ruta = self.estilo_g / "estilo.md"
        with open(ruta, "w", encoding=encoding, newline="") as f:
            f.write(contenido)
        return ruta

    def correr(self, datos, rostro=None, kit=None, salida=None, iconos=None, catalogo=True):
        vm_path = self.tmp / "visual-moments.json"
        vm_path.write_text(json.dumps(datos, ensure_ascii=False, indent=2), encoding="utf-8")
        rostro_path = self.tmp / "rostro.json"
        rostro_path.write_text(json.dumps(rostro if rostro is not None else {"muestras": []},
                                          ensure_ascii=False), encoding="utf-8")
        salida = salida or (self.tmp / "salida")
        cmd = [sys.executable, str(ARMAR), str(vm_path), str(self.cortes),
               str(rostro_path), str(self.estilo), str(kit or self.kit), str(salida)]
        if iconos is not None:
            cmd += ["--iconos", str(iconos)]
        if catalogo is not None:
            cmd += ["--catalogo", str(self.catalogo if catalogo is True else catalogo)]
        r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8",
                           errors="replace")
        return r, salida

    def correr_palabras(self, datos, palabras, salida=None):
        """Como `correr`, con un `cortes.json` propio: `palabras` = (texto, inicio, fin)."""
        original = self.cortes.read_text(encoding="utf-8")
        self.cortes.write_text(json.dumps(
            {"palabras": [{"texto": t, "montaje_inicio": i, "montaje_fin": f, "tramo": 1}
                          for t, i, f in palabras],
             "segmentos": [], "resumen": {"duracion_s": DURACION}}, ensure_ascii=False),
            encoding="utf-8")
        try:
            return self.correr(datos, salida=salida)
        finally:
            self.cortes.write_text(original, encoding="utf-8")

    def revisar(self, datos, catalogo=True, estilo=None):
        """`--revisar <momentos> <cortes> <estilo>`: sin rostro, sin kit y sin escribir.
        `estilo` = la carpeta del estilo de gráficos (`--estilo`, S-066)."""
        vm_path = self.tmp / "revisar.json"
        vm_path.write_text(json.dumps(datos, ensure_ascii=False, indent=2), encoding="utf-8")
        cmd = [sys.executable, str(ARMAR), "--revisar", str(vm_path),
               str(self.cortes), str(self.estilo)]
        if catalogo is not None:
            cmd += ["--catalogo", str(self.catalogo if catalogo is True else catalogo)]
        if estilo is not None:
            cmd += ["--estilo", str(estilo)]
        antes = sorted(str(p.relative_to(self.tmp)) for p in self.tmp.rglob("*"))
        r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8",
                           errors="replace")
        despues = sorted(str(p.relative_to(self.tmp)) for p in self.tmp.rglob("*"))
        self.assertEqual(antes, despues, "revisar no debe escribir nada")
        return r

    def leer(self, salida, nombre):
        return json.loads((salida / nombre).read_text(encoding="utf-8"))

    def grafico(self, paquetes, gid):
        return next(g for g in paquetes["graficos"] if g["id"] == gid)

    # 1 — humo ---------------------------------------------------------------
    def test_1_humo_dos_graficos(self):
        r, salida = self.correr(vm([m1(), m2(), m3()]))
        self.assertEqual(r.returncode, 0, r.stderr)
        html = (salida / "index.html").read_text(encoding="utf-8")
        self.assertIn('<meta charset="UTF-8">', html)
        self.assertIn('<link rel="stylesheet" href="estilo/base.css">', html)
        self.assertIn('<script src="estilo/vendor/gsap.min.js"></script>', html)
        self.assertIn('data-composition-id="main"', html)
        self.assertIn('data-duration="25.000"', html)
        self.assertLess(html.index('id="g03-capa"'), html.index('id="g04-capa"'))
        self.assertIn('id="g03-capa" class="capa" data-composition-id="g03" '
                      'data-composition-src="compositions/g03.html" data-start="11.500" '
                      'data-duration="6.500" data-track-index="1"', html)
        self.assertIn('id="g04-capa" class="capa" data-composition-id="g04" '
                      'data-composition-src="compositions/g04.html" data-start="18.000" '
                      'data-duration="4.000" data-track-index="1"', html)

        paquetes = self.leer(salida, "paquetes.json")
        self.assertEqual(len(paquetes["graficos"]), 2)
        self.assertEqual(paquetes["estilo_graficos"], str(self.kit))
        self.assertEqual(paquetes["lienzo"], {"ancho": 1080, "alto": 1920, "fps": 30})
        self.assertTrue((salida / "compositions" / "g03.html").is_file())
        self.assertTrue((salida / "compositions" / "g04.html").is_file())
        self.assertFalse((salida / "compositions" / "g3.html").exists())
        self.assertEqual((salida / "estilo" / "base.css").read_text(encoding="utf-8"),
                         "/* base */\n")
        self.assertTrue((salida / "estilo" / "vendor" / "gsap.min.js").is_file())

        motion = self.leer(salida, "index.motion.json")
        self.assertEqual(motion["duration"], DURACION)
        self.assertEqual(motion["assertions"],
                         [{"kind": "appearsBy", "selector": "#g03-g1", "bySec": 11.75},
                          {"kind": "appearsBy", "selector": "#g03-g2", "bySec": 14.25},
                          {"kind": "appearsBy", "selector": "#g04-g1", "bySec": 18.75}])

    # 2 — anclas -------------------------------------------------------------
    def test_2_anclas_igual_que_armar_plan_y_t_relativo(self):
        r, salida = self.correr(vm([m1(), m2(), m3()]))
        self.assertEqual(r.returncode, 0, r.stderr)
        paquetes = self.leer(salida, "paquetes.json")
        g = self.grafico(paquetes, "g03")
        self.assertEqual(g["desde_s"], 11.5)
        self.assertEqual(g["hasta_s"], 18.0)
        res = Resolutor([{"texto": t, "montaje_inicio": i, "montaje_fin": f}
                         for t, i, f in PALABRAS], ADELANTO)
        self.assertEqual(res.tiempo({"palabra": "dos", "desde_s": 13.0}, "x", 11.5, "en"), 13.0)
        self.assertEqual([go["t"] for go in g["golpes"]], [0.0, 2.5])   # relativos al inicio
        self.assertEqual([go["selector"] for go in g["golpes"]], ["#g03-g1", "#g03-g2"])
        self.assertEqual([go["palabra"] for go in g["golpes"]], ["tenías", "aprendías"])
        self.assertEqual(g["palabras"],
                         [{"texto": "tenías", "t": 0.1, "fin": 0.5},
                          {"texto": "dos", "t": 1.6, "fin": 2.0},
                          {"texto": "aprendías", "t": 2.6, "fin": 3.1},
                          {"texto": "software", "t": 4.5, "fin": 5.0},
                          {"texto": "fin", "t": 5.6, "fin": 6.0}])

    # 3 — cara ---------------------------------------------------------------
    def test_3_cara_rasgos_libre(self):
        muestras = [
            {"t": 11.5, "cara": cara(340, 500, 400, 400, 600, 800)},
            {"t": 12.0, "cara": None},
            {"t": 14.0, "cara": cara(300, 480, 420, 420, 580, 780)},
            {"t": 17.5, "cara": cara(350, 520, 380, 380, 620, 820)},
            {"t": 30.0, "cara": cara(0, 0, 1080, 1920, 400, 1600)},   # fuera de la ventana
        ]
        r, salida = self.correr(vm([m1(), m2(), m3()]), rostro={"muestras": muestras})
        self.assertEqual(r.returncode, 0, r.stderr)
        g = self.grafico(self.leer(salida, "paquetes.json"), "g03")
        self.assertEqual(g["cara"], {"x0": 300, "y0": 480, "x1": 740, "y1": 900})
        self.assertEqual(g["rasgos"], {"x0": 337, "y0": 530, "x1": 707, "y1": 843})
        self.assertEqual(g["libre"],
                         [{"nombre": "arriba", "x0": 65, "y0": 270, "x1": 1015, "y1": 490,
                           "alto": 220},
                          {"nombre": "abajo", "x0": 65, "y0": 883, "x1": 1015, "y1": 1250,
                           "alto": 367}])

    def test_3b_sin_cara_libre_es_todo(self):
        r, salida = self.correr(vm([m1(), m2(), m3()]),
                                rostro={"muestras": [{"t": 12.0, "cara": None}]})
        self.assertEqual(r.returncode, 0, r.stderr)
        g = self.grafico(self.leer(salida, "paquetes.json"), "g03")
        self.assertIsNone(g["cara"])
        self.assertIsNone(g["rasgos"])
        self.assertEqual(g["libre"], [{"nombre": "todo", "x0": 65, "y0": 270, "x1": 1015,
                                       "y1": 1250, "alto": 980}])

    # 4 — no pisar -----------------------------------------------------------
    def test_4_no_pisa_lo_escrito_y_avisa_si_cambia_la_ventana(self):
        r, salida = self.correr(vm([m1(), m2(), m3()]))
        self.assertEqual(r.returncode, 0, r.stderr)
        ruta = salida / "compositions" / "g03.html"
        ruta.write_text(ruta.read_text(encoding="utf-8") + "<!-- tocado a mano -->\n",
                        encoding="utf-8")
        r2, _ = self.correr(vm([m1(hasta={"palabra": "fin", "desde_s": 17.0}), m2(), m3()]))
        self.assertEqual(r2.returncode, 0, r2.stderr)
        texto = ruta.read_text(encoding="utf-8")
        self.assertIn("<!-- tocado a mano -->", texto)
        self.assertIn('data-duration="5.500"', texto)
        self.assertIn("AVISO g03", r2.stdout)

    # 5 — idempotencia -------------------------------------------------------
    def test_5_dos_corridas_identicas(self):
        datos = vm([m1(), m2(), m3()])
        r1, salida = self.correr(datos)
        self.assertEqual(r1.returncode, 0, r1.stderr)
        antes = {n: (salida / n).read_bytes()
                 for n in ("index.html", "paquetes.json", "index.motion.json")}
        r2, _ = self.correr(datos)
        self.assertEqual(r2.returncode, 0, r2.stderr)
        for n, contenido in antes.items():
            self.assertEqual((salida / n).read_bytes(), contenido, n)

    # 6 — problemas ----------------------------------------------------------
    def test_6_problemas(self):
        casos = [
            ("sin idea", vm([m1(grafico=g_03(idea=None))]), None, "falta 'idea'"),
            ("ancla que no existe", vm([m1(grafico=g_03(
                golpes=[{"en": {"palabra": "zzz", "desde_s": 12.0}, "que": "x",
                         "texto": "", "pictograma": "clock"}]))]),
             None, "zzz"),
            ("se pisan", vm([m1(), m2(desde=17.0, hasta=20.0)]), None, "se pisa"),
            ("golpe fuera", vm([m1(grafico=g_03(
                golpes=[{"en": 19.0, "que": "x", "texto": "",
                         "pictograma": "clock"}]))]), None, "fuera de la ventana"),
            ("id repetido", vm([m1(), m2(grafico=g_04(id="g03"))]), None, "repetido"),
            ("id inválido", vm([m1(grafico=g_03(id="g03!"))]), None, "id inválido"),
            ("zona desconocida", vm([m1(grafico=g_03(zona="diagonal"))]), None,
             "zona desconocida"),
            ("sin golpes", vm([m1(grafico=g_03(golpes=[]))]), None, "al menos un golpe"),
            ("hasta <= desde", vm([m1(grafico=g_03(hasta=11.0))]), None, "no es mayor"),
            ("muy corto", vm([m1(grafico=g_03(hasta=12.0))]), None, "menos de"),
            ("pasa el final", vm([m1(grafico=g_03(hasta=30.0))]), None, "pasa el final"),
        ]
        for nombre, datos, _, esperado in casos:
            with self.subTest(nombre):
                salida = self.tmp / f"salida-{nombre.replace(' ', '_')}"
                r, _ = self.correr(datos, salida=salida)
                self.assertEqual(r.returncode, 1, f"{nombre}: {r.stdout}")
                self.assertIn(esperado, r.stderr, nombre)
                self.assertIn("g03", r.stderr, nombre)
                self.assertFalse(salida.exists(), nombre)

    def test_6b_kit_sin_base_css(self):
        kit = self.tmp / "kit malo"
        (kit / "vendor").mkdir(parents=True)
        (kit / "vendor" / "gsap.min.js").write_text("// gsap\n", encoding="utf-8")
        salida = self.tmp / "salida-kit"
        r, _ = self.correr(vm([m1(), m2(), m3()]), kit=kit, salida=salida)
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertIn("base.css", r.stderr)
        self.assertFalse(salida.exists())

    def test_6c_estilo_sin_zona_segura(self):
        estilo = dict(ESTILO)
        estilo["formatos"] = {"reel": {"ancho": 1080, "alto": 1920, "fps": 30}}
        self.estilo.write_text(json.dumps(estilo, ensure_ascii=False), encoding="utf-8")
        salida = self.tmp / "salida-zona"
        r, _ = self.correr(vm([m1(), m2(), m3()]), salida=salida)
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertIn("zona_segura", r.stderr)
        self.assertFalse(salida.exists())

    # 7 — panel --------------------------------------------------------------
    def test_7_panel_del_formato(self):
        uno = m1()
        uno["paneles"] = [{"capas": []}]
        r, salida = self.correr(vm([uno, m2(), m3()]))
        self.assertEqual(r.returncode, 0, r.stderr)
        g = self.grafico(self.leer(salida, "paquetes.json"), "g03")
        self.assertEqual(g["panel"], {"x0": 65, "y0": 270, "x1": 1015, "y1": 960})
        self.assertIsNone(self.grafico(self.leer(salida, "paquetes.json"), "g04")["panel"])


    # 8 — la ventana de la cara (S-053) --------------------------------------
    def test_8_cara_de_desde_a_hasta_sin_hasta(self):
        """Una muestra justo en `hasta` ya es del momento siguiente (`Montaje` corta en <);
        la que cae justo en `desde` sí entra."""
        muestra = cara(340, 500, 400, 400, 600, 800)
        muestras = [
            {"t": 11.5, "cara": muestra},                             # = desde: entra
            {"t": 12.0, "cara": muestra},
            {"t": 18.0, "cara": cara(0, 0, 1080, 1920, 400, 1600)},   # = hasta: no entra
        ]
        r, salida = self.correr(vm([m1(), m2(), m3()]), rostro={"muestras": muestras})
        self.assertEqual(r.returncode, 0, r.stderr)
        g = self.grafico(self.leer(salida, "paquetes.json"), "g03")
        self.assertEqual(g["cara"], {"x0": 340, "y0": 500, "x1": 740, "y1": 900})
        self.assertEqual(g["rasgos"], {"x0": 380, "y0": 552, "x1": 700, "y1": 824})

    # 9 — el quinto argumento (S-053) ----------------------------------------
    def test_9_el_quinto_argumento_es_la_carpeta_del_kit(self):
        """Pasar la carpeta del estilo (que tiene `kit/base.css` adentro) lo dice."""
        salida = self.tmp / "salida-estilo"
        r, _ = self.correr(vm([m1(), m2(), m3()]), kit=self.estilo_g, salida=salida)
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertFalse(salida.exists())
        self.assertIn(str(self.kit), r.stderr)
        self.assertIn("carpeta del kit", r.stderr)

    def test_10_el_uso_nombra_el_kit(self):
        """El docstring y `--help` dicen que el quinto argumento es la carpeta del kit."""
        import armar_graficos
        self.assertIn("kit", armar_graficos.__doc__)
        r = subprocess.run([sys.executable, str(ARMAR), "--help"], capture_output=True,
                           text=True, encoding="utf-8", errors="replace")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("carpeta del kit", r.stdout)

    # 11 — un gráfico no aparece vacío (S-054) -------------------------------
    def test_11_primer_golpe_en_el_primer_medio_segundo(self):
        """La ventana empieza en su primer golpe: a 0,4 s pasa, a 0,9 s no."""
        r, _ = self.correr(vm([m1(grafico=g_03(
            golpes=[{"en": 11.9, "que": "aparece", "texto": "",
                     "pictograma": "clock"}])), m2(), m3()]))
        self.assertEqual(r.returncode, 0, r.stderr)

        salida = self.tmp / "salida-golpe-tarde"
        r2, _ = self.correr(vm([m1(grafico=g_03(
            golpes=[{"en": 12.4, "que": "aparece", "texto": "",
                     "pictograma": "clock"}])), m2(), m3()]),
            salida=salida)
        self.assertEqual(r2.returncode, 1, r2.stdout)
        self.assertIn("momento 1 (g03)", r2.stderr)
        self.assertIn("el primer golpe llega 0.9 s después de que empieza la ventana", r2.stderr)
        self.assertIn("máximo 0.5 s", r2.stderr)
        self.assertFalse(salida.exists())

    # 12 — con panel la ventana es la del momento (S-054) --------------------
    def test_12_con_panel_la_ventana_es_la_del_momento(self):
        def con_paneles(grafico):
            m = m1(grafico=grafico)
            m["paneles"] = [{"capas": []}]
            return m

        r, _ = self.correr(vm([con_paneles(g_03()), m2(), m3()]))
        self.assertEqual(r.returncode, 0, r.stderr)

        r, _ = self.correr(vm([con_paneles(g_03(hasta=17.97)), m2(), m3()]))
        self.assertEqual(r.returncode, 0, r.stderr)

        salida = self.tmp / "salida-panel"
        r, _ = self.correr(vm([con_paneles(g_03(hasta=17.6)), m2(), m3()]), salida=salida)
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertIn("momento 1 (g03)", r.stderr)
        self.assertIn("con panel la ventana del gráfico es la del momento (11.5-18 s)", r.stderr)
        self.assertIn("quitar 'desde' y 'hasta' del gráfico", r.stderr)
        self.assertFalse(salida.exists())

        # el mismo recorte sin panel se permite (como hoy)
        r, _ = self.correr(vm([m1(grafico=g_03(hasta=17.6)), m2(), m3()]))
        self.assertEqual(r.returncode, 0, r.stderr)

    # 13 — el último golpe alcanza a leerse (S-055, 1,5 s desde S-058) -------
    def test_13_ultimo_golpe_deja_un_segundo_y_medio_de_ventana(self):
        """Ventana 11.5-18.0 (6,5 s): el último golpe a 1,5 s del fin pasa, a 1,2 s no."""
        r, _ = self.correr(vm([m1(grafico=g_03(golpes=[
            {"en": 11.5, "que": "aparece", "texto": "", "pictograma": "clock"},
            {"en": 16.5, "que": "cierre", "texto": "", "pictograma": ""}])),
            m2(), m3()]))
        self.assertEqual(r.returncode, 0, r.stderr)

        salida = self.tmp / "salida-ultimo-golpe-tarde"
        r2, _ = self.correr(vm([m1(grafico=g_03(golpes=[
            {"en": 11.5, "que": "aparece", "texto": "", "pictograma": "clock"},
            {"en": 16.8, "que": "cierre", "texto": "", "pictograma": ""}])),
            m2(), m3()]), salida=salida)
        self.assertEqual(r2.returncode, 1, r2.stdout)
        self.assertIn("momento 1 (g03): el último golpe (16.80 s) queda a 1.20 s del fin "
                      "de la ventana (18.00 s; mínimo 1.5 s)", r2.stderr)
        self.assertIn("El gráfico siguiente empieza en 18.00 s", r2.stderr)
        self.assertFalse(salida.exists())

    def test_14_un_solo_golpe_tambien_cuenta(self):
        """Un gráfico de 0,9 s con su único golpe en t = 0 dura más que el mínimo pero el
        golpe queda a menos de 1,5 s del fin."""
        salida = self.tmp / "salida-golpe-unico"
        r, _ = self.correr(vm([m1(grafico=g_03(
            golpes=[{"en": 11.5, "que": "aparece", "texto": "",
                     "pictograma": "clock"}]),
            hasta=12.4), m2(), m3()]), salida=salida)
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertIn("momento 1 (g03): el último golpe (11.50 s) queda a 0.90 s del fin "
                      "de la ventana (12.40 s; mínimo 1.5 s)", r.stderr)
        self.assertFalse(salida.exists())

    # 15 — el mensaje del último golpe dice todo lo que hace falta (S-056) ----
    def test_15_dice_la_palabra_los_segundos_y_el_grafico_siguiente(self):
        """Con un gráfico después: palabra del ancla, segundo del golpe, fin de la ventana,
        inicio del siguiente y hasta dónde puede llegar su 'hasta' (inicio − 0,3)."""
        salida = self.tmp / "salida-s056-con-siguiente"
        r, _ = self.correr(vm([m1(grafico=g_03(hasta=17.6, golpes=[
            {"en": 11.5, "que": "aparece", "texto": "", "pictograma": "clock"},
            {"en": {"palabra": "fin", "desde_s": 17.0}, "que": "cierre", "texto": "",
             "pictograma": ""}])),
            m2(), m3()]), salida=salida)
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertIn(
            'momento 1 (g03): el último golpe ("fin", 17.00 s) queda a 0.60 s del fin de '
            "la ventana (17.60 s; mínimo 1.5 s): no alcanza a leerse. El gráfico siguiente "
            "empieza en 18.00 s: el 'hasta' de este puede llegar a 17.70 s; si con eso no "
            "alcanza, anclar el golpe a una palabra anterior", r.stderr)
        self.assertFalse(salida.exists())

    def test_16_el_ultimo_grafico_del_video_dice_donde_termina(self):
        """Sin gráfico después: el fin del video, no un 'siguiente'."""
        sin = m2()
        del sin["grafico"]                    # g03 queda como el último del video
        salida = self.tmp / "salida-s056-ultimo"
        r, _ = self.correr(vm([m1(grafico=g_03(hasta=17.6, golpes=[
            {"en": 11.5, "que": "aparece", "texto": "", "pictograma": "clock"},
            {"en": {"palabra": "fin", "desde_s": 17.0}, "que": "cierre", "texto": "",
             "pictograma": ""}])),
            sin, m3()]), salida=salida)
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertIn(
            "la ventana (17.60 s; mínimo 1.5 s): no alcanza a leerse. Alargar el 'hasta' del "
            "gráfico (el video termina en 25.00 s) o anclar el golpe a una palabra anterior",
            r.stderr)
        self.assertNotIn("El gráfico siguiente", r.stderr)
        self.assertFalse(salida.exists())

    def test_17_con_panel_la_salida_manda_a_la_ventana_del_momento(self):
        """Con panel la ventana no es del gráfico: correr el momento o anclar antes."""
        uno = m1(grafico=g_03(golpes=[
            {"en": 11.5, "que": "aparece", "texto": "", "pictograma": "clock"},
            {"en": 17.5, "que": "cierre", "texto": "", "pictograma": ""}]))
        uno["paneles"] = [{"capas": []}]
        salida = self.tmp / "salida-s056-panel"
        r, _ = self.correr(vm([uno, m2(), m3()]), salida=salida)
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertIn(
            "la ventana (18.00 s; mínimo 1.5 s): no alcanza a leerse. Con panel la ventana es "
            "la del momento: correr el fin del momento (y el inicio del siguiente) o anclar "
            "el golpe a una palabra anterior", r.stderr)
        self.assertNotIn("El gráfico siguiente", r.stderr)
        self.assertNotIn("el video termina", r.stderr)
        self.assertFalse(salida.exists())

    def test_18_golpe_anclado_a_segundos_no_dice_palabra(self):
        """Un golpe anclado a un número no tiene palabra que citar."""
        salida = self.tmp / "salida-s056-sin-palabra"
        r, _ = self.correr(vm([m1(grafico=g_03(hasta=17.6, golpes=[
            {"en": 11.5, "que": "aparece", "texto": "", "pictograma": "clock"},
            {"en": 17.2, "que": "cierre", "texto": "", "pictograma": ""}])),
            m2(), m3()]), salida=salida)
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertIn("momento 1 (g03): el último golpe (17.20 s) queda a 0.40 s del fin de "
                      "la ventana (17.60 s; mínimo 1.5 s): no alcanza a leerse.", r.stderr)
        self.assertNotIn('el último golpe ("', r.stderr)
        self.assertFalse(salida.exists())

    # 19 — cada golpe dice qué palabras se leen (S-058) ----------------------
    def test_19_golpe_sin_texto(self):
        """Sin la clave `texto`, problema con el mensaje; con `""` pasa."""
        salida = self.tmp / "salida-sin-texto"
        r, _ = self.correr(vm([m1(grafico=g_03(golpes=[
            {"en": {"palabra": "tenías", "desde_s": 11.5}, "que": "aparece",
             "pictograma": "clock"}])),
            m2(), m3()]), salida=salida)
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertIn("momento 1 (g03) golpe 1: falta 'texto' (las palabras que se leen en "
                      'pantalla en ese golpe; "" si no muestra palabras)', r.stderr)
        self.assertFalse(salida.exists())

        r2, _ = self.correr(vm([m1(grafico=g_03(golpes=[
            {"en": {"palabra": "tenías", "desde_s": 11.5}, "que": "aparece", "texto": "",
             "pictograma": "clock"}])),
            m2(), m3()]))
        self.assertEqual(r2.returncode, 0, r2.stderr)

    def test_20_lo_que_se_lee_no_entra_antes_de_decirse(self):
        """"TU IDEA" a los 18,68 s con "idea" dicha a los 23,08 s: entra 4,40 s antes."""
        palabras = [("ese", 18.68, 18.9), ("explicarle", 22.02, 22.5), ("idea", 23.08, 23.4)]
        temprano = vm([
            {"n": 1, "desde": 18.5, "hasta": 24.25, "funcion": "CONTEXTO",
             "texto_hablado": "tu idea",
             "grafico": {"id": "g05", "idea": "la idea", "forma": "globo",
                         "golpes": [{"en": 18.68, "que": "tu idea entra como un globo",
                                     "texto": "TU IDEA", "pictograma": "clock"}]}},
            m3()])
        salida = self.tmp / "salida-s058-temprano"
        r, _ = self.correr_palabras(temprano, palabras, salida=salida)
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertIn('momento 1 (g05) golpe 1: muestra "TU IDEA" a los 18.68 s y "idea" '
                      "se dice a 23.08 s: entra 4.40 s antes de que se nombre. Anclar el "
                      "golpe a esa palabra; si es el primer golpe, la ventana empieza ahí",
                      r.stderr)
        self.assertFalse(salida.exists())

        anclado = vm([
            {"n": 1, "desde": 18.5, "hasta": 24.6, "funcion": "CONTEXTO",
             "texto_hablado": "tu idea",
             "grafico": {"id": "g05", "idea": "la idea", "forma": "globo",
                         "golpes": [{"en": 18.5, "que": "empieza", "texto": "", "pictograma": "clock"},
                                    {"en": {"palabra": "idea", "desde_s": 22.98},
                                     "que": "llega", "texto": "TU IDEA", "pictograma": ""}]}},
            m3()])
        r2, _ = self.correr_palabras(anclado, palabras)
        self.assertEqual(r2.returncode, 0, r2.stderr)

    def test_21_prefijo_de_cinco_y_signos_pegados(self):
        """"programador," pegado a la palabra dicha coincide; "programadores" por prefijo."""
        ok = vm([
            {"n": 1, "desde": 19.8, "hasta": 24.0, "funcion": "CONTEXTO",
             "texto_hablado": "programador",
             "grafico": {"id": "g06", "idea": "quién", "forma": "rotulo",
                         "golpes": [{"en": 20.0, "que": "aparece",
                                     "texto": "PROGRAMADOR", "pictograma": "clock"}]}},
            m3()])
        r, _ = self.correr_palabras(ok, [("programador,", 20.3, 20.8)])
        self.assertEqual(r.returncode, 0, r.stderr)

        mal = vm([
            {"n": 1, "desde": 19.8, "hasta": 24.5, "funcion": "CONTEXTO",
             "texto_hablado": "programadores",
             "grafico": {"id": "g06", "idea": "quiénes", "forma": "rotulo",
                         "golpes": [{"en": 20.0, "que": "aparece",
                                     "texto": "PROGRAMADORES", "pictograma": "clock"}]}},
            m3()])
        r2, _ = self.correr_palabras(mal, [("programador", 22.0, 22.5)])
        self.assertEqual(r2.returncode, 1, r2.stdout)
        self.assertIn('muestra "PROGRAMADORES" a los 20.00 s y "programadores" se dice a '
                      "22.00 s: entra 2.00 s antes", r2.stderr)

    def test_22_no_se_controla_lo_que_no_corresponde(self):
        """Palabra corta, palabra ya dicha antes del golpe, y palabra fuera de la ventana."""
        corta = vm([
            {"n": 1, "desde": 20.0, "hasta": 24.0, "funcion": "CONTEXTO",
             "texto_hablado": "dos",
             "grafico": {"id": "g06", "idea": "dos", "forma": "rotulo",
                         "golpes": [{"en": 20.0, "que": "aparece", "texto": "DOS", "pictograma": "clock"}]}},
            m3()])
        r, _ = self.correr_palabras(corta, [("dos", 21.0, 21.4)])
        self.assertEqual(r.returncode, 0, r.stderr)

        antes = vm([
            {"n": 1, "desde": 18.5, "hasta": 24.0, "funcion": "CONTEXTO",
             "texto_hablado": "cambios",
             "grafico": {"id": "g06", "idea": "cambios", "forma": "rotulo",
                         "golpes": [{"en": 18.5, "que": "empieza", "texto": "", "pictograma": "clock"},
                                    {"en": 21.0, "que": "aparece", "texto": "CAMBIOS", "pictograma": ""}]}},
            m3()])
        r2, _ = self.correr_palabras(antes, [("cambios", 19.5, 19.9)])
        self.assertEqual(r2.returncode, 0, r2.stderr)

        fuera = vm([
            {"n": 1, "desde": 19.8, "hasta": 22.0, "funcion": "CONTEXTO",
             "texto_hablado": "cambios",
             "grafico": {"id": "g06", "idea": "cambios", "forma": "rotulo",
                         "golpes": [{"en": 20.0, "que": "aparece", "texto": "CAMBIOS", "pictograma": "clock"}]}},
            m3()])
        r3, _ = self.correr_palabras(fuera, [("cambios", 25.0, 25.4)])
        self.assertEqual(r3.returncode, 0, r3.stderr)

    # 24 — `--revisar` en B06 (S-058) ----------------------------------------
    def test_24_revisar_no_escribe_y_dice_los_golpes(self):
        """Código 0 y los renglones de golpes con un plan bueno; con problemas, `FALLA`."""
        r = self.revisar(vm([m1(), m2(), m3()]))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("g03 11.500-18.000 s (6.500 s, 2 golpes)", r.stdout)
        self.assertIn('    11.50 s  "tenías"       —            [clock]            ← aparece',
                      r.stdout)
        self.assertIn("OK 2 gráficos", r.stdout)
        self.assertFalse((self.tmp / "salida").exists())

        malo = vm([m1(grafico=g_03(golpes=[
            {"en": 11.5, "que": "aparece", "pictograma": "clock"},
            {"en": 14.0, "que": "software", "texto": "SOFTWARE", "pictograma": ""}])), m2(), m3()])
        r2 = self.revisar(malo)
        self.assertEqual(r2.returncode, 1, r2.stdout)
        self.assertIn("falta 'texto'", r2.stdout)
        self.assertIn('muestra "SOFTWARE" a los 14.00 s y "software" se dice a 16.00 s: '
                      "entra 2.00 s antes", r2.stdout)
        self.assertIn("FALLA 2 problemas", r2.stdout)

    def test_25_paquetes_trae_el_texto_de_cada_golpe(self):
        r, salida = self.correr(vm([m1(grafico=g_03(golpes=[
            {"en": 11.5, "que": "aparece", "texto": "DOS CAMINOS", "pictograma": "clock"},
            {"en": 14.0, "que": "camino 1", "texto": "", "pictograma": ""}])), m2(), m3()]))
        self.assertEqual(r.returncode, 0, r.stderr)
        g = self.grafico(self.leer(salida, "paquetes.json"), "g03")
        self.assertEqual([go["texto"] for go in g["golpes"]], ["DOS CAMINOS", ""])

    # 26 — el fondo del panel llega hasta arriba (S-059) ---------------------
    def test_26_panel_fondo(self):
        """Con panel: de y 0 al `y1` del panel, a todo el ancho del lienzo. Sin panel: null."""
        uno = m1()
        uno["paneles"] = [{"capas": []}]
        r, salida = self.correr(vm([uno, m2(), m3()]))
        self.assertEqual(r.returncode, 0, r.stderr)
        paquetes = self.leer(salida, "paquetes.json")
        g03 = self.grafico(paquetes, "g03")
        self.assertEqual(g03["panel_fondo"], {"x0": 0, "y0": 0, "x1": 1080, "y1": 960})
        self.assertEqual(g03["panel"], {"x0": 65, "y0": 270, "x1": 1015, "y1": 960})
        g04 = self.grafico(paquetes, "g04")
        self.assertIsNone(g04["panel_fondo"])
        self.assertIsNone(g04["panel"])

    # 27 — el esqueleto trae el fondo (S-059) --------------------------------
    def test_27_esqueleto_con_fondo(self):
        """Con panel, el primer elemento es `#<id>-fondo` con las medidas; zona `pantalla`,
        `inset: 0`; banda sin panel, sin elemento de fondo."""
        uno = m1()
        uno["paneles"] = [{"capas": []}]
        dos = m2(grafico=g_04(zona="pantalla"))
        r, salida = self.correr(vm([uno, dos, m3()]))
        self.assertEqual(r.returncode, 0, r.stderr)

        panel = (salida / "compositions" / "g03.html").read_text(encoding="utf-8")
        self.assertIn("fondo del panel: darle el color de fondo del estilo; no se anima "
                      "(está entero del primer cuadro al último); el contenido va dentro de "
                      "panel", panel)
        self.assertIn('<div id="g03-fondo"></div>', panel)
        self.assertIn('[data-composition-id="g03"] #g03-fondo { position: absolute; '
                      "left: 0; top: 0; width: 1080px; height: 960px; }", panel)
        # el fondo es el primer elemento adentro de la raíz (después del comentario del id)
        self.assertLess(panel.index('<div id="g03-fondo"></div>'), panel.index("<style>"))

        pantalla = (salida / "compositions" / "g04.html").read_text(encoding="utf-8")
        self.assertIn("fondo a pantalla completa: darle el color de fondo del estilo", pantalla)
        self.assertIn('<div id="g04-fondo"></div>', pantalla)
        self.assertIn('[data-composition-id="g04"] #g04-fondo { position: absolute; inset: 0; }',
                      pantalla)

        # una banda sin panel no lleva fondo (el índice 3 de `momentos` no tiene gráfico)
        banda = m2(grafico=g_04())
        r2, salida2 = self.correr(vm([banda, m3()]), salida=self.tmp / "salida-banda")
        self.assertEqual(r2.returncode, 0, r2.stderr)
        texto = (salida2 / "compositions" / "g04.html").read_text(encoding="utf-8")
        self.assertNotIn("-fondo", texto)

    # 28 — `check_at` (S-059) ------------------------------------------------
    def test_28_check_at(self):
        """Los segundos donde cada gráfico está completo, ordenados, sin repetir, dos
        decimales, arriba en `paquetes.json` y en una línea antes del `OK`."""
        r, salida = self.correr(vm([m1(), m2(), m3()]))
        self.assertEqual(r.returncode, 0, r.stderr)
        paquetes = json.loads((salida / "paquetes.json").read_text(encoding="utf-8"))
        self.assertEqual(list(paquetes)[0], "check_at")
        self.assertEqual(paquetes["check_at"], "11.95,14.45,17.55,18.95,21.55")
        self.assertIn("check --at 11.95,14.45,17.55,18.95,21.55\n", r.stdout)
        self.assertLess(r.stdout.index("check --at"), r.stdout.index("OK "))

    def test_28b_check_at_del_ejemplo_y_lo_que_se_descarta(self):
        """El ejemplo del contrato y un golpe tan tarde que pasa `hasta − 0,05`."""
        import armar_graficos
        g = {"desde_s": 10.0, "hasta_s": 14.0,
             "golpes": [{"t": 0.0}, {"t": 1.5}, {"t": 2.0}]}
        self.assertEqual(armar_graficos.check_at([g]), "10.45,11.95,12.45,13.55")
        tarde = {"desde_s": 10.0, "hasta_s": 14.0, "golpes": [{"t": 0.0}, {"t": 3.7}]}
        self.assertEqual(armar_graficos.check_at([tarde]), "10.45,13.55")

    # 29 — los pictogramas (S-059) -------------------------------------------
    def test_29_iconos(self):
        """`--iconos <archivo>` queda en `iconos/iconos.svg`; sin el archivo, aviso y código 0;
        sin argumento, el del proyecto (`_sistema/hyperframes/iconos/iconos.svg`)."""
        import armar_graficos
        mio = self.tmp / "mis iconos ñ" / "uno.svg"
        mio.parent.mkdir()
        mio.write_text("<svg>uno</svg>\n", encoding="utf-8")
        r, salida = self.correr(vm([m1(), m2(), m3()]), iconos=mio)
        self.assertEqual(r.returncode, 0, r.stderr)
        copiado = salida / "iconos" / "iconos.svg"
        self.assertEqual(copiado.read_text(encoding="utf-8"), "<svg>uno</svg>\n")
        mio.write_text("<svg>dos</svg>\n", encoding="utf-8")      # la corrida siguiente pisa
        r, salida = self.correr(vm([m1(), m2(), m3()]), iconos=mio)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(copiado.read_text(encoding="utf-8"), "<svg>dos</svg>\n")

        falta = self.tmp / "no está" / "iconos.svg"
        r2, salida2 = self.correr(vm([m1(), m2(), m3()]), iconos=falta,
                                  salida=self.tmp / "salida-sin-iconos")
        self.assertEqual(r2.returncode, 0, r2.stderr)
        self.assertIn(f"AVISO sin pictogramas: falta {falta}", r2.stdout)
        self.assertFalse((salida2 / "iconos" / "iconos.svg").exists())

        # el argumento por defecto es el del proyecto
        self.assertEqual(armar_graficos.ICONOS,
                         Path(armar_graficos.__file__).resolve().parent.parent
                         / "hyperframes" / "iconos" / "iconos.svg")
        self.assertTrue(armar_graficos.ICONOS.is_file())
        r3, salida3 = self.correr(vm([m1(), m2(), m3()]), salida=self.tmp / "salida-iconos-real")
        self.assertEqual(r3.returncode, 0, r3.stderr)
        self.assertTrue((salida3 / "iconos" / "iconos.svg").is_file())

    # 30 — el pictograma de cada golpe es opcional (S-061, opcional desde S-066) --
    def test_30_pictograma_opcional(self):
        """Sin la clave vale `""` y pasa; con "", con uno y con varios, pasa."""
        r, salida = self.correr(plan([golpe(19.7)], forma="frase"))
        self.assertEqual(r.returncode, 0, r.stderr)
        g = self.grafico(self.leer(salida, "paquetes.json"), "g07")
        self.assertEqual([go["pictogramas"] for go in g["golpes"]], [[]])

        for i, picto in enumerate(["", "clock", ["user", "code"]]):
            with self.subTest(picto=picto):
                r2, _ = self.correr(plan([golpe(19.7, pictograma=picto)], forma="frase"),
                                    salida=self.tmp / f"salida-picto-{i}")
                self.assertEqual(r2.returncode, 0, r2.stderr)

    # 31 — nombres del catálogo y normalización (S-061) ------------------------
    def test_31_nombres_que_no_existen_y_normalizacion(self):
        """Un nombre mal escrito dice los parecidos; mayúsculas y `i-` se aceptan."""
        r, _ = self.correr(plan([golpe(19.7, pictograma="clok")], forma="frase"))
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertIn('momento 1 (g07) golpe 1: el pictograma "clok" no existe (¿clock?)',
                      r.stderr)
        self.assertIn("por lo que la cosa es, en inglés", r.stderr)

        r2, _ = self.correr(plan([golpe(19.7, pictograma="zzzzzz")], forma="frase"),
                            salida=self.tmp / "salida-zzz")
        self.assertEqual(r2.returncode, 1, r2.stdout)
        self.assertIn('el pictograma "zzzzzz" no existe:', r2.stderr)
        self.assertNotIn("(¿", r2.stderr)

        for i, picto in enumerate(["i-clock", "Clock", ["I-CODE", "User"]]):
            with self.subTest(picto=picto):
                r3, _ = self.correr(plan([golpe(19.7, pictograma=picto)], forma="frase"),
                                    salida=self.tmp / f"salida-norm-{i}")
                self.assertEqual(r3.returncode, 0, r3.stderr)

    # 32 — hacen falta dibujos cuando el estilo lo pide (S-061, S-066) ---------
    def test_32_hacen_falta_dibujos(self):
        """Forma `lista` con `pictogramas_min: 0.5`: con 1 de 4 no alcanza (mínimo 2), con 2
        pasa; `frase` no exige aunque el estilo pida el mínimo."""
        self.escribir_estilo_md("---\nnombre: Demo\npictogramas_min: 0.5\n---\n")
        cuatro = [golpe(19.7, pictograma="clock")] + [golpe(t, pictograma="")
                                                      for t in (20.4, 21.0, 21.6)]
        r, _ = self.correr(plan(cuatro, forma="lista"))
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertIn("momento 1 (g07): 1 de 4 golpes lleva pictograma (mínimo 2): cada cosa "
                      "que se nombra se muestra con su dibujo; un gráfico de solo rótulos es "
                      "una lista de texto", r.stderr)

        cuatro[1]["pictograma"] = "user"
        r2, _ = self.correr(plan(cuatro, forma="lista"), salida=self.tmp / "salida-lista-ok")
        self.assertEqual(r2.returncode, 0, r2.stderr)

        r3, _ = self.correr(plan([golpe(t, pictograma="") for t in (19.7, 20.4, 21.0)],
                                 forma="frase"), salida=self.tmp / "salida-frase")
        self.assertEqual(r3.returncode, 0, r3.stderr)

    # 33 — no más golpes de los que entran (S-061) --------------------------------
    def test_33_no_mas_golpes_de_los_que_entran(self):
        """5 en franja y 5 en panel no entran; 5 a pantalla completa sí; 6 no."""
        cinco = [golpe(19.7 + 0.7 * i, pictograma="clock") for i in range(5)]
        r, _ = self.correr(plan(cinco, forma="frase"))
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertIn("momento 1 (g07): 5 golpes en una franja (máximo 4): partir la idea en "
                      "dos gráficos o quitar elementos", r.stderr)

        r2, _ = self.correr(plan(cinco, forma="frase", paneles=True),
                            salida=self.tmp / "salida-panel-5")
        self.assertEqual(r2.returncode, 1, r2.stdout)
        self.assertIn("5 golpes en un panel (máximo 4)", r2.stderr)

        r3, _ = self.correr(plan(cinco, forma="frase", zona="pantalla"),
                            salida=self.tmp / "salida-pantalla-5")
        self.assertEqual(r3.returncode, 0, r3.stderr)

        seis = [golpe(19.7 + 0.65 * i, pictograma="clock") for i in range(6)]
        r4, _ = self.correr(plan(seis, forma="frase", zona="pantalla"),
                            salida=self.tmp / "salida-pantalla-6")
        self.assertEqual(r4.returncode, 1, r4.stdout)
        self.assertIn("6 golpes a pantalla completa (máximo 5)", r4.stderr)

    # 34 — `--revisar` y `paquetes.json` con los pictogramas (S-061) --------------
    def test_34_revisar_y_paquetes(self):
        """`--revisar` agrega la columna; `paquetes.json` trae `pictogramas` normalizado."""
        golpes = [golpe(19.7, pictograma="Clock", texto="UNO"),
                  golpe(20.4, pictograma=["I-USER", "Code"], texto="DOS"),
                  golpe(21.1, pictograma="", texto="TRES")]
        r = self.revisar(plan(golpes))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("[clock]", r.stdout)
        self.assertIn("[user, code]", r.stdout)
        self.assertIn("[—]", r.stdout)

        r2, salida = self.correr(plan(golpes))
        self.assertEqual(r2.returncode, 0, r2.stderr)
        g = self.grafico(self.leer(salida, "paquetes.json"), "g07")
        self.assertEqual([go["pictogramas"] for go in g["golpes"]],
                         [["clock"], ["user", "code"], []])

    # 35 — el catálogo que no existe (S-061) -------------------------------------
    def test_35_catalogo_que_no_existe(self):
        """Un solo problema, sin `no existe`, en los dos modos."""
        falta = self.tmp / "no está" / "CATALOGO.txt"
        golpes = [golpe(19.7, pictograma="clock"), golpe(20.4, pictograma="user")]
        r = self.revisar(plan(golpes, forma="frase"), catalogo=falta)
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertEqual(r.stdout.count("falta el catálogo de pictogramas:"), 1)
        self.assertIn(f"falta el catálogo de pictogramas: {falta}", r.stdout)
        self.assertIn("FALLA 1 problemas", r.stdout)
        self.assertNotIn("no existe", r.stdout)

        r2, salida = self.correr(plan(golpes, forma="frase"), catalogo=falta)
        self.assertEqual(r2.returncode, 1, r2.stdout)
        self.assertIn(f"falta el catálogo de pictogramas: {falta}", r2.stderr)
        self.assertFalse(salida.exists())

        import armar_graficos
        self.assertEqual(armar_graficos.CATALOGO,
                         Path(armar_graficos.__file__).resolve().parents[2]
                         / "_sistema" / "hyperframes" / "iconos" / "CATALOGO.txt")
        self.assertTrue(armar_graficos.CATALOGO.is_file())


    # 36 — el esqueleto trae cada golpe armado (S-063) -------------------------
    def kit_css(self, css, nombre="kit-var"):
        """Un kit con el `base.css` que se le pase (S-063)."""
        kit = self.tmp / nombre
        (kit / "vendor").mkdir(parents=True, exist_ok=True)
        (kit / "base.css").write_text(css, encoding="utf-8")
        (kit / "vendor" / "gsap.min.js").write_text("// gsap\n", encoding="utf-8")
        return kit

    def test_36_esqueleto_con_panel_y_dos_golpes(self):
        """Cada golpe con su contenedor de caja, pictograma, texto, entrada y salida."""
        golpes = [golpe(19.7, texto="ESPERAR", pictograma="clock", que="entra el reloj"),
                  {"en": {"palabra": "y", "desde_s": 21.7},
                   "que": "una flecha baja al paso siguiente", "texto": "", "pictograma": ""}]
        # la palabra "y" se dice a 21.8 s de montaje: el golpe queda en 21.7 (adelanto −0,1)
        r, salida = self.correr_palabras(plan(golpes, forma="frase", paneles=True),
                                         [("y", 21.8, 22.1)])
        self.assertEqual(r.returncode, 0, r.stderr)
        html = (salida / "compositions" / "g07.html").read_text(encoding="utf-8")
        self.assertIn("<!-- golpe 1 (t 0.200 s): entra el reloj -->", html)
        self.assertIn('<!-- golpe 2 (t 2.200 s, "y"): una flecha baja al paso siguiente -->', html)
        self.assertIn('<div id="g07-g1" class="g07-golpe">', html)
        self.assertIn('<div id="g07-g2" class="g07-golpe">', html)
        self.assertLess(html.index('id="g07-g1"'), html.index('id="g07-g2"'))
        self.assertIn('<svg class="g07-pic" width="200" height="200">'
                      '<use href="iconos/iconos.svg#i-clock"/></svg>', html)
        self.assertIn('<div class="g07-texto">ESPERAR</div>', html)
        self.assertIn("<!-- sin pictograma ni texto: lo que aparece se dibuja a mano aquí -->",
                      html)
        self.assertIn('[data-composition-id="g07"] .g07-golpe { position: absolute; '
                      "left: 0; top: 0; width: 1080px; height: 1920px; }", html)
        self.assertIn("var S = '[data-composition-id=\"g07\"] ';", html)
        self.assertIn('tl.fromTo(S + "#g07-g1", { opacity: 0 }, '
                      "{ opacity: 1, duration: 0.066 }, 0.2);", html)
        self.assertIn('tl.fromTo(S + "#g07-g1 > *", { y: 60 }, '
                      'Resortes.hacia("medio", { y: 0 }), 0.2);', html)
        self.assertIn('tl.fromTo(S + "#g07-g2", { opacity: 0 }, '
                      "{ opacity: 1, duration: 0.066 }, 2.2);", html)
        self.assertNotIn("#g07-g2 > *", html)
        self.assertIn('tl.to(S + ".g07-golpe", { y: 80, duration: 0.25, '
                      'ease: "power2.in" }, 5.05);', html)
        self.assertIn('tl.to(S + ".g07-golpe", { opacity: 0, duration: 0.066 }, 5.25);',
                      html)
        self.assertIn('window.__timelines["g07"] = tl;', html)

    def test_37_dos_pictogramas_texto_escapado_y_guiones(self):
        """Dos `<svg>`; `<`, `&` y comillas escapados; `--` fuera de los comentarios."""
        golpes = [golpe(19.7, texto='A < B & "C"', pictograma=["user", "code"],
                        que="doble--guion")]
        r, salida = self.correr(plan(golpes, forma="frase"))
        self.assertEqual(r.returncode, 0, r.stderr)
        html = (salida / "compositions" / "g07.html").read_text(encoding="utf-8")
        self.assertIn('<use href="iconos/iconos.svg#i-user"/>', html)
        self.assertIn('<use href="iconos/iconos.svg#i-code"/>', html)
        self.assertEqual(html.count('class="g07-pic"'), 2)
        self.assertIn('<div class="g07-texto">A &lt; B &amp; &quot;C&quot;</div>', html)
        linea = html.split("<!-- golpe 1")[1].split("-->")[0]
        self.assertNotIn("--", linea)
        self.assertIn("doble–guion", linea)
        self.assertNotIn("sin pictograma ni texto", html)

    def test_38_dibujo_min_y_fondos_del_kit(self):
        """`--dibujo-min` manda el tamaño; `--fondo-panel`/`--fondo-pantalla`, el fondo."""
        kit = self.kit_css(":root { --dibujo-min: 320px; }\n")
        r, salida = self.correr(plan([golpe(19.7, pictograma="clock")], forma="frase"),
                                kit=kit, salida=self.tmp / "sal-320")
        self.assertEqual(r.returncode, 0, r.stderr)
        html = (salida / "compositions" / "g07.html").read_text(encoding="utf-8")
        self.assertIn('<svg class="g07-pic" width="320" height="320">', html)

        uno = m1()
        uno["paneles"] = [{"capas": []}]
        kit2 = self.kit_css(":root { --fondo-panel: #fff; }\n", "kit-panel")
        r2, salida2 = self.correr(vm([uno, m2(), m3()]), kit=kit2,
                                  salida=self.tmp / "sal-panel")
        self.assertEqual(r2.returncode, 0, r2.stderr)
        panel = (salida2 / "compositions" / "g03.html").read_text(encoding="utf-8")
        self.assertIn('[data-composition-id="g03"] #g03-fondo { position: absolute; '
                      "left: 0; top: 0; width: 1080px; height: 960px; "
                      "background: var(--fondo-panel); }", panel)

        r3, salida3 = self.correr(vm([uno, m2(), m3()]), salida=self.tmp / "sal-sin-fondo")
        self.assertEqual(r3.returncode, 0, r3.stderr)
        sin = (salida3 / "compositions" / "g03.html").read_text(encoding="utf-8")
        self.assertIn('[data-composition-id="g03"] #g03-fondo { position: absolute; '
                      "left: 0; top: 0; width: 1080px; height: 960px; }", sin)
        self.assertNotIn("background", sin)

        dos = m2(grafico=g_04(zona="pantalla"))
        kit3 = self.kit_css(":root { --fondo-pantalla: #000; }\n", "kit-pantalla")
        r4, salida4 = self.correr(vm([dos, m3()]), kit=kit3, salida=self.tmp / "sal-pant")
        self.assertEqual(r4.returncode, 0, r4.stderr)
        pant = (salida4 / "compositions" / "g04.html").read_text(encoding="utf-8")
        self.assertIn('[data-composition-id="g04"] #g04-fondo { position: absolute; '
                      "inset: 0; background: var(--fondo-pantalla); }", pant)

    def test_39_esqueleto_existente_no_se_toca(self):
        """Un `compositions/<id>.html` que ya existe queda igual si la duración no cambia."""
        datos = plan([golpe(19.7, pictograma="clock")], forma="frase")
        r, salida = self.correr(datos)
        self.assertEqual(r.returncode, 0, r.stderr)
        ruta = salida / "compositions" / "g07.html"
        mio = ('<template id="g07-template">\n  <div id="root" data-composition-id="g07" '
               'data-duration="5.400"></div>\n</template>\n')
        ruta.write_text(mio, encoding="utf-8")
        r2, _ = self.correr(datos)
        self.assertEqual(r2.returncode, 0, r2.stderr)
        self.assertEqual(ruta.read_text(encoding="utf-8"), mio)

    # 37 — el texto en pantalla lleva la ortografía de lo que se dice (S-064) ----
    def test_40_la_ortografia_de_lo_que_se_dice(self):
        """`DIRECCION` con `dirección,` dicha antes en el video: problema; con tilde, pasa."""
        palabras = [("dirección,", 19.6, 20.0), ("y", 21.8, 22.1)]
        mal = plan([golpe(19.7, texto="LA DIRECCION", pictograma="clock")], forma="frase")
        r, salida = self.correr_palabras(mal, palabras, salida=self.tmp / "sal-orto-mal")
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertIn('momento 1 (g07) golpe 1: "DIRECCION" se dice "dirección": el texto '
                      "en pantalla lleva la ortografía completa (tildes)", r.stderr)
        self.assertFalse(salida.exists())

        bien = plan([golpe(19.7, texto="LA DIRECCIÓN", pictograma="clock")], forma="frase")
        r2, _ = self.correr_palabras(bien, palabras)
        self.assertEqual(r2.returncode, 0, r2.stderr)

    def test_41_tu_y_tu_y_palabras_que_no_se_dicen(self):
        """Las dos formas dichas (`tu` y `tú`): pasa con cualquiera; con una sola, problema.
        Una palabra que no se dice en el video no se controla."""
        dos = [("tu", 20.0, 20.3), ("tú", 21.0, 21.3)]
        r, _ = self.correr_palabras(
            plan([golpe(19.7, texto="TU", pictograma="clock")], forma="frase"), dos)
        self.assertEqual(r.returncode, 0, r.stderr)

        r2, _ = self.correr_palabras(
            plan([golpe(19.7, texto="TU", pictograma="clock")], forma="frase"),
            [("tú", 21.0, 21.3)], salida=self.tmp / "sal-orto-tu")
        self.assertEqual(r2.returncode, 1, r2.stdout)
        self.assertIn('momento 1 (g07) golpe 1: "TU" se dice "tú"', r2.stderr)

        r3, _ = self.correr_palabras(
            plan([golpe(19.7, texto="TÚ", pictograma="clock")], forma="frase"),
            [("tu", 20.0, 20.3)], salida=self.tmp / "sal-orto-tu2")
        self.assertEqual(r3.returncode, 1, r3.stdout)
        self.assertIn('momento 1 (g07) golpe 1: "TÚ" se dice "tu"', r3.stderr)

        r4, _ = self.correr_palabras(
            plan([golpe(19.7, texto="RAPIDO", pictograma="clock")], forma="frase"),
            [("y", 21.8, 22.1)])
        self.assertEqual(r4.returncode, 0, r4.stderr)

    def test_42_una_vez_por_golpe_y_varias_formas(self):
        """Dos palabras mal en un golpe: dos problemas; la misma dos veces: uno. Con dos
        formas dichas de la misma base, el mensaje las une con ` o `."""
        r, salida = self.correr_palabras(
            plan([golpe(19.7, texto="DIRECCION RAPIDA DIRECCION", pictograma="clock")],
                 forma="frase"),
            [("dirección,", 19.55, 19.9), ("rápida", 19.6, 19.9)],
            salida=self.tmp / "sal-orto-dos")
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertEqual(r.stderr.count("se dice"), 2, r.stderr)
        self.assertIn('"DIRECCION" se dice "dirección"', r.stderr)
        self.assertIn('"RAPIDA" se dice "rápida"', r.stderr)

        # dos formas con la misma base y el texto con una tercera: se dicen las dos
        r2, _ = self.correr_palabras(
            plan([golpe(19.7, texto="SÌ", pictograma="clock")], forma="frase"),
            [("sí", 20.0, 20.3), ("si", 21.0, 21.3)],
            salida=self.tmp / "sal-orto-dos-formas")
        self.assertEqual(r2.returncode, 1, r2.stdout)
        self.assertIn('"SÌ" se dice "si" o "sí"', r2.stderr)

    def test_43_revisar_tambien_controla_la_ortografia(self):
        """`--revisar` avisa lo mismo y no escribe nada."""
        r = self.revisar(vm([m1(grafico=g_03(golpes=[
            {"en": 11.5, "que": "aparece", "texto": "TENIAS", "pictograma": "clock"},
            {"en": 14.0, "que": "sigue", "texto": "", "pictograma": ""}])), m2(), m3()]))
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertIn('momento 1 (g03) golpe 1: "TENIAS" se dice "tenías": el texto en '
                      "pantalla lleva la ortografía completa (tildes)", r.stdout)
        self.assertIn("FALLA 1 problemas", r.stdout)

    # 44 — el mínimo lo pide el estilo, no la herramienta (S-066) ---------------
    def test_44_el_minimo_lo_pide_el_estilo(self):
        """`pictogramas_min: 0.5` con 4 golpes: 1 pictograma no alcanza (mínimo 2), 2 pasan.
        El mismo plan con un estilo sin esa línea, o sin `--estilo`, pasa."""
        self.escribir_estilo_md("---\nnombre: Demo\npictogramas_min: 0.5\n---\n\nLook.\n")
        cuatro = [golpe(19.7, pictograma="clock")] + [golpe(t, pictograma="")
                                                      for t in (20.4, 21.0, 21.6)]
        r = self.revisar(plan(cuatro, forma="lista"), estilo=self.estilo_g)
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertIn("momento 1 (g07): 1 de 4 golpes lleva pictograma (mínimo 2): cada cosa "
                      "que se nombra se muestra con su dibujo; un gráfico de solo rótulos es "
                      "una lista de texto", r.stdout)
        self.assertIn("FALLA 1 problemas", r.stdout)

        cuatro[1]["pictograma"] = "user"
        r2 = self.revisar(plan(cuatro, forma="lista"), estilo=self.estilo_g)
        self.assertEqual(r2.returncode, 0, r2.stdout)
        self.assertIn("OK 1 gráficos", r2.stdout)

        # el mismo plan con un estilo sin la línea del mínimo
        self.escribir_estilo_md("---\nnombre: Demo\n---\n")
        r3 = self.revisar(plan(cuatro, forma="lista"), estilo=self.estilo_g)
        self.assertEqual(r3.returncode, 0, r3.stdout)

        # y sin `--estilo`
        self.escribir_estilo_md("---\nnombre: Demo\npictogramas_min: 0.5\n---\n")
        r4 = self.revisar(plan(cuatro, forma="lista"))
        self.assertEqual(r4.returncode, 0, r4.stdout)

    # 45 — cómo se lee el valor del mínimo (S-066) -----------------------------
    def test_45_como_se_lee_el_valor_del_minimo(self):
        """`0,5` (coma decimal), `"0.5"` (entre comillas), con BOM y con `\\r\\n` valen 0.5;
        `mucho` vale 0; un `estilo.md` sin encabezado vale 0."""
        cuatro = [golpe(19.7, pictograma="clock")] + [golpe(t, pictograma="")
                                                      for t in (20.4, 21.0, 21.6)]
        casos = [("---\r\npictogramas_min: 0,5\r\n---\r\n", "utf-8"),
                 ('---\npictogramas_min: "0.5"\n---\n', "utf-8"),
                 ("---\r\npictogramas_min: 0.5\r\n---\r\n", "utf-8-sig"),
                 ("---\npictogramas_min: 0.5\n---\n", "utf-8-sig")]
        for texto, encoding in casos:
            with self.subTest(texto=texto, encoding=encoding):
                self.escribir_estilo_md(texto, encoding=encoding)
                r = self.revisar(plan(cuatro, forma="lista"), estilo=self.estilo_g)
                self.assertEqual(r.returncode, 1, r.stdout)
                self.assertIn("(mínimo 2):", r.stdout)

        for texto in ("---\npictogramas_min: mucho\n---\n", "# sin encabezado\n"):
            with self.subTest(sin_minimo=texto):
                self.escribir_estilo_md(texto)
                r2 = self.revisar(plan(cuatro, forma="lista"), estilo=self.estilo_g)
                self.assertEqual(r2.returncode, 0, r2.stdout)

    # 46 — en modo normal el mínimo sale del estilo del kit (S-066) -------------
    def test_46_en_modo_normal_el_minimo_sale_del_estilo_del_kit(self):
        """El `estilo.md` que está en la carpeta que contiene a la del kit (el 5.º arg):
        con `pictogramas_min: 1` los cuatro golpes llevan dibujo."""
        self.escribir_estilo_md("---\npictogramas_min: 1\n---\n")
        cuatro = [golpe(19.7, pictograma="clock")] + [golpe(t, pictograma="")
                                                      for t in (20.4, 21.0, 21.6)]
        salida = self.tmp / "salida-min-normal"
        r, _ = self.correr(plan(cuatro, forma="lista"), salida=salida)
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertIn("momento 1 (g07): 1 de 4 golpes lleva pictograma (mínimo 4):", r.stderr)
        self.assertFalse(salida.exists())

        # los cuatro con dibujo pasan
        for go in cuatro[1:]:
            go["pictograma"] = "user"
        r2, salida2 = self.correr(plan(cuatro, forma="lista"),
                                  salida=self.tmp / "salida-min-normal-ok")
        self.assertEqual(r2.returncode, 0, r2.stderr)
        self.assertTrue((salida2 / "paquetes.json").is_file())

        # sin `estilo.md` al lado del kit, no hay mínimo
        (self.estilo_g / "estilo.md").unlink()
        cuatro[1]["pictograma"] = ""
        r3, salida3 = self.correr(plan(cuatro, forma="lista"), salida=self.tmp / "salida-sin-min")
        self.assertEqual(r3.returncode, 0, r3.stderr)
        self.assertTrue((salida3 / "paquetes.json").is_file())

    # 47 — `--revisar` dice de dónde salió el mínimo (S-066) -------------------
    def test_47_revisar_dice_de_donde_sale_el_minimo(self):
        """La primera línea de la salida: el valor y el archivo, o que el estilo no lo pide."""
        uno = plan([golpe(19.7, pictograma="clock")], forma="frase")
        self.escribir_estilo_md("---\npictogramas_min: 0.5\n---\n")
        r = self.revisar(uno, estilo=self.estilo_g)
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertEqual(r.stdout.splitlines()[0],
                         f"pictogramas_min 0.5 ({self.estilo_g / 'estilo.md'})")

        # sin `estilo.md` en esa carpeta
        r2 = self.revisar(uno, estilo=self.tmp / "no está")
        self.assertEqual(r2.returncode, 0, r2.stdout)
        self.assertEqual(r2.stdout.splitlines()[0], "pictogramas_min 0 (el estilo no lo pide)")

        # sin `--estilo`
        r3 = self.revisar(uno)
        self.assertEqual(r3.stdout.splitlines()[0], "pictogramas_min 0 (el estilo no lo pide)")

    # 48 — el movimiento del esqueleto (S-077) ---------------------------------
    def fundidos_largos(self, texto):
        """Los objetos de animación que SOLO tocan `opacity` con más de 0,07 s (S-077):
        una entrada o una salida nunca es solo opacidad."""
        malos = []
        for objeto in re.findall(r"\{([^{}]*)\}", texto):
            claves = {p.split(":")[0].strip() for p in objeto.split(",") if p.strip()}
            if "opacity" not in claves or claves - {"opacity", "duration", "ease"}:
                continue
            m = re.search(r"duration\s*:\s*([0-9.]+)", objeto)
            if m and float(m.group(1)) > 0.07:
                malos.append(objeto.strip())
        return malos

    def test_48_la_biblioteca_va_al_proyecto(self):
        """`estilo/vendor/resortes.js` igual byte a byte que la fuente del proyecto, y
        `index.html` y cada esqueleto lo cargan en la línea siguiente a la de GSAP."""
        r, salida = self.correr(vm([m1(), m2(), m3()]))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertTrue(RESORTES.is_file())
        self.assertEqual((salida / "estilo" / "vendor" / "resortes.js").read_bytes(),
                         RESORTES.read_bytes())

        for nombre in ("index.html", "compositions/g03.html", "compositions/g04.html"):
            lineas = (salida / nombre).read_text(encoding="utf-8").splitlines()
            i = next(k for k, l in enumerate(lineas) if "estilo/vendor/gsap.min.js" in l)
            self.assertEqual(lineas[i + 1].strip(),
                             '<script src="estilo/vendor/resortes.js"></script>', nombre)

    def test_49_entradas_de_base_de_cada_golpe(self):
        """Un golpe con texto o pictogramas lleva las dos líneas del ejemplo; uno sin
        pictograma ni texto, solo la primera. El comentario dice qué son las de base."""
        golpes = [golpe(19.7, texto="ESPERAR", pictograma="clock"),
                  golpe(20.65, texto="", pictograma="user"),
                  golpe(21.6, texto="", pictograma="")]
        r, salida = self.correr(plan(golpes, forma="frase"))
        self.assertEqual(r.returncode, 0, r.stderr)
        html = (salida / "compositions" / "g07.html").read_text(encoding="utf-8")
        self.assertIn('tl.fromTo(S + "#g07-g1", { opacity: 0 }, '
                      "{ opacity: 1, duration: 0.066 }, 0.2);", html)
        self.assertIn('tl.fromTo(S + "#g07-g1 > *", { y: 60 }, '
                      'Resortes.hacia("medio", { y: 0 }), 0.2);', html)
        self.assertIn('tl.fromTo(S + "#g07-g2", { opacity: 0 }, '
                      "{ opacity: 1, duration: 0.066 }, 1.15);", html)
        self.assertIn('tl.fromTo(S + "#g07-g2 > *", { y: 60 }, '
                      'Resortes.hacia("medio", { y: 0 }), 1.15);', html)
        self.assertIn('tl.fromTo(S + "#g07-g3", { opacity: 0 }, '
                      "{ opacity: 1, duration: 0.066 }, 2.1);", html)
        self.assertNotIn("#g07-g3 > *", html)
        self.assertIn("entradas de base", html)
        self.assertIn("nunca es solo opacidad", html)

    def test_50_ni_la_entrada_ni_la_salida_son_solo_opacidad(self):
        """En el esqueleto no queda ningún tween de solo opacidad de más de 0,07 s."""
        r, salida = self.correr(plan([golpe(19.7, texto="UNO", pictograma="clock"),
                                      golpe(20.65, texto="", pictograma="")], forma="frase"))
        self.assertEqual(r.returncode, 0, r.stderr)
        html = (salida / "compositions" / "g07.html").read_text(encoding="utf-8")
        self.assertEqual(self.fundidos_largos(html), [])

    def test_51_la_salida_de_base(self):
        """Las dos líneas del ejemplo: a 0,35 s del fin el contenedor baja y recién al final
        se apaga (ventana de 5,4 s: 5,05 y 5,25)."""
        r, salida = self.correr(plan([golpe(19.7, texto="", pictograma="clock")],
                                     forma="frase"))
        self.assertEqual(r.returncode, 0, r.stderr)
        html = (salida / "compositions" / "g07.html").read_text(encoding="utf-8")
        self.assertIn('tl.to(S + ".g07-golpe", { y: 80, duration: 0.25, '
                      'ease: "power2.in" }, 5.05);', html)
        self.assertIn('tl.to(S + ".g07-golpe", { opacity: 0, duration: 0.066 }, 5.25);',
                      html)

    def test_52_bysec_a_025(self):
        """`bySec` de cada golpe = `desde_s` + `t` + 0,25."""
        r, salida = self.correr(vm([m1(), m2(), m3()]))
        self.assertEqual(r.returncode, 0, r.stderr)
        paquetes = self.leer(salida, "paquetes.json")
        motion = self.leer(salida, "index.motion.json")
        esperado = [{"kind": "appearsBy", "selector": go["selector"],
                     "bySec": round(g["desde_s"] + go["t"] + 0.25, 3)}
                    for g in paquetes["graficos"] for go in g["golpes"]]
        self.assertEqual(motion["assertions"], esperado)
        self.assertEqual([a["bySec"] for a in motion["assertions"]], [11.75, 14.25, 18.75])

    def test_53_sin_la_fuente_de_la_biblioteca(self):
        """Ruta parchada a una que no existe: aviso, código 0 y el resto del proyecto
        armado. Se llama a `main` en el proceso para poder parchar la constante (S-077)."""
        import armar_graficos
        from unittest import mock
        falta = self.tmp / "no está" / "resortes.js"
        salida = self.tmp / "salida-sin-resortes"
        vm_path = self.tmp / "sin-resortes.json"
        vm_path.write_text(json.dumps(vm([m1(), m2(), m3()]), ensure_ascii=False),
                           encoding="utf-8")
        rostro_path = self.tmp / "rostro-sin-resortes.json"
        rostro_path.write_text('{"muestras": []}', encoding="utf-8")
        buf = io.StringIO()
        with mock.patch.object(armar_graficos, "RESORTES", falta):
            with contextlib.redirect_stdout(buf):
                codigo = armar_graficos.main(
                    [str(vm_path), str(self.cortes), str(rostro_path), str(self.estilo),
                     str(self.kit), str(salida), "--catalogo", str(self.catalogo)])
        self.assertEqual(codigo, 0, buf.getvalue())
        self.assertIn(f"AVISO sin resortes: falta {falta}", buf.getvalue())
        self.assertFalse((salida / "estilo" / "vendor" / "resortes.js").exists())
        self.assertTrue((salida / "index.html").is_file())
        self.assertTrue((salida / "compositions" / "g03.html").is_file())
        self.assertTrue((salida / "paquetes.json").is_file())

    def test_54_revisar_no_copia_la_biblioteca(self):
        """`--revisar` no escribe nada, tampoco `resortes.js`."""
        r = self.revisar(vm([m1(), m2(), m3()]))
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertEqual(list(self.tmp.rglob("resortes.js")), [])

    def test_55_dos_corridas_tambien_con_la_biblioteca(self):
        """Idempotencia: la segunda corrida deja los mismos bytes, esqueletos incluidos."""
        datos = vm([m1(), m2(), m3()])
        r1, salida = self.correr(datos)
        self.assertEqual(r1.returncode, 0, r1.stderr)
        nombres = ("index.html", "index.motion.json", "paquetes.json",
                   "compositions/g03.html", "compositions/g04.html",
                   "estilo/vendor/resortes.js")
        antes = {n: (salida / n).read_bytes() for n in nombres}
        r2, _ = self.correr(datos)
        self.assertEqual(r2.returncode, 0, r2.stderr)
        for n, contenido in antes.items():
            self.assertEqual((salida / n).read_bytes(), contenido, n)


if __name__ == "__main__":
    unittest.main()
