"""Tests de S-017: las fuentes salen del estilo, no de Google Fonts (A08).

Todo visual: `npx remotion still` sobre `DemoFuentes` + Pillow. Los archivos de
fuente viven en `marcas/<dueño>/fuentes/` y se sirven con
`--public-dir ../../marcas/servicios-digitales-pbt` (corriendo desde
`_sistema/remotion`), igual que el logo y la foto (S-014).

El ancho del texto se mide por pixeles de tinta: el bounding box de los pixeles
claros sobre el fondo oscuro del still, contra el bounding box que mide Pillow
para el mismo texto con el archivo de fuente del estilo. Si el render cayera a
la fuente de reserva del navegador, el ancho no coincidiria.
"""

import json
import subprocess
import sys
import unittest
from pathlib import Path

from PIL import Image, ImageFont

from estilo_fijo import props_fijos

RAIZ = Path(__file__).resolve().parents[1]
ICM = RAIZ.parents[1]
# S-044: los tests de fuentes renderizan con el estilo fijo "texto" (Archivo Narrow 700),
# contra el que se escribieron; test_4 sí usa el estilo real (es su objeto).
PROPS = props_fijos("demo-fuentes.json", "texto")
PUBLIC_DIR = "../../marcas/servicios-digitales-pbt"
ESTILO = ICM / "estilos" / "edicion" / "servicios-digitales-pbt"
STYLE_SYSTEM = ESTILO / "style-system.json"
FUENTES = ICM / "marcas" / "servicios-digitales-pbt" / "fuentes"
SINCRONIZAR = RAIZ / "props" / "sincronizar.py"
SALIDA = RAIZ / "out"
PROPS_DIR = RAIZ / "props"

# Del style-system.json de servicios-digitales-pbt (A07/A-016).
FONDO_OSCURO = "#111111"
TEXTO_SOBRE_OSCURO = "#FFFFFF"

# Reparto de la demo (1080 x 1920, 30 fps), contrato 5.
TITULO = "CAMBIO DE PARADIGMA"
TEXTO = "Escribir código ya no es el trabajo"
TITULO_PX = 100
TEXTO_PX = 56
Y_TITULO = 600
Y_TEXTO = 900

# Bandas de una linea de alto cada una, alrededor de la y del texto.
BANDA_TITULO = (0, Y_TITULO - 120, 1080, Y_TITULO + 120)
BANDA_TEXTO = (0, Y_TEXTO - 70, 1080, Y_TEXTO + 70)

CUADRO = 15  # 0,5 s: la demo entera ya esta en pantalla y no hay animacion


def remotion(*args, timeout=900):
    """Corre `npx remotion ...` con cwd = _sistema/remotion. Devuelve el resultado crudo."""
    return subprocess.run(
        ["cmd", "/c", "npx", "remotion", *args, "--public-dir=" + PUBLIC_DIR],
        cwd=str(RAIZ),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=timeout,
    )


def remotion_ok(*args, timeout=900):
    r = remotion(*args, timeout=timeout)
    if r.returncode != 0:
        raise AssertionError(
            "remotion falló (%s):\n%s\n%s" % (r.returncode, (r.stdout or "")[-3000:], (r.stderr or "")[-3000:])
        )
    return r


def still(nombre, frame, props=PROPS):
    destino = SALIDA / nombre
    if destino.exists():
        destino.unlink()
    remotion_ok("still", "DemoFuentes", "out/" + nombre, "--frame=%d" % frame, "--props=" + props)
    return Image.open(destino).convert("RGB")


def tinta(im, banda, umbral=128):
    """Ancho en px de los pixeles claros (texto blanco sobre fondo oscuro) en la banda."""
    recorte = im.crop(banda).convert("L")
    mascara = recorte.point(lambda v: 255 if v > umbral else 0, mode="L")
    caja = mascara.getbbox()
    return None if caja is None else caja[2] - caja[0]


def ancho_pillow(texto, archivo, peso, tamano):
    """Ancho de tinta, en px, que mide Pillow para `texto` con esa fuente y ese peso."""
    fuente = ImageFont.truetype(str(FUENTES / archivo), tamano)
    fuente.set_variation_by_axes([peso])
    caja = fuente.getbbox(texto)
    return caja[2] - caja[0]


