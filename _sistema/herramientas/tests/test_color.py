"""Tests de color.py (S-117): el color de la imagen de la persona en un video (`--medir`).

Medios sintéticos con FFmpeg, en una carpeta temporal con tildes, ñ y espacios. Los tests
que no dependen de la cara corren con `--todo` (sin detector); el de "sin persona" corre
con el detector sobre cuadros grises, donde YuNet no ve ninguna cara.

Lo que estos tests fijan de `color.py` (su sección de _sistema/herramientas lo nombra):
- `main(argv=None) -> int`; `--medir <video> <salida> [--desde S] [--hasta S] [--muestras N]
  [--todo]`.
- Salida: `{"video", "duracion_s", "muestras", "con_persona", "medidas", "por_cuadro"}`.
- `--todo`: todos los cuadros sirven y `piel_luma` es null.
- Sin persona: `con_persona` 0, `medidas` null, consola `SIN PERSONA`, código 0.

S-118 suma `--igualar <video> <objetivo.json> <filtro.json> [--fuerza K] [--todo]` y
`--aplicar <video> <filtro.json> <salida.mp4>`, y cambia `--medir` para medir el rectángulo
de la persona (3 × el ancho y 4 × el alto de la cara, centrado y recortado al cuadro) en vez
del cuadro entero; `por_cuadro` trae además `region`.
"""

import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np

RAIZ = Path(__file__).resolve().parents[1]      # _sistema/herramientas
COLOR = RAIZ / "color.py"


def ffmpeg(args):
    r = subprocess.run(["ffmpeg", "-y", "-v", "error"] + args, capture_output=True,
                       text=True, encoding="utf-8", errors="replace")
    if r.returncode != 0:
        raise RuntimeError("ffmpeg falló: " + r.stderr)


def medir(video, salida, *opts):
    """Corre la herramienta como la corre el ICM y devuelve (código, consola, datos)."""
    r = subprocess.run([sys.executable, str(COLOR), "--medir", str(video), str(salida),
                        *opts], capture_output=True, text=True, encoding="utf-8",
                       errors="replace")
    datos = None
    if Path(salida).is_file():
        datos = json.loads(Path(salida).read_text(encoding="utf-8"))
    return r.returncode, r.stdout, datos


# El cuadro de luma radial de la viñeta: 1 en el centro, 0,15 en las esquinas (sin comas,
# que en `-vf` separarían filtros).
VINETA = ("format=yuv420p,geq=lum=255*(1-0.85*sqrt((2*X/W-1)*(2*X/W-1)"
          "+(2*Y/H-1)*(2*Y/H-1))/1.41421356):cb=128:cr=128,format=yuv420p")


