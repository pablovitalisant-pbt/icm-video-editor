"""Tests de armar_graficos.py (S-048): de los momentos visuales al proyecto HyperFrames.

Todo sintético: `cortes.json`, `rostro-persona.json`, el `style-system.json` y el kit del
estilo de gráficos se escriben en una carpeta temporal con espacios, tildes y ñ. Nada de
videos ni del estilo real.
"""

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
ARMAR = RAIZ / "armar_graficos.py"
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


def g_03(**cambios):
    # El primer golpe cae en la primera palabra de la ventana (regla S-054): la ventana
    # empieza en "tenías" (11.5 s) y el golpe es el suyo, así que su `t` relativo es 0,0.
    g = {"id": "g03", "idea": "antes solo había dos caminos", "forma": "bifurcacion",
         "contenido": ["una idea", "camino 1", "camino 2"],
         "golpes": [{"en": {"palabra": "tenías", "desde_s": 11.5}, "que": "aparece",
                     "texto": ""},
                    {"en": {"palabra": "aprendías", "desde_s": 14.0}, "que": "camino 1",
                     "texto": ""}]}
    g.update(cambios)
    return g


def g_04(**cambios):
    g = {"id": "g04", "idea": "hoy se cambia", "forma": "lista",
         "golpes": [{"en": 18.5, "que": "el cambio", "texto": ""}]}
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

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def correr(self, datos, rostro=None, kit=None, salida=None, iconos=None):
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

    def revisar(self, datos):
        """`--revisar <momentos> <cortes> <estilo>`: sin rostro, sin kit y sin escribir."""
        vm_path = self.tmp / "revisar.json"
        vm_path.write_text(json.dumps(datos, ensure_ascii=False, indent=2), encoding="utf-8")
        antes = sorted(str(p.relative_to(self.tmp)) for p in self.tmp.rglob("*"))
        r = subprocess.run([sys.executable, str(ARMAR), "--revisar", str(vm_path),
                            str(self.cortes), str(self.estilo)],
                           capture_output=True, text=True, encoding="utf-8", errors="replace")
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
                         [{"kind": "appearsBy", "selector": "#g03-g1", "bySec": 11.9},
                          {"kind": "appearsBy", "selector": "#g03-g2", "bySec": 14.4},
                          {"kind": "appearsBy", "selector": "#g04-g1", "bySec": 18.9}])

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
                         "texto": ""}]))]),
             None, "zzz"),
            ("se pisan", vm([m1(), m2(desde=17.0, hasta=20.0)]), None, "se pisa"),
            ("golpe fuera", vm([m1(grafico=g_03(
                golpes=[{"en": 19.0, "que": "x", "texto": ""}]))]), None, "fuera de la ventana"),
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
            golpes=[{"en": 11.9, "que": "aparece", "texto": ""}])), m2(), m3()]))
        self.assertEqual(r.returncode, 0, r.stderr)

        salida = self.tmp / "salida-golpe-tarde"
        r2, _ = self.correr(vm([m1(grafico=g_03(
            golpes=[{"en": 12.4, "que": "aparece", "texto": ""}])), m2(), m3()]),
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
            {"en": 11.5, "que": "aparece", "texto": ""},
            {"en": 16.5, "que": "cierre", "texto": ""}])),
            m2(), m3()]))
        self.assertEqual(r.returncode, 0, r.stderr)

        salida = self.tmp / "salida-ultimo-golpe-tarde"
        r2, _ = self.correr(vm([m1(grafico=g_03(golpes=[
            {"en": 11.5, "que": "aparece", "texto": ""},
            {"en": 16.8, "que": "cierre", "texto": ""}])),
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
            golpes=[{"en": 11.5, "que": "aparece", "texto": ""}]),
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
            {"en": 11.5, "que": "aparece", "texto": ""},
            {"en": {"palabra": "fin", "desde_s": 17.0}, "que": "cierre", "texto": ""}])),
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
            {"en": 11.5, "que": "aparece", "texto": ""},
            {"en": {"palabra": "fin", "desde_s": 17.0}, "que": "cierre", "texto": ""}])),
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
        uno = m1(grafico=g_03(golpes=[{"en": 11.5, "que": "aparece", "texto": ""},
                                      {"en": 17.5, "que": "cierre", "texto": ""}]))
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
            {"en": 11.5, "que": "aparece", "texto": ""},
            {"en": 17.2, "que": "cierre", "texto": ""}])),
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
            {"en": {"palabra": "tenías", "desde_s": 11.5}, "que": "aparece"}])),
            m2(), m3()]), salida=salida)
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertIn("momento 1 (g03) golpe 1: falta 'texto' (las palabras que se leen en "
                      'pantalla en ese golpe; "" si no muestra palabras)', r.stderr)
        self.assertFalse(salida.exists())

        r2, _ = self.correr(vm([m1(grafico=g_03(golpes=[
            {"en": {"palabra": "tenías", "desde_s": 11.5}, "que": "aparece", "texto": ""}])),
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
                                     "texto": "TU IDEA"}]}},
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
                         "golpes": [{"en": 18.5, "que": "empieza", "texto": ""},
                                    {"en": {"palabra": "idea", "desde_s": 22.98},
                                     "que": "llega", "texto": "TU IDEA"}]}},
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
                                     "texto": "PROGRAMADOR"}]}},
            m3()])
        r, _ = self.correr_palabras(ok, [("programador,", 20.3, 20.8)])
        self.assertEqual(r.returncode, 0, r.stderr)

        mal = vm([
            {"n": 1, "desde": 19.8, "hasta": 24.5, "funcion": "CONTEXTO",
             "texto_hablado": "programadores",
             "grafico": {"id": "g06", "idea": "quiénes", "forma": "rotulo",
                         "golpes": [{"en": 20.0, "que": "aparece",
                                     "texto": "PROGRAMADORES"}]}},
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
                         "golpes": [{"en": 20.0, "que": "aparece", "texto": "DOS"}]}},
            m3()])
        r, _ = self.correr_palabras(corta, [("dos", 21.0, 21.4)])
        self.assertEqual(r.returncode, 0, r.stderr)

        antes = vm([
            {"n": 1, "desde": 18.5, "hasta": 24.0, "funcion": "CONTEXTO",
             "texto_hablado": "cambios",
             "grafico": {"id": "g06", "idea": "cambios", "forma": "rotulo",
                         "golpes": [{"en": 18.5, "que": "empieza", "texto": ""},
                                    {"en": 21.0, "que": "aparece", "texto": "CAMBIOS"}]}},
            m3()])
        r2, _ = self.correr_palabras(antes, [("cambios", 19.5, 19.9)])
        self.assertEqual(r2.returncode, 0, r2.stderr)

        fuera = vm([
            {"n": 1, "desde": 19.8, "hasta": 22.0, "funcion": "CONTEXTO",
             "texto_hablado": "cambios",
             "grafico": {"id": "g06", "idea": "cambios", "forma": "rotulo",
                         "golpes": [{"en": 20.0, "que": "aparece", "texto": "CAMBIOS"}]}},
            m3()])
        r3, _ = self.correr_palabras(fuera, [("cambios", 25.0, 25.4)])
        self.assertEqual(r3.returncode, 0, r3.stderr)

    # 24 — `--revisar` en B06 (S-058) ----------------------------------------
    def test_24_revisar_no_escribe_y_dice_los_golpes(self):
        """Código 0 y los renglones de golpes con un plan bueno; con problemas, `FALLA`."""
        r = self.revisar(vm([m1(), m2(), m3()]))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("g03 11.500-18.000 s (6.500 s, 2 golpes)", r.stdout)
        self.assertIn('    11.50 s  "tenías"       —            ← aparece', r.stdout)
        self.assertIn("OK 2 gráficos", r.stdout)
        self.assertFalse((self.tmp / "salida").exists())

        malo = vm([m1(grafico=g_03(golpes=[
            {"en": 11.5, "que": "aparece"},
            {"en": 14.0, "que": "software", "texto": "SOFTWARE"}])), m2(), m3()])
        r2 = self.revisar(malo)
        self.assertEqual(r2.returncode, 1, r2.stdout)
        self.assertIn("falta 'texto'", r2.stdout)
        self.assertIn('muestra "SOFTWARE" a los 14.00 s y "software" se dice a 16.00 s: '
                      "entra 2.00 s antes", r2.stdout)
        self.assertIn("FALLA 2 problemas", r2.stdout)

    def test_25_paquetes_trae_el_texto_de_cada_golpe(self):
        r, salida = self.correr(vm([m1(grafico=g_03(golpes=[
            {"en": 11.5, "que": "aparece", "texto": "DOS CAMINOS"},
            {"en": 14.0, "que": "camino 1", "texto": ""}])), m2(), m3()]))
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


if __name__ == "__main__":
    unittest.main()