class TestFuentes(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        SALIDA.mkdir(exist_ok=True)

    def test_1_el_still_usa_las_fuentes_del_estilo(self):
        im = still("fuentes-15.png", CUADRO)

        ancho_titulo = tinta(im, BANDA_TITULO)
        self.assertIsNotNone(ancho_titulo, "no hay titulo en el cuadro %d" % CUADRO)
        esperado_titulo = ancho_pillow(TITULO, "ArchivoNarrow-wght.ttf", 700, TITULO_PX)
        self.assertLess(
            abs(ancho_titulo - esperado_titulo) / esperado_titulo,
            0.03,
            "el titulo no esta en Archivo Narrow 700: %s px en el still vs %s px en Pillow"
            % (ancho_titulo, esperado_titulo),
        )

        ancho_texto = tinta(im, BANDA_TEXTO)
        self.assertIsNotNone(ancho_texto, "no hay linea de texto en el cuadro %d" % CUADRO)
        esperado_texto = ancho_pillow(TEXTO, "HankenGrotesk-wght.ttf", 400, TEXTO_PX)
        self.assertLess(
            abs(ancho_texto - esperado_texto) / esperado_texto,
            0.03,
            "la linea no esta en Hanken Grotesk 400: %s px en el still vs %s px en Pillow"
            % (ancho_texto, esperado_texto),
        )

        # El fondo de la demo es el del estilo (contrato 5).
        fondo = im.crop((0, 0, 200, 200)).convert("RGB").getpixel((0, 0))
        self.assertEqual(fondo, (17, 17, 17), "el fondo no es fondo_oscuro: %s" % (fondo,))

    def test_2_una_fuente_que_no_esta_hace_fallar_el_render(self):
        props = json.loads((RAIZ / PROPS).read_text(encoding="utf-8"))
        props["estilo"]["tipografias"]["titulos"]["archivo"] = "fuentes/NoExiste.ttf"
        roto = RAIZ / "out" / "props-fuente-rota.json"
        roto.write_text(json.dumps(props, ensure_ascii=False, indent=1), encoding="utf-8")

        r = remotion("still", "DemoFuentes", "out/fuentes-roto.png", "--frame=%d" % CUADRO, "--props=out/props-fuente-rota.json")
        salida = (r.stdout or "") + (r.stderr or "")
        self.assertNotEqual(r.returncode, 0, "el render no fallo con una fuente que no existe:\n%s" % salida[-2000:])
        self.assertIn("NoExiste.ttf", salida, "el error no nombra el archivo que falta:\n%s" % salida[-2000:])

    def test_3_no_queda_google_fonts_y_esta_remotion_fonts(self):
        culpables = [
            str(p.relative_to(RAIZ))
            for p in (RAIZ / "src").rglob("*.ts*")
            if "google-fonts" in p.read_text(encoding="utf-8")
        ]
        self.assertEqual(culpables, [], "src/ todavia importa google-fonts: %s" % culpables)

        paquete = json.loads((RAIZ / "package.json").read_text(encoding="utf-8"))
        self.assertNotIn("@remotion/google-fonts", paquete["dependencies"], "package.json sigue con google-fonts")
        self.assertEqual(
            paquete["dependencies"].get("@remotion/fonts"),
            "4.0.531",
            "@remotion/fonts no esta en 4.0.531 exacto: %s" % paquete["dependencies"].get("@remotion/fonts"),
        )

    def test_4_sincronizar_copia_el_estilo_en_cada_props(self):
        r = subprocess.run(
            [sys.executable, str(SINCRONIZAR), "servicios-digitales-pbt"],
            cwd=str(ICM),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=120,
        )
        self.assertEqual(r.returncode, 0, "sincronizar fallo:\n%s\n%s" % (r.stdout, r.stderr))

        esperado = json.loads(STYLE_SYSTEM.read_text(encoding="utf-8"))
        props = sorted(PROPS_DIR.glob("*.json"))
        self.assertTrue(props, "no hay props/*.json")
        for p in props:
            actual = json.loads(p.read_text(encoding="utf-8")).get("estilo")
            self.assertEqual(actual, esperado, "el estilo de %s no quedo igual al style-system.json" % p.name)

    def test_6_falta_rango_peso_hace_fallar_el_render(self):
        props = json.loads((RAIZ / PROPS).read_text(encoding="utf-8"))
        del props["estilo"]["tipografias"]["titulos"]["rango_peso"]
        roto = RAIZ / "out" / "props-sin-rango.json"
        roto.write_text(json.dumps(props, ensure_ascii=False, indent=1), encoding="utf-8")

        r = remotion(
            "still", "DemoFuentes", "out/fuentes-sin-rango.png", "--frame=%d" % CUADRO, "--props=out/props-sin-rango.json"
        )
        salida = (r.stdout or "") + (r.stderr or "")
        self.assertNotEqual(r.returncode, 0, "el render no fallo sin rango_peso:\n%s" % salida[-2000:])
        self.assertIn("Archivo Narrow", salida, "el error no nombra la tipografia:\n%s" % salida[-2000:])

    def test_5_sincronizar_sin_slug_o_con_uno_que_no_existe_no_toca_nada(self):
        self.assertTrue(SINCRONIZAR.exists(), "no está props/sincronizar.py")
        antes = {p.name: p.read_bytes() for p in PROPS_DIR.glob("*.json")}

        for args in ([], ["no-existe"]):
            r = subprocess.run(
                [sys.executable, str(SINCRONIZAR), *args],
                cwd=str(ICM),
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=120,
            )
            self.assertNotEqual(r.returncode, 0, "sincronizar %s no fallo" % (args or "sin argumento"))

        despues = {p.name: p.read_bytes() for p in PROPS_DIR.glob("*.json")}
        self.assertEqual(antes, despues, "sincronizar cambio props/ cuando no debia")


if __name__ == "__main__":
    unittest.main(verbosity=2)
