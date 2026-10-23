"""Tests de kie.py y gasto.py (S-151, S-156): los modelos de kie.ai y la regla de la
plata. Ninguno llama a la red.

Las funciones puras (cuerpo, duracion, estimado, aspecto, lectura de la respuesta) se prueban
directo. `api_key` se prueba con un `.env` temporal en una carpeta con espacio y ñ, nunca con
el `.env` real del ICM.
"""

import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

RAIZ = Path(__file__).resolve().parents[1]              # _sistema/herramientas
sys.path.insert(0, str(RAIZ))

try:
    import gasto  # noqa: E402
    import kie  # noqa: E402
    FALTA = None
except ImportError as exc:      # en la fase roja los modulos todavia no existen
    gasto = kie = None
    FALTA = exc

try:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
except Exception:
    pass


class ConModulos(unittest.TestCase):
    def setUp(self):
        if FALTA is not None:
            self.fail(f"no se puede importar kie.py o gasto.py: {FALTA}")

CUERPO = {
    "model": "kling-2.6/text-to-video",
    "input": {"prompt": "a cup of coffee", "sound": False,
              "aspect_ratio": "9:16", "duration": "5"},
}


class CuerpoT2V(ConModulos):
    def test_el_cuerpo_es_exactamente_el_que_pide_la_api(self):
        self.assertEqual(kie.cuerpo_t2v("a cup of coffee", "9:16", 5), CUERPO)

    def test_prompt_vacio(self):
        with self.assertRaises(ValueError):
            kie.cuerpo_t2v("", "9:16", 5)

    def test_prompt_de_1000_caracteres_pasa(self):
        self.assertEqual(kie.cuerpo_t2v("a" * 1000, "9:16", 5)["input"]["prompt"], "a" * 1000)

    def test_prompt_de_1001_caracteres(self):
        with self.assertRaises(ValueError):
            kie.cuerpo_t2v("a" * 1001, "9:16", 5)

    def test_aspecto_fuera_de_la_lista(self):
        with self.assertRaises(ValueError):
            kie.cuerpo_t2v("a cup of coffee", "4:3", 5)

    def test_duracion_fuera_de_la_lista(self):
        with self.assertRaises(ValueError):
            kie.cuerpo_t2v("a cup of coffee", "9:16", 7)


class Duracion(ConModulos):
    def test_la_menor_que_cubre(self):
        self.assertEqual(kie.duracion_t2v(1.5), 5)
        self.assertEqual(kie.duracion_t2v(5), 5)
        self.assertEqual(kie.duracion_t2v(5.01), 10)
        self.assertEqual(kie.duracion_t2v(10), 10)

    def test_ninguna_alcanza(self):
        self.assertIsNone(kie.duracion_t2v(10.5))


class Estimado(ConModulos):
    def test_la_tarifa_publicada(self):
        self.assertEqual(kie.estimado_t2v(5), 55)
        self.assertEqual(kie.estimado_t2v(10), 110)

    def test_otra_duracion(self):
        with self.assertRaises(ValueError):
            kie.estimado_t2v(7)


class Aspecto(ConModulos):
    def test_los_dos_formatos(self):
        self.assertEqual(kie.aspecto_de("reel"), "9:16")
        self.assertEqual(kie.aspecto_de("largo"), "16:9")

    def test_otro_formato(self):
        with self.assertRaises(ValueError):
            kie.aspecto_de("x")


class Resultado(ConModulos):
    def test_result_json_viene_como_texto(self):
        datos = {"state": "success",
                 "resultJson": "{\"resultUrls\": [\"https://x/v.mp4\"]}",
                 "creditsConsumed": 55}
        self.assertEqual(kie.resultado_de(datos), ("https://x/v.mp4", 55))

    def test_tarea_fallida_dice_el_motivo(self):
        datos = {"state": "fail", "failMsg": "saldo insuficiente"}
        with self.assertRaises(RuntimeError) as cm:
            kie.resultado_de(datos)
        self.assertIn("saldo insuficiente", str(cm.exception))


