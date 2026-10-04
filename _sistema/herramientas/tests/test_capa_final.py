"""Tests de capa_final.py (S-082): arma la capa final de gráficos renderizando cada gráfico
por separado a `fps × subcuadros`, promediando sus subcuadros (desenfoque de movimiento,
S-081) y escribiéndolo en su lugar exacto de una capa del largo del video.

El motor no se corre: la función que arma la capa recibe el render como parámetro y acá se
le pasa un render de mentira que escribe un `.webm` sintético con transparencia, a la
frecuencia pedida y de la duración de la raíz del `index.html` del proyecto chico. Los
medios son sintéticos (numpy + FFmpeg por tubería), nunca videos reales. Carpetas
temporales con espacios, tilde y ñ.
"""

import contextlib
import io
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np

RAIZ = Path(__file__).resolve().parents[1]
ANCHO, ALTO = 160, 120

# Un `index.html` como el que escribe el proyecto de gráficos de un video: la raíz y una
# línea de capa por gráfico.
INDEX = """<!doctype html>
<html lang="es">
  <head>
    <meta charset="UTF-8">
    <link rel="stylesheet" href="estilo/base.css">
    <script src="estilo/vendor/gsap.min.js"></script>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-width="1080" data-height="1920" data-start="0" data-duration="59.910">
      <div id="g03-capa" class="capa" data-composition-id="g03" data-composition-src="compositions/g03.html" data-start="10.370" data-duration="7.970" data-track-index="1"></div>
      <div id="g05-capa" class="capa" data-composition-id="g05" data-composition-src="compositions/g05.html" data-start="20.000" data-duration="3.000" data-track-index="1"></div>
    </div>
  </body>
</html>
"""


def capa():
    """El módulo bajo prueba, importado del lado del proyecto (mismo criterio que los
    demás tests de herramientas)."""
    sys.path.insert(0, str(RAIZ))
    try:
        import capa_final
    finally:
        sys.path.pop(0)
    return capa_final


# --------------------------------------------------------------------------- medios

def ffmpeg(args, entrada=None):
    r = subprocess.run(["ffmpeg", "-y", "-v", "error"] + args,
                       input=entrada, capture_output=True)
    if r.returncode != 0:
        raise RuntimeError("ffmpeg falló: " + r.stderr.decode("utf-8", "replace"))
    return r


def codificar(cuadros, fps, destino):
    """Cuadros RGBA (numpy) por tubería → VP9 con transparencia."""
    crudo = b"".join(np.ascontiguousarray(c, np.uint8).tobytes() for c in cuadros)
    ffmpeg(["-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{ANCHO}x{ALTO}",
            "-r", str(fps), "-i", "-", "-c:v", "libvpx-vp9",
            "-pix_fmt", "yuva420p", "-auto-alt-ref", "0", "-b:v", "0",
            "-crf", "24", str(destino)], entrada=crudo)


def decodificar(ruta):
    """VP9 con transparencia → cuadros RGBA (numpy). libvpx-vp9 antes de -i."""
    r = subprocess.run(["ffmpeg", "-v", "error", "-c:v", "libvpx-vp9",
                        "-i", str(ruta), "-f", "rawvideo", "-pix_fmt", "rgba", "-"],
                       capture_output=True)
    if r.returncode != 0 or not r.stdout:
        raise RuntimeError("no se pudo decodificar: "
                           + r.stderr.decode("utf-8", "replace"))
    return np.frombuffer(r.stdout, np.uint8).reshape(-1, ALTO, ANCHO, 4)


def rampa(fila):
    """Ancho de la transición de alfa en cada borde: de casi 0 a casi el máximo."""
    tope = int(fila.max())
    dentro = np.flatnonzero(fila >= 10)
    llenos = np.flatnonzero(fila >= tope - 10)
    if len(dentro) == 0 or len(llenos) == 0:
        return 0, 0
    return int(llenos[0] - dentro[0]), int(dentro[-1] - llenos[-1])


# ----------------------------------------------------------------- proyecto de prueba

