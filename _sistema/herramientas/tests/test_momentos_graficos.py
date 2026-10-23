"""Tests de momentos_graficos.py (S-108): los momentos con gráfico resueltos a segundos.

Todo sintético: `visual-moments.json` y `cortes.json` se escriben en una carpeta temporal.
El único video es el candidato sintético del test de compatibilidad con `autoeval.py`.
"""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
TOOL = RAIZ / "momentos_graficos.py"
AUTOEVAL = RAIZ / "autoeval.py"

DURACION = 24.0
ADELANTO = -0.1
# montaje_inicio = segundo del ancla + 0,1 (el adelanto corre el tiempo 0,1 s atrás).
PALABRAS = [
    ("Pao", 0.0, 0.4),
    ("estrella", 3.0, 3.6),
    ("bracket", 5.4, 6.0),
    ("cierre", 18.0, 18.5),
]


def cortes():
    return {
        "segmentos": [
            {"montaje_desde": 0.0, "montaje_hasta": 8.0, "corte_antes": "inicio", "tramo": 1},
            {"montaje_desde": 8.0, "montaje_hasta": 14.0, "corte_antes": "corte", "tramo": 2},
            {"montaje_desde": 14.0, "montaje_hasta": 20.0, "corte_antes": "corte", "tramo": 3},
            {"montaje_desde": 20.0, "montaje_hasta": 24.0, "corte_antes": "corte", "tramo": 4},
        ],
        "palabras": [{"texto": t, "montaje_inicio": i, "montaje_fin": f}
                     for t, i, f in PALABRAS],
    }


def golpe(palabra, desde_s, que="aparece"):
    return {"en": {"palabra": palabra, "desde_s": desde_s}, "que": que}


def grafico(idea="una idea", funcion_grafico="refuerzo de guion", golpes=None):
    return {"idea": idea, "funcion_grafico": funcion_grafico,
            "golpes": [golpe("Pao", 0.0)] if golpes is None else golpes}


def momentos():
    return {"video": "demo", "adelanto": ADELANTO, "momentos": [
        {"n": 1, "desde": 0.0, "hasta": 8.0, "funcion": "HOOK",
         "texto_hablado": "tu idea",
         "grafico": grafico(golpes=[golpe("Pao", 0.0), golpe("estrella", 3.0),
                                    golpe("bracket", 5.4)])},
        {"n": 2, "desde": 8.0, "hasta": 14.0, "funcion": "CONTEXTO",
         "texto_hablado": "sin gráfico"},
        {"n": 3, "desde": 14.0, "hasta": 20.0, "funcion": "CIERRE",
         "texto_hablado": "el cierre",
         "grafico": grafico(idea="cierre", funcion_grafico="cierre",
                            golpes=[golpe("cierre", 17.9)])},
    ]}


def caso(nombre="caso"):
    carpeta = Path(tempfile.mkdtemp(prefix="momentos-")) / nombre
    carpeta.mkdir(parents=True, exist_ok=True)
    return carpeta


def escribir(ruta, datos):
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_text(json.dumps(datos, ensure_ascii=False), encoding="utf-8")


def leer(ruta):
    return json.loads(Path(ruta).read_text(encoding="utf-8"))


def correr(momentos_ruta, cortes_ruta, salida=None, revisar=False):
    orden = [sys.executable, str(TOOL)]
    if revisar:
        orden += ["--revisar", str(momentos_ruta), str(cortes_ruta)]
    else:
        orden += [str(momentos_ruta), str(cortes_ruta), str(salida)]
    return subprocess.run(orden, capture_output=True, text=True, encoding="utf-8",
                          errors="replace")


