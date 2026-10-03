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
        self.assertEqual(r.stdout.strip(), "OK 3 archivos: usan 1 variables y 1 clases del kit")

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


if __name__ == "__main__":
    unittest.main()
