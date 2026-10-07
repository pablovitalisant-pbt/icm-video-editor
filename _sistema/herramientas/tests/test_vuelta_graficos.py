"""Tests de vuelta_graficos.py (S-087, S-094): una vuelta de corrección de los gráficos en
un solo comando, en orden y parando en el primer paso que falla.

Los ocho pasos: `lint`, `check` (con su salida a `graficos/check.json`), `revisar_kit`,
`franjas` (el control de bloques, S-093), la capa, `qa_graficos`, el candidato y la
medición de la vuelta (solo con `--medir <N>`).

No se corre el motor ni FFmpeg: la función que corre un paso se reemplaza por un doble
que anota (`nombre`, comando) y devuelve el código y la salida que cada test le dice. Los
archivos son vacíos: lo que se prueba es el orden, los comandos y lo que se imprime.
Carpetas temporales con espacios, tilde y ñ.
"""

import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
PASOS = ["lint", "check", "revisar_kit", "franjas", "capa", "qa_graficos", "candidato",
         "medir"]
CHECK_AT = "1.15,2.49"

# El comando del paso 7, tal cual el paso 8 de B10b, argumento por argumento.
COMANDO_CANDIDATO = [
    "-v", "error", "-y", "-i", "<persona>", "-c:v", "libvpx-vp9", "-i", "<capa>",
    "-filter_complex", "[0:v][1:v]overlay=0:0:format=auto:shortest=1[v]",
    "-map", "[v]", "-map", "0:a?", "-c:v", "libx264", "-crf", "16", "-pix_fmt",
    "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc",
    "bt709", "-c:a", "copy", "-movflags", "+faststart", "<candidato>",
]


def vuelta():
    """El módulo bajo prueba, importado del lado del proyecto (mismo criterio que los
    demás tests de herramientas)."""
    sys.path.insert(0, str(RAIZ))
    try:
        import vuelta_graficos
    finally:
        sys.path.pop(0)
    return vuelta_graficos


SALIDAS = {
    "lint": "◇  0 errors, 0 warnings\n",
    "check": json.dumps({"ok": True, "lint": {"findings": []}}, indent=2) + "\n",
    "revisar_kit": "OK 9 archivos: usan 16 variables y 3 clases del kit, 11 pictogramas\n",
    "franjas": "OK 8 gráficos, 3 franjas\n",
    "capa": "OK 1798 cuadros: capa.webm\n",
    "qa_graficos": "OK 8 gráficos\n",
    "candidato": "",
    "medir": "OK 8 gráficos, 22 golpes\n",
}


class Falso:
    """Reemplaza a `correr`: anota los comandos y devuelve la salida pedida."""

    def __init__(self, respuestas=None):
        self.respuestas = dict(respuestas or {})
        self.llamadas = []

    def __call__(self, nombre, comando):
        self.llamadas.append((nombre, [str(c) for c in comando]))
        dicho = self.respuestas.get(nombre, (0, SALIDAS.get(nombre, "")))
        return dicho if isinstance(dicho, tuple) else (dicho, SALIDAS.get(nombre, ""))

    def comando(self, nombre):
        for n, comando in self.llamadas:
            if n == nombre:
                return comando
        raise AssertionError(f"no se llamó al paso {nombre}: {[n for n, _ in self.llamadas]}")

    def corrio(self, nombre):
        return any(n == nombre for n, _ in self.llamadas)


def escribir_video(destino, con_persona=True, con_paquetes=True, check_at=CHECK_AT,
                   lienzo=True):
    """Una carpeta `videos/<id>` en miniatura: `graficos/paquetes.json` y
    `render/persona.mp4` (vacíos: lo que se prueba son los comandos)."""
    destino = Path(destino)
    (destino / "graficos").mkdir(parents=True, exist_ok=True)
    (destino / "render").mkdir(parents=True, exist_ok=True)
    if con_persona:
        (destino / "render" / "persona.mp4").write_bytes(b"persona")
    if con_paquetes:
        paquete = {"video": "v", "formato": "reel", "duracion_s": 4.0, "graficos": []}
        if lienzo:
            paquete["lienzo"] = {"ancho": 1080, "alto": 1920, "fps": 30}
        if check_at is not None:
            paquete["check_at"] = check_at
        (destino / "graficos" / "paquetes.json").write_text(
            json.dumps(paquete, ensure_ascii=False), encoding="utf-8")
    return destino


