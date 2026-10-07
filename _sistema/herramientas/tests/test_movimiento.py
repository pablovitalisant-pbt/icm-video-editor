"""Tests de movimiento.py (S-073): ver y medir el movimiento de un video (tiras de
cuadros seguidos, eventos, tramos quietos).

Clips sintéticos: unos con `lavfi` y otros armando los cuadros con numpy y
codificándolos por tubería (así se controla exactamente en qué cuadro cambia la imagen,
que es lo que mide la herramienta). Nunca videos reales de Pablo. Carpeta temporal con
espacios, tildes y ñ.
"""

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np
from PIL import Image

RAIZ = Path(__file__).resolve().parents[1]
MOVIMIENTO = RAIZ / "movimiento.py"
ANCHO, ALTO = 320, 180
HUECO_LAMINA, ALTO_ETIQUETA = 4, 18      # cómo separa y rotula las láminas la herramienta

sys.path.insert(0, str(RAIZ))
try:
    import movimiento
except Exception:                      # en la fase de rojo la herramienta todavía no está
    movimiento = None

CLAVES = {"video", "fps", "duracion_s", "cuadros", "ancho", "alto", "con_alfa", "umbral",
          "eventos", "quieto_max", "hueco_max", "rapidos", "tiras", "hoja", "reglas"}
CLAVES_EVENTO = {"t", "dura_ms", "energia"}


def ffmpeg(args, entrada=None):
    return subprocess.run(["ffmpeg", "-y", "-v", "error"] + args, input=entrada,
                          capture_output=True)


