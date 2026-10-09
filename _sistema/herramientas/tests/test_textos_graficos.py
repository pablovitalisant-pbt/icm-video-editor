"""Tests de textos_graficos.py (S-132): ningun texto de los graficos repite el subtitulo.

Arma `textos.json` y `subtitulos.json` sinteticos en una carpeta temporal (nunca material
real de Pablo) y corre `textos_graficos.main(args)`, que devuelve el codigo de salida. En la
fase de rojo el modulo todavia no existe: el import falla y todos los tests revientan.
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
    import textos_graficos
except Exception:                                        # en la fase de rojo todavia no esta
    textos_graficos = None


# --- piezas de la entrada -------------------------------------------------------------------

# El subtitulo del tramo del candidato: 57,7 a 58,9 s.
PALABRAS = [("cuando", 57.7, 58.0), ("salir", 58.0, 58.3), ("con", 58.3, 58.5),
            ("los", 58.5, 58.7), ("amigos", 58.7, 58.9)]


def palabras(items):
    return [{"texto": t, "desde_s": a, "hasta_s": b} for t, a, b in items]


def bloque(texto, desde, hasta, pals=None):
    return {"desde_s": desde, "hasta_s": hasta, "texto": texto,
            "palabras": palabras(PALABRAS if pals is None else pals)}


def subtitulos(bloques=None, activo=True):
    if bloques is None:
        bloques = [bloque("cuando salir con los amigos", 57.7, 58.9)]
    return {"activo": activo, "bloques": bloques}


def texto(t, desde, hasta, grafico=None):
    d = {"desde_s": desde, "hasta_s": hasta, "texto": t}
    if grafico:
        d["grafico"] = grafico
    return d


def textos(*items):
    return {"textos": list(items)}


def preparar(tj=None, sj=None, carpeta=None):
    """Escribe los JSON que se pidan y devuelve (textos.json, subtitulos.json, salida.json)."""
    carpeta = Path(carpeta) if carpeta else Path(tempfile.mkdtemp(prefix="textos graficos "))
    carpeta.mkdir(parents=True, exist_ok=True)
    pt, ps = carpeta / "textos.json", carpeta / "subtitulos.json"
    if tj is not None:
        pt.write_text(json.dumps(tj, ensure_ascii=False), encoding="utf-8")
    if sj is not None:
        ps.write_text(json.dumps(sj, ensure_ascii=False), encoding="utf-8")
    return pt, ps, carpeta / "salida.json"


def correr(args):
    """Corre la herramienta y devuelve (codigo, lo impreso)."""
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        codigo = textos_graficos.main([str(a) for a in args])
    return codigo, buf.getvalue()


def correr_caso(tj, sj, extra=(), carpeta=None):
    """Corre un caso completo y devuelve (codigo, impreso, salida.json)."""
    pt, ps, out = preparar(tj, sj, carpeta)
    codigo, impreso = correr([pt, ps, out, *extra])
    return codigo, impreso, out


def leer(ruta):
    return json.loads(Path(ruta).read_text(encoding="utf-8"))


def solo(dato):
    return dato["textos"][0]


class TestRepeticion(unittest.TestCase):

    def test_01_repite_todo(self):
        """`SALIR CON LOS AMIGOS` sobre `cuando salir con los amigos`: repite, comun 1,0, codigo 1."""
        tj = textos(texto("SALIR CON LOS AMIGOS", 57.8, 58.9, "g03"))
        codigo, impreso, sal = correr_caso(tj, subtitulos())
        self.assertEqual(codigo, 1, impreso)
        self.assertIn("REPITE", impreso)
        self.assertIn("OK 1 textos, 1 repiten", impreso)
        dato = leer(sal)
        x = solo(dato)
        self.assertTrue(x["repite"], x)
        self.assertAlmostEqual(x["comun"], 1.0, places=6)
        self.assertEqual(dato["repetidos"], 1)
        self.assertEqual(set(x["palabras_repetidas"]), {"salir", "amigos"})
        # el texto sale entero, con lo que traia
        self.assertEqual(x["texto"], "SALIR CON LOS AMIGOS")
        self.assertEqual(x["grafico"], "g03")
        self.assertAlmostEqual(x["desde_s"], 57.8, places=3)
        self.assertAlmostEqual(x["hasta_s"], 58.9, places=3)

    def test_02_otra_idea_no_repite(self):
        """`Tu tiempo libre tambien cuenta` en ese tramo: sin palabras en comun, codigo 0."""
        tj = textos(texto("Tu tiempo libre también cuenta", 57.8, 58.9))
        codigo, impreso, sal = correr_caso(tj, subtitulos())
        self.assertEqual(codigo, 0, impreso)
        self.assertIn("OK 1 textos, 0 repiten", impreso)
        self.assertNotIn("REPITE", impreso)
        x = solo(leer(sal))
        self.assertFalse(x["repite"], x)
        self.assertAlmostEqual(x["comun"], 0.0, places=6)
        self.assertEqual(x["palabras_repetidas"], [])

    def test_03_mayusculas_signos_y_tildes(self):
        """`AMIGOS!` y `Amígos` repiten; `año` y `ano` son palabras distintas."""
        for t in ("AMIGOS!", "Amígos", "amigos"):
            tj = textos(texto(t, 57.8, 58.9))
            codigo, impreso, _ = correr_caso(tj, subtitulos())
            self.assertEqual(codigo, 1, f"{t}: {impreso}")

        # la enie se conserva: `ano` no esta en el subtitulo, `año` si
        sj = subtitulos([bloque("el año pasado", 57.7, 58.9,
                                [("el", 57.7, 57.9), ("año", 57.9, 58.4),
                                 ("pasado", 58.4, 58.9)])])
        codigo, impreso, _ = correr_caso(textos(texto("ano", 57.8, 58.9)), sj)
        self.assertEqual(codigo, 0, impreso)
        codigo, impreso, _ = correr_caso(textos(texto("AÑO", 57.8, 58.9)), sj)
        self.assertEqual(codigo, 1, impreso)

    def test_04_fuera_del_margen(self):
        """El mismo texto 10 s despues: fuera del margen, no repite; con --margen 20 si."""
        tj = textos(texto("SALIR CON LOS AMIGOS", 67.8, 68.9))
        codigo, impreso, sal = correr_caso(tj, subtitulos())
        self.assertEqual(codigo, 0, impreso)
        self.assertFalse(solo(leer(sal))["repite"])

        codigo, impreso, sal = correr_caso(tj, subtitulos(), extra=["--margen", "20"])
        self.assertEqual(codigo, 1, impreso)
        self.assertTrue(solo(leer(sal))["repite"])

    def test_05_apagado(self):
        """`activo: false`: nada que comparar; repetidos 0 y codigo 0."""
        tj = textos(texto("SALIR CON LOS AMIGOS", 57.8, 58.9))
        codigo, impreso, sal = correr_caso(tj, subtitulos(activo=False))
        self.assertEqual(codigo, 0, impreso)
        self.assertIn("OK 1 textos, 0 repiten", impreso)
        self.assertNotIn("REPITE", impreso)
        dato = leer(sal)
        self.assertEqual(dato["repetidos"], 0)
        self.assertFalse(solo(dato)["repite"])
        self.assertAlmostEqual(solo(dato)["comun"], 0.0, places=6)

    def test_06_solo_palabras_vacias(self):
        """`de la` no tiene palabras con contenido: comun 0 y no repite."""
        tj = textos(texto("de la", 57.8, 58.9))
        codigo, impreso, sal = correr_caso(tj, subtitulos())
        self.assertEqual(codigo, 0, impreso)
        x = solo(leer(sal))
        self.assertAlmostEqual(x["comun"], 0.0, places=6)
        self.assertFalse(x["repite"], x)


class TestMaxComun(unittest.TestCase):

    def test_07_max_comun(self):
        """3 de 4 palabras con contenido (0,75): repite por defecto, no con --max_comun 0,8."""
        sj = subtitulos([bloque("cuando salir con los amigos tiempo", 57.7, 59.1,
                                PALABRAS + [("tiempo", 58.9, 59.1)])])
        tj = textos(texto("salir amigos tiempo libre", 57.8, 59.1))

        codigo, impreso, sal = correr_caso(tj, sj)
        self.assertEqual(codigo, 1, impreso)
        x = solo(leer(sal))
        self.assertAlmostEqual(x["comun"], 0.75, places=6)
        self.assertTrue(x["repite"])

        codigo, impreso, sal = correr_caso(tj, sj, extra=["--max_comun", "0.8"])
        self.assertEqual(codigo, 0, impreso)
        x = solo(leer(sal))
        self.assertAlmostEqual(x["comun"], 0.75, places=6)
        self.assertFalse(x["repite"])


class TestErrores(unittest.TestCase):

    def test_08_errores(self):
        """Tramo invertido, archivo que falta, JSON roto o texto sin campo: codigo 2."""
        out = Path(tempfile.mkdtemp(prefix="textos crudo ")) / "no.json"

        codigo, impreso, _ = correr_caso(
            textos(texto("algo", 58.9, 57.8)), subtitulos(), carpeta=out.parent)
        self.assertEqual(codigo, 2, impreso)
        self.assertNotIn("Traceback", impreso)

        # textos.json que no existe (carpeta nueva, sin escribirlo)
        vacia = Path(tempfile.mkdtemp(prefix="textos vacia "))
        _, ps, out2 = preparar(None, subtitulos(), vacia)
        codigo, impreso = correr([vacia / "textos.json", ps, out2])
        self.assertEqual(codigo, 2, impreso)

        # JSON roto
        pt = out.parent / "roto.json"
        pt.write_text("{no es json", encoding="utf-8")
        _, ps, out2 = preparar(None, subtitulos(), out.parent)
        codigo, impreso = correr([pt, ps, out2])
        self.assertEqual(codigo, 2, impreso)

        # texto sin `hasta_s`
        codigo, impreso, _ = correr_caso({"textos": [{"desde_s": 1.0, "texto": "hola"}]},
                                         subtitulos(), carpeta=out.parent)
        self.assertEqual(codigo, 2, impreso)


class TestRutas(unittest.TestCase):

    def test_09_ruta_con_espacio_tilde_y_enie(self):
        """Carpeta y salida con espacio, tilde y enie; dos corridas dan el mismo archivo."""
        carpeta = Path(tempfile.mkdtemp(prefix="textos ")) / "video ñandú á"
        tj = textos(texto("SALIR CON LOS AMIGOS", 57.8, 58.9))
        pt, ps, out = preparar(tj, subtitulos(), carpeta)
        out = carpeta / "textos gráficos salida.json"

        codigo, impreso = correr([pt, ps, out])
        self.assertEqual(codigo, 1, impreso)
        h1 = hashlib.sha256(out.read_bytes()).hexdigest()
        codigo, impreso = correr([pt, ps, out])
        self.assertEqual(codigo, 1, impreso)
        self.assertEqual(h1, hashlib.sha256(out.read_bytes()).hexdigest())


if __name__ == "__main__":
    unittest.main()
