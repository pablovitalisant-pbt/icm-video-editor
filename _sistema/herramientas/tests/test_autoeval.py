"""Autoevaluación del candidato: bordes, muestras y medidas (S-097).

Medios sintéticos: el candidato es testsrc2 + sine, los JSON se arman acá.
"""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

AUTOEVAL = Path(__file__).resolve().parents[1] / "autoeval.py"
RAIZ = "graficos/autoeval"
BORDES = ("01", "02", "03")
MUESTRAS = ("inicio", "fin", "medio-1", "medio-2", "medio-3")


def correr(carpeta, pasada=1):
    return subprocess.run(
        [sys.executable, str(AUTOEVAL), str(carpeta), "--pasada", str(pasada)],
        capture_output=True, text=True, encoding="utf-8", errors="replace")


def _candidato(carpeta, segundos=12.0, filtro=None, sin_audio=False):
    destino = carpeta / "render" / "candidato.mp4"
    destino.parent.mkdir(parents=True, exist_ok=True)
    orden = ["ffmpeg", "-y", "-v", "error", "-f", "lavfi",
             "-i", "testsrc2=size=360x640:rate=30"]
    if not sin_audio:
        orden += ["-f", "lavfi", "-i", "sine=frequency=440:sample_rate=48000"]
    orden += ["-t", str(segundos), "-c:v", "libx264", "-pix_fmt", "yuv420p"]
    if sin_audio:
        orden += ["-an"]
    else:
        orden += ["-c:a", "aac"]
        if filtro:
            orden += ["-af", filtro]
    orden += [str(destino)]
    subprocess.run(orden, check=True, capture_output=True)
    return destino


