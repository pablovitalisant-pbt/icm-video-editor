"""Tests de registros.py (S-148): los tokens que gastó el agente en un video, leídos del
registro que deja el programa que lo corrió.

Todo se prueba por la línea de comandos, con archivos `.jsonl` sintéticos en una carpeta
temporal con espacio, tilde y ñ (nunca material real de Pablo). Los dos formatos imitan la
forma real medida el 2026-10-13 en el PC de Pablo:
`~/.claude/projects/<proyecto>/<sesion>.jsonl` y `~/.codex/sessions/<año>/<mes>/<día>/*.jsonl`.
Una sesión es del video cuando alguna de sus líneas trae el comando de `tiempos.py` para ese
video: las que solo lo nombran (un `git status`, un `ls` de `videos/`) no son suyas.
"""

import json
import os
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]              # _sistema/herramientas
REGISTROS = RAIZ / "registros.py"

VIDEO = "pbravo-medicina-reel"
CWD = "C:\\Users\\pablo\\Documents\\icm-video-editor\\videos\\pbravo-medicina-reel"
CWD_OTRO = "C:\\Users\\pablo\\Documents\\icm-video-editor"
# 2026-10-09 10:00 y 11:00 en -03:00 = 13:00 y 14:00 UTC (los registros escriben en Z).
DESDE = "2026-10-09T10:00:00-03:00"
HASTA = "2026-10-09T11:00:00-03:00"
MT = datetime.fromisoformat("2026-10-09T13:05:00+00:00").timestamp()


def usuario(t, cwd=CWD, contenido="hola"):
    return json.dumps({"type": "user", "timestamp": t, "cwd": cwd,
                       "message": {"role": "user", "content": contenido}}, ensure_ascii=False)


def tiempos(t, id_video=VIDEO, cwd=CWD, orden="inicio B01"):
    """La línea del comando con el que el agente le anota los tiempos al video: de ahí sale de
    qué video es la sesión (`videos` son los ids para los que corrió `tiempos.py`)."""
    return usuario(t, cwd, "_sistema\\herramientas\\.venv\\Scripts\\python.exe"
                           f" _sistema\\herramientas\\tiempos.py videos\\{id_video} {orden}")


def asistente(mid, t, modelo="deepseek-v4-flash", entrada=100, salida=10, lectura=0,
              cache_5m=None, cache_1h=0, cache_total=None):
    """Una línea de Claude Code: el programa repite el mismo mensaje en varias líneas."""
    uso = {"input_tokens": entrada, "output_tokens": salida,
           "cache_read_input_tokens": lectura}
    if cache_total is None:
        uso["cache_creation"] = {"ephemeral_5m_input_tokens": cache_5m or 0,
                                 "ephemeral_1h_input_tokens": cache_1h}
    else:
        uso["cache_creation_input_tokens"] = cache_total
    return json.dumps({"type": "assistant", "timestamp": t,
                       "message": {"id": mid, "type": "message", "role": "assistant",
                                   "model": modelo, "usage": uso}}, ensure_ascii=False)


def turn_context(t, modelo="gpt-5.2-codex", cwd=CWD):
    return json.dumps({"timestamp": t, "type": "turn_context",
                       "payload": {"cwd": cwd, "model": modelo}}, ensure_ascii=False)


def token_count(t, entrada, cached, salida, rate=True, plan="plus"):
    """Un evento de Codex con el total acumulado de la sesión."""
    payload = {"type": "token_count",
               "info": {"total_token_usage": {"input_tokens": entrada,
                                              "cached_input_tokens": cached,
                                              "output_tokens": salida,
                                              "reasoning_output_tokens": 0}}}
    if rate:
        payload["rate_limits"] = {"primary": {"used_percent": 12.0, "window_minutes": 43200,
                                              "resets_at": 1793852963}, "plan_type": plan}
    return json.dumps({"timestamp": t, "type": "event_msg", "payload": payload},
                      ensure_ascii=False)


def correr(id_video, desde, hasta, costos, salida, *registros):
    if not REGISTROS.is_file():
        raise AssertionError(f"falta {REGISTROS.name}")
    extra = [arg for r in registros for arg in ("--registro", str(r))]
    return subprocess.run(
        [sys.executable, str(REGISTROS), id_video, desde, hasta, str(costos), str(salida), *extra],
        capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=180)