class MomentosGraficos(unittest.TestCase):

    def test_1_dos_graficos_ventanas_golpes_y_palabras(self):
        c = caso()
        escribir(c / "momentos.json", momentos())
        escribir(c / "cortes.json", cortes())
        r = correr(c / "momentos.json", c / "cortes.json", c / "graficos" / "paquetes.json")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        p = leer(c / "graficos" / "paquetes.json")
        self.assertEqual(p["video"], "demo")
        self.assertEqual(p["duracion_s"], DURACION)
        self.assertEqual(p["lienzo"], {"ancho": 1080, "alto": 1920, "fps": 30})
        self.assertEqual([g["id"] for g in p["graficos"]], ["g01", "g02"])

        g1, g2 = p["graficos"]
        self.assertEqual((g1["momento"], g1["funcion"], g1["funcion_grafico"], g1["idea"],
                          g1["texto_hablado"]),
                         (1, "HOOK", "refuerzo de guion", "una idea", "tu idea"))
        self.assertEqual((g1["desde_s"], g1["hasta_s"], g1["duracion_s"]), (0.0, 8.0, 8.0))
        self.assertEqual([go["n"] for go in g1["golpes"]], [1, 2, 3])
        self.assertEqual([go["t"] for go in g1["golpes"]], [0.0, 2.9, 5.3])
        self.assertEqual([go["palabra"] for go in g1["golpes"]], ["Pao", "estrella", "bracket"])
        self.assertEqual([w["texto"] for w in g1["palabras"]], ["Pao", "estrella", "bracket"])
        self.assertEqual([(w["inicio"], w["fin"]) for w in g1["palabras"]],
                         [(0.0, 0.4), (3.0, 3.6), (5.4, 6.0)])

        self.assertEqual((g2["desde_s"], g2["hasta_s"], g2["duracion_s"]), (14.0, 20.0, 6.0))
        self.assertGreater(g2["golpes"][0]["t"], g2["desde_s"],
                           "el golpe va en segundos del video, no relativos a la ventana")
        self.assertEqual(g2["golpes"][0]["t"], 17.9)
        self.assertEqual(g2["golpes"][0]["palabra"], "cierre")
        self.assertEqual([w["texto"] for w in g2["palabras"]], ["cierre"])

    def test_2_la_forma_vieja_se_ignora(self):
        nuevo, viejo = caso("nuevo"), caso("viejo")
        escribir(nuevo / "momentos.json", momentos())
        escribir(nuevo / "cortes.json", cortes())
        datos = momentos()
        for m in datos["momentos"]:
            g = m.get("grafico")
            if not g:
                continue
            g["forma"] = "lista"
            g["contenido"] = ["algo"]
            g["zona"] = "banda"
            for go in g["golpes"]:
                go["pictograma"] = "clock"
                go["texto"] = "ALGO"
        escribir(viejo / "momentos.json", datos)
        escribir(viejo / "cortes.json", cortes())

        r1 = correr(nuevo / "momentos.json", nuevo / "cortes.json", nuevo / "paquetes.json")
        r2 = correr(viejo / "momentos.json", viejo / "cortes.json", viejo / "paquetes.json")
        self.assertEqual(r1.returncode, 0, r1.stdout + r1.stderr)
        self.assertEqual(r2.returncode, 0, r2.stdout + r2.stderr)
        self.assertEqual(leer(nuevo / "paquetes.json"), leer(viejo / "paquetes.json"))

    def test_3_ancla_que_no_existe(self):
        c = caso()
        datos = momentos()
        datos["momentos"][0]["grafico"]["golpes"][0] = golpe("inexistente", 1.0)
        escribir(c / "momentos.json", datos)
        escribir(c / "cortes.json", cortes())
        salida = c / "paquetes.json"
        r = correr(c / "momentos.json", c / "cortes.json", salida)
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("ERRORES:", r.stdout)
        self.assertIn("inexistente", r.stdout)
        self.assertFalse(salida.exists(), "no se escribe el archivo si hay errores")

    def test_4_golpe_fuera_de_ventana_pisados_y_brecha(self):
        fuera = caso("fuera")
        datos = momentos()
        datos["momentos"][0]["grafico"]["golpes"] = [golpe("cierre", 18.0)]
        escribir(fuera / "momentos.json", datos)
        escribir(fuera / "cortes.json", cortes())
        salida = fuera / "paquetes.json"
        r = correr(fuera / "momentos.json", fuera / "cortes.json", salida)
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("ERRORES:", r.stdout)
        self.assertIn("g01", r.stdout)
        self.assertFalse(salida.exists())

        pisan = caso("pisan")
        datos = momentos()
        datos["momentos"][0]["hasta"] = 16.0
        escribir(pisan / "momentos.json", datos)
        escribir(pisan / "cortes.json", cortes())
        r = correr(pisan / "momentos.json", pisan / "cortes.json", pisan / "paquetes.json")
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("ERRORES:", r.stdout)
        self.assertIn("g01", r.stdout)
        self.assertIn("g02", r.stdout)
        self.assertFalse((pisan / "paquetes.json").exists())

        brecha = caso("brecha")
        datos = momentos()
        datos["momentos"][0]["hasta"] = 13.8
        escribir(brecha / "momentos.json", datos)
        escribir(brecha / "cortes.json", cortes())
        r = correr(brecha / "momentos.json", brecha / "cortes.json", brecha / "paquetes.json")
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("ERRORES:", r.stdout)
        self.assertFalse((brecha / "paquetes.json").exists())

    def test_5_falta_funcion_grafico(self):
        c = caso()
        datos = momentos()
        del datos["momentos"][0]["grafico"]["funcion_grafico"]
        escribir(c / "momentos.json", datos)
        escribir(c / "cortes.json", cortes())
        r = correr(c / "momentos.json", c / "cortes.json", c / "paquetes.json")
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("ERRORES:", r.stdout)
        self.assertIn("funcion_grafico", r.stdout)
        self.assertFalse((c / "paquetes.json").exists())

    def test_6_revisar_no_escribe_nada(self):
        c = caso()
        escribir(c / "momentos.json", momentos())
        escribir(c / "cortes.json", cortes())
        normal = correr(c / "momentos.json", c / "cortes.json", c / "paquetes.json")
        self.assertEqual(normal.returncode, 0, normal.stdout + normal.stderr)
        self.assertIn("OK 2 gráficos", normal.stdout)
        vacia = caso("vacia")
        revision = subprocess.run(
            [sys.executable, str(TOOL), "--revisar", str(c / "momentos.json"),
             str(c / "cortes.json")],
            capture_output=True, text=True, encoding="utf-8", errors="replace",
            cwd=str(vacia))
        self.assertEqual(revision.returncode, normal.returncode, revision.stdout + revision.stderr)
        self.assertEqual(revision.stdout, normal.stdout, "los dos modos dan la misma consola")
        self.assertEqual(list(vacia.iterdir()), [], "--revisar no escribe nada")

    def test_7_compatible_con_autoeval(self):
        c = caso("video")
        _candidato(c, 12.0)
        escribir(c / "montaje" / "cortes.json", _cortes_sinteticos())
        escribir(c / "momentos.json", _momentos_sinteticos())
        r = correr(c / "momentos.json", c / "montaje" / "cortes.json",
                   c / "graficos" / "paquetes.json")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        paq = leer(c / "graficos" / "paquetes.json")
        self.assertEqual(paq["duracion_s"], 12.0)

        auto = subprocess.run([sys.executable, str(AUTOEVAL), str(c), "--pasada", "1"],
                              capture_output=True, text=True, encoding="utf-8",
                              errors="replace")
        self.assertEqual(auto.returncode, 0, auto.stdout + auto.stderr)
        self.assertIn("OK pasada 1", auto.stdout)
        puntos = leer(c / "graficos" / "autoeval" / "p1" / "puntos.json")
        g01 = paq["graficos"][0]
        entra = next(b for b in puntos["bordes"] if b["id"] == "g01-entra")
        self.assertEqual(entra["t"], g01["desde_s"])
        sale = next(b for b in puntos["bordes"] if "g01-sale" in b["id"])
        self.assertEqual(sale["t"], g01["hasta_s"])

    def test_8_ruta_con_espacio_tilde_y_ñ(self):
        c = caso("Vídeo ñandú 1")
        escribir(c / "momentos.json", momentos())
        escribir(c / "cortes.json", cortes())
        r = correr(c / "momentos.json", c / "cortes.json", c / "graficos" / "paquetes.json")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(len(leer(c / "graficos" / "paquetes.json")["graficos"]), 2)

    def test_9_paquetes_trae_broll_vacia_o_con_su_ventana(self):
        """S-154: `paquetes.json` lleva siempre `broll` (vacía sin b-roll); con uno, su
        momento, su ventana resuelta y qué se ve."""
        sin = caso("sin-broll")
        escribir(sin / "momentos.json", momentos())
        escribir(sin / "cortes.json", cortes())
        r = correr(sin / "momentos.json", sin / "cortes.json", sin / "paquetes.json")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(leer(sin / "paquetes.json")["broll"], [])

        con = caso("con-broll")
        datos = momentos()
        datos["momentos"][1]["broll"] = {"tipo": "ia", "que": "un reloj",
                                         "desde": 9.0, "hasta": 10.0}
        escribir(con / "momentos.json", datos)
        escribir(con / "cortes.json", cortes())
        r = correr(con / "momentos.json", con / "cortes.json", con / "paquetes.json")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(leer(con / "paquetes.json")["broll"], [
            {"momento": 2, "desde_s": 9.0, "hasta_s": 10.0, "que": "un reloj"}])

    def test_10_grafico_pegado_o_pisado_con_un_broll_es_error(self):
        """S-154: un gráfico a menos de 0,3 s de un b-roll (o pisado con él) es error, con
        el mensaje, y no se escribe el archivo."""
        casos = [
            ("pegado", {"tipo": "ia", "que": "x", "desde": 13.0, "hasta": 13.9}),
            ("pisado", {"tipo": "ia", "que": "x", "desde": 13.0, "hasta": 14.5}),
        ]
        for nombre, broll in casos:
            with self.subTest(caso=nombre):
                c = caso(nombre)
                datos = momentos()
                datos["momentos"][1]["broll"] = broll
                escribir(c / "momentos.json", datos)
                escribir(c / "cortes.json", cortes())
                salida = c / "paquetes.json"
                r = correr(c / "momentos.json", c / "cortes.json", salida)
                self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
                self.assertIn("b-roll", r.stdout)
                self.assertIn("g02", r.stdout)
                self.assertFalse(salida.exists())


