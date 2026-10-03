"""Tests de qa_final.py (S-036): control técnico, de audio, de sincronía de frases clave y
de legibilidad del video final (B12-B13).

Videos sintéticos de 10 s hechos con FFmpeg (testsrc2 vertical + tono a la sonoridad del
estilo): nunca un video real de Pablo. Planes y cortes sintéticos en JSON, con las formas
de S-029 (`capas` con `componente`/`desde_s`/`hasta_s`/`props`) y de `cortes.py`
(`palabras` con `montaje_inicio`/`montaje_fin`). Carpeta temporal con espacios, tildes y ñ.
"""

import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]          # _sistema/herramientas
QA = RAIZ / "qa_final.py"
ESTILO = RAIZ.parents[1] / "estilos" / "edicion" / "servicios-digitales-pbt" / "style-system.json"

LUFS_VOZ = -16.7
VENTANA_CUADRO = 1.0 / 30                            # un cuadro a 30 fps


def correr(args):
    return subprocess.run(args, capture_output=True, text=True, encoding="utf-8",
                          errors="replace")


def ffmpeg(args):
    r = correr(["ffmpeg", "-y", "-v", "error"] + args)
    if r.returncode != 0:
        raise RuntimeError("ffmpeg falló: " + r.stderr)
    return r


def medir_lufs(ruta):
    r = correr(["ffmpeg", "-nostats", "-i", str(ruta), "-map", "0:a:0",
                "-af", "ebur128=peak=true", "-f", "null", "-"])
    return float(re.search(r"I:\s*(-?[\d.]+)\s*LUFS", r.stderr.rsplit("Summary:", 1)[-1]).group(1))


def sonda(ruta):
    r = correr(["ffprobe", "-v", "error", "-print_format", "json", "-show_streams", str(ruta)])
    return json.loads(r.stdout)


def video_de_prueba(destino, ancho=1080, alto=1920, fps=30, dur=10.0, lufs=LUFS_VOZ,
                    canales=2, faststart=True, rotacion=None):
    """Video sintético: testsrc2 (primer cuadro de color) + tono a `lufs` con la duración y
    los canales pedidos. Estéreo 48 kHz, H.264 yuv420p por defecto."""
    crudo = destino.parent / (destino.stem + "-crudo.wav")
    ffmpeg(["-f", "lavfi", "-i", f"sine=frequency=440:duration={dur}",
            "-ac", str(canales), "-ar", "48000", str(crudo)])
    audio = destino.parent / (destino.stem + "-audio.wav")
    ffmpeg(["-i", str(crudo), "-af", f"volume={lufs - medir_lufs(crudo):.4f}dB",
            "-ac", str(canales), "-ar", "48000", str(audio)])
    orden = ["-f", "lavfi", "-i", f"testsrc2=s={ancho}x{alto}:r={fps}:d={dur}",
             "-i", str(audio), "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac",
             "-ar", "48000", "-ac", str(canales), "-shortest"]
    if faststart:
        orden += ["-movflags", "+faststart"]
    salida = destino
    if rotacion:
        intermedio = destino.parent / (destino.stem + "-plano.mp4")
        ffmpeg(orden + [str(intermedio)])
        ffmpeg(["-display_rotation", str(rotacion), "-i", str(intermedio), "-c", "copy",
                str(salida)])
    else:
        ffmpeg(orden + [str(salida)])
    return salida


def cortes_de(palabras):
    return {"palabras": palabras}


def palabra(texto, inicio, fin):
    return {"texto": texto, "montaje_inicio": inicio, "montaje_fin": fin}


