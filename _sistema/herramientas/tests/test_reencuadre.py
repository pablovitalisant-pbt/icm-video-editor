"""Tests de reencuadre.py (S-102): el corte apaisado pasado a vertical de 1080 × 1920,
cuadro por cuadro, con el encuadre que tiene cada toma.

Corte sintético de 4 s, 1920 × 1080 a 30 fps (`testsrc2` con `sine`), partido en dos
segmentos de 2 s: el primero va a los segundos 10-12 del raw y el segundo a los 20-22.
Las tomas de `encuadres.json` y sus personas se arman acá: nadie mide caras ni se usa
material de Pablo. Carpeta temporal con tildes, ñ y espacios.

El cuadro 15 de la salida sale del cuadro 15 de la entrada (t = 0,5 s → raw 10,5) y el
cuadro 90 del segundo segmento (t = 3,0 s).
"""

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import cv2
import numpy as np

RAIZ = Path(__file__).resolve().parents[1]      # _sistema/herramientas
sys.path.insert(0, str(RAIZ))

from encuadre_logica import ventanas  # noqa: E402

HERRAMIENTA = RAIZ / "reencuadre.py"

ANCHO, ALTO, FPS = 1920, 1080, 30
SEGUNDOS = 4.0
LIENZO_ANCHO, LIENZO_ALTO = 1080, 1920
TOLERANCIA = 3.0        # diferencia media por píxel contra el recorte hecho acá


def ffmpeg(args):
    r = subprocess.run(["ffmpeg", "-y", "-v", "error"] + args, capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    if r.returncode != 0:
        raise RuntimeError("ffmpeg falló: " + r.stderr)


def sintetico(ruta, ancho=ANCHO, alto=ALTO, segundos=SEGUNDOS, audio=True):
    """Un corte sintético: `testsrc2` a 30 fps, con o sin `sine`."""
    ffmpeg(["-f", "lavfi", "-i", f"testsrc2=s={ancho}x{alto}:r={FPS}:d={segundos}"]
           + (["-f", "lavfi", "-i", f"sine=frequency=440:sample_rate=48000:d={segundos}",
               "-c:a", "aac", "-b:a", "128k"] if audio else [])
           + ["-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", "-r", str(FPS),
              str(ruta)])


def extraer(ruta, n, ancho=ANCHO, alto=ALTO):
    """El cuadro `n` de un video (0 es el primero), como imagen rgb24."""
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", str(ruta), "-an", "-vf",
                        "select=eq(n\\,%d)" % n, "-frames:v", "1", "-f", "rawvideo",
                        "-pix_fmt", "rgb24", "-"], capture_output=True)
    if len(r.stdout) < ancho * alto * 3:
        raise RuntimeError("ffmpeg no devolvió el cuadro %d: %s"
                           % (n, r.stderr.decode("utf-8", "replace")[:300]))
    return np.frombuffer(r.stdout, dtype=np.uint8).reshape(-1, alto, ancho, 3)[0]


def diferencia(a, b):
    """Diferencia media por píxel y por canal, de 0 a 255."""
    if a.shape != b.shape:
        raise AssertionError("no se pueden comparar %s con %s" % (a.shape, b.shape))
    return float(np.abs(a.astype(np.int16) - b.astype(np.int16)).mean())


def gradiente(region):
    """Cuánto cambia la imagen de un píxel al de al lado (alto = nítida, bajo = desenfocada)."""
    return float(np.abs(np.diff(region.astype(np.int16), axis=1)).mean())