def texto(r):
    return (r.stdout or "") + (r.stderr or "")


def cargar_modulo():
    if not REGISTROS.is_file():
        raise AssertionError(f"falta {REGISTROS.name}")
    spec = spec_from_file_location("registros", REGISTROS)
    modulo = module_from_spec(spec)
    spec.loader.exec_module(modulo)
    return modulo


class Base(unittest.TestCase):

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.base = Path(self._tmp.name) / "registro ñ á"
        self.base.mkdir(parents=True, exist_ok=True)
        self.salida = Path(self._tmp.name) / "salida.json"

    def escribir(self, relativa, lineas, mtime=MT):
        ruta = self.base / relativa
        ruta.parent.mkdir(parents=True, exist_ok=True)
        ruta.write_text("\n".join(lineas) + "\n", encoding="utf-8")
        os.utime(ruta, (mtime, mtime))
        return ruta

    def costos(self, *patrones):
        ruta = Path(self._tmp.name) / "costos.json"
        ruta.write_text(json.dumps({"registros": list(patrones)}, indent=2, ensure_ascii=False),
                        encoding="utf-8")
        return ruta

    def patron(self, formato="claude-code", sub="*"):
        return {"formato": formato, "patron": str(self.base / sub / "*.jsonl")}

    def datos(self, r, codigo=0):
        self.assertEqual(r.returncode, codigo, texto(r))
        self.assertTrue(self.salida.is_file(), f"no escribió la salida: {texto(r)}")
        return json.loads(self.salida.read_text(encoding="utf-8"))

    def sesion(self, d, ruta):
        for s in d["sesiones"]:
            if Path(s["ruta"]) == ruta:
                return s
        raise AssertionError(f"no está {ruta} en {[s['ruta'] for s in d['sesiones']]}")


