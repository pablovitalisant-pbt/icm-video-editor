"""Tests de cortes_texto.py (S-161): los tiempos de un video sin voz, desde el texto en
pantalla (A-052). Clips sintéticos con FFmpeg (uno con audio, uno sin audio) en una carpeta
temporal con espacios, tildes y ñ. Nunca medios reales de Pablo.

Reglas del contrato: lectura = max(--min, caracteres / --cps); cada bloque dura su plano;
los golpes entran uno detrás del otro y el último se estira al fin del bloque; los tiempos
de montaje van en cuadros enteros de --fps; el plano conserva su `desde` en el clip.
"""

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
TOOL = RAIZ / "cortes_texto.py"
ARMAR = RAIZ / "armar_plan.py"
MOMENTOS = RAIZ / "momentos_graficos.py"
ESTILO = RAIZ.parents[1] / "estilos" / "edicion" / "servicios-digitales-pbt" / "style-system.json"

FPS = 30
CPS = 17
MINIMO = 5 / 6


def ffmpeg(args):
    r = subprocess.run(["ffmpeg", "-y", "-v", "error"] + args, capture_output=True,
                       text=True, encoding="utf-8", errors="replace")
    if r.returncode != 0:
        raise RuntimeError("ffmpeg falló: " + r.stderr)


def clip(ruta, segundos, audio):
    entradas = ["-f", "lavfi", "-i",
                "testsrc2=size=320x240:rate=30:duration=%.3f" % segundos]
    if audio:
        entradas += ["-f", "lavfi", "-i",
                     "sine=frequency=440:sample_rate=48000:duration=%.3f" % segundos]
        ffmpeg(entradas + ["-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac",
                           "-shortest", str(ruta)])
    else:
        ffmpeg(entradas + ["-c:v", "libx264", "-pix_fmt", "yuv420p", "-an", str(ruta)])


def bloque(n, clip_ruta, desde, hasta, golpes):
    return {"n": n, "funcion": "HOOK", "clip": str(clip_ruta), "desde": desde,
            "hasta": hasta, "golpes": [{"texto": t} for t in golpes]}


def lock(bloques, narracion="texto"):
    return {"narracion": narracion, "formato": "reel", "bloques": bloques}


class Base(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.dir = Path(tempfile.mkdtemp(prefix="cortes texto ñ á "))
        cls.con_audio = cls.dir / "clip con audio.mp4"
        cls.sin_audio = cls.dir / "clip sin audio.mp4"
        cls.corto = cls.dir / "clip corto.mp4"
        clip(cls.con_audio, 6.0, audio=True)
        clip(cls.sin_audio, 6.0, audio=False)
        clip(cls.corto, 2.0, audio=False)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.dir, ignore_errors=True)

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="salida ñ ", dir=self.dir))
        self.salida = self.tmp / "cortes.json"

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def correr(self, datos, extra=(), salida=None):
        script = self.tmp / "script-lock.json"
        script.write_text(json.dumps(datos, ensure_ascii=False, indent=2), encoding="utf-8")
        orden = [sys.executable, str(TOOL), str(script), str(salida or self.salida), *extra]
        return subprocess.run(orden, capture_output=True, text=True, encoding="utf-8",
                              errors="replace")

    def leer(self):
        return json.loads(self.salida.read_text(encoding="utf-8"))

    def en_rejilla(self, t):
        cuadros = t * FPS
        self.assertLess(abs(cuadros - round(cuadros)), 0.02,
                        f"{t} no cae en la rejilla de {FPS} fps")


