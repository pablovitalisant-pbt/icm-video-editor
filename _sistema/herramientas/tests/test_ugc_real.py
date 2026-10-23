"""Tests de ugc_real.py (S-156, S-159): el texto fijo del metodo UGC real para
`nano-banana-pro`. Ninguno llama a la red; `kie.cuerpo_imagen` es puro."""

import sys
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]              # _sistema/herramientas
sys.path.insert(0, str(RAIZ))

try:
    import kie  # noqa: E402
    import ugc_real  # noqa: E402
    FALTA = None
except ImportError as exc:      # en la fase roja los modulos todavia no existen
    kie = ugc_real = None
    FALTA = exc

try:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
except Exception:
    pass


class ConModulos(unittest.TestCase):
    def setUp(self):
        if FALTA is not None:
            self.fail(f"no se puede importar ugc_real.py o kie.py: {FALTA}")


class PromptImagen(ConModulos):
    def test_arma_el_texto_siempre_igual(self):
        prompt = ugc_real.prompt_imagen("add a small plant on the shelf", persona="cara")
        self.assertTrue(prompt.startswith(ugc_real.BASE))
        self.assertIn(ugc_real.PERSONA, prompt)
        self.assertIn("Also: add a small plant on the shelf.", prompt)
        self.assertTrue(prompt.endswith(ugc_real.CIERRE))

    def test_sin_persona(self):
        prompt = ugc_real.prompt_imagen("add a small plant on the shelf", persona=False)
        self.assertNotIn(ugc_real.PERSONA, prompt)
        self.assertIn("Also: add a small plant on the shelf.", prompt)

    def test_sin_cambios_no_lleva_also(self):
        for cambios in ("", None):
            with self.subTest(cambios=cambios):
                self.assertNotIn("Also:", ugc_real.prompt_imagen(cambios))

    def test_cambios_de_601_caracteres(self):
        with self.assertRaises(ValueError):
            ugc_real.prompt_imagen("a" * 601)

    def test_cambios_de_600_caracteres_entran_en_el_cuerpo(self):
        prompt = ugc_real.prompt_imagen("a" * 600)
        self.assertEqual(kie.cuerpo_imagen(prompt, "https://x/foto.png", "9:16")["input"]["prompt"],
                         prompt)



class Persona(ConModulos):
    """S-159: `persona` en tres valores; con solo una mano, `PERSONA` agregaba una cara."""

    CAMBIOS = "add a small plant on the shelf"

    def test_parte_es_el_texto_medido(self):
        self.assertEqual(ugc_real.PARTE, (
            "The hands, arms or body belong to a different person, with different skin "
            "details, while keeping the same position, gesture and action. Do not add a face, "
            "a head or any other person that is not in the reference."))

    def test_cara_trae_persona_y_no_parte(self):
        prompt = ugc_real.prompt_imagen(self.CAMBIOS, persona="cara")
        self.assertIn(ugc_real.PERSONA, prompt)
        self.assertNotIn(ugc_real.PARTE, prompt)

    def test_parte_trae_parte_y_no_persona(self):
        prompt = ugc_real.prompt_imagen(self.CAMBIOS, persona="parte")
        self.assertIn(ugc_real.PARTE, prompt)
        self.assertNotIn(ugc_real.PERSONA, prompt)
        self.assertTrue(prompt.startswith(ugc_real.BASE))
        self.assertIn("Also: add a small plant on the shelf.", prompt)
        self.assertTrue(prompt.endswith(ugc_real.CIERRE))

    def test_no_no_trae_ninguno(self):
        prompt = ugc_real.prompt_imagen(self.CAMBIOS, persona="no")
        self.assertNotIn(ugc_real.PERSONA, prompt)
        self.assertNotIn(ugc_real.PARTE, prompt)
        self.assertIn("Also: add a small plant on the shelf.", prompt)

    def test_true_y_false_valen_como_cara_y_no(self):
        self.assertEqual(ugc_real.prompt_imagen(self.CAMBIOS, persona=True),
                         ugc_real.prompt_imagen(self.CAMBIOS, persona="cara"))
        self.assertEqual(ugc_real.prompt_imagen(self.CAMBIOS, persona=False),
                         ugc_real.prompt_imagen(self.CAMBIOS, persona="no"))

    def test_por_defecto_parte(self):
        self.assertEqual(ugc_real.prompt_imagen(self.CAMBIOS),
                         ugc_real.prompt_imagen(self.CAMBIOS, persona="parte"))

    def test_valor_desconocido(self):
        for valor in ("otro", "Cara", "", "si"):
            with self.subTest(valor=valor):
                with self.assertRaises(ValueError):
                    ugc_real.prompt_imagen(self.CAMBIOS, persona=valor)


if __name__ == "__main__":
    unittest.main()
