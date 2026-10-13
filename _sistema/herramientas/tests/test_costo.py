"""Tests de costo.py (S-149): cuánto costó editar un video, de la primera instrucción a la
aprobación de B11, a precio de API y lo que de verdad se pagó.

Todo se prueba por la línea de comandos, con una carpeta temporal con espacio, tilde y ñ y
material sintético (nunca videos de Pablo): el test escribe `tiempos.json`, `costos.json` y los
registros. Los registros imitan la forma real que lee `registros.py` (S-148).

Los precios y las horas están elegidos para que la cuenta se pueda hacer a mano:
`deepseek-flash` 0,15 de entrada, 0,003 de lectura y 0,6 de salida por millón de tokens, con punta
×2 los días hábiles de 01:00 a 04:00 y de 06:00 a 10:00 UTC (horas locales 22:00–01:00 y
03:00–07:00). La ventana de todos los tests cae fuera de punta salvo en el test 2.
"""

import json
import os
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]              # _sistema/herramientas
COSTO = RAIZ / "costo.py"

VIDEO = "pbravo-medicina-reel"
CWD = "C:\\Users\\pablo\\Documents\\icm-video-editor\\videos\\pbravo-medicina-reel"
CWD_OTRO = "C:\\Users\\pablo\\Documents\\icm-video-editor"
# 2026-10-09 (viernes) 10:00 a 20:00 en -03:00 = 13:00 a 23:00 UTC, todo fuera de punta.
DESDE = "2026-10-09T10:00:00-03:00"
HASTA = "2026-10-09T20:00:00-03:00"
DIA = "2026-10-09T14:00:00.000Z"                        # un mensaje dentro de la ventana
MT = datetime.fromisoformat("2026-10-09T13:05:00+00:00").timestamp()

PRECIOS = {
    "deepseek-flash": {"alias": ["deepseek-v4-flash"], "entrada": 0.15, "cache_lectura": 0.003,
                       "salida": 0.6, "punta": {"multiplicador": 2, "horas_utc": [[1, 4], [6, 10]],
                                                "dias": [0, 1, 2, 3, 4]}},
    "claude-opus-5-5": {"entrada": 4, "cache_escritura_5m": 5, "cache_escritura_1h": 8,
                        "cache_lectura": 0.2, "salida": 20},
}
CUENTAS = [{"modelo": "deepseek-*", "pago": "api"},
           {"modelo": "claude-*", "pago": "plan", "plan": "claude-pro"},
           {"modelo": "gpt-*", "pago": "plan", "plan": "codex"},
           {"modelo": "*", "pago": "api"}]
PLANES = {"claude-pro": {"usd_mes": 20, "ventana_min": 10080},
          "codex": {"usd_mes": 20, "ventana_min": 43200}}
TASAS = {"deepseek-flash": {"usd_por_min": 0.006, "margen": 0.5, "medido": "texto"}}


def usuario(t, cwd=CWD, contenido="hola"):
    return json.dumps({"type": "user", "timestamp": t, "cwd": cwd,
                       "message": {"role": "user", "content": contenido}}, ensure_ascii=False)


def tiempos(t, id_video=VIDEO, cwd=CWD, orden="inicio B01"):
    """La línea del comando con el que el agente le anota los tiempos al video: de ahí sale de
    qué video es la sesión (`videos` son los ids para los que corrió `tiempos.py`)."""
    return usuario(t, cwd, "_sistema\\herramientas\\.venv\\Scripts\\python.exe"
                           f" _sistema\\herramientas\\tiempos.py videos\\{id_video} {orden}")


def asistente(mid, t, modelo="deepseek-flash", entrada=100, salida=10, lectura=0, cache_5m=0,
              cache_1h=0):
    """Una línea de Claude Code: el programa repite el mismo mensaje en varias líneas."""
    return json.dumps({"type": "assistant", "timestamp": t,
                       "message": {"id": mid, "type": "message", "role": "assistant",
                                   "model": modelo,
                                   "usage": {"input_tokens": entrada, "output_tokens": salida,
                                             "cache_read_input_tokens": lectura,
                                             "cache_creation": {
                                                 "ephemeral_5m_input_tokens": cache_5m,
                                                 "ephemeral_1h_input_tokens": cache_1h}}}},
                      ensure_ascii=False)