def escribir_proyecto(destino, duracion_s=4.0, graficos=(), con_assets=False,
                      ancho=ANCHO, alto=ALTO):
    """Un proyecto como el que escribe `armar_graficos.py`, en miniatura."""
    destino = Path(destino)
    (destino / "estilo" / "vendor").mkdir(parents=True, exist_ok=True)
    (destino / "iconos").mkdir(exist_ok=True)
    (destino / "compositions").mkdir(exist_ok=True)
    if con_assets:
        (destino / "assets").mkdir(exist_ok=True)
        (destino / "assets" / "logo.png").write_bytes(b"png")
    (destino / "estilo" / "base.css").write_text(
        ":root { --color-acento-1: #ff0000; }\n", encoding="utf-8")
    (destino / "estilo" / "vendor" / "gsap.min.js").write_text(
        "/* gsap */\n", encoding="utf-8")
    (destino / "iconos" / "iconos.svg").write_text(
        '<svg xmlns="http://www.w3.org/2000/svg"></svg>\n', encoding="utf-8")
    capas = "\n".join(
        f'      <div id="{g["id"]}-capa" class="capa" data-composition-id="{g["id"]}"'
        f' data-composition-src="compositions/{g["id"]}.html"'
        f' data-start="{g["desde_s"]:.3f}" data-duration="{g["duracion_s"]:.3f}"'
        f' data-track-index="1"></div>' for g in graficos)
    (destino / "index.html").write_text(f"""<!doctype html>
<html lang="es">
  <head>
    <meta charset="UTF-8">
    <link rel="stylesheet" href="estilo/base.css">
    <script src="estilo/vendor/gsap.min.js"></script>
    <style>
      html, body {{ margin: 0; width: {ancho}px; height: {alto}px; overflow: hidden; background: transparent; }}
      #root {{ position: relative; width: {ancho}px; height: {alto}px; overflow: hidden; }}
      .capa {{ position: absolute; top: 0; left: 0; width: 100%; height: 100%; pointer-events: none; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-width="{ancho}" data-height="{alto}" data-start="0" data-duration="{duracion_s:.3f}">
{capas}
      <script>window.__timelines = window.__timelines || {{}}; window.__timelines["main"] = gsap.timeline({{ paused: true }});</script>
    </div>
  </body>
</html>
""", encoding="utf-8")
    (destino / "paquetes.json").write_text(json.dumps(
        {"lienzo": {"ancho": ancho, "alto": alto}, "duracion_s": duracion_s,
         "graficos": [dict(g) for g in graficos]}, indent=2), encoding="utf-8")
    (destino / "index.motion.json").write_text(json.dumps(
        {"duration": duracion_s, "assertions": []}), encoding="utf-8")
    for g in graficos:
        (destino / "compositions" / f'{g["id"]}.html').write_text(
            f'<template id="{g["id"]}-template"><div id="root"'
            f' data-composition-id="{g["id"]}" data-width="{ancho}" data-height="{alto}"'
            f' data-duration="{g["duracion_s"]:.3f}"></div></template>\n', encoding="utf-8")
    return destino


# --------------------------------------------------------------------- render de mentira

def render_falso(velocidad=0.0, x0=5, y0=50, lado_x=20, lado_y=20):
    """Un render que no usa el motor: escribe un `.webm` sintético a la frecuencia pedida,
    de la duración de la raíz del `index.html` del proyecto chico, con una caja opaca roja
    que se mueve `velocidad` px por segundo del gráfico (para el desenfoque, S-081)."""
    def render(proyecto, fps, salida):
        texto = (Path(proyecto) / "index.html").read_text(encoding="utf-8")
        duracion = float(re.search(r'id="root"[^>]*data-duration="([^"]+)"',
                                   texto).group(1))
        linea = re.search(r'<div id="[^"]*-capa"[^>]*>', texto).group(0)
        inicio = float(re.search(r'data-start="([^"]+)"', linea).group(1))
        dura_grafico = float(re.search(r'data-duration="([^"]+)"', linea).group(1))
        cuadros = []
        for j in range(int(round(duracion * fps))):
            t = j / fps - inicio          # tiempo dentro del gráfico
            cuadro = np.zeros((ALTO, ANCHO, 4), np.uint8)
            if 0.0 <= t < dura_grafico:
                x = int(round(x0 + velocidad * t))
                cuadro[y0:y0 + lado_y, x:x + lado_x] = [255, 0, 0, 255]
            cuadros.append(cuadro)
        codificar(cuadros, fps, salida)
        return 0
    return render


