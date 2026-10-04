"""Tests de revisar_kit.py (S-051): un gráfico usa del kit solo lo que existe.

Proyectos HyperFrames chicos en una carpeta temporal (con tildes, ñ y espacios).
Todo se prueba por la CLI: es la forma en que lo usa el agente editor.
"""

import itertools
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]          # _sistema/herramientas
HERRAMIENTA = RAIZ / "revisar_kit.py"

KIT = """/* kit de prueba (un comentario no define nada) */
:root {
  --fuente-titulos: "Bowlby One", sans-serif;
  --color-tinta: #000000;
}
.k-titulo { font-family: var(--fuente-titulos); }
.k-bloque { color: var(--color-tinta); }
.k-etiqueta { color: var(--color-tinta); }
"""

# Kit con colores, para el control `color` (S-052): --color-tinta y --color-borde
# valen lo mismo a propósito (dos variables para el mismo color, en ese orden).
KIT_COLORES = """/* kit de colores */
:root {
  --color-acento-1: #FB4903;
  --color-tinta: #000000;
  --color-borde: #000000;
  --color-fondo: #FFFFFF;
  --radio-tarjeta: 44px;
}
.k-titulo { color: var(--color-tinta); }
"""


# Lo que un gráfico no puede usar porque el render salta de cuadro en cuadro (S-078):
# (fragmento del gráfico, nombre que se informa, sugerencia).
PROHIBIDOS = [
    ("<style>#g04 { transition: all .3s; }</style>", "transition",
     "animar con la línea de tiempo de GSAP"),
    ("<style>#g04 { transition-duration: 1s; }</style>", "transition-duration",
     "animar con la línea de tiempo de GSAP"),
    ("<style>#g04 { animation: aparecer 1s; }</style>", "animation",
     "animar con la línea de tiempo de GSAP"),
    ("<style>@keyframes aparecer { from { opacity: 0 } }</style>", "@keyframes",
     "animar con la línea de tiempo de GSAP"),
    ("<script>setTimeout(f, 1000);</script>", "setTimeout(",
     "poner el cambio en la línea de tiempo, en su segundo"),
    ("<script>setInterval(f, 1000);</script>", "setInterval(",
     "poner el cambio en la línea de tiempo, en su segundo"),
    ("<script>requestAnimationFrame(f);</script>", "requestAnimationFrame(",
     "poner el cambio en la línea de tiempo, en su segundo"),
    ("<script>var x = Math.random();</script>", "Math.random(",
     "un valor fijo escrito en el gráfico"),
    ("<script>var t = Date.now();</script>", "Date.now(",
     "el tiempo de la línea de tiempo"),
    ("<script>var d = new Date(0);</script>", "new Date(",
     "el tiempo de la línea de tiempo"),
    ("<script>gsap.to('#g04', { repeat: -1 });</script>", "repeat: -1",
     "una cantidad fija de repeticiones que termina antes de la salida"),
    ("<style>#g04 { will-change: transform; }</style>", "will-change",
     "transformaciones 2D (x, y, scale, rotation)"),
    ("<style>#g04 { transform: translate3d(0, 0, 0); }</style>", "translate3d(",
     "transformaciones 2D (x, y, scale, rotation)"),
    ("<style>#g04 { transform: translateZ(0); }</style>", "translateZ(",
     "transformaciones 2D (x, y, scale, rotation)"),
]


def proyecto(raiz, comps, kit=KIT, index="<html></html>"):
    p = Path(raiz)
    (p / "estilo").mkdir(parents=True, exist_ok=True)
    (p / "compositions").mkdir(parents=True, exist_ok=True)
    (p / "estilo" / "base.css").write_text(kit, encoding="utf-8")
    (p / "index.html").write_text(index, encoding="utf-8")
    for nombre, texto in comps.items():
        (p / "compositions" / nombre).write_text(texto, encoding="utf-8")
    return p


def correr(p, *extra):
    return subprocess.run(
        [sys.executable, str(HERRAMIENTA), str(p), *extra],
        capture_output=True, text=True, encoding="utf-8",
    )


