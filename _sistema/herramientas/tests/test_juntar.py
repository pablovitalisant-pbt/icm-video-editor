"""S-111: juntar.py — las medidas de varias referencias en un solo archivo.

Referencias sintéticas armadas a mano (JSON y TSV), sin medios reales.
"""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERRAMIENTAS = Path(__file__).resolve().parents[1]
JUNTAR = HERRAMIENTAS / "juntar.py"

ORDEN = [
    "ritmo.eventos_por_min",
    "ritmo.mediana_entre_eventos_s",
    "ritmo.quieto_pct",
    "ritmo.cambios_por_min",
    "ritmo.s_por_cambio",
    "ritmo.palabras_por_plano",
    "ritmo.cambios_entre_oraciones_pct",
    "ritmo.cambios_en_enfasis_pct",
    "habla.palabras_por_s",
    "habla.tiempo_hablando_pct",
    "habla.pausa_mediana_s",
    "habla.pausa_p90_s",
    "habla.pausas_mas_03_por_min",
    "voz.lufs",
    "voz.lra",
    "voz.sobre_fondo_db",
    "efectos.por_min",
    "efectos.detectados_por_min",
    "musica.cobertura",
    "musica.bajo_la_voz_db",
    "musica.ducking_db",
    "musica.tempo_bpm",
    "final.lufs",
    # S-121: color de la persona medido con color.py --medir.
    "color.luma_media",
    "color.contraste",
    "color.saturacion",
    "color.temperatura",
    "color.tinte",
    "color.vineta",
]

_DEF = object()


def escribir_json(ruta, obj):
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding="utf-8")


def escribir_texto(ruta, texto):
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_text(texto, encoding="utf-8")


def armar_ref(raiz, id_, duracion=60.0, *, eventos_por_minuto=6.0, mediana_entre_eventos_s=10.0,
              s_quietos=6.0, cambios_por_min=6.0, s_por_cambio=10.0, palabras_por_plano=40.0,
              entre_oraciones=50.0, enfasis=25.0, efectos_por_min=3.0, palabras_por_s=3.0,
              tiempo_hablando_pct=60.0, pausa_mediana_s=0.2, pausa_p90_s=0.8, n_mas_03=6,
              lufs_voz=-15.0, lra=4.0, sobre_fondo=20.0, final_lufs=-14.0,
              cobertura=0.5, tramos=_DEF, bajo_la_voz=_DEF, tempo=_DEF, sonidos=3,
              hay_musica=True, musica_declarada=None,
              suaves="n\tt\tclase\n1\t1\tJUMP_CUT\n",
              sfx_tsv="n\tinicio\tclase\n1\t1\tCLICK\n",
              eventos_tsv=None, color=_DEF,
              omitir=(), romper=()):
    """Arma una carpeta de referencia completa. `_DEF` deja el valor por defecto;
    None escribe null. `eventos_tsv` (o None) es la sexta columna de transición;
    `color` es el `medidas` de `analisis/color.json` (`_DEF` = sin archivo,
    None = `medidas: null`, un dict = esas medidas)."""
    if tramos is _DEF:
        tramos = [{"bajo_la_voz_db": 10.0}]
    if bajo_la_voz is _DEF:
        bajo_la_voz = {"ducking_db": -6.0}
    if tempo is _DEF:
        tempo = 120.0
    carpeta = raiz / id_
    a = carpeta / "analisis"
    escribir_json(a / "reference-technical.json",
                  {"video": {"duracion_s": duracion},
                   "audio": {"loudness": {"integrado_lufs": final_lufs}}})
    escribir_json(a / "eventos" / "eventos.json",
                  {"resumen": {"eventos_por_minuto": eventos_por_minuto,
                               "mediana_entre_eventos_s": mediana_entre_eventos_s,
                               "s_quietos": s_quietos}})
    escribir_json(a / "narrativa" / "densidad.json",
                  {"global": {"cambios_por_min": cambios_por_min,
                              "s_por_cambio": s_por_cambio,
                              "palabras_por_plano": palabras_por_plano,
                              "cambios_entre_oraciones_pct": entre_oraciones,
                              "cambios_en_enfasis_pct": enfasis,
                              "efectos_por_min": efectos_por_min}})
    escribir_json(a / "audio" / "voz.json",
                  {"habla": {"palabras_por_s": palabras_por_s,
                             "tiempo_hablando_pct": tiempo_hablando_pct},
                   "pausas": {"mediana_entre_palabras_s": pausa_mediana_s,
                              "p90_entre_palabras_s": pausa_p90_s, "n_mas_03": n_mas_03},
                   "voz": {"integrado_lufs": lufs_voz, "rango_lra": lra},
                   "fondo": {"voz_sobre_fondo_db": sobre_fondo}})
    escribir_json(a / "audio" / "musica.json",
                  {"cobertura": cobertura, "tramos": tramos, "bajo_la_voz": bajo_la_voz,
                   "tempo_bpm": tempo, "hay_musica": hay_musica})
    escribir_json(a / "audio" / "sfx" / "sfx.json", {"resumen": {"n": sonidos}})
    if musica_declarada is not None:
        escribir_json(carpeta / "ingesta.json", {"musica_declarada": musica_declarada})
    escribir_texto(a / "_exploracion" / "suaves_clasificados.tsv", suaves)
    escribir_texto(a / "audio" / "_exploracion" / "sfx_clasificados.tsv", sfx_tsv)
    if eventos_tsv is not None:
        escribir_texto(a / "_exploracion" / "eventos_clasificados.tsv", eventos_tsv)
    if color is not _DEF:
        escribir_json(a / "color.json", {"medidas": color})
    for rel in omitir:
        (carpeta / rel).unlink()
    for rel in romper:
        (carpeta / rel).write_text("{ roto", encoding="utf-8")
    return carpeta