def render_fondo_lleno():
    """Un render de mentira con un fondo opaco que cubre todo el lienzo mientras dura el
    gráfico (para probar los cortes del principio y del final)."""
    def render(proyecto, fps, salida):
        texto = (Path(proyecto) / "index.html").read_text(encoding="utf-8")
        duracion = float(re.search(r'id="root"[^>]*data-duration="([^"]+)"',
                                   texto).group(1))
        linea = re.search(r'<div id="[^"]*-capa"[^>]*>', texto).group(0)
        inicio = float(re.search(r'data-start="([^"]+)"', linea).group(1))
        dura_grafico = float(re.search(r'data-duration="([^"]+)"', linea).group(1))
        cuadros = []
        for j in range(int(round(duracion * fps))):
            t = j / fps - inicio
            cuadro = np.zeros((ALTO, ANCHO, 4), np.uint8)
            if 0.0 <= t < dura_grafico:
                cuadro[...] = [255, 0, 0, 255]
            cuadros.append(cuadro)
        codificar(cuadros, fps, salida)
        return 0
    return render


def contar_promediar(real, cuenta):
    """Envuelve `promediar` para contar sus llamadas, sin cambiar lo que devuelve."""
    def promediar(cuadros):
        cuenta[0] += 1
        return real(cuadros)
    return promediar


G1 = {"id": "g01", "desde_s": 0.5, "duracion_s": 1.0}
G2 = {"id": "g02", "desde_s": 2.0, "duracion_s": 1.0}


