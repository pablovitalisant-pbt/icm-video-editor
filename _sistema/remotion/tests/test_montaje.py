"""Tests de S-029: la composicion `Montaje` (B09-B10) sobre un plan en JSON.

Todo es `npx remotion still` / `render` sobre la composicion `Montaje` + Pillow.
El video base es sintetico: `corte.mp4` de 6 s (testsrc2 1080x1920 30 fps = barras de
color verticales de 180 px, mas un tono de 300 Hz). Los archivos de marca se copian a
una carpeta temporal que se pasa con `--public-dir`, junto con el corte y un wav de
otro tono (1200 Hz) para probar la pista de audio.

El plan de la demo (props/demo-montaje.json):
    encuadre: 0 s -> 1,0 | 2 s -> 1,2 (corte seco)
    FraseClave 0,5-1,8 s | panel 2,5-4 s (con una Lista) | Lienzo 4-5 s (un Flujo y un
    MaquinaEscribir con `caja`, S-038)
    RotuloEnlace 5-6 s | fundido 6 s | entrada_desenfoque
"""

import json
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

import numpy as np
from PIL import Image, ImageStat

from estilo_fijo import props_fijos

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

RAIZ = Path(__file__).resolve().parents[1]
PROPS_REL = props_fijos("demo-montaje.json", "texto")  # S-044: estilo fijo, no el real
PROPS = RAIZ / PROPS_REL
SALIDA = RAIZ / "out"
MARCA = RAIZ.parents[1] / "estilos" / "servicios-digitales-pbt" / "marca"

# Del style-system.json de servicios-digitales-pbt (A07/A-016).
FONDO_OSCURO = "#111111"
ACENTO_PRINCIPAL = "#F26522"
ACENTO_SECUNDARIO = "#E1BFB3"
TEXTO_SOBRE_OSCURO = "#FFFFFF"

DURACION_S = 6
VIDEO_HZ = 300
WAV_HZ = 1200

# Barras de testsrc2: 6 franjas de 180 px (rojo|verde|amarillo|azul|magenta|cian).
BORDE_VERDE_X = 180  # limite rojo->verde a escala 1,0 (y = 1500, fuera de la banda)
Y_BARRAS = 1500
BANDA_FRASE = (1000, 1240)

CUADRO_FRASE = 30    # 1,0 s
CUADRO_ZOOM = 66     # 2,2 s (escala 1,2)
CUADRO_PANEL = 90    # 3,0 s
CUADRO_LIENZO = 135  # 4,5 s
CUADRO_ROTULO = 165  # 5,5 s
CUADRO_FIN = 179     # 5,967 s
CUADRO_CAJA = 147    # 4,9 s: el titulo del Lienzo ya esta entero y el lienzo asentado (S-038)

_PUB = Path(tempfile.mkdtemp(prefix="montaje-publico-"))
_STILLS = {}


def _medios():
    """Corte sintetico, wav de otro tono y copia de marca/ en la carpeta publica."""
    subprocess.run(
        ["ffmpeg", "-y", "-v", "error",
         "-f", "lavfi", "-i", "testsrc2=size=1080x1920:rate=30:duration=6",
         "-f", "lavfi", "-i", "sine=frequency=%d:duration=6" % VIDEO_HZ,
         "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest",
         str(_PUB / "corte.mp4")],
        check=True,
    )
    subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-f", "lavfi",
         "-i", "sine=frequency=%d:duration=6" % WAV_HZ, "-c:a", "pcm_s16le",
         str(_PUB / "tono.wav")],
        check=True,
    )
    shutil.copytree(MARCA, _PUB, dirs_exist_ok=True)


def setUpModule():
    _medios()


def tearDownModule():
    shutil.rmtree(_PUB, ignore_errors=True)


def rgb(hexadecimal):
    h = hexadecimal.lstrip("#")
    return tuple(int(h[i : i + 2], 16) for i in (0, 2, 4))


def remotion(*args, timeout=900, esperar_fallo=False):
    r = subprocess.run(
        ["cmd", "/c", "npx", "remotion", *args, "--public-dir=" + str(_PUB)],
        cwd=str(RAIZ),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=timeout,
    )
    if not esperar_fallo and r.returncode != 0:
        raise AssertionError(
            "remotion fallo (%s):\n%s\n%s"
            % (r.returncode, (r.stdout or "")[-3000:], (r.stderr or "")[-3000:])
        )
    return r