def escribir_check(base, hallazgos=(), runtime=(), nombre="check.json", antes="", despues=""):
    """`check.json` como lo deja `hyperframes check --json` (con texto alrededor)."""
    datos = {"ok": True, "layout": {"findings": list(hallazgos)},
             "runtime": {"findings": list(runtime)}}
    ruta = Path(base) / nombre
    ruta.write_text(antes + json.dumps(datos, ensure_ascii=False) + despues, encoding="utf-8")
    return ruta


def escribir_paquetes(p, graficos):
    """`paquetes.json` como lo deja `armar_graficos.py` (B10b)."""
    (Path(p) / "paquetes.json").write_text(
        json.dumps({"video": "prueba", "graficos": list(graficos)}, ensure_ascii=False),
        encoding="utf-8")


def poner_iconos(p, ids=("i-code", "i-laptop")):
    (p / "iconos").mkdir(parents=True, exist_ok=True)
    (p / "iconos" / "iconos.svg").write_text(
        '<svg xmlns="http://www.w3.org/2000/svg">'
        + "".join(f'<symbol id="{i}" viewBox="0 0 256 256"><path d="M0 0"/></symbol>'
                  for i in ids)
        + "</svg>", encoding="utf-8")


class RevisarKit(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="revisar kit ñ ")
        self.base = Path(self.tmp.name)
        self.casos = itertools.count()
        self.addCleanup(self.tmp.cleanup)

    def caso(self, comps, kit=KIT, index="<html></html>"):
        """Cada caso en su propia carpeta: los proyectos no se pisan."""
        return proyecto(self.base / f"proyecto {next(self.casos)}", comps, kit, index)

    # 1. variable del kit pasa; la que no existe es problema, con sugerencia.
    def test_variable_del_kit_y_variable_inexistente(self):
        p = self.caso({"a.html": "<style>#a { color: var(--color-tinta); }</style>"})
        r = correr(p)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

        p = self.caso({"b.html": "<style>#b { font: var(--fuente-titulo); }</style>"})
        r = correr(p)
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("b.html: var(--fuente-titulo) no existe en el kit (¿--fuente-titulos?)",
                      r.stdout)

    # 2. las cuatro formas de declarar una variable propia del gráfico: pasan.
    def test_variable_propia_del_grafico(self):
        comp = """<style>
  #g04 { --g04-x: 10px; width: var(--g04-x); }
  .g04-caja { height: var(--g04-y); color: var(--g04-p); border: var(--g04-q); }
</style>
<div id="g04" class="g04-caja" style="--g04-y: 2"></div>
<script>
  gsap.to("#g04", {"--g04-p": 1});
  document.querySelector("#g04").style.setProperty('--g04-q', '3');
</script>
"""
        r = correr(self.caso({"g04.html": comp}))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    # 3. la reserva no salva a una variable que no existe; con una del kit sí pasa.
    def test_reserva(self):
        comp = ("<style>#a { color: var(--color-tinta, #fff); "
                "border: var(--no-existe, 4px); }</style>")
        r = correr(self.caso({"a.html": comp}))
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("a.html: var(--no-existe) no existe en el kit", r.stdout)
        self.assertNotIn("var(--color-tinta)", r.stdout)

    # 4. clases: solo las k-; una sin prefijo y una del kit pasan.
    def test_clases(self):
        comp = '<div class="k-titulo g04-fila k-tarjeta"></div>'
        r = correr(self.caso({"g06.html": comp}))
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("g06.html: la clase k-tarjeta no existe en el kit (¿k-etiqueta?)", r.stdout)
        self.assertNotIn("g04-fila", r.stdout)
        self.assertNotIn("k-titulo", r.stdout)

        # una k- lejana no tiene sugerencia
        r = correr(self.caso({"g07.html": '<div class="k-zzz"></div>'}))
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("g07.html: la clase k-zzz no existe en el kit\n", r.stdout)

    # 5. los comentarios no cuentan ni como definición ni como uso.
    def test_comentarios(self):
        kit = KIT + "/* --solo-comentario: 1px; .k-comentada { color: red; } */\n"
        comp = """<!-- <div class="k-comentada" style="color: var(--solo-comentario)"></div> -->
<style>#a { margin: var(--solo-comentario); }</style>
"""
        r = correr(self.caso({"a.html": comp}, kit=kit))
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("a.html: var(--solo-comentario) no existe en el kit", r.stdout)
        self.assertNotIn("k-comentada", r.stdout)

        # un uso comentado no es uso
        comp2 = "<!-- var(--no-existe) -->\n<div></div>"
        r2 = correr(self.caso({"b.html": comp2}))
        self.assertEqual(r2.returncode, 0, r2.stdout + r2.stderr)

    # 6. el mismo nombre tres veces en un archivo: un solo problema.
    def test_una_vez_por_archivo_y_nombre(self):
        comp = ("<style>#a { color: var(--mal); border: var(--mal); }"
                "#b { background: var(--mal); }</style>")
        r = correr(self.caso({"a.html": comp}))
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertEqual(r.stdout.count("var(--mal)"), 1, r.stdout)
        self.assertIn("FALLA 1 problemas en 1 archivos", r.stdout)

    # el index.html también se revisa, y los archivos van en orden alfabético.
    def test_index_y_orden(self):
        p = self.caso({"b.html": "<style>#b { color: var(--mal-b); }</style>"},
                      index="<style>#i { color: var(--mal-i); }</style>")
        (p / "compositions" / "a.html").write_text(
            "<style>#a { color: var(--mal-a); }</style>", encoding="utf-8")
        r = correr(p)
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        orden = [l for l in r.stdout.splitlines() if "no existe" in l]
        self.assertEqual([l.split(":")[0] for l in orden],
                         ["index.html", "a.html", "b.html"])
        self.assertIn("FALLA 3 problemas en 3 archivos", r.stdout)

    # el resumen OK cuenta archivos y nombres del kit usados.
    def test_resumen_ok(self):
        p = self.caso({"a.html": '<div class="k-titulo" style="color: var(--color-tinta)"></div>',
                       "b.html": "<style>#b { color: var(--color-tinta); }</style>"})
        r = correr(p)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(
            r.stdout.strip(),
            "OK 3 archivos: usan 1 variables y 1 clases del kit, 0 pictogramas")

    # 7. CLI: carpeta con espacios y ñ, códigos 0/1/2, JSON de --salida, BOM.
    def test_cli_codigos_y_json(self):
        p = self.caso({"a.html": "<style>#a { color: var(--color-tinta); }</style>"})
        # UTF-8 con BOM en un archivo del proyecto: el uso se lee igual
        (p / "compositions" / "b.html").write_text(
            '<div class="k-titulo"></div>', encoding="utf-8-sig")

        salida = self.base / "carpeta que no existe" / "kit.json"
        r = correr(p, "--salida", salida)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        datos = json.loads(salida.read_text(encoding="utf-8"))
        self.assertEqual(datos["ok"], True)
        self.assertEqual(datos["archivos"], 3)
        self.assertEqual(datos["problemas"], [])
        self.assertEqual(datos["proyecto"], str(p))
        self.assertIn("ñ", datos["proyecto"])
        self.assertTrue(salida.read_bytes().endswith(b"\n"))

        p2 = self.caso({"g04.html": "<style>#g { font: var(--fuente-titulo); }</style>"})
        salida2 = self.base / "kit2.json"
        r = correr(p2, "--salida", salida2)
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        datos = json.loads(salida2.read_text(encoding="utf-8"))
        self.assertEqual(datos["ok"], False)
        self.assertEqual(datos["problemas"], [{
            "archivo": "g04.html", "tipo": "variable",
            "nombre": "--fuente-titulo", "sugerencia": "--fuente-titulos", "veces": 1,
        }])

        # 2: no es un proyecto
        vacia = self.base / "vacia"
        (vacia / "compositions").mkdir(parents=True)
        r = correr(vacia)
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn("base.css", r.stdout + r.stderr)

        sin_comps = self.base / "sin comps"
        (sin_comps / "estilo").mkdir(parents=True)
        (sin_comps / "estilo" / "base.css").write_text(KIT, encoding="utf-8")
        r = correr(sin_comps)
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn("compositions", r.stdout + r.stderr)

    # --- control `color` (S-052): ningún color escrito a mano ---

    # 1. el mismo color escrito distinto es un solo problema, con las veces contadas.
    def test_color_hex_una_vez_por_color(self):
        comp = ('<svg><path fill="#FB4903" stroke="#fb4903" />'
                '<path fill="#FB4903" /><path stroke="#FB4903" /></svg>')
        r = correr(self.caso({"g08.html": comp}, kit=KIT_COLORES))
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertEqual(r.stdout.count("color escrito a mano"), 1, r.stdout)
        self.assertIn(
            "g08.html: color escrito a mano #FB4903 (4 veces): usar var(--color-acento-1)",
            r.stdout)

    # 2. #000 y #000000 son el mismo color; con dos variables iguales, las dos en orden del kit.
    def test_color_hex_corto_y_dos_variables(self):
        comp = "<style>#a { color: #000; border: 4px solid #000000; }</style>"
        r = correr(self.caso({"g03.html": comp}, kit=KIT_COLORES))
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("g03.html: color escrito a mano #000000 (2 veces): "
                      "usar var(--color-tinta) o var(--color-borde)", r.stdout)

    # 3. un color que no está en el kit: sin sugerencia.
    def test_color_fuera_del_kit(self):
        comp = '<path fill="#123456" /><path fill="#123456" />'
        r = correr(self.caso({"g01.html": comp}, kit=KIT_COLORES))
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("g01.html: color escrito a mano #123456 (2 veces): no es un color del kit",
                      r.stdout)

    # 4. rgb()/rgba()/hsl()/hsla(): un problema cada uno, sin sugerencia.
    def test_color_funciones(self):
        comp = ("<style>#a { background: rgba(0,0,0,0.2); }"
                "#b { color: hsl(10 80% 50%); }</style>")
        r = correr(self.caso({"g03.html": comp}, kit=KIT_COLORES))
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("g03.html: color escrito a mano rgba( (1 vez): no es un color del kit",
                      r.stdout)
        self.assertIn("g03.html: color escrito a mano hsl( (1 vez): no es un color del kit",
                      r.stdout)

    # 5. nombres de color: solo como valor de una propiedad, nunca en un texto.
    def test_color_nombres(self):
        comp = ("<div>Black Friday, red</div>"
                "<style>#a { color: black; }</style>"
                '<svg><rect fill="white" /></svg>'
                '<script>gsap.to("#a", { fill: "red" });</script>')
        r = correr(self.caso({"g05.html": comp}, kit=KIT_COLORES))
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("g05.html: color escrito a mano white (1 vez): usar var(--color-fondo)",
                      r.stdout)
        self.assertIn("g05.html: color escrito a mano black (1 vez): "
                      "usar var(--color-tinta) o var(--color-borde)", r.stdout)
        self.assertIn("g05.html: color escrito a mano red (1 vez): no es un color del kit",
                      r.stdout)
        self.assertEqual(r.stdout.count("color escrito a mano"), 3, r.stdout)

        # la palabra suelta en un texto no es un color
        r = correr(self.caso({"g06.html": "<div>Black Friday, red</div>"}, kit=KIT_COLORES))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    # 6. lo que no es un color no cuenta.
    def test_color_falsos_positivos(self):
        comp = ("<style>#g08-l1, #bad-g1 { top: 0 } #a { fill: url(#abc-grad); }</style>"
                "<div>&#8226; &#x1F4A1;</div>"
                '<svg stroke="currentColor"><rect fill="none" /></svg>'
                "<style>#b { background: transparent; }</style>"
                '<!-- fill="#123456" -->'
                "<script>var x = xrgb(1,2,3);</script>")
        r = correr(self.caso({"g06.html": comp}, kit=KIT_COLORES))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    # 7. la reserva de un var() sí es un color escrito a mano; el var() del kit no.
    def test_color_reserva_de_var(self):
        comp = ("<style>#a { background: var(--color-fondo, #fff); }"
                " #b { fill: var(--color-acento-1); }</style>")
        r = correr(self.caso({"g07.html": comp}, kit=KIT_COLORES))
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertEqual(r.stdout.count("color escrito a mano"), 1, r.stdout)
        self.assertIn("g07.html: color escrito a mano #FFFFFF (1 vez): usar var(--color-fondo)",
                      r.stdout)

    # 8. CLI: los tres tipos juntos, en orden de aparición, y `veces` en el JSON.
    def test_color_cli_tres_tipos(self):
        comp = ('<style>#a { color: var(--no-existe); background: #123456; }</style>'
                '<div class="k-no-existe"></div>')
        p = self.caso({"g02.html": comp}, kit=KIT_COLORES)
        salida = self.base / "colores.json"
        r = correr(p, "--salida", salida)
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        lineas = [l for l in r.stdout.splitlines() if l.startswith("g02.html:")]
        self.assertEqual(len(lineas), 3, r.stdout)
        self.assertIn("FALLA 3 problemas en 1 archivos", r.stdout)

        datos = json.loads(salida.read_text(encoding="utf-8"))
        self.assertEqual([q["tipo"] for q in datos["problemas"]],
                         ["variable", "color", "clase"])
        self.assertEqual([q["veces"] for q in datos["problemas"]], [1, 1, 1])
        self.assertEqual(datos["problemas"][1]["sugerencia"], None)


    # --- disposición desde `hyperframes check` (S-060) ---

    # 1. tres hallazgos `info`: uno con texto, uno sin texto, uno repetido → dos problemas.
    def test_check_hallazgos_info(self):
        p = self.caso({"g04.html": "<div></div>", "g08.html": "<div></div>"})
        ruta = escribir_check(p, hallazgos=[
            {"code": "text_box_overflow", "severity": "info", "time": 17.89,
             "selector": "#g04-g1", "text": "DOS CAMINOS",
             "fixHint": "Text is 782px x 178px inside 725px x 175px.",
             "sourceFile": "compositions/g04.html"},
            {"code": "container_overflow", "severity": "info", "time": 41.1,
             "selector": "div.g08-barra", "fixHint": "Resize/reposition the child.",
             "sourceFile": "compositions/g08.html"},
            {"code": "text_box_overflow", "severity": "info", "time": 18.5,
             "selector": "#g04-g1", "text": "DOS CAMINOS", "fixHint": "otra vez",
             "sourceFile": "compositions/g04.html"},
        ])
        salida = self.base / "check-out.json"
        r = correr(p, "--check", ruta, "--salida", salida)
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn('g04.html: text_box_overflow en "DOS CAMINOS" (17.89 s): '
                      "Text is 782px x 178px inside 725px x 175px.", r.stdout)
        self.assertIn("g08.html: container_overflow en div.g08-barra (41.10 s): "
                      "Resize/reposition the child.", r.stdout)
        self.assertEqual(r.stdout.count("DOS CAMINOS"), 1, r.stdout)
        self.assertIn("FALLA 2 problemas en 2 archivos", r.stdout)

        datos = json.loads(salida.read_text(encoding="utf-8"))
        self.assertEqual(datos["problemas"], [
            {"tipo": "disposicion", "archivo": "g04.html", "nombre": "text_box_overflow",
             "sugerencia": "Text is 782px x 178px inside 725px x 175px.", "veces": 2},
            {"tipo": "disposicion", "archivo": "g08.html", "nombre": "container_overflow",
             "sugerencia": "Resize/reposition the child.", "veces": 1},
        ])

    # 2. sin hallazgos de disposición no hay nada que informar.
    def test_check_sin_hallazgos(self):
        p = self.caso({"g01.html": "<div></div>"})
        r = correr(p, "--check", escribir_check(p))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertNotIn("disposicion", r.stdout)

    # 3. texto antes y después del JSON; archivo que no existe.
    def test_check_texto_alrededor_y_falta(self):
        p = self.caso({"g01.html": "<div></div>"})
        ruta = escribir_check(p, antes="[INFO] [Compiler] Fetched fonts\n",
                              despues="\nFIN 0 74 s\n")
        r = correr(p, "--check", ruta)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

        r = correr(p, "--check", self.base / "no-esta.json")
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn("no-esta.json", r.stdout + r.stderr)

    # 6. `runtime.findings` también son problemas, de tipo `pagina`.
    def test_check_runtime(self):
        p = self.caso({"g01.html": "<div></div>"})
        ruta = escribir_check(p, runtime=[
            {"code": "console_error", "message": "boom", "sourceFile": "compositions/g01.html"},
            {"code": "timeout", "message": "sin archivo"},
        ])
        r = correr(p, "--check", ruta)
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("g01.html: console_error: boom", r.stdout)
        self.assertIn("index.html: timeout: sin archivo", r.stdout)

    # --- marcas que tapan el problema (S-060) ---

    # 4. `data-layout-allow-overflow` no se permite; `-overlap` sí.
    def test_marca_overflow(self):
        comp = ('<div data-layout-allow-overflow><span></span></div>'
                '<div data-layout-allow-overflow></div>'
                '<div data-layout-allow-overlap></div>')
        r = correr(self.caso({"g02.html": comp}))
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("g02.html: data-layout-allow-overflow no se permite (2 veces): "
                      "el texto tiene que entrar en su bloque; agrandar el bloque o achicar la letra",
                      r.stdout)
        self.assertNotIn("data-layout-allow-overlap", r.stdout)
        self.assertIn("FALLA 1 problemas en 1 archivos", r.stdout)

        # un comentario no la esconde
        r = correr(self.caso({"g03.html": "<!-- data-layout-allow-overflow --><div></div>"}))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    # --- pictogramas (S-057) ---

    # 5. un pictograma que existe pasa y se cuenta; el que no existe se informa con parecidos.
    def test_iconos(self):
        p = self.caso({"g05.html": '<svg><use href="iconos/iconos.svg#i-code"/></svg>'})
        poner_iconos(p)
        r = correr(p)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(
            r.stdout.strip(),
            "OK 2 archivos: usan 0 variables y 0 clases del kit, 1 pictogramas")

        # el typo: se sugiere el parecido
        p2 = self.caso({"g05.html": '<svg><use href="iconos/iconos.svg#i-cdoe"/></svg>'})
        poner_iconos(p2)
        r = correr(p2)
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("g05.html: el pictograma i-cdoe no existe (¿i-code?)", r.stdout)

        # xlink:href y comilla simple se leen igual
        p3 = self.caso({"g06.html": "<svg><use xlink:href='iconos/iconos.svg#i-laptop'/></svg>"})
        poner_iconos(p3)
        r = correr(p3)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("1 pictogramas", r.stdout)

    # 5b. si algún archivo usa pictogramas y no hay iconos.svg: un solo problema.
    def test_iconos_sin_archivo(self):
        p = self.caso({"g05.html": '<svg><use href="iconos/iconos.svg#i-code"/></svg>',
                       "g06.html": '<svg><use href="iconos/iconos.svg#i-code"/></svg>'})
        r = correr(p)
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertEqual(r.stdout.count("falta iconos/iconos.svg en el proyecto"), 1, r.stdout)
        self.assertIn("FALLA 1 problemas en 1 archivos", r.stdout)

    # --- dibujo (S-062): los pictogramas del plan están y tienen tamaño de dibujo ---

    KIT_DIBUJO = KIT + ":root { --dibujo-min: 200px; }\n"

    def dibujo(self, comp, kit=None):
        """Un proyecto con un solo gráfico, su paquete (pide `clock`) y los iconos."""
        p = self.caso({"g05.html": comp}, kit=kit or self.KIT_DIBUJO)
        poner_iconos(p, ids=("i-clock", "i-code"))
        escribir_paquetes(p, [{"id": "g05", "archivo": "compositions/g05.html",
                               "golpes": [{"n": 1, "pictogramas": ["clock"]}]}])
        return p

    # 1. el pictograma que el plan pide y no está: problema con el golpe; si está, pasa.
    def test_dibujo_falta_el_pictograma(self):
        p = self.dibujo("<div></div>")
        salida = self.base / "dibujo.json"
        r = correr(p, "--salida", salida)
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("g05.html: falta el pictograma i-clock que el plan pide en el golpe 1",
                      r.stdout)
        self.assertIn("FALLA 1 problemas en 1 archivos", r.stdout)
        datos = json.loads(salida.read_text(encoding="utf-8"))
        self.assertEqual(datos["problemas"], [
            {"archivo": "g05.html", "tipo": "dibujo", "nombre": "i-clock",
             "sugerencia": None, "veces": 1}])

        r = correr(self.dibujo('<svg width="200" height="200">'
                               '<use href="iconos/iconos.svg#i-clock"/></svg>'))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    # 2. `--dibujo-min` del kit: por debajo es problema; alcanza con un uso grande.
    def test_dibujo_tamano_minimo(self):
        r = correr(self.dibujo('<svg width="120" height="120">'
                               '<use href="iconos/iconos.svg#i-clock"/></svg>'))
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("g05.html: el pictograma i-clock mide 120 px "
                      "(mínimo 200 px: --dibujo-min del kit)", r.stdout)

        r = correr(self.dibujo('<svg width="240" height="240">'
                               '<use href="iconos/iconos.svg#i-clock"/></svg>'))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

        # el mismo pictograma dos veces, una chica y una grande: pasa
        r = correr(self.dibujo('<svg width="60" height="60">'
                               '<use href="iconos/iconos.svg#i-clock"/></svg>'
                               '<svg width="240" height="240">'
                               '<use href="iconos/iconos.svg#i-clock"/></svg>'))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    # 3. sin width y height en el <svg> es problema; sin `--dibujo-min` solo se exige eso.
    def test_dibujo_sin_atributos(self):
        r = correr(self.dibujo('<svg><use href="iconos/iconos.svg#i-clock"/></svg>'))
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("g05.html: el pictograma i-clock no tiene width y height en su <svg>",
                      r.stdout)

        r = correr(self.dibujo('<svg width="80" height="80">'
                               '<use href="iconos/iconos.svg#i-clock"/></svg>', kit=KIT))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    # 3b. atributos en varias líneas, comilla simple, `200px` y `xlink:href`: se leen igual.
    def test_dibujo_atributos_sueltos(self):
        comp = ('<svg\n  class="g05-icono"\n  width="200px"\n  height="200px">'
                "<use xlink:href='iconos/iconos.svg#i-clock'/></svg>")
        r = correr(self.dibujo(comp))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    # 4. sin paquetes.json, o con golpes sin `pictogramas` (paquetes previos a S-061): no corre.
    def test_dibujo_no_corre(self):
        r = correr(self.caso({"g05.html": "<div></div>"}))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

        p = self.caso({"g05.html": "<div></div>"})
        escribir_paquetes(p, [{"id": "g05", "archivo": "compositions/g05.html",
                               "golpes": [{"n": 1, "texto": "ALGO"}]}])
        r = correr(p)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    # 5. un pictograma que el plan no pide, chico, no se mide.
    def test_dibujo_no_mide_lo_que_el_plan_no_pide(self):
        comp = ('<svg width="40" height="40"><use href="iconos/iconos.svg#i-code"/></svg>'
                '<svg width="200" height="200"><use href="iconos/iconos.svg#i-clock"/></svg>')
        r = correr(self.dibujo(comp))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertNotIn("i-code", r.stdout)


    # --- prohibido (S-078): lo que el render no puede reproducir ---

    # 1. Humo: un proyecto limpio sigue dando OK con el mismo texto de hoy.
    def test_prohibido_humo(self):
        p = self.caso({"g01.html": '<div class="k-titulo"></div>'})
        r = correr(p)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(
            r.stdout.strip(),
            "OK 2 archivos: usan 0 variables y 1 clases del kit, 0 pictogramas")

    # 2. Cada fila de la tabla: el problema sale con su archivo, tipo `prohibido`,
    #    nombre y sugerencia; código 1.
    def test_prohibido_una_por_fila(self):
        for comp, nombre, sugerencia in PROHIBIDOS:
            with self.subTest(nombre=nombre):
                p = self.caso({"g04.html": comp})
                salida = self.base / "prohibido.json"
                r = correr(p, "--salida", salida)
                self.assertEqual(r.returncode, 1, comp + r.stdout + r.stderr)
                self.assertIn(f"g04.html: {nombre} no se permite (1 vez): {sugerencia}",
                              r.stdout)
                datos = json.loads(salida.read_text(encoding="utf-8"))
                self.assertEqual(datos["problemas"], [{
                    "archivo": "g04.html", "tipo": "prohibido", "nombre": nombre,
                    "sugerencia": sugerencia, "veces": 1}])

    # 3. `repeat: -1` en sus tres formas; una cantidad fija no cuenta.
    def test_prohibido_repeat_menos_uno(self):
        for forma in ("{ repeat: -1 }", "{repeat:-1}", '{ "repeat": -1 }'):
            with self.subTest(forma=forma):
                comp = f"<script>gsap.to('#g04', {forma});</script>"
                r = correr(self.caso({"g04.html": comp}))
                self.assertEqual(r.returncode, 1, forma + r.stdout + r.stderr)
                self.assertIn("g04.html: repeat: -1 no se permite (1 vez)", r.stdout)

        r = correr(self.caso(
            {"g04.html": "<script>gsap.to('#g04', { repeat: 2 });</script>"}))
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    # 4. La palabra dentro de un comentario HTML, de un comentario CSS y de un
    #    texto visible no cuenta; la propiedad real del mismo archivo sí.
    def test_prohibido_no_cuenta_en_comentario_ni_texto(self):
        comp = ("<!-- transition: all .3s; -->"
                "<div>transition</div>"
                "<style>/* animation: aparecer 1s; */"
                "#g04 { transition: all .3s; }</style>")
        r = correr(self.caso({"g04.html": comp}))
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertEqual(r.stdout.count("no se permite"), 1, r.stdout)
        self.assertIn("g04.html: transition no se permite (1 vez)", r.stdout)

    # 5. `transitionend`, `animationName` y una clase `.animation-x` no cuentan:
    #    solo la propiedad de CSS con sus dos puntos y `@keyframes`.
    def test_prohibido_no_cuenta_identificadores(self):
        comp = ("<style>.animation-x { top: 0 }"
                "@keyframes aparecer { from { opacity: 0 } to { opacity: 1 } }"
                "#g04 { animation: aparecer 1s; }</style>"
                '<script>el.addEventListener("transitionend", f);'
                "var n = animationName;</script>")
        r = correr(self.caso({"g04.html": comp}))
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("g04.html: @keyframes no se permite (1 vez)", r.stdout)
        self.assertIn("g04.html: animation no se permite (1 vez)", r.stdout)
        self.assertEqual(r.stdout.count("no se permite"), 2, r.stdout)
        self.assertNotIn("transitionend", r.stdout)
        self.assertNotIn("animationName", r.stdout)
        self.assertNotIn("animation-x", r.stdout)

    # 6. Dos apariciones del mismo nombre: un problema con `veces` 2.
    def test_prohibido_veces(self):
        comp = ("<style>#g04 { transition: all .3s; }"
                "#g05 { transition: color .2s; }</style>")
        salida = self.base / "prohibido-veces.json"
        r = correr(self.caso({"g04.html": comp}), "--salida", salida)
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("g04.html: transition no se permite (2 veces): "
                      "animar con la línea de tiempo de GSAP", r.stdout)
        datos = json.loads(salida.read_text(encoding="utf-8"))
        self.assertEqual(datos["problemas"][0]["veces"], 2)

    # 7. `--salida` trae el problema con los cinco campos.
    def test_prohibido_salida_campos(self):
        p = self.caso({"g04.html": "<script>var x = Math.random();</script>"})
        salida = self.base / "prohibido-campos.json"
        r = correr(p, "--salida", salida)
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        datos = json.loads(salida.read_text(encoding="utf-8"))
        self.assertEqual(datos["ok"], False)
        self.assertEqual(datos["problemas"], [{
            "archivo": "g04.html", "tipo": "prohibido", "nombre": "Math.random(",
            "sugerencia": "un valor fijo escrito en el gráfico", "veces": 1}])


if __name__ == "__main__":
    unittest.main()