class Base(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.dir = Path(tempfile.mkdtemp(prefix="qa ~ ñ "))
        cls.video = video_de_prueba(cls.dir / "final ñ.mp4")

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.dir, ignore_errors=True)

    def escribir(self, nombre, datos):
        ruta = self.dir / nombre
        ruta.write_text(json.dumps(datos, ensure_ascii=False), encoding="utf-8")
        return ruta

    def invocar(self, video, nombre_json, plan=None, cortes=None):
        """`nombre_json` es la salida que pide el contrato: `<salida>.json`."""
        salida = self.dir / nombre_json
        if salida.exists():
            salida.unlink()
        orden = [sys.executable, str(QA), str(video), str(ESTILO), "reel", str(salida)]
        if plan is not None:
            orden += ["--plan", str(plan)]
        if cortes is not None:
            orden += ["--cortes", str(cortes)]
        r = correr(orden)
        datos = json.loads(salida.read_text(encoding="utf-8")) if salida.exists() else None
        return r, datos, salida

    def control(self, j, nombre):
        return next((c for c in j["controles"] if c["nombre"] == nombre), None)


class TestQaFinal(Base):

    def test_1_video_bien_hecho_todo_ok(self):
        """1080×1920 30 fps H.264 yuv420p, AAC 48 kHz estéreo a −16,7 LUFS, faststart, 10 s,
        primer cuadro de color: todos los controles en verde y código 0."""
        r, j, _ = self.invocar(self.video, "qa1.json")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIsNotNone(j, "no escribió el JSON")
        self.assertTrue(j["ok"], j)
        for nombre in ("dimensiones", "rotación", "fps", "códec de video", "pix_fmt",
                       "códec de audio", "sample rate", "estéreo", "faststart", "duración",
                       "sincronía a/v", "primer cuadro", "sonoridad", "pico"):
            c = self.control(j, nombre)
            self.assertIsNotNone(c, f"falta el control '{nombre}'")
            self.assertTrue(c["ok"], c)

    def test_2_cada_defecto_tecnico_es_un_error(self):
        """Rotación en la metadata, audio mono, sin faststart y a −24 LUFS: cada uno falla
        su control y la herramienta sale con código 1."""
        rotado = video_de_prueba(self.dir / "rotado.mp4", ancho=1920, alto=1080, rotacion=90)
        visto = sonda(rotado)
        v = [s for s in visto["streams"] if s.get("codec_type") == "video"][0]
        self.assertTrue(any(d.get("rotation") for d in (v.get("side_data_list") or [])),
                        "el sintético no quedó con rotación en la metadata")
        mono = video_de_prueba(self.dir / "mono.mp4", canales=1)
        sinfs = video_de_prueba(self.dir / "sinfaststart.mp4", faststart=False)
        bajo = video_de_prueba(self.dir / "bajo.mp4", lufs=-24.0)

        casos = [("rotado", rotado, "rotación"), ("mono", mono, "estéreo"),
                 ("sinfaststart", sinfs, "faststart"), ("bajo", bajo, "sonoridad")]
        for nombre, video, control in casos:
            r, j, pista = self.invocar(video, "qa2_" + nombre + ".json")
            self.assertEqual(r.returncode, 1, f"{nombre}: {r.stdout}{r.stderr}")
            self.assertTrue(pista.is_file(), f"{nombre}: no escribió el JSON")
            c = self.control(j, control)
            self.assertIsNotNone(c, f"{nombre}: falta el control '{control}'")
            self.assertFalse(c["ok"], f"{nombre}: '{control}' salió en verde")
        # El rotado se ve 1080×1920 (correcto): solo falla la rotación de la metadata.
        _, j, _ = self.invocar(rotado, "qa2_rotado_dim.json")
        self.assertTrue(self.control(j, "dimensiones")["ok"], j)

    def test_3_sincronia_de_la_frase_clave(self):
        """La palabra de la FraseClave a ±0,15 s de cuando se dice: 5,44 s está dentro, 5,70 s
        no (y el detalle nombra la palabra)."""
        plan = self.escribir("plan3.json", {
            "formato": "reel", "video": {"duracion_s": 10.0},
            "capas": [{"componente": "FraseClave", "desde_s": 5.0, "hasta_s": 6.0,
                       "props": {"chica": [], "fuerte": [{"texto": "Cambia", "inicio_s": 5.40}],
                                 "salida_s": 6.0}}]})
        ok = self.escribir("cortes3_ok.json", cortes_de([palabra("cambia.", 5.44, 5.90)]))
        mal = self.escribir("cortes3_mal.json", cortes_de([palabra("cambia.", 5.70, 6.10)]))

        r, j, _ = self.invocar(self.video, "qa3_ok.json", plan=plan, cortes=ok)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertTrue(j["ok"], j)

        r, j, pista = self.invocar(self.video, "qa3_mal.json", plan=plan, cortes=mal)
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertTrue(pista.is_file())
        c = self.control(j, 'sincronía "Cambia"')
        self.assertIsNotNone(c, j)
        self.assertFalse(c["ok"], c)
        self.assertIn("Cambia", c["detalle"])

    def test_4_legibilidad_de_un_texto(self):
        """Un renglón de 8 palabras con un hablante de 2,5 palabras/s necesita 3,2 s: con 0,5 s
        en pantalla falla; con 4 s está bien."""
        cortes = self.escribir("cortes4.json", cortes_de(
            [palabra(f"p{i}", round(i * 0.4, 3), round(i * 0.4 + 0.4, 3)) for i in range(10)]))
        texto = "uno dos tres cuatro cinco seis siete ocho"

        def plan(aparece, hasta, nombre):
            return self.escribir(nombre, {
                "formato": "reel", "video": {"duracion_s": 10.0},
                "capas": [{"componente": "Lista", "desde_s": 0.0, "hasta_s": hasta,
                           "props": {"items": [{"texto": texto, "aparece_s": aparece}],
                                     "x0": 65, "y0": 270}}]})

        r, j, pista = self.invocar(self.video, "qa4_mal.json",
                                   plan=plan(3.0, 3.5, "plan4_mal.json"), cortes=cortes)
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertTrue(pista.is_file())
        c = self.control(j, f'legibilidad "{texto}"')
        self.assertIsNotNone(c, j)
        self.assertFalse(c["ok"], c)
        self.assertAlmostEqual(float(c["esperado"]), 3.2, delta=0.05, msg=json.dumps(c))
        self.assertLess(float(c["medido"]), 1.0, c)

        r, j, _ = self.invocar(self.video, "qa4_ok.json",
                               plan=plan(0.0, 4.0, "plan4_ok.json"), cortes=cortes)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertTrue(j["ok"], j)

    def test_5_palabra_en_pantalla_que_no_se_dice(self):
        """Una palabra de la FraseClave sin par en los cortes: falla con el detalle."""
        plan = self.escribir("plan5.json", {
            "formato": "reel", "video": {"duracion_s": 10.0},
            "capas": [{"componente": "FraseClave", "desde_s": 5.0, "hasta_s": 6.0,
                       "props": {"chica": [], "fuerte": [{"texto": "INVENTADA", "inicio_s": 5.40}],
                                 "salida_s": 6.0}}]})
        cortes = self.escribir("cortes5.json", cortes_de([palabra("cambia.", 5.44, 5.90)]))
        r, j, pista = self.invocar(self.video, "qa5.json", plan=plan, cortes=cortes)
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertTrue(pista.is_file())
        c = self.control(j, 'sincronía "INVENTADA"')
        self.assertIsNotNone(c, j)
        self.assertFalse(c["ok"], c)
        self.assertIn("no se dice", c["detalle"])

    def test_6_sin_plan_ni_cortes_el_tecnico_solo_corre(self):
        """Sin --plan ni --cortes solo se mide el archivo: no hay controles de plan y el
        JSON sale igual."""
        r, j, pista = self.invocar(self.video, "qa6.json")
        self.assertTrue(pista.is_file())
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        nombres = [c["nombre"] for c in j["controles"]]
        self.assertFalse(any(n.startswith('sincronía "') or n.startswith('legibilidad "')
                             for n in nombres), nombres)


if __name__ == "__main__":
    unittest.main()