class ApiKey(ConModulos):
    def test_la_lee_del_env_de_una_carpeta_con_espacio_y_ñ(self):
        with tempfile.TemporaryDirectory() as tmp:
            carpeta = Path(tmp) / "con espacio ñ"
            carpeta.mkdir()
            (carpeta / ".env").write_text("OTRA=1\nKIE_API=abc123\n", encoding="utf-8")
            self.assertEqual(kie.api_key(carpeta), "abc123")

    def test_sin_env(self):
        with tempfile.TemporaryDirectory() as tmp:
            carpeta = Path(tmp) / "con espacio ñ"
            carpeta.mkdir()
            with self.assertRaises(SystemExit) as cm:
                kie.api_key(carpeta)
            self.assertTrue(cm.exception.code)

    def test_env_sin_la_clave(self):
        with tempfile.TemporaryDirectory() as tmp:
            carpeta = Path(tmp) / "con espacio ñ"
            carpeta.mkdir()
            (carpeta / ".env").write_text("OTRA=1\n", encoding="utf-8")
            with self.assertRaises(SystemExit) as cm:
                kie.api_key(carpeta)
            self.assertTrue(cm.exception.code)


class Gasto(ConModulos):
    def test_puede_lanzar_revisa_el_tope_antes(self):
        self.assertIsNone(gasto.puede_lanzar(110, 55, 55))
        motivo = gasto.puede_lanzar(110, 60, 55)
        self.assertIsInstance(motivo, str)
        self.assertIn("tope", motivo)
        self.assertIsNone(gasto.puede_lanzar(None, 999, 55))

    def test_tarea_json_crea_la_carpeta_y_escribe(self):
        with tempfile.TemporaryDirectory() as tmp:
            ruta = Path(tmp) / "con espacio ñ" / "clips" / "t1.json"
            gasto.tarea_json(ruta, {"taskId": "t1"})
            self.assertEqual(json.loads(ruta.read_text(encoding="utf-8")), {"taskId": "t1"})

    def test_marcar_sin_confirmar_no_pierde_lo_demas(self):
        self.assertEqual(gasto.SIN_CONFIRMAR, "costo_sin_confirmar")
        with tempfile.TemporaryDirectory() as tmp:
            ruta = Path(tmp) / "t1.json"
            gasto.tarea_json(ruta, {"taskId": "t1", "costo": 55})
            gasto.marcar_sin_confirmar(ruta)
            datos = json.loads(ruta.read_text(encoding="utf-8"))
            self.assertEqual(datos, {"taskId": "t1", "costo": 55, "costo_sin_confirmar": True})


CUERPO_IMAGEN = {
    "model": "nano-banana-pro",
    "input": {"prompt": "una cocina real", "image_input": ["https://x/foto.png"],
              "aspect_ratio": "9:16", "resolution": "2K", "output_format": "png"},
}

CUERPO_I2V = {
    "model": "kling-2.6/image-to-video",
    "input": {"prompt": "la cocina se mueve", "image_urls": ["https://x/foto.png"],
              "sound": False, "duration": "5"},
}


class Imagen(ConModulos):
    def test_el_cuerpo_es_exactamente_el_que_pide_la_api(self):
        self.assertEqual(
            kie.cuerpo_imagen("una cocina real", "https://x/foto.png", "9:16"), CUERPO_IMAGEN)

    def test_prompt_vacio(self):
        with self.assertRaises(ValueError):
            kie.cuerpo_imagen("", "https://x/foto.png", "9:16")

    def test_prompt_de_5000_caracteres_pasa(self):
        self.assertEqual(
            kie.cuerpo_imagen("a" * 5000, "https://x/foto.png", "9:16")["input"]["prompt"],
            "a" * 5000)

    def test_prompt_de_5001_caracteres(self):
        with self.assertRaises(ValueError):
            kie.cuerpo_imagen("a" * 5001, "https://x/foto.png", "9:16")

    def test_url_sin_https(self):
        with self.assertRaises(ValueError):
            kie.cuerpo_imagen("una cocina real", "http://x/foto.png", "9:16")

    def test_aspecto_fuera_de_la_lista(self):
        with self.assertRaises(ValueError):
            kie.cuerpo_imagen("una cocina real", "https://x/foto.png", "7:3")