def _candidato(carpeta, segundos):
    destino = carpeta / "render" / "candidato.mp4"
    destino.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-f", "lavfi",
         "-i", "testsrc2=size=360x640:rate=30",
         "-f", "lavfi", "-i", "sine=frequency=440:sample_rate=48000",
         "-t", str(segundos), "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac",
         str(destino)], check=True, capture_output=True)
    return destino


def _cortes_sinteticos():
    return {"segmentos": [
        {"montaje_desde": 0.0, "montaje_hasta": 6.0, "corte_antes": "inicio", "tramo": 1},
        {"montaje_desde": 6.0, "montaje_hasta": 12.0, "corte_antes": "corte", "tramo": 2}],
        "palabras": [{"texto": "hola", "montaje_inicio": 1.0, "montaje_fin": 1.4},
                     {"texto": "chau", "montaje_inicio": 8.0, "montaje_fin": 8.4}]}


def _momentos_sinteticos():
    return {"video": "demo", "adelanto": ADELANTO, "momentos": [
        {"n": 1, "desde": 0.0, "hasta": 5.0, "funcion": "HOOK", "texto_hablado": "hola",
         "grafico": grafico(idea="x", funcion_grafico="refuerzo", golpes=[golpe("hola", 1.0)])},
        {"n": 2, "desde": 6.0, "hasta": 12.0, "funcion": "CIERRE", "texto_hablado": "chau",
         "grafico": grafico(idea="y", funcion_grafico="cierre", golpes=[golpe("chau", 8.0)])}]}


if __name__ == "__main__":
    unittest.main()
