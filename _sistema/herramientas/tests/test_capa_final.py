"""Tests de capa_final.py (S-082, S-089, S-091): arma la capa final de gráficos renderizando
cada gráfico por separado a `fps × subcuadros`, promediando sus subcuadros (desenfoque de
movimiento, S-081) y escribiéndolo en su lugar exacto de una capa del largo del video. Si
`fps × subcuadros` pasa lo que el motor da de una vez (240), el gráfico se renderiza más
lento (`lento`) y su línea de tiempo se envuelve con `timeScale` (S-089). El motor recibe el
render en MOV (ProRes 4444) y con un solo proceso, y el archivo intermedio de cada gráfico se
borra apenas quedó escrito en la capa (S-091).

El motor no se corre: la función que arma la capa recibe el render como parámetro y acá se
le pasa un render de mentira que escribe el contenedor que pide la extensión de la salida
(un `.mov` ProRes 4444 con alfa, lo que pide el motor desde S-091) a la frecuencia pedida y
de la duración de la raíz del `index.html` del proyecto chico. Los medios son sintéticos
(numpy + FFmpeg por tubería), nunca videos reales. Carpetas temporales con espacios, tilde
y ñ.
"""

import contextlib
import hashlib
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


def codificar_mov(cuadros, fps, destino):
    """Cuadros RGBA (numpy) por tubería → MOV ProRes 4444 con alfa (lo que pide el motor,
    S-091)."""
    crudo = b"".join(np.ascontiguousarray(c, np.uint8).tobytes() for c in cuadros)
    ffmpeg(["-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{ANCHO}x{ALTO}",
            "-r", str(fps), "-i", "-", "-c:v", "prores_ks", "-profile:v", "4444",
            "-pix_fmt", "yuva444p10le", str(destino)], entrada=crudo)


def codificar_render(cuadros, fps, destino):
    """El render de mentira escribe el contenedor que pide la extensión de la salida: un
    `.mov` ProRes 4444 con alfa (lo que pide el motor, S-091) o un `.webm` VP9 con alfa."""
    if str(destino).lower().endswith(".mov"):
        codificar_mov(cuadros, fps, destino)
    else:
        codificar(cuadros, fps, destino)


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
                      con_timeline=True, ancho=ANCHO, alto=ALTO):
    """Un proyecto como el que escribe `armar_graficos.py`, en miniatura. La composición de
    cada gráfico registra su línea de tiempo (`window.__timelines`) salvo `con_timeline=False`
    (para probar el error de la composición que no la registra)."""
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
        guion = (f'    <script>window.__timelines = window.__timelines || {{}};'
                 f' window.__timelines["{g["id"]}"] = gsap.timeline({{ paused: true }});'
                 f'</script>\n' if con_timeline else "")
        (destino / "compositions" / f'{g["id"]}.html').write_text(
            f'<template id="{g["id"]}-template">\n'
            f'  <div id="root" data-composition-id="{g["id"]}" data-width="{ancho}"'
            f' data-height="{alto}" data-duration="{g["duracion_s"]:.3f}">\n'
            f'{guion}  </div>\n</template>\n', encoding="utf-8")
    return destino


# --------------------------------------------------------------------- render de mentira