class Tiempos(Base):

    def lock_dos_bloques(self):
        return lock([
            bloque(1, self.con_audio, 0.5, 5.0,
                   ["Piernas fuertes", "y mejor postura, sin gimnasio."]),
            bloque(2, self.sin_audio, 1.0, 4.0, ["Uno: equilibrio en passé"]),
        ])

    def test_1_segmentos_y_golpes(self):
        r = self.correr(self.lock_dos_bloques())
        self.assertEqual(r.returncode, 0, r.stderr)
        d = self.leer()
        self.assertEqual(d["narracion"], "texto")
        self.assertEqual(d["avisos"], [])

        s1, s2 = d["segmentos"]
        self.assertEqual((s1["archivo"], s1["raw_desde"], s1["raw_hasta"]),
                         (str(self.con_audio), 0.5, 5.0))
        self.assertEqual((s1["montaje_desde"], s1["montaje_hasta"]), (0.0, 4.5))
        self.assertEqual((s1["tramo"], s1["corte_antes"]), (1, "inicio"))
        self.assertEqual((s2["archivo"], s2["raw_desde"], s2["raw_hasta"]),
                         (str(self.sin_audio), 1.0, 4.0))
        self.assertEqual((s2["montaje_desde"], s2["montaje_hasta"]), (4.5, 7.5))
        self.assertEqual((s2["tramo"], s2["corte_antes"]), (2, "entre_tramos"))
        for s in d["segmentos"]:
            self.en_rejilla(s["montaje_desde"])
            self.en_rejilla(s["montaje_hasta"])

        g1, g2, g3 = d["golpes"]
        # 15 caracteres a 17 cps = 0,882 s → 27 cuadros (0,900 s, redondeo hacia arriba).
        self.assertEqual((g1["tramo"], g1["i"], g1["texto"], g1["caracteres"]),
                         (1, 1, "Piernas fuertes", 15))
        self.assertEqual((g1["montaje_desde"], g1["montaje_hasta"]), (0.0, 0.9))
        # 30 caracteres: no es el último golpe de su bloque, dura lo que se lee.
        self.assertEqual((g2["tramo"], g2["i"], g2["caracteres"]), (1, 2, 30))
        self.assertEqual(g2["montaje_desde"], 0.9)
        self.assertAlmostEqual(g2["montaje_hasta"], 4.5)
        # El último golpe del bloque 2 (uno solo) se estira a todo el plano.
        self.assertEqual((g3["tramo"], g3["i"], g3["caracteres"]), (2, 1, 24))
        self.assertEqual((g3["montaje_desde"], g3["montaje_hasta"]), (4.5, 7.5))
        for g in d["golpes"]:
            self.en_rejilla(g["montaje_desde"])
            self.en_rejilla(g["montaje_hasta"])

        palabras = d["palabras"]
        self.assertEqual(len(palabras), 11)
        postura = next(p for p in palabras if p["texto"] == "postura,")
        self.assertEqual((postura["tramo"], postura["golpe"]), (1, 2))
        self.assertEqual((postura["montaje_inicio"], postura["montaje_fin"]), (0.9, 4.5))
        self.assertEqual((postura["raw_inicio"], postura["raw_fin"]), (1.4, 5.0))
        # Todas las palabras de un golpe entran juntas.
        for p in palabras:
            golpe = d["golpes"][next(i for i, g in enumerate(d["golpes"])
                                     if g["tramo"] == p["tramo"] and g["i"] == p["golpe"])]
            self.assertEqual(p["montaje_inicio"], golpe["montaje_desde"])
            self.assertEqual(p["montaje_fin"], golpe["montaje_hasta"])

        resumen = d["resumen"]
        self.assertEqual((resumen["bloques"], resumen["golpes"], resumen["palabras"]),
                         (2, 3, 11))
        self.assertAlmostEqual(resumen["duracion_s"], 7.5)
        self.assertAlmostEqual(resumen["cps_max"], max(g["cps"] for g in d["golpes"]))
        self.assertAlmostEqual(resumen["cps_max"], 16.667, places=2)

        self.assertIn("OK", r.stdout)
        self.assertIn("2 bloques", r.stdout)
        self.assertIn("3 golpes", r.stdout)
        self.assertIn("7.5", r.stdout)

    def test_2_minimo_y_texto_largo(self):
        largo = "abcdefghijabcdefghijabcdefghijabcd"      # 34 caracteres = 2,0 s
        datos = lock([bloque(1, self.con_audio, 0.0, 5.0,
                             ["abc", largo, "final"])])
        r = self.correr(datos)
        self.assertEqual(r.returncode, 0, r.stderr)
        g1, g2, g3 = self.leer()["golpes"]
        # 3 caracteres: manda el mínimo, 5/6 s = 25 cuadros a 30 fps.
        self.assertEqual((g1["montaje_desde"], g1["montaje_hasta"]), (0.0, 0.833))
        # 34 caracteres a 17 cps = 2,0 s exactos.
        self.assertEqual(g2["montaje_desde"], 0.833)
        self.assertAlmostEqual(g2["montaje_hasta"], 2.833)
        self.assertAlmostEqual(g2["montaje_hasta"] - g2["montaje_desde"], 2.0, places=6)
        self.assertAlmostEqual(g2["cps"], CPS, places=2)
        # El último se queda hasta el fin del plano.
        self.assertAlmostEqual(g3["montaje_hasta"], 5.0)
        self.assertAlmostEqual(g3["montaje_hasta"], self.leer()["segmentos"][0]["montaje_hasta"])

    def test_7_cps_nunca_pasa_el_tope(self):
        # Largos tomados del material real: 46 y 24 caracteres. Con el borde redondeado
        # al cuadro más cercano la lectura se acorta y el cps pasa de 17 (medido 17,037
        # y 17,143): el borde de cada golpe va al cuadro siguiente, nunca para abajo.
        datos = lock([bloque(1, self.con_audio, 0.0, 6.0,
                             ["x" * 46, "y" * 24, "fin"])])
        r = self.correr(datos)
        self.assertEqual(r.returncode, 0, r.stderr)
        d = self.leer()
        for g in d["golpes"]:
            self.assertLessEqual(g["cps"], CPS + 1e-9,
                                 f"golpe {g['tramo']}.{g['i']} a {g['cps']} cps")
        g1, g2, _ = d["golpes"]
        # 46 caracteres = 2,706 s = 81,18 cuadros → 82 cuadros (2,733 s).
        self.assertEqual((g1["montaje_desde"], g1["montaje_hasta"]), (0.0, 2.733))
        self.assertGreaterEqual(g1["montaje_hasta"] - g1["montaje_desde"], 46 / CPS - 1e-9)
        # 24 caracteres = 1,412 s = 42,35 cuadros → 43 cuadros desde el borde anterior.
        self.assertEqual((g2["montaje_desde"], g2["montaje_hasta"]), (2.733, 4.167))
        self.assertGreaterEqual(g2["montaje_hasta"] - g2["montaje_desde"], 24 / CPS - 1e-9)
        for g in d["golpes"]:
            self.en_rejilla(g["montaje_desde"])
            self.en_rejilla(g["montaje_hasta"])

    def test_6_dos_veces_igual(self):
        datos = self.lock_dos_bloques()
        self.assertEqual(self.correr(datos).returncode, 0)
        primera = self.salida.read_bytes()
        self.assertEqual(self.correr(datos).returncode, 0)
        self.assertEqual(self.salida.read_bytes(), primera)