class TestClaudeCode(Base):

    def test_1_un_mensaje_por_id(self):
        ruta = self.escribir("proyecto-x/sesion-A.jsonl", [
            usuario("2026-10-09T12:00:00.000Z"),
            tiempos("2026-10-09T12:00:01.000Z"),
            asistente("msg-1", "2026-10-09T13:01:00.000Z", entrada=100, salida=10),
            asistente("msg-1", "2026-10-09T13:01:05.000Z", entrada=150, salida=25),
            asistente("msg-1", "2026-10-09T13:01:09.000Z", entrada=170, salida=42),
            asistente("msg-2", "2026-10-09T13:02:00.000Z", entrada=200, salida=5),
        ])
        costos = self.costos(self.patron())

        d = self.datos(correr(VIDEO, DESDE, HASTA, costos, self.salida))

        self.assertEqual(len(d["sesiones"]), 1)
        self.assertEqual(Path(d["sesiones"][0]["ruta"]), ruta)
        self.assertEqual(d["sesiones"][0]["formato"], "claude-code")
        self.assertEqual(d["sesiones"][0]["videos"], [VIDEO])
        self.assertEqual(d["criterio"], "tiempos")
        self.assertEqual([m["t"] for m in d["mensajes"]],
                         ["2026-10-09T13:01:09.000Z", "2026-10-09T13:02:00.000Z"])  # el 1.º, su última línea
        self.assertEqual([m["entrada"] for m in d["mensajes"]], [170, 200])
        self.assertEqual([m["salida"] for m in d["mensajes"]], [42, 5])
        self.assertEqual([m["modelo"] for m in d["mensajes"]], ["deepseek-v4-flash"] * 2)
        self.assertEqual([m["sesion"] for m in d["mensajes"]], [0, 0])

    def test_2_escrituras_de_cache(self):
        self.escribir("proyecto-x/sesion-A.jsonl", [
            usuario("2026-10-09T12:00:00.000Z"),
            tiempos("2026-10-09T12:00:01.000Z"),
            asistente("msg-1", "2026-10-09T13:01:00.000Z", cache_5m=30, cache_1h=70),
            asistente("msg-2", "2026-10-09T13:02:00.000Z", cache_total=50),
        ])
        costos = self.costos(self.patron())

        d = self.datos(correr(VIDEO, DESDE, HASTA, costos, self.salida))

        self.assertEqual([(m["cache_escritura_5m"], m["cache_escritura_1h"]) for m in d["mensajes"]],
                         [(30, 70), (50, 0)])

    def test_3_subagentes(self):
        ruta = self.escribir("proyecto-x/sesion-A.jsonl", [
            usuario("2026-10-09T12:00:00.000Z"),
            tiempos("2026-10-09T12:00:01.000Z"),
            asistente("msg-1", "2026-10-09T13:01:00.000Z"),
        ])
        sub = self.escribir("proyecto-x/sesion-A/subagents/agent-1.jsonl", [
            usuario("2026-10-09T12:00:00.000Z", CWD_OTRO),           # no corre tiempos.py
            asistente("msg-sub", "2026-10-09T13:02:00.000Z", entrada=300, salida=7),
        ])
        costos = self.costos(self.patron())

        r = correr(VIDEO, DESDE, HASTA, costos, self.salida)
        d = self.datos(r)

        self.assertEqual(sorted(Path(s["ruta"]) for s in d["sesiones"]), sorted([ruta, sub]))
        self.assertEqual(self.sesion(d, sub)["mensajes"], 1)
        self.assertEqual([m["entrada"] for m in d["mensajes"]], [100, 300])
        self.assertIn("OK 2 mensajes de 2 sesiones", r.stdout)

    def test_4_id_parecido(self):
        mala = self.escribir("otro/sesion-corta.jsonl", [
            usuario("2026-10-09T12:00:00.000Z", CWD + "-3"),
            tiempos("2026-10-09T12:00:01.000Z", VIDEO + "-3", CWD + "-3"),
            asistente("msg-mala", "2026-10-09T13:01:00.000Z"),
        ])
        buena = self.escribir("otro/sesion-buena.jsonl", [
            usuario("2026-10-09T12:00:00.000Z", CWD_OTRO),
            tiempos("2026-10-09T12:00:01.000Z"),
            asistente("msg-buena", "2026-10-09T13:02:00.000Z"),
        ])
        costos = self.costos(self.patron())

        d = self.datos(correr(VIDEO, DESDE, HASTA, costos, self.salida))

        self.assertEqual([Path(s["ruta"]) for s in d["sesiones"]], [buena])
        self.assertEqual(d["sesiones"][0]["videos"], [VIDEO])
        self.assertNotIn(mala, [Path(s["ruta"]) for s in d["sesiones"]])

    def test_5_ventana(self):
        self.escribir("proyecto-x/sesion-A.jsonl", [
            usuario("2026-10-09T12:00:00.000Z"),                 # el comando, fuera de la ventana
            tiempos("2026-10-09T12:00:01.000Z"),
            asistente("msg-antes", "2026-10-09T12:59:59.000Z"),
            asistente("msg-borde1", "2026-10-09T13:00:00.000Z"),
            asistente("msg-medio", "2026-10-09T13:30:00.000Z"),
            asistente("msg-borde2", "2026-10-09T14:00:00.000Z"),
            asistente("msg-despues", "2026-10-09T14:00:01.000Z"),
        ])
        costos = self.costos(self.patron())

        d = self.datos(correr(VIDEO, DESDE, HASTA, costos, self.salida))

        self.assertEqual([m["t"] for m in d["mensajes"]],
                         ["2026-10-09T13:00:00.000Z", "2026-10-09T13:30:00.000Z",
                          "2026-10-09T14:00:00.000Z"])
        self.assertEqual(len(d["sesiones"]), 1)
        self.assertEqual(d["desde"], DESDE)
        self.assertEqual(d["hasta"], HASTA)
        self.assertEqual(d["video"], VIDEO)

    def test_8_synthetic_no_cuenta(self):
        self.escribir("proyecto-x/sesion-A.jsonl", [
            usuario("2026-10-09T12:00:00.000Z"),
            tiempos("2026-10-09T12:00:01.000Z"),
            asistente("msg-syn", "2026-10-09T13:01:00.000Z", modelo="<synthetic>"),
            asistente("msg-real", "2026-10-09T13:02:00.000Z", modelo="deepseek-v4-pro"),
        ])
        costos = self.costos(self.patron())

        d = self.datos(correr(VIDEO, DESDE, HASTA, costos, self.salida))

        self.assertEqual([m["modelo"] for m in d["mensajes"]], ["deepseek-v4-pro"])

    def test_12_sin_limites(self):
        self.escribir("proyecto-x/sesion-A.jsonl", [
            usuario("2026-10-09T12:00:00.000Z"),
            tiempos("2026-10-09T12:00:01.000Z"),
            asistente("msg-1", "2026-10-09T13:01:00.000Z"),
        ])
        costos = self.costos(self.patron())

        m = self.datos(correr(VIDEO, DESDE, HASTA, costos, self.salida))["mensajes"][0]

        self.assertIn("limite_pct", m)
        self.assertIsNone(m["limite_pct"])
        self.assertIsNone(m["limite_ventana_min"])
        self.assertIsNone(m["limite_reinicio"])
        self.assertIsNone(m["plan"])

    def test_15_dos_videos_en_paralelo(self):
        """Dos sesiones de la misma ventana que listan los dos videos: cada una es del video para
        el que corrió `tiempos.py`, y de ningún otro."""
        otro = VIDEO + "-3"
        listado = f"git status: videos\\{VIDEO}/ y videos\\{otro}/"
        una = self.escribir("paralelo/una.jsonl", [
            usuario("2026-10-09T12:00:00.000Z", CWD_OTRO, listado),
            tiempos("2026-10-09T12:00:01.000Z", VIDEO, CWD_OTRO),
            asistente("msg-una", "2026-10-09T13:01:00.000Z", entrada=100, salida=10),
        ])
        dos = self.escribir("paralelo/dos.jsonl", [
            usuario("2026-10-09T12:00:00.000Z", CWD_OTRO, listado),
            tiempos("2026-10-09T12:00:01.000Z", otro, CWD_OTRO),
            asistente("msg-dos", "2026-10-09T13:02:00.000Z", entrada=200, salida=20),
        ])
        costos = self.costos(self.patron())

        d = self.datos(correr(VIDEO, DESDE, HASTA, costos, self.salida))

        self.assertEqual([Path(s["ruta"]) for s in d["sesiones"]], [una])
        self.assertEqual(self.sesion(d, una)["videos"], [VIDEO])    # no los dos que nombra
        self.assertEqual([m["entrada"] for m in d["mensajes"]], [100])
        self.assertEqual(d["criterio"], "tiempos")
        self.assertEqual(d["otras_sesiones"]["n"], 1)               # la del otro video

        otra = self.datos(correr(otro, DESDE, HASTA, costos, self.salida))
        self.assertEqual([Path(s["ruta"]) for s in otra["sesiones"]], [dos])
        self.assertEqual(self.sesion(otra, dos)["videos"], [otro])


