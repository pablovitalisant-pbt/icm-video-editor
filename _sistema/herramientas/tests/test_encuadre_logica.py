"""Tests de encuadre_logica.py (S-101): la propuesta de encuadre de una toma y la geometría
de sus ventanas, sin medios ni FFmpeg. Las tomas son diccionarios armados a mano, con las
mismas claves que deja la medición de `encuadres.py`.

Lo que estos tests fijan (lo que la sección de la herramienta no dice con nombre):
- `proponer(toma) -> {"modo", "persona", "motivo"}`; `persona` es un id (`p1`) o None.
- `ventanas(toma, modo, persona, ancho, alto, t=None)`, `modo` como lo devuelve `proponer`,
  `persona` el id encuadrado (None en `apilado` y `completo`); devuelve una lista de
  `{"x", "y", "w", "h", "destino": {"y", "h"}}` en px del raw.
- `ojos_lienzo(...)` y `se_sale(...)` con los mismos argumentos que `ventanas` sin `t`.
"""

import sys
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]     # _sistema/herramientas
sys.path.insert(0, str(RAIZ))

import encuadre_logica  # noqa: E402

ANCHO, ALTO = 1920, 1080


def persona(id_, x_p50, x_p05=None, x_p95=None, alto=300, ancho=200, ojos_y=200,
            boca_mov=None, x=None):
    """Una persona como la deja `seguir`, con lo que usa la geometría."""
    return {"id": id_, "presencia": 1.0, "x": x if x is not None else [[0.0, x_p50]],
            "x_p05": x_p50 if x_p05 is None else x_p05, "x_p50": x_p50,
            "x_p95": x_p50 if x_p95 is None else x_p95, "ancho_p50": ancho,
            "alto_p50": alto, "ojos_y_p50": ojos_y, "y0_p50": 100, "boca_mov": boca_mov}


def toma(personas, votos=None):
    return {"personas": personas, "votos": votos or {"ventanas": 0}}


def _que_sigue(t0=400, t1=1400, fps=10):
    """Una persona que cruza de `t0` a `t1` en 10 s, con su lista de x medida."""
    pasos = 10 * fps
    return persona("p1", (t0 + t1) // 2, x_p05=t0, x_p95=t1,
                   x=[[round(i / fps, 3), round(t0 + (t1 - t0) * i / pasos)] for i in range(pasos + 1)])


class TestProponer(unittest.TestCase):

    def test_sin_personas(self):
        self.assertEqual(encuadre_logica.proponer(toma([])),
                         {"modo": "completo", "persona": None, "motivo": "nadie en cuadro"})

    def test_una_persona(self):
        p = encuadre_logica.proponer(toma([persona("p1", 450)]))
        self.assertEqual(p["modo"], "una")
        self.assertEqual(p["persona"], "p1")
        self.assertEqual(p["motivo"], "una sola persona")

    def test_dos_personas_con_ganador(self):
        p = encuadre_logica.proponer(toma([persona("p1", 450), persona("p2", 1280)],
                                          {"p1": 6, "p2": 2, "ventanas": 8}))
        self.assertEqual((p["modo"], p["persona"]), ("habla", "p1"))
        self.assertEqual(p["motivo"], "p1 gana 6 de 8")

    def test_dos_personas_sin_ganador(self):
        # 4 de 8 no llega a 2/3: nadie gana, van apiladas.
        p = encuadre_logica.proponer(toma([persona("p1", 450), persona("p2", 1280)],
                                          {"p1": 4, "p2": 3, "ventanas": 8}))
        self.assertEqual((p["modo"], p["persona"]), ("apilado", None))
        self.assertEqual(p["motivo"], "sin ganador: 4 de 8")

    def test_una_sola_ventana_decide_la_boca(self):
        gana = encuadre_logica.proponer(toma([persona("p1", 450, boca_mov=0.09),
                                              persona("p2", 1280, boca_mov=0.05)],
                                             {"ventanas": 1}))
        self.assertEqual((gana["modo"], gana["persona"]), ("habla", "p1"))
        cerca = encuadre_logica.proponer(toma([persona("p1", 450, boca_mov=0.06),
                                               persona("p2", 1280, boca_mov=0.05)],
                                              {"ventanas": 1}))
        self.assertEqual((cerca["modo"], cerca["persona"]), ("apilado", None))

    def test_tres_personas_sin_ganador(self):
        p = encuadre_logica.proponer(toma([persona("p1", 300), persona("p2", 900),
                                           persona("p3", 1500)],
                                          {"p1": 3, "p2": 2, "p3": 1, "ventanas": 8}))
        self.assertEqual((p["modo"], p["persona"]), ("apilado", None))


