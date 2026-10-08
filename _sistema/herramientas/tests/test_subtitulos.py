"""Tests de subtitulos.py (S-114): los bloques de subtitulos de un video, con sus tiempos.

Arma `cortes.json` y `style-system.json` en una carpeta temporal (nunca material real de
Pablo) y corre `subtitulos.main(argv)`, que devuelve el codigo de salida. En la fase de rojo
el modulo todavia no existe: el import falla y todos los tests revientan.
"""

import contextlib
import hashlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]              # _sistema/herramientas
sys.path.insert(0, str(RAIZ))
try:
    import subtitulos
except Exception:                                        # en la fase de rojo todavia no esta
    subtitulos = None


# --- piezas de la entrada -------------------------------------------------------------------

def pal(texto, ini, fin):
    return {"texto": texto, "montaje_inicio": ini, "montaje_fin": fin}


def cortes(palabras, hasta=100.0):
    return {"segmentos": [{"montaje_desde": 0.0, "montaje_hasta": hasta}],
            "palabras": palabras}


def estilo(sub=None, formato="reel"):
    fmt = {} if sub is None else {"subtitulos": sub}
    return {"formatos": {formato: fmt}}


def secuencia(n, dur=0.2, hueco=0.05):
    """n palabras de `dur` s, separadas por `hueco` s: la pausa queda bajo el corte."""
    return [pal(f"w{j}", (dur + hueco) * j, dur + (dur + hueco) * j) for j in range(n)]


def correr(cj, ej, formato="reel", salida=None, aislar=None, resaltar=None):
    """Corre la herramienta y devuelve (codigo, lo impreso, ruta de la salida)."""
    carpeta = Path(tempfile.mkdtemp(prefix="subtitulos "))
    pc = carpeta / "cortes.json"
    pe = carpeta / "style-system.json"
    pc.write_text(json.dumps(cj, ensure_ascii=False), encoding="utf-8")
    pe.write_text(json.dumps(ej, ensure_ascii=False), encoding="utf-8")
    ps = Path(salida) if salida else carpeta / "subtitulos.json"
    args = [str(pc), str(pe), formato, str(ps)]
    if aislar is not None:
        args += ["--aislar", aislar]
    if resaltar is not None:
        args += ["--resaltar", resaltar]
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        codigo = subtitulos.main(args)
    return codigo, buf.getvalue(), ps


def leer(ruta):
    return json.loads(Path(ruta).read_text(encoding="utf-8"))


def bloques_de(dato):
    return dato["bloques"]