class TestCodex(Base):

    def test_6_acumulado_y_limites(self):
        self.escribir("codex/rollout-2026-10-09.jsonl", [
            tiempos("2026-10-09T13:00:01.000Z"),
            turn_context("2026-10-09T13:05:00.000Z"),
            token_count("2026-10-09T13:10:00.000Z", 100, 40, 10),
            token_count("2026-10-09T13:20:00.000Z", 300, 200, 30),
            token_count("2026-10-09T13:30:00.000Z", 300, 200, 30),   # repetido: no es mensaje
        ])
        costos = self.costos(self.patron("codex"))

        d = self.datos(correr(VIDEO, DESDE, HASTA, costos, self.salida))

        self.assertEqual(d["sesiones"][0]["formato"], "codex")
        self.assertEqual([(m["entrada"], m["cache_lectura"], m["salida"]) for m in d["mensajes"]],
                         [(60, 40, 10), (40, 160, 20)])
        self.assertEqual([m["t"] for m in d["mensajes"]],
                         ["2026-10-09T13:10:00.000Z", "2026-10-09T13:20:00.000Z"])
        self.assertEqual([m["modelo"] for m in d["mensajes"]], ["gpt-5.2-codex"] * 2)
        for m in d["mensajes"]:
            self.assertEqual(m["cache_escritura_5m"], 0)
            self.assertEqual(m["cache_escritura_1h"], 0)
            self.assertEqual(m["limite_pct"], 12.0)
            self.assertEqual(m["limite_ventana_min"], 43200)
            self.assertEqual(m["limite_reinicio"], "2026-11-05T04:29:23Z")
            self.assertEqual(m["plan"], "plus")