class I2V(ConModulos):
    def test_el_cuerpo_es_exactamente_el_que_pide_la_api(self):
        self.assertEqual(
            kie.cuerpo_i2v("la cocina se mueve", "https://x/foto.png", 5), CUERPO_I2V)

    def test_prompt_vacio(self):
        with self.assertRaises(ValueError):
            kie.cuerpo_i2v("", "https://x/foto.png", 5)

    def test_prompt_de_1001_caracteres(self):
        with self.assertRaises(ValueError):
            kie.cuerpo_i2v("a" * 1001, "https://x/foto.png", 5)

    def test_url_sin_https(self):
        with self.assertRaises(ValueError):
            kie.cuerpo_i2v("la cocina se mueve", "ftp://x/foto.png", 5)

    def test_duracion_fuera_de_la_lista(self):
        with self.assertRaises(ValueError):
            kie.cuerpo_i2v("la cocina se mueve", "https://x/foto.png", 7)

    def test_el_estimado_es_el_del_texto_a_video(self):
        self.assertEqual(kie.estimado_i2v(5), 55)
        self.assertEqual(kie.estimado_i2v(10), 110)
        with self.assertRaises(ValueError):
            kie.estimado_i2v(7)


CLAVE = "clave-secreta-s156"


def _curl(returncode=0, stdout='{"success": true, "data": {"downloadUrl": "https://x/f.png"}}',
          stderr=""):
    return mock.Mock(returncode=returncode, stdout=stdout, stderr=stderr)


class Subir(ConModulos):
    def test_sube_y_devuelve_la_url_de_descarga(self):
        with mock.patch("kie.subprocess.run", return_value=_curl()) as corrida:
            self.assertEqual(kie.subir("foto.png", "broll/s156", CLAVE), "https://x/f.png")
        args = corrida.call_args[0][0]
        self.assertEqual(args[0], "curl.exe")
        self.assertIn("uploadPath=broll/s156", args)
        self.assertIn("fileName=foto.png", args)

    def test_curl_falla(self):
        with mock.patch("kie.subprocess.run", return_value=_curl(returncode=1, stderr="roto")):
            with self.assertRaises(RuntimeError) as cm:
                kie.subir("foto.png", "broll/s156", CLAVE)
        self.assertNotIn(CLAVE, str(cm.exception))

    def test_la_respuesta_no_es_json(self):
        with mock.patch("kie.subprocess.run", return_value=_curl(stdout="no es json")):
            with self.assertRaises(RuntimeError) as cm:
                kie.subir("foto.png", "broll/s156", CLAVE)
        self.assertNotIn(CLAVE, str(cm.exception))

    def test_success_falso(self):
        with mock.patch("kie.subprocess.run",
                        return_value=_curl(stdout='{"success": false, "msg": "sin cupo"}')):
            with self.assertRaises(RuntimeError) as cm:
                kie.subir("foto.png", "broll/s156", CLAVE)
        self.assertIn("sin cupo", str(cm.exception))
        self.assertNotIn(CLAVE, str(cm.exception))

    def test_ruta_con_espacio_y_ñ(self):
        with tempfile.TemporaryDirectory() as tmp:
            ruta = Path(tmp) / "con espacio ñ" / "foto.png"
            with mock.patch("kie.subprocess.run", return_value=_curl()) as corrida:
                kie.subir(str(ruta), "broll/s156", CLAVE)
        self.assertIn(f"file=@{ruta};type=image/png", corrida.call_args[0][0])

    def test_extension_en_mayusculas(self):
        with mock.patch("kie.subprocess.run", return_value=_curl()) as corrida:
            kie.subir("foto.JPG", "broll/s156", CLAVE)
        self.assertIn("file=@foto.JPG;type=image/jpeg", corrida.call_args[0][0])

    def test_solo_imagenes(self):
        self.assertEqual(set(kie.TIPOS), {".jpg", ".jpeg", ".png", ".webp"})
        self.assertEqual(kie.TIPOS[".png"], "image/png")
        self.assertEqual(kie.TIPOS[".jpg"], "image/jpeg")


class EsperaLarga(ConModulos):
    """S-159: una tarea de texto a video estuvo más de 5 min en cola (2026-10-23)."""

    def test_max_consultas(self):
        self.assertEqual(kie.MAX_CONSULTAS, 120)
        self.assertEqual(kie.MAX_CONSULTAS * kie.INTERVALO_S, 960, "16 min de espera como máximo")


if __name__ == "__main__":
    unittest.main()