class TestBloques(unittest.TestCase):

    def test_01_lleno_sin_pausas(self):
        """Siete palabras seguidas, tope 3: bloques de 3, 3 y 1; el ultimo fin + 0,3."""
        codigo, texto, sal = correr(cortes(secuencia(7)), estilo({"palabras_max": 3}))
        self.assertEqual(codigo, 0, texto)
        b = bloques_de(leer(sal))
        self.assertEqual([len(x["palabras"]) for x in b], [3, 3, 1])
        self.assertAlmostEqual(b[0]["desde_s"], 0.0, places=3)
        self.assertAlmostEqual(b[0]["hasta_s"], b[1]["desde_s"], places=3)
        self.assertAlmostEqual(b[1]["hasta_s"], b[2]["desde_s"], places=3)
        self.assertAlmostEqual(b[2]["desde_s"], 1.5, places=3)
        self.assertAlmostEqual(b[2]["hasta_s"], 1.7 + 0.3, places=3)

    def test_02_pausa_larga_corta_el_bloque(self):
        """0,5 s entre dos palabras: corte ahi; el bloque de antes fin + sostener."""
        codigo, texto, sal = correr(
            cortes([pal("uno", 0.0, 0.4), pal("dos", 0.9, 1.1)]), estilo({}))
        self.assertEqual(codigo, 0, texto)
        b = bloques_de(leer(sal))
        self.assertEqual(len(b), 2)
        self.assertAlmostEqual(b[0]["hasta_s"], 0.4 + 0.3, places=3)
        self.assertAlmostEqual(b[1]["desde_s"], 0.9, places=3)
        self.assertAlmostEqual(b[1]["hasta_s"], 1.1 + 0.3, places=3)

    def test_03_punto_corta(self):
        """La palabra anterior termina en '.': la siguiente empieza bloque."""
        codigo, texto, sal = correr(
            cortes([pal("Hola.", 0.0, 0.3), pal("mundo", 0.35, 0.65)]), estilo({}))
        self.assertEqual(codigo, 0, texto)
        b = bloques_de(leer(sal))
        self.assertEqual([x["texto"] for x in b], ["Hola.", "mundo"])

    def test_04_caracteres_max(self):
        """Tres palabras de 10 letras no entran juntas; una de 30 va sola."""
        codigo, texto, sal = correr(
            cortes([pal("a" * 10, 0.0, 0.2), pal("b" * 10, 0.25, 0.45),
                    pal("c" * 10, 0.5, 0.7)]), estilo({}))
        self.assertEqual(codigo, 0, texto)
        self.assertEqual([len(x["palabras"]) for x in bloques_de(leer(sal))], [2, 1])

        codigo, texto, sal = correr(
            cortes([pal("x" * 30, 0.0, 0.2), pal("corta", 0.25, 0.45)]), estilo({}))
        self.assertEqual(codigo, 0, texto)
        b = bloques_de(leer(sal))
        self.assertEqual(len(b), 2)
        self.assertEqual(b[0]["texto"], "x" * 30)

    def test_05_aislar(self):
        """--aislar 3: la palabra 3 va sola y la 4 empieza bloque."""
        codigo, texto, sal = correr(cortes(secuencia(8)), estilo({"palabras_max": 3}),
                                    aislar="3")
        self.assertEqual(codigo, 0, texto)
        b = bloques_de(leer(sal))
        self.assertEqual([len(x["palabras"]) for x in b], [3, 1, 3, 1])
        self.assertEqual([p["i"] for p in b[1]["palabras"]], [3])
        self.assertEqual(b[2]["palabras"][0]["i"], 4)

    def test_06_mayusculas_y_puntuacion(self):
        """mayusculas + quitar_puntuacion: 'hola,' queda 'hola', '¿Sí?' queda igual."""
        codigo, texto, sal = correr(
            cortes([pal("hola,", 0.0, 0.2), pal("mundo", 0.25, 0.45),
                    pal("¿Sí?", 0.5, 0.7)]),
            estilo({"mayusculas": True, "quitar_puntuacion": True}))
        self.assertEqual(codigo, 0, texto)
        b = bloques_de(leer(sal))
        self.assertEqual(len(b), 1)
        self.assertEqual(b[0]["texto"], "HOLA MUNDO ¿SÍ?")
        self.assertEqual([p["texto"] for p in b[0]["palabras"]], ["HOLA", "MUNDO", "¿SÍ?"])

    def test_07_apagado(self):
        """activo: false -> sin bloques y 'OK sin subtitulos'."""
        codigo, texto, sal = correr(cortes(secuencia(4)), estilo({"activo": False,
                                                                  "palabras_max": 3}))
        self.assertEqual(codigo, 0, texto)
        self.assertIn("OK sin subtítulos", texto)
        dato = leer(sal)
        self.assertEqual(dato["bloques"], [])
        self.assertFalse(dato["activo"])


class TestSalida(unittest.TestCase):

    def test_08_estilo_copiado(self):
        """Las claves extra salen enteras en 'estilo'; sin subtitulos -> defaults y {}."""
        sub = {"palabras_max": 2, "letra_px": 62, "color": "#fff8f0"}
        codigo, texto, sal = correr(cortes(secuencia(3)), estilo(sub))
        self.assertEqual(codigo, 0, texto)
        dato = leer(sal)
        self.assertEqual(dato["estilo"], sub)
        self.assertEqual(len(dato["bloques"]), 2)

        # formato sin 'subtitulos': valores por defecto (tope 3) y estilo vacio
        codigo, texto, sal = correr(cortes(secuencia(4)), estilo(None))
        self.assertEqual(codigo, 0, texto)
        dato = leer(sal)
        self.assertEqual(dato["estilo"], {})
        self.assertEqual([len(x["palabras"]) for x in dato["bloques"]], [3, 1])

    def test_09_errores(self):
        """Palabra sin montaje_inicio se salta; formato inexistente o aislar invalido: 2."""
        codigo, texto, sal = correr(
            cortes([pal("uno", 0.0, 0.2), {"texto": "fantasma"}, pal("dos", 0.5, 0.7)]),
            estilo({}))
        self.assertEqual(codigo, 0, texto)
        b = bloques_de(leer(sal))
        self.assertEqual(sorted(p["i"] for x in b for p in x["palabras"]), [0, 2])

        sal2 = Path(tempfile.mkdtemp(prefix="subtitulos crudo ")) / "no.json"
        codigo, texto, _ = correr(cortes(secuencia(2)), estilo({}), formato="otro",
                                  salida=sal2)
        self.assertEqual(codigo, 2, texto)
        self.assertFalse(sal2.exists())

        codigo, texto, _ = correr(cortes(secuencia(2)), estilo({}), aislar="99",
                                  salida=sal2)
        self.assertEqual(codigo, 2, texto)
        self.assertFalse(sal2.exists())

    def test_10_rutas_e_idempotencia(self):
        """Dos corridas -> archivos identicos; ruta con espacio, tilde y enie."""
        carpeta = Path(tempfile.mkdtemp(prefix="subtitulos ")) / "video ñandú á"
        carpeta.mkdir()
        cj = cortes(secuencia(6), hasta=8.0)
        sal = carpeta / "subtítulos salida.json"
        c1, t1, _ = correr(cj, estilo({"palabras_max": 3}), salida=sal)
        self.assertEqual(c1, 0, t1)
        h1 = hashlib.sha256(sal.read_bytes()).hexdigest()
        c2, t2, _ = correr(cj, estilo({"palabras_max": 3}), salida=sal)
        self.assertEqual(c2, 0, t2)
        h2 = hashlib.sha256(sal.read_bytes()).hexdigest()
        self.assertEqual(h1, h2)
        self.assertTrue(t1.startswith("OK "), t1)