class Errores(Base):

    def assert_error(self, datos, extra=(), contiene=()):
        r = self.correr(datos, extra)
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertFalse(self.salida.exists(), "no se escribe la salida si hay error")
        for texto in contiene:
            self.assertIn(texto, r.stderr)
        return r

    def test_3_texto_que_no_cabe(self):
        relleno = "x" * 36
        datos = lock([bloque(1, self.con_audio, 0.0, 6.0, [relleno, relleno])])
        self.assert_error(datos, ["--cps", "10"], ["bloque 1", "7,2", "6,0"])

    def test_4a_narracion_distinta(self):
        datos = lock([bloque(1, self.con_audio, 0.0, 4.0, ["hola"])], narracion="voz")
        self.assert_error(datos, contiene=["narracion", "texto"])

    def test_4b_clip_que_no_existe(self):
        datos = lock([bloque(1, self.tmp / "no está.mp4", 0.0, 4.0, ["hola"])])
        self.assert_error(datos, contiene=["bloque 1", "no existe"])

    def test_4c_hasta_no_mayor_que_desde(self):
        datos = lock([bloque(1, self.con_audio, 4.0, 4.0, ["hola"])])
        self.assert_error(datos, contiene=["bloque 1"])

    def test_4d_hasta_pasado_del_clip(self):
        datos = lock([bloque(1, self.corto, 0.0, 2.5, ["hola"])])
        self.assert_error(datos, contiene=["bloque 1"])

    def test_4e_bloque_sin_golpes(self):
        datos = lock([bloque(1, self.con_audio, 0.0, 4.0, [])])
        self.assert_error(datos, contiene=["bloque 1"])

    def test_4f_golpe_con_texto_vacio(self):
        datos = lock([bloque(1, self.con_audio, 0.0, 4.0, ["hola", ""])])
        self.assert_error(datos, contiene=["bloque 1"])

    def test_4g_todos_los_errores_juntos(self):
        datos = lock([
            bloque(1, self.tmp / "no está.mp4", 0.0, 4.0, ["hola"]),
            bloque(2, self.con_audio, 4.0, 3.0, ["hola"]),
            bloque(3, self.con_audio, 0.0, 4.0, []),
        ])
        r = self.assert_error(datos, contiene=["bloque 1", "bloque 2", "bloque 3"])
        self.assertIn("no existe", r.stderr)


