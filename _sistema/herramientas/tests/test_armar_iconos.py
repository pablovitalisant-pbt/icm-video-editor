"""Tests de armar_iconos.py (S-057): del paquete de pictogramas al `iconos.svg` y su catálogo.

Todo sintético: un paquete falso en una carpeta temporal con espacios, tildes y ñ. Nada del
paquete real de Phosphor (los trazos son inventados y chicos).
"""

import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
SCRIPT = RAIZ / "armar_iconos.py"
PYTHON = sys.executable

CAB = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 256 256" fill="currentColor">'

# d inventados: el test compara el `d` de salida contra estos, no contra el paquete real.
D_ALFA_RELLENO = "M1,1h10v10h-10Z"
D_ALFA_LINEA = "M2,2h20v20h-20Z"
D_BETA_L1 = "M3,3h30v30h-30Z"
D_BETA_L2 = "M4,4h40v40h-40Z"
D_ZETA_RELLENO = "M5,5h50v50h-50Z"
D_ZETA_L1 = "M6,6h60v60h-60Z"
D_ZETA_L2 = "M7,7h70v70h-70Z"

SVG_ALFA = (CAB + f'<path d="{D_ALFA_RELLENO}" opacity="0.2"/>'
            f'<path d="{D_ALFA_LINEA}"/></svg>')
SVG_BETA = (CAB + f'<path d="{D_BETA_L1}"/>'
            f'<path d="{D_BETA_L2}"/></svg>')          # sin zona de relleno
SVG_ZETA = (CAB + f'<path d="{D_ZETA_RELLENO}" opacity="0.2"/>'
            f'<path d="{D_ZETA_L1}"/><path d="{D_ZETA_L2}"/></svg>')

METADATOS = [
    {"name": "alfa", "categories": ["editor", "design"], "tags": ["*new*", "uno"]},
    {"name": "beta", "categories": ["system"], "tags": ["dos", "*updated*"]},
    # zeta no está: sale con las columnas vacías
]

D_ESPERADOS = {
    "i-alfa": [D_ALFA_RELLENO, D_ALFA_LINEA],
    "i-beta": [D_BETA_L1, D_BETA_L2],
    "i-zeta": [D_ZETA_RELLENO, D_ZETA_L1, D_ZETA_L2],
}


def paquete(base: Path) -> Path:
    """Paquete falso con la forma real del de Phosphor."""
    pkg = base / "paquete de ñandú"
    duo = pkg / "assets" / "duotone"
    duo.mkdir(parents=True)
    (duo / "alfa-duotone.svg").write_text(SVG_ALFA, encoding="utf-8")
    (duo / "beta-duotone.svg").write_text(SVG_BETA, encoding="utf-8")
    (duo / "zeta-duotone.svg").write_text(SVG_ZETA, encoding="utf-8")
    (pkg / "package.json").write_text('{"name": "@falso/core", "version": "9.9.9"}',
                                      encoding="utf-8")
    return pkg


def escribir_metadatos(base: Path) -> Path:
    import json
    ruta = base / "metadatos.json"
    ruta.write_text(json.dumps(METADATOS, ensure_ascii=False), encoding="utf-8")
    return ruta


def correr(paquete_dir: Path, salida: Path, meta: Path | None = None):
    cmd = [PYTHON, str(SCRIPT), "--paquete", str(paquete_dir), "--salida", str(salida)]
    if meta is not None:
        cmd += ["--metadatos", str(meta)]
    return subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")


def symbols(svg: str) -> list[tuple[str, str]]:
    """(id, contenido) de cada <symbol>, en el orden del archivo."""
    return re.findall(r'<symbol id="([^"]+)"[^>]*>(.*?)</symbol>', svg, re.S)