class TestResaltar(unittest.TestCase):

    def test_11_fuertes_marcadas(self):
        """--resaltar 1,4: solo esas dos palabras llevan 'fuerte': true."""
        cj = cortes(secuencia(7))
        c0, t0, s0 = correr(cj, estilo({"palabras_max": 3}))
        self.assertEqual(c0, 0, t0)
        c1, t1, s1 = correr(cj, estilo({"palabras_max": 3}), resaltar="1,4")
        self.assertEqual(c1, 0, t1)
        b = bloques_de(leer(s1))
        fuertes = [p["i"] for x in b for p in x["palabras"] if p.get("fuerte")]
        self.assertEqual(sorted(fuertes), [1, 4])
        con_clave = [p["i"] for x in b for p in x["palabras"] if "fuerte" in p]
        self.assertEqual(sorted(con_clave), [1, 4])
        self.assertTrue(all(p["fuerte"] is True for x in b for p in x["palabras"]
                            if "fuerte" in p))
        # los bloques son los mismos que sin --resaltar
        sin = bloques_de(leer(s0))
        self.assertEqual([len(x["palabras"]) for x in b], [len(x["palabras"]) for x in sin])
        self.assertEqual([x["texto"] for x in b], [x["texto"] for x in sin])
        self.assertIn("2 fuertes", t1)

    def test_12_sin_resaltar_igual(self):
        """Sin --resaltar no aparece la clave 'fuerte' y no se menciona en la consola."""
        c, t, s = correr(cortes(secuencia(6)), estilo({"palabras_max": 3}))
        self.assertEqual(c, 0, t)
        self.assertNotIn('"fuerte"', s.read_text(encoding="utf-8"))
        self.assertNotIn("fuertes", t)
        claves = {k for x in bloques_de(leer(s)) for p in x["palabras"] for k in p}
        self.assertEqual(claves, {"i", "texto", "desde_s", "hasta_s"})

    def test_13_indices_invalidos(self):
        """Índice inexistente o de una palabra saltada: código 2 y sin archivo."""
        sal = Path(tempfile.mkdtemp(prefix="subtitulos crudo ")) / "no.json"
        c, t, _ = correr(cortes(secuencia(4)), estilo({}), resaltar="99", salida=sal)
        self.assertEqual(c, 2, t)
        self.assertFalse(sal.exists())

        cj = cortes([pal("uno", 0.0, 0.2), {"texto": "fantasma"}, pal("dos", 0.5, 0.7)])
        c, t, _ = correr(cj, estilo({}), resaltar="1", salida=sal)
        self.assertEqual(c, 2, t)
        self.assertFalse(sal.exists())

        # repetidos se aceptan una vez
        c, t, s = correr(cortes(secuencia(4)), estilo({}), resaltar="0,0,2")
        self.assertEqual(c, 0, t)
        fuertes = [p["i"] for x in bloques_de(leer(s)) for p in x["palabras"] if p.get("fuerte")]
        self.assertEqual(sorted(fuertes), [0, 2])
        self.assertIn("2 fuertes", t)

    def test_14_resaltar_y_aislar(self):
        """--resaltar 2 --aislar 2: la palabra va sola y fuerte."""
        c, t, s = correr(cortes(secuencia(8)), estilo({"palabras_max": 3}),
                         aislar="2", resaltar="2")
        self.assertEqual(c, 0, t)
        b = bloques_de(leer(s))
        solo = [x for x in b if [p["i"] for p in x["palabras"]] == [2]]
        self.assertEqual(len(solo), 1)
        self.assertTrue(solo[0]["palabras"][0]["fuerte"])


if __name__ == "__main__":
    unittest.main()