def still(cuadro):
    """Cuadro de Montaje con la demo, cacheado."""
    if cuadro not in _STILLS:
        SALIDA.mkdir(exist_ok=True)
        destino = SALIDA / ("montaje-%d.png" % cuadro)
        if destino.exists():
            destino.unlink()
        remotion("still", "Montaje", "out/" + destino.name, "--frame=%d" % cuadro, "--props=" + PROPS_REL)
        _STILLS[cuadro] = Image.open(destino).convert("RGB")
    return _STILLS[cuadro]


def props_variante(nombre, cambios):
    """demo-montaje.json con claves pisadas; la deja en out/ y devuelve la ruta relativa."""
    plan = json.loads(PROPS.read_text(encoding="utf-8"))
    plan.update(cambios)
    SALIDA.mkdir(exist_ok=True)
    destino = SALIDA / (nombre + ".json")
    destino.write_text(json.dumps(plan, ensure_ascii=False, indent=1), encoding="utf-8")
    return "out/" + destino.name


def cerca(pixel, color, tol):
    return all(abs(a - b) <= tol for a, b in zip(pixel, color))


def cuenta(im, color, tol, caja=None):
    region = im.crop(caja) if caja else im
    return sum(n for n, c in region.getcolors(maxcolors=1_000_000) if cerca(c, color, tol))


def centro(im, color, tol):
    """Centro (x, y) y cantidad de los pixeles que igualan el color (S-038)."""
    a = np.asarray(im, dtype="int16")
    m = np.abs(a - np.array(color, dtype="int16")).max(axis=2) <= tol
    ys, xs = np.nonzero(m)
    return float(xs.mean()), float(ys.mean()), int(m.sum())


def borde_verde(im):
    """Primer x (desde la izquierda) con pixel verde dominante en y = 1500."""
    px = im.load()
    for x in range(im.width):
        r, g, b = px[x, Y_BARRAS]
        if g > 180 and r < 90 and b < 90:
            return x
    return None


def frecuencia_dominante(archivo):
    """Hz del pico espectral del audio del archivo (ffmpeg -> f32le -> FFT)."""
    crudo = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", str(archivo), "-ac", "1", "-ar", "16000", "-f", "f32le", "-"],
        capture_output=True,
        check=True,
    ).stdout
    muestras = np.frombuffer(crudo, dtype="<f4")
    espectro = np.abs(np.fft.rfft(muestras))
    freqs = np.fft.rfftfreq(len(muestras), 1 / 16000)
    return float(freqs[int(np.argmax(espectro))])


def ffprobe_json(archivo, *args):
    r = subprocess.run(
        ["ffprobe", "-v", "error", "-of", "json", *args, str(archivo)],
        capture_output=True, text=True, encoding="utf-8", errors="replace", check=True,
    )
    return json.loads(r.stdout)