class TestCasosRaros(Base):

    def test_7_linea_rota(self):
        self.escribir("proyecto-x/sesion-A.jsonl", [
            usuario("2026-10-09T12:00:00.000Z"),
            tiempos("2026-10-09T12:00:01.000Z"),
            asistente("msg-1", "2026-10-09T13:01:00.000Z"),
            '{"type": "assistant", "timestamp": "2026-10-09T13:20:00.000Z", "message": {"usage": {"inp',
            asistente("msg-2", "2026-10-09T13:02:00.000Z"),
        ])
        costos = self.costos(self.patron())

        d = self.datos(correr(VIDEO, DESDE, HASTA, costos, self.salida))

        self.assertEqual(len(d["mensajes"]), 2)
        self.assertEqual(d["sesiones"][0]["lineas_rotas"], 1)

    def test_9_sin_sesiones(self):
        costos = self.costos(self.patron())

        r = correr(VIDEO, DESDE, HASTA, costos, self.salida)
        d = self.datos(r)

        self.assertEqual(d["sesiones"], [])
        self.assertEqual(d["mensajes"], [])
        self.assertEqual(d["otras_sesiones"], {"n": 0, "rutas": []})
        self.assertIn("OK 0 mensajes de 0 sesiones", r.stdout)

    def test_10_registro_explicito(self):
        cc = self.escribir("afuera/cc.jsonl", [
            asistente("msg-1", "2026-10-09T13:01:00.000Z", entrada=11, salida=2),
        ])
        cx = self.escribir("afuera/cx.jsonl", [
            turn_context("2026-10-09T13:05:00.000Z"),
            token_count("2026-10-09T13:10:00.000Z", 100, 40, 10),
        ])
        costos = self.costos(self.patron(sub="no-existe"))

        d = self.datos(correr(VIDEO, DESDE, HASTA, costos, self.salida, cc, cx))

        self.assertEqual(sorted((Path(s["ruta"]), s["formato"]) for s in d["sesiones"]),
                         sorted([(cc, "claude-code"), (cx, "codex")]))
        self.assertEqual([(m["entrada"], m["sesion"]) for m in d["mensajes"]],
                         sorted([(11, 0), (60, 1)]))

    def test_17_registro_explicito_no_pierde_las_otras(self):
        """Con `--registro` se leen esas rutas, pero `otras_sesiones` sale igual de los patrones de
        `costos.json`: las que tienen mensajes en la ventana y no son ninguna de esas rutas."""
        cc = self.escribir("afuera/cc.jsonl", [
            asistente("msg-1", "2026-10-09T13:01:00.000Z", entrada=11, salida=2),
        ])
        otra = self.escribir("otros/otra-dentro.jsonl", [
            usuario("2026-10-09T12:00:00.000Z", CWD_OTRO),
            asistente("msg-otra", "2026-10-09T13:30:00.000Z"),
        ])
        self.escribir("otros/otra-fuera.jsonl", [
            usuario("2026-10-09T12:00:00.000Z", CWD_OTRO),
            asistente("msg-vieja", "2026-10-09T09:00:00.000Z"),      # fuera de la ventana
        ])
        costos = self.costos(self.patron(sub="otros"))

        d = self.datos(correr(VIDEO, DESDE, HASTA, costos, self.salida, cc))

        self.assertEqual(d["otras_sesiones"]["n"], 1)
        self.assertEqual([Path(x) for x in d["otras_sesiones"]["rutas"]], [otra])
        self.assertEqual([Path(s["ruta"]) for s in d["sesiones"]], [cc])   # la ruta, y nada más
        self.assertEqual(d["criterio"], "registro")

    def test_18_registro_explicito_es_su_propio_criterio(self):
        """Con `--registro` el criterio es `registro` (no el de respaldo) y no hay aviso; una ruta
        que además está en los patrones va en `sesiones` y no se cuenta como sesión ajena."""
        cc = self.escribir("proyecto-x/cc.jsonl", [
            usuario("2026-10-09T12:00:00.000Z", CWD),
            asistente("msg-1", "2026-10-09T13:01:00.000Z", entrada=11, salida=2),
        ])
        otra = self.escribir("proyecto-x/otra.jsonl", [
            usuario("2026-10-09T12:00:00.000Z", CWD_OTRO),
            asistente("msg-otra", "2026-10-09T13:30:00.000Z"),
        ])
        costos = self.costos(self.patron())

        r = correr(VIDEO, DESDE, HASTA, costos, self.salida, cc)
        d = self.datos(r)

        self.assertEqual(d["criterio"], "registro")
        self.assertNotIn("ninguna sesión corrió tiempos.py", texto(r))
        self.assertEqual([Path(s["ruta"]) for s in d["sesiones"]], [cc])
        self.assertEqual(d["otras_sesiones"]["n"], 1)
        self.assertEqual([Path(x) for x in d["otras_sesiones"]["rutas"]], [otra])

    def test_11_otras_sesiones(self):
        self.escribir("proyecto-x/sesion-A.jsonl", [
            usuario("2026-10-09T12:00:00.000Z"),
            tiempos("2026-10-09T12:00:01.000Z"),
            asistente("msg-1", "2026-10-09T13:01:00.000Z"),
        ])
        dentro = self.escribir("otros/otra-dentro.jsonl", [
            usuario("2026-10-09T12:00:00.000Z", CWD_OTRO),
            asistente("msg-otra", "2026-10-09T13:30:00.000Z"),
        ])
        self.escribir("otros/otra-fuera.jsonl", [
            usuario("2026-10-09T12:00:00.000Z", CWD_OTRO),
            asistente("msg-vieja", "2026-10-09T09:00:00.000Z"),
        ])
        costos = self.costos(self.patron())

        d = self.datos(correr(VIDEO, DESDE, HASTA, costos, self.salida))

        self.assertEqual(d["otras_sesiones"]["n"], 1)
        self.assertEqual([Path(r) for r in d["otras_sesiones"]["rutas"]], [dentro])
        self.assertEqual(len(d["sesiones"]), 1)                 # la que corrió tiempos.py, sola

    def test_16_criterio_de_respaldo_por_nombre(self):
        """Sin ninguna sesión que corra `tiempos.py` para el video: valen las que lo nombran, y la
        salida lo dice."""
        ruta = self.escribir("proyecto-x/sesion-A.jsonl", [
            usuario("2026-10-09T12:00:00.000Z"),
            asistente("msg-1", "2026-10-09T13:01:00.000Z"),
        ])
        costos = self.costos(self.patron())

        r = correr(VIDEO, DESDE, HASTA, costos, self.salida)
        d = self.datos(r)

        self.assertEqual([Path(s["ruta"]) for s in d["sesiones"]], [ruta])
        self.assertEqual(d["criterio"], "nombra")
        self.assertIn(f"ninguna sesión corrió tiempos.py para {VIDEO}: se usan las que lo nombran",
                      texto(r))


