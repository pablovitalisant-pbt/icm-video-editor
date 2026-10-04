"""Tests de critica.py (S-075). Todo con archivos escritos en una carpeta temporal con
espacio, tilde y ñ: nunca material real de Pablo.

critica.json y metricas.json son de forma fija; el script no opina sobre la crítica, solo
comprueba que esté bien hecha y da el veredicto. Cada test de error exige, además del
código 2, el texto que nombra qué falta: si el script no existiera, el error de Python
tampoco trae ese texto (y no alcanza con mirar el código de salida).
"""

import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
SCRIPT = RAIZ / "critica.py"

CRITERIOS = ["idea", "legibilidad", "movimiento", "ritmo", "look",
             "sincronia", "composicion", "terminacion"]
EVID = "g03, 13,4 s (r1/g03-g2.jpg): se entiende sin leer"


def notas(**cambios):
    """Los ocho criterios en 8, con los cambios pedidos (un entero o el par completo)."""
    d = {c: {"nota": 8, "evidencia": EVID} for c in CRITERIOS}
    for c, v in cambios.items():
        d[c] = v if isinstance(v, dict) else {"nota": v, "evidencia": EVID}
    return d


def vuelta(n, revisado, notas_=None, problemas=(), arreglos=()):
    return {"n": n, "revisado": revisado, "notas": notas_ if notas_ is not None else notas(),
            "problemas": list(problemas), "arreglos": list(arreglos)}


def problema(grafico="g07", t=36.6, que="el segundo golpe se lee medio segundo tarde",
             causa="su entrada empieza 0,4 s después de su segundo"):
    return {"grafico": grafico, "t": t, "que": que, "causa": causa}


def arreglo(problema_n=1, que="se adelantó la entrada del golpe", comprobado="r2/g07-g2.jpg"):
    return {"problema": problema_n, "que": que, "comprobado": comprobado}


def hallazgo(grafico="g03", golpe=2, tipo="fundido", grave=True,
             mensaje="la entrada es solo opacidad"):
    return {"grafico": grafico, "golpe": golpe, "tipo": tipo, "grave": grave,
            "mensaje": mensaje}


def _huella(carpeta):
    """(ruta, tamaño, sha1) de cada archivo, para comprobar que nada se escribió."""
    datos = []
    for p in sorted(carpeta.rglob("*")):
        if p.is_file():
            datos.append((p.relative_to(carpeta).as_posix(), p.stat().st_size,
                          hashlib.sha1(p.read_bytes()).hexdigest()))
    return datos


class Base(unittest.TestCase):

    def setUp(self):
        self.dir = Path(tempfile.mkdtemp(prefix="critica ~ ñ "))

    def caso(self, vueltas, hallazgos=None, carpeta=None, nombre="critica.json"):
        """Escribe las carpetas `revisado` con su metricas.json y el critica.json."""
        carpeta = Path(carpeta) if carpeta is not None else self.dir
        carpeta.mkdir(parents=True, exist_ok=True)
        for v in vueltas:
            rev = carpeta / v["revisado"]
            rev.mkdir(parents=True, exist_ok=True)
            (rev / "metricas.json").write_text(
                json.dumps({"hallazgos": (hallazgos or {}).get(v["revisado"], [])},
                           ensure_ascii=False), encoding="utf-8")
        ruta = carpeta / nombre
        ruta.write_text(json.dumps({"video": "mi-video", "vueltas": vueltas},
                                   ensure_ascii=False), encoding="utf-8")
        return ruta

    def toque(self, *rutas):
        """Archivos de verdad donde la crítica dice que comprobó un arreglo."""
        for r in rutas:
            p = self.dir / r
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_bytes(b"cuadro")

    def corre(self, ruta, *extra):
        r = subprocess.run([sys.executable, str(SCRIPT), str(ruta), *extra],
                           capture_output=True, text=True, encoding="utf-8",
                           errors="replace")
        return r, (r.stdout or "") + (r.stderr or "")

    def falla_forma(self, ruta, trozo, *extra):
        """Código 2 y el mensaje que nombra qué falta (no el error de un script ausente)."""
        r, out = self.corre(ruta, *extra)
        self.assertEqual(r.returncode, 2, out)
        self.assertIn(trozo, out.lower(), out)
        self.assertNotIn("Traceback", out, out)
        return out