def render_falso(velocidad=0.0, x0=5, y0=50, lado_x=20, lado_y=20, registro=None,
                 colores=()):
    """Un render que no usa el motor: escribe un video sintético del contenedor que pide la
    extensión de la salida (`.mov` ProRes 4444 con alfa, lo que pide el motor, S-091) a la
    frecuencia pedida y de la duración de la raíz del `index.html` del proyecto chico, con
    una caja opaca roja que se mueve `velocidad` px por segundo del gráfico (para el
    desenfoque, S-081). Con `colores` dibuja una caja fija de cada color, una al lado de la
    otra (para el color, S-091). Si se le pasa `registro` (una lista), guarda con qué `fps`
    lo llamaron, la ruta de la salida y una copia del texto del proyecto chico que recibió
    (S-089, S-091)."""
    def render(proyecto, fps, salida):
        carpeta = Path(proyecto)
        texto = (carpeta / "index.html").read_text(encoding="utf-8")
        if registro is not None:
            composicion = next(iter(sorted((carpeta / "compositions").glob("*.html"))))
            registro.append({"fps": fps, "salida": str(salida), "index": texto,
                             "motion": (carpeta / "index.motion.json").read_text(
                                 encoding="utf-8"),
                             "composicion": composicion.read_text(encoding="utf-8")})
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
                if colores:
                    for k, color in enumerate(colores):
                        x = x0 + k * 85
                        cuadro[y0:y0 + lado_y, x:x + lado_x] = [*color, 255]
                else:
                    x = int(round(x0 + velocidad * t))
                    cuadro[y0:y0 + lado_y, x:x + lado_x] = [255, 0, 0, 255]
            cuadros.append(cuadro)
        codificar_render(cuadros, fps, salida)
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
        codificar_render(cuadros, fps, salida)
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
                               render_falso(), subcuadros=8, temporal=temporal)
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
                               subcuadros=8, temporal=self.dir / "temporal sin assets")
        self.assertEqual(codigo, 0)
        for indice in (self.dir / "temporal sin assets").rglob("index.html"):
            self.assertFalse((indice.parent / "assets").exists())

    def test_5_humo_transparencia_y_lugares(self):
        """Proyecto de 4 s con dos gráficos: capa de 120 cuadros, transparente fuera de los
        dos tramos y con dibujo dentro; el primero con dibujo es su `cuadro_inicio`."""
        proyecto = escribir_proyecto(self.dir / "proyecto humo", duracion_s=4.0,
                                     graficos=[G1, G2])
        salida = self.dir / "capa5.webm"
        codigo, dicho = self.armar(proyecto, salida, render_falso(), subcuadros=8)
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

        codigo, _ = self.armar(proyecto, salida, render, subcuadros=8)
        self.assertEqual(codigo, 1)
        self.assertEqual(llamadas["n"], 2)
        self.assertEqual(list(carpeta.iterdir()), [])

    def test_8_graficos_que_se_pisan(self):
        """Dos gráficos cuyos cuadros se pisan: código 2 con los dos ids."""
        proyecto = escribir_proyecto(self.dir / "proyecto pisado", duracion_s=4.0,
                                     graficos=[G1, {"id": "g09", "desde_s": 1.2,
                                                    "duracion_s": 1.0}])
        codigo, dicho = self.armar(proyecto, self.dir / "capa8.webm", render_falso(),
                                   subcuadros=8)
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
            codigo, _ = self.armar(proyecto, self.dir / nombre, render_falso(),
                                   subcuadros=8)
            self.assertEqual(codigo, 2, proyecto.name)
            self.assertFalse((self.dir / nombre).exists())

    def test_10_rutas_con_espacios_tilde_y_ñ(self):
        """Carpeta del proyecto y salida con espacios, tilde y ñ."""
        proyecto = escribir_proyecto(self.dir / "proyecto gráficos ñ", duracion_s=4.0,
                                     graficos=[G1, G2])
        salida = self.dir / "capa final ñ.webm"
        codigo, _ = self.armar(proyecto, salida, render_falso(), subcuadros=8)
        self.assertEqual(codigo, 0)
        self.assertTrue(salida.is_file())
        self.assertTrue(Path(str(salida) + ".json").is_file())
        self.assertEqual(decodificar(salida).shape[0], 120)

    def test_11_json_e_idempotencia(self):
        """El JSON trae todas las claves; correr dos veces da lo mismo salvo los tiempos."""
        proyecto = escribir_proyecto(self.dir / "proyecto json", duracion_s=4.0,
                                     graficos=[G1, G2])
        salida = self.dir / "capa11.webm"
        codigo, _ = self.armar(proyecto, salida, render_falso(), subcuadros=8)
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

        codigo, _ = self.armar(proyecto, salida, render_falso(), subcuadros=8)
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
            codigo, _ = self.armar(proyecto, self.dir / "capa12a.webm", render_falso(),
                                   subcuadros=8)
            self.assertEqual(codigo, 0)
            self.assertEqual(list(privada.iterdir()), [])
            propio = self.dir / "temporal propio ñ"
            codigo, _ = self.armar(proyecto, self.dir / "capa12b.webm", render_falso(),
                                   subcuadros=8, temporal=propio)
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
        codigo, _ = self.armar(proyecto, salida, render_fondo_lleno(), subcuadros=8)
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
        codigo, _ = self.armar(proyecto, sin_reemplazo, render_falso(), subcuadros=8)
        self.assertEqual(codigo, 0)
        base = decodificar(sin_reemplazo)

        cuenta, real = [0], m.promediar
        try:
            m.promediar = contar_promediar(real, cuenta)
            quieta = self.dir / "capa14b.webm"
            codigo, _ = self.armar(proyecto, quieta, render_falso(), subcuadros=8)
            self.assertEqual(codigo, 0)
            self.assertEqual(cuenta[0], 0)
            self.assertTrue(np.array_equal(decodificar(quieta), base))

            movida = self.dir / "capa14c.webm"
            codigo, _ = self.armar(proyecto, movida, render_falso(velocidad=480.0),
                                   subcuadros=8)
            self.assertEqual(codigo, 0)
            self.assertGreater(cuenta[0], 0)
        finally:
            m.promediar = real

    # ------------------------------------------------ más subcuadros que el tope (S-089)

    def test_15_subcuadros_16_renderiza_mas_lento(self):
        """Con `--subcuadros 16` el render se pide a 240 (no a 480) y el proyecto chico sale
        al doble: la raíz con `(fase + duracion) × 2`, la capa con `data-start` `fase × 2` y
        su `data-duration` al doble, la composición con todo al doble y el bloque que envuelve
        su línea de tiempo con `timeScale(0.5)`; el `.json` trae `lento` 2."""
        proyecto = escribir_proyecto(self.dir / "proyecto dieciseis", duracion_s=4.0,
                                     graficos=[{"id": "g01", "desde_s": 0.51,
                                                "duracion_s": 1.0}])
        registro = []
        salida = self.dir / "capa15.webm"
        codigo, _ = self.armar(proyecto, salida, render_falso(registro=registro),
                               subcuadros=16)
        self.assertEqual(codigo, 0)
        self.assertEqual([r["fps"] for r in registro], [240])
        chico = registro[0]
        self.assertIn('data-duration="2.020000"', chico["index"])   # (0.01 + 1.0) × 2
        linea = re.search(r'<div id="g01-capa"[^>]*>', chico["index"]).group(0)
        self.assertIn('data-start="0.020000"', linea)               # fase × 2
        self.assertIn('data-duration="2.000000"', linea)
        comp = chico["composicion"]
        self.assertIn('data-duration="2.000000"', comp)             # 1.0 × 2
        self.assertIn("timeScale(0.5)", comp)
        self.assertIn('T["g01"]', comp)
        self.assertLess(comp.rfind("timeScale(0.5)"), comp.rfind("</div>"))
        self.assertEqual(json.loads(chico["motion"])["duration"], 2.02)
        datos = self.leer_json(salida)
        self.assertEqual((datos["lento"], datos["subcuadros"], datos["usados"]), (2, 16, 8))

    def test_16_subcuadros_8_igual_que_hoy(self):
        """Con `--subcuadros 8` (`lento` 1) el proyecto chico queda como hoy: la composición
        es la del proyecto, byte a byte y sin el bloque; el `.json` trae `lento` 1."""
        proyecto = escribir_proyecto(self.dir / "proyecto ocho", duracion_s=4.0,
                                     graficos=[{"id": "g01", "desde_s": 0.51,
                                                "duracion_s": 1.0}])
        registro = []
        salida = self.dir / "capa16.webm"
        codigo, _ = self.armar(proyecto, salida, render_falso(registro=registro),
                               subcuadros=8)
        self.assertEqual(codigo, 0)
        self.assertEqual(registro[0]["fps"], 240)
        chico = registro[0]
        original = (proyecto / "compositions" / "g01.html").read_text(encoding="utf-8")
        self.assertEqual(chico["composicion"], original)
        self.assertNotIn("timeScale", chico["composicion"])
        self.assertIn('data-duration="1.010000"', chico["index"])   # 0.01 + 1.0
        self.assertEqual(json.loads(chico["motion"])["duration"], 1.01)
        self.assertEqual(self.leer_json(salida)["lento"], 1)

    def test_17_subcuadros_32_y_12(self):
        """`--subcuadros 32` → render a 240, `lento` 4, `timeScale(0.25)`; `--subcuadros 12`
        → render a 180, `lento` 2."""
        proyecto = escribir_proyecto(self.dir / "proyecto treinta y dos", duracion_s=4.0,
                                     graficos=[G1])
        registro = []
        codigo, _ = self.armar(proyecto, self.dir / "capa17a.webm",
                               render_falso(registro=registro), subcuadros=32)
        self.assertEqual(codigo, 0)
        self.assertEqual(registro[0]["fps"], 240)
        self.assertIn("timeScale(0.25)", registro[0]["composicion"])
        self.assertEqual(self.leer_json(self.dir / "capa17a.webm")["lento"], 4)

        registro = []
        codigo, _ = self.armar(proyecto, self.dir / "capa17b.webm",
                               render_falso(registro=registro), subcuadros=12)
        self.assertEqual(codigo, 0)
        self.assertEqual(registro[0]["fps"], 180)
        self.assertEqual(self.leer_json(self.dir / "capa17b.webm")["lento"], 2)

    def test_18_subcuadros_que_no_se_puede(self):
        """`--subcuadros 20` con 30 cuadros por segundo: código 2 con el texto, el render no
        se llama ni una vez y no queda ni la capa ni su `.parcial`."""
        proyecto = escribir_proyecto(self.dir / "proyecto veinte", duracion_s=4.0,
                                     graficos=[G1])
        registro = []
        salida = self.dir / "capa18.webm"
        codigo, dicho = self.armar(proyecto, salida, render_falso(registro=registro),
                                   subcuadros=20)
        self.assertEqual(codigo, 2)
        self.assertIn("--subcuadros 20 no se puede con 30 cuadros por segundo", dicho)
        self.assertEqual(registro, [])
        self.assertFalse(salida.exists())
        self.assertFalse(Path(str(salida) + ".parcial").exists())

    def test_19_promedio_con_16(self):
        """Con 16 subcuadros y obturador 180 el cuadro final es el promedio de los 8 primeros
        del grupo (no de los 16, no de 4): `promediar` recibe 8 cuadros, los 8 primeros."""
        proyecto = escribir_proyecto(self.dir / "proyecto promedio dieciseis", duracion_s=1.0,
                                     graficos=[{"id": "g01", "desde_s": 0.0,
                                                "duracion_s": 1.0}])
        registro, capturados = [], []
        m = capa()
        real = m.promediar

        def espiar(cuadros):
            capturados.append([c.copy() for c in cuadros])
            return real(cuadros)

        try:
            m.promediar = espiar
            codigo, _ = self.armar(proyecto, self.dir / "capa19.webm",
                                   render_falso(velocidad=240.0, registro=registro),
                                   subcuadros=16, obturador=180)
        finally:
            m.promediar = real
        self.assertEqual(codigo, 0)
        self.assertEqual(registro[0]["fps"], 240)
        self.assertTrue(capturados)
        primeros = capturados[0]
        self.assertEqual(len(primeros), 8)
        bordes = []
        for cuadro in primeros:
            fila = cuadro[50, :, 3]
            bordes.append(int(np.flatnonzero(fila > 100)[0]))
        self.assertEqual(bordes, list(range(5, 13)))    # la caja avanza 1 px por cuadro
        self.assertFalse(all(np.array_equal(primeros[0], c) for c in primeros[1:]))

    def test_20_composicion_sin_timelines(self):
        """Una composición que no registra `window.__timelines` no se puede renderizar más
        lento: código 2 con el texto con `--subcuadros 16`; con `--subcuadros 8` no da error."""
        proyecto = escribir_proyecto(self.dir / "proyecto sin timelines", duracion_s=4.0,
                                     graficos=[G1], con_timeline=False)
        a, b = self.dir / "capa20a.webm", self.dir / "capa20b.webm"
        codigo, dicho = self.armar(proyecto, a, render_falso(), subcuadros=16)
        self.assertEqual(codigo, 2)
        self.assertIn("no registra su línea de tiempo", dicho)
        self.assertFalse(a.exists())
        self.assertFalse(Path(str(a) + ".parcial").exists())
        codigo, _ = self.armar(proyecto, b, render_falso(), subcuadros=8)
        self.assertEqual(codigo, 0)

    def test_21_proyecto_del_video_intacto(self):
        """El proyecto del video no cambia con `--subcuadros 16`: mismo hash del `index.html`
        y de cada composición antes y después."""
        proyecto = escribir_proyecto(self.dir / "proyecto intacto", duracion_s=4.0,
                                     graficos=[G1, G2])

        def hashes():
            archivos = [proyecto / "index.html"] + sorted(
                (proyecto / "compositions").glob("*.html"))
            return {a.name: hashlib.sha256(a.read_bytes()).hexdigest() for a in archivos}

        antes = hashes()
        codigo, _ = self.armar(proyecto, self.dir / "capa21.webm", render_falso(),
                               subcuadros=16)
        self.assertEqual(codigo, 0)
        self.assertEqual(hashes(), antes)

    def test_22_por_defecto_16(self):
        """Sin la opción, `--subcuadros` vale 16: el render se pide a 240 y el `.json` trae 16."""
        proyecto = escribir_proyecto(self.dir / "proyecto por defecto", duracion_s=4.0,
                                     graficos=[G1])
        registro = []
        m = capa()
        real = m.render_motor
        salida = self.dir / "capa22.webm"
        m.render_motor = render_falso(registro=registro)
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                codigo = m.main([str(proyecto), str(salida)])
        finally:
            m.render_motor = real
        self.assertEqual(codigo, 0)
        self.assertEqual(registro[0]["fps"], 240)
        self.assertEqual(self.leer_json(salida)["subcuadros"], 16)

    def test_23_multiples_data_start_y_duration(self):
        """Una composición con más de un `data-duration` y con un `data-start` adentro: todos
        se multiplican por `lento`."""
        proyecto = escribir_proyecto(self.dir / "proyecto varios datos", duracion_s=4.0,
                                     graficos=[G1])
        (proyecto / "compositions" / "g01.html").write_text(
            '<template id="g01-template">\n'
            '  <div id="root" data-composition-id="g01" data-width="160" data-height="120"'
            ' data-duration="1.000">\n'
            '    <div id="a" data-start="0.100" data-duration="0.200"></div>\n'
            '    <div id="b" data-start="0.600" data-duration="0.300"></div>\n'
            '    <script>window.__timelines = window.__timelines || {};'
            ' window.__timelines["g01"] = gsap.timeline({ paused: true });</script>\n'
            '  </div>\n</template>\n', encoding="utf-8")
        registro = []
        codigo, _ = self.armar(proyecto, self.dir / "capa23.webm",
                               render_falso(registro=registro), subcuadros=16)
        self.assertEqual(codigo, 0)
        comp = registro[0]["composicion"]
        self.assertIn('data-duration="2.000000"', comp)
        self.assertIn('data-start="0.200000"', comp)
        self.assertIn('data-duration="0.400000"', comp)
        self.assertIn('data-start="1.200000"', comp)
        self.assertIn('data-duration="0.600000"', comp)
        self.assertNotIn('data-duration="1.000"', comp)
        self.assertIn("timeScale(0.5)", comp)


    # ------------------------------------------------- MOV por tubería (S-091)

    def test_25_orden_motor(self):
        """`orden_motor` devuelve, en una lista de cadenas (sin intérprete de comandos), el
        render del motor en MOV con un solo proceso, la frecuencia pedida y las rutas."""
        m = capa()
        orden = m.orden_motor("proyecto ñ", 240, "capa final ñ.mov")
        self.assertIsInstance(orden, list)
        self.assertTrue(all(isinstance(p, str) for p in orden), orden)
        self.assertEqual(orden[0], "node")
        self.assertIn(str(m.MOTOR), orden)
        self.assertEqual(orden[2], "render")
        self.assertEqual(orden[orden.index("--format") + 1], "mov")
        self.assertEqual(orden[orden.index("--workers") + 1], "1")
        self.assertEqual(orden[orden.index("--fps") + 1], "240")
        self.assertEqual(orden[orden.index("--output") + 1], "capa final ñ.mov")
        self.assertIn("proyecto ñ", orden)

    def test_26_salida_mov(self):
        """El render se llama con una salida que termina en `.mov` (y no en `.webm`)."""
        proyecto = escribir_proyecto(self.dir / "proyecto mov", duracion_s=4.0,
                                     graficos=[G1])
        registro = []
        codigo, _ = self.armar(proyecto, self.dir / "capa26.webm",
                               render_falso(registro=registro), subcuadros=8)
        self.assertEqual(codigo, 0)
        self.assertEqual(len(registro), 1)
        self.assertTrue(registro[0]["salida"].endswith(".mov"), registro[0]["salida"])
        self.assertFalse(registro[0]["salida"].endswith(".webm"))

    def test_27_transparencia_mov(self):
        """Con un MOV ProRes 4444 de entrada (una pieza opaca sobre fondo transparente), en
        la capa el alfa es 0 fuera de la pieza y 255 adentro."""
        proyecto = escribir_proyecto(self.dir / "proyecto alfa mov", duracion_s=4.0,
                                     graficos=[G1])
        salida = self.dir / "capa27.webm"
        registro = []
        codigo, _ = self.armar(proyecto, salida, render_falso(registro=registro),
                               subcuadros=8)
        self.assertEqual(codigo, 0)
        self.assertTrue(registro[0]["salida"].endswith(".mov"), registro[0]["salida"])
        cuadros = decodificar(salida)
        alfa = cuadros[..., 3]
        for i in (0, 10, 50, 119):                        # fuera del gráfico (15 .. 44)
            self.assertLessEqual(int(alfa[i].max()), 8, f"cuadro {i} no es transparente")
        for i in (16, 30, 44):                            # dentro: la pieza, opaca
            self.assertGreaterEqual(int(alfa[i, 50:70, 5:25].min()), 250,
                                    f"cuadro {i} sin la pieza")
            self.assertLessEqual(int(alfa[i, 0:40, 0:40].max()), 8,
                                 f"cuadro {i} con alfa fuera de la pieza")

    def test_28_color(self):
        """Dos piezas de color (`#FFD731` y `#FB4903`) en el MOV de mentira salen en la capa
        con 4 niveles de diferencia o menos por canal."""
        proyecto = escribir_proyecto(self.dir / "proyecto color mov", duracion_s=4.0,
                                     graficos=[G1])
        salida = self.dir / "capa28.webm"
        registro = []
        codigo, _ = self.armar(proyecto, salida,
                               render_falso(colores=[(255, 215, 49), (251, 73, 3)],
                                            registro=registro), subcuadros=8)
        self.assertEqual(codigo, 0)
        self.assertTrue(registro[0]["salida"].endswith(".mov"), registro[0]["salida"])
        cuadro = decodificar(salida)[20]
        for x, esperado in ((15, (255, 215, 49)), (100, (251, 73, 3))):
            dicho = cuadro[60, x, :3].astype(int)
            self.assertLessEqual(int(np.abs(dicho - np.array(esperado)).max()), 4,
                                 f"x={x}: {dicho} contra {esperado}")
            self.assertGreaterEqual(int(cuadro[60, x, 3]), 250, f"x={x} sin alfa")

    def test_29_lectura_webm_y_mov(self):
        """Leer los cuadros del render: un `.mov` (ProRes 4444) se lee sin forzar decodificador
        y un `.webm` (VP9) se sigue leyendo con su alfa forzando `libvpx-vp9`."""
        m = capa()
        cuadros = []
        for _ in range(6):
            c = np.zeros((ALTO, ANCHO, 4), np.uint8)
            c[50:70, 5:25] = [255, 215, 49, 255]
            cuadros.append(c)
        webm = self.dir / "lectura29.webm"
        mov = self.dir / "lectura29.mov"
        codificar(cuadros, 30, webm)                      # VP9 con alfa
        codificar_mov(cuadros, 30, mov)                   # ProRes 4444 con alfa
        for ruta in (webm, mov):
            grupos = list(m._grupos(ruta, ANCHO, ALTO, 4))
            self.assertEqual([len(g) for g in grupos], [4, 2], ruta.name)
            for grupo in grupos:
                for c in grupo:
                    self.assertEqual(c.shape, (ALTO, ANCHO, 4))
                    self.assertLessEqual(int(c[0:20, 0:20, 3].max()), 8, ruta.name)
                    self.assertGreaterEqual(int(c[50:70, 5:25, 3].min()), 250)
                    self.assertLessEqual(
                        int(np.abs(c[60, 15, :3].astype(int)
                                   - np.array([255, 215, 49])).max()), 4, ruta.name)

    def test_30_borrado_del_intermedio(self):
        """Sin `--temporal`, el archivo de cada gráfico se borra apenas quedó en la capa: el
        segundo render ya no lo encuentra y al terminar no queda ninguno. Con `--temporal`
        quedan todos."""
        proyecto = escribir_proyecto(self.dir / "proyecto borrado", duracion_s=4.0,
                                     graficos=[G1, G2])
        falso = render_falso()
        vistos = []

        def render(proyecto_chico, fps, salida):
            codigo = falso(proyecto_chico, fps, salida)     # escribe su propio `.mov`
            carpeta = Path(salida).parent
            vistos.append({"carpeta": carpeta,
                           "archivos": sorted(p.name for p in carpeta.iterdir())})
            return codigo

        codigo, _ = self.armar(proyecto, self.dir / "capa30a.webm", render, subcuadros=8)
        self.assertEqual(codigo, 0)
        self.assertEqual(len(vistos), 2)
        self.assertEqual(vistos[0]["carpeta"], vistos[1]["carpeta"])
        self.assertIn("g01.mov", vistos[0]["archivos"])
        self.assertNotIn("g01.mov", vistos[1]["archivos"])     # el del primero, ya borrado
        base = vistos[0]["carpeta"]
        self.assertFalse((base / "g01.mov").exists())
        self.assertFalse((base / "g02.mov").exists())

        temporal = self.dir / "temporal borrado ñ"
        vistos.clear()
        codigo, _ = self.armar(proyecto, self.dir / "capa30b.webm", render, subcuadros=8,
                               temporal=temporal)
        self.assertEqual(codigo, 0)
        self.assertEqual(len(vistos), 2)
        self.assertIn("g01.mov", vistos[1]["archivos"])        # con `--temporal`, queda
        self.assertTrue((temporal / "g01.mov").is_file())
        self.assertTrue((temporal / "g02.mov").is_file())


if __name__ == "__main__":
    unittest.main()