class TestModulo(Base):

    def test_13_lo_mismo_que_el_json(self):
        self.escribir("proyecto-x/sesion-A.jsonl", [
            usuario("2026-10-09T12:00:00.000Z"),
            tiempos("2026-10-09T12:00:01.000Z"),
            asistente("msg-1", "2026-10-09T13:01:00.000Z"),
            asistente("msg-2", "2026-10-09T13:02:00.000Z", entrada=200, salida=5),
        ])
        costos = self.costos(self.patron())

        del_json = self.datos(correr(VIDEO, DESDE, HASTA, costos, self.salida))
        del_modulo = cargar_modulo().leer_registros(VIDEO, DESDE, HASTA, costos)

        self.assertEqual(del_modulo, del_json)

    def test_14_desde_sin_desfase_es_hora_local(self):
        # `tiempos.json` (S-130) escribe las horas locales sin desfase: ahí no hay zona que
        # comparar, y las horas del video son las de esta PC.
        local = datetime.now().astimezone().tzinfo
        base = datetime(2026, 10, 9, 10, 0, 0, tzinfo=local)
        dentro = (base + timedelta(minutes=30)).astimezone(timezone.utc)
        fuera = (base + timedelta(hours=3)).astimezone(timezone.utc)
        self.escribir("proyecto-x/sesion-A.jsonl", [
            usuario("2026-10-09T12:00:00.000Z"),
            tiempos("2026-10-09T12:00:01.000Z"),
            asistente("msg-dentro", dentro.strftime("%Y-%m-%dT%H:%M:%S.000Z")),
            asistente("msg-fuera", fuera.strftime("%Y-%m-%dT%H:%M:%S.000Z")),
        ], mtime=(base + timedelta(minutes=5)).timestamp())
        costos = self.costos(self.patron())

        d = self.datos(correr(VIDEO, base.replace(tzinfo=None).isoformat(),
                              (base + timedelta(hours=1)).replace(tzinfo=None).isoformat(),
                              costos, self.salida))

        self.assertEqual([m["t"] for m in d["mensajes"]],
                         [dentro.strftime("%Y-%m-%dT%H:%M:%S.000Z")])


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    unittest.main()