class TestCritica(Base):

    def test_01_humo_tres_vueltas_sigue(self):
        vueltas = [vuelta(1, "r1"), vuelta(2, "r2"), vuelta(3, "r3")]
        ruta = self.caso(vueltas)
        r, out = self.corre(ruta)
        self.assertEqual(r.returncode, 0, out)
        self.assertIn("SIGUE", out)
        for v in vueltas:                      # la tabla: una línea por vuelta
            self.assertIn(f"vuelta {v['n']}", out.lower(), out)

    def test_02_una_vuelta_pide_otra(self):
        ruta = self.caso([vuelta(1, "r1")])
        r, out = self.corre(ruta)
        self.assertEqual(r.returncode, 1, out)
        self.assertIn("OTRA VUELTA: van 1 de 3 vueltas", out)

    def test_03_tres_vueltas_con_un_siete(self):
        vueltas = [vuelta(1, "r1"), vuelta(2, "r2"),
                   vuelta(3, "r3", notas(ritmo=7), problemas=[problema()])]
        r, out = self.corre(self.caso(vueltas))
        self.assertEqual(r.returncode, 1, out)
        self.assertIn("OTRA VUELTA", out)
        self.assertIn("ritmo", out)
        self.assertIn("7", out)
        self.assertNotIn("TOPE", out)

    def test_04_cinco_vueltas_tope(self):
        vueltas = [vuelta(i, f"r{i}") for i in (1, 2, 3, 4)]
        vueltas.append(vuelta(5, "r5", notas(ritmo=7), problemas=[problema()]))
        r, out = self.corre(self.caso(vueltas))
        self.assertEqual(r.returncode, 0, out)
        self.assertIn("TOPE", out)
        self.assertIn("ritmo", out)
        self.assertIn("parada de revisión", out)

    def test_05_error_1_sin_critica(self):
        # No existe.
        self.falla_forma(self.dir / "no-esta.json", "no existe")
        # No es JSON.
        roto = self.dir / "critica.json"
        roto.write_text('{"video": "mi-video", "vueltas": [', encoding="utf-8")
        self.falla_forma(roto, "json")
        # JSON sin vueltas.
        vacio = self.dir / "vacio.json"
        vacio.write_text('{"video": "mi-video", "vueltas": []}', encoding="utf-8")
        self.falla_forma(vacio, "vueltas")

    def test_06_error_2_vueltas_salteadas(self):
        ruta = self.caso([vuelta(1, "r1"), vuelta(3, "r3")])
        self.falla_forma(ruta, "sin saltos")

    def test_07_error_3_criterios_y_evidencia(self):
        with self.subTest(caso="falta un criterio"):
            n = notas()
            del n["look"]
            self.falla_forma(self.caso([vuelta(1, "r1", n)]), "look")
        with self.subTest(caso="sobra un criterio"):
            n = notas()
            n["brillo"] = {"nota": 8, "evidencia": EVID}
            self.falla_forma(self.caso([vuelta(1, "r1", n)]), "brillo")
        with self.subTest(caso="nota fuera de 1 a 10"):
            self.falla_forma(self.caso([vuelta(1, "r1", notas(ritmo=11))]), "ritmo")
        with self.subTest(caso="nota no entera"):
            malo = {"nota": "ocho", "evidencia": EVID}
            self.falla_forma(self.caso([vuelta(1, "r1", notas(ritmo=malo))]), "ritmo")
        with self.subTest(caso="evidencia corta"):
            corta = {"nota": 8, "evidencia": "g03, 13,4 s"}
            self.falla_forma(self.caso([vuelta(1, "r1", notas(look=corta))]), "look")
        with self.subTest(caso="evidencia sin donde se ve"):
            ciega = {"nota": 8, "evidencia": "se ve bien en general, todo correcto"}
            self.falla_forma(self.caso([vuelta(1, "r1", notas(look=ciega))]), "look")

    def test_08_error_4_revisado(self):
        with self.subTest(caso="carpeta revisado ausente"):
            ruta = self.caso([vuelta(1, "r1")])
            for sobra in (self.dir / "r1").glob("*"):
                sobra.unlink()
            (self.dir / "r1").rmdir()
            self.falla_forma(ruta, "revisado")
        with self.subTest(caso="metricas sin hallazgos"):
            ruta = self.caso([vuelta(1, "r1")])
            (self.dir / "r1" / "metricas.json").write_text(
                '{"otra": 1}', encoding="utf-8")
            self.falla_forma(ruta, "hallazgos")

    def test_09_error_5_tope_de_nota(self):
        ruta = self.caso([vuelta(1, "r1", notas(movimiento=7), problemas=[problema()])],
                         hallazgos={"r1": [hallazgo(tipo="fundido")]})
        out = self.falla_forma(ruta, "tope")
        self.assertIn("movimiento", out.lower(), out)
        self.assertIn("vuelta 1", out.lower(), out)

    def test_10_error_6_problemas(self):
        with self.subTest(caso="nota bajo 8 sin problemas"):
            self.falla_forma(self.caso([vuelta(1, "r1", notas(ritmo=7))]), "problemas")
        with self.subTest(caso="cuatro problemas"):
            cuatro = [problema(grafico=f"g0{i}") for i in (1, 2, 3, 4)]
            ruta = self.caso([vuelta(1, "r1", notas(ritmo=7), problemas=cuatro)])
            self.falla_forma(ruta, "problemas")

    def test_11_error_7_arreglos(self):
        with self.subTest(caso="vuelta 1 con arreglos"):
            self.toque("r2/g07-g2.jpg")
            v1 = vuelta(1, "r1", arreglos=[arreglo()])
            self.falla_forma(self.caso([v1]), "arreglos")
        with self.subTest(caso="falta un arreglo"):
            self.toque("r2/g01-g2.jpg")
            v1 = vuelta(1, "r1", notas(ritmo=7),
                        problemas=[problema("g01"), problema("g02")])
            v2 = vuelta(2, "r2", arreglos=[arreglo(1, comprobado="r2/g01-g2.jpg")])
            self.falla_forma(self.caso([v1, v2]), "arreglos")
        with self.subTest(caso="arreglo sin que"):
            self.toque("r2/g01-g2.jpg")
            v1 = vuelta(1, "r1", notas(ritmo=7), problemas=[problema("g01")])
            v2 = vuelta(2, "r2", arreglos=[arreglo(1, que="", comprobado="r2/g01-g2.jpg")])
            self.falla_forma(self.caso([v1, v2]), "arreglos")

    def test_12_topes_limite(self):
        # (tipo de hallazgo, criterio, nota que pasa, nota que no)
        casos = [("fundido", "movimiento", 6, 7),
                 ("tarde", "sincronia", 6, 7),
                 ("sin_cambio", "sincronia", 6, 7),
                 ("quieto", "ritmo", 7, 8)]
        for tipo, criterio, pasa, no_pasa in casos:
            h = {"r1": [hallazgo(tipo=tipo)]}
            with self.subTest(tipo=tipo, nota=pasa):
                ruta = self.caso([vuelta(1, "r1", notas(**{criterio: pasa}),
                                         problemas=[problema()])], hallazgos=h)
                r, out = self.corre(ruta)
                self.assertNotEqual(r.returncode, 2, out)
                self.assertNotIn("tope", out.lower(), out)
            with self.subTest(tipo=tipo, nota=no_pasa):
                ruta = self.caso([vuelta(1, "r1", notas(**{criterio: no_pasa}),
                                         problemas=[problema()])], hallazgos=h)
                self.falla_forma(ruta, "tope")

    def test_13_evidencia(self):
        ciega = {"nota": 8, "evidencia": "se ve bien en general, todo correcto"}
        self.falla_forma(self.caso([vuelta(1, "r1", notas(look=ciega))]), "look")
        buena = {"nota": 8, "evidencia": "g03, 13,4 s: el rótulo entra tarde pero se lee"}
        r, out = self.corre(self.caso([vuelta(1, "r1", notas(look=buena))]))
        self.assertNotEqual(r.returncode, 2, out)

    def test_14_comprobado_inexistente(self):
        v1 = vuelta(1, "r1", notas(ritmo=7), problemas=[problema("g01")])
        v2 = vuelta(2, "r2", arreglos=[arreglo(1, comprobado="r2/no-existe.jpg")])
        self.falla_forma(self.caso([v1, v2]), "comprobado")
        # El mismo caso con el archivo de verdad: no es error de forma.
        v2_ok = vuelta(2, "r2", arreglos=[arreglo(1, comprobado="r2/g01-g2.jpg")])
        ruta = self.caso([v1, v2_ok])
        (self.dir / "r2" / "g01-g2.jpg").write_bytes(b"jpg")
        r, out = self.corre(ruta)
        self.assertNotEqual(r.returncode, 2, out)

    def test_15_min_y_max(self):
        dos = [vuelta(1, "r1"), vuelta(2, "r2")]
        r, out = self.corre(self.caso(dos))
        self.assertEqual(r.returncode, 1, out)          # con los valores por defecto
        self.assertIn("van 2 de 3", out)
        r, out = self.corre(self.caso(dos), "--min", "2", "--max", "3")
        self.assertEqual(r.returncode, 0, out)
        self.assertIn("SIGUE", out)
        tres = dos + [vuelta(3, "r3", notas(ritmo=7), problemas=[problema()])]
        r, out = self.corre(self.caso(tres), "--min", "2", "--max", "3")
        self.assertEqual(r.returncode, 0, out)
        self.assertIn("TOPE", out)
        self.assertIn("ritmo", out)

    def test_16_carpeta_con_espacios_tilde_y_ene(self):
        carpeta = self.dir / "crítica gráficos ñandú"
        ruta = self.caso([vuelta(i, f"r{i}") for i in (1, 2, 3)], carpeta=carpeta)
        r, out = self.corre(ruta)
        self.assertEqual(r.returncode, 0, out)
        self.assertIn("SIGUE", out)

    def test_17_no_escribe_nada(self):
        vueltas = [vuelta(1, "r1"), vuelta(2, "r2"), vuelta(3, "r3")]
        ruta = self.caso(vueltas)
        antes = _huella(self.dir)
        r, out = self.corre(ruta)
        self.assertEqual(r.returncode, 0, out)
        self.assertEqual(_huella(self.dir), antes)


if __name__ == "__main__":
    unittest.main()