def turn_context(t, modelo="gpt-5.2-codex", cwd=CWD):
    return json.dumps({"timestamp": t, "type": "turn_context",
                       "payload": {"cwd": cwd, "model": modelo}}, ensure_ascii=False)


def token_count(t, entrada, cached, salida, pct=12.0, ventana=43200, reinicio=1793852963,
                plan="plus"):
    """Un evento de Codex con el total acumulado de la sesión y el límite de la cuenta."""
    payload = {"type": "token_count",
               "info": {"total_token_usage": {"input_tokens": entrada,
                                              "cached_input_tokens": cached,
                                              "output_tokens": salida,
                                              "reasoning_output_tokens": 0}},
               "rate_limits": {"primary": {"used_percent": pct, "window_minutes": ventana,
                                           "resets_at": reinicio}, "plan_type": plan}}
    return json.dumps({"timestamp": t, "type": "event_msg", "payload": payload},
                      ensure_ascii=False)


def declarar(modelo, entrada=0, lectura=0, escritura=0, salida=0):
    return ["--declarar", f"modelo={modelo}", f"entrada={entrada}", f"cache_lectura={lectura}",
            f"cache_escritura={escritura}", f"salida={salida}"]


def limite(plan, antes, despues):
    return ["--limite", f"plan={plan}", f"antes={antes}", f"despues={despues}"]


def correr(carpeta, costos, *extra, registro=()):
    if not COSTO.is_file():
        raise AssertionError(f"falta {COSTO.name}")
    apuntes = [arg for ruta in registro for arg in ("--registro", str(ruta))]
    return subprocess.run(
        [sys.executable, str(COSTO), str(carpeta), "--costos", str(costos), *apuntes, *extra],
        capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=180)


def texto(r):
    return (r.stdout or "") + (r.stderr or "")