class Base(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.dir = Path(tempfile.mkdtemp(prefix="capa ~ ñ "))

    def armar(self, proyecto, salida, render, **extra):
        with contextlib.redirect_stdout(io.StringIO()) as dicho:
            codigo = capa().armar_capa(proyecto, salida, render=render, **extra)
        return codigo, dicho.getvalue()

    def leer_json(self, salida):
        return json.loads(Path(str(salida) + ".json").read_text(encoding="utf-8"))


class TestCapaFinal(Base):

    # ------------------------------------------------------------------ funciones puras

    def test_1_total_cuadros(self):
        """El techo de duración × fps, con la tolerancia de 1e-6."""
        m = capa()
        self.assertEqual(m.total_cuadros(59.91, 30), 1798)
        self.assertEqual(m.total_cuadros(3, 30), 90)
        self.assertEqual(m.total_cuadros(7.973333, 240), 1914)

    def test_2_inicio_y_fase(self):
        """El cuadro de la capa donde arranca un gráfico y la fase que le queda."""
        m = capa()
        cuadro, fase = m.inicio_y_fase(10.37, 30)
        self.assertEqual(cuadro, 311)
        self.assertAlmostEqual(fase, 0.003333, delta=1e-5)
        cuadro, fase = m.inicio_y_fase(0, 30)
        self.assertEqual((cuadro, fase), (0, 0.0))
        cuadro, fase = m.inicio_y_fase(7.119, 30)
        self.assertEqual(cuadro, 213)
        self.assertAlmostEqual(fase, 0.019, delta=1e-5)

    def test_3_indice_chico(self):
        """Queda una sola línea de capa, con su `data-start` nuevo, la raíz con la duración
        nueva y el `<head>` intacto."""
        m = capa()
        texto = m.indice_chico(INDEX, "g03", 0.003333, 7.97)
        self.assertEqual(texto.count("data-composition-src"), 1)
        self.assertIn('data-composition-id="g03"', texto)
        self.assertNotIn("g05", texto)
        raiz = re.search(r'id="root"[^>]*data-duration="([^"]+)"', texto)
        self.assertEqual(raiz.group(1), "7.973333")
        capa_linea = re.search(r'<div id="g03-capa"[^>]*>', texto).group(0)
        self.assertIn('data-start="0.003333"', capa_linea)
        self.assertIn('data-duration="7.970"', capa_linea)   # la del gráfico no se toca
        self.assertIn('<link rel="stylesheet" href="estilo/base.css">', texto)
        self.assertIn('<script src="estilo/vendor/gsap.min.js"></script>', texto)

    # --------------------------------------------------------------------- el flujo

    def test_4_proyecto_chico(self):
        """Cada proyecto chico lleva su copia de `estilo/`, `iconos/`, `assets/` si existe,
        su composición, el `index.html` de una sola capa y su `index.motion.json`."""
        proyecto = escribir_proyecto(self.dir / "proyecto con assets ñ", duracion_s=4.0,
                                     graficos=[{"id": "g01", "desde_s": 0.51,
                                                "duracion_s": 1.0}, G2],
                                     con_assets=True)
        temporal = self.dir / "temporal de g01 y g02"
        codigo, _ = self.armar(proyecto, self.dir / "capa4.webm",
                               render_falso(), temporal=temporal)
        self.assertEqual(codigo, 0)
        chicos = sorted(temporal.rglob("index.html"))
        self.assertEqual(len(chicos), 2)
        for indice in chicos:
            chico = indice.parent
            self.assertTrue((chico / "estilo" / "base.css").is_file())
            self.assertTrue((chico / "estilo" / "vendor" / "gsap.min.js").is_file())
            self.assertTrue((chico / "iconos" / "iconos.svg").is_file())
            self.assertTrue((chico / "assets" / "logo.png").is_file())
            self.assertEqual(len(list((chico / "compositions").glob("*.html"))), 1)
            motion = json.loads((chico / "index.motion.json").read_text(encoding="utf-8"))
            self.assertEqual(motion["assertions"], [])
            gid = re.search(r'data-composition-id="(g\d+)"',
                            indice.read_text(encoding="utf-8")).group(1)
            graf = next(g for g in ({"id": "g01", "desde_s": 0.51, "duracion_s": 1.0}, G2)
                        if g["id"] == gid)
            _, fase = capa().inicio_y_fase(graf["desde_s"], 30)
            self.assertEqual(motion["duration"], round(fase + graf["duracion_s"], 6))
        # Sin `assets/` en el proyecto, el chico tampoco lo lleva y no falla.
        sin = escribir_proyecto(self.dir / "proyecto sin assets", duracion_s=4.0,
                                graficos=[G1])
        codigo, _ = self.armar(sin, self.dir / "capa4b.webm", render_falso(),
                               temporal=self.dir / "temporal sin assets")
        self.assertEqual(codigo, 0)
        for indice in (self.dir / "temporal sin assets").rglob("index.html"):
            self.assertFalse((indice.parent / "assets").exists())

    def test_5_humo_transparencia_y_lugares(self):
        """Proyecto de 4 s con dos gráficos: capa de 120 cuadros, transparente fuera de los
        dos tramos y con dibujo dentro; el primero con dibujo es su `cuadro_inicio`."""
        proyecto = escribir_proyecto(self.dir / "proyecto humo", duracion_s=4.0,
                                     graficos=[G1, G2])
        salida = self.dir / "capa5.webm"
        codigo, dicho = self.armar(proyecto, salida, render_falso())
        self.assertEqual(codigo, 0)
        self.assertIn("OK 120 cuadros", dicho)
        cuadros = decodificar(salida)
        self.assertEqual(cuadros.shape[0], 120)
        alfa = cuadros[..., 3].max(axis=(1, 2)).astype(int)
        fuera = list(range(0, 15)) + list(range(45, 60)) + list(range(90, 120))
        for i in fuera:
            self.assertLessEqual(alfa[i], 8, f"cuadro {i} no es transparente")
        for i in (15, 44, 60, 89):
            self.assertGreater(alfa[i], 100, f"cuadro {i} sin dibujo")
        primeros = [i for i in range(120) if alfa[i] > 8]
        self.assertLessEqual(abs(primeros[0] - 15), 1)
        segundo = [i for i in primeros if i >= 50]
        self.assertLessEqual(abs(segundo[0] - 60), 1)

    def test_6_desenfoque(self):
        """Con subcuadros, un borde que se mueve deja rampa de alfa; con `--subcuadros 1`,
        no."""
        proyecto = escribir_proyecto(self.dir / "proyecto desenfoque", duracion_s=0.2,
                                     graficos=[{"id": "g01", "desde_s": 0.0,
                                                "duracion_s": 0.2}])
        movil = render_falso(velocidad=480.0)
        salida8 = self.dir / "capa6k8.webm"
        codigo, _ = self.armar(proyecto, salida8, movil, subcuadros=8, obturador=360)
        self.assertEqual(codigo, 0)
        fila8 = decodificar(salida8)[0, 60, :, 3].astype(int)
        izq8, der8 = rampa(fila8)
        self.assertGreaterEqual(int(fila8.max()), 250)
        self.assertGreater(izq8, 6, izq8)
        self.assertGreater(der8, 6, der8)

        salida1 = self.dir / "capa6k1.webm"
        codigo, _ = self.armar(proyecto, salida1, render_falso(velocidad=480.0),
                               subcuadros=1, obturador=360)
        self.assertEqual(codigo, 0)
        fila1 = decodificar(salida1)[0, 60, :, 3].astype(int)
        izq1, der1 = rampa(fila1)
        self.assertLessEqual(izq1, 2, izq1)
        self.assertLessEqual(der1, 2, der1)

    # ------------------------------------------------------------------- qué puede fallar

    def test_7_render_que_falla(self):
        """Un render que devuelve 1: código 1 y no queda ni la salida ni su temporal."""
        proyecto = escribir_proyecto(self.dir / "proyecto falla", duracion_s=4.0,
                                     graficos=[G1, G2])
        carpeta = self.dir / "salida falla"
        carpeta.mkdir()
        salida = carpeta / "capa7.webm"
        llamadas = {"n": 0}

        def render(proyecto_chico, fps, destino):
            llamadas["n"] += 1
            return 0 if llamadas["n"] == 1 else 1

        codigo, _ = self.armar(proyecto, salida, render)
        self.assertEqual(codigo, 1)
        self.assertEqual(llamadas["n"], 2)
        self.assertEqual(list(carpeta.iterdir()), [])

    def test_8_graficos_que_se_pisan(self):
        """Dos gráficos cuyos cuadros se pisan: código 2 con los dos ids."""
        proyecto = escribir_proyecto(self.dir / "proyecto pisado", duracion_s=4.0,
                                     graficos=[G1, {"id": "g09", "desde_s": 1.2,
                                                    "duracion_s": 1.0}])
        codigo, dicho = self.armar(proyecto, self.dir / "capa8.webm", render_falso())
        self.assertEqual(codigo, 2)
        self.assertIn("g01", dicho)
        self.assertIn("g09", dicho)
        self.assertFalse((self.dir / "capa8.webm").exists())

    def test_9_entradas_que_faltan(self):
        """Falta `paquetes.json`, falta `index.html`, o `paquetes.json` sin `graficos`:
        código 2."""
        completo = escribir_proyecto(self.dir / "proyecto entradas", duracion_s=4.0,
                                     graficos=[G1])
        vacio = escribir_proyecto(self.dir / "proyecto vacio", duracion_s=4.0, graficos=[])
        sin_paquetes = self.dir / "proyecto sin paquetes"
        sin_paquetes.mkdir()
        (sin_paquetes / "index.html").write_text(INDEX, encoding="utf-8")
        sin_index = self.dir / "proyecto sin index"
        sin_index.mkdir()
        (sin_index / "paquetes.json").write_text(json.dumps(
            {"duracion_s": 4, "graficos": [G1]}), encoding="utf-8")
        for proyecto, nombre in ((sin_paquetes, "capa9a.webm"),
                                 (sin_index, "capa9b.webm"),
                                 (vacio, "capa9c.webm")):
            codigo, _ = self.armar(proyecto, self.dir / nombre, render_falso())
            self.assertEqual(codigo, 2, proyecto.name)
            self.assertFalse((self.dir / nombre).exists())

    def test_10_rutas_con_espacios_tilde_y_ñ(self):
        """Carpeta del proyecto y salida con espacios, tilde y ñ."""
        proyecto = escribir_proyecto(self.dir / "proyecto gráficos ñ", duracion_s=4.0,
                                     graficos=[G1, G2])
        salida = self.dir / "capa final ñ.webm"
        codigo, _ = self.armar(proyecto, salida, render_falso())
        self.assertEqual(codigo, 0)
        self.assertTrue(salida.is_file())
        self.assertTrue(Path(str(salida) + ".json").is_file())
        self.assertEqual(decodificar(salida).shape[0], 120)

    def test_11_json_e_idempotencia(self):
        """El JSON trae todas las claves; correr dos veces da lo mismo salvo los tiempos."""
        proyecto = escribir_proyecto(self.dir / "proyecto json", duracion_s=4.0,
                                     graficos=[G1, G2])
        salida = self.dir / "capa11.webm"
        codigo, _ = self.armar(proyecto, salida, render_falso())
        self.assertEqual(codigo, 0)
        datos = self.leer_json(salida)
        for clave in ("fps", "subcuadros", "usados", "obturador", "cuadros", "ancho",
                      "alto", "graficos", "total_s"):
            self.assertIn(clave, datos, clave)
        self.assertEqual((datos["fps"], datos["subcuadros"], datos["usados"]), (30, 8, 4))
        self.assertEqual(datos["cuadros"], 120)
        self.assertEqual((datos["ancho"], datos["alto"]), (ANCHO, ALTO))
        self.assertEqual([g["id"] for g in datos["graficos"]], ["g01", "g02"])
        for g in datos["graficos"]:
            for clave in ("id", "cuadro_inicio", "cuadros", "render_s"):
                self.assertIn(clave, g, clave)
        self.assertEqual([g["cuadro_inicio"] for g in datos["graficos"]], [15, 60])

        codigo, _ = self.armar(proyecto, salida, render_falso())
        self.assertEqual(codigo, 0)
        otra = self.leer_json(salida)

        def sin_tiempos(d):
            limpio = {k: v for k, v in d.items() if k not in ("total_s",)}
            limpio["graficos"] = [{k: v for k, v in g.items() if k != "render_s"}
                                  for g in d["graficos"]]
            return limpio

        self.assertEqual(sin_tiempos(datos), sin_tiempos(otra))

    def test_12_temporal(self):
        """Sin `--temporal` no queda ninguna carpeta temporal; con `--temporal`, ahí quedan
        los proyectos chicos."""
        proyecto = escribir_proyecto(self.dir / "proyecto temporal", duracion_s=4.0,
                                     graficos=[G1, G2])
        privada = self.dir / "temp del sistema ñ"
        privada.mkdir()
        viejo = tempfile.tempdir
        tempfile.tempdir = str(privada)
        try:
            codigo, _ = self.armar(proyecto, self.dir / "capa12a.webm", render_falso())
            self.assertEqual(codigo, 0)
            self.assertEqual(list(privada.iterdir()), [])
            propio = self.dir / "temporal propio ñ"
            codigo, _ = self.armar(proyecto, self.dir / "capa12b.webm", render_falso(),
                                   temporal=propio)
            self.assertEqual(codigo, 0)
            self.assertTrue(list(propio.rglob("index.html")))
        finally:
            tempfile.tempdir = viejo

    def test_13_cortes(self):
        """El principio y el final de un gráfico son cortes: el cuadro cuya hora nominal cae
        antes de la fase sale transparente, el siguiente opaco y el último tampoco a medias."""
        proyecto = escribir_proyecto(self.dir / "proyecto cortes", duracion_s=2.0,
                                     graficos=[{"id": "g01", "desde_s": 0.52,
                                                "duracion_s": 1.01}])
        salida = self.dir / "capa13.webm"
        codigo, _ = self.armar(proyecto, salida, render_fondo_lleno())
        self.assertEqual(codigo, 0)
        cuadros = decodificar(salida)
        self.assertEqual(cuadros.shape[0], 60)
        minimo = cuadros[..., 3].min(axis=(1, 2)).astype(int)
        self.assertLessEqual(minimo[15], 8)           # el corte del principio
        self.assertGreaterEqual(minimo[16], 247)      # el primer cuadro entero
        self.assertGreaterEqual(minimo[45], 247)      # el último del gráfico, opaco
        self.assertLessEqual(minimo[46], 8)           # el corte del final

    def test_14_lo_quieto_no_se_promedia(self):
        """Los subcuadros usados iguales byte a byte (lo quieto) no pasan por `promediar`: la
        cuenta es 0 y la capa sale igual; con algo que se mueve, la cuenta sube."""
        proyecto = escribir_proyecto(self.dir / "proyecto quieto", duracion_s=0.5,
                                     graficos=[{"id": "g01", "desde_s": 0.0,
                                                "duracion_s": 0.5}])
        m = capa()
        sin_reemplazo = self.dir / "capa14a.webm"
        codigo, _ = self.armar(proyecto, sin_reemplazo, render_falso())
        self.assertEqual(codigo, 0)
        base = decodificar(sin_reemplazo)

        cuenta, real = [0], m.promediar
        try:
            m.promediar = contar_promediar(real, cuenta)
            quieta = self.dir / "capa14b.webm"
            codigo, _ = self.armar(proyecto, quieta, render_falso())
            self.assertEqual(codigo, 0)
            self.assertEqual(cuenta[0], 0)
            self.assertTrue(np.array_equal(decodificar(quieta), base))

            movida = self.dir / "capa14c.webm"
            codigo, _ = self.armar(proyecto, movida, render_falso(velocidad=480.0))
            self.assertEqual(codigo, 0)
            self.assertGreater(cuenta[0], 0)
        finally:
            m.promediar = real


if __name__ == "__main__":
    unittest.main()