def correr(*args):
    """Corre la herramienta y devuelve (código, stdout, stderr)."""
    r = subprocess.run([sys.executable, str(MOVIMIENTO), *[str(a) for a in args]],
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    return r.returncode, r.stdout, r.stderr


def metricas(carpeta):
    return json.loads((Path(carpeta) / "metricas.json").read_text(encoding="utf-8"))


def clip_lavfi(salida, filtro, segundos, fps=30):
    r = ffmpeg(["-f", "lavfi", "-i", filtro, "-t", str(segundos), "-r", str(fps),
                "-c:v", "libx264", "-pix_fmt", "yuv420p", str(salida)])
    if r.returncode != 0:
        raise RuntimeError("ffmpeg falló: " + r.stderr.decode("utf-8", "replace"))


def clip_de_cuadros(cuadros, salida, fps=30, codec="libx264", crf=None):
    """Codifica una lista de cuadros (HxWx3 RGB u HxWx4 RGBA) por tubería."""
    alto, ancho = cuadros[0].shape[:2]
    fmt = "rgba" if cuadros[0].shape[2] == 4 else "rgb24"
    args = ["-f", "rawvideo", "-pix_fmt", fmt, "-s", f"{ancho}x{alto}", "-r", str(fps), "-i", "-"]
    if codec == "libvpx-vp9":
        args += ["-c:v", "libvpx-vp9", "-pix_fmt", "yuva420p", "-auto-alt-ref", "0"]
    else:
        args += ["-c:v", codec, "-pix_fmt", "yuv420p"]
        if crf is not None:
            args += ["-crf", str(crf)]
    r = ffmpeg(args + [str(salida)], entrada=b"".join(c.tobytes() for c in cuadros))
    if r.returncode != 0:
        raise RuntimeError("ffmpeg falló: " + r.stderr.decode("utf-8", "replace"))
    return salida


def clip_sin_perdida(cuadros, salida, fps=30):
    """Codifica sin pérdida (H.264, -qp 0), conservando los bordes sub-píxel.

    Un codificador con pérdida borra el cambio de un borde que se mueve menos de un
    píxel por cuadro (crf 23 lo pierde del todo): con eso el clip no sirve para medir
    un empuje lento.
    """
    args = ["-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{ANCHO}x{ALTO}",
            "-r", str(fps), "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p",
            "-qp", "0", str(salida)]
    r = ffmpeg(args, entrada=b"".join(c.tobytes() for c in cuadros))
    if r.returncode != 0:
        raise RuntimeError("ffmpeg falló: " + r.stderr.decode("utf-8", "replace"))
    return salida


def caja(cuadro, x, y=70, lado=40, color=255, alfa=255):
    x0, x1 = max(x, 0), min(x + lado, cuadro.shape[1])
    if x1 <= x0:
        return cuadro
    cuadro[y:y + lado, x0:x1, :3] = color
    if cuadro.shape[2] == 4:
        cuadro[y:y + lado, x0:x1, 3] = alfa
    return cuadro


def clip_de_una_caja(carpeta, salida, cambios, fps=30, segundos=2.0, rgba=False):
    """Fondo negro (o transparente) y una caja que se mueve según `cambios`:
    {cuadro: x}. Entre los cuadros listados la caja se queda donde estaba."""
    n = int(round(segundos * fps))
    forma = (ALTO, ANCHO, 4 if rgba else 3)
    cuadros, x = [], -100
    for k in range(n):
        if k in cambios:
            x = cambios[k]
        cuadros.append(caja(np.zeros(forma, np.uint8), x))
    clip_de_cuadros(cuadros, salida, fps=fps, codec="libvpx-vp9" if rgba else "libx264")
    return salida


def clip_corte_y_deslizamiento(salida, fps=30, segundos=4.0):
    """Fondo negro que salta a blanco en el segundo 1,0 (un corte seco a pantalla
    completa: un solo cuadro con un cambio enorme) y, desde el segundo 3,0, una caja
    negra que se desliza 10 cuadros sobre el blanco (movimiento de verdad)."""
    cuadros = []
    for k in range(int(round(segundos * fps))):
        cuadro = np.full((ALTO, ANCHO, 3), 255 if k >= 30 else 0, np.uint8)
        if 90 <= k < 100:
            caja(cuadro, 40 + 20 * (k - 90), color=0)
        cuadros.append(cuadro)
    clip_de_cuadros(cuadros, salida, fps=fps)
    return salida


def tira_mas_grande(carpeta):
    tiras = sorted(Path(carpeta).glob("tira_rapido_*.jpg"))
    return tiras[0] if tiras else None


class TestHumo(unittest.TestCase):
    def test_humo_clip_con_movimiento(self):
        """1. Clip H.264 de 2 s a 30 fps con movimiento: todas las salidas y las claves."""
        with tempfile.TemporaryDirectory() as tmp:
            # No sirve `testsrc2`: ahí el movimiento es parejo en todos los cuadros, la
            # mediana de E no es 0 y el umbral (2,5 veces la mediana) no lo cruza ningún
            # cuadro. Es el mismo caso que la capa de gráficos: fondo quieto y un tramo
            # con movimiento.
            video = clip_de_una_caja(Path(tmp), Path(tmp) / "movimiento.mp4",
                                     {k: -40 + int(round(480 * (k / 30 - 1)))
                                      for k in range(30, 45)})
            salida = Path(tmp) / "salida"
            codigo, out, err = correr(video, salida)
            self.assertEqual(codigo, 0, err)
            self.assertTrue((salida / "metricas.json").is_file(), err)
            self.assertTrue((salida / "hoja.jpg").is_file())
            m = metricas(salida)
            self.assertEqual(CLAVES, set(m))
            self.assertEqual(m["cuadros"], 60)
            self.assertEqual(m["video"], video.name)
            self.assertFalse(m["con_alfa"])
            self.assertTrue(m["tiras"], "un clip con movimiento tiene que dar tiras")
            for nombre in m["tiras"]:
                self.assertTrue((salida / nombre).is_file(), nombre)
            self.assertIn("OK", out)
            self.assertIn("60 cuadros", out)

    def test_clip_quieto(self):
        """2. Un color, 2 s: sin eventos, sin rápidos, sin tiras, quieto = la duración."""
        with tempfile.TemporaryDirectory() as tmp:
            video = Path(tmp) / "quieto.mp4"
            clip_lavfi(video, f"color=c=black:s={ANCHO}x{ALTO}:rate=30", 2)
            salida = Path(tmp) / "salida"
            codigo, out, err = correr(video, salida)
            self.assertEqual(codigo, 0, err)
            m = metricas(salida)
            self.assertEqual(m["eventos"], [])
            self.assertEqual(m["rapidos"], [])
            self.assertEqual(m["tiras"], [])
            self.assertEqual(list(salida.glob("tira_rapido_*.jpg")), [])
            self.assertLessEqual(abs(m["quieto_max"]["segundos"] - 2.0), 1.5 / 30)


class TestEventos(unittest.TestCase):
    def test_un_evento_conocido(self):
        """3. La caja entra deslizándose desde el segundo 1,0 durante 0,5 s."""
        with tempfile.TemporaryDirectory() as tmp:
            video = clip_de_una_caja(Path(tmp), Path(tmp) / "caja.mp4",
                                     {k: -40 + int(round(480 * (k / 30 - 1)))
                                      for k in range(30, 45)})
            salida = Path(tmp) / "salida"
            codigo, out, err = correr(video, salida)
            self.assertEqual(codigo, 0, err)
            m = metricas(salida)
            self.assertEqual(len(m["eventos"]), 1, m["eventos"])
            ev = m["eventos"][0]
            self.assertEqual(CLAVES_EVENTO, set(ev))
            self.assertLessEqual(abs(ev["t"] - 1.0), 0.07)
            self.assertLessEqual(abs(ev["dura_ms"] - 500), 100)
            self.assertTrue(m["rapidos"], "tiene que haber un momento rápido")
            self.assertLessEqual(abs(m["rapidos"][0] - 1.0), 0.6)
            self.assertGreaterEqual(m["quieto_max"]["segundos"], 0.9)
            self.assertIsNotNone(tira_mas_grande(salida))

    def test_dos_cuadros_quietos_juntan_los_eventos(self):
        """4a. Dos cambios separados por 2 cuadros quietos son un solo evento."""
        with tempfile.TemporaryDirectory() as tmp:
            video = clip_de_una_caja(Path(tmp), Path(tmp) / "juntos.mp4",
                                     {30: 60, 33: 140})
            codigo, out, err = correr(video, Path(tmp) / "salida")
            self.assertEqual(codigo, 0, err)
            self.assertEqual(len(metricas(Path(tmp) / "salida")["eventos"]), 1)

    def test_diez_cuadros_quietos_separan_los_eventos(self):
        """4b. Separados por 10 cuadros quietos son dos eventos."""
        with tempfile.TemporaryDirectory() as tmp:
            video = clip_de_una_caja(Path(tmp), Path(tmp) / "separados.mp4",
                                     {30: 60, 41: 140})
            codigo, out, err = correr(video, Path(tmp) / "salida")
            self.assertEqual(codigo, 0, err)
            self.assertEqual(len(metricas(Path(tmp) / "salida")["eventos"]), 2)


class TestTransparencia(unittest.TestCase):
    def test_capa_vp9_con_alfa(self):
        """5. VP9 con transparencia: se detecta el alfa, el evento y el fondo compuesto."""
        with tempfile.TemporaryDirectory() as tmp:
            video = clip_de_una_caja(Path(tmp), Path(tmp) / "capa.webm",
                                     {k: -40 + int(round(480 * (k / 30 - 1)))
                                      for k in range(30, 45)}, rgba=True)
            salida = Path(tmp) / "salida"
            codigo, out, err = correr(video, salida)
            self.assertEqual(codigo, 0, err)
            m = metricas(salida)
            self.assertTrue(m["con_alfa"], "la capa VP9 tiene alfa")
            self.assertGreaterEqual(len(m["eventos"]), 1)
            tira = tira_mas_grande(salida)
            self.assertIsNotNone(tira)
            with Image.open(tira) as abierta:
                img = abierta.convert("RGB")
            esquina = img.getpixel((0, 0))
            for valor in esquina:
                self.assertLessEqual(abs(valor - 128), 6,
                                     f"la esquina debería ser gris 128, es {esquina}")
            pixeles = np.asarray(img, np.int16)
            gris = (np.abs(pixeles - 128) <= 10).all(axis=2).mean()
            self.assertGreater(gris, 0.4, "el fondo compuesto tiene que ser gris, no negro")


class TestFormato(unittest.TestCase):
    def test_25_fps(self):
        """6. Clip a 25 fps de 2 s: fps 25 y 50 cuadros."""
        with tempfile.TemporaryDirectory() as tmp:
            video = Path(tmp) / "v25.mp4"
            clip_lavfi(video, f"testsrc2=size={ANCHO}x{ALTO}:rate=25", 2, fps=25)
            salida = Path(tmp) / "salida"
            codigo, out, err = correr(video, salida)
            self.assertEqual(codigo, 0, err)
            m = metricas(salida)
            self.assertEqual(m["fps"], 25)
            self.assertEqual(m["cuadros"], 50)

    def test_rutas_con_espacios_tilde_y_ene(self):
        """7. Carpeta y archivo con espacios, tilde y ñ."""
        with tempfile.TemporaryDirectory() as tmp:
            carpeta = Path(tmp) / "salida con espacios y ñ" / "más tildé"
            carpeta.mkdir(parents=True)
            video = Path(tmp) / "clip de movimientó ñ.mp4"
            clip_lavfi(video, f"testsrc2=size={ANCHO}x{ALTO}:rate=30", 2)
            codigo, out, err = correr(video, carpeta)
            self.assertEqual(codigo, 0, err)
            m = metricas(carpeta)
            self.assertEqual(m["video"], video.name)
            self.assertTrue((carpeta / m["hoja"]).is_file())
            for nombre in m["tiras"]:
                self.assertTrue((carpeta / nombre).is_file())

    def test_hoja_max(self):
        """10. --hoja-max 5 con un clip de 10 s: la hoja trae 5 miniaturas."""
        with tempfile.TemporaryDirectory() as tmp:
            video = Path(tmp) / "largo.mp4"
            clip_lavfi(video, f"testsrc2=size={ANCHO}x{ALTO}:rate=30", 10)
            salida = Path(tmp) / "salida"
            codigo, out, err = correr(video, salida, "--hoja-max", "5")
            self.assertEqual(codigo, 0, err)
            # 5 miniaturas de 320 px de ancho en una fila (6 por fila como máximo)
            with Image.open(salida / "hoja.jpg") as img:
                self.assertGreaterEqual(img.width, 5 * 320)
                self.assertLess(img.width, 6 * 320)


class TestErroresEIdempotencia(unittest.TestCase):
    def test_corrupto_y_inexistente(self):
        """8. Bytes al azar con .mp4 y archivo que no existe: código 2, sin metricas.json."""
        with tempfile.TemporaryDirectory() as tmp:
            corrupto = Path(tmp) / "corrupto.mp4"
            corrupto.write_bytes(os.urandom(4096))
            for video in (corrupto, Path(tmp) / "no existe.mp4"):
                salida = Path(tmp) / ("salida_" + video.stem)
                codigo, out, err = correr(video, salida)
                self.assertEqual(codigo, 2, f"{video.name}: {out} {err}")
                self.assertIn(video.name, err, "el mensaje tiene que nombrar la ruta")
                self.assertFalse((salida / "metricas.json").exists())

    def test_dos_veces_lo_mismo(self):
        """9. Correr dos veces deja metricas.json idéntico."""
        with tempfile.TemporaryDirectory() as tmp:
            video = Path(tmp) / "movimiento.mp4"
            clip_lavfi(video, f"testsrc2=size={ANCHO}x{ALTO}:rate=30", 2)
            salida = Path(tmp) / "salida"
            self.assertEqual(correr(video, salida)[0], 0)
            primera = (salida / "metricas.json").read_bytes()
            self.assertEqual(correr(video, salida)[0], 0)
            self.assertEqual(primera, (salida / "metricas.json").read_bytes())


class TestFunciones(unittest.TestCase):
    """11. Las tres funciones puras, sin video."""

    def test_energia(self):
        self.assertIsNotNone(movimiento, "falta la herramienta movimiento.py")
        negro = np.zeros((100, 100, 4), np.uint8)
        self.assertEqual(movimiento.energia(negro, negro), 0)
        con_bloque = negro.copy()
        con_bloque[:10, :10] = 255           # 100 px de 10000, opacos y blancos
        # p = luminancia * alfa/255 = 255; media = 100*255/10000 = 2,55
        # alfa: media = 100*255/10000 = 2,55
        self.assertAlmostEqual(movimiento.energia(negro, con_bloque), 2.55 + 2.55, places=6)
        # dos cuadros opacos: solo cuenta la luminancia
        opaco = negro.copy()
        opaco[..., 3] = 255
        opaco_bloque = opaco.copy()
        opaco_bloque[:10, :10, :3] = 255
        self.assertAlmostEqual(movimiento.energia(opaco, opaco_bloque), 2.55, places=6)

    def test_eventos(self):
        self.assertIsNotNone(movimiento, "falta la herramienta movimiento.py")
        E = [0, 0, 5, 6, 0, 0, 0, 0, 0, 0, 0, 7, 0]
        ev = movimiento.eventos(E, 10, 1)
        self.assertEqual(len(ev), 2)
        self.assertAlmostEqual(ev[0]["t"], 0.2, places=6)
        self.assertAlmostEqual(ev[0]["dura_ms"], 200, places=6)
        self.assertAlmostEqual(ev[0]["energia"], 6, places=6)
        self.assertAlmostEqual(ev[1]["t"], 1.1, places=6)
        self.assertAlmostEqual(ev[1]["energia"], 7, places=6)
        # 2 cuadros quietos entre los dos tramos: es un solo evento, del cuadro 1 al 4
        juntos = movimiento.eventos([0, 5, 0, 0, 6, 0], 10, 1)
        self.assertEqual(len(juntos), 1)
        self.assertAlmostEqual(juntos[0]["t"], 0.1, places=6)
        self.assertAlmostEqual(juntos[0]["dura_ms"], 400, places=6)
        self.assertAlmostEqual(juntos[0]["energia"], 6, places=6)
        self.assertEqual(movimiento.eventos([0, 0, 0], 10, 1), [])

    def test_quieto_mas_largo(self):
        """27. El tramo más largo sin ningún cuadro con cambio, entre dos bordes."""
        self.assertIsNotNone(movimiento, "falta la herramienta movimiento.py")
        # sin cambios: el tramo entero, desde el arranque
        self.assertEqual(movimiento.quieto_mas_largo([], 0, 9, 10),
                         {"segundos": 1.0, "desde_s": 0.0})
        # con cambios cada pocos cuadros: el tramo más largo y dónde arranca
        q = movimiento.quieto_mas_largo([2, 4], 0, 10, 10)
        self.assertAlmostEqual(q["segundos"], 0.6, places=6)
        self.assertAlmostEqual(q["desde_s"], 0.5, places=6)
        # cambios fuera del tramo: no cuentan (ni antes de ini ni después de fin)
        q = movimiento.quieto_mas_largo([1, 20], 5, 15, 10)
        self.assertAlmostEqual(q["segundos"], 1.1, places=6)
        self.assertAlmostEqual(q["desde_s"], 0.0, places=6)
        # fin <= ini: nada
        self.assertEqual(movimiento.quieto_mas_largo([1, 2], 5, 5, 10),
                         {"segundos": 0.0, "desde_s": 0.0})
        self.assertEqual(movimiento.quieto_mas_largo([], 9, 4, 10),
                         {"segundos": 0.0, "desde_s": 0.0})


class TestHojaLarga(unittest.TestCase):
    def test_hoja_de_60_s_con_120_miniaturas(self):
        """15. 60 s sin --hoja-max: la hoja existe, metricas.json la nombra y trae 120."""
        with tempfile.TemporaryDirectory() as tmp:
            ancho_v, alto_v = 64, 114            # vertical y chico, como una capa real
            video = Path(tmp) / "larga.mp4"
            clip_lavfi(video, f"testsrc2=size={ancho_v}x{alto_v}:rate=30", 60, fps=30)
            salida = Path(tmp) / "salida"
            codigo, out, err = correr(video, salida)
            self.assertEqual(codigo, 0, err)
            m = metricas(salida)
            self.assertEqual(m["hoja"], "hoja.jpg")
            self.assertTrue((salida / m["hoja"]).is_file(), err)
            # Vertical: miniaturas de 180 px de ancho, 10 por fila, una cada 0,5 s.
            alto_min = round(alto_v * 180 / ancho_v)
            with Image.open(salida / m["hoja"]) as img:
                columnas = round((img.width + HUECO_LAMINA) / (180 + HUECO_LAMINA))
                filas = round((img.height + HUECO_LAMINA)
                              / (alto_min + ALTO_ETIQUETA + HUECO_LAMINA))
            self.assertEqual(columnas, 10, "van 10 por fila")
            self.assertEqual(columnas * filas, 120,
                             f"esperaba 120 miniaturas, hay {columnas * filas}")


class TestRapidos(unittest.TestCase):
    def test_el_corte_seco_no_le_gana_al_movimiento(self):
        """16. Un corte seco a pantalla completa no puede elegirse como el más rápido."""
        with tempfile.TemporaryDirectory() as tmp:
            video = clip_corte_y_deslizamiento(Path(tmp) / "corte.mp4")
            salida = Path(tmp) / "salida"
            codigo, out, err = correr(video, salida, "--rapidos", "1")
            self.assertEqual(codigo, 0, err)
            rapidos = metricas(salida)["rapidos"]
            self.assertEqual(len(rapidos), 1, rapidos)
            self.assertGreaterEqual(
                rapidos[0], 2.9,
                f"eligió el corte seco del segundo 1,0 ({rapidos[0]} s), no el movimiento")
            self.assertLessEqual(rapidos[0], 3.4)


class TestSegundaPasada(unittest.TestCase):
    def test_si_la_segunda_pasada_falla(self):
        """17. Si FFmpeg falla al pedir los cuadros: código 2 y sin metricas.json."""
        self.assertIsNotNone(movimiento, "falta la herramienta movimiento.py")
        with tempfile.TemporaryDirectory() as tmp:
            video = Path(tmp) / "quieto.mp4"
            clip_lavfi(video, f"color=c=black:s={ANCHO}x{ALTO}:rate=30", 2)
            salida = Path(tmp) / "salida"
            original, argv = subprocess.run, sys.argv

            def run_que_falla(args, *a, **resto):
                if any("select=" in str(x) for x in args):
                    error = "Error initializing filters"
                    if resto.get("text"):
                        return subprocess.CompletedProcess(args, 1, "", error)
                    return subprocess.CompletedProcess(args, 1, b"", error.encode())
                return original(args, *a, **resto)

            movimiento.subprocess.run = run_que_falla
            sys.argv = ["movimiento.py", str(video), str(salida)]
            try:
                codigo = movimiento.main()
            finally:
                movimiento.subprocess.run = original
                sys.argv = argv
            self.assertEqual(codigo, 2)
            self.assertFalse((salida / "metricas.json").exists())


# --- S-074: por golpe y por gráfico (paquetes.json, entrada/salida, hallazgos) ---

CLAVES_GRAFICO = {"id", "idea", "texto_hablado", "forma", "zona", "quieto_max_s",
                  "quieto_desde_s", "vacio_max_s", "vacio_desde_s", "salida", "golpes",
                  "lugar",   # S-094: la caja donde el gráfico tiene que estar
                  "bloques"}  # S-095: los bloques medidos de franjas.json, al final
CLAVES_GOLPE = {"n", "t", "palabra", "texto", "cambio", "inicio_ms", "lee_ms", "pico_ms",
                "dura_ms", "entrada", "tira"}
CLAVES_SALIDA = {"tipo", "dura_ms"}
CLAVES_HALLAZGO = {"grafico", "golpe", "tipo", "grave", "mensaje"}


def pintar(cuadro, x, alfa=255, y=70, lado=40, color=255):
    """Pinta una caja cuadrada con ese alfa (en un cuadro RGB el alfa no se guarda)."""
    x0, x1 = max(x, 0), min(x + lado, cuadro.shape[1])
    if x1 > x0 and alfa > 0:
        cuadro[y:y + lado, x0:x1, :3] = color
        if cuadro.shape[2] == 4:
            cuadro[y:y + lado, x0:x1, 3] = alfa
    return cuadro


def clip_alfa(salida, dibujar, segundos=3.0, fps=30):
    """Fondo transparente: `dibujar(k, cuadro)` dibuja lo que se ve en ese cuadro."""
    cuadros = []
    for k in range(int(round(segundos * fps))):
        cuadro = np.zeros((ALTO, ANCHO, 4), np.uint8)
        dibujar(k, cuadro)
        cuadros.append(cuadro)
    clip_de_cuadros(cuadros, salida, fps=fps, codec="libvpx-vp9")
    return salida


def clip_opaco(salida, dibujar, segundos=3.0, fps=30, fondo=128):
    """Fondo opaco liso (un panel): `dibujar(k, cuadro)` dibuja encima."""
    cuadros = []
    for k in range(int(round(segundos * fps))):
        cuadro = np.full((ALTO, ANCHO, 3), fondo, np.uint8)
        dibujar(k, cuadro)
        cuadros.append(cuadro)
    clip_de_cuadros(cuadros, salida, fps=fps)
    return salida


def escribir_paquetes(carpeta, graficos):
    ruta = Path(carpeta) / "paquetes.json"
    ruta.write_text(json.dumps({"graficos": graficos}, ensure_ascii=False), encoding="utf-8")
    return ruta


def un_grafico(gid="g01", desde=0.5, hasta=2.5, golpes=((1, 1.0),), panel=None):
    return {"id": gid, "desde_s": desde, "hasta_s": hasta, "zona": "banda", "panel": panel,
            "golpes": [{"n": n, "t": t, "selector": f"#{gid}-g{n}"} for n, t in golpes]}


def error_propio(err):
    """El error lo da la herramienta, no el analizador de argumentos."""
    return err.lstrip().startswith("movimiento.py:")


class TestGolpes(unittest.TestCase):
    def test_1_entrada_deslizando(self):
        """1. Una caja que entra deslizando en 0,3 s desde T."""
        self.assertIsNotNone(movimiento, "falta la herramienta movimiento.py")
        with tempfile.TemporaryDirectory() as tmp:
            carpeta, f0 = Path(tmp), 45                       # T = 1,5 s
            video = clip_alfa(carpeta / "desliza.webm",
                              lambda k, c: pintar(c, -40 + min(max(k - f0, 0), 9) * 18),
                              segundos=3.0)
            paquetes = escribir_paquetes(carpeta, [un_grafico(golpes=((1, 1.0),))])
            salida = carpeta / "salida"
            codigo, out, err = correr(video, salida, "--paquetes", paquetes)
            self.assertEqual(codigo, 0, err)
            m = metricas(salida)
            grafico = m["graficos"][0]
            self.assertEqual(set(grafico), CLAVES_GRAFICO)
            golpe = grafico["golpes"][0]
            self.assertEqual(set(golpe), CLAVES_GOLPE)
            self.assertTrue(golpe["cambio"])
            self.assertEqual(golpe["entrada"], "movimiento")
            self.assertGreaterEqual(golpe["lee_ms"], 0)
            self.assertLessEqual(golpe["lee_ms"], 150)
            self.assertEqual(m["hallazgos"], [])

    def test_2_entrada_por_fundido(self):
        """2. Una caja quieta cuyo alfa sube de 0 a 255 en 0,4 s."""
        self.assertIsNotNone(movimiento, "falta la herramienta movimiento.py")
        with tempfile.TemporaryDirectory() as tmp:
            carpeta, f0 = Path(tmp), 120                      # T = 4,0 s

            def dibujar(k, c):
                if k >= f0:
                    pintar(c, 100, min(255, round(255 * (k - f0) / 12)))

            video = clip_alfa(carpeta / "fundido.webm", dibujar, segundos=5.5)
            paquetes = escribir_paquetes(carpeta, [
                un_grafico(desde=3.0, hasta=4.6, golpes=((1, 1.0),))])
            salida = carpeta / "salida"
            codigo, out, err = correr(video, salida, "--paquetes", paquetes)
            self.assertEqual(codigo, 1, err)
            m = metricas(salida)
            self.assertEqual(m["graficos"][0]["golpes"][0]["entrada"], "fundido")
            fundidos = [h for h in m["hallazgos"] if h["tipo"] == "fundido"]
            self.assertTrue(fundidos, m["hallazgos"])
            self.assertEqual(set(fundidos[0]), CLAVES_HALLAZGO)
            self.assertTrue(fundidos[0]["grave"])
            linea = next(l for l in out.splitlines() if "g01" in l)
            self.assertRegex(linea, r"\b1\b")

    def test_3_entrada_de_un_cuadro(self):
        """3. La capa aparece entera en un solo cuadro: corte, sin hallazgo."""
        self.assertIsNotNone(movimiento, "falta la herramienta movimiento.py")
        with tempfile.TemporaryDirectory() as tmp:
            carpeta = Path(tmp)

            def dibujar(k, c):
                if 45 <= k < 75:
                    c[..., :3] = 255
                    c[..., 3] = 255

            video = clip_alfa(carpeta / "corte.webm", dibujar, segundos=3.0)
            paquetes = escribir_paquetes(carpeta, [un_grafico()])
            salida = carpeta / "salida"
            codigo, out, err = correr(video, salida, "--paquetes", paquetes)
            self.assertEqual(codigo, 0, err)
            m = metricas(salida)
            self.assertEqual(m["graficos"][0]["golpes"][0]["entrada"], "corte")
            self.assertEqual(m["hallazgos"], [])

    def test_4_entrada_tarde(self):
        """4. La caja entra recién 0,4 s después de T: hallazgo tarde."""
        self.assertIsNotNone(movimiento, "falta la herramienta movimiento.py")
        with tempfile.TemporaryDirectory() as tmp:
            carpeta, f0 = Path(tmp), 57                       # 0,4 s después de T = 1,5 s
            video = clip_alfa(carpeta / "tarde.webm",
                              lambda k, c: pintar(c, -40 + min(max(k - f0, 0), 9) * 18),
                              segundos=4.0)
            paquetes = escribir_paquetes(carpeta, [
                un_grafico(desde=0.5, hasta=3.5, golpes=((1, 1.0),))])
            salida = carpeta / "salida"
            codigo, out, err = correr(video, salida, "--paquetes", paquetes)
            self.assertEqual(codigo, 1, err)
            m = metricas(salida)
            self.assertGreater(m["graficos"][0]["golpes"][0]["lee_ms"], 150)
            self.assertEqual(sorted(h["tipo"] for h in m["hallazgos"]), ["tarde"])
            self.assertTrue(all(h["grave"] for h in m["hallazgos"]))

    def test_5_golpe_sin_nada(self):
        """5. Un golpe que no cambia nada en pantalla."""
        self.assertIsNotNone(movimiento, "falta la herramienta movimiento.py")
        with tempfile.TemporaryDirectory() as tmp:
            carpeta = Path(tmp)
            video = clip_alfa(carpeta / "vacio.webm", lambda k, c: None, segundos=3.0)
            paquetes = escribir_paquetes(carpeta, [un_grafico()])
            salida = carpeta / "salida"
            codigo, out, err = correr(video, salida, "--paquetes", paquetes)
            self.assertEqual(codigo, 1, err)
            m = metricas(salida)
            golpe = m["graficos"][0]["golpes"][0]
            self.assertIs(golpe["cambio"], False)
            for campo in ("inicio_ms", "lee_ms", "pico_ms", "dura_ms", "entrada"):
                self.assertIsNone(golpe[campo], f"{campo} tenía que ser null")
            self.assertTrue(any(h["tipo"] == "sin_cambio" and h["grave"]
                                for h in m["hallazgos"]), m["hallazgos"])

    def test_6_quieto(self):
        """6. Un gráfico que queda 3 s sin cambiar después de su último golpe."""
        self.assertIsNotNone(movimiento, "falta la herramienta movimiento.py")
        with tempfile.TemporaryDirectory() as tmp:
            carpeta, f0 = Path(tmp), 30                       # T = 1,0 s

            def dibujar(k, c):
                if f0 <= k < 150:
                    pintar(c, -40 + min(max(k - f0, 0), 9) * 18)

            video = clip_alfa(carpeta / "quieto.webm", dibujar, segundos=5.5)
            paquetes = escribir_paquetes(carpeta, [
                un_grafico(desde=0.5, hasta=5.0, golpes=((1, 0.5),))])
            salida = carpeta / "salida"
            codigo, out, err = correr(video, salida, "--paquetes", paquetes)
            self.assertEqual(codigo, 0, err)
            m = metricas(salida)
            self.assertGreater(m["graficos"][0]["quieto_max_s"], 2.0)
            # el tramo quieto arranca cuando la caja se queda en su lugar: T + 0,4 s
            desde = m["graficos"][0]["quieto_desde_s"]
            self.assertLessEqual(abs(desde - 1.367), 2.0 / 30, f"quieto_desde_s = {desde}")
            self.assertEqual(sorted(h["tipo"] for h in m["hallazgos"]), ["quieto"])
            self.assertFalse(m["hallazgos"][0]["grave"])


class TestSalidas(unittest.TestCase):
    """7. Cómo sale un gráfico, con las mismas reglas que la entrada."""

    def _correr_salida(self, carpeta, dibujar):
        video = clip_alfa(carpeta / "sale.webm", dibujar, segundos=3.0)
        paquetes = escribir_paquetes(carpeta, [
            un_grafico(desde=0.5, hasta=2.5, golpes=((1, 0.2),))])
        salida = carpeta / "salida"
        codigo, out, err = correr(video, salida, "--paquetes", paquetes)
        return codigo, err, salida

    def test_7a_salida_por_fundido(self):
        """7a. El alfa baja de 255 a 0 en los últimos 0,3 s."""
        self.assertIsNotNone(movimiento, "falta la herramienta movimiento.py")
        with tempfile.TemporaryDirectory() as tmp:
            def dibujar(k, c):
                if 21 <= k < 66:
                    pintar(c, 100, 255)
                elif 66 <= k < 75:
                    pintar(c, 100, round(255 * (1 - (k - 65) / 9)))

            codigo, err, carpeta = self._correr_salida(Path(tmp), dibujar)
            self.assertEqual(codigo, 1, err)
            m = metricas(carpeta)
            salida = m["graficos"][0]["salida"]
            self.assertEqual(set(salida), CLAVES_SALIDA)
            self.assertEqual(salida["tipo"], "fundido")
            self.assertGreaterEqual(salida["dura_ms"], 150)
            self.assertLessEqual(salida["dura_ms"], 450)
            self.assertTrue(any(h["tipo"] == "fundido" and h["grave"]
                                for h in m["hallazgos"]), m["hallazgos"])

    def test_7b_salida_de_un_cuadro(self):
        """7b. La capa se va entera en un solo cuadro: corte."""
        self.assertIsNotNone(movimiento, "falta la herramienta movimiento.py")
        with tempfile.TemporaryDirectory() as tmp:
            codigo, err, carpeta = self._correr_salida(
                Path(tmp), lambda k, c: pintar(c, 100, 255) if 21 <= k < 75 else None)
            self.assertEqual(codigo, 0, err)
            m = metricas(carpeta)
            self.assertEqual(m["graficos"][0]["salida"]["tipo"], "corte")
            self.assertEqual(m["hallazgos"], [])

    def test_7c_salida_deslizando(self):
        """7c. La caja se va deslizando 0,3 s."""
        self.assertIsNotNone(movimiento, "falta la herramienta movimiento.py")
        with tempfile.TemporaryDirectory() as tmp:
            def dibujar(k, c):
                if 21 <= k < 66:
                    pintar(c, 100, 255)
                elif 66 <= k < 75:
                    pintar(c, 100 + (k - 65) * 30, 255)

            codigo, err, carpeta = self._correr_salida(Path(tmp), dibujar)
            self.assertEqual(codigo, 0, err)
            m = metricas(carpeta)
            self.assertEqual(m["graficos"][0]["salida"]["tipo"], "movimiento")
            self.assertEqual(m["hallazgos"], [])


class TestPanel(unittest.TestCase):
    """8. Sobre un fondo opaco el alfa no cambia: se mide con p."""

    def test_8a_panel_con_deslizamiento(self):
        """8a. Una caja que se desliza sobre el panel."""
        self.assertIsNotNone(movimiento, "falta la herramienta movimiento.py")
        with tempfile.TemporaryDirectory() as tmp:
            carpeta, f0 = Path(tmp), 45                       # T = 1,5 s
            video = clip_opaco(carpeta / "panel-desliza.mp4",
                               lambda k, c: pintar(c, -40 + min(max(k - f0, 0), 9) * 18,
                                                   255 if k >= f0 else 0, color=0),
                               segundos=3.0)
            paquetes = escribir_paquetes(carpeta, [un_grafico()])
            salida = carpeta / "salida"
            codigo, out, err = correr(video, salida, "--paquetes", paquetes)
            self.assertEqual(codigo, 0, err)
            m = metricas(salida)
            self.assertEqual(m["graficos"][0]["golpes"][0]["entrada"], "movimiento")
            self.assertEqual(m["hallazgos"], [])

    def test_8b_panel_con_fundido(self):
        """8b. Una caja que aparece por fundido sobre el panel."""
        self.assertIsNotNone(movimiento, "falta la herramienta movimiento.py")
        with tempfile.TemporaryDirectory() as tmp:
            carpeta, f0 = Path(tmp), 120                      # T = 4,0 s

            def dibujar(k, c):
                if k >= f0:
                    pintar(c, 100, color=round(128 * (1 - min(k - f0, 12) / 12)))

            video = clip_opaco(carpeta / "panel-fundido.mp4", dibujar, segundos=5.5)
            paquetes = escribir_paquetes(carpeta, [
                un_grafico(desde=3.0, hasta=4.6, golpes=((1, 1.0),))])
            salida = carpeta / "salida"
            codigo, out, err = correr(video, salida, "--paquetes", paquetes)
            self.assertEqual(codigo, 1, err)
            m = metricas(salida)
            self.assertEqual(m["graficos"][0]["golpes"][0]["entrada"], "fundido")
            self.assertTrue(any(h["tipo"] == "fundido" and h["grave"]
                                for h in m["hallazgos"]), m["hallazgos"])


class TestGolpesJuntos(unittest.TestCase):
    def test_9_dos_golpes_a_0_3_s(self):
        """9. El movimiento del golpe grande no se le cuenta al golpe chico."""
        self.assertIsNotNone(movimiento, "falta la herramienta movimiento.py")
        with tempfile.TemporaryDirectory() as tmp:
            carpeta = Path(tmp)

            def dibujar(k, c):
                if k >= 45:                                   # T1 = 1,5 s: caja chica
                    pintar(c, -20 + min(max(k - 45, 0), 6) * 7, 255, y=10, lado=20)
                if k >= 54:                                   # T2 = 1,8 s: caja grande
                    pintar(c, -80 + min(max(k - 54, 0), 6) * 34, 255, y=80, lado=80)

            video = clip_alfa(carpeta / "dos.webm", dibujar, segundos=3.5)
            paquetes = escribir_paquetes(carpeta, [
                un_grafico(desde=0.5, hasta=3.0, golpes=((1, 1.0), (2, 1.3)))])
            salida = carpeta / "salida"
            codigo, out, err = correr(video, salida, "--paquetes", paquetes)
            self.assertEqual(codigo, 0, err)
            golpes = metricas(salida)["graficos"][0]["golpes"]
            self.assertEqual([g["n"] for g in golpes], [1, 2])
            for golpe in golpes:
                self.assertTrue(golpe["cambio"], golpe)
                self.assertEqual(golpe["entrada"], "movimiento")
                self.assertLessEqual(golpe["lee_ms"], 150, golpe)
            self.assertEqual(metricas(salida)["hallazgos"], [])


class TestTelefono(unittest.TestCase):
    def test_10_telefono(self):
        """10. telefono.jpg con un cuadro por golpe; sin --paquetes, código 2."""
        self.assertIsNotNone(movimiento, "falta la herramienta movimiento.py")
        with tempfile.TemporaryDirectory() as tmp:
            carpeta = Path(tmp)
            video = carpeta / "capa.mp4"
            telefono = carpeta / "candidato.mp4"
            clip_lavfi(video, f"testsrc2=size={ANCHO}x{ALTO}:rate=30", 3)
            clip_lavfi(telefono, f"testsrc2=size={ANCHO}x{ALTO}:rate=30", 3)
            paquetes = escribir_paquetes(carpeta, [
                un_grafico(golpes=((1, 0.5), (2, 1.0), (3, 1.5)))])
            salida = carpeta / "salida"
            codigo, out, err = correr(video, salida, "--paquetes", paquetes,
                                      "--telefono", telefono)
            self.assertTrue((salida / "telefono.jpg").is_file(), err)
            with Image.open(salida / "telefono.jpg") as imagen:
                alto_min = round(ALTO * 360 / ANCHO)
                columnas = round((imagen.width + HUECO_LAMINA) / (360 + HUECO_LAMINA))
                filas = round((imagen.height + HUECO_LAMINA)
                              / (alto_min + ALTO_ETIQUETA + HUECO_LAMINA))
            self.assertEqual(columnas * filas, 3)
            codigo, out, err = correr(video, salida, "--telefono", telefono)
            self.assertEqual(codigo, 2, f"{out} {err}")
            self.assertTrue(error_propio(err), err)
            codigo, out, err = correr(video, salida, "--paquetes", paquetes,
                                      "--telefono", carpeta / "no existe.mp4")
            self.assertEqual(codigo, 2, f"{out} {err}")
            self.assertTrue(error_propio(err), err)


class TestPaquetesRotos(unittest.TestCase):
    def test_11_paquetes_que_no_sirven(self):
        """11. paquetes.json que no existe, que no es JSON y sin gráficos."""
        self.assertIsNotNone(movimiento, "falta la herramienta movimiento.py")
        with tempfile.TemporaryDirectory() as tmp:
            carpeta = Path(tmp)
            video = carpeta / "v.mp4"
            clip_lavfi(video, f"color=c=black:s={ANCHO}x{ALTO}:rate=30", 1)
            roto = carpeta / "roto.json"
            roto.write_text("no es json {", encoding="utf-8")
            vacio = carpeta / "sin.json"
            vacio.write_text('{"video": "x"}', encoding="utf-8")
            salida = carpeta / "salida"
            for paquetes in (carpeta / "no existe.json", roto, vacio):
                codigo, out, err = correr(video, salida, "--paquetes", paquetes)
                self.assertEqual(codigo, 2, f"{paquetes.name}: {out} {err}")
                self.assertTrue(error_propio(err), err)


class TestClasificar(unittest.TestCase):
    def test_12_clasificar(self):
        """12. La función pura, con arreglos escritos a mano: un caso de cada tipo."""
        self.assertIsNotNone(movimiento, "falta la herramienta movimiento.py")
        clasificar = getattr(movimiento, "clasificar", None)
        self.assertIsNotNone(clasificar, "falta clasificar(cuadros, fps)")

        limpio = np.zeros((ALTO, ANCHO, 4), np.uint8)
        opaco = limpio.copy()
        opaco[..., 3] = 255
        self.assertEqual(clasificar([limpio, limpio, opaco], 30), "corte")

        desliza, x = [limpio], -40
        for _ in range(10):
            cuadro = limpio.copy()
            pintar(cuadro, x, 255)
            desliza.append(cuadro)
            x += 18
        self.assertEqual(clasificar(desliza, 30), "movimiento")

        fundido = []
        for i in range(13):
            cuadro = np.zeros((ALTO, ANCHO, 4), np.uint8)
            pintar(cuadro, 100, round(255 * i / 12))
            fundido.append(cuadro)
        self.assertEqual(clasificar(fundido, 30), "fundido")


class TestSinPaquetes(unittest.TestCase):
    def test_13_sin_paquetes_igual_que_antes(self):
        """13. Sin --paquetes, metricas.json es el de siempre."""
        self.assertIsNotNone(movimiento, "falta la herramienta movimiento.py")
        with tempfile.TemporaryDirectory() as tmp:
            carpeta = Path(tmp)
            video = clip_de_una_caja(carpeta, carpeta / "mov.mp4",
                                     {30 + i: 40 + 20 * i for i in range(10)})
            salida = carpeta / "salida"
            codigo, out, err = correr(video, salida)
            self.assertEqual(codigo, 0, err)
            m = metricas(salida)
            self.assertEqual(set(m), CLAVES)
            self.assertNotIn("graficos", m)
            self.assertNotIn("hallazgos", m)


# --- S-083: `lee_ms` es cuándo se ve lo primero del golpe; `pico_ms`, el golpe más fuerte ---

class TestLecturaDelGolpe(unittest.TestCase):
    """La lectura se mide por área de píxeles cambiados contra el cuadro de antes de T
    (0,3 % del cuadro), no por el cuadro de más energía de la ventana."""

    def test_15_entrada_en_dos_tiempos(self):
        """15. Caja chica en T y caja grande 0,3 s después: se lee temprano, el pico es tarde."""
        self.assertIsNotNone(movimiento, "falta la herramienta movimiento.py")
        with tempfile.TemporaryDirectory() as tmp:
            carpeta, f0 = Path(tmp), 45                       # T = 1,5 s

            def dibujar(k, c):
                if k >= f0 + 1:                               # lo primero: caja chica (1 %)
                    pintar(c, 130, 255, y=60, lado=24)
                if k >= f0 + 9:                               # 0,3 s después: caja grande (20 %)
                    pintar(c, 20, 255, y=20, lado=108)

            video = clip_alfa(carpeta / "dos-tiempos.webm", dibujar, segundos=3.0)
            paquetes = escribir_paquetes(carpeta, [
                un_grafico(desde=0.5, hasta=2.5, golpes=((1, 1.0),))])
            salida = carpeta / "salida"
            codigo, out, err = correr(video, salida, "--paquetes", paquetes)
            self.assertEqual(codigo, 0, err)
            m = metricas(salida)
            golpe = m["graficos"][0]["golpes"][0]
            self.assertTrue(golpe["cambio"], golpe)
            self.assertGreaterEqual(golpe["lee_ms"], 0, golpe)
            self.assertLessEqual(golpe["lee_ms"], 100,
                                 f"se lee {golpe['lee_ms']} ms: lo primero entra en T")
            self.assertGreaterEqual(golpe["pico_ms"], 250,
                                    f"el pico llega a los {golpe['pico_ms']} ms")
            self.assertEqual([h for h in m["hallazgos"] if h["grave"]], [], m["hallazgos"])

    def test_16_lo_mismo_al_reves_se_lee_tarde(self):
        """16. Nada hasta T + 0,3 s y ahí entra la caja grande: hallazgo tarde."""
        self.assertIsNotNone(movimiento, "falta la herramienta movimiento.py")
        with tempfile.TemporaryDirectory() as tmp:
            carpeta, f0 = Path(tmp), 45                       # T = 1,5 s
            video = clip_alfa(carpeta / "tarde.webm",
                              lambda k, c: pintar(c, 20, 255, y=20, lado=108) if k >= f0 + 9
                              else None, segundos=3.0)
            paquetes = escribir_paquetes(carpeta, [
                un_grafico(desde=0.5, hasta=2.5, golpes=((1, 1.0),))])
            salida = carpeta / "salida"
            codigo, out, err = correr(video, salida, "--paquetes", paquetes)
            self.assertEqual(codigo, 1, err)
            m = metricas(salida)
            self.assertGreater(m["graficos"][0]["golpes"][0]["lee_ms"], 150, m)
            self.assertTrue(any(h["tipo"] == "tarde" for h in m["hallazgos"]), m["hallazgos"])

    def test_17_trazo_lento(self):
        """17. Una línea de 2 px que crece 0,8 s y tarda en cubrir el 0,3 %: hallazgo tarde."""
        self.assertIsNotNone(movimiento, "falta la herramienta movimiento.py")
        with tempfile.TemporaryDirectory() as tmp:
            carpeta, f0 = Path(tmp), 30                       # T = 1,0 s

            def dibujar(k, c):
                if k > f0:
                    ancho = min(ANCHO, round(ANCHO * (k - f0) / 24))
                    c[10:12, :ancho] = 255

            video = clip_opaco(carpeta / "trazo.mp4", dibujar, segundos=3.0)
            paquetes = escribir_paquetes(carpeta, [
                un_grafico(desde=0.5, hasta=3.0, golpes=((1, 0.5),))])
            salida = carpeta / "salida"
            codigo, out, err = correr(video, salida, "--paquetes", paquetes)
            self.assertEqual(codigo, 1, err)
            m = metricas(salida)
            self.assertGreater(m["graficos"][0]["golpes"][0]["lee_ms"], 150, m)
            self.assertTrue(any(h["tipo"] == "tarde" for h in m["hallazgos"]), m["hallazgos"])

    def test_18_golpe_diminuto(self):
        """18. Una caja de menos del 0,3 % del cuadro: se lee en T y no hay tarde."""
        self.assertIsNotNone(movimiento, "falta la herramienta movimiento.py")
        with tempfile.TemporaryDirectory() as tmp:
            carpeta, f0 = Path(tmp), 45                       # T = 1,5 s
            video = clip_alfa(carpeta / "diminuto.webm",
                              lambda k, c: pintar(c, 150, 255, y=80, lado=12)
                              if k >= f0 + 1 else None, segundos=3.0)
            paquetes = escribir_paquetes(carpeta, [
                un_grafico(desde=0.5, hasta=2.5, golpes=((1, 1.0),))])
            salida = carpeta / "salida"
            codigo, out, err = correr(video, salida, "--paquetes", paquetes)
            self.assertEqual(codigo, 0, err)
            m = metricas(salida)
            golpe = m["graficos"][0]["golpes"][0]
            self.assertTrue(golpe["cambio"], golpe)
            self.assertGreaterEqual(golpe["lee_ms"], 0, golpe)
            self.assertLessEqual(golpe["lee_ms"], 100, golpe)
            self.assertEqual([h for h in m["hallazgos"] if h["grave"]], [], m["hallazgos"])

    def test_19_lo_que_ya_estaba_no_cuenta(self):
        """19. Una caja quieta desde antes de T no suma: lo nuevo se lee tarde."""
        self.assertIsNotNone(movimiento, "falta la herramienta movimiento.py")
        with tempfile.TemporaryDirectory() as tmp:
            carpeta, f0 = Path(tmp), 45                       # T = 1,5 s

            def dibujar(k, c):
                pintar(c, 20, 255, y=20, lado=108)            # quieta desde antes de T
                if k >= f0 + 9:                               # 0,3 s después: caja chica nueva
                    pintar(c, 150, 255, y=80, lado=24)

            video = clip_alfa(carpeta / "quieta.webm", dibujar, segundos=3.0)
            paquetes = escribir_paquetes(carpeta, [
                un_grafico(desde=0.5, hasta=2.5, golpes=((1, 1.0),))])
            salida = carpeta / "salida"
            codigo, out, err = correr(video, salida, "--paquetes", paquetes)
            self.assertEqual(codigo, 1, err)
            m = metricas(salida)
            self.assertGreater(m["graficos"][0]["golpes"][0]["lee_ms"], 150, m)
            self.assertTrue(any(h["tipo"] == "tarde" for h in m["hallazgos"]), m["hallazgos"])

    def test_20_pico_ms_en_cada_golpe(self):
        """20. `pico_ms` está en un golpe con cambio y es null en uno sin cambio."""
        self.assertIsNotNone(movimiento, "falta la herramienta movimiento.py")
        with tempfile.TemporaryDirectory() as tmp:
            carpeta, f0 = Path(tmp), 30                       # T1 = 1,0 s; T2 = 2,5 s

            def dibujar(k, c):
                if k >= f0:
                    pintar(c, -40 + min(max(k - f0, 0), 9) * 18, 255)

            video = clip_alfa(carpeta / "dos-golpes.webm", dibujar, segundos=4.0)
            paquetes = escribir_paquetes(carpeta, [
                un_grafico(desde=0.5, hasta=3.5, golpes=((1, 0.5), (2, 2.0)))])
            salida = carpeta / "salida"
            codigo, out, err = correr(video, salida, "--paquetes", paquetes)
            m = metricas(salida)
            con_cambio, sin_cambio = m["graficos"][0]["golpes"]
            self.assertTrue(con_cambio["cambio"], con_cambio)
            self.assertIn("pico_ms", con_cambio)
            self.assertIsInstance(con_cambio["pico_ms"], int, con_cambio)
            self.assertFalse(sin_cambio["cambio"], sin_cambio)
            self.assertIn("pico_ms", sin_cambio)
            self.assertIsNone(sin_cambio["pico_ms"], sin_cambio)


# --- S-084: un tramo está quieto cuando no cambia nada a la vista ---

LADO_CAJA = 76          # 76x76 en 320x180: alrededor del 10 % del cuadro
FONDO = 128


def panel(segundos, fps=30, valor=FONDO):
    """Cuadros de un fondo liso, para armar un clip por tubería."""
    return [np.full((ALTO, ANCHO, 3), valor, np.uint8)
            for _ in range(int(round(segundos * fps)))]


def caja_aa(w, h, x, y, valor=255, fondo=FONDO):
    """Un cuadro con una caja de bordes con cobertura sub-píxel (antialias): así un
    crecimiento de una centésima por cuadro cambia algo en la imagen."""
    xs = np.clip(np.minimum(np.arange(ANCHO) + 1, x + w) - np.maximum(np.arange(ANCHO), x), 0, 1)
    ys = np.clip(np.minimum(np.arange(ALTO) + 1, y + h) - np.maximum(np.arange(ALTO), y), 0, 1)
    cov = ys[:, None] * xs[None, :]
    return np.repeat((fondo + (valor - fondo) * cov).round().astype(np.uint8)[..., None], 3, 2)


def cuadros_empuje_lento(segundos=5.5, f0=30, dura=90, fps=30):
    """La caja entra de un cuadro en `f0` y desde ahí crece de 1,00 a 1,03 durante
    `dura` cuadros (3 s a 30 fps): un empuje lento y continuo, como el reposo de un estilo."""
    cuadros, p0 = panel(segundos, fps), f0 + 1
    for k in range(p0, len(cuadros)):
        g = 1.0 + 0.03 * min(k - p0, dura) / dura
        cuadros[k] = caja_aa(LADO_CAJA * g, LADO_CAJA * g, 120.0, 50.0)
    return cuadros


def cuadros_empuje_lento_todo(segundos=3.0, fps=30):
    """La caja está desde el primer cuadro y crece de 1,00 a 1,03 durante todo el clip."""
    n = int(round(segundos * fps))
    return [caja_aa(LADO_CAJA * (1.0 + 0.03 * k / (n - 1)),
                    LADO_CAJA * (1.0 + 0.03 * k / (n - 1)), 120.0, 50.0)
            for k in range(n)]


def cuadros_deriva_lenta(segundos=5.5, f0=30, dura=90, px=12.0, fps=30):
    """La caja entra de un cuadro en `f0` y desde ahí se corre `px` del lienzo en `dura`."""
    cuadros = panel(segundos, fps)
    for k in range(f0 + 1, len(cuadros)):
        dx = px * min(k - (f0 + 1), dura) / dura
        cuadros[k] = caja_aa(LADO_CAJA, LADO_CAJA, 120.0 + dx, 50.0)
    return cuadros


def cuadros_quietos(segundos=5.5, f0=30, fps=30):
    """La caja entra de un cuadro en `f0` y se queda quieta el resto del clip."""
    cuadros = panel(segundos, fps)
    for k in range(f0 + 1, len(cuadros)):
        cuadros[k] = caja_aa(LADO_CAJA, LADO_CAJA, 120.0, 50.0)
    return cuadros


class TestQuietoProlongado(unittest.TestCase):
    """22-26. Un movimiento lento y continuo no es un tramo quieto."""

    def _con_grafico(self, carpeta, cuadros, hasta=4.5):
        """Un gráfico con un solo golpe en T = 0,5 s, sobre el clip que se le pase."""
        video = clip_sin_perdida(cuadros, carpeta / "lento.mp4")
        paquetes = escribir_paquetes(carpeta, [
            un_grafico(desde=0.5, hasta=hasta, golpes=((1, 0.5),))])
        salida = carpeta / "salida"
        codigo, out, err = correr(video, salida, "--paquetes", paquetes)
        self.assertEqual(codigo, 0, err)
        return metricas(salida)

    def test_22_empuje_lento_no_es_quieto(self):
        """22. La caja entra en T y crece 1,00 a 1,03 en 3 s: no hay tramo quieto."""
        self.assertIsNotNone(movimiento, "falta la herramienta movimiento.py")
        with tempfile.TemporaryDirectory() as tmp:
            m = self._con_grafico(Path(tmp), cuadros_empuje_lento())
            self.assertLess(m["graficos"][0]["quieto_max_s"], 1.0, m["graficos"][0])
            self.assertNotIn("quieto", [h["tipo"] for h in m["hallazgos"]], m["hallazgos"])

    def test_23_quieto_de_verdad(self):
        """23. La misma caja, quieta 3 s: el hallazgo `quieto` sigue (guardia)."""
        self.assertIsNotNone(movimiento, "falta la herramienta movimiento.py")
        with tempfile.TemporaryDirectory() as tmp:
            m = self._con_grafico(Path(tmp), cuadros_quietos())
            self.assertGreater(m["graficos"][0]["quieto_max_s"], 2.0, m["graficos"][0])
            self.assertIn("quieto", [h["tipo"] for h in m["hallazgos"]], m["hallazgos"])

    def test_24_deriva_lenta_no_es_quieto(self):
        """24. La caja se corre 12 px en 3 s: tampoco hay tramo quieto."""
        self.assertIsNotNone(movimiento, "falta la herramienta movimiento.py")
        with tempfile.TemporaryDirectory() as tmp:
            m = self._con_grafico(Path(tmp), cuadros_deriva_lenta())
            self.assertNotIn("quieto", [h["tipo"] for h in m["hallazgos"]], m["hallazgos"])

    def test_25_sin_paquetes_el_quieto_del_video(self):
        """25. Sin --paquetes: el empuje lento no da quieto; un clip quieto, toda su duración."""
        self.assertIsNotNone(movimiento, "falta la herramienta movimiento.py")
        with tempfile.TemporaryDirectory() as tmp:
            carpeta = Path(tmp)
            video = clip_sin_perdida(cuadros_empuje_lento_todo(), carpeta / "empuje.mp4")
            codigo, out, err = correr(video, carpeta / "s_empuje")
            self.assertEqual(codigo, 0, err)
            q = metricas(carpeta / "s_empuje")["quieto_max"]
            self.assertLess(q["segundos"], 1.0, q)
            video = clip_de_cuadros(panel(3.0), carpeta / "quieto.mp4")
            codigo, out, err = correr(video, carpeta / "s_quieto")
            self.assertEqual(codigo, 0, err)
            q = metricas(carpeta / "s_quieto")["quieto_max"]
            self.assertLessEqual(abs(q["segundos"] - 3.0), 1.5 / 30, q)

    def test_26_ruido_de_compresion_no_es_cambio(self):
        """26. Un clip quieto con pérdida (crf 30) y fondo con textura: quieto entero."""
        self.assertIsNotNone(movimiento, "falta la herramienta movimiento.py")
        with tempfile.TemporaryDirectory() as tmp:
            carpeta = Path(tmp)
            rng = np.random.default_rng(7)
            textura = rng.integers(90, 170, (ALTO, ANCHO, 3), dtype=np.uint8)
            cuadros = [textura.copy() for _ in range(90)]
            video = clip_de_cuadros(cuadros, carpeta / "textura.mp4", crf=30)
            codigo, out, err = correr(video, carpeta / "salida")
            self.assertEqual(codigo, 0, err)
            q = metricas(carpeta / "salida")["quieto_max"]
            self.assertLessEqual(abs(q["segundos"] - 3.0), 1.5 / 30, q)


# --- S-086: el lugar vacío de un gráfico (`vacio`) y el guion en metricas.json ---

PANEL_ENTERO = {"x0": 0, "y0": 0, "x1": ANCHO, "y1": ALTO}   # 320x180: se mide 1 a 1
ZONA_ARRIBA = {"x0": 40, "y0": 30, "x1": 280, "y1": 150}


def bloque(cuadro, x0, y0, x1, y1, valor=255):
    """Un rectángulo lleno, recortado al cuadro."""
    x0, y0 = max(int(x0), 0), max(int(y0), 0)
    x1, y1 = min(int(x1), cuadro.shape[1]), min(int(y1), cuadro.shape[0])
    if x1 > x0 and y1 > y0:
        cuadro[y0:y1, x0:x1] = valor
    return cuadro


def clip_panel(salida, dibujar, segundos=4.0, fps=30, fondo=128):
    """Un panel opaco y liso, sin pérdida (el color exacto importa): `dibujar(k, cuadro)`
    dibuja lo que se ve en ese cuadro."""
    cuadros = []
    for k in range(int(round(segundos * fps))):
        cuadro = np.full((ALTO, ANCHO, 3), fondo, np.uint8)
        dibujar(k, cuadro)
        cuadros.append(cuadro)
    return clip_sin_perdida(cuadros, salida, fps=fps)


def paquetes_con_zona(carpeta, graficos, zona_segura=None, nombre="paquetes.json"):
    """`paquetes.json` con los gráficos y, si se pide, la zona segura de arriba."""
    datos = {"graficos": graficos}
    if zona_segura is not None:
        datos["zona_segura"] = zona_segura
    ruta = Path(carpeta) / nombre
    ruta.write_text(json.dumps(datos, ensure_ascii=False), encoding="utf-8")
    return ruta


class TestLugarVacio(unittest.TestCase):
    """29-34. El lugar vacío se mide con píxeles: el panel si lo trae, la zona segura si
    la zona es `pantalla`, y nada si es una banda sin panel."""

    def _medir(self, carpeta, dibujar, graficos, zona_segura=None, segundos=4.0,
               fondo=128):
        video = clip_panel(carpeta / "panel.mp4", dibujar, segundos=segundos, fondo=fondo)
        paquetes = paquetes_con_zona(carpeta, graficos, zona_segura)
        salida = carpeta / "salida"
        codigo, out, err = correr(video, salida, "--paquetes", paquetes)
        return codigo, out, err, salida

    def test_29_pieza_chica_sola(self):
        """29. Una pieza chica sola en una esquina 1,8 s y después el lugar lleno:
        `vacio_max_s` entre 1,5 y 2,5, hallazgo `vacio` no grave y código 0."""
        self.assertIsNotNone(movimiento, "falta la herramienta movimiento.py")
        with tempfile.TemporaryDirectory() as tmp:
            carpeta = Path(tmp)

            def dibujar(k, c):
                if k >= 15:
                    bloque(c, 10, 10, 70, 50)          # una pieza en la celda de arriba a la izquierda
                if k >= 84:                            # a los 2,8 s el lugar se llena
                    bloque(c, 6, 6, 314, 174)

            codigo, out, err, salida = self._medir(
                carpeta, dibujar,
                [un_grafico(desde=0.0, hasta=4.0, golpes=((1, 0.5),), panel=PANEL_ENTERO)])
            self.assertEqual(codigo, 0, f"{out} {err}")
            m = metricas(salida)
            g = m["graficos"][0]
            self.assertGreaterEqual(g["vacio_max_s"], 1.5, g)
            self.assertLessEqual(g["vacio_max_s"], 2.5, g)
            self.assertLessEqual(abs(g["vacio_desde_s"] - 1.0), 0.1, g)
            vacios = [h for h in m["hallazgos"] if h["tipo"] == "vacio"]
            self.assertTrue(vacios, m["hallazgos"])
            self.assertEqual(set(vacios[0]), CLAVES_HALLAZGO)
            self.assertIsNone(vacios[0]["golpe"])
            self.assertFalse(vacios[0]["grave"])

    def test_30_panel_lleno_desde_el_golpe(self):
        """30. El lugar se llena en el primer golpe y no vuelve a vaciarse: `vacio_max_s`
        de 0,2 o menos y sin hallazgos."""
        self.assertIsNotNone(movimiento, "falta la herramienta movimiento.py")
        with tempfile.TemporaryDirectory() as tmp:
            carpeta = Path(tmp)

            def dibujar(k, c):
                if k < 15:
                    return
                paso = max(0, (k - 50) // 10)          # crece 1 px cada 10 cuadros: no queda quieto
                bloque(c, 20 - paso, 20 - paso, 300 + paso, 160 + paso)

            codigo, out, err, salida = self._medir(
                carpeta, dibujar,
                [un_grafico(desde=0.0, hasta=4.0, golpes=((1, 0.5),), panel=PANEL_ENTERO)])
            self.assertEqual(codigo, 0, f"{out} {err}")
            m = metricas(salida)
            g = m["graficos"][0]
            self.assertLessEqual(g["vacio_max_s"], 0.2, g)
            self.assertEqual(m["hallazgos"], [])

    def test_31_pieza_chica_de_0_6_s(self):
        """31. La pieza chica sola dura 0,6 s: por debajo de 1 s, sin hallazgo `vacio`."""
        self.assertIsNotNone(movimiento, "falta la herramienta movimiento.py")
        with tempfile.TemporaryDirectory() as tmp:
            carpeta = Path(tmp)

            def dibujar(k, c):
                if 16 <= k < 50:
                    bloque(c, 10, 10, 70, 50)          # 0,66 s sola
                elif k >= 50:
                    paso = max(0, (k - 50) // 10)
                    bloque(c, 6 - paso, 6 - paso, 314 + paso, 174 + paso)

            codigo, out, err, salida = self._medir(
                carpeta, dibujar,
                [un_grafico(desde=0.0, hasta=4.0, golpes=((1, 0.5),), panel=PANEL_ENTERO)])
            self.assertEqual(codigo, 0, f"{out} {err}")
            m = metricas(salida)
            self.assertLessEqual(m["graficos"][0]["vacio_max_s"], 1.0, m["graficos"][0])
            self.assertEqual(m["hallazgos"], [])

    def test_32_zona_pantalla_sin_panel(self):
        """32. Sin panel y con zona `pantalla`: se mide en la zona segura de arriba; una
        pieza chica arriba y el resto vacío 1,8 s dan hallazgo."""
        self.assertIsNotNone(movimiento, "falta la herramienta movimiento.py")
        with tempfile.TemporaryDirectory() as tmp:
            carpeta = Path(tmp)

            def dibujar(k, c):
                if k >= 15:
                    bloque(c, 45, 35, 85, 55)          # una pieza chica arriba
                if k >= 84:                            # a los 2,8 s se llena la zona
                    bloque(c, 40, 30, 280, 150)

            g = un_grafico(desde=0.0, hasta=4.0, golpes=((1, 0.5),))
            g["zona"] = "pantalla"
            codigo, out, err, salida = self._medir(carpeta, dibujar, [g], ZONA_ARRIBA)
            self.assertEqual(codigo, 0, f"{out} {err}")
            m = metricas(salida)
            self.assertGreaterEqual(m["graficos"][0]["vacio_max_s"], 1.5, m["graficos"][0])
            self.assertTrue(any(h["tipo"] == "vacio" for h in m["hallazgos"]), m["hallazgos"])

    def test_33_banda_sin_panel_no_se_mide(self):
        """33. Una banda sin panel (va sobre la persona): `vacio_max_s` y `vacio_desde_s`
        en null y sin hallazgo."""
        self.assertIsNotNone(movimiento, "falta la herramienta movimiento.py")
        with tempfile.TemporaryDirectory() as tmp:
            carpeta = Path(tmp)

            def dibujar(k, c):
                if k >= 15:
                    bloque(c, 10, 10, 70, 50)

            codigo, out, err, salida = self._medir(
                carpeta, dibujar,
                [un_grafico(desde=0.0, hasta=4.0, golpes=((1, 0.5),))])
            m = metricas(salida)
            self.assertIsNone(m["graficos"][0]["vacio_max_s"], m["graficos"][0])
            self.assertIsNone(m["graficos"][0]["vacio_desde_s"], m["graficos"][0])
            self.assertNotIn("vacio", [h["tipo"] for h in m["hallazgos"]], m["hallazgos"])

    def test_34_fondo_de_color(self):
        """34. Fondo de un color que no es blanco ni negro y una pieza grande que no llega
        a ser mayoría: el fondo no cuenta como contenido (el lugar sigue midiéndose vacío)."""
        self.assertIsNotNone(movimiento, "falta la herramienta movimiento.py")
        with tempfile.TemporaryDirectory() as tmp:
            carpeta = Path(tmp)

            def dibujar(k, c):
                if k >= 15:
                    bloque(c, 0, 60, ANCHO, 120)       # una franja: 3 de las 9 celdas

            codigo, out, err, salida = self._medir(
                carpeta, dibujar,
                [un_grafico(desde=0.0, hasta=4.0, golpes=((1, 0.5),), panel=PANEL_ENTERO)],
                fondo=64)
            self.assertEqual(codigo, 0, f"{out} {err}")
            m = metricas(salida)
            self.assertGreater(m["graficos"][0]["vacio_max_s"], 2.0, m["graficos"][0])
            vacios = [h for h in m["hallazgos"] if h["tipo"] == "vacio"]
            self.assertTrue(vacios, m["hallazgos"])
            self.assertFalse(vacios[0]["grave"])


class TestGuion(unittest.TestCase):
    """35-36. El guion de `paquetes.json` entra en metricas.json y un paquete roto no rompe."""

    def _clip(self, carpeta):
        def dibujar(k, c):
            if k >= 15:
                bloque(c, 10, 10, 70, 50)
        return clip_panel(carpeta / "guion.mp4", dibujar)

    def test_35_guion_en_metricas(self):
        """35. `idea`, `texto_hablado` y `zona` en el gráfico, `palabra` y `texto` en el
        golpe; si el paquete no los trae, `""` y null."""
        self.assertIsNotNone(movimiento, "falta la herramienta movimiento.py")
        with tempfile.TemporaryDirectory() as tmp:
            carpeta = Path(tmp)
            video = self._clip(carpeta)
            con = un_grafico(desde=0.0, hasta=4.0, golpes=((1, 0.5),))
            con["idea"] = "una idea"
            con["texto_hablado"] = "lo que se dice"
            con["golpes"][0]["palabra"] = "arranca"
            con["golpes"][0]["texto"] = "ARRANCA"
            codigo, out, err = correr(video, carpeta / "s1", "--paquetes",
                                      paquetes_con_zona(carpeta, [con]))
            self.assertNotEqual(codigo, 2, err)
            g = metricas(carpeta / "s1")["graficos"][0]
            self.assertEqual((g["idea"], g["texto_hablado"], g["zona"]),
                             ("una idea", "lo que se dice", "banda"))
            self.assertEqual((g["golpes"][0]["palabra"], g["golpes"][0]["texto"]),
                             ("arranca", "ARRANCA"))

            sin = un_grafico(desde=0.0, hasta=4.0, golpes=((1, 0.5),))
            sin.pop("zona")
            codigo, out, err = correr(video, carpeta / "s2", "--paquetes",
                                      paquetes_con_zona(carpeta, [sin], nombre="sin.json"))
            self.assertNotEqual(codigo, 2, err)
            g = metricas(carpeta / "s2")["graficos"][0]
            self.assertEqual((g["idea"], g["texto_hablado"], g["zona"]), ("", "", ""))
            self.assertIsNone(g["golpes"][0]["palabra"], g["golpes"][0])
            self.assertIsNone(g["golpes"][0]["texto"], g["golpes"][0])

    def test_36_panel_fuera_del_cuadro(self):
        """36. `paquetes.json` sin `zona_segura` y con un panel que se sale del cuadro:
        no rompe y el lugar se mide recortado al cuadro."""
        self.assertIsNotNone(movimiento, "falta la herramienta movimiento.py")
        with tempfile.TemporaryDirectory() as tmp:
            carpeta = Path(tmp)
            video = self._clip(carpeta)
            g = un_grafico(desde=0.0, hasta=4.0, golpes=((1, 0.5),),
                           panel={"x0": -40, "y0": -30, "x1": 400, "y1": 260})
            g["zona"] = "pantalla"
            codigo, out, err = correr(video, carpeta / "salida", "--paquetes",
                                      paquetes_con_zona(carpeta, [g]))
            self.assertNotEqual(codigo, 2, f"{out} {err}")
            self.assertTrue((carpeta / "salida" / "metricas.json").is_file(), err)
            medido = metricas(carpeta / "salida")["graficos"][0]
            self.assertIsNotNone(medido["vacio_max_s"], medido)


# --- S-088: `reglas` (la versión de las reglas de la crítica) y la `forma` del gráfico
# entran en metricas.json, con y sin --paquetes ---

class TestReglasYForma(unittest.TestCase):

    def _clip(self, carpeta):
        """Una caja que entra deslizándose desde el segundo 1,0 durante 0,5 s."""
        return clip_de_una_caja(carpeta, carpeta / "mov.mp4",
                                {k: -40 + int(round(480 * (k / 30 - 1)))
                                 for k in range(30, 45)})

    def test_50_reglas_en_metricas(self):
        """50. `reglas` es 2 en metricas.json, sin y con --paquetes."""
        with tempfile.TemporaryDirectory() as tmp:
            carpeta = Path(tmp)
            video = self._clip(carpeta)
            codigo, out, err = correr(video, carpeta / "sin")
            self.assertEqual(codigo, 0, err)
            sin = metricas(carpeta / "sin")
            self.assertEqual(sin.get("reglas"), 2, sorted(sin))
            paquetes = escribir_paquetes(carpeta, [un_grafico()])
            codigo, out, err = correr(video, carpeta / "con", "--paquetes", paquetes)
            self.assertNotEqual(codigo, 2, err)
            con = metricas(carpeta / "con")
            self.assertEqual(con.get("reglas"), 2, sorted(con))

    def test_51_forma_en_los_graficos(self):
        """51. Con --paquetes, `forma` en cada gráfico tal como viene; `""` si falta."""
        self.assertIsNotNone(movimiento, "falta la herramienta movimiento.py")
        with tempfile.TemporaryDirectory() as tmp:
            carpeta = Path(tmp)
            video = self._clip(carpeta)
            con = un_grafico(gid="g01")
            con["forma"] = "frase"
            paquetes = escribir_paquetes(carpeta, [con, un_grafico(gid="g02")])
            salida = carpeta / "salida"
            codigo, out, err = correr(video, salida, "--paquetes", paquetes)
            self.assertNotEqual(codigo, 2, err)
            forma = {g["id"]: g.get("forma") for g in metricas(salida)["graficos"]}
            self.assertEqual(forma, {"g01": "frase", "g02": ""})


# --- S-094: el lugar de cada gráfico (la caja donde tiene que estar) en metricas.json ---

PANEL_G = {"x0": 40, "y0": 60, "x1": 280, "y1": 150}     # px del video (320x180: se mide 1 a 1)
ZONA_G = {"x0": 30, "y0": 20, "x1": 290, "y1": 160}
CUADRO_G = {"x0": 0, "y0": 0, "x1": ANCHO, "y1": ALTO}


class TestLugar(unittest.TestCase):
    """El lugar de un gráfico: su panel; si no tiene y su zona es `pantalla`, la zona
    segura (o el cuadro entero); si no, nada (va sobre la persona). Arriba, la zona
    segura tal como viene en `paquetes.json`. No depende de los golpes ni del vacío."""

    def _video(self, carpeta):
        video = carpeta / "capa.mp4"
        clip_lavfi(video, f"color=c=black:s={ANCHO}x{ALTO}:rate=30", 2)
        return video

    def _medir(self, carpeta, video, graficos, zona_segura=None, nombre="paquetes.json",
               salida="salida"):
        paquetes = paquetes_con_zona(carpeta, graficos, zona_segura, nombre=nombre)
        destino = carpeta / salida
        codigo, out, err = correr(video, destino, "--paquetes", paquetes)
        self.assertNotEqual(codigo, 2, f"{out} {err}")
        return metricas(destino)

    def test_52_humo_los_tres_lugares(self):
        """Un gráfico con panel, uno de zona `pantalla` sin panel y una banda sin panel:
        el panel, la zona segura y null; y arriba la zona segura del paquete, tal cual."""
        with tempfile.TemporaryDirectory() as tmp:
            carpeta = Path(tmp)
            video = self._video(carpeta)
            panel = un_grafico(gid="g01", desde=0.2, hasta=1.6, golpes=((1, 0.3),),
                               panel=PANEL_G)
            pantalla = un_grafico(gid="g02", desde=0.2, hasta=1.6, golpes=((1, 0.3),))
            pantalla["zona"] = "pantalla"
            banda = un_grafico(gid="g03", desde=0.2, hasta=1.6, golpes=((1, 0.3),))
            m = self._medir(carpeta, video, [panel, pantalla, banda], ZONA_G)
            self.assertEqual(m["zona_segura"], ZONA_G)
            self.assertEqual({g["id"]: g["lugar"] for g in m["graficos"]},
                             {"g01": PANEL_G, "g02": ZONA_G, "g03": None})
            # Las claves nuevas van al final de su nivel, sin correr las de antes.
            claves = list(m)
            self.assertEqual(claves[claves.index("hoja") + 1], "zona_segura")
            self.assertEqual(claves[claves.index("zona_segura") + 1], "graficos")
            for g in m["graficos"]:
                # S-095: después de `lugar` van los bloques medidos
                self.assertEqual(list(g)[-1], "bloques")

    def test_53_sin_zona_segura_el_cuadro_entero(self):
        """Sin `zona_segura` en el paquete: arriba null y el de `pantalla` tiene de lugar
        el cuadro entero."""
        with tempfile.TemporaryDirectory() as tmp:
            carpeta = Path(tmp)
            video = self._video(carpeta)
            pantalla = un_grafico(gid="g01", desde=0.2, hasta=1.6, golpes=((1, 0.3),))
            pantalla["zona"] = "pantalla"
            m = self._medir(carpeta, video, [pantalla])
            self.assertIsNone(m["zona_segura"])
            self.assertEqual(m["graficos"][0]["lugar"], CUADRO_G)

    def test_54_panel_recortado_y_zona_que_no_es_caja(self):
        """Un panel que se sale del cuadro se recorta; una `zona_segura` que no es una caja
        (sin `y1`, o con un texto) vale como si no estuviera."""
        with tempfile.TemporaryDirectory() as tmp:
            carpeta = Path(tmp)
            video = self._video(carpeta)
            grande = un_grafico(gid="g01", desde=0.2, hasta=1.6, golpes=((1, 0.3),),
                                panel={"x0": -40, "y0": -30, "x1": 400, "y1": 260})
            m = self._medir(carpeta, video, [grande])
            self.assertEqual(m["graficos"][0]["lugar"], CUADRO_G)
            pantalla = un_grafico(gid="g01", desde=0.2, hasta=1.6, golpes=((1, 0.3),))
            pantalla["zona"] = "pantalla"
            for i, zona in enumerate(({"x0": 30, "y0": 20, "x1": 290},
                                      {"x0": "30", "y0": 20, "x1": 290, "y1": 160})):
                with self.subTest(zona=zona):
                    m = self._medir(carpeta, video, [pantalla], zona,
                                    nombre=f"zona{i}.json", salida=f"s{i}")
                    self.assertIsNone(m["zona_segura"])
                    self.assertEqual(m["graficos"][0]["lugar"], CUADRO_G)

    def test_55_sin_golpes_tambien_trae_lugar(self):
        """Un gráfico sin golpes no se mide por vacío, pero igual trae su lugar."""
        with tempfile.TemporaryDirectory() as tmp:
            carpeta = Path(tmp)
            video = self._video(carpeta)
            sin_golpes = un_grafico(gid="g01", desde=0.2, hasta=1.6, golpes=(),
                                    panel=PANEL_G)
            m = self._medir(carpeta, video, [sin_golpes])
            g = m["graficos"][0]
            self.assertEqual(g["golpes"], [])
            self.assertEqual(g["lugar"], PANEL_G)

    def test_56_lo_de_antes_no_cambia(self):
        """El mismo material del test del tramo quieto: `hallazgos` y las claves de antes
        del gráfico, con sus valores (la única nueva es `lugar`)."""
        with tempfile.TemporaryDirectory() as tmp:
            carpeta, f0 = Path(tmp), 30                       # T = 1,0 s

            def dibujar(k, c):
                if f0 <= k < 150:
                    pintar(c, -40 + min(max(k - f0, 0), 9) * 18)

            video = clip_alfa(carpeta / "quieto.webm", dibujar, segundos=5.5)
            paquetes = escribir_paquetes(carpeta, [
                un_grafico(desde=0.5, hasta=5.0, golpes=((1, 0.5),))])
            salida = carpeta / "salida"
            codigo, out, err = correr(video, salida, "--paquetes", paquetes)
            self.assertEqual(codigo, 0, err)
            m = metricas(salida)
            g = m["graficos"][0]
            self.assertEqual(set(g), CLAVES_GRAFICO)
            self.assertIsNone(m["zona_segura"])
            self.assertIsNone(g["lugar"])
            self.assertGreater(g["quieto_max_s"], 2.0)
            desde = g["quieto_desde_s"]
            self.assertLessEqual(abs(desde - 1.367), 2.0 / 30, f"quieto_desde_s = {desde}")
            self.assertEqual(sorted(h["tipo"] for h in m["hallazgos"]), ["quieto"])
            self.assertFalse(m["hallazgos"][0]["grave"])


# --- S-095: `--franjas` lleva a metricas.json los bloques medidos de cada gráfico ---

def un_bloque(nombre="#g01-tarjeta", x0=80, y0=400, x1=1000, y1=1200,
              alto_vacio=0, ancho_vacio=0, franja=0.1):
    """Un bloque juzgado por `franjas.py`, con su caja y sus franjas vacías."""
    return {"nombre": nombre, "caja": {"x0": x0, "y0": y0, "x1": x1, "y1": y1},
            "vacio_alto_px": alto_vacio, "vacio_ancho_px": ancho_vacio,
            "franja": franja, "ok": True}


def escribir_franjas(carpeta, graficos, nombre="franjas.json"):
    """La salida de `franjas.py --salida`: los bloques medidos de cada gráfico."""
    ruta = Path(carpeta) / nombre
    ruta.write_text(json.dumps({"ok": True, "maximo": 0.15, "graficos": graficos},
                               ensure_ascii=False), encoding="utf-8")
    return ruta


def graf(id, t=0.5, error=None, bloques=()):
    """Una entrada de `franjas.json` para el gráfico `id`."""
    return {"id": id, "t": t, "ok": error is None, "error": error, "bloques": list(bloques)}


def clip_quieto(carpeta, nombre="v.mp4"):
    """Un clip quieto: los bloques salen de `franjas.json`, no de los píxeles."""
    ruta = Path(carpeta) / nombre
    clip_lavfi(ruta, f"color=c=black:s={ANCHO}x{ALTO}:rate=30", 2)
    return ruta


class TestBloques(unittest.TestCase):
    """40-47. Con `--franjas`, cada gráfico trae sus bloques medidos (`franjas.py`); sin
    él, o si el gráfico no está o trae `error`, `bloques` es null."""

    def _medir(self, carpeta, video, paquetes=None, franjas=None, salida="salida"):
        args = [video, Path(carpeta) / salida]
        if paquetes is not None:
            args += ["--paquetes", paquetes]
        if franjas is not None:
            args += ["--franjas", franjas]
        codigo, out, err = correr(*args)
        return codigo, out, err, Path(carpeta) / salida

    def test_40_humo_los_bloques_de_cada_grafico(self):
        """40. Dos gráficos: el primero trae sus dos bloques medidos (ancho, alto, el eje
        más vacío con 2 decimales y la franja del archivo), el segundo la lista vacía; y
        `bloques` es la última clave del gráfico."""
        self.assertIsNotNone(movimiento, "falta la herramienta movimiento.py")
        with tempfile.TemporaryDirectory() as tmp:
            carpeta = Path(tmp)
            video = clip_quieto(carpeta)
            paquetes = escribir_paquetes(carpeta, [
                un_grafico(gid="g10", golpes=()), un_grafico(gid="g11", golpes=())])
            franjas = escribir_franjas(carpeta, [
                graf("g10", t=2.281, bloques=[
                    un_bloque("#g10-tarjeta", 80, 400, 1000, 1200, alto_vacio=273,
                              franja=0.1211),
                    un_bloque("#g10-pie", 80, 1200, 1000, 1474, alto_vacio=206,
                              ancho_vacio=78, franja=0.0914)]),
                graf("g11", t=1.0)])
            codigo, out, err, salida = self._medir(carpeta, video, paquetes, franjas)
            self.assertEqual(codigo, 0, f"{out} {err}")
            g10, g11 = metricas(salida)["graficos"]
            self.assertEqual(g10["bloques"], [
                {"nombre": "#g10-tarjeta", "ancho": 920, "alto": 800, "vacio": 0.34,
                 "franja": 0.1211},
                {"nombre": "#g10-pie", "ancho": 920, "alto": 274, "vacio": 0.75,
                 "franja": 0.0914}])
            self.assertEqual(g11["bloques"], [])
            for g in (g10, g11):
                self.assertEqual(list(g)[-1], "bloques", list(g))

    def test_41_manda_el_eje_mas_vacio(self):
        """41. Un bloque de 400×200 con 20 px de alto y 300 de ancho vacíos: el que manda
        es el ancho (0,75), no el alto (0,10)."""
        self.assertIsNotNone(movimiento, "falta la herramienta movimiento.py")
        with tempfile.TemporaryDirectory() as tmp:
            carpeta = Path(tmp)
            video = clip_quieto(carpeta)
            paquetes = escribir_paquetes(carpeta, [un_grafico(golpes=())])
            franjas = escribir_franjas(carpeta, [
                graf("g01", bloques=[un_bloque("#g01-caja", 0, 0, 400, 200, alto_vacio=20,
                                               ancho_vacio=300)])])
            codigo, out, err, salida = self._medir(carpeta, video, paquetes, franjas)
            self.assertEqual(codigo, 0, f"{out} {err}")
            bloque = metricas(salida)["graficos"][0]["bloques"][0]
            self.assertEqual((bloque["ancho"], bloque["alto"]), (400, 200))
            self.assertEqual(bloque["vacio"], 0.75)

    def test_42_sin_franjas_null_y_lo_demas_igual(self):
        """42. Sin `--franjas`: `bloques` es null en todos, y el resto de `metricas.json`
        es igual al de la corrida con `--franjas` (mismas claves y valores)."""
        self.assertIsNotNone(movimiento, "falta la herramienta movimiento.py")
        with tempfile.TemporaryDirectory() as tmp:
            carpeta = Path(tmp)
            video = clip_quieto(carpeta)
            paquetes = escribir_paquetes(carpeta, [
                un_grafico(gid="g01", golpes=()), un_grafico(gid="g02", golpes=())])
            franjas = escribir_franjas(carpeta, [
                graf("g01", bloques=[un_bloque()]), graf("g02")])
            _, _, _, con = self._medir(carpeta, video, paquetes, franjas, salida="con")
            _, _, _, sin = self._medir(carpeta, video, paquetes, salida="sin")
            a, b = metricas(con), metricas(sin)
            self.assertTrue(all(g["bloques"] is None for g in b["graficos"]),
                            [g["bloques"] for g in b["graficos"]])
            self.assertEqual({k: v for k, v in a.items() if k != "graficos"},
                             {k: v for k, v in b.items() if k != "graficos"})
            for ga, gb in zip(a["graficos"], b["graficos"]):
                self.assertEqual({k: v for k, v in ga.items() if k != "bloques"},
                                 {k: v for k, v in gb.items() if k != "bloques"})

    def test_43_grafico_ausente_o_con_error(self):
        """43. Un gráfico que no está en el archivo, y uno que está con `error`: null los
        dos (aunque el archivo traiga el id)."""
        self.assertIsNotNone(movimiento, "falta la herramienta movimiento.py")
        with tempfile.TemporaryDirectory() as tmp:
            carpeta = Path(tmp)
            video = clip_quieto(carpeta)
            paquetes = escribir_paquetes(carpeta, [
                un_grafico(gid="g01", golpes=()), un_grafico(gid="g02", golpes=())])
            franjas = escribir_franjas(carpeta, [
                graf("g01", error="sin timeline", bloques=[un_bloque()])])
            codigo, out, err, salida = self._medir(carpeta, video, paquetes, franjas)
            self.assertEqual(codigo, 0, f"{out} {err}")
            self.assertEqual([g["bloques"] for g in metricas(salida)["graficos"]],
                             [None, None])

    def test_44_franjas_que_no_sirve(self):
        """44. franjas.json que no existe, que no es JSON y que no trae `graficos`: código
        2, el mensaje de siempre y ninguna metricas.json."""
        self.assertIsNotNone(movimiento, "falta la herramienta movimiento.py")
        with tempfile.TemporaryDirectory() as tmp:
            carpeta = Path(tmp)
            video = clip_quieto(carpeta)
            paquetes = escribir_paquetes(carpeta, [un_grafico(golpes=())])
            roto = carpeta / "roto.json"
            roto.write_text("no es json {", encoding="utf-8")
            sin = carpeta / "sin.json"
            sin.write_text('{"ok": true}', encoding="utf-8")
            for franjas in (carpeta / "no existe.json", roto, sin):
                salida = "salida_" + franjas.stem
                codigo, out, err, destino = self._medir(carpeta, video, paquetes, franjas,
                                                        salida=salida)
                self.assertEqual(codigo, 2, f"{franjas.name}: {out} {err}")
                self.assertTrue(error_propio(err), err)
                self.assertIn(f"no se pudo leer {franjas}: le falta `graficos`", err)
                self.assertFalse((destino / "metricas.json").exists(), franjas.name)

    def test_45_bloque_de_alto_o_ancho_cero(self):
        """45. Un bloque con `caja` de alto 0 (y otro de ancho 0) se salta sin caerse; los
        demás bloques de ese gráfico quedan."""
        self.assertIsNotNone(movimiento, "falta la herramienta movimiento.py")
        with tempfile.TemporaryDirectory() as tmp:
            carpeta = Path(tmp)
            video = clip_quieto(carpeta)
            paquetes = escribir_paquetes(carpeta, [un_grafico(golpes=())])
            franjas = escribir_franjas(carpeta, [
                graf("g01", bloques=[
                    un_bloque("#g01-alto0", 0, 100, 400, 100, franja=0.0),
                    un_bloque("#g01-ancho0", 100, 0, 100, 400, franja=0.0),
                    un_bloque("#g01-ok", 0, 0, 400, 200, alto_vacio=20, franja=0.05)])])
            codigo, out, err, salida = self._medir(carpeta, video, paquetes, franjas)
            self.assertEqual(codigo, 0, f"{out} {err}")
            self.assertEqual([b["nombre"] for b in metricas(salida)["graficos"][0]["bloques"]],
                             ["#g01-ok"])

    def test_46_franjas_sin_paquetes(self):
        """46. `--franjas` sin `--paquetes`: el mismo código (2) que `--telefono` sin
        `--paquetes`, con su mensaje."""
        self.assertIsNotNone(movimiento, "falta la herramienta movimiento.py")
        with tempfile.TemporaryDirectory() as tmp:
            carpeta = Path(tmp)
            video = clip_quieto(carpeta)
            franjas = escribir_franjas(carpeta, [])
            codigo_f, out_f, err_f = correr(video, carpeta / "sf", "--franjas", franjas)
            codigo_t, out_t, err_t = correr(video, carpeta / "st", "--telefono", video)
            self.assertEqual(codigo_f, codigo_t)
            self.assertEqual(codigo_f, 2, f"{out_f} {err_f}")
            self.assertTrue(error_propio(err_f), err_f)
            self.assertIn("--franjas necesita --paquetes", err_f)

    def test_47_ruta_con_espacios_tilde_y_ene(self):
        """47. La ruta de franjas.json con espacios, tilde y ñ: se lee y los bloques van."""
        self.assertIsNotNone(movimiento, "falta la herramienta movimiento.py")
        with tempfile.TemporaryDirectory() as tmp:
            carpeta = Path(tmp) / "salida con espacios y ñ" / "más tildé"
            carpeta.mkdir(parents=True)
            video = clip_quieto(carpeta, "clip de movimientó ñ.mp4")
            paquetes = escribir_paquetes(carpeta, [un_grafico(golpes=())])
            franjas = escribir_franjas(carpeta, [graf("g01", bloques=[un_bloque()])],
                                       nombre="franjas más ñ.json")
            codigo, out, err, salida = self._medir(carpeta, video, paquetes, franjas)
            self.assertEqual(codigo, 0, f"{out} {err}")
            bloques = metricas(salida)["graficos"][0]["bloques"]
            self.assertEqual([b["nombre"] for b in bloques], ["#g01-tarjeta"])


if __name__ == "__main__":
    unittest.main()