class TestMontaje(unittest.TestCase):
    def test_1_cuadro_30_la_frase_clave_esta_en_la_banda(self):
        im = still(CUADRO_FRASE)
        self.assertEqual(im.size, (1080, 1920))
        # La persona escala 1,0: el borde rojo->verde de las barras cae en 180.
        self.assertAlmostEqual(borde_verde(im), BORDE_VERDE_X, delta=6, msg="la persona no esta a escala 1,0")
        banda = (0, BANDA_FRASE[0], 1080, BANDA_FRASE[1])
        self.assertGreater(
            cuenta(im, rgb(ACENTO_PRINCIPAL), 40, banda), 100,
            "el cuadro 30 no tiene la frase clave (acento_principal) en la banda %s" % (BANDA_FRASE,),
        )

    def test_2_cuadro_66_la_persona_esta_mas_grande_y_la_banda_limpia(self):
        im = still(CUADRO_ZOOM)
        # Escala 1,2: el borde rojo->verde (180 a escala 1,0) se corre a 540 + (180-540)*1,2 = 108.
        self.assertAlmostEqual(
            borde_verde(im), 108, delta=8,
            msg="el cuadro 66 no esta a escala 1,2: borde verde en %s" % borde_verde(im),
        )
        banda = (0, BANDA_FRASE[0], 1080, BANDA_FRASE[1])
        self.assertLess(
            cuenta(im, rgb(ACENTO_PRINCIPAL), 40, banda), 100,
            "la banda sigue teniendo acento con la frase clave ya salida",
        )

    def test_3_cuadro_90_el_panel_esta_arriba_con_la_lista(self):
        im = still(CUADRO_PANEL)
        for x in (30, 540, 1050):
            self.assertTrue(
                cerca(im.getpixel((x, 300)), rgb(FONDO_OSCURO), 6),
                "el panel no tapa el ancho en y 300, x %d: %s" % (x, im.getpixel((x, 300))),
            )
        self.assertGreater(
            cuenta(im, rgb(TEXTO_SOBRE_OSCURO), 30, (65, 270, 1015, 960)), 100,
            "el cuadro 90 no muestra la lista (texto claro) dentro del panel",
        )

    def test_4_cuadro_135_el_lienzo_oscuro_con_las_cajas_del_flujo(self):
        im = still(CUADRO_LIENZO)
        self.assertTrue(
            cerca(im.getpixel((20, 20)), rgb(FONDO_OSCURO), 6),
            "el cuadro 135 no es un Lienzo oscuro: %s" % (im.getpixel((20, 20)),),
        )
        self.assertGreater(
            cuenta(im, rgb(ACENTO_SECUNDARIO), 20, (200, 650, 880, 1200)), 100,
            "el cuadro 135 no muestra las cajas del flujo (acento_secundario)",
        )

    def test_5_cuadro_165_el_rotulo_de_enlace(self):
        im = still(CUADRO_ROTULO)
        self.assertGreater(
            cuenta(im, rgb(ACENTO_PRINCIPAL), 40, (0, 1080, 1080, 1220)), 100,
            "el cuadro 165 no muestra el rotulo (acento_principal) en la banda del CTA",
        )

    def test_6_cuadro_179_esta_casi_negro(self):
        im = still(CUADRO_FIN)
        tono = ImageStat.Stat(im.convert("L")).mean[0]
        self.assertLess(tono, 15, "el cuadro 179 no esta fundido a negro (brillo medio %.1f)" % tono)

    def test_7_render_de_6_s_con_el_audio_del_video(self):
        destino = SALIDA / "montaje.mp4"
        if destino.exists():
            destino.unlink()
        inicio = time.perf_counter()
        remotion("render", "Montaje", "out/" + destino.name, "--props=" + PROPS_REL)
        demora = time.perf_counter() - inicio
        print("\n[montaje] render de 6 s sin wav: %.1f s" % demora)

        datos = ffprobe_json(destino, "-show_entries", "format=duration:stream=codec_type")
        duracion = float(datos["format"]["duration"])
        self.assertAlmostEqual(duracion, DURACION_S, delta=1 / 30, msg="la demo no dura 6 s: %s" % duracion)
        self.assertEqual(
            sum(1 for s in datos["streams"] if s["codec_type"] == "audio"), 1,
            "el render no tiene pista de audio",
        )
        self.assertAlmostEqual(
            frecuencia_dominante(destino), VIDEO_HZ, delta=40,
            msg="sin wav el audio no es el del video (%d Hz)" % VIDEO_HZ,
        )

    def test_8_con_audio_el_mp4_lleva_el_wav_no_el_video(self):
        props = props_variante("montaje-con-audio", {"audio": {"archivo": "tono.wav"}})
        destino = SALIDA / "montaje-audio.mp4"
        if destino.exists():
            destino.unlink()
        inicio = time.perf_counter()
        remotion("render", "Montaje", "out/" + destino.name, "--props=" + props)
        print("\n[montaje] render de 6 s con wav: %.1f s" % (time.perf_counter() - inicio))

        hz = frecuencia_dominante(destino)
        self.assertAlmostEqual(hz, WAV_HZ, delta=40, msg="el mp4 no suena el wav (%d Hz), sono %s" % (WAV_HZ, hz))
        self.assertGreater(abs(hz - VIDEO_HZ), 100, "el mp4 sigue sonando el tono del video")

    def test_9_planes_rotos_rompen_el_render_nombrando_la_capa(self):
        base = json.loads(PROPS.read_text(encoding="utf-8"))

        desconocido = json.loads(json.dumps(base))
        desconocido["capas"][0]["componente"] = "NoExiste"
        r = self._render_roto("roto-componente", desconocido)
        salida = (r.stdout or "") + (r.stderr or "")
        self.assertIn("capa 0", salida, "el error no nombra la capa:\n%s" % salida[-2000:])
        self.assertIn("NoExiste", salida, "el error no nombra el componente:\n%s" % salida[-2000:])

        invertida = json.loads(json.dumps(base))
        invertida["capas"][0]["hasta_s"] = 0.4  # desde_s = 0,5
        r = self._render_roto("roto-ventana", invertida)
        salida = (r.stdout or "") + (r.stderr or "")
        self.assertIn("capa 0", salida, "el error no nombra la capa:\n%s" % salida[-2000:])

        pisados = json.loads(json.dumps(base))
        pisados["paneles"] = pisados["paneles"] + [{"desde_s": 3.5, "hasta_s": 5, "capas": []}]
        r = self._render_roto("roto-paneles", pisados)
        salida = (r.stdout or "") + (r.stderr or "")
        self.assertIn("paneles", salida.lower(), "el error no nombra los paneles:\n%s" % salida[-2000:])

    def test_10_el_orden_de_las_capas_manda_la_ultima_queda_arriba(self):
        capas = [
            {"componente": "Lienzo", "desde_s": 0.5, "hasta_s": 1.8, "props": {"inicio_s": 0.5, "fondo": "claro", "hijos": []}},
            {"componente": "Lienzo", "desde_s": 0.5, "hasta_s": 1.8, "props": {"inicio_s": 0.5, "fondo": "oscuro", "hijos": []}},
        ]
        props = props_variante("montaje-orden", {"capas": capas})
        destino = SALIDA / "montaje-orden.png"
        if destino.exists():
            destino.unlink()
        remotion("still", "Montaje", "out/" + destino.name, "--frame=30", "--props=" + props)
        im = Image.open(destino).convert("RGB")
        self.assertTrue(
            cerca(im.getpixel((540, 960)), rgb(FONDO_OSCURO), 6),
            "el Lienzo oscuro (ultimo) no quedo arriba: %s" % (im.getpixel((540, 960)),),
        )
        self.assertEqual(
            cuenta(im, rgb("#F9F9F9"), 6), 0,
            "se ve el Lienzo claro, que va debajo del oscuro",
        )

    def test_11_con_caja_el_titulo_del_lienzo_va_centrado(self):
        """La `caja` {x 65, y 700, ancho 950, alto 300} centra el MaquinaEscribir del Lienzo:
        su texto acento_principal queda con el centro en (540, 850) (S-038)."""
        im = still(CUADRO_CAJA)
        cx, cy, n = centro(im, rgb(ACENTO_PRINCIPAL), 40)
        self.assertGreater(
            n, 100,
            "el cuadro %d no tiene texto acento_principal (la MaquinaEscribir del Lienzo)" % CUADRO_CAJA,
        )
        self.assertAlmostEqual(cx, 540, delta=20, msg="el titulo con caja no esta centrado en x: %.1f" % cx)
        self.assertAlmostEqual(cy, 850, delta=40, msg="el titulo con caja no esta centrado en y: %.1f" % cy)

    def test_12_sin_caja_el_titulo_queda_arriba_a_la_izquierda(self):
        """El otro caso de la caja (S-038): sin ella el MaquinaEscribir sale arriba a la
        izquierda, pegado al borde del Lienzo."""
        plan = json.loads(PROPS.read_text(encoding="utf-8"))
        for capa in plan["capas"]:
            if capa["componente"] == "Lienzo":
                for hijo in capa["props"]["hijos"]:
                    hijo.pop("caja", None)
        props = props_variante("montaje-sin-caja", {"capas": plan["capas"]})
        destino = SALIDA / "montaje-sin-caja.png"
        if destino.exists():
            destino.unlink()
        remotion("still", "Montaje", "out/" + destino.name, "--frame=%d" % CUADRO_CAJA, "--props=" + props)
        im = Image.open(destino).convert("RGB")
        cx, cy, n = centro(im, rgb(ACENTO_PRINCIPAL), 40)
        self.assertGreater(n, 100, "el cuadro %d sin caja no tiene texto acento_principal" % CUADRO_CAJA)
        self.assertLess(cx, 500, "sin caja el titulo no quedo a la izquierda: x %.1f" % cx)
        self.assertLess(cy, 400, "sin caja el titulo no quedo arriba: y %.1f" % cy)

    def test_13_caja_con_ancho_cero_rompe_el_render_nombrando_la_capa(self):
        plan = json.loads(PROPS.read_text(encoding="utf-8"))
        plan["capas"][0]["caja"] = {"x": 65, "y": 700, "ancho": 0, "alto": 300}
        r = self._render_roto("roto-caja", plan)
        salida = (r.stdout or "") + (r.stderr or "")
        self.assertIn("capa 0", salida, "el error no nombra la capa:\n%s" % salida[-2000:])
        self.assertIn("caja", salida.lower(), "el error no nombra la caja:\n%s" % salida[-2000:])
        self.assertIn("ancho", salida, "el error no dice que 'ancho' es el problema:\n%s" % salida[-2000:])

    def test_14_solo_persona_false_no_cambia_el_cuadro(self):
        """S-046: `solo_persona: false` deja el render igual al de hoy (sin la clave)."""
        props = props_variante("montaje-solo-false", {"solo_persona": False})
        destino = SALIDA / "montaje-solo-false.png"
        if destino.exists():
            destino.unlink()
        remotion("still", "Montaje", "out/" + destino.name, "--frame=%d" % CUADRO_FRASE, "--props=" + props)
        im = Image.open(destino).convert("RGB")
        self.assertTrue(
            np.array_equal(np.asarray(im, dtype="int16"), np.asarray(still(CUADRO_FRASE), dtype="int16")),
            "solo_persona false cambio el cuadro",
        )

    def test_15_solo_persona_true_no_dibuja_las_capas(self):
        """S-046: con `solo_persona: true` no queda nada de `plan.capas` (la FraseClave del
        cuadro 30) y el cuadro es identico al de un plan sin capas."""
        destino = SALIDA / "montaje-solo-true.png"
        if destino.exists():
            destino.unlink()
        remotion("still", "Montaje", "out/" + destino.name, "--frame=%d" % CUADRO_FRASE,
                 "--props=" + props_variante("montaje-solo-true", {"solo_persona": True}))
        im = Image.open(destino).convert("RGB")
        banda = (0, BANDA_FRASE[0], 1080, BANDA_FRASE[1])
        self.assertLess(
            cuenta(im, rgb(ACENTO_PRINCIPAL), 40, banda), 100,
            "solo_persona true sigue dibujando la FraseClave en la banda",
        )
        destino2 = SALIDA / "montaje-sin-capas.png"
        if destino2.exists():
            destino2.unlink()
        remotion("still", "Montaje", "out/" + destino2.name, "--frame=%d" % CUADRO_FRASE,
                 "--props=" + props_variante("montaje-sin-capas", {"solo_persona": True, "capas": []}))
        im2 = Image.open(destino2).convert("RGB")
        self.assertTrue(
            np.array_equal(np.asarray(im, dtype="int16"), np.asarray(im2, dtype="int16")),
            "solo_persona true no es identico al plan sin capas",
        )

    def test_16_solo_persona_true_no_dibuja_el_panel(self):
        """S-046: con `solo_persona: true`, en el cuadro del panel no queda la Lista ni el
        relleno del panel; la persona se ve donde sin `solo_persona` estaba el panel."""
        destino = SALIDA / "montaje-solo-panel.png"
        if destino.exists():
            destino.unlink()
        remotion("still", "Montaje", "out/" + destino.name, "--frame=%d" % CUADRO_PANEL,
                 "--props=" + props_variante("montaje-solo-panel", {"solo_persona": True}))
        im = Image.open(destino).convert("RGB")
        self.assertLess(
            cuenta(im, rgb(TEXTO_SOBRE_OSCURO), 30, (65, 270, 1015, 960)), 100,
            "solo_persona true sigue mostrando la lista del panel",
        )
        # En el medio del panel (y 615) se ve la persona, no el fondo del panel.
        self.assertFalse(
            cerca(im.getpixel((540, 615)), rgb(FONDO_OSCURO), 6),
            "el medio del panel sigue siendo el fondo del panel: %s" % (im.getpixel((540, 615)),),
        )
        cambios = np.abs(np.asarray(im, dtype="int16") - np.asarray(still(CUADRO_PANEL), dtype="int16")).max(axis=2) > 40
        self.assertGreater(int(cambios.sum()), 20000, "el panel se sigue viendo igual que sin solo_persona")

    def _render_roto(self, nombre, plan):
        SALIDA.mkdir(exist_ok=True)
        destino = SALIDA / (nombre + ".json")
        destino.write_text(json.dumps(plan, ensure_ascii=False, indent=1), encoding="utf-8")
        r = remotion(
            "still", "Montaje", "out/" + nombre + ".png", "--frame=90",
            "--props=out/" + nombre + ".json", esperar_fallo=True,
        )
        self.assertNotEqual(r.returncode, 0, "%s no rompio el render" % nombre)
        return r


if __name__ == "__main__":
    unittest.main(verbosity=2)
