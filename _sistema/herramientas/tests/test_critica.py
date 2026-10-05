"""Tests de critica.py (S-085): las notas las pone el lector, en un archivo por vuelta
(r<N>/lector.json); la herramienta calcula la nota que vale (con los topes) y da el veredicto.

Todo con archivos escritos en una carpeta temporal con espacio, tilde y ñ: nunca material
real de Pablo. `critica.json` (lo escribe el que corrige) y `r<N>/metricas.json` + `r<N>/lector.json`
son de forma fija; el script no opina sobre la crítica, solo comprueba que esté bien hecha.
Cada test de error exige, además del código 2, el texto que nombra qué falta: si el script no
existiera, el error de Python tampoco trae ese texto (y no alcanza con mirar el código de salida).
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


def fallas(vistas=None):
    """Las veinte fallas, ninguna vista salvo las que traiga `vistas` ({n: donde}).
    El donde va siempre, también en las que no se ven: dice que se miró para descartarla."""
    d = {str(i): {"se_ve": False, "donde": "no se vio, se descartó"} for i in range(1, 21)}
    for k, v in (vistas or {}).items():
        d[str(k)] = {"se_ve": True, "donde": v}
    return d


def problema(grafico="g07", t=36.6, que="el segundo golpe se lee tarde",
             causa="su entrada empieza después de su segundo", criterio="sincronia"):
    return {"grafico": grafico, "t": t, "que": que, "causa": causa, "criterio": criterio}


def anterior(problema_n=1, sigue=False, donde="r2/g01-g2.jpg"):
    return {"problema": problema_n, "sigue": sigue, "donde": donde}


def arreglo(problema_n=1, que="se adelantó la entrada del golpe"):
    return {"problema": problema_n, "que": que}


def lector(revisado, quien="aparte", fallas_=None, notas_=None, problemas=(),
           anteriores=None):
    d = {"quien": quien,
         "fallas": fallas_ if fallas_ is not None else fallas(),
         "notas": notas_ if notas_ is not None else notas(),
         "problemas": list(problemas)}
    if anteriores is not None:
        d["anteriores"] = list(anteriores)
    return d


def vuelta(n, revisado, arreglos=()):
    """La parte de `critica.json`: n, revisado y arreglos (las notas y los problemas no van)."""
    return {"n": n, "revisado": revisado, "arreglos": list(arreglos)}


def hallazgo(grafico="g03", golpe=2, tipo="fundido", grave=True,
             mensaje="la entrada es solo opacidad"):
    return {"grafico": grafico, "golpe": golpe, "tipo": tipo, "grave": grave,
            "mensaje": mensaje}


def graficos_con_tiras(*pares):
    """Los gráficos de `metricas.json` para la falla 17: [(id, [tira de cada golpe]), ...]."""
    return [{"id": gid, "golpes": [{"n": i, "tira": t} for i, t in enumerate(tiras, 1)]}
            for gid, tiras in pares]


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

    def caso(self, vueltas, lectores=None, hallazgos=None, carpeta=None,
             nombre="critica.json", reglas=None, graficos=None):
        """Escribe cada `revisado` con su metricas.json y su lector.json, los archivos que
        nombran los `anteriores`, y el critica.json. `lectores`: {revisado: contenido}.
        `reglas`: lo que trae metricas.json (un valor, o {revisado: valor}; sin él la
        vuelta no es nueva). `graficos`: {revisado: [...]} con los golpes y sus tiras."""
        carpeta = Path(carpeta) if carpeta is not None else self.dir
        carpeta.mkdir(parents=True, exist_ok=True)
        lectores = lectores or {}
        for v in vueltas:
            rev = v["revisado"]
            (carpeta / rev).mkdir(parents=True, exist_ok=True)
            datos = {"hallazgos": (hallazgos or {}).get(rev, [])}
            valor = reglas.get(rev) if isinstance(reglas, dict) else reglas
            if valor is not None:
                datos["reglas"] = valor
            if graficos and rev in graficos:
                datos["graficos"] = graficos[rev]
            (carpeta / rev / "metricas.json").write_text(
                json.dumps(datos, ensure_ascii=False), encoding="utf-8")
            if rev in lectores:
                (carpeta / rev / "lector.json").write_text(
                    json.dumps(lectores[rev], ensure_ascii=False), encoding="utf-8")
        for lec in lectores.values():
            for a in lec.get("anteriores") or []:
                if isinstance(a, dict) and isinstance(a.get("donde"), str):
                    p = carpeta / a["donde"]
                    p.parent.mkdir(parents=True, exist_ok=True)
                    p.write_bytes(b"cuadro")
        ruta = carpeta / nombre
        ruta.write_text(json.dumps({"video": "mi-video", "vueltas": vueltas},
                                   ensure_ascii=False), encoding="utf-8")
        return ruta

    def toque(self, *rutas):
        """Archivos de verdad donde la crítica dice que comprobó algo."""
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
        self.assertIn(trozo.lower(), out.lower(), out)
        self.assertNotIn("Traceback", out, out)
        return out


class TestCritica(Base):

    def test_01_humo_tres_vueltas_sigue(self):
        vueltas = [vuelta(i, f"r{i}") for i in (1, 2, 3)]
        lectores = {f"r{i}": lector(f"r{i}", anteriores=[]) for i in (1, 2, 3)}
        ruta = self.caso(vueltas, lectores)
        r, out = self.corre(ruta)
        self.assertEqual(r.returncode, 0, out)
        self.assertIn("SIGUE", out)
        for v in vueltas:                      # la tabla: una línea por vuelta
            self.assertIn(f"vuelta {v['n']}", out.lower(), out)

    def test_02_una_vuelta_pide_otra(self):
        ruta = self.caso([vuelta(1, "r1")], {"r1": lector("r1")})
        r, out = self.corre(ruta)
        self.assertEqual(r.returncode, 1, out)
        self.assertIn("OTRA VUELTA: van 1 de 3 vueltas", out)

    def test_03_cinco_vueltas_tope(self):
        vueltas = [vuelta(i, f"r{i}") for i in (1, 2, 3, 4)]
        vueltas.append(vuelta(5, "r5"))
        lectores = {f"r{i}": lector(f"r{i}", anteriores=[]) for i in (1, 2, 3, 4)}
        lectores["r5"] = lector("r5", notas_=notas(ritmo=7),
                                problemas=[problema(criterio="ritmo")], anteriores=[])
        r, out = self.corre(self.caso(vueltas, lectores))
        self.assertEqual(r.returncode, 0, out)
        self.assertIn("TOPE", out)
        self.assertIn("ritmo", out)
        self.assertIn("parada de revisión", out)

    def test_04_tope_por_falla(self):
        lec = lector("r1", fallas_=fallas({8: "g01, 0,7 a 4,0 s (r1/g01-g3.jpg): rótulos sin dibujo"}),
                     notas_=notas(idea=9), problemas=[problema(criterio="idea")])
        r, out = self.corre(self.caso([vuelta(1, "r1")], {"r1": lec}))
        self.assertEqual(r.returncode, 1, out)
        self.assertIn("idea: 9 → 6 (falla 8)", out)
        self.assertIn("bajo 8: idea 6", out)

    def test_05_tope_por_hallazgo_no_es_error(self):
        lec = lector("r1", notas_=notas(sincronia=9),
                     problemas=[problema(criterio="sincronia")])
        r, out = self.corre(self.caso(
            [vuelta(1, "r1")], {"r1": lec},
            hallazgos={"r1": [hallazgo(tipo="tarde"), hallazgo(tipo="tarde", golpe=3)]}))
        self.assertNotEqual(r.returncode, 2, out)
        self.assertIn("sincronia: 9 → 6 (2 hallazgos tarde)", out)
        self.assertIn("bajo 8: sincronia 6", out)

    def test_06_problema_que_sigue(self):
        v1 = vuelta(1, "r1", arreglos=[])
        v2 = vuelta(2, "r2", arreglos=[arreglo(1)])
        lec1 = lector("r1", notas_=notas(composicion=6),
                      problemas=[problema(criterio="composicion")])
        lec2 = lector("r2", notas_=notas(composicion=9),
                      problemas=[problema(criterio="composicion")],
                      anteriores=[anterior(1, sigue=True, donde="r2/g01-g2.jpg")])
        r, out = self.corre(self.caso([v1, v2], {"r1": lec1, "r2": lec2}))
        self.assertNotEqual(r.returncode, 2, out)
        self.assertIn("composicion: 9 → 6 (el problema 1 de la vuelta anterior sigue)", out)

    def test_07_la_mas_baja_gana(self):
        lec = lector("r1", fallas_=fallas({12: "g01, 0,7 s (r1/g01-g1.jpg): el texto se ve mientras cambia la caja"}),
                     notas_=notas(movimiento=9), problemas=[problema(criterio="movimiento")])
        r, out = self.corre(self.caso(
            [vuelta(1, "r1")], {"r1": lec}, hallazgos={"r1": [hallazgo(tipo="fundido")]}))
        self.assertNotEqual(r.returncode, 2, out)
        self.assertIn("movimiento: 9 → 6", out)   # el hallazgo (6) gana sobre la falla (7)
        self.assertNotIn("9 → 7", out)

    def test_08_falta_lector(self):
        vueltas = [vuelta(1, "r1"), vuelta(2, "r2")]
        lectores = {"r1": lector("r1"), "r2": lector("r2", anteriores=[])}
        ruta = self.caso(vueltas, lectores)
        (self.dir / "r2" / "lector.json").unlink()
        out = self.falla_forma(ruta, "r2/lector.json")
        self.assertIn("vuelta 2", out.lower())

    def test_09_fallas(self):
        with self.subTest(caso="falta una falla"):
            f = fallas()
            del f["13"]
            out = self.falla_forma(self.caso([vuelta(1, "r1")],
                                             {"r1": lector("r1", fallas_=f)}),
                                   "r1/lector.json")
            self.assertIn("13", out)
        with self.subTest(caso="sobra una clave"):
            f = fallas()
            f["21"] = {"se_ve": False, "donde": "sin ver"}
            out = self.falla_forma(self.caso([vuelta(1, "r1")],
                                             {"r1": lector("r1", fallas_=f)}),
                                   "r1/lector.json")
            self.assertIn("21", out)
        with self.subTest(caso="se_ve no booleano"):
            f = fallas()
            f["5"] = {"se_ve": "sí", "donde": "sin ver"}
            self.falla_forma(self.caso([vuelta(1, "r1")], {"r1": lector("r1", fallas_=f)}),
                             "r1/lector.json")
        with self.subTest(caso="se_ve sin donde"):
            f = fallas()
            f["8"] = {"se_ve": True}
            self.falla_forma(self.caso([vuelta(1, "r1")], {"r1": lector("r1", fallas_=f)}),
                             "r1/lector.json")

    def test_10_notas(self):
        with self.subTest(caso="falta un criterio"):
            n = notas()
            del n["look"]
            self.falla_forma(self.caso([vuelta(1, "r1")], {"r1": lector("r1", notas_=n)}),
                             "look")
        with self.subTest(caso="nota fuera de 1 a 10"):
            self.falla_forma(self.caso([vuelta(1, "r1")],
                                       {"r1": lector("r1", notas_=notas(ritmo=11))}), "ritmo")
        with self.subTest(caso="evidencia corta"):
            corta = {"nota": 8, "evidencia": "g03, 13,4 s"}
            self.falla_forma(self.caso([vuelta(1, "r1")],
                                       {"r1": lector("r1", notas_=notas(look=corta))}), "look")
        with self.subTest(caso="evidencia sin donde se ve"):
            ciega = {"nota": 8, "evidencia": "se ve bien en general, todo correcto"}
            self.falla_forma(self.caso([vuelta(1, "r1")],
                                       {"r1": lector("r1", notas_=notas(look=ciega))}), "look")

    def test_11_problemas(self):
        with self.subTest(caso="cuatro problemas"):
            cuatro = [problema(grafico=f"g0{i}") for i in (1, 2, 3, 4)]
            self.falla_forma(self.caso([vuelta(1, "r1")],
                                       {"r1": lector("r1", notas_=notas(ritmo=7),
                                                     problemas=cuatro)}), "problemas")
        with self.subTest(caso="uno sin criterio"):
            malo = problema()
            del malo["criterio"]
            self.falla_forma(self.caso([vuelta(1, "r1")],
                                       {"r1": lector("r1", notas_=notas(ritmo=7),
                                                     problemas=[malo])}), "r1/lector.json")
        with self.subTest(caso="criterio que no existe"):
            self.falla_forma(self.caso([vuelta(1, "r1")],
                                       {"r1": lector("r1", notas_=notas(ritmo=7),
                                                     problemas=[problema(criterio="brillo")])}),
                             "brillo")
        with self.subTest(caso="ninguno habiendo una falla vista"):
            f = fallas({8: "g01, 0,7 s (r1/g01-g3.jpg): rótulos sin dibujo"})
            self.falla_forma(self.caso([vuelta(1, "r1")],
                                       {"r1": lector("r1", fallas_=f, problemas=[])}),
                             "problemas")
        with self.subTest(caso="ninguno con una nota que vale 7"):
            self.falla_forma(self.caso([vuelta(1, "r1")],
                                       {"r1": lector("r1", notas_=notas(ritmo=7),
                                                     problemas=[])}), "problemas")

    def test_12_anteriores_y_arreglos(self):
        def v1():
            return vuelta(1, "r1"), lector("r1", notas_=notas(ritmo=7),
                                           problemas=[problema("g01"), problema("g02")])
        with self.subTest(caso="anteriores no cubre"):
            v2 = vuelta(2, "r2", arreglos=[arreglo(1), arreglo(2)])
            lec2 = lector("r2", anteriores=[anterior(1)])
            out = self.falla_forma(self.caso([v1()[0], v2], {"r1": v1()[1], "r2": lec2}),
                                   "r2/lector.json")
            self.assertIn("vuelta 2", out.lower())
        with self.subTest(caso="donde que no existe"):
            v2 = vuelta(2, "r2", arreglos=[arreglo(1), arreglo(2)])
            lec2 = lector("r2", anteriores=[anterior(1, donde="r2/no-existe.jpg"),
                                            anterior(2)])
            ruta = self.caso([v1()[0], v2], {"r1": v1()[1], "r2": lec2})
            (self.dir / "r2" / "no-existe.jpg").unlink()   # que falte de verdad
            self.falla_forma(ruta, "no-existe")
        with self.subTest(caso="arreglos no cubre"):
            v2 = vuelta(2, "r2", arreglos=[arreglo(1)])
            lec2 = lector("r2", anteriores=[anterior(1), anterior(2)])
            out = self.falla_forma(self.caso([v1()[0], v2], {"r1": v1()[1], "r2": lec2}),
                                   "critica.json")
            self.assertIn("arreglos", out.lower())
        with self.subTest(caso="arreglos en la vuelta 1"):
            v1b = vuelta(1, "r1", arreglos=[arreglo(1)])
            out = self.falla_forma(self.caso([v1b], {"r1": v1()[1]}), "critica.json")
            self.assertIn("arreglos", out.lower())

    def test_13_forma_vieja(self):
        vieja = vuelta(1, "r1")
        vieja["notas"] = notas()
        ruta = self.caso([vieja], {"r1": lector("r1")})
        out = self.falla_forma(ruta, "lector.json")
        self.assertIn("critica.json", out.lower())

    def test_14_aviso_quien_mismo(self):
        ruta = self.caso([vuelta(1, "r1")], {"r1": lector("r1", quien="mismo")})
        r, out = self.corre(ruta)
        self.assertNotEqual(r.returncode, 2, out)
        self.assertIn("AVISO: la vuelta 1 la juzgó el mismo que corrige", out)
        self.assertIn("OTRA VUELTA", out)

    def test_15_quien_invalido(self):
        ruta = self.caso([vuelta(1, "r1")], {"r1": lector("r1", quien="otro")})
        self.falla_forma(ruta, "quien")

    def test_16_los_de_hoy(self):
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
        # n salteado.
        salteadas = [vuelta(1, "r1"), vuelta(3, "r3")]
        lectores = {"r1": lector("r1"), "r3": lector("r3")}
        self.falla_forma(self.caso(salteadas, lectores), "sin saltos")
        # revisado sin metricas.json.
        ruta = self.caso([vuelta(1, "r1")], {"r1": lector("r1")})
        (self.dir / "r1" / "metricas.json").unlink()
        self.falla_forma(ruta, "metricas.json")

    def test_17_carpeta_con_espacios_tilde_y_ene(self):
        carpeta = self.dir / "crítica gráficos ñandú"
        vueltas = [vuelta(i, f"r{i}") for i in (1, 2, 3)]
        lectores = {f"r{i}": lector(f"r{i}", anteriores=[]) for i in (1, 2, 3)}
        r, out = self.corre(self.caso(vueltas, lectores, carpeta=carpeta))
        self.assertEqual(r.returncode, 0, out)
        self.assertIn("SIGUE", out)

    def test_18_no_escribe_nada(self):
        vueltas = [vuelta(i, f"r{i}") for i in (1, 2, 3)]
        lectores = {f"r{i}": lector(f"r{i}", anteriores=[]) for i in (1, 2, 3)}
        ruta = self.caso(vueltas, lectores)
        antes = _huella(self.dir)
        r1, out1 = self.corre(ruta)
        r2, out2 = self.corre(ruta)
        self.assertEqual(r1.returncode, 0, out1)
        self.assertEqual(out1, out2)
        self.assertEqual(_huella(self.dir), antes)

    def test_37_tope_por_hallazgo_vacio(self):
        """37a. Un hallazgo `vacio` topa `composicion` en 7, como `quieto` topa `ritmo`."""
        lec = lector("r1", notas_=notas(composicion=9),
                     problemas=[problema(criterio="composicion")])
        r, out = self.corre(self.caso(
            [vuelta(1, "r1")], {"r1": lec},
            hallazgos={"r1": [hallazgo(tipo="vacio", grave=False)]}))
        self.assertNotEqual(r.returncode, 2, out)
        self.assertIn("composicion: 9 → 7 (1 hallazgo vacio)", out)
        self.assertIn("bajo 8: composicion 7", out)

    def test_37b_falla_no_vista_sin_donde(self):
        """37b. Una falla que no se ve y no dice dónde: código 2, y el error nombra la
        vuelta, el archivo y la falla."""
        f = fallas()
        f["8"] = {"se_ve": False}
        out = self.falla_forma(self.caso([vuelta(1, "r1")],
                                         {"r1": lector("r1", fallas_=f)}), "r1/lector.json")
        self.assertIn("vuelta 1", out.lower(), out)
        self.assertIn("8", out, out)

    def test_19_min_y_max(self):
        dos = [vuelta(1, "r1"), vuelta(2, "r2")]
        lec = {"r1": lector("r1"), "r2": lector("r2", anteriores=[])}
        r, out = self.corre(self.caso(dos, lec))
        self.assertEqual(r.returncode, 1, out)          # con los valores por defecto
        self.assertIn("van 2 de 3", out)
        r, out = self.corre(self.caso(dos, lec), "--min", "2", "--max", "3")
        self.assertEqual(r.returncode, 0, out)
        self.assertIn("SIGUE", out)
        tres = dos + [vuelta(3, "r3")]
        lec3 = dict(lec, r3=lector("r3", notas_=notas(ritmo=7),
                                   problemas=[problema(criterio="ritmo")], anteriores=[]))
        r, out = self.corre(self.caso(tres, lec3), "--min", "2", "--max", "3")
        self.assertEqual(r.returncode, 0, out)
        self.assertIn("TOPE", out)
        self.assertIn("ritmo", out)


# --- S-088: en una vuelta nueva (metricas.json con `reglas`), la nota bajo 8 se apoya,
# el `donde` de una falla vista nombra un archivo de la vuelta y la falla 17 muestra los
# dos gráficos. En una vuelta sin `reglas` no se comprueba nada de esto.


class TestReglasNuevas(Base):

    def test_38_nota_bajo_8_sin_apoyo(self):
        """38. Vuelta nueva, `idea` 7 sin ninguna falla de `idea` vista: error de B1."""
        lec = lector("r1", notas_=notas(idea=7), problemas=[problema(criterio="idea")])
        ruta = self.caso([vuelta(1, "r1")], {"r1": lec}, reglas=2)
        self.falla_forma(ruta, "criterio idea: la nota 7 es menor que 8 y no hay ninguna "
                               "falla vista de ese criterio (fallas 7, 8)")

    def test_39_nota_bajo_8_con_la_falla_vista(self):
        """39. La falla 7 vista con un donde que nombra un archivo que existe: sin error."""
        self.toque("r1/g01-g1.jpg")
        f = fallas({7: "r1/g01-g1.jpg: el rótulo no dice la idea del momento"})
        lec = lector("r1", fallas_=f, notas_=notas(idea=7),
                     problemas=[problema(criterio="idea")])
        ruta = self.caso([vuelta(1, "r1")], {"r1": lec}, reglas=2)
        r, out = self.corre(ruta)
        self.assertNotEqual(r.returncode, 2, out)
        self.assertIn("idea 7", out)

    def test_40_nota_bajo_8_con_un_hallazgo(self):
        """40. `ritmo` 7 con un hallazgo `quieto` (que topa `ritmo`): sin error de B1."""
        lec = lector("r1", notas_=notas(ritmo=7), problemas=[problema(criterio="ritmo")])
        ruta = self.caso([vuelta(1, "r1")], {"r1": lec}, reglas=2,
                         hallazgos={"r1": [hallazgo(tipo="quieto", grave=False)]})
        r, out = self.corre(ruta)
        self.assertNotEqual(r.returncode, 2, out)

    def test_41_nota_bajo_8_con_un_problema_que_sigue(self):
        """41. `sincronia` 7 y un problema de la vuelta anterior que sigue: sin error."""
        v1, v2 = vuelta(1, "r1"), vuelta(2, "r2", arreglos=[arreglo(1)])
        lec1 = lector("r1", notas_=notas(), problemas=[problema(criterio="sincronia")])
        lec2 = lector("r2", notas_=notas(sincronia=7),
                      problemas=[problema(criterio="sincronia")],
                      anteriores=[anterior(1, sigue=True, donde="r2/g01-g2.jpg")])
        ruta = self.caso([v1, v2], {"r1": lec1, "r2": lec2}, reglas={"r2": 2})
        r, out = self.corre(ruta)
        self.assertNotEqual(r.returncode, 2, out)

    def test_42_vuelta_sin_reglas_no_comprueba(self):
        """42. La misma entrada del 38 en una vuelta que no es nueva (`reglas` ausente o
        como texto): sin error, como hoy."""
        for valor in (None, "2"):
            with self.subTest(reglas=valor):
                lec = lector("r1", notas_=notas(idea=7),
                             problemas=[problema(criterio="idea")])
                ruta = self.caso([vuelta(1, "r1")], {"r1": lec}, reglas=valor)
                r, out = self.corre(ruta)
                self.assertNotEqual(r.returncode, 2, out)

    def test_43_falla_vista_sin_archivo(self):
        """43. Falla 6 vista con un donde que no nombra ningún archivo que exista: error."""
        f = fallas({6: "no se ve ningún texto pegado al borde de su bloque"})
        lec = lector("r1", fallas_=f, problemas=[problema(criterio="terminacion")])
        ruta = self.caso([vuelta(1, "r1")], {"r1": lec}, reglas=2)
        self.falla_forma(ruta, "la falla 6: el donde no nombra ningún archivo de esta "
                               "vuelta que exista")

    def test_44_falla_vista_con_archivo(self):
        """44. Falla 18 vista con un donde que nombra un archivo que existe: sin error;
        también sin la carpeta, y con la ruta escrita con `\\`."""
        for donde in ("r1/telefono.jpg: el rótulo de g03 no se lee",
                      "telefono.jpg: el rótulo de g03 no se lee",
                      "r1\\telefono.jpg: el rótulo de g03 no se lee"):
            with self.subTest(donde=donde):
                self.toque("r1/telefono.jpg")
                lec = lector("r1", fallas_=fallas({18: donde}),
                             problemas=[problema(criterio="legibilidad")])
                ruta = self.caso([vuelta(1, "r1")], {"r1": lec}, reglas=2)
                r, out = self.corre(ruta)
                self.assertNotEqual(r.returncode, 2, out)

    def test_45_falla_17_dos_graficos(self):
        """45. La falla 17 vista tiene que nombrar la tira de un golpe de cada uno de los
        dos gráficos que repiten; una sola tira o dos del mismo gráfico son error."""
        gs = graficos_con_tiras(("g01", ["g01-g1.jpg", "g01-g2.jpg"]),
                                ("g05", ["g05-g1.jpg"]))
        malos = (("solo el teléfono", "r1/telefono.jpg", ["r1/telefono.jpg"]),
                 ("una sola tira", "r1/g01-g1.jpg", ["r1/g01-g1.jpg"]),
                 ("dos del mismo gráfico", "r1/g01-g1.jpg y r1/g01-g2.jpg",
                  ["r1/g01-g1.jpg", "r1/g01-g2.jpg"]))
        for nombre, donde, archivos in malos:
            with self.subTest(caso=nombre):
                self.toque(*archivos)
                lec = lector("r1", fallas_=fallas({17: donde}),
                             problemas=[problema(criterio="ritmo")])
                ruta = self.caso([vuelta(1, "r1")], {"r1": lec}, reglas=2,
                                 graficos={"r1": gs})
                self.falla_forma(ruta, "la falla 17: el donde tiene que nombrar la tira "
                                       "de un golpe de cada uno de los dos gráficos que "
                                       "repiten")
        with self.subTest(caso="dos gráficos distintos"):
            self.toque("r1/g01-g1.jpg", "r1/g05-g1.jpg")
            lec = lector("r1", fallas_=fallas(
                {17: "r1/g01-g1.jpg y r1/g05-g1.jpg: los dos arman la misma tarjeta"}),
                problemas=[problema(criterio="ritmo")])
            ruta = self.caso([vuelta(1, "r1")], {"r1": lec}, reglas=2, graficos={"r1": gs})
            r, out = self.corre(ruta)
            self.assertNotEqual(r.returncode, 2, out)

    def test_46_falla_no_vista_texto_libre(self):
        """46. Una falla que no se ve con un donde de texto libre: sin error."""
        f = fallas()
        f["9"] = {"se_ve": False, "donde": "no se vio: los gráficos no se pisan la zona"}
        ruta = self.caso([vuelta(1, "r1")], {"r1": lector("r1", fallas_=f)}, reglas=2)
        r, out = self.corre(ruta)
        self.assertNotEqual(r.returncode, 2, out)

    def test_47_la_regla_es_por_vuelta(self):
        """47. La vuelta que no es nueva no se comprueba; la nueva sí, y el error la nombra."""
        def par(nueva, con_falla):
            v1, v2 = vuelta(1, "r1"), vuelta(2, "r2", arreglos=[arreglo(1)])
            lec1 = lector("r1", notas_=notas(idea=7), problemas=[problema(criterio="idea")])
            f2 = fallas({7: "r2/g01-g1.jpg: no dice la idea del momento"}) if con_falla \
                else fallas()
            lec2 = lector("r2", fallas_=f2, notas_=notas(idea=7),
                          problemas=[problema(criterio="idea")],
                          anteriores=[anterior(1, sigue=False)])
            if con_falla:
                self.toque("r2/g01-g1.jpg")
            return self.caso([v1, v2], {"r1": lec1, "r2": lec2},
                             reglas={"r2": 2} if nueva else None)
        with self.subTest(caso="la 1 no es nueva, la 2 cumple"):
            r, out = self.corre(par(nueva=True, con_falla=True))
            self.assertNotEqual(r.returncode, 2, out)
        with self.subTest(caso="la 2 nueva y sin apoyo"):
            r, out = self.corre(par(nueva=True, con_falla=False))
            self.assertEqual(r.returncode, 2, out)
            self.assertIn("vuelta 2", out)
            self.assertNotIn("vuelta 1", out)

    def test_48_vuelta_nueva_sin_graficos(self):
        """48. metricas.json de una vuelta nueva sin `graficos` (y con golpes sin `tira`)
        y la falla 17 vista: no rompe, da el error de B3."""
        casos = (("sin la clave", None),
                 ("golpes sin tira", {"r1": [{"id": "g01", "golpes": [{"n": 1}]}]}))
        for nombre, gs in casos:
            with self.subTest(caso=nombre):
                self.toque("r1/telefono.jpg")
                lec = lector("r1", fallas_=fallas(
                    {17: "r1/telefono.jpg: los dos arman la misma tarjeta"}),
                    problemas=[problema(criterio="ritmo")])
                ruta = self.caso([vuelta(1, "r1")], {"r1": lec}, reglas=2, graficos=gs)
                out = self.falla_forma(ruta, "la falla 17")
                self.assertNotIn("Traceback", out)


if __name__ == "__main__":
    unittest.main()