class Base(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.dir = Path(tempfile.mkdtemp(prefix="vuelta gráficos ñ "))

    def armar(self, video, falso, medir=None):
        with contextlib.redirect_stdout(io.StringIO()) as dicho:
            codigo = vuelta().correr_vuelta(video, medir=medir, correr=falso)
        return codigo, dicho.getvalue()


class TestVueltaGraficos(Base):

    # ------------------------------------------------------------------------ el flujo

    def test_1_humo_los_ocho_pasos_en_orden(self):
        """Con `--medir 3`: ocho pasos, cada uno con sus rutas, y la vuelta lista.

        `franjas` va entre `revisar_kit` y la capa, con su comando entero: es el paso que
        se ahorra los minutos del render cuando un gráfico no llena su bloque.
        """
        video = escribir_video(self.dir / "video humo")
        falso = Falso()
        codigo, dicho = self.armar(video, falso, medir=3)
        self.assertEqual(codigo, 0)
        self.assertEqual([n for n, _ in falso.llamadas], PASOS)
        lineas = dicho.splitlines()
        for n, nombre in enumerate(PASOS, start=1):
            self.assertRegex(lineas[n - 1], rf"^PASO {n} {nombre}: OK \(\d+\.\d+ s\)$")
        self.assertEqual(lineas[7 + 1], "OK 8 gráficos, 22 golpes")   # los hallazgos
        self.assertEqual(lineas[-1], f"OK vuelta lista: {video}")
        graficos, render = video / "graficos", video / "render"
        self.assertEqual(falso.comando("lint")[-1], str(graficos))
        check = falso.comando("check")
        self.assertEqual(check[check.index("--at") + 1], CHECK_AT)
        self.assertIn("--json", check)
        self.assertIn(str(graficos / "check.json"), falso.comando("revisar_kit"))
        self.assertIn(str(graficos / "kit.json"), falso.comando("revisar_kit"))
        franjas = falso.comando("franjas")
        self.assertEqual(franjas, [str(RAIZ / ".venv/Scripts/python.exe"),
                                   str(RAIZ / "franjas.py"), str(graficos),
                                   "--salida", str(graficos / "franjas.json")])
        capa = falso.comando("capa")
        self.assertIn(str(graficos / "capa.webm"), capa)
        self.assertEqual(capa[capa.index("--fps") + 1], "30")
        self.assertIn(str(graficos / "qa-graficos.json"), falso.comando("qa_graficos"))
        candidato = falso.comando("candidato")
        self.assertIn(str(render / "persona.mp4"), candidato)
        self.assertIn(str(render / "candidato.mp4"), candidato)
        medir = falso.comando("medir")
        self.assertIn(str(graficos / "capa.webm"), medir)
        self.assertIn(str(graficos / "critica" / "r3"), medir)
        self.assertIn(str(graficos / "paquetes.json"), medir)
        self.assertIn(str(render / "candidato.mp4"), medir)

    def test_2_sin_medir_no_mide(self):
        """Sin `--medir`: siete pasos y `movimiento.py` no se llama."""
        video = escribir_video(self.dir / "video sin medir")
        falso = Falso()
        codigo, dicho = self.armar(video, falso)
        self.assertEqual(codigo, 0)
        self.assertEqual([n for n, _ in falso.llamadas], PASOS[:7])
        self.assertFalse(falso.corrio("medir"))
        self.assertEqual(sum(1 for l in dicho.splitlines() if l.startswith("PASO ")), 7)
        self.assertEqual(dicho.splitlines()[-1], f"OK vuelta lista: {video}")

    # ------------------------------------------------------------ cada paso y su falla

    def test_3_lint(self):
        """Un error de `lint` para la vuelta sin correr nada más; los avisos no."""
        video = escribir_video(self.dir / "video lint")
        error = ("✗ [g01.html] color: color escrito a mano #ff0000 (2 veces): "
                 "usar var(--color-acento)\n    Fix: usa var(--color-acento)\n")
        falso = Falso({"lint": (1, error + "⚠ [g02.html] algo de aviso\n")})
        codigo, dicho = self.armar(video, falso, medir=2)
        self.assertEqual(codigo, 1)
        self.assertEqual([n for n, _ in falso.llamadas], ["lint"])
        self.assertIn("PASO 1 lint: FALLA", dicho)
        self.assertIn("✗ [g01.html] color:", dicho)
        self.assertIn("Fix: usa var(--color-acento)", dicho)
        self.assertNotIn("⚠ [g02.html] algo de aviso", dicho)
        self.assertEqual(dicho.splitlines()[-1],
                         "FALLA en lint: se corrige y se vuelve a correr")
        avisos = Falso({"lint": (0, "⚠ [g02.html] algo de aviso\n◇  0 error(s), 1 warning(s)\n")})
        codigo, dicho = self.armar(video, avisos, medir=2)
        self.assertEqual(codigo, 0)
        self.assertEqual([n for n, _ in avisos.llamadas], PASOS)
        self.assertIn("PASO 1 lint: OK", dicho)

    def test_4_check(self):
        """`check` con código 1 sigue si su JSON trae `"ok": true`; si no, falla ahí."""
        video = escribir_video(self.dir / "video check")
        falso = Falso({"check": (1, json.dumps({"ok": True}) + "\n")})
        codigo, dicho = self.armar(video, falso, medir=2)
        self.assertEqual(codigo, 0)
        self.assertIn("PASO 3 revisar_kit: OK", dicho)
        self.assertEqual((video / "graficos" / "check.json").read_text(encoding="utf-8"),
                         json.dumps({"ok": True}) + "\n")
        malo = Falso({"check": (1, json.dumps({"ok": False, "lint": {"findings": [1]}}) + "\n")})
        codigo, dicho = self.armar(video, malo, medir=2)
        self.assertEqual(codigo, 1)
        self.assertIn("PASO 3 revisar_kit: FALLA", dicho)
        self.assertIn('no trae "ok": true', dicho)
        self.assertEqual(malo.llamadas[-1][0], "revisar_kit")
        self.assertFalse(malo.corrio("capa"))

    def test_5_revisar_kit(self):
        """`revisar_kit` que no termina en `OK`: falla ahí, con sus líneas, sin render."""
        video = escribir_video(self.dir / "video kit")
        falso = Falso({"revisar_kit": (1, "g03.html: var(--fuente-titulo) no existe en "
                                          "el kit (¿--fuente-titulos?)\n"
                                          "FALLA 1 problemas en 1 archivos\n")})
        codigo, dicho = self.armar(video, falso, medir=2)
        self.assertEqual(codigo, 1)
        self.assertIn("PASO 3 revisar_kit: FALLA", dicho)
        self.assertIn("g03.html: var(--fuente-titulo) no existe en el kit", dicho)
        self.assertFalse(falso.corrio("capa"))
        self.assertFalse(falso.corrio("candidato"))

    def test_6_render_de_la_capa(self):
        """Si el render falla, `capa` para la vuelta y no se corre `qa_graficos`."""
        video = escribir_video(self.dir / "video capa")
        falso = Falso({"capa": (1, "ERROR: el motor cortó\n")})
        codigo, dicho = self.armar(video, falso, medir=2)
        self.assertEqual(codigo, 1)
        self.assertIn("PASO 5 capa: FALLA", dicho)
        self.assertIn("ERROR: el motor cortó", dicho)
        self.assertFalse(falso.corrio("qa_graficos"))
        self.assertFalse(falso.corrio("candidato"))

    def test_7_qa_graficos(self):
        """`qa_graficos` con un problema: falla ahí, con esa línea, sin armar el candidato."""
        video = escribir_video(self.dir / "video qa")
        problema = "g04: el contenido usa el 64 % del ancho: agrandarlo\n"
        falso = Falso({"qa_graficos": (1, problema)})
        codigo, dicho = self.armar(video, falso, medir=2)
        self.assertEqual(codigo, 1)
        self.assertIn("PASO 6 qa_graficos: FALLA", dicho)
        self.assertIn(problema.strip(), dicho)
        self.assertFalse(falso.corrio("candidato"))

    def test_8_medir(self):
        """Código 1 de `movimiento.py` (hay hallazgos) no es una falla; el 2 sí."""
        video = escribir_video(self.dir / "video medir")
        hallazgo = "tarde g03 golpe 2: se lee 245 ms después de su segundo\n"
        falso = Falso({"medir": (1, hallazgo + "3 hallazgos (2 graves)\n")})
        codigo, dicho = self.armar(video, falso, medir=2)
        self.assertEqual(codigo, 0)
        self.assertIn("PASO 8 medir: OK", dicho)
        self.assertIn(hallazgo.strip(), dicho)
        self.assertIn("OK vuelta lista", dicho.splitlines()[-1])
        roto = Falso({"medir": (2, "movimiento.py: no se pudo leer la capa\n")})
        codigo, dicho = self.armar(video, roto, medir=2)
        self.assertEqual(codigo, 1)
        self.assertIn("PASO 8 medir: FALLA", dicho)
        self.assertEqual(dicho.splitlines()[-1],
                         "FALLA en medir: se corrige y se vuelve a correr")

    def test_9_entrada_que_falta(self):
        """Sin carpeta, sin `paquetes.json`, sin `persona.mp4`, sin `check_at` o sin
        `lienzo`: una línea, código 2 y ningún paso."""
        casos = [
            (self.dir / "no existe", "carpeta"),
            (escribir_video(self.dir / "sin paquetes", con_paquetes=False), "paquetes.json"),
            (escribir_video(self.dir / "sin persona", con_persona=False), "persona.mp4"),
            (escribir_video(self.dir / "sin check_at", check_at=None), "check_at"),
            (escribir_video(self.dir / "sin lienzo", lienzo=False), "lienzo"),
        ]
        for video, falta in casos:
            with self.subTest(falta=falta):
                falso = Falso()
                codigo, dicho = self.armar(video, falso, medir=2)
                self.assertEqual(codigo, 2)
                self.assertEqual(falso.llamadas, [])
                self.assertEqual(len(dicho.splitlines()), 1)
                self.assertIn(falta, dicho.splitlines()[0])

    def test_10_rutas_con_espacios_tilde_y_ñ(self):
        """Carpeta con espacios, tilde y ñ: el comando lleva la ruta entera."""
        video = escribir_video(self.dir / "video con espacios ñ")
        falso = Falso()
        codigo, _ = self.armar(video, falso, medir=2)
        self.assertEqual(codigo, 0)
        graficos = str(video / "graficos")
        self.assertEqual(falso.comando("lint")[-1], graficos)
        self.assertEqual(falso.comando("check")[3], graficos)
        self.assertIn(str(video / "render" / "persona.mp4"), falso.comando("candidato"))
        self.assertIn(str(video / "graficos" / "critica" / "r2"), falso.comando("medir"))

    def test_11_salida_larga_del_paso_que_falla(self):
        """Más de 40 líneas de la herramienta que falla: se imprimen 40."""
        video = escribir_video(self.dir / "video largo")
        falso = Falso({"check": (1, "".join(f"linea {i}\n" for i in range(60)))})
        codigo, dicho = self.armar(video, falso, medir=2)
        self.assertEqual(codigo, 1)
        lineas = dicho.splitlines()
        corte = lineas.index("PASO 2 check: FALLA")
        self.assertEqual(lineas[corte + 1:corte + 41], [f"linea {i}" for i in range(40)])
        self.assertEqual(lineas[corte + 41], "FALLA en check: se corrige y se vuelve a correr")

    def test_12_el_comando_del_candidato(self):
        """El paso 7 es el comando del paso 8 de B10b, argumento por argumento."""
        video = escribir_video(self.dir / "video candidato")
        falso = Falso()
        self.assertEqual(self.armar(video, falso, medir=2)[0], 0)
        esperado = [str(video / "render" / "persona.mp4") if a == "<persona>"
                    else str(video / "graficos" / "capa.webm") if a == "<capa>"
                    else str(video / "render" / "candidato.mp4") if a == "<candidato>"
                    else a for a in COMANDO_CANDIDATO]
        self.assertEqual(falso.comando("candidato")[1:], esperado)

    # --------------------------------------------------- el control de bloques (S-094)

    def test_13_franjas_que_falla(self):
        """`franjas` con dos gráficos sin llenar: falla en el paso 4, con sus líneas, y no
        se corre la capa ni nada de lo que sigue (ahí se ahorran los minutos del render)."""
        video = escribir_video(self.dir / "video franjas")
        falla = ("g10: FALLA la franja de abajo queda vacía 1,4 s\n"
                 "FALLA 1 de 8 gráficos\n")
        falso = Falso({"franjas": (1, falla)})
        codigo, dicho = self.armar(video, falso, medir=2)
        self.assertEqual(codigo, 1)
        self.assertIn("PASO 4 franjas: FALLA", dicho)
        self.assertIn("g10: FALLA la franja de abajo queda vacía 1,4 s", dicho)
        self.assertIn("FALLA 1 de 8 gráficos", dicho)
        self.assertEqual(dicho.splitlines()[-1],
                         "FALLA en franjas: se corrige y se vuelve a correr")
        for nombre in ("capa", "qa_graficos", "candidato", "medir"):
            self.assertFalse(falso.corrio(nombre), nombre)

    def test_14_franjas_sin_ok_o_con_error(self):
        """`franjas` con código 0 pero sin `OK` en la última línea falla igual; con código
        2, la línea del error se imprime."""
        video = escribir_video(self.dir / "video franjas sin ok")
        sin_ok = Falso({"franjas": (0, "g10: revisar la franja\nFALLA 1 de 8 gráficos\n")})
        codigo, dicho = self.armar(video, sin_ok, medir=2)
        self.assertEqual(codigo, 1)
        self.assertIn("PASO 4 franjas: FALLA", dicho)
        self.assertIn("FALLA en franjas: se corrige y se vuelve a correr", dicho)
        self.assertFalse(sin_ok.corrio("capa"))
        roto = Falso({"franjas": (2, "ERROR: no se pudo leer paquetes.json\n")})
        codigo, dicho = self.armar(video, roto, medir=2)
        self.assertEqual(codigo, 1)
        self.assertIn("PASO 4 franjas: FALLA", dicho)
        self.assertIn("ERROR: no se pudo leer paquetes.json", dicho)
        self.assertFalse(roto.corrio("capa"))

    def test_15_franjas_con_espacios_tilde_y_ñ(self):
        """El comando del paso 4 lleva la carpeta entera, con espacios, tilde y ñ."""
        video = escribir_video(self.dir / "video con espacios ñ")
        falso = Falso()
        self.assertEqual(self.armar(video, falso, medir=2)[0], 0)
        graficos = video / "graficos"
        self.assertEqual(falso.comando("franjas"),
                         [str(RAIZ / ".venv/Scripts/python.exe"), str(RAIZ / "franjas.py"),
                          str(graficos), "--salida", str(graficos / "franjas.json")])

    # ------------------------------------------ los bloques medidos (S-095)

    def test_16_medir_termina_en_franjas(self):
        """El comando del paso `medir` termina en `--franjas <graficos>/franjas.json` (el
        archivo que dejó el paso 4), con los argumentos de antes en su orden; la ruta lleva
        espacios, tilde y ñ."""
        video = escribir_video(self.dir / "video medir con espacios ñ")
        falso = Falso()
        self.assertEqual(self.armar(video, falso, medir=4)[0], 0)
        graficos, render = video / "graficos", video / "render"
        self.assertEqual(falso.comando("medir"), [
            str(RAIZ / ".venv/Scripts/python.exe"), str(RAIZ / "movimiento.py"),
            str(graficos / "capa.webm"), str(graficos / "critica" / "r4"),
            "--paquetes", str(graficos / "paquetes.json"),
            "--telefono", str(render / "candidato.mp4"),
            "--franjas", str(graficos / "franjas.json")])


if __name__ == "__main__":
    unittest.main()