class TestVentanasUna(unittest.TestCase):

    def test_quieta_centrada_y_recortada_al_raw(self):
        # w siempre hacia abajo (607 con 1080): la ventana no pasa de 9:16.
        for x_p50, esperado in ((450, 146), (60, 0), (1900, 1313)):
            with self.subTest(x_p50=x_p50):
                v = encuadre_logica.ventanas(toma([persona("p1", x_p50)]), "una", "p1",
                                             ANCHO, ALTO)
                self.assertEqual(len(v), 1)
                self.assertEqual((v[0]["w"], v[0]["h"]), (607, 1080))
                self.assertEqual((v[0]["x"], v[0]["y"]), (esperado, 0))
                self.assertEqual(v[0]["destino"], {"y": 0, "h": 1920})

    def test_sigue_a_la_persona(self):
        t_ = toma([_que_sigue()])
        inicio = encuadre_logica.ventanas(t_, "una", "p1", ANCHO, ALTO, t=0)[0]
        fin = encuadre_logica.ventanas(t_, "una", "p1", ANCHO, ALTO, t=10)[0]
        self.assertNotEqual(inicio["x"], fin["x"])
        for v in (encuadre_logica.ventanas(t_, "una", "p1", ANCHO, ALTO)[0], inicio, fin):
            self.assertGreaterEqual(v["x"], 0)
            self.assertLessEqual(v["x"], ANCHO - 607)


class TestVentanasApilado(unittest.TestCase):

    def test_dos_personas_una_banda_cada_una(self):
        t_ = toma([persona("p1", 450, ojos_y=300), persona("p2", 1280, ojos_y=380)])
        v = encuadre_logica.ventanas(t_, "apilado", None, ANCHO, ALTO)
        self.assertEqual(len(v), 2)
        self.assertEqual([w["destino"] for w in v],
                         [{"y": 0, "h": 960}, {"y": 960, "h": 960}])
        self.assertEqual([(w["h"], w["w"]) for w in v], [(780, 878), (780, 878)])
        self.assertEqual([w["x"] for w in v], [11, 841])
        self.assertEqual([w["y"] for w in v], [0, 68])   # ojos al 40 % de 780: 300 y 380 − 312
        for w in v:
            self.assertGreaterEqual(w["x"], 0)
            self.assertLessEqual(w["x"] + w["w"], ANCHO)
            self.assertGreaterEqual(w["y"], 0)
            self.assertLessEqual(w["y"] + w["h"], ALTO)

    def test_tres_personas_tres_bandas(self):
        t_ = toma([persona("p1", 300), persona("p2", 900), persona("p3", 1500)])
        v = encuadre_logica.ventanas(t_, "apilado", None, ANCHO, ALTO)
        self.assertEqual(len(v), 3)
        self.assertEqual([w["destino"] for w in v],
                         [{"y": 0, "h": 640}, {"y": 640, "h": 640}, {"y": 1280, "h": 640}])


class TestVentanasCompleto(unittest.TestCase):

    def test_el_raw_entero_centrado_en_el_lienzo(self):
        v = encuadre_logica.ventanas(toma([persona("p1", 450)]), "completo", None, ANCHO, ALTO)
        self.assertEqual(v, [{"x": 0, "y": 0, "w": ANCHO, "h": ALTO,
                              "destino": {"y": 656, "h": 608}}])


class TestOjosLienzo(unittest.TestCase):

    def test_una_lleva_los_ojos_al_lienzo(self):
        t_ = toma([persona("p1", 450, ojos_y=200)])
        self.assertAlmostEqual(encuadre_logica.ojos_lienzo(t_, "una", "p1", ANCHO, ALTO),
                               200 * 1920 / 1080, places=3)

    def test_completo_no_tiene_ojos(self):
        self.assertIsNone(encuadre_logica.ojos_lienzo(toma([persona("p1", 450)]), "completo",
                                                      None, ANCHO, ALTO))


def _quieta_con_suelto(suelto):
    """Una persona centrada en 1050 (ventana fija) y, si se pide, un cuadro suelto en 1500."""
    x = [[round(i / 10, 3), 1050] for i in range(30)]
    if suelto:
        x[-1] = [2.9, 1500]
    return persona("p1", 1050, x_p05=1000, x_p95=1100, ancho=200, x=x)


class TestSeSale(unittest.TestCase):

    def test_cuadro_suelto_fuera_de_la_ventana_fija(self):
        self.assertTrue(encuadre_logica.se_sale(toma([_quieta_con_suelto(True)]), "una", "p1",
                                                ANCHO, ALTO))
        self.assertFalse(encuadre_logica.se_sale(toma([_quieta_con_suelto(False)]), "una", "p1",
                                                 ANCHO, ALTO))

    def test_quien_sigue_no_se_sale(self):
        self.assertFalse(encuadre_logica.se_sale(toma([_que_sigue()]), "una", "p1", ANCHO, ALTO))

    def test_apilado_y_completo_nunca_se_salen(self):
        t_ = toma([persona("p1", 450), persona("p2", 1280)])
        self.assertFalse(encuadre_logica.se_sale(t_, "apilado", None, ANCHO, ALTO))
        self.assertFalse(encuadre_logica.se_sale(t_, "completo", None, ANCHO, ALTO))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    unittest.main()