class Integracion(Base):

    def test_5_armar_plan_y_momentos_graficos(self):
        datos = lock([
            bloque(1, self.con_audio, 0.5, 5.0,
                   ["Piernas fuertes", "y mejor postura, sin gimnasio."]),
            bloque(2, self.sin_audio, 1.0, 4.0, ["Uno: equilibrio en passé"]),
        ])
        r = self.correr(datos)
        self.assertEqual(r.returncode, 0, r.stderr)
        cortes = self.leer()

        vm = {"video": "demo", "estilo": "servicios-digitales-pbt", "adelanto": -0.1,
              "formato": "reel",
              "video_archivo": "corte.mp4", "audio_archivo": "mezcla.wav",
              "encuadre": {"origen_y": 1.0,
                           "cortes": [{"en": {"palabra": "postura"}, "escala": 1.0}]},
              "fundido": False, "entrada_desenfoque": False,
              "momentos": [{"n": 1, "desde": {"palabra": "postura"},
                            "grafico": {"idea": "postura", "funcion_grafico": "refuerzo",
                                        "golpes": [{"en": {"palabra": "postura"},
                                                    "que": "aparece"}]}}]}
        ruta_vm = self.tmp / "visual-moments.json"
        ruta_vm.write_text(json.dumps(vm, ensure_ascii=False), encoding="utf-8")

        plan_dir = self.tmp / "plan"
        r = subprocess.run([sys.executable, str(ARMAR), str(ruta_vm), str(self.salida),
                            str(ESTILO), str(plan_dir)], capture_output=True, text=True,
                           encoding="utf-8", errors="replace")
        self.assertEqual(r.returncode, 0, r.stderr)
        plan = json.loads((plan_dir / "plan.json").read_text(encoding="utf-8"))
        postura = next(p for p in cortes["palabras"] if p["texto"] == "postura,")
        ancla = plan["encuadre"]["cortes"][0]["desde_s"]
        self.assertAlmostEqual(ancla, round(postura["montaje_inicio"] - 0.1, 3), places=3)

        r = subprocess.run([sys.executable, str(MOMENTOS), "--revisar", str(ruta_vm),
                            str(self.salida)], capture_output=True, text=True,
                           encoding="utf-8", errors="replace")
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)


if __name__ == "__main__":
    unittest.main()