def _recandidato(carpeta, filtro=None, perdida=True):
    """Vuelve a renderizar el candidato con un filtro de video (S-135).

    Con `perdida=False` el codificador no pierde nada: dos renders del mismo
    cuadro dan los mismos píxeles y se mide solo el cambio buscado.
    """
    destino = carpeta / "render" / "candidato.mp4"
    destino.parent.mkdir(parents=True, exist_ok=True)
    orden = ["ffmpeg", "-y", "-v", "error", "-f", "lavfi",
             "-i", "testsrc2=size=360x640:rate=30",
             "-f", "lavfi", "-i", "sine=frequency=440:sample_rate=48000"]
    if filtro:
        orden += ["-vf", filtro]
    orden += ["-t", "12.0", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac"]
    if not perdida:
        orden += ["-qp", "0"]
    subprocess.run(orden + [str(destino)], check=True, capture_output=True)


def _caja(lado, desde, hasta):
    """Un cuadrado de color nuevo en el cuadro, del segundo `desde` al `hasta` (S-135)."""
    return (f"drawbox=x=150:y=290:w={lado}:h={lado}:color=red@1:t=fill:"
            f"enable='between(t,{desde},{hasta})'")


def _escribir(ruta, datos):
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_text(json.dumps(datos, ensure_ascii=False), encoding="utf-8")


def _cortes(carpeta, tramos=((0.0, 4.0), (4.0, 8.0), (8.0, 12.0))):
    segmentos = [{"montaje_desde": d, "montaje_hasta": h, "tramo": i + 1,
                  "corte_antes": "inicio" if i == 0 else "corte"}
                 for i, (d, h) in enumerate(tramos)]
    _escribir(carpeta / "montaje" / "cortes.json",
              {"segmentos": segmentos,
               "palabras": [{"texto": "hola", "montaje_inicio": 0.0, "montaje_fin": 0.5}]})


def _paquetes(carpeta, graficos=(("g01", 0.0, 4.2), ("g02", 8.0, 12.0)), duracion=12.0):
    _escribir(carpeta / "graficos" / "paquetes.json",
              {"duracion_s": duracion,
               "graficos": [{"id": g[0], "desde_s": g[1], "hasta_s": g[2],
                             "golpes": [{"n": 1, "t": g[1], "palabra": "hola", "texto": "HOLA"}]}
                            for g in graficos]})


def _caso(nombre="caso", **cambios):
    carpeta = Path(tempfile.mkdtemp(prefix="autoeval-")) / nombre
    carpeta.mkdir(parents=True, exist_ok=True)
    _candidato(carpeta, **cambios.get("candidato", {}))
    if cambios.get("cortes", True):
        _cortes(carpeta, cambios.get("tramos", ((0.0, 4.0), (4.0, 8.0), (8.0, 12.0))))
    if cambios.get("paquetes", True):
        _paquetes(carpeta, cambios.get("graficos", (("g01", 0.0, 4.2), ("g02", 8.0, 12.0))),
                  cambios.get("duracion", 12.0))
    return carpeta


def _puntos(carpeta, pasada=1):
    return json.loads((carpeta / RAIZ / f"p{pasada}" / "puntos.json").read_text(encoding="utf-8"))


def _revision(carpeta, pasada=1):
    return json.loads((carpeta / RAIZ / f"p{pasada}" / "revision.json").read_text(encoding="utf-8"))


def _por_id(puntos, lista):
    return {e["id"]: e for e in puntos[lista]}


class Autoeval(unittest.TestCase):

    def test_1_humo(self):
        c = _caso()
        r = correr(c)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("OK pasada 1", r.stdout)
        p = _puntos(c)
        self.assertEqual([b["id"] for b in p["bordes"]],
                         ["g01-entra", "corte-1+g01-sale", "corte-2+g02-entra"])
        self.assertEqual([b["nn"] for b in p["bordes"]], ["01", "02", "03"])
        self.assertEqual((p["bordes"][0]["desde"], p["bordes"][0]["hasta"]), (0.0, 1.5))
        self.assertEqual((p["bordes"][1]["desde"], p["bordes"][1]["hasta"]), (2.5, 5.7))
        self.assertIn("corte", p["bordes"][1]["que"][0])
        self.assertEqual(len(p["bordes"][1]["que"]), 2)
        self.assertIn(0.0, p["bordes"][0]["marcas"])
        self.assertEqual(len(p["bordes"]), 3, "no debe haber g02-sale: termina al final del video")
        for b in p["bordes"]:
            self.assertTrue((c / RAIZ / "p1" / b["imagen"]).exists(), b["imagen"])

    def test_2_juntar(self):
        c = _caso(tramos=((0.0, 12.0),),
                  graficos=((("g01"), 2.0, 2.3), (("g02"), 2.6, 2.9), (("g03"), 3.5, 3.8)))
        self.assertEqual(correr(c).returncode, 0)
        bordes = _puntos(c)["bordes"]
        self.assertEqual(len(bordes), 2)
        self.assertEqual(bordes[0]["id"], "g01-entra+g01-sale+g02-entra+g02-sale")
        self.assertEqual((bordes[0]["t"], bordes[0]["desde"], bordes[0]["hasta"]), (2.0, 0.5, 4.4))
        self.assertEqual(bordes[1]["id"], "g03-entra+g03-sale")
        self.assertEqual((bordes[1]["desde"], bordes[1]["hasta"]), (2.0, 5.3))

    def test_3_muestras(self):
        c = _caso()
        self.assertEqual(correr(c).returncode, 0)
        p = _puntos(c)
        muestras = _por_id(p, "muestras")
        self.assertEqual(set(muestras), {"inicio", "fin", "medio-1", "medio-2", "medio-3"})
        self.assertEqual((muestras["inicio"]["desde"], muestras["inicio"]["hasta"]), (0.0, 2.0))
        self.assertEqual((muestras["fin"]["desde"], muestras["fin"]["hasta"]), (10.0, 12.0))
        self.assertEqual((muestras["medio-1"]["desde"], muestras["medio-1"]["hasta"]), (2.0, 4.0))
        self.assertEqual((muestras["medio-2"]["desde"], muestras["medio-2"]["hasta"]), (5.0, 7.0))
        self.assertEqual((muestras["medio-3"]["desde"], muestras["medio-3"]["hasta"]), (8.0, 10.0))
        for m in p["muestras"]:
            self.assertTrue((c / RAIZ / "p1" / m["imagen"]).exists(), m["imagen"])

    def test_4_revision_no_se_pisa(self):
        c = _caso()
        self.assertEqual(correr(c).returncode, 0)
        rev = _revision(c)
        self.assertEqual(set(rev["bordes"]), {"01", "02", "03"})
        self.assertEqual(set(rev["muestras"]), {"inicio", "fin", "medio-1", "medio-2", "medio-3"})
        self.assertTrue(all(v is None for v in list(rev["bordes"].values()) + list(rev["muestras"].values())))
        rev["bordes"]["02"] = {"juicio": "ok"}
        _escribir(c / RAIZ / "p1" / "revision.json", rev)
        self.assertEqual(correr(c).returncode, 0)
        self.assertEqual(_revision(c)["bordes"]["02"], {"juicio": "ok"})

    def test_5_pasadas(self):
        c = _caso()
        for pasada in (0, 4):
            r = correr(c, pasada)
            self.assertEqual(r.returncode, 2, r.stdout)
            self.assertIn("la autoevaluación tiene máximo 3 pasadas", r.stdout)
        r = correr(c, 2)
        self.assertEqual(r.returncode, 2, r.stdout)
        self.assertIn("falta la pasada 1", r.stdout)
        self.assertFalse((c / RAIZ / "p2").exists())

    def test_6_duracion(self):
        c = _caso(duracion=13.0)
        self.assertEqual(correr(c).returncode, 0)
        fallas = [f for f in _puntos(c)["medidas"]["fallas"] if f["tipo"] == "duracion"]
        self.assertEqual(len(fallas), 1, _puntos(c)["medidas"])
        self.assertGreater(abs(_puntos(c)["medidas"]["diferencia_s"]), 0.1)

        c2 = _caso(duracion=12.05)
        self.assertEqual(correr(c2).returncode, 0)
        self.assertEqual([f for f in _puntos(c2)["medidas"]["fallas"] if f["tipo"] == "duracion"], [])

    def test_7_pico(self):
        c = _caso(candidato={"filtro": "volume=8.0"})
        self.assertEqual(correr(c).returncode, 0)
        m = _puntos(c)["medidas"]
        self.assertGreater(m["pico_dbtp"], -1.0)
        self.assertEqual(len([f for f in m["fallas"] if f["tipo"] == "pico"]), 1, m)

        c2 = _caso(candidato={"filtro": "volume=0.8"})
        self.assertEqual(correr(c2).returncode, 0)
        m2 = _puntos(c2)["medidas"]
        self.assertLess(m2["pico_dbtp"], -1.0)
        self.assertEqual([f for f in m2["fallas"] if f["tipo"] == "pico"], [])

    def test_8_tramo_bajo(self):
        c = _caso(candidato={"filtro": "volume=enable='between(t,4,8)':volume=0.1"},
                  tramos=((0.0, 4.0), (4.0, 4.5), (4.5, 8.0), (8.0, 12.0)))
        self.assertEqual(correr(c).returncode, 0)
        m = _puntos(c)["medidas"]
        self.assertEqual([(t["desde"], t["hasta"]) for t in m["tramos"]],
                         [(0.0, 4.0), (4.5, 8.0), (8.0, 12.0)])
        bajos = [f for f in m["fallas"] if f["tipo"] == "tramo_bajo"]
        self.assertEqual(len(bajos), 1, m)
        self.assertIn("4.5", bajos[0]["que"])

    def test_9_sin_audio(self):
        c = _caso(candidato={"sin_audio": True})
        r = correr(c)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        m = _puntos(c)["medidas"]
        self.assertIsNone(m["lufs"])
        self.assertIsNone(m["pico_dbtp"])
        self.assertEqual(m["tramos"], [])
        self.assertEqual([f for f in m["fallas"] if f["tipo"] in ("pico", "tramo_bajo")], [])

    def test_10_entradas(self):
        faltas = _caso()
        (faltas / "render" / "candidato.mp4").unlink()
        sin_paquetes = _caso(paquetes=False)
        roto = _caso(cortes=False)
        _escribir(roto / "montaje" / "cortes.json", "no es json")
        sin_graficos = _caso()
        _escribir(sin_graficos / "graficos" / "paquetes.json", {"duracion_s": 12.0})
        for caso in (faltas, sin_paquetes, roto, sin_graficos):
            r = correr(caso)
            self.assertEqual(r.returncode, 2, f"{caso}: {r.stdout}")
            self.assertTrue(r.stdout.strip(), "tiene que decir qué falta")
            self.assertFalse((caso / RAIZ / "p1").exists(), f"{caso}: no debe escribir p1")

    def test_11_carpeta_con_espacio_tilde_y_ñ(self):
        c = _caso(nombre="Vídeo ñandú 1")
        r = correr(c)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(len(_puntos(c)["bordes"]), 3)

    def test_12_lufs_del_resumen(self):
        c = _caso()
        self.assertEqual(correr(c).returncode, 0)
        m = _puntos(c)["medidas"]
        self.assertAlmostEqual(m["lufs"], -21.8, delta=0.5)
        self.assertAlmostEqual(m["pico_dbtp"], -13.9, delta=0.5)
        self.assertEqual([f for f in m["fallas"] if f["tipo"] == "pico"], [])

    # S-135: desde la pasada 2, una imagen igual a la de la pasada anterior que
    # estaba bien hereda su ok; el agente solo mira lo que cambió y lo que estaba mal.

    def test_24_hereda_lo_que_no_cambio(self):
        c = _caso()
        self.assertEqual(correr(c).returncode, 0)
        _revisar(c, 1, *_todo_ok(BORDES, MUESTRAS))
        r = correr(c, 2)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("heredados: 8 de 8 (miran: 0)", r.stdout)
        rev = _revision(c, 2)
        for nn in BORDES:
            self.assertEqual(rev["bordes"][nn], {"ok": True, "heredado": "p1"})
        for m in MUESTRAS:
            self.assertEqual(rev["muestras"][m], {"ok": True, "heredado": "p1"})
        self.assertEqual(sorted(_puntos(c, 2)["heredados"]), sorted(list(BORDES) + list(MUESTRAS)))

        v = _veredicto(c)
        self.assertEqual(v.returncode, 0, v.stdout + v.stderr)
        self.assertIn("LISTO pasada 2", v.stdout)

        rev["bordes"]["02"] = {"ok": False, "falla": "salto", "que": "algo que se ve mal"}
        _escribir(c / RAIZ / "p2" / "revision.json", rev)
        self.assertEqual(correr(c, 2).returncode, 0)
        self.assertEqual(_revision(c, 2)["bordes"]["02"], rev["bordes"]["02"],
                         "una segunda corrida no pisa lo ya juzgado")

    def test_25_lo_que_estaba_mal_no_se_hereda(self):
        c = _caso()
        self.assertEqual(correr(c).returncode, 0)
        bordes, muestras = _todo_ok(BORDES, MUESTRAS)
        bordes["02"] = {"ok": False, "falla": "salto", "que": "salto de imagen en el corte"}
        _revisar(c, 1, bordes, muestras)
        r = correr(c, 2)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("heredados: 7 de 8 (miran: 1)", r.stdout)
        rev = _revision(c, 2)
        self.assertIsNone(rev["bordes"]["02"], "lo que estaba mal se vuelve a mirar")
        for nn in ("01", "03"):
            self.assertEqual(rev["bordes"][nn], {"ok": True, "heredado": "p1"})
        for m in MUESTRAS:
            self.assertEqual(rev["muestras"][m], {"ok": True, "heredado": "p1"})

    def test_26_cambio_un_tramo(self):
        c = _caso()
        self.assertEqual(correr(c).returncode, 0)
        _revisar(c, 1, *_todo_ok(BORDES, MUESTRAS))
        _recandidato(c, _caja(60, "4.15", "4.85"))  # cae solo dentro del borde 02
        r = correr(c, 2)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("heredados: 7 de 8 (miran: 1)", r.stdout)
        rev = _revision(c, 2)
        self.assertIsNone(rev["bordes"]["02"], "el borde que cambió se mira de nuevo")
        for nn in ("01", "03"):
            self.assertEqual(rev["bordes"][nn], {"ok": True, "heredado": "p1"})
        for m in MUESTRAS:
            self.assertEqual(rev["muestras"][m], {"ok": True, "heredado": "p1"}, m)

    def test_27_tope_de_pixeles_que_cambian(self):
        """Un cambio chico y fuerte: la media no lo saca, el tope del 0,1 % sí."""
        c = _caso()
        _recandidato(c, perdida=False)
        self.assertEqual(correr(c).returncode, 0)
        _revisar(c, 1, *_todo_ok(BORDES, MUESTRAS))
        _recandidato(c, _caja(60, "4.1", "4.9"), perdida=False)
        r = correr(c, 2)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("heredados: 7 de 8 (miran: 1)", r.stdout)
        rev = _revision(c, 2)
        self.assertIsNone(rev["bordes"]["02"], "pasan el tope de píxeles que cambian")
        for nn in ("01", "03"):
            self.assertEqual(rev["bordes"][nn], {"ok": True, "heredado": "p1"})
        for m in MUESTRAS:
            self.assertEqual(rev["muestras"][m], {"ok": True, "heredado": "p1"}, m)

    def test_28_pasada_1_no_cambia(self):
        c = _caso()
        r = correr(c)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertNotIn("heredados:", r.stdout)
        rev = _revision(c)
        self.assertTrue(all(v is None for v in
                            list(rev["bordes"].values()) + list(rev["muestras"].values())))
        self.assertEqual(_puntos(c).get("heredados") or [], [])


def _veredicto(carpeta):
    return subprocess.run(
        [sys.executable, str(AUTOEVAL), str(carpeta), "--veredicto"],
        capture_output=True, text=True, encoding="utf-8", errors="replace")


def _carpeta_vacia(nombre="veredicto"):
    carpeta = Path(tempfile.mkdtemp(prefix="autoeval-v-")) / nombre
    carpeta.mkdir(parents=True, exist_ok=True)
    return carpeta


def _veredicto_json(carpeta):
    return json.loads((carpeta / RAIZ / "veredicto.json").read_text(encoding="utf-8"))


def _armar(carpeta, pasada=1, bordes=("01", "02"), muestras=("inicio", "fin"),
           fallas_medidas=()):
    """puntos.json escrito a mano: el veredicto no necesita candidato."""
    puntos = {"video": carpeta.name, "pasada": pasada, "candidato": "render/candidato.mp4",
              "bordes": [{"id": f"borde-{nn}", "nn": nn, "t": float(nn), "desde": 0.0,
                          "hasta": 1.5, "que": ["corte"], "marcas": [0.0],
                          "imagen": f"bordes/{nn}.png"} for nn in bordes],
              "muestras": [{"id": m, "desde": 0.0, "hasta": 2.0,
                            "imagen": f"muestras/{m}.png"} for m in muestras],
              "medidas": {"duracion_s": 12.0, "duracion_esperada_s": 12.0, "diferencia_s": 0.0,
                          "lufs": -21.0, "pico_dbtp": -14.0, "tramos": [],
                          "fallas": list(fallas_medidas)}}
    _escribir(carpeta / RAIZ / f"p{pasada}" / "puntos.json", puntos)
    return puntos


def _todo_ok(bordes=("01", "02"), muestras=("inicio", "fin")):
    return ({nn: {"ok": True} for nn in bordes}, {m: {"ok": True} for m in muestras})


def _revisar(carpeta, pasada, bordes, muestras):
    _escribir(carpeta / RAIZ / f"p{pasada}" / "revision.json",
              {"bordes": bordes, "muestras": muestras})


def _problema(t, que, evidencia, arreglo):
    return {"t": t, "que": que, "evidencia": evidencia, "arreglo": arreglo}


def _criticar(carpeta, quien="aparte", veredicto="El candidato esta bien",
              problemas=(), pasada=1):
    _escribir(carpeta / RAIZ / f"p{pasada}" / "critico.json",
              {"quien": quien, "veredicto": veredicto, "problemas": list(problemas)})


def _evidencia(carpeta, relativa):
    archivo = carpeta / RAIZ / "p1" / relativa
    archivo.parent.mkdir(parents=True, exist_ok=True)
    archivo.write_bytes(b"png")
    return relativa


class Veredicto(unittest.TestCase):

    def test_13_listo(self):
        c = _carpeta_vacia()
        _armar(c)
        _revisar(c, 1, *_todo_ok())
        _criticar(c)
        r = _veredicto(c)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("LISTO pasada 1: sin fallas", r.stdout)
        v = _veredicto_json(c)
        self.assertEqual((v["pasada"], v["veredicto"], v["fallas"], v["critico"]),
                         (1, "LISTO", [], "aparte"))
        self.assertEqual(_veredicto(c).returncode, 0)
        self.assertEqual(_veredicto_json(c), v, "el mismo estado da el mismo veredicto")

    def test_14_borde_y_cinco_del_critico(self):
        c = _carpeta_vacia()
        _armar(c)
        bordes, muestras = _todo_ok()
        bordes["02"] = {"ok": False, "falla": "salto",
                        "que": "salto de imagen en el corte"}
        _revisar(c, 1, bordes, muestras)
        evidencia = _evidencia(c, "bordes/01.png")
        _criticar(c, problemas=[_problema(float(i), f"problema numero {i}", evidencia,
                                          f"arreglo numero {i}") for i in range(1, 8)])
        r = _veredicto(c)
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        lineas = [linea for linea in r.stdout.splitlines() if linea.strip()]
        self.assertTrue(lineas[0].startswith("ARREGLAR pasada 1: 6 fallas"), r.stdout)
        self.assertTrue(lineas[1].startswith("borde 02 salto"), lineas[1])
        self.assertIn("salto de imagen en el corte", lineas[1])
        self.assertIn("critico 1", lineas[2])
        self.assertIn("1.0", lineas[2])
        self.assertIn("arreglo numero 1", lineas[2])
        self.assertNotIn("problema numero 6", r.stdout, "el sexto no cuenta")
        self.assertNotIn("problema numero 7", r.stdout, "el séptimo no cuenta")
        fallas = _veredicto_json(c)["fallas"]
        self.assertEqual(len(fallas), 6, fallas)
        self.assertEqual(fallas[0]["origen"], "borde")
        self.assertEqual(fallas[0]["id"], "02")
        self.assertIn("salto", json.dumps(fallas[0], ensure_ascii=False))
        self.assertEqual([f["origen"] for f in fallas[1:]], ["critico"] * 5)
        self.assertEqual([f["id"] for f in fallas[1:]], [1, 2, 3, 4, 5])
        self.assertEqual(fallas[1]["t"], 1.0)
        self.assertEqual(fallas[1]["arreglo"], "arreglo numero 1")
        self.assertEqual(_veredicto_json(c)["veredicto"], "ARREGLAR")

    def test_15_pasada_2_no_lee_critico(self):
        c = _carpeta_vacia()
        _armar(c, 1)
        _revisar(c, 1, *_todo_ok())
        _criticar(c)
        _armar(c, 2)
        bordes, muestras = _todo_ok()
        muestras["fin"] = {"ok": False, "falla": "legibilidad",
                           "que": "el texto del cierre no se lee"}
        _revisar(c, 2, bordes, muestras)
        _escribir(c / RAIZ / "p2" / "critico.json", "no es json")
        r = _veredicto(c)
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        lineas = [linea for linea in r.stdout.splitlines() if linea.strip()]
        self.assertTrue(lineas[0].startswith("ARREGLAR pasada 2:"), r.stdout)
        self.assertIn("muestra", lineas[1])
        self.assertIn("legibilidad", lineas[1])
        self.assertEqual(len(_veredicto_json(c)["fallas"]), 1)

    def test_16_tope(self):
        c = _carpeta_vacia()
        _armar(c, 3)
        bordes, muestras = _todo_ok()
        bordes["01"] = {"ok": False, "falla": "pico_audio",
                        "que": "pico en la onda justo en el borde"}
        _revisar(c, 3, bordes, muestras)
        r = _veredicto(c)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        lineas = [linea for linea in r.stdout.splitlines() if linea.strip()]
        self.assertTrue(lineas[0].startswith("TOPE pasada 3:"), r.stdout)
        self.assertIn("quedan para la revisión de Pablo", lineas[0])
        self.assertIn("pico_audio", lineas[1])
        v = _veredicto_json(c)
        self.assertEqual((v["pasada"], v["veredicto"]), (3, "TOPE"))
        self.assertEqual(len(v["fallas"]), 1)

    def test_17_tope_sin_fallas(self):
        c = _carpeta_vacia()
        _armar(c, 3)
        _revisar(c, 3, *_todo_ok())
        r = _veredicto(c)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("LISTO pasada 3: sin fallas", r.stdout)
        self.assertEqual(_veredicto_json(c)["veredicto"], "LISTO")

    def test_18_falla_medida(self):
        c = _carpeta_vacia()
        _armar(c, fallas_medidas=[{"tipo": "pico",
                                   "que": "pico verdadero 0.4 dBTP, sobre -1.0"}])
        _revisar(c, 1, *_todo_ok())
        _criticar(c)
        r = _veredicto(c)
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        lineas = [linea for linea in r.stdout.splitlines() if linea.strip()]
        self.assertTrue(lineas[0].startswith("ARREGLAR pasada 1:"), r.stdout)
        self.assertIn("medida", lineas[1])
        self.assertIn("pico", lineas[1])
        self.assertIn("pico verdadero 0.4 dBTP", lineas[1])
        self.assertEqual([f["origen"] for f in _veredicto_json(c)["fallas"]], ["medida"])

    def test_19_formas_de_revision(self):
        casos = []
        c = _carpeta_vacia("null")
        _armar(c)
        bordes, muestras = _todo_ok()
        bordes["01"] = None
        _revisar(c, 1, bordes, muestras)
        casos.append((c, "01"))
        c = _carpeta_vacia("sobra")
        _armar(c)
        bordes, muestras = _todo_ok()
        bordes["99"] = {"ok": True}
        _revisar(c, 1, bordes, muestras)
        casos.append((c, "99"))
        c = _carpeta_vacia("falta")
        _armar(c)
        bordes, muestras = _todo_ok()
        del bordes["02"]
        _revisar(c, 1, bordes, muestras)
        casos.append((c, "02"))
        c = _carpeta_vacia("tipo")
        _armar(c)
        bordes, muestras = _todo_ok()
        bordes["01"] = {"ok": False, "falla": "otro", "que": "una falla cualquiera"}
        _revisar(c, 1, bordes, muestras)
        casos.append((c, "01"))
        c = _carpeta_vacia("corta")
        _armar(c)
        bordes, muestras = _todo_ok()
        bordes["01"] = {"ok": False, "falla": "salto", "que": "corto"}
        _revisar(c, 1, bordes, muestras)
        casos.append((c, "01"))
        c = _carpeta_vacia("si")
        _armar(c)
        bordes, muestras = _todo_ok()
        bordes["01"] = {"ok": "si"}
        _revisar(c, 1, bordes, muestras)
        casos.append((c, "01"))
        c = _carpeta_vacia("muestra")
        _armar(c)
        bordes, muestras = _todo_ok()
        muestras["fin"] = None
        _revisar(c, 1, bordes, muestras)
        casos.append((c, "fin"))
        for carpeta, clave in casos:
            r = _veredicto(carpeta)
            self.assertEqual(r.returncode, 2, f"{carpeta}: {r.stdout}{r.stderr}")
            self.assertIn("revision.json", r.stdout, carpeta)
            self.assertIn(clave, r.stdout, f"{carpeta}: nombra la clave")
            self.assertFalse((carpeta / RAIZ / "veredicto.json").exists(), carpeta)

        sin_revision = _carpeta_vacia("sin-revision")
        _armar(sin_revision)
        r = _veredicto(sin_revision)
        self.assertEqual(r.returncode, 2, r.stdout)
        self.assertIn("revision.json", r.stdout)
        self.assertFalse((sin_revision / RAIZ / "veredicto.json").exists())

        rota = _carpeta_vacia("rota")
        _armar(rota)
        _escribir(rota / RAIZ / "p1" / "revision.json", "no es json")
        r = _veredicto(rota)
        self.assertEqual(r.returncode, 2, r.stdout)
        self.assertIn("revision.json", r.stdout)

    def test_20_formas_del_critico(self):
        def base(nombre):
            carpeta = _carpeta_vacia(nombre)
            _armar(carpeta)
            _revisar(carpeta, 1, *_todo_ok())
            return carpeta

        c = base("sin-critico")
        r = _veredicto(c)
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn("critico.json", r.stdout)
        self.assertFalse((c / RAIZ / "veredicto.json").exists())

        c = base("quien")
        _criticar(c, quien="yo")
        self.assertEqual(_veredicto(c).returncode, 2)
        self.assertIn("critico.json", _veredicto(c).stdout)

        c = base("veredicto-corto")
        _criticar(c, veredicto="ok")
        self.assertEqual(_veredicto(c).returncode, 2)
        self.assertIn("critico.json", _veredicto(c).stdout)

        c = base("evidencia")
        _criticar(c, problemas=[_problema(1.0, "el texto se tapa", "bordes/09.png",
                                          "mover el grafico")])
        self.assertEqual(_veredicto(c).returncode, 2)
        self.assertIn("critico.json", _veredicto(c).stdout)
        self.assertFalse((c / RAIZ / "veredicto.json").exists())

        c = base("t")
        evidencia = _evidencia(c, "bordes/01.png")
        _criticar(c, problemas=[_problema("uno", "el texto se tapa", evidencia,
                                          "mover el grafico")])
        self.assertEqual(_veredicto(c).returncode, 2)
        self.assertIn("critico.json", _veredicto(c).stdout)

    def test_21_aviso_critico_mismo(self):
        c = _carpeta_vacia()
        _armar(c)
        _revisar(c, 1, *_todo_ok())
        _criticar(c, quien="mismo")
        r = _veredicto(c)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("AVISO: el crítico fue el mismo agente que corrige", r.stdout)
        self.assertIn("LISTO pasada 1: sin fallas", r.stdout)
        self.assertEqual(_veredicto_json(c)["critico"], "mismo")

    def test_22_pasada_mas_alta(self):
        c = _carpeta_vacia()
        _armar(c, 1)
        bordes, muestras = _todo_ok()
        bordes["01"] = {"ok": False, "falla": "salto", "que": "salto en el borde"}
        _revisar(c, 1, bordes, muestras)
        _criticar(c)
        _armar(c, 2)
        _revisar(c, 2, *_todo_ok())
        r = _veredicto(c)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("LISTO pasada 2: sin fallas", r.stdout)
        self.assertEqual(_veredicto_json(c)["pasada"], 2)

        vacia = _carpeta_vacia("sin-pasadas")
        r = _veredicto(vacia)
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn("no hay pasadas armadas", r.stdout)
        self.assertFalse((vacia / RAIZ / "veredicto.json").exists())

        sin_puntos = _carpeta_vacia("sin-puntos")
        (sin_puntos / RAIZ / "p1").mkdir(parents=True, exist_ok=True)
        r = _veredicto(sin_puntos)
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn("no hay pasadas armadas", r.stdout)

    def test_23_espacio_tilde_y_ñ(self):
        c = _carpeta_vacia("Vídeo ñandú 2")
        _armar(c)
        _revisar(c, 1, *_todo_ok())
        evidencia = _evidencia(c, "crítico/ñ 01.png")
        _criticar(c, problemas=[_problema(2.5, "el gráfico tapa el texto",
                                          evidencia, "moverlo un poco")])
        r = _veredicto(c)
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        lineas = [linea for linea in r.stdout.splitlines() if linea.strip()]
        self.assertTrue(lineas[0].startswith("ARREGLAR pasada 1:"), r.stdout)
        self.assertIn("el gráfico tapa el texto", lineas[1])
        self.assertEqual(_veredicto_json(c)["fallas"][0]["origen"], "critico")


if __name__ == "__main__":
    unittest.main()