class TestArmarIconos(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.base = Path(self.tmp.name) / "carpeta con ñ y espacio"
        self.base.mkdir()

    def tearDown(self):
        self.tmp.cleanup()

    # 1. iconos.svg
    def test_iconos_svg(self):
        pkg = paquete(self.base)
        salida = self.base / "salida"
        r = correr(pkg, salida, escribir_metadatos(self.base))
        self.assertEqual(r.returncode, 0, r.stderr)
        svg = (salida / "iconos.svg").read_text(encoding="utf-8")

        syms = symbols(svg)
        self.assertEqual([s[0] for s in syms], ["i-alfa", "i-beta", "i-zeta"])
        self.assertIn('xmlns="http://www.w3.org/2000/svg"', svg)

        for sid, cuerpo in syms:
            self.assertIn('viewBox="0 0 256 256"', svg)
            esperados = D_ESPERADOS[sid]
            ds = re.findall(r'<path d="([^"]+)"', cuerpo)
            self.assertEqual(ds, esperados, f"{sid}: el trazo cambió")
            paths = re.findall(r"<path[^>]*>", cuerpo)
            self.assertEqual(len(paths), len(esperados))
            # el primero es la zona de relleno solo cuando el original la tenía (i-beta no)
            con_relleno = sid != "i-beta"
            for i, p in enumerate(paths):
                self.assertNotIn("opacity", p, f"{sid}: quedó un opacity")
                if i == 0 and con_relleno:
                    self.assertIn('fill="var(--icono-relleno, none)"', p, f"{sid}: relleno")
                else:
                    self.assertIn('fill="var(--icono-linea, currentColor)"', p, f"{sid}: línea")
            if not con_relleno:
                self.assertNotIn("icono-relleno", cuerpo)

    # 2. CATALOGO.txt
    def test_catalogo(self):
        pkg = paquete(self.base)
        salida = self.base / "salida"
        r = correr(pkg, salida, escribir_metadatos(self.base))
        self.assertEqual(r.returncode, 0, r.stderr)
        texto = (salida / "CATALOGO.txt").read_text(encoding="utf-8")
        lineas = texto.splitlines()

        cabecera = [l for l in lineas if l.startswith("#")]
        self.assertEqual(len(cabecera), 3)
        self.assertTrue(any("9.9.9" in l for l in cabecera), cabecera)
        self.assertTrue(any("i-<nombre>" in l for l in cabecera), cabecera)

        cuerpo = [l for l in lineas if l and not l.startswith("#")]
        self.assertEqual([l.split(" | ")[0] for l in cuerpo], ["alfa", "beta", "zeta"])
        por_nombre = {l.split(" | ")[0]: l for l in cuerpo}
        self.assertEqual(por_nombre["alfa"], "alfa | editor,design | uno")
        self.assertEqual(por_nombre["beta"], "beta | system | dos")
        self.assertEqual(por_nombre["zeta"], "zeta |  | ")  # columnas vacías
        self.assertNotIn("*new*", texto)
        self.assertNotIn("*updated*", texto)

    # 3. idempotencia
    def test_dos_corridas_identicas(self):
        pkg = paquete(self.base)
        meta = escribir_metadatos(self.base)
        a, b = self.base / "a", self.base / "b"
        self.assertEqual(correr(pkg, a, meta).returncode, 0)
        self.assertEqual(correr(pkg, b, meta).returncode, 0)
        for nombre in ("iconos.svg", "CATALOGO.txt"):
            self.assertEqual((a / nombre).read_bytes(), (b / nombre).read_bytes(), nombre)
            self.assertFalse((a / nombre).read_bytes().startswith(b"\xef\xbb\xbf"))

    # 4. sin assets/duotone
    def test_sin_duotone(self):
        pkg = self.base / "vacio"
        pkg.mkdir()
        r = correr(pkg, self.base / "salida4")
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)

    # 5. CLI con espacio y ñ (ya es la ruta de todos los tests: lo dejamos explícito)
    def test_cli_rutas_con_espacio_y_ene(self):
        pkg = paquete(self.base)
        self.assertIn(" ", str(pkg))
        self.assertIn("ñ", str(pkg))
        r = correr(pkg, self.base / "salida ñ", escribir_metadatos(self.base))
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("OK 3 pictogramas", r.stdout)
        self.assertTrue((self.base / "salida ñ" / "iconos.svg").is_file())


if __name__ == "__main__":
    unittest.main()