def correr(salida, *carpetas):
    if not JUNTAR.exists():
        raise AssertionError("todavía no existe juntar.py")
    return subprocess.run([sys.executable, str(JUNTAR), str(salida)]
                          + [str(c) for c in carpetas],
                          capture_output=True, text=True, encoding="utf-8")


class TestJuntar(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.raiz = Path(self._tmp.name)

    def tearDown(self):
        self._tmp.cleanup()

    def base(self):
        r1 = armar_ref(self.raiz, "r1", 100.0, eventos_por_minuto=6.0, mediana_entre_eventos_s=10.0,
                       s_quietos=20.0, cambios_por_min=12.0, s_por_cambio=5.0,
                       palabras_por_plano=40.0, entre_oraciones=50.0, enfasis=25.0,
                       efectos_por_min=3.0, palabras_por_s=3.0, tiempo_hablando_pct=70.0,
                       pausa_mediana_s=0.2, pausa_p90_s=0.8, n_mas_03=30, lufs_voz=-15.0,
                       lra=4.0, sobre_fondo=20.0, final_lufs=-14.0, cobertura=0.5,
                       tramos=[{"bajo_la_voz_db": 10.0}, {"bajo_la_voz_db": 12.0}],
                       bajo_la_voz={"ducking_db": -6.0}, tempo=120.0, sonidos=5,
                       hay_musica=True, musica_declarada="si",
                       suaves="n\tt\tclase\n1\t1\tJUMP_CUT\n2\t2\tJUMP_CUT\n",
                       sfx_tsv="n\tinicio\tclase\n1\t1\tCLICK\n")
        r2 = armar_ref(self.raiz, "r2", 200.0, eventos_por_minuto=5.0, mediana_entre_eventos_s=11.0,
                       s_quietos=40.0, cambios_por_min=10.0, s_por_cambio=6.0,
                       palabras_por_plano=45.0, entre_oraciones=45.0, enfasis=30.0,
                       efectos_por_min=3.0, palabras_por_s=3.5, tiempo_hablando_pct=65.0,
                       pausa_mediana_s=0.25, pausa_p90_s=0.9, n_mas_03=40, lufs_voz=-16.0,
                       lra=4.0, sobre_fondo=22.0, final_lufs=-16.0, cobertura=0.4,
                       tramos=[{"bajo_la_voz_db": None}], bajo_la_voz=None, tempo=None,
                       sonidos=10, hay_musica=True, musica_declarada="si",
                       suaves="1\t1\tJUMP_CUT\n\n2\t2\tJUMP_CUT\n", sfx_tsv="")
        r3 = armar_ref(self.raiz, "r3", 300.0, eventos_por_minuto=4.0, mediana_entre_eventos_s=12.0,
                       s_quietos=60.0, cambios_por_min=8.0, s_por_cambio=7.0,
                       palabras_por_plano=50.0, entre_oraciones=40.0, enfasis=20.0,
                       efectos_por_min=3.0, palabras_por_s=4.0, tiempo_hablando_pct=60.0,
                       pausa_mediana_s=0.3, pausa_p90_s=1.0, n_mas_03=45, lufs_voz=-14.0,
                       lra=4.0, sobre_fondo=None, final_lufs=-18.0, cobertura=0.3,
                       tramos=[{"bajo_la_voz_db": 8.0}], bajo_la_voz=None, tempo=100.0,
                       sonidos=15, hay_musica=True, suaves="", sfx_tsv="")
        return r1, r2, r3

    def test_01_metricas(self):
        r1, r2, r3 = self.base()
        salida = self.raiz / "medidas.json"
        res = correr(salida, r1, r2, r3)
        self.assertEqual(res.returncode, 0, res.stderr)
        d = json.loads(salida.read_text(encoding="utf-8"))
        self.assertEqual(d["referencias"], ["r1", "r2", "r3"])
        self.assertEqual(d["duracion_s"], {"r1": 100.0, "r2": 200.0, "r3": 300.0})
        self.assertEqual(list(d["metricas"].keys()), ORDEN)
        m = d["metricas"]
        ev = m["ritmo.eventos_por_min"]
        self.assertEqual(ev["valores"], {"r1": 6.0, "r2": 5.0, "r3": 4.0})
        self.assertEqual((ev["n"], ev["min"], ev["max"], ev["mediana"]), (3, 4.0, 6.0, 5.0))
        # cantidad par de valores no nulos
        sf = m["voz.sobre_fondo_db"]
        self.assertEqual(sf["valores"], {"r1": 20.0, "r2": 22.0, "r3": None})
        self.assertEqual((sf["n"], sf["min"], sf["max"], sf["mediana"]), (2, 20.0, 22.0, 21.0))
        # calculadas con la duración
        self.assertEqual(m["ritmo.quieto_pct"]["valores"], {"r1": 20.0, "r2": 20.0, "r3": 20.0})
        self.assertEqual(m["habla.pausas_mas_03_por_min"]["valores"],
                         {"r1": 18.0, "r2": 12.0, "r3": 9.0})
        self.assertEqual(m["efectos.detectados_por_min"]["valores"], {"r1": 3.0, "r2": 3.0, "r3": 3.0})
        self.assertEqual(m["final.lufs"]["valores"], {"r1": -14.0, "r2": -16.0, "r3": -18.0})
        self.assertEqual(m["ritmo.cambios_en_enfasis_pct"]["valores"],
                         {"r1": 25.0, "r2": 30.0, "r3": 20.0})

    def test_02_clases(self):
        r1, r2, r3 = self.base()
        salida = self.raiz / "medidas.json"
        res = correr(salida, r1, r2, r3)
        self.assertEqual(res.returncode, 0, res.stderr)
        d = json.loads(salida.read_text(encoding="utf-8"))
        cl = d["clases"]
        self.assertEqual(list(cl.keys()), ["sonido", "visual", "transicion"])
        jc = cl["visual"]["JUMP_CUT"]
        self.assertEqual(jc["por_min"], {"r1": 1.2, "r2": 0.6, "r3": 0.0})
        self.assertEqual((jc["presente_en"], jc["min"], jc["max"], jc["mediana"]),
                         (2, 0.0, 1.2, 0.6))
        ck = cl["sonido"]["CLICK"]
        self.assertEqual(ck["por_min"], {"r1": 0.6, "r2": 0.0, "r3": 0.0})
        self.assertEqual((ck["presente_en"], ck["min"], ck["max"], ck["mediana"]),
                         (1, 0.0, 0.6, 0.0))
        self.assertIn("sonido CLICK: solo en 1 de 3 referencias", d["contradicciones"])
        self.assertIn("visual JUMP_CUT: solo en 2 de 3 referencias", d["contradicciones"])

    def test_03_musica(self):
        a = armar_ref(self.raiz, "ma")
        b = armar_ref(self.raiz, "mb")
        c = armar_ref(self.raiz, "mc", hay_musica=False)
        salida = self.raiz / "m1.json"
        res = correr(salida, a, b, c)
        self.assertEqual(res.returncode, 0, res.stderr)
        d = json.loads(salida.read_text(encoding="utf-8"))
        self.assertEqual(d["musica"]["votos"], {"ma": True, "mb": True, "mc": False})
        self.assertEqual(d["musica"]["fuente"], {"ma": "medida", "mb": "medida", "mc": "medida"})
        self.assertEqual(d["musica"]["hay"], True)
        self.assertIn("musica: ma, mb si; mc no", d["contradicciones"])
        # lo declarado manda sobre lo medido
        md = armar_ref(self.raiz, "md", hay_musica=True, musica_declarada="no")
        salida2 = self.raiz / "m2.json"
        res2 = correr(salida2, md)
        self.assertEqual(res2.returncode, 0, res2.stderr)
        e = json.loads(salida2.read_text(encoding="utf-8"))
        self.assertEqual(e["musica"]["votos"], {"md": False})
        self.assertEqual(e["musica"]["fuente"], {"md": "declarada"})
        # empate
        me = armar_ref(self.raiz, "me", hay_musica=True, musica_declarada="si")
        mf = armar_ref(self.raiz, "mf", hay_musica=False, musica_declarada="no")
        salida3 = self.raiz / "m3.json"
        res3 = correr(salida3, me, mf)
        self.assertEqual(res3.returncode, 0, res3.stderr)
        f = json.loads(salida3.read_text(encoding="utf-8"))
        self.assertEqual(f["musica"]["hay"], "empate")
        self.assertIn("musica: me si; mf no", f["contradicciones"])

    def test_04_nulos(self):
        r1, r2, r3 = self.base()
        salida = self.raiz / "medidas.json"
        res = correr(salida, r1, r2, r3)
        self.assertEqual(res.returncode, 0, res.stderr)
        m = json.loads(salida.read_text(encoding="utf-8"))["metricas"]
        self.assertEqual(m["musica.tempo_bpm"]["n"], 2)
        self.assertIsNone(m["musica.tempo_bpm"]["valores"]["r2"])
        self.assertEqual(m["musica.bajo_la_voz_db"]["valores"], {"r1": 11.0, "r2": None, "r3": 8.0})
        self.assertEqual(m["musica.bajo_la_voz_db"]["mediana"], 9.5)
        self.assertEqual(m["musica.ducking_db"]["valores"], {"r1": -6.0, "r2": None, "r3": None})

    def test_05_varia_mucho(self):
        a = armar_ref(self.raiz, "va", eventos_por_minuto=1.0, cambios_por_min=0.0)
        b = armar_ref(self.raiz, "vb", eventos_por_minuto=2.5, cambios_por_min=3.0)
        salida = self.raiz / "v.json"
        res = correr(salida, a, b)
        self.assertEqual(res.returncode, 0, res.stderr)
        d = json.loads(salida.read_text(encoding="utf-8"))
        self.assertEqual(d["contradicciones"], ["ritmo.eventos_por_min: varía mucho (1.0–2.5)"])

    def test_06_una_referencia(self):
        r1, _, _ = self.base()
        salida = self.raiz / "uno.json"
        res = correr(salida, r1)
        self.assertEqual(res.returncode, 0, res.stderr)
        d = json.loads(salida.read_text(encoding="utf-8"))
        self.assertEqual(d["contradicciones"], [])
        s = d["metricas"]["voz.sobre_fondo_db"]
        self.assertEqual((s["n"], s["min"], s["max"], s["mediana"]), (1, 20.0, 20.0, 20.0))
        jc = d["clases"]["visual"]["JUMP_CUT"]
        self.assertEqual((jc["presente_en"], jc["min"], jc["max"], jc["mediana"]),
                         (1, 1.2, 1.2, 1.2))

    def test_07_falta_archivo(self):
        r1 = armar_ref(self.raiz, "fx", omitir=["analisis/audio/voz.json"])
        salida = self.raiz / "x.json"
        res = correr(salida, r1)
        self.assertEqual(res.returncode, 1)
        self.assertIn("fx:", res.stdout)
        self.assertIn("(A05)", res.stdout)
        self.assertFalse(salida.exists())

    def test_08_estable(self):
        r1, r2, r3 = self.base()
        a = self.raiz / "a.json"
        b = self.raiz / "b.json"
        self.assertEqual(correr(a, r1, r2, r3).returncode, 0)
        self.assertEqual(correr(b, r1, r2, r3).returncode, 0)
        self.assertEqual(a.read_bytes(), b.read_bytes())

    def test_09_rutas(self):
        base = self.raiz / "refe rencias ñ esp acio"
        r1 = armar_ref(base, "uño ref")
        r2 = armar_ref(base, "otra ñ", duracion=120.0)
        salida = base / "medi das.json"
        res = correr(salida, r1, r2)
        self.assertEqual(res.returncode, 0, res.stderr)
        d = json.loads(salida.read_text(encoding="utf-8"))
        self.assertEqual(d["referencias"], ["uño ref", "otra ñ"])

    def test_10_errores(self):
        salida = self.raiz / "e.json"
        self.assertEqual(correr(salida).returncode, 2)
        self.assertEqual(correr(salida, self.raiz / "no-existe").returncode, 2)
        roto = armar_ref(self.raiz, "rota", romper=["analisis/audio/musica.json"])
        self.assertEqual(correr(salida, roto).returncode, 2)
        self.assertFalse(salida.exists())

    def test_11_consola(self):
        r1, r2, r3 = self.base()
        salida = self.raiz / "c.json"
        res = correr(salida, r1, r2, r3)
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertIn("OK 3 referencias", res.stdout)
        self.assertIn("ritmo.eventos_por_min", res.stdout)
        self.assertIn("! sonido CLICK", res.stdout)

    def test_12_color(self):
        # S-121: el color de la persona sale de `analisis/color.json` de color.py --medir.
        ca = {"luma_media": 0.42, "contraste": 0.20, "saturacion": 0.31,
              "temperatura": 0.04, "tinte": -0.01, "vineta": 1.02}
        cb = {"luma_media": 0.58, "contraste": 0.30, "saturacion": 0.25,
              "temperatura": 0.06, "tinte": 0.02, "vineta": 0.98}
        r1 = armar_ref(self.raiz, "ca", 100.0, color=ca)
        r2 = armar_ref(self.raiz, "cb", 200.0, color=cb)
        r3 = armar_ref(self.raiz, "sin")
        salida = self.raiz / "col.json"
        res = correr(salida, r1, r2, r3)
        self.assertEqual(res.returncode, 0, res.stderr)
        m = json.loads(salida.read_text(encoding="utf-8"))["metricas"]
        lm = m["color.luma_media"]
        self.assertEqual(lm["valores"], {"ca": 0.42, "cb": 0.58, "sin": None})
        self.assertEqual((lm["n"], lm["min"], lm["max"], lm["mediana"]),
                         (2, 0.42, 0.58, 0.5))
        self.assertIsNone(m["color.vineta"]["valores"]["sin"])
        self.assertEqual(m["color.vineta"]["n"], 2)
        # `medidas: null` (referencia analizada antes: SIN PERSONA) también vale null.
        r4 = armar_ref(self.raiz, "nula", 120.0, color=None)
        res = correr(self.raiz / "col2.json", r1, r4)
        self.assertEqual(res.returncode, 0, res.stderr)
        m2 = json.loads((self.raiz / "col2.json").read_text(encoding="utf-8"))["metricas"]
        self.assertEqual(m2["color.luma_media"]["valores"], {"ca": 0.42, "nula": None})
        self.assertEqual(m2["color.luma_media"]["n"], 1)

    def test_13_transiciones(self):
        # S-121: la sexta columna de `eventos_clasificados.tsv` es la transición.
        tsv = ("n\tt\tantes\tdespues\tque\ttransicion\n"
               "1\t1\tA\tB\tcambio\tTRANS_DESTELLO\n"
               "2\t2\tB\tC\tcambio\tCORTE_SECO\n"
               "3\t3\tC\tD\tcambio\t\n")   # vacía: no cuenta
        r1 = armar_ref(self.raiz, "t1", 100.0, eventos_tsv=tsv)
        r2 = armar_ref(self.raiz, "t2", 200.0,
                       eventos_tsv="1\t1\tA\tB\tcambio\n2\t2\tB\tC\tcambio\n")  # sin 6.ª
        salida = self.raiz / "tr.json"
        res = correr(salida, r1, r2)
        self.assertEqual(res.returncode, 0, res.stderr)
        d = json.loads(salida.read_text(encoding="utf-8"))
        self.assertEqual(list(d["clases"].keys()), ["sonido", "visual", "transicion"])
        tr = d["clases"]["transicion"]
        self.assertEqual(sorted(tr), ["CORTE_SECO", "TRANS_DESTELLO"])
        self.assertEqual(tr["TRANS_DESTELLO"]["por_min"], {"t1": 0.6, "t2": 0.0})
        self.assertEqual((tr["TRANS_DESTELLO"]["presente_en"], tr["TRANS_DESTELLO"]["min"],
                          tr["TRANS_DESTELLO"]["max"], tr["TRANS_DESTELLO"]["mediana"]),
                         (1, 0.0, 0.6, 0.3))
        self.assertEqual(tr["CORTE_SECO"]["por_min"], {"t1": 0.6, "t2": 0.0})
        self.assertIn("transicion TRANS_DESTELLO: solo en 1 de 2 referencias",
                      d["contradicciones"])
        self.assertIn("transicion CORTE_SECO: solo en 1 de 2 referencias",
                      d["contradicciones"])
        # sin sexta columna en ninguna: grupo vacío, sin contradicciones de transición
        r3 = armar_ref(self.raiz, "t3", 60.0, eventos_tsv="1\t1\tA\tB\tcambio\n")
        res = correr(self.raiz / "tr2.json", r3)
        self.assertEqual(res.returncode, 0, res.stderr)
        d2 = json.loads((self.raiz / "tr2.json").read_text(encoding="utf-8"))
        self.assertEqual(d2["clases"]["transicion"], {})


    def test_14_transicion_por_nombre_de_columna(self):
        # S-124: con encabezado, la transición sale de la columna `transicion`
        # (la 7.ª aquí), no de la 6.ª (`palabra`, que es habla).
        tsv = ("n\tt\tde\ta\tque\tpalabra\ttransicion\n"
               "1\t1\tA\tB\tcambio\tAnd\tZOOM_OUT\n"
               "2\t2\tB\tC\tcambio\tIt's\tSLIDE\n"
               "3\t3\tC\tD\tcambio\tthe\tZOOM_OUT\n")
        r1 = armar_ref(self.raiz, "en", 60.0, eventos_tsv=tsv)
        salida = self.raiz / "en.json"
        res = correr(salida, r1)
        self.assertEqual(res.returncode, 0, res.stderr)
        tr = json.loads(salida.read_text(encoding="utf-8"))["clases"]["transicion"]
        self.assertEqual(sorted(tr), ["SLIDE", "ZOOM_OUT"])
        self.assertNotIn("And", tr)
        self.assertNotIn("It's", tr)
        self.assertNotIn("the", tr)
        self.assertEqual(tr["ZOOM_OUT"]["por_min"], {"en": 2.0})
        self.assertEqual(tr["SLIDE"]["por_min"], {"en": 1.0})

    def test_15_suaves_por_nombre_de_columna(self):
        # S-124: con encabezado, la clase del suave sale de `clase`, no de la
        # última columna (`que`, una descripción en prosa).
        tsv = ("n\tt\ttipo\tclase\tque\n"
               "1\t1\tX\tJUMP_CUT\taparece la mascota con sus globos de palabras\n"
               "2\t2\tX\tZOOM_IN\notra frase larga\n"
               "3\t3\tX\tJUMP_CUT\notra más\n")
        r1 = armar_ref(self.raiz, "sv", 60.0, suaves=tsv)
        salida = self.raiz / "sv.json"
        res = correr(salida, r1)
        self.assertEqual(res.returncode, 0, res.stderr)
        v = json.loads(salida.read_text(encoding="utf-8"))["clases"]["visual"]
        self.assertEqual(sorted(v), ["JUMP_CUT", "ZOOM_IN"])
        self.assertEqual(v["JUMP_CUT"]["por_min"], {"sv": 2.0})

    def test_16_solo_codigos_y_aviso(self):
        # S-124: solo cuenta un código `^[A-Z][A-Z0-9_]+$`; `C`, `d`, el vacío
        # y las frases no cuentan y se cuentan como descartados.
        suaves = ("n\tt\ttipo\tclase\tque\n"
                  "1\t1\tX\tC\tdesc\n"
                  "2\t2\tX\td\tdesc\n"
                  "3\t3\tX\t\taparece la mascota\n"
                  "4\t4\tX\tJUMP_CUT\tbuena\n")
        r1 = armar_ref(self.raiz, "cd", 60.0, suaves=suaves)
        salida = self.raiz / "cd.json"
        res = correr(salida, r1)
        self.assertEqual(res.returncode, 0, res.stderr)
        d = json.loads(salida.read_text(encoding="utf-8"))
        self.assertEqual(sorted(d["clases"]["visual"]), ["JUMP_CUT"])
        av = d["avisos"]
        self.assertEqual(len(av), 1, av)
        self.assertIn("cd: visual: 3 valores que no son código", av[0])
        self.assertIn("C", av[0])
        self.assertIn("d", av[0])
        self.assertIn("AVISO", res.stdout)

    def test_17_encabezado_sin_la_columna(self):
        # S-124: encabezado sin la columna pedida → cero clases para ese grupo
        # y un aviso; el código de salida no cambia.
        tsv = ("n\tt\tde\ta\tque\tpalabra\n"
               "1\t1\tA\tB\tcambio\tAnd\n"
               "2\t2\tB\tC\tcambio\tIt's\n")
        r1 = armar_ref(self.raiz, "sc", 60.0, eventos_tsv=tsv)
        salida = self.raiz / "sc.json"
        res = correr(salida, r1)
        self.assertEqual(res.returncode, 0, res.stderr)
        d = json.loads(salida.read_text(encoding="utf-8"))
        self.assertEqual(d["clases"]["transicion"], {})
        self.assertEqual(d["avisos"], ["sc: eventos_clasificados.tsv sin columna transicion"])

    def test_18_sin_encabezado_como_hoy(self):
        # S-124: sin encabezado (primera celda distinta de `n`), como hoy:
        # suaves y sfx, la última columna; eventos, la sexta.
        r1 = armar_ref(self.raiz, "sh", 60.0,
                       suaves="1\t1\tX\tJUMP_CUT\n2\t2\tX\tZOOM_IN\n",
                       sfx_tsv="1\t1\tX\tCLICK\n",
                       eventos_tsv="1\t1\tA\tB\tcambio\tTRANS\n2\t2\tB\tC\tcambio\tCORTE\n")
        salida = self.raiz / "sh.json"
        res = correr(salida, r1)
        self.assertEqual(res.returncode, 0, res.stderr)
        d = json.loads(salida.read_text(encoding="utf-8"))
        self.assertEqual(sorted(d["clases"]["visual"]), ["JUMP_CUT", "ZOOM_IN"])
        self.assertEqual(sorted(d["clases"]["sonido"]), ["CLICK"])
        self.assertEqual(sorted(d["clases"]["transicion"]), ["CORTE", "TRANS"])
        self.assertEqual(d["avisos"], [])

    def test_19_avisos_en_orden_de_referencias(self):
        # S-124: los avisos van en el orden de las referencias.
        r1 = armar_ref(self.raiz, "a1", 60.0,
                       suaves="n\tt\ttipo\tclase\tque\n1\t1\tX\td\td\n")
        r2 = armar_ref(self.raiz, "a2", 60.0,
                       eventos_tsv="n\tt\tde\ta\tque\tpalabra\n1\t1\tA\tB\tx\tAnd\n")
        salida = self.raiz / "av.json"
        res = correr(salida, r1, r2)
        self.assertEqual(res.returncode, 0, res.stderr)
        d = json.loads(salida.read_text(encoding="utf-8"))
        self.assertEqual(d["avisos"], [
            "a1: visual: 1 valores que no son código (ej.: d)",
            "a2: eventos_clasificados.tsv sin columna transicion"])

    def test_20_referencia_vieja_sin_encabezado_sigue_igual(self):
        # S-124: una referencia con el formato de antes da lo mismo que hoy,
        # salvo los valores que no son código.
        r1 = armar_ref(self.raiz, "old", 60.0,
                       suaves="1\t1\tCLASE_VIEJA\n2\t2\tCLASE_VIEJA\n",
                       sfx_tsv="1\t1\tCLICK\n")
        salida = self.raiz / "old.json"
        res = correr(salida, r1)
        self.assertEqual(res.returncode, 0, res.stderr)
        d = json.loads(salida.read_text(encoding="utf-8"))
        self.assertEqual(d["clases"]["visual"], {"CLASE_VIEJA": {
            "por_min": {"old": 2.0}, "presente_en": 1, "min": 2.0, "max": 2.0, "mediana": 2.0}})
        self.assertEqual(d["avisos"], [])


if __name__ == "__main__":
    unittest.main()