class Base(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.dir = Path(tempfile.mkdtemp(prefix="color ~ ñ "))
        cls.gris = cls.dir / "gris.mp4"
        ffmpeg(["-f", "lavfi", "-i", "color=c=gray:s=360x640:r=24:d=3",
                "-c:v", "libx264", "-pix_fmt", "yuv420p", str(cls.gris)])
        cls.calido = cls.dir / "calido.mp4"
        ffmpeg(["-f", "lavfi", "-i", "color=c=gray:s=360x640:r=24:d=3",
                "-vf", "colorchannelmixer=rr=1.2:bb=0.8", "-c:v", "libx264",
                "-pix_fmt", "yuv420p", str(cls.calido)])
        cls.vineta = cls.dir / "vineta.mp4"
        ffmpeg(["-f", "lavfi", "-i", "color=c=gray:s=360x640:r=24:d=3",
                "-vf", VINETA, "-c:v", "libx264", "-pix_fmt", "yuv420p", str(cls.vineta)])
        cls.largo = cls.dir / "largo.mp4"
        ffmpeg(["-f", "lavfi", "-i", "color=c=gray:s=360x640:r=24:d=5",
                "-c:v", "libx264", "-pix_fmt", "yuv420p", str(cls.largo)])


class TestMedidas(Base):

    def test_gris_parejo(self):
        rc, consola, datos = medir(self.gris, self.dir / "gris.json", "--todo")
        self.assertEqual(rc, 0, consola)
        m = datos["medidas"]
        self.assertAlmostEqual(m["luma_media"], 0.5, delta=0.02)
        self.assertLess(m["contraste"], 0.05)
        self.assertLess(m["saturacion"], 0.02)
        self.assertIsNone(m["piel_luma"])

    def test_calido_sube_la_temperatura(self):
        _, _, frio = medir(self.gris, self.dir / "f.json", "--todo")
        _, _, cal = medir(self.calido, self.dir / "c.json", "--todo")
        self.assertGreater(cal["medidas"]["temperatura"], frio["medidas"]["temperatura"])

    def test_vineta_en_las_esquinas(self):
        rc, consola, datos = medir(self.vineta, self.dir / "v.json", "--todo")
        self.assertEqual(rc, 0, consola)
        self.assertLess(datos["medidas"]["vineta"], 0.9)


class TestSinPersona(Base):

    def test_sin_cara_ni_un_cuadro(self):
        rc, consola, datos = medir(self.gris, self.dir / "nadie.json")
        self.assertEqual(rc, 0, consola)
        self.assertEqual(datos["con_persona"], 0)
        self.assertIsNone(datos["medidas"])
        self.assertIn("SIN PERSONA", consola)


class TestMuestreo(Base):

    def test_instantes_en_el_medio_del_tramo(self):
        rc, consola, datos = medir(self.largo, self.dir / "m.json",
                                   "--muestras", "6", "--desde", "1", "--hasta", "4")
        self.assertEqual(rc, 0, consola)
        t = [c["t"] for c in datos["por_cuadro"]]
        self.assertEqual(len(t), 6)
        for valor, esperado in zip(t, [1.25, 1.75, 2.25, 2.75, 3.25, 3.75]):
            self.assertAlmostEqual(valor, esperado, places=3)


class TestRobustez(Base):

    def test_ruta_con_espacio_tilde_y_ene(self):
        video = self.dir / "mí video ñ.mp4"
        salida = self.dir / "salida ñ.json"
        video.write_bytes(self.gris.read_bytes())
        rc, consola, datos = medir(video, salida, "--todo")
        self.assertEqual(rc, 0, consola)
        self.assertEqual(datos["video"], str(video))

    def test_dos_corridas_identicas(self):
        uno, dos = self.dir / "uno.json", self.dir / "dos.json"
        medir(self.gris, uno, "--todo")
        medir(self.gris, dos, "--todo")
        self.assertEqual(uno.read_bytes(), dos.read_bytes())


# --- S-118: --igualar y --aplicar --------------------------------------------------------

def correr(*args):
    """Corre la herramienta como la corre el ICM y devuelve (código, consola)."""
    r = subprocess.run([sys.executable, str(COLOR)] + [str(a) for a in args],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    return r.returncode, r.stdout


def json_de(archivo):
    ruta = Path(archivo)
    return json.loads(ruta.read_text(encoding="utf-8")) if ruta.is_file() else None


def escribir(destino, datos):
    destino = Path(destino)
    destino.write_text(json.dumps(datos, ensure_ascii=False), encoding="utf-8")
    return destino


def igualar(video, objetivo, filtro, *opts):
    rc, consola = correr("--igualar", video, objetivo, filtro, *opts)
    return rc, consola, json_de(filtro)


def ffprobe(args):
    r = subprocess.run(["ffprobe", "-v", "error", "-of", "json"] + [str(a) for a in args],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    return json.loads(r.stdout)


def duracion(video):
    return float(ffprobe(["-show_entries", "format=duration", video])["format"]["duration"])


def tiene_audio(video):
    return bool(ffprobe(["-select_streams", "a", "-show_entries", "stream=codec_type",
                         video]).get("streams"))


FUERTE = ("luma_media", "contraste", "saturacion", "temperatura", "tinte", "vineta")


class BaseIgualar(Base):
    """Los videos que piden los tests de `--igualar` y `--aplicar`."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.oscuro = cls.dir / "oscuro.mp4"
        ffmpeg(["-f", "lavfi", "-i", "color=c=0x595959:s=360x640:r=24:d=3",
                "-c:v", "libx264", "-pix_fmt", "yuv420p", str(cls.oscuro)])
        cls.negro = cls.dir / "negro.mp4"
        ffmpeg(["-f", "lavfi", "-i", "color=c=black:s=360x640:r=24:d=3",
                "-c:v", "libx264", "-pix_fmt", "yuv420p", str(cls.negro)])
        cls.tenue = cls.dir / "tenue.mp4"
        ffmpeg(["-f", "lavfi", "-i", "color=c=0x6b6157:s=360x640:r=24:d=3",
                "-c:v", "libx264", "-pix_fmt", "yuv420p", str(cls.tenue)])
        cls.con_audio = cls.dir / "con audio ñ.mp4"
        ffmpeg(["-f", "lavfi", "-i", "color=c=0x595959:s=360x640:r=24",
                "-f", "lavfi", "-i", "sine=frequency=440:sample_rate=48000", "-t", "3",
                "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", str(cls.con_audio)])


class TestIgualar(BaseIgualar):
    """La búsqueda del filtro: cada test pide un objetivo y mira el parámetro y la medida."""

    def test_luma_sube_al_objetivo(self):
        obj = escribir(self.dir / "obj_luma.json", {"luma_media": 0.5})
        rc, consola, f = igualar(self.oscuro, obj, self.dir / "f1.json", "--todo")
        self.assertEqual(rc, 0, consola)
        self.assertIn("OK", consola)
        self.assertLess(f["antes"]["luma_media"], 0.4)
        self.assertLessEqual(abs(f["despues"]["luma_media"] - 0.5), 0.02)
        self.assertGreater(f["parametros"]["B"], 0)

    def test_saturacion_sube_y_se_acerca(self):
        obj = escribir(self.dir / "obj_sat.json", {"saturacion": 0.5})
        rc, consola, f = igualar(self.tenue, obj, self.dir / "f2.json", "--todo")
        self.assertEqual(rc, 0, consola)
        self.assertGreater(f["parametros"]["S"], 1)
        self.assertLess(abs(f["despues"]["saturacion"] - 0.5),
                        abs(f["antes"]["saturacion"] - 0.5))

    def test_temperatura_sube_y_se_acerca(self):
        obj = escribir(self.dir / "obj_temp.json", {"temperatura": 0.2})
        rc, consola, f = igualar(self.tenue, obj, self.dir / "f3.json", "--todo")
        self.assertEqual(rc, 0, consola)
        self.assertGreater(f["parametros"]["T"], 0)
        self.assertLess(abs(f["despues"]["temperatura"] - 0.2),
                        abs(f["antes"]["temperatura"] - 0.2))

    def test_vineta_baja(self):
        obj = escribir(self.dir / "obj_vin.json", {"vineta": 0.8})
        rc, consola, f = igualar(self.gris, obj, self.dir / "f4.json", "--todo")
        self.assertEqual(rc, 0, consola)
        self.assertGreater(f["parametros"]["V"], 0)
        self.assertLess(f["despues"]["vineta"], f["antes"]["vineta"])

    def test_fuerza_cero_deja_todo_neutro(self):
        obj = escribir(self.dir / "obj_k0.json", {"luma_media": 0.5})
        rc, consola, f = igualar(self.oscuro, obj, self.dir / "f5.json", "--todo",
                                 "--fuerza", "0")
        self.assertEqual(rc, 0, consola)
        self.assertEqual(f["parametros"],
                         {"B": 0.0, "C": 1.0, "S": 1.0, "T": 0.0, "G": 0.0, "V": 0.0})
        self.assertEqual(f["fuerza"], 0)
        for clave in FUERTE:
            self.assertAlmostEqual(f["despues"][clave], f["antes"][clave], delta=0.005,
                                   msg=clave)

    def test_objetivo_imposible_marca_el_limite(self):
        obj = escribir(self.dir / "obj_imp.json", {"luma_media": 0.98})
        rc, consola, f = igualar(self.negro, obj, self.dir / "f6.json", "--todo")
        self.assertEqual(rc, 0, consola)
        self.assertLessEqual(f["vueltas"], 8)
        self.assertIn("B", f["en_limite"])

    def test_objetivo_de_style_system_y_de_medir(self):
        estilo = escribir(self.dir / "style-system.json",
                          {"color": {"objetivo": {"luma_media": 0.5}}})
        rc, consola, f = igualar(self.oscuro, estilo, self.dir / "f7a.json", "--todo")
        self.assertEqual(rc, 0, consola)
        self.assertGreater(f["parametros"]["B"], 0)
        self.assertAlmostEqual(f["objetivo"]["luma_media"], 0.5, places=3)
        medir(self.gris, self.dir / "ref.json", "--todo")
        rc, consola, g = igualar(self.oscuro, self.dir / "ref.json", self.dir / "f7b.json",
                                 "--todo")
        self.assertEqual(rc, 0, consola)
        self.assertGreater(g["parametros"]["B"], 0)

    def test_ruta_con_espacio_tilde_y_ene(self):
        video = self.dir / "mí corte ñ.mp4"
        video.write_bytes(self.oscuro.read_bytes())
        obj = escribir(self.dir / "objetivo ñ.json", {"luma_media": 0.5})
        rc, consola, f = igualar(video, obj, self.dir / "filtro ñ.json", "--todo")
        self.assertEqual(rc, 0, consola)
        self.assertEqual(f["video"], str(video))


class TestAplicar(BaseIgualar):
    """`--aplicar`: el filtro escrito encima del video, sin tocar audio ni duración."""

    def test_salida_igual_duracion_con_audio_y_el_color(self):
        obj = escribir(self.dir / "obj_ap.json", {"luma_media": 0.5})
        rc, consola, f = igualar(self.con_audio, obj, self.dir / "f8.json", "--todo")
        self.assertEqual(rc, 0, consola)
        salida = self.dir / "salida con ñ.mp4"
        rc, consola = correr("--aplicar", self.con_audio, self.dir / "f8.json", salida)
        self.assertEqual(rc, 0, consola)
        self.assertIn("OK", consola)
        self.assertAlmostEqual(duracion(salida), duracion(self.con_audio), delta=1 / 24 + 0.02)
        self.assertTrue(tiene_audio(salida))
        _, _, m = medir(salida, self.dir / "m8.json", "--todo")
        self.assertAlmostEqual(m["medidas"]["luma_media"], f["despues"]["luma_media"],
                               delta=0.03)


def cargar_color():
    """El módulo de la herramienta, para probar sus cuentas sin pasar por la consola."""
    spec = importlib.util.spec_from_file_location("color_en_prueba", COLOR)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class DetectorFijo:
    """YuNet de mentira: siempre la misma cara del cuadro medido (`ANCHO` = 360)."""

    CAJA = (150, 100, 60, 60)      # x, y, ancho, alto en px del cuadro medido

    def __init__(self):
        self.tam = None

    def setInputSize(self, tam):
        self.tam = tuple(tam)

    def detect(self, cuadro):
        x, y, w, h = self.CAJA
        return 1, np.array([[x, y, w, h, x + 15, y + 15, x + 45, y + 15, x + 30, y + 24,
                             x + 15, y + 40, x + 45, y + 40, 0.95]], dtype=np.float32)


class TestRegionDeLaPersona(BaseIgualar):
    """S-118: sin `--todo` las cuentas se hacen sobre el rectángulo de la persona (3 × el
    ancho y 4 × el alto de la cara, centrado en ella y recortado al cuadro), que el módulo
    tiene como `_region(cara, alto, ancho) -> (x, y, ancho, alto)` y que `por_cuadro` suma
    como `region` (null con `--todo`)."""

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.limpio = cls.dir / "limpio.mp4"
        ffmpeg(["-f", "lavfi", "-i", "color=c=0x595959:s=360x640:r=24:d=2",
                "-c:v", "libx264", "-pix_fmt", "yuv420p", str(cls.limpio)])
        cls.con_rect = cls.dir / "con rect.mp4"
        ffmpeg(["-f", "lavfi", "-i", "color=c=0x595959:s=360x640:r=24:d=2",
                "-vf", "drawbox=x=290:y=400:w=60:h=200:color=white:t=fill",
                "-c:v", "libx264", "-pix_fmt", "yuv420p", str(cls.con_rect)])

    def medir_con_detector(self, video, salida, *opts):
        mod = cargar_color()
        mod._yu = lambda alto: DetectorFijo()
        rc = mod.main(["--medir", str(video), str(salida)] + [str(o) for o in opts])
        return rc, json_de(salida)

    def test_region_3x4_centrada_y_recortada(self):
        mod = cargar_color()
        self.assertEqual(mod._region([100.0, 200.0, 50.0, 40.0], 640, 360),
                         (50, 140, 150, 160))
        self.assertEqual(mod._region([0.0, 0.0, 60.0, 50.0], 640, 360), (0, 0, 120, 125))

    def test_el_rectangulo_lejano_no_cambia_la_luma(self):
        rc, limpio = self.medir_con_detector(self.limpio, self.dir / "r1.json")
        self.assertEqual(rc, 0)
        rc, con = self.medir_con_detector(self.con_rect, self.dir / "r2.json")
        self.assertEqual(rc, 0)
        self.assertAlmostEqual(con["medidas"]["luma_media"], limpio["medidas"]["luma_media"],
                               delta=0.01)
        self.assertEqual(limpio["por_cuadro"][0]["region"], [90, 10, 180, 240])

    def test_con_todo_el_rectangulo_si_cambia_la_luma(self):
        rc, con = self.medir_con_detector(self.con_rect, self.dir / "r3.json", "--todo")
        rc2, limpio = self.medir_con_detector(self.limpio, self.dir / "r4.json", "--todo")
        self.assertEqual((rc, rc2), (0, 0))
        self.assertGreater(con["medidas"]["luma_media"], limpio["medidas"]["luma_media"])
        self.assertIsNone(con["por_cuadro"][0]["region"])

    def test_vineta_null_con_region_chica(self):
        _, datos = self.medir_con_detector(self.limpio, self.dir / "r5.json")
        self.assertIsNone(datos["medidas"]["vineta"])
        self.assertIsNone(datos["por_cuadro"][0]["vineta"])


# --- S-122: temperatura y tinte por canal, y la viñeta solo si hay -----------------------

class TestFiltroPorCanal(BaseIgualar):
    """El filtro mueve temperatura y tinte con ganancias por canal (`colorchannelmixer`), que sí
    cambian un gris neutro (S-122); la viñeta solo se busca si el objetivo la pide de verdad
    (menor que 0,95), porque una referencia con fondo claro da una viñeta mayor que 1 sin
    tener viñeta."""

    def test_temperatura_en_un_gris_neutro(self):
        obj = escribir(self.dir / "obj_t_gan.json", {"temperatura": 0.06})
        rc, consola, f = igualar(self.gris, obj, self.dir / "g1.json", "--todo")
        self.assertEqual(rc, 0, consola)
        self.assertGreater(f["parametros"]["T"], 0)
        self.assertLessEqual(abs(f["despues"]["temperatura"] - 0.06), 0.01)

    def test_tinte_en_un_gris_neutro(self):
        obj = escribir(self.dir / "obj_g_gan.json", {"tinte": 0.03})
        rc, consola, f = igualar(self.gris, obj, self.dir / "g2.json", "--todo")
        self.assertEqual(rc, 0, consola)
        self.assertGreater(f["parametros"]["G"], 0)
        self.assertLess(abs(f["despues"]["tinte"] - 0.03),
                        abs(f["antes"]["tinte"] - 0.03))

    def test_vineta_de_la_referencia_no_se_busca(self):
        _, _, antes = medir(self.gris, self.dir / "g3antes.json", "--todo")
        objetivo = {k: antes["medidas"][k] for k in FUERTE}
        objetivo["vineta"] = 1.2
        obj = escribir(self.dir / "obj_v_12.json", objetivo)
        rc, consola, f = igualar(self.gris, obj, self.dir / "g3.json", "--todo")
        self.assertEqual(rc, 0, consola)
        self.assertEqual(f["parametros"]["V"], 0.0)
        self.assertEqual(f["vueltas"], 1)

    def test_vineta_de_verdad_si_se_busca(self):
        obj = escribir(self.dir / "obj_v_08.json", {"vineta": 0.8})
        rc, consola, f = igualar(self.gris, obj, self.dir / "g4.json", "--todo")
        self.assertEqual(rc, 0, consola)
        self.assertGreater(f["parametros"]["V"], 0)

    def test_el_filtro_suma_ganancias_por_canal(self):
        texto = cargar_color()._texto_filtro(
            {"B": 0.0, "C": 1.0, "S": 1.0, "T": 0.1, "G": 0.05, "V": 0.3})
        self.assertIn("colorchannelmixer", texto)
        self.assertNotIn("colorbalance", texto)
        self.assertIn("rr=1.1000", texto)      # R = 1 + T
        self.assertIn("gg=1.0500", texto)      # Gg = 1 + G
        self.assertIn("bb=0.9000", texto)      # Bb = 1 − T
        self.assertIn("vignette=angle=0.3000", texto)

    def test_sin_vineta_no_hay_filtro_de_vineta(self):
        texto = cargar_color()._texto_filtro(
            {"B": 0.0, "C": 1.0, "S": 1.0, "T": 0.0, "G": 0.0, "V": 0.0})
        self.assertNotIn("vignette", texto)


if __name__ == "__main__":
    unittest.main()