def sonda(ruta):
    r = subprocess.run(["ffprobe", "-v", "error", "-print_format", "json", "-show_format",
                        "-show_streams", str(ruta)], capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    if r.returncode != 0:
        raise RuntimeError("ffprobe falló: " + r.stderr)
    return json.loads(r.stdout)


def persona(pid, x, alto=300, ojos_y=260, ancho_cara=220, desde=0.0, hasta=44.0):
    """Una persona medida y quieta, con las claves que usa la geometría del encuadre."""
    instantes = [(round(desde + i / 10.0, 3), x) for i in range(int((hasta - desde) * 10))]
    return {"id": pid, "x_p05": x, "x_p50": x, "x_p95": x, "x": instantes,
            "ancho_p50": ancho_cara, "alto_p50": alto, "ojos_y_p50": ojos_y,
            "boca_mov": 0.0, "presencia": 1.0}


def toma(n, desde, hasta, modo, persona_id, personas, se_sale=False):
    """Una toma medida con su encuadre ya decidido, como lo deja `encuadres.py`."""
    return {"n": n, "unidad": n, "plano": n, "desde": desde, "hasta": hasta, "cuadros": 40,
            "votos": {}, "personas": personas, "modo": modo, "persona": persona_id,
            "se_sale": se_sale,
            "propuesta": {"modo": modo, "persona": persona_id, "motivo": "test"},
            "ojos_lienzo": None}


def encuadres_json(tomas, ancho=ANCHO, alto=ALTO, raw="raw.mp4"):
    return {"raw": raw, "ancho": ancho, "alto": alto, "fps": 10, "tomas": tomas}


def cortes_json(segmentos, archivo="corte.mp4"):
    escritos, montaje = [], 0.0
    for raw_desde, raw_hasta in segmentos:
        largo = raw_hasta - raw_desde
        escritos.append({"raw_desde": raw_desde, "raw_hasta": raw_hasta,
                         "montaje_desde": round(montaje, 3),
                         "montaje_hasta": round(montaje + largo, 3), "tramo": 1,
                         "corte_antes": "inicio"})
        montaje += largo
    return {"archivo": archivo, "segmentos": escritos, "palabras": [], "resumen": {}}


class Base(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.dir = Path(tempfile.mkdtemp(prefix="reencuadre ~ ñ "))
        cls.corte = cls.dir / "corte apaisado ñ.mp4"
        sintetico(cls.corte)
        cls.corte_mudo = cls.dir / "corte sin audio.mp4"
        sintetico(cls.corte_mudo, audio=False)
        cls.corte_vertical = cls.dir / "corte vertical ñ.mp4"
        sintetico(cls.corte_vertical, ancho=LIENZO_ANCHO, alto=LIENZO_ALTO)
        cls.personas1 = [persona("p1", 600)]
        cls.personas2 = [persona("p1", 480), persona("p2", 1440)]
        cls.tomas = [toma(1, 10.0, 12.0, "una", "p1", cls.personas1),
                     toma(2, 20.0, 22.0, "apilado", None, cls.personas2, se_sale=True)]
        cls.encuadres = cls.escribir("encuadres.json", encuadres_json(cls.tomas))
        cls.cortes = cls.escribir("cortes.json", cortes_json([(10.0, 12.0), (20.0, 22.0)]))
        cls._corridas = {}

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.dir, ignore_errors=True)

    @classmethod
    def escribir(cls, nombre, datos):
        ruta = cls.dir / nombre
        ruta.parent.mkdir(parents=True, exist_ok=True)
        ruta.write_text(json.dumps(datos, indent=2, ensure_ascii=False), encoding="utf-8")
        return ruta

    def correr(self, nombre, corte=None, cortes=None, encuadres=None, salida=None):
        corte = corte or self.corte
        salida = salida or (self.dir / (nombre + ".mp4"))
        r = subprocess.run([sys.executable, str(HERRAMIENTA), str(corte), str(cortes or
                            self.cortes), str(encuadres or self.encuadres), str(salida)],
                           capture_output=True, text=True, encoding="utf-8", errors="replace")
        pista = Path(str(salida) + ".json")
        datos = json.loads(pista.read_text(encoding="utf-8")) if pista.exists() else None
        return r, datos, salida

    def base(self, nombre="base"):
        """La corrida del caso base, una sola vez para todos los tests."""
        if nombre not in self._corridas:
            self._corridas[nombre] = self.correr(nombre)
        return self._corridas[nombre]


class TestReencuadre(Base):

    def test_1_vertical_de_1080_por_1920_con_audio(self):
        """4 s apaisados a 1080 × 1920, 120 cuadros, con audio; 2 s en `una` y 2 s en
        `apilado`."""
        r, j, salida = self.base()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertTrue(salida.is_file(), r.stdout + r.stderr)
        pistas = sonda(salida)["streams"]
        v = next(s for s in pistas if s["codec_type"] == "video")
        a = next((s for s in pistas if s["codec_type"] == "audio"), None)
        self.assertIsNotNone(a, "la salida quedó sin audio")
        self.assertEqual((v["width"], v["height"]), (LIENZO_ANCHO, LIENZO_ALTO))
        self.assertEqual((v["codec_name"], v["pix_fmt"]), ("h264", "yuv420p"))
        cuadros = int(v.get("nb_frames") or 0) or round(float(v["duration"]) * FPS)
        self.assertAlmostEqual(cuadros, 120, delta=1)
        self.assertIsNotNone(j, "no quedó el JSON al lado de la salida")
        self.assertIn(j["cuadros"], (119, 120, 121))
        self.assertAlmostEqual(j["duracion_s"], SEGUNDOS, delta=0.1)
        self.assertAlmostEqual(j["segundos"]["una"], 2.0, delta=0.1)
        self.assertAlmostEqual(j["segundos"]["apilado"], 2.0, delta=0.1)
        self.assertAlmostEqual(j["fps"], FPS, delta=0.01)
        self.assertTrue(r.stdout.startswith("OK " + str(salida)), r.stdout)

    def test_2_un_cuadro_es_el_recorte_de_su_ventana(self):
        """El cuadro 15 de la salida es la ventana de su toma (raw 10,5), recortada del
        cuadro 15 de la entrada y escalada al lienzo."""
        r, _, salida = self.base()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        v = ventanas(self.tomas[0], "una", "p1", ANCHO, ALTO, t=10.5)[0]
        recorte = extraer(self.corte, 15)[v["y"]:v["y"] + v["h"], v["x"]:v["x"] + v["w"]]
        esperado = cv2.resize(recorte, (LIENZO_ANCHO, LIENZO_ALTO))
        self.assertLess(diferencia(extraer(salida, 15, LIENZO_ANCHO, LIENZO_ALTO), esperado),
                        TOLERANCIA)

    def test_3_apilado_cada_banda_viene_de_su_ventana(self):
        """En el segundo segmento, la banda de arriba y la de abajo (separadas por 960) son
        el recorte de ventanas distintas."""
        r, _, salida = self.base()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        ventanas2 = ventanas(self.tomas[1], "apilado", None, ANCHO, ALTO)
        self.assertEqual(len(ventanas2), 2)
        cuadro_in, cuadro_out = extraer(self.corte, 90), extraer(salida, 90, LIENZO_ANCHO,
                                                                 LIENZO_ALTO)
        bandas = []
        for v in ventanas2:
            recorte = cuadro_in[v["y"]:v["y"] + v["h"], v["x"]:v["x"] + v["w"]]
            bandas.append(cv2.resize(recorte, (LIENZO_ANCHO, v["destino"]["h"])))
            y, h = v["destino"]["y"], v["destino"]["h"]
            self.assertLess(diferencia(cuadro_out[y:y + h], bandas[-1]), TOLERANCIA)
        self.assertGreater(diferencia(bandas[0], bandas[1]), 5.0,
                           "las dos ventanas traen lo mismo: el test no probaría nada")

    def test_4_completo_fondo_desenfocado_y_cuadro_entero_encima(self):
        """En `completo`: arriba y abajo, el fondo desenfocado (no negro); en el medio, el
        cuadro entero."""
        tomas = [toma(1, 10.0, 22.0, "completo", None, [])]
        encuadres = self.escribir("completo.encuadres.json", encuadres_json(tomas))
        r, _, salida = self.correr("completo", encuadres=encuadres)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        v = ventanas(tomas[0], "completo", None, ANCHO, ALTO)[0]
        y, h = v["destino"]["y"], v["destino"]["h"]
        entrada = extraer(self.corte, 15)
        salida_cuadro = extraer(salida, 15, LIENZO_ANCHO, LIENZO_ALTO)
        # El medio es el cuadro entero, a 1080 de ancho y centrado.
        esperado = cv2.resize(entrada, (LIENZO_ANCHO, h))
        self.assertLess(diferencia(salida_cuadro[y + 20:y + h - 20], esperado[20:-20]), 6.0)
        # Los bordes son el fondo: con color (no negro) y desenfocado (el detalle se fue).
        for franja in (salida_cuadro[:y - 20], salida_cuadro[y + h + 20:]):
            self.assertGreater(float(franja.mean()), 20.0, "el fondo salió negro")
            self.assertLess(gradiente(franja), 8.0, "el fondo no está desenfocado")
        self.assertGreater(gradiente(esperado[20:-20]), 2.0 * gradiente(salida_cuadro[:y - 20]),
                           "la franja del medio no está más nítida que el fondo")

    def test_5_segundo_en_una_pausa_usa_la_toma_mas_cercana(self):
        """Un segmento que cae entre dos tomas (raw 14,5) se encuadra con la toma más
        cercana (la de 10-12)."""
        cortes = self.escribir("pausa.cortes.json", cortes_json([(10.0, 12.0), (14.0, 16.0)]))
        r, _, salida = self.correr("pausa", cortes=cortes)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        v = ventanas(self.tomas[0], "una", "p1", ANCHO, ALTO, t=14.5)[0]
        recorte = extraer(self.corte, 90)[v["y"]:v["y"] + v["h"], v["x"]:v["x"] + v["w"]]
        esperado = cv2.resize(recorte, (LIENZO_ANCHO, LIENZO_ALTO))
        self.assertLess(diferencia(extraer(salida, 90, LIENZO_ANCHO, LIENZO_ALTO), esperado),
                        TOLERANCIA)

    def test_6_corte_ya_vertical(self):
        """Un corte vertical no se reencuadra: código 2, su mensaje y ninguna salida."""
        salida = self.dir / "no-vertical.mp4"
        r, _, _ = self.correr("vertical", corte=self.corte_vertical, salida=salida)
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn("el corte ya es vertical: no hace falta reencuadrar", r.stderr)
        self.assertEqual(len(r.stderr.strip().splitlines()), 1, r.stderr)
        self.assertFalse(salida.exists())

    def test_7_corte_sin_audio(self):
        """Sin pista de audio en la entrada, la salida sale sin audio y con código 0."""
        r, j, salida = self.correr("mudo", corte=self.corte_mudo)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        pistas = sonda(salida)["streams"]
        self.assertIsNone(next((s for s in pistas if s["codec_type"] == "audio"), None))
        self.assertIn(j["cuadros"], (119, 120, 121))

    def test_8_json_de_al_lado(self):
        """El JSON trae sus claves y `se_sale` con la toma marcada."""
        r, j, salida = self.base()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertTrue(Path(str(salida) + ".json").is_file())
        for clave in ("cuadros", "fps", "duracion_s", "segundos", "tomas_usadas", "se_sale",
                      "segundos_render"):
            self.assertIn(clave, j, clave)
        for modo in ("una", "habla", "apilado", "completo"):
            self.assertIn(modo, j["segundos"])
        self.assertEqual(sorted(j["tomas_usadas"]), [1, 2])
        self.assertEqual(j["se_sale"], [2])
        self.assertIsInstance(j["segundos_render"], (int, float))

    def test_9_rutas_con_espacio_tilde_y_ene(self):
        """La salida en una carpeta con espacio, tilde y ñ."""
        carpeta = self.dir / "carpeta con tilde ñ"
        carpeta.mkdir(parents=True, exist_ok=True)
        salida = carpeta / "vertical ñ.mp4"
        r, j, _ = self.correr("rutas", salida=salida)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertTrue(salida.is_file())
        self.assertTrue(Path(str(salida) + ".json").is_file())
        self.assertIn(j["cuadros"], (119, 120, 121))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    unittest.main()
