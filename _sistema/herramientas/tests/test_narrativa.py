"""Tests de narrativa.py (S-008). Todo se arma a mano (secciones, palabras, eventos,
efectos); la voz del test 5 es un seno sintético, nunca audio real de Pablo.
Carpeta temporal con espacio, tilde y ñ: el contrato lo exige.
"""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np
import soundfile as sf

RAIZ = Path(__file__).resolve().parents[1]
SCRIPT = RAIZ / "narrativa.py"
SR = 16000


def guion(palabras):
    """[(start, end, texto)] -> transcripción con la forma real de WhisperX."""
    cuerpo = [{"word": t, "start": a, "end": b} if a is not None else {"word": t}
              for a, b, t in palabras]
    return {"segments": [{"start": palabras[0][0] if palabras else 0.0,
                          "end": palabras[-1][1] if palabras else 0.0,
                          "text": "x", "words": cuerpo}]}


def escribe(ruta, texto):
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_text(texto, encoding="utf-8")


class Base(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.dir = Path(tempfile.mkdtemp(prefix="narrativa ~ ñ "))

    def corre(self, nombre, secciones, palabras, eventos=None, suaves=None,
             suaves_tsv=None, sonidos=None, sfx_tsv=None, voz=None):
        d = self.dir / nombre
        d.mkdir(parents=True, exist_ok=True)
        escribe(d / "s.json", json.dumps(secciones, ensure_ascii=False))
        escribe(d / "t.json", json.dumps(guion(palabras), ensure_ascii=False))
        orden = [sys.executable, str(SCRIPT), str(d / "s.json"), str(d / "t.json"),
                 str(d / "n.json")]
        if eventos is not None or suaves is not None:
            carpeta = d / "eventos"
            escribe(carpeta / "eventos.json",
                    json.dumps({"eventos": [{"n": i, "inicio_s": t} for i, t in
                                            enumerate(eventos or [], 1)]}))
            if suaves is not None:
                escribe(carpeta / "suaves.json",
                        json.dumps({"suaves": [{"n": n, "t": t, "tipo": "pico"}
                                               for n, t in suaves]}))
            orden += ["--eventos", str(carpeta)]
        if suaves_tsv is not None:
            escribe(d / "suaves.tsv", suaves_tsv)
            orden += ["--suaves-tsv", str(d / "suaves.tsv")]
        if sonidos is not None:
            escribe(d / "sfx.json",
                    json.dumps({"sonidos": [{"n": n, "inicio_s": t}
                                            for n, t in sonidos]}))
            orden += ["--sfx", str(d / "sfx.json")]
        if sfx_tsv is not None:
            escribe(d / "sfx.tsv", sfx_tsv)
            orden += ["--sfx-tsv", str(d / "sfx.tsv")]
        if voz is not None:
            sf.write(str(d / "voz.wav"), np.asarray(voz, dtype=np.float32), SR)
            orden += ["--voz", str(d / "voz.wav")]
        r = subprocess.run(orden, capture_output=True, text=True, encoding="utf-8",
                           errors="replace")
        datos = (json.loads((d / "n.json").read_text(encoding="utf-8"))
                 if (d / "n.json").exists() else None)
        return r, datos


# 10 palabras, la 5 termina la oración; 3 eventos (1.0 y 3.4 en A, 5.0 en B).
PALABRAS = [(0.2, 0.5, "uno"), (0.9, 1.2, "dos"), (1.6, 1.9, "tres"),
            (2.3, 2.6, "cuatro"), (3.0, 3.3, "final."), (4.2, 4.5, "seis"),
            (4.9, 5.2, "siete"), (5.6, 5.9, "ocho"), (6.3, 6.6, "nueve"),
            (7.0, 7.3, "diez")]
SECCIONES = [{"nombre": "gancho", "funcion": "HOOK", "inicio_s": 0.0, "fin_s": 4.0},
             {"nombre": "desarrollo", "funcion": "BODY", "inicio_s": 4.0, "fin_s": 8.0}]


class TestNarrativa(Base):

    def test_1_medidas_por_seccion(self):
        r, j = self.corre("t1", SECCIONES, PALABRAS, eventos=[1.0, 3.4, 5.0])
        self.assertEqual(r.returncode, 0, r.stderr)
        a, b = j["secciones"]
        self.assertEqual((a["nombre"], a["funcion"], a["inicio_s"], a["fin_s"]),
                         ("gancho", "HOOK", 0.0, 4.0))
        self.assertEqual(a["palabras"], 5, a)
        self.assertEqual(a["cambios"], 2, a)
        self.assertEqual(a["duracion_s"], 4.0)
        self.assertEqual(a["palabras_por_s"], 1.25, a)
        self.assertEqual(a["cambios_por_min"], 30.0, a)
        self.assertEqual(a["s_por_cambio"], 1.33, a)
        self.assertEqual(a["palabras_por_plano"], 1.67, a)
        self.assertEqual(a["oraciones"], 1, a)
        self.assertEqual(a["cambios_por_oracion"], 2.0, a)
        self.assertEqual(b["palabras"], 5, b)
        self.assertEqual(b["cambios"], 1, b)
        self.assertEqual(b["s_por_cambio"], 2.0, b)
        self.assertEqual(b["palabras_por_plano"], 2.5, b)
        self.assertEqual(b["oraciones"], 1, b)
        g = j["global"]
        self.assertEqual((g["duracion_s"], g["palabras"], g["cambios"]), (8.0, 10, 3))
        self.assertEqual(g["oraciones"], 2, g)
        self.assertEqual(g["palabras_por_plano"], 2.5, g)

    def test_2_clase_de_suave(self):
        suaves = [(1, 1.0), (2, 2.0)]
        tsv = "n\tt\ttipo\tclase\n1\t1.00\tpico\tSIN_EDICION\n2\t2.00\tpico\tJUMP_CUT\n"
        r, j = self.corre("t2", SECCIONES, PALABRAS, eventos=[], suaves=suaves,
                          suaves_tsv=tsv)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(j["global"]["cambios"], 1, j["global"])
        # Sin --suaves-tsv no entra ninguno.
        r, j = self.corre("t2b", SECCIONES, PALABRAS, eventos=[], suaves=suaves)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(j["global"]["cambios"], 0, j["global"])

    def test_3_clase_de_efecto(self):
        sonidos = [(1, 1.0), (2, 2.0)]
        tsv = ("n\tinicio_s\tbanda\tclase\n1\t1.00\tsub\tFOLEY\n"
               "2\t2.00\tsub\tGOLPE_GRAVE\n")
        r, j = self.corre("t3", SECCIONES, PALABRAS, eventos=[1.0], sonidos=sonidos,
                          sfx_tsv=tsv)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(j["global"]["efectos"], 1, j["global"])
        self.assertEqual(j["secciones"][0]["efectos"], 1, j["secciones"][0])
        self.assertEqual(j["secciones"][0]["efectos_por_min"], 15.0)

    def test_4_cambios_entre_o_dentro_de_oracion(self):
        r, j = self.corre("t4", SECCIONES, PALABRAS, eventos=[1.0, 3.4, 5.0])
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(j["global"]["cambios_entre_oraciones_pct"], 33.33, j["global"])

    def test_5_enfasis_con_voz(self):
        n = 4 * SR
        t = np.arange(n) / SR
        voz = 0.1 * np.sin(2 * np.pi * 150 * t)
        voz[2 * SR:3 * SR] *= 10.0 ** (10.0 / 20.0)  # palabra 3, 10 dB más fuerte
        palabras = [(0.2, 0.6, "uno"), (1.0, 1.4, "dos"), (2.2, 2.6, "tres"),
                    (3.0, 3.4, "cuatro")]
        r, j = self.corre("t5", [{"nombre": "gancho", "funcion": "HOOK",
                                  "inicio_s": 0.0, "fin_s": 4.0}], palabras,
                          eventos=[2.3], voz=voz)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(j["global"]["cambios_en_enfasis_pct"], 100.0, j["global"])

    def test_6_secciones_solapadas(self):
        malas = [{"nombre": "a", "funcion": "HOOK", "inicio_s": 0.0, "fin_s": 5.0},
                 {"nombre": "b", "funcion": "BODY", "inicio_s": 4.0, "fin_s": 8.0}]
        r, j = self.corre("t6", malas, PALABRAS, eventos=[1.0])
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertTrue(r.stderr.strip(), "el error va por stderr")
        self.assertIsNone(j, "no se escribe JSON al fallar")

    def test_7_sin_archivos_opcionales(self):
        con_hueco = PALABRAS[:5] + [(None, None, "sin-tiempo")] + PALABRAS[5:]
        r, j = self.corre("t7", SECCIONES, con_hueco)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(j["global"]["palabras"], 10, "la palabra sin start se ignora")
        self.assertEqual(j["global"]["efectos"], 0, j["global"])
        self.assertEqual(j["global"]["cambios"], 0, j["global"])
        self.assertIsNone(j["global"]["cambios_en_enfasis_pct"], j["global"])

    def test_8_secciones_desordenadas(self):
        malas = [{"nombre": "b", "funcion": "BODY", "inicio_s": 4.0, "fin_s": 8.0},
                 {"nombre": "a", "funcion": "HOOK", "inicio_s": 0.0, "fin_s": 4.0}]
        r, j = self.corre("t8", malas, PALABRAS, eventos=[1.0])
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertIsNone(j)

    def test_9_seccion_sin_palabras_no_divide_por_cero(self):
        secciones = [{"nombre": "gancho", "funcion": "HOOK", "inicio_s": 0.0,
                      "fin_s": 1.0},
                     {"nombre": "cierre", "funcion": "CTA", "inicio_s": 8.0,
                      "fin_s": 9.0}]
        r, j = self.corre("t9", secciones, PALABRAS, eventos=[1.0])
        self.assertEqual(r.returncode, 0, r.stderr)
        cierre = j["secciones"][1]
        # El evento de 1.0 cae en el hueco: 0 por sección, pero 1 en el global (0 a 9).
        self.assertEqual((cierre["palabras"], cierre["oraciones"], cierre["cambios"],
                          j["global"]["cambios"]), (0, 0, 0, 1), cierre)
        self.assertEqual(cierre["cambios_por_oracion"], 0.0, cierre)
        self.assertEqual(cierre["palabras_por_s"], 0.0, cierre)

    def test_10_criterios_son_las_reglas_no_las_medidas(self):
        r, j = self.corre("t10", SECCIONES, PALABRAS, eventos=[1.0, 3.4, 5.0])
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(j["criterios"], {
            "suaves_excluidos": ["SIN_EDICION", "MOV_3D", "DESCARTE_VOZ"],
            "efectos_incluidos": ["GOLPE_GRAVE", "DROP_BOOM", "PING", "CLICK",
                                  "TICS_CONTADOR", "WHOOSH", "RISER", "CIERRE"],
            "fin_de_oracion": [".", "?", "!"],
            "enfasis_percentil": 80,
            "enfasis_ventana_s": [-0.2, 0.4],
            "palabra_en_limite": ("una palabra que empieza en fin_s cuenta en la seccion "
                                  "siguiente (en la ultima, en la ultima)"),
        }, j["criterios"])


if __name__ == "__main__":
    unittest.main()