class Base(unittest.TestCase):

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.base = Path(self._tmp.name) / "carpeta ñ á"
        self.video = self.base / VIDEO
        self.video.mkdir(parents=True, exist_ok=True)

    def escribir(self, relativa, lineas, mtime=MT):
        ruta = self.base / relativa
        ruta.parent.mkdir(parents=True, exist_ok=True)
        ruta.write_text("\n".join(lineas) + "\n", encoding="utf-8")
        os.utime(ruta, (mtime, mtime))
        return ruta

    def patron(self, formato="claude-code", sub="*"):
        return {"formato": formato, "patron": str(self.base / sub / "*.jsonl")}

    def costos(self, *patrones, **cambios):
        config = {"registros": list(patrones) or [self.patron(sub="no-existe")],
                  "precios": PRECIOS, "cuentas": CUENTAS, "planes": PLANES, "tasas": TASAS}
        config.update(cambios)
        ruta = self.base / "costos.json"
        ruta.write_text(json.dumps(config, indent=2, ensure_ascii=False), encoding="utf-8")
        return ruta

    def etapa(self, nombre, inicio, fin, vuelta=1):
        return {"etapa": nombre, "vuelta": vuelta, "inicio": inicio, "fin": fin,
                "espera_s": 0.0, "total_s": 0.0, "trabajo_s": 0.0}

    def anotar(self, etapas, pedido=DESDE, aprobado=HASTA, hasta=None):
        """El `tiempos.json` que deja `tiempos.py --resumen` (S-147)."""
        datos = {"etapas": etapas, "total_s": 0.0, "espera_s": 0.0, "trabajo_s": 0.0,
                 "pedido": pedido, "aprobado": aprobado, "hasta_aprobacion": hasta, "avisos": []}
        (self.video / "tiempos.json").write_text(
            json.dumps(datos, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        return datos

    def simple(self, desde=DESDE, hasta=HASTA, trabajo_s=0.0):
        bloque = ({"total_s": 0.0, "sin_registro_s": 0.0, "trabajo_s": float(trabajo_s),
                   "espera_s": 0.0} if hasta else None)
        return self.anotar([self.etapa("B01", desde, hasta)], desde, hasta, bloque)

    def datos(self, r, codigo=0):
        self.assertEqual(r.returncode, codigo, texto(r))
        salida = self.video / "costo.json"
        self.assertTrue(salida.is_file(), f"no escribió costo.json: {texto(r)}")
        return json.loads(salida.read_text(encoding="utf-8"))


class TestRegistro(Base):

    def test_1_api_fuera_de_punta(self):
        ruta = self.escribir("sesiones/sesion-A.jsonl", [
            usuario("2026-10-09T12:00:00.000Z"),
            tiempos("2026-10-09T12:00:01.000Z"),
            asistente("msg-1", DIA, entrada=1_000_000, lectura=2_000_000, salida=100_000),
        ])
        self.simple(trabajo_s=3000)

        r = correr(self.video, self.costos(), registro=[ruta])
        d = self.datos(r)

        self.assertEqual(d["fuente"], "registro")
        self.assertEqual(d["ventana"]["desde"], DESDE)
        self.assertEqual(d["ventana"]["hasta"], HASTA)
        self.assertTrue(d["ventana"]["aprobado"])
        m = d["por_modelo"]["deepseek-flash"]
        self.assertEqual((m["mensajes"], m["entrada"], m["cache_lectura"], m["salida"]),
                         (1, 1_000_000, 2_000_000, 100_000))
        self.assertEqual((m["en_punta"], m["pago"]), (0, "api"))
        self.assertAlmostEqual(m["usd_api"], 0.216, places=6)     # 0,15 + 0,006 + 0,06
        self.assertAlmostEqual(d["usd_api"], 0.216, places=6)
        self.assertAlmostEqual(d["usd_pagado"], 0.216, places=6)
        self.assertEqual(d["usd_plan_equivalente"], 0)
        self.assertAlmostEqual(d["usd_por_min_trabajo"]["deepseek-flash"], 0.216 / 50, places=6)
        self.assertIn("Costo (registro): 0.22 USD a precio de API; pagado 0.22 USD", texto(r))
        self.assertIn("(api", texto(r))

    def test_2_punta(self):
        # La ventana tiene que empezar antes de las 02:30 UTC para que el mensaje caiga adentro.
        desde, hasta = "2026-10-08T20:00:00-03:00", "2026-10-10T23:00:00-03:00"
        ruta = self.escribir("sesiones/sesion-A.jsonl", [
            usuario("2026-10-09T02:00:00.000Z"),
            tiempos("2026-10-09T02:00:01.000Z"),
            asistente("msg-punta", "2026-10-09T02:30:00.000Z", entrada=1_000_000, salida=100_000),
            asistente("msg-sabado", "2026-10-10T02:30:00.000Z", entrada=1_000_000, salida=100_000),
            asistente("msg-borde", "2026-10-09T04:00:00.000Z", entrada=1_000_000, salida=100_000),
        ])
        self.simple(desde, hasta)

        d = self.datos(correr(self.video, self.costos(), registro=[ruta]))

        m = d["por_modelo"]["deepseek-flash"]
        self.assertEqual((m["mensajes"], m["en_punta"]), (3, 1))
        # Viernes 02:30 UTC ×2; sábado a la misma hora no; 04:00 UTC en punto tampoco.
        self.assertAlmostEqual(m["usd_api"], 0.21 * 2 + 0.21 + 0.21, places=6)
        self.assertAlmostEqual(d["usd_api"], 0.84, places=6)

    def test_3_alias(self):
        ruta = self.escribir("sesiones/sesion-A.jsonl", [
            usuario("2026-10-09T12:00:00.000Z"),
            tiempos("2026-10-09T12:00:01.000Z"),
            asistente("msg-1", DIA, modelo="deepseek-v4-flash", entrada=1_000_000,
                      lectura=2_000_000, salida=100_000),
        ])
        self.simple()

        d = self.datos(correr(self.video, self.costos(), registro=[ruta]))

        self.assertEqual(list(d["por_modelo"]), ["deepseek-flash"])
        self.assertAlmostEqual(d["por_modelo"]["deepseek-flash"]["usd_api"], 0.216, places=6)

    def test_4_plan_sin_pct(self):
        ruta = self.escribir("sesiones/sesion-A.jsonl", [
            usuario("2026-10-09T12:00:00.000Z"),
            tiempos("2026-10-09T12:00:01.000Z"),
            asistente("msg-1", DIA, modelo="claude-opus-5-5", entrada=10_000, salida=1_000,
                      lectura=1_000_000, cache_5m=100_000, cache_1h=50_000),
        ])
        self.simple()

        r = correr(self.video, self.costos(), registro=[ruta])
        d = self.datos(r)

        m = d["por_modelo"]["claude-opus-5-5"]
        self.assertEqual((m["cache_escritura_5m"], m["cache_escritura_1h"]), (100_000, 50_000))
        self.assertEqual(m["pago"], "plan")
        self.assertAlmostEqual(m["usd_api"], 1.16, places=6)      # .04 + .5 + .4 + .2 + .02
        self.assertAlmostEqual(d["usd_api"], 1.16, places=6)
        self.assertAlmostEqual(d["usd_plan_equivalente"], 1.16, places=6)
        self.assertEqual(d["prorrateo"]["claude-pro"]["fuente"], "sin_dato")
        self.assertIsNone(d["prorrateo"]["claude-pro"]["usd"])
        self.assertEqual(d["usd_pagado"], 0)                      # el plan no se puede prorratear
        self.assertIn("sin dato del %", texto(r))

    def test_5_por_etapa(self):
        self.anotar([self.etapa("B01", "2026-10-09T10:00:00-03:00", "2026-10-09T10:10:00-03:00"),
                     self.etapa("B02", "2026-10-09T10:20:00-03:00", "2026-10-09T10:30:00-03:00")],
                    "2026-10-09T10:00:00-03:00", "2026-10-09T10:30:00-03:00")
        ruta = self.escribir("sesiones/sesion-A.jsonl", [
            usuario("2026-10-09T12:00:00.000Z"),
            tiempos("2026-10-09T12:00:01.000Z"),
            asistente("msg-b01", "2026-10-09T13:05:00.000Z", entrada=1_000_000, salida=0),
            asistente("msg-medio", "2026-10-09T13:15:00.000Z", entrada=1_000_000, salida=0),
            asistente("msg-b02", "2026-10-09T13:25:00.000Z", entrada=1_000_000, salida=0),
        ])

        d = self.datos(correr(self.video, self.costos(), registro=[ruta]))

        por_etapa = {e["etapa"]: e for e in d["por_etapa"]}
        self.assertEqual([e["etapa"] for e in d["por_etapa"]][:2], ["B01", "B02"])
        self.assertEqual(por_etapa["B01"]["mensajes"], 1)
        self.assertEqual(por_etapa["B02"]["mensajes"], 1)
        self.assertEqual(por_etapa["sin etapa"]["mensajes"], 1)    # el de las 10:15 locales
        self.assertAlmostEqual(por_etapa["B01"]["usd_api"], 0.15, places=6)

    def test_6_ventana(self):
        ruta = self.escribir("sesiones/sesion-A.jsonl", [
            usuario("2026-10-09T12:00:00.000Z"),
            tiempos("2026-10-09T12:00:01.000Z"),
            asistente("msg-dentro", DIA, entrada=1_000_000, lectura=2_000_000, salida=100_000),
            asistente("msg-despues", "2026-10-09T23:30:00.000Z", entrada=1_000_000, salida=100_000),
        ])
        self.simple()

        d = self.datos(correr(self.video, self.costos(), registro=[ruta]))

        self.assertEqual(d["por_modelo"]["deepseek-flash"]["mensajes"], 1)   # el de después, no
        self.assertAlmostEqual(d["usd_api"], 0.216, places=6)

    def test_6b_sin_aprobacion(self):
        self.anotar([self.etapa("B01", "2026-10-09T10:00:00-03:00", "2026-10-09T10:30:00-03:00"),
                     self.etapa("B02", "2026-10-09T10:40:00-03:00", None, vuelta=1)],
                    "2026-10-09T10:00:00-03:00", None)
        ruta = self.escribir("sesiones/sesion-A.jsonl", [
            usuario("2026-10-09T12:00:00.000Z"),
            tiempos("2026-10-09T12:00:01.000Z"),
            asistente("msg-dentro", "2026-10-09T13:10:00.000Z", entrada=1_000_000, salida=0),
            asistente("msg-despues", "2026-10-09T13:35:00.000Z", entrada=1_000_000, salida=0),
        ])

        r = correr(self.video, self.costos(), registro=[ruta])
        d = self.datos(r)

        self.assertFalse(d["ventana"]["aprobado"])
        self.assertEqual(d["por_modelo"]["deepseek-flash"]["mensajes"], 1)   # hasta el último fin
        self.assertTrue(any("sin aprobación de B11" in a for a in d["avisos"]), d["avisos"])

    def test_10_modelo_sin_precio(self):
        ruta = self.escribir("sesiones/sesion-A.jsonl", [
            usuario("2026-10-09T12:00:00.000Z"),
            tiempos("2026-10-09T12:00:01.000Z"),
            asistente("msg-1", DIA, entrada=1_000_000, lectura=2_000_000, salida=100_000),
            asistente("msg-raro", "2026-10-09T14:01:00.000Z", modelo="modelo-raro-x",
                      entrada=1_000_000, salida=1_000_000),
        ])
        self.simple()

        d = self.datos(correr(self.video, self.costos(), registro=[ruta]))

        self.assertIsNone(d["por_modelo"]["modelo-raro-x"]["usd_api"])
        self.assertEqual(d["por_modelo"]["modelo-raro-x"]["entrada"], 1_000_000)
        self.assertAlmostEqual(d["usd_api"], 0.216, places=6)      # solo el que tiene precio
        self.assertIn("modelo sin precio: modelo-raro-x", d["avisos"])

    def test_17_idempotencia(self):
        ruta = self.escribir("sesiones/sesion-A.jsonl", [
            usuario("2026-10-09T12:00:00.000Z"),
            tiempos("2026-10-09T12:00:01.000Z"),
            asistente("msg-1", DIA, entrada=1_000_000, lectura=2_000_000, salida=100_000),
        ])
        self.simple(trabajo_s=3000)
        costos = self.costos()

        self.datos(correr(self.video, costos, registro=[ruta]))
        primera = (self.video / "costo.json").read_text(encoding="utf-8")
        self.datos(correr(self.video, costos, registro=[ruta]))

        self.assertEqual(primera, (self.video / "costo.json").read_text(encoding="utf-8"))


class TestPlan(Base):

    def sesion_codex(self, relativa, pcts, ventana=10080, reinicios=None, mtime=MT):
        reinicios = reinicios or [1793852963] * len(pcts)
        lineas = [tiempos("2026-10-09T12:00:01.000Z"), turn_context("2026-10-09T12:00:05.000Z")]
        total = [0, 0, 0]
        for i, pct in enumerate(pcts, start=1):
            total = [i * 100, 0, i * 10]
            lineas.append(token_count(f"2026-10-09T13:{i:02d}:00.000Z", *total, pct=pct,
                                      ventana=ventana, reinicio=reinicios[i - 1]))
        return self.escribir(relativa, lineas, mtime=mtime)

    def test_12_prorrateo_del_registro(self):
        ruta = self.sesion_codex("sesiones/codex.jsonl", [10.0, 13.0, 16.0])
        self.simple()

        d = self.datos(correr(self.video, self.costos(), registro=[ruta]))

        p = d["prorrateo"]["codex"]
        self.assertEqual(p["fuente"], "registro")
        self.assertEqual(p["pct_usado"], 6)                        # 13 − 10 y 16 − 13
        self.assertEqual(p["ventana_min"], 10080)
        self.assertEqual(p["usd_mes"], 20)
        self.assertAlmostEqual(p["usd"], 20 * 0.06 * 10080 / 43830, delta=0.0001)
        self.assertAlmostEqual(d["usd_pagado"], p["usd"], places=6)

    def test_12b_prorrateo_en_la_consola(self):
        ruta = self.sesion_codex("sesiones/codex.jsonl", [10.0, 13.0, 16.0])
        self.simple()

        r = correr(self.video, self.costos(), registro=[ruta])
        self.datos(r)

        self.assertIn("plan codex: 6.0 % de la ventana de 7 días", texto(r))
        self.assertIn("(registro)", texto(r))

    def test_13_reinicio(self):
        ruta = self.sesion_codex("sesiones/codex.jsonl", [95.0, 98.0, 4.0],
                                 reinicios=[1793852963, 1793852963, 1793853000])
        self.simple()

        d = self.datos(correr(self.video, self.costos(), registro=[ruta]))

        self.assertEqual(d["prorrateo"]["codex"]["pct_usado"], 7)   # 3 antes del reinicio + 4
        self.assertTrue(any("reinició" in a for a in d["avisos"]), d["avisos"])

    def test_14_limite_declarado(self):
        ruta = self.escribir("sesiones/sesion-A.jsonl", [
            usuario("2026-10-09T12:00:00.000Z"),
            tiempos("2026-10-09T12:00:01.000Z"),
            asistente("msg-1", DIA, modelo="claude-opus-5-5", entrada=10_000, salida=1_000),
        ])
        costos = self.costos()
        self.simple()

        d = self.datos(correr(self.video, costos, *limite("claude-pro", 12, 18), registro=[ruta]))

        p = d["prorrateo"]["claude-pro"]
        self.assertEqual((p["fuente"], p["pct_usado"]), ("declarado", 6))
        self.assertAlmostEqual(p["usd"], 20 * 0.06 * 10080 / 43830, delta=0.0001)
        self.assertAlmostEqual(d["usd_pagado"], p["usd"], places=6)

        r = correr(self.video, costos, *limite("claude-pro", 18, 12), registro=[ruta])
        self.assertEqual(r.returncode, 2, texto(r))
        self.assertIn("--limite", texto(r))

    def test_15_compartido(self):
        """`otras_sesiones` sale de los patrones: acá no se pasa `--registro`."""
        otra = self.escribir("otros/otra.jsonl", [
            turn_context("2026-10-09T13:00:05.000Z"),
            token_count("2026-10-09T13:10:00.000Z", 500, 0, 50, pct=40.0, ventana=10080),
        ])
        ruta = self.sesion_codex("sesiones/codex.jsonl", [10.0, 13.0])
        costos = self.costos(self.patron("codex"))
        self.simple()

        d = self.datos(correr(self.video, costos))

        self.assertEqual(d["prorrateo"]["codex"]["fuente"], "registro")
        self.assertTrue(d["prorrateo"]["codex"]["compartido"])
        self.assertAlmostEqual(d["prorrateo"]["codex"]["usd"], 20 * 0.03 * 10080 / 43830,
                               delta=0.0001)
        self.assertTrue(any("incluye otras sesiones" in a for a in d["avisos"]), d["avisos"])
        self.assertNotIn(str(otra), [s["ruta"] for s in d["sesiones"]])

    def test_16_ventana_de_30_dias(self):
        ruta = self.sesion_codex("sesiones/codex.jsonl", [18.0, 21.0], ventana=43200)
        self.simple()

        d = self.datos(correr(self.video, self.costos(), registro=[ruta]))

        p = d["prorrateo"]["codex"]
        self.assertEqual((p["pct_usado"], p["ventana_min"]), (3, 43200))
        self.assertAlmostEqual(p["usd"], 20 * 0.03 * 43200 / 43830, delta=0.0001)

    def test_compartido_por_dos_videos(self):
        """Una sesión del video que corrió `tiempos.py` para dos videos: el % es un máximo."""
        otro = VIDEO + "-otro"
        listado = f"git status: videos\\{VIDEO}/ y videos\\{otro}/"
        ruta = self.escribir("sesiones/sesion-A.jsonl", [
            usuario("2026-10-09T12:00:00.000Z", CWD, listado),
            tiempos("2026-10-09T12:00:01.000Z", VIDEO, CWD),
            tiempos("2026-10-09T12:00:02.000Z", otro, CWD),
            turn_context("2026-10-09T13:00:05.000Z"),
            token_count("2026-10-09T13:10:00.000Z", 500, 0, 50, pct=10.0, ventana=10080),
            token_count("2026-10-09T13:20:00.000Z", 900, 0, 90, pct=13.0, ventana=10080),
        ])
        self.simple()

        d = self.datos(correr(self.video, self.costos(), registro=[ruta]))

        self.assertTrue(d["prorrateo"]["codex"]["compartido"])
        self.assertIn(f"sesión compartida: {ruta} trabajó también {otro}", d["avisos"])


class TestFuentes(Base):

    def test_7_declarado(self):
        self.simple()

        d = self.datos(correr(self.video, self.costos(),
                              *declarar("deepseek-flash", entrada=1_000_000, lectura=2_000_000,
                                        salida=100_000)))

        self.assertEqual(d["fuente"], "declarado")
        m = d["por_modelo"]["deepseek-flash"]
        self.assertEqual((m["mensajes"], m["cache_escritura_5m"]), (1, 0))
        self.assertAlmostEqual(d["usd_api"], 0.216, places=6)
        self.assertAlmostEqual(d["usd_pagado"], 0.216, places=6)
        self.assertNotIn("usd_por_min_trabajo", d)

    def test_8_estimado(self):
        self.simple(trabajo_s=3000)

        d = self.datos(correr(self.video, self.costos(), "--modelo", "deepseek-flash"))

        self.assertEqual(d["fuente"], "estimado")
        self.assertAlmostEqual(d["usd_api"], 0.30, places=6)       # 50 min × 0,006
        self.assertEqual(len(d["rango_usd"]), 2)
        self.assertAlmostEqual(d["rango_usd"][0], 0.15, places=6)
        self.assertAlmostEqual(d["rango_usd"][1], 0.45, places=6)

    def test_9_sin_dato(self):
        self.simple()

        r = correr(self.video, self.costos())
        d = self.datos(r, 0)

        self.assertEqual(d["fuente"], "sin_dato")
        self.assertIsNone(d["usd_api"])
        self.assertTrue(any("no hay registro del programa ni gasto declarado ni tasa" in a
                            for a in d["avisos"]), d["avisos"])

    def test_11_sin_tiempos(self):
        r = correr(self.video, self.costos())

        self.assertEqual(r.returncode, 2, texto(r))
        self.assertIn("falta tiempos.json: corre tiempos.py --resumen", texto(r))
        self.assertFalse((self.video / "costo.json").is_file())

    def test_sin_registro_y_con_modelo_sin_tasa(self):
        """`--modelo` sin tasa en `tasas` no inventa un número: queda `sin_dato`."""
        self.simple(trabajo_s=3000)

        d = self.datos(correr(self.video, self.costos(), "--modelo", "claude-opus-5-5"))

        self.assertEqual(d["fuente"], "sin_dato")
        self.assertIsNone(d["usd_api"])
        self.assertIn("no hay registro del programa ni gasto declarado ni tasa para claude-opus-5-5",
                      d["avisos"])


class TestLimiteSinRegistro(Base):
    """El % del plan que Pablo dice a mano (S-150) vale aunque no haya registro de sesión.

    Las conversaciones de la app de escritorio corren en la nube y no dejan registro en la PC: el
    % semanal del menú del plan llega por `--limite` y el trabajo de la ventana se estima con
    `--modelo` y la tasa del modelo."""

    # La tasa de opus no está en TASAS (el test de `sin tasa` la necesita ausente): va por acá.
    TASAS_CON_OPUS = {**TASAS, "claude-opus-5-5": {"usd_por_min": 0.058, "margen": 0.5}}

    def test_estimado_de_un_plan_con_limite(self):
        self.simple(trabajo_s=3000)                       # 50 min de trabajo

        r = correr(self.video, self.costos(tasas=self.TASAS_CON_OPUS), "--modelo", "claude-opus-5-5",
                   *limite("claude-pro", 12, 18))
        d = self.datos(r)

        self.assertEqual(d["fuente"], "estimado")
        self.assertAlmostEqual(d["usd_api"], 2.90, places=6)              # 50 min × 0,058
        self.assertAlmostEqual(d["usd_plan_equivalente"], 2.90, places=6)
        p = d["prorrateo"]["claude-pro"]
        self.assertEqual((p["fuente"], p["pct_usado"], p["ventana_min"]), ("declarado", 6, 10080))
        self.assertAlmostEqual(p["usd"], 20 * 0.06 * 10080 / 43830, delta=0.0001)
        self.assertAlmostEqual(d["usd_pagado"], p["usd"], places=6)       # el plan, no la API
        self.assertIn("plan claude-pro: 6.0 % de la ventana de 7 días = 0.28 USD (declarado)",
                      texto(r))

    def test_sin_dato_con_limite(self):
        self.simple()

        r = correr(self.video, self.costos(), *limite("claude-pro", 12, 18))
        d = self.datos(r)

        self.assertEqual(d["fuente"], "sin_dato")
        self.assertIsNone(d["usd_api"])
        p = d["prorrateo"]["claude-pro"]
        self.assertEqual((p["fuente"], p["pct_usado"]), ("declarado", 6))
        self.assertAlmostEqual(p["usd"], 20 * 0.06 * 10080 / 43830, delta=0.0001)
        self.assertAlmostEqual(d["usd_pagado"], p["usd"], places=6)
        self.assertIn("(declarado)", texto(r))

    def test_plan_desconocido(self):
        self.simple()

        r = correr(self.video, self.costos(), *limite("no-existe", 12, 18))

        self.assertEqual(r.returncode, 2, texto(r))
        self.assertIn("plan desconocido: no-existe", texto(r))

    def test_estimado_de_un_plan_sin_limite(self):
        self.simple(trabajo_s=3000)

        r = correr(self.video, self.costos(tasas=self.TASAS_CON_OPUS), "--modelo", "claude-opus-5-5")
        d = self.datos(r)

        self.assertEqual(d["fuente"], "estimado")
        self.assertAlmostEqual(d["usd_api"], 2.90, places=6)
        self.assertEqual(d["prorrateo"]["claude-pro"]["fuente"], "sin_dato")
        self.assertIsNone(d["prorrateo"]["claude-pro"]["usd"])
        self.assertEqual(d["usd_pagado"], 0)              # sin % no se puede prorratear
        self.assertIn("sin dato del %", texto(r))

    def test_manual_idempotente(self):
        """Dos corridas del camino manual dejan el mismo `costo.json` byte a byte."""
        self.simple()
        costos = self.costos()

        self.datos(correr(self.video, costos, *limite("claude-pro", 12, 18)))
        primera = (self.video / "costo.json").read_text(encoding="utf-8")
        d = self.datos(correr(self.video, costos, *limite("claude-pro", 12, 18)))

        self.assertEqual(primera, (self.video / "costo.json").read_text(encoding="utf-8"))
        self.assertAlmostEqual(d["usd_pagado"], 20 * 0.06 * 10080 / 43830, delta=0.0001)


class TestRegistroPorNombre(Base):

    def test_criterio_por_nombre(self):
        """Sin ninguna sesión que corra `tiempos.py`: valen las que nombran el video, y se avisa.

        El criterio sale de los patrones, así que no se pasa `--registro` (con eso sería
        `registro`, que es lo que prueban los tests de arriba)."""
        ruta = self.escribir("sesiones/sesion-A.jsonl", [
            usuario("2026-10-09T12:00:00.000Z",
                    contenido=f"mira videos\\{VIDEO}\\tiempos.json"),
            asistente("msg-1", DIA, entrada=1_000_000, lectura=2_000_000, salida=100_000),
        ])
        self.simple()

        r = correr(self.video, self.costos(self.patron()))
        d = self.datos(r)

        self.assertEqual([Path(s["ruta"]) for s in d["sesiones"]], [ruta])
        self.assertAlmostEqual(d["usd_api"], 0.216, places=6)
        self.assertTrue(any("porque nombran el video" in a for a in d["avisos"]), d["avisos"])
        self.assertIn("ninguna sesión corrió tiempos.py", texto(r))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    unittest.main()
