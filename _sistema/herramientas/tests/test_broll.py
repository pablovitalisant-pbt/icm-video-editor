"""Tests de broll.py (S-152, S-153, S-157, S-159): la revisión, el b-roll propio y el IA simulado.

Todo sintético: `visual-moments.json`, `cortes.json` y los clips se arman en una carpeta
temporal con FFmpeg `-f lavfi`. El b-roll IA se prueba en proceso, con la red de kie.ai
reemplazada por `unittest.mock` (S-153).
"""

import contextlib
import io
import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

RAIZ = Path(__file__).resolve().parents[1]
TOOL = RAIZ / "broll.py"
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))
import broll as herramienta  # noqa: E402  (necesita RAIZ en sys.path)
import kie  # noqa: E402
import ugc_real  # noqa: E402

DURACION = 38.0
ADELANTO = -0.1
PALABRAS = [("Pao", 0.0, 0.4), ("estrella", 3.0, 3.6), ("bracket", 5.4, 6.0)]


def cortes(duracion=DURACION):
    tramos, desde = [], 0.0
    while desde < duracion:
        hasta = min(desde + 8.0, duracion)
        tramos.append({"montaje_desde": desde, "montaje_hasta": hasta,
                       "corte_antes": "inicio" if desde == 0 else "corte",
                       "tramo": len(tramos) + 1})
        desde = hasta
    return {"segmentos": tramos,
            "palabras": [{"texto": t, "montaje_inicio": i, "montaje_fin": f}
                         for t, i, f in PALABRAS]}


def momento(n, desde, hasta, broll=None, grafico=None):
    m = {"n": n, "desde": desde, "hasta": hasta, "funcion": "BROLL"}
    if broll is not None:
        m["broll"] = broll
    if grafico is not None:
        m["grafico"] = grafico
    return m


def broll(tipo, que="algo", **extra):
    datos = {"tipo": tipo, "que": que}
    datos.update(extra)
    return datos


def b_ia_imagen(que="una mujer con un frasco", referencia=None, **extra):
    datos = {"tipo": "ia_imagen", "que": que}
    if referencia is not None:
        datos["referencia"] = str(referencia)
    datos.update(extra)
    return datos


def momentos(lista):
    return {"video": "demo", "adelanto": ADELANTO, "momentos": lista}


def caso(nombre="caso"):
    carpeta = Path(tempfile.mkdtemp(prefix="broll-")) / nombre
    carpeta.mkdir(parents=True, exist_ok=True)
    return carpeta


def escribir(ruta, datos):
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_text(json.dumps(datos, ensure_ascii=False), encoding="utf-8")


def leer(ruta):
    return json.loads(Path(ruta).read_text(encoding="utf-8"))


def correr(args):
    return subprocess.run([sys.executable, str(TOOL)] + [str(a) for a in args],
                          capture_output=True, text=True, encoding="utf-8", errors="replace")


def revisar(momentos_ruta, cortes_ruta, max_ia=5, max_propio="todos", formato="reel"):
    return correr(["--revisar", momentos_ruta, cortes_ruta, "--formato", formato,
                   "--max-ia", max_ia, "--max-propio", max_propio])


def normal(momentos_ruta, cortes_ruta, carpeta, max_ia=5, max_propio="todos",
           formato="reel", solo_propio=False):
    args = [momentos_ruta, cortes_ruta, carpeta, "--formato", formato,
            "--max-ia", max_ia, "--max-propio", max_propio]
    if solo_propio:
        args.append("--solo-propio")
    return correr(args)


def clip(destino, ancho=1280, alto=720, segundos=6.0, audio=True):
    destino = Path(destino)
    destino.parent.mkdir(parents=True, exist_ok=True)
    orden = ["ffmpeg", "-y", "-v", "error", "-f", "lavfi",
             "-i", f"testsrc2=size={ancho}x{alto}:rate=30"]
    if audio:
        orden += ["-f", "lavfi", "-i", "sine=frequency=440:sample_rate=48000"]
    orden += ["-t", str(segundos), "-c:v", "libx264", "-pix_fmt", "yuv420p"]
    if audio:
        orden += ["-c:a", "aac"]
    orden += [str(destino)]
    subprocess.run(orden, check=True, capture_output=True)
    return destino


def clip_rotado(destino, segundos=4.0):
    """Apaisado 640 × 360 con la mitad derecha blanca y `rotate 90` en la metadata.

    Al mostrarlo girado, la mitad de arriba queda blanca y la de abajo, negra.
    """
    destino = Path(destino)
    destino.parent.mkdir(parents=True, exist_ok=True)
    base = destino.with_name("base-rotada.mp4")
    subprocess.run(
        ["ffmpeg", "-y", "-v", "error", "-f", "lavfi",
         "-i", "color=black:size=640x360:rate=30",
         "-vf", "drawbox=x=320:y=0:w=320:h=360:color=white:t=fill",
         "-t", str(segundos), "-c:v", "libx264", "-pix_fmt", "yuv420p", str(base)],
        check=True, capture_output=True)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-display_rotation", "90",
                    "-i", str(base), "-c", "copy", str(destino)],
                   check=True, capture_output=True)
    return destino


def gris_arriba_abajo(ruta, t=1.0):
    """Promedio de gris de la mitad de arriba y de la de abajo de un cuadro."""
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(t), "-i", str(ruta),
                        "-frames:v", "1", "-vf", "scale=20:20",
                        "-f", "rawvideo", "-pix_fmt", "gray", "-"],
                       check=True, capture_output=True)
    datos = r.stdout
    if len(datos) != 400:
        raise AssertionError(f"no se pudo leer el cuadro ({len(datos)} bytes)")
    filas = [datos[i * 20:(i + 1) * 20] for i in range(20)]
    arriba = sum(sum(f) for f in filas[:10]) / 200
    abajo = sum(sum(f) for f in filas[10:]) / 200
    return arriba, abajo


def flujo(ruta):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0",
                        "-show_entries", "stream=width,height,codec_name,avg_frame_rate",
                        "-of", "json", str(ruta)],
                       capture_output=True, text=True, encoding="utf-8")
    return json.loads(r.stdout)["streams"][0]


def duracion(ruta):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                        "-of", "csv=p=0", str(ruta)],
                       capture_output=True, text=True, encoding="utf-8")
    return float(r.stdout.strip())


def tiene_audio(ruta):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a",
                        "-show_entries", "stream=index", "-of", "csv=p=0", str(ruta)],
                       capture_output=True, text=True, encoding="utf-8")
    return bool(r.stdout.strip())


def foto(destino, ancho=640, alto=960):
    """Una foto sintética: PNG de una sola imagen."""
    destino = Path(destino)
    destino.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi",
                    "-i", f"testsrc2=size={ancho}x{alto}:rate=1", "-frames:v", "1",
                    str(destino)], check=True, capture_output=True)
    return destino


def mp4_kie(destino, segundos=5.0, ancho=1280, alto=720):
    """El mp4 que devolvería kie.ai: 5 s, 1280 × 720, sin audio (sintético)."""
    destino = Path(destino)
    destino.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi",
                    "-i", f"testsrc2=size={ancho}x{alto}:rate=30",
                    "-t", str(segundos), "-c:v", "libx264", "-pix_fmt", "yuv420p",
                    str(destino)], check=True, capture_output=True)
    return destino


class KieFalso:
    """kie.ai simulado: apunta las tareas y devuelve lo que pide cada test."""

    def __init__(self, credits=55, estado="success", fail_msg="", credits_por=None,
                 sin_credits=False, al_esperar=None, credits_imagen=18):
        self.credits = credits
        self.credits_imagen = credits_imagen
        self.estado = estado
        self.fail_msg = fail_msg
        self.credits_por = credits_por or {}
        self.sin_credits = sin_credits
        self.al_esperar = al_esperar
        self.creadas = []          # (taskId, cuerpo)
        self.esperadas = []        # taskId
        self.bajadas = []          # (url, destino)
        self.subidas = []          # (ruta, carpeta)
        self.modelos = {}          # taskId -> modelo
        self.api_key_llamadas = 0
        self.no_crear = False
        self.no_esperar = False
        self.no_bajar = False

    def api_key(self, *args, **kwargs):
        self.api_key_llamadas += 1
        return "clave-falsa"

    def subir(self, ruta, carpeta, clave):
        self.subidas.append((str(ruta), carpeta))
        return f"https://kie.test/subido/{len(self.subidas)}"

    def crear(self, cuerpo, clave):
        if self.no_crear:
            raise AssertionError("createTask no se tenía que volver a llamar")
        tid = f"t{len(self.creadas) + 1}"
        self.creadas.append((tid, cuerpo))
        self.modelos[tid] = cuerpo.get("model")
        return tid

    def esperar(self, tid, clave):
        if self.no_esperar:
            raise AssertionError(f"no se tenía que esperar la tarea {tid}")
        self.esperadas.append(tid)
        if self.al_esperar:
            self.al_esperar(tid)
        if self.estado == "fail":
            return {"state": "fail", "failMsg": self.fail_msg or "fallo simulado"}
        datos = {"state": "success",
                 "resultJson": json.dumps({"resultUrls": [f"https://kie.test/{tid}.mp4"]})}
        if not self.sin_credits:
            por_defecto = (self.credits_imagen if self.modelos.get(tid) == kie.MODELO_IMAGEN
                           else self.credits)
            datos["creditsConsumed"] = self.credits_por.get(tid, por_defecto)
        return datos

    def bajar(self, url, destino):
        if self.no_bajar:
            raise AssertionError("no se tenía que bajar nada")
        self.bajadas.append((url, str(destino)))
        if Path(destino).suffix.lower() in (".png", ".jpg", ".jpeg", ".webp"):
            foto(destino, 720, 1280)
        else:
            mp4_kie(destino)


@contextlib.contextmanager
def sin_red(falso):
    """Reemplaza la red de kie.ai sin tocar kie.py."""
    with mock.patch.object(kie, "crear_tarea_cruda", side_effect=falso.crear), \
         mock.patch.object(kie, "esperar", side_effect=falso.esperar), \
         mock.patch.object(kie, "bajar", side_effect=falso.bajar), \
         mock.patch.object(kie, "subir", side_effect=falso.subir), \
         mock.patch.object(kie, "api_key", side_effect=falso.api_key):
        yield


def correr_en_proceso(args):
    """Corre la herramienta en este proceso (para que los mocks de kie.py valgan)."""
    texto = io.StringIO()
    with contextlib.redirect_stdout(texto), contextlib.redirect_stderr(texto):
        try:
            codigo = herramienta.main([str(a) for a in args])
        except SystemExit as exc:      # argparse sale por su cuenta con una opción inválida
            codigo = exc.code if isinstance(exc.code, int) else 2
    return codigo, texto.getvalue()


def guardar_tarea(carpeta, n, tid, momento=None, estimado=55):
    """Un `m<n>.tarea.json` de una corrida anterior."""
    escribir(Path(carpeta) / f"m{n}.tarea.json", {
        "taskId": tid, "momento": momento or n, "modelo": "kling-2.6/text-to-video",
        "prompt": "un prompt anterior", "duracion": 5, "costo_estimado": estimado,
        "hora": "2026-10-23T10:00:00"})


_RUN = subprocess.run          # el de verdad: FFmpeg y ffprobe siguen corriendo


class FlowFalso:
    """`node _sistema\\flow\\flow_imagen.mjs` simulado (S-159): apunta cada llamada y, con
    código 0, deja el PNG y su `.json` como la herramienta de verdad."""

    def __init__(self, codigo=0, paso="adjuntar", motivo="no apareció Upload media"):
        self.codigo = codigo
        self.paso = paso
        self.motivo = motivo
        self.llamadas = []         # la orden completa
        self.prompts = []          # el texto del --prompt-archivo al momento de la llamada

    def run(self, orden, *args, **kwargs):
        orden = [str(x) for x in orden] if isinstance(orden, (list, tuple)) else orden
        if not (isinstance(orden, list) and Path(orden[0]).stem.lower() == "node"):
            return _RUN(orden, *args, **kwargs)
        self.llamadas.append(orden)
        op = {orden[i]: orden[i + 1] for i in range(2, len(orden) - 1)
              if orden[i].startswith("--")}
        archivo = op.get("--prompt-archivo")
        self.prompts.append(Path(archivo).read_text(encoding="utf-8")
                            if archivo and Path(archivo).is_file() else None)
        salida = Path(op["--salida"])
        meta = Path(str(salida) + ".json")
        if self.codigo == 0:
            foto(salida, 768, 1376)
            escribir(meta, {"ok": True, "proyecto": f"proy-{len(self.llamadas)}",
                            "segundos": 60.8, "ancho": 768, "alto": 1376,
                            "respuesta_flow": None, "pasos": {"esperar": 40.1}})
            texto, error = f"OK {salida}\n", ""
        elif self.codigo == 2:
            texto, error = "", "SIN SESION: corre --login\n"
        else:
            escribir(meta, {"ok": False, "paso": self.paso, "motivo": self.motivo})
            texto, error = "", f"FALLA {self.paso}: {self.motivo}\n"
        if kwargs.get("text") or kwargs.get("encoding"):
            return subprocess.CompletedProcess(orden, self.codigo, texto, error)
        return subprocess.CompletedProcess(orden, self.codigo, texto.encode("utf-8"),
                                           error.encode("utf-8"))


@contextlib.contextmanager
def con_flow(falso):
    with mock.patch.object(subprocess, "run", side_effect=falso.run):
        yield


def orden_flow(ref, salida, n=1, k=1, aspecto="9:16"):
    """Lo que se espera después de `node <flow_imagen.mjs>`."""
    return ["--referencia", str(ref),
            "--prompt-archivo", str(Path(salida) / f"m{n}.img{k}.prompt.txt"),
            "--salida", str(Path(salida) / f"m{n}.img{k}.png"), "--aspecto", aspecto]


class Broll(unittest.TestCase):

    def test_1_revision_ok_con_un_propio_y_un_ia(self):
        c = caso()
        fuente = clip(c / "fuente.mp4")
        datos = momentos([
            momento(1, 0.0, 8.0, broll=broll(
                "ia", "una taza de café", prompt="a cup of coffee",
                desde={"palabra": "estrella", "desde_s": 0},
                hasta={"palabra": "bracket", "desde_s": 0})),
            momento(2, 8.0, 14.0, broll=broll(
                "propio", "una calle", archivo=str(fuente), desde=9.0, hasta=12.0,
                desde_s=0)),
        ])
        escribir(c / "momentos.json", datos)
        escribir(c / "cortes.json", cortes())
        r = revisar(c / "momentos.json", c / "cortes.json", max_ia=1)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("OK 1 ia (max 1), 1 propio", r.stdout)
        self.assertIn("m1 ia", r.stdout)
        self.assertIn("m2 propio", r.stdout)
        # ancla resuelta con el adelanto de −0,1 s: 3,0 → 2,9 y 5,4 → 5,3
        self.assertRegex(r.stdout, r"m1 ia 2[.,]9-5[.,]3")
        self.assertRegex(r.stdout, r"m2 propio 9[.,]0-12[.,]0")

    def test_2_revision_junta_los_errores(self):
        c = caso()
        fuente = clip(c / "fuente.mp4")
        no_existe = c / "no-esta" / "clip.mp4"
        datos = momentos([
            momento(1, 0.0, 8.0, broll=broll(
                "propio", "corto", archivo=str(fuente), desde=0.5, hasta=1.5)),
            momento(2, 8.0, 14.0, broll=broll("ia", "sin prompt", desde=9.0, hasta=11.0)),
            momento(3, 14.0, 20.0, broll=broll(
                "propio", "fantasma", archivo=str(no_existe), desde=15.0, hasta=17.0)),
            momento(4, 20.0, 26.0, broll=broll(
                "propio", "con gráfico", archivo=str(fuente), desde=21.0, hasta=23.0),
                grafico={"idea": "x", "funcion_grafico": "y", "golpes": []}),
            momento(5, 26.0, 32.0, broll=broll(
                "propio", "primero", archivo=str(fuente), desde=29.9, hasta=31.9)),
            momento(6, 32.0, 38.0, broll=broll(
                "propio", "segundo", archivo=str(fuente), desde=32.0, hasta=34.0)),
        ])
        escribir(c / "momentos.json", datos)
        escribir(c / "cortes.json", cortes())
        r = revisar(c / "momentos.json", c / "cortes.json", max_ia=10, max_propio=10)
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("1,5", r.stdout)
        self.assertIn("prompt", r.stdout)
        self.assertIn(str(no_existe), r.stdout)
        self.assertIn("a la vez", r.stdout)
        self.assertRegex(r.stdout, r"(se pisa|se pisan|a menos de 0[.,]3)")

    def test_3_topos_de_ia_y_propio(self):
        c = caso()
        dos_ia = momentos([
            momento(1, 0.0, 8.0, broll=broll("ia", "uno", prompt="one", desde=2.0,
                                             hasta=4.0)),
            momento(2, 8.0, 14.0, broll=broll("ia", "dos", prompt="two", desde=9.0,
                                              hasta=11.0)),
        ])
        escribir(c / "dos-ia.json", dos_ia)
        escribir(c / "cortes.json", cortes())
        r = revisar(c / "dos-ia.json", c / "cortes.json", max_ia=1)
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("2 b-roll IA, máximo 1", r.stdout)

        fuente = clip(c / "fuente.mp4")
        tres_propio = momentos([
            momento(1, 0.0, 8.0, broll=broll("propio", "a", archivo=str(fuente),
                                             desde=1.0, hasta=3.0)),
            momento(2, 8.0, 14.0, broll=broll("propio", "b", archivo=str(fuente),
                                              desde=9.0, hasta=11.0)),
            momento(3, 14.0, 20.0, broll=broll("propio", "c", archivo=str(fuente),
                                               desde=15.0, hasta=17.0)),
        ])
        escribir(c / "tres-propio.json", tres_propio)
        r = revisar(c / "tres-propio.json", c / "cortes.json", max_ia=0,
                    max_propio="todos")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("OK 0 ia", r.stdout)
        self.assertIn("3 propio", r.stdout)

    def test_4_clip_mas_corto_que_la_ventana(self):
        c = caso()
        fuente = clip(c / "fuente.mp4", segundos=2.0)
        datos = momentos([
            momento(1, 0.0, 8.0, broll=broll("propio", "corto", archivo=str(fuente),
                                             desde=2.0, hasta=5.0, desde_s=0)),
        ])
        escribir(c / "momentos.json", datos)
        escribir(c / "cortes.json", cortes())
        r = revisar(c / "momentos.json", c / "cortes.json")
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("el clip no alcanza", r.stdout)

    def test_5_modo_normal_propio_reel(self):
        c = caso("Vídeo ñandú 1")
        fuente = clip(c / "material" / "clip de calle.mp4")   # 1280 × 720, con audio
        datos = momentos([
            momento(3, 12.0, 15.0, broll=broll("propio", "una calle", archivo=str(fuente),
                                               desde=12.0, hasta=15.0, desde_s=1.0)),
        ])
        escribir(c / "momentos.json", datos)
        escribir(c / "cortes.json", cortes(20.0))
        salida = c / "broll"
        r = normal(c / "momentos.json", c / "cortes.json", salida, max_ia=0)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

        mp4 = salida / "m3.mp4"
        self.assertTrue(mp4.is_file(), r.stdout + r.stderr)
        v = flujo(mp4)
        self.assertEqual((v["width"], v["height"]), (1080, 1920))
        self.assertEqual(v["codec_name"], "h264")
        self.assertEqual(v["avg_frame_rate"], "30/1")
        self.assertFalse(tiene_audio(mp4), "el b-roll va sin audio")
        self.assertAlmostEqual(duracion(mp4), 3.0, delta=0.05)

        b = leer(salida / "broll.json")
        self.assertEqual(b["formato"], "reel")
        self.assertEqual(b["lienzo"], {"ancho": 1080, "alto": 1920, "fps": 30})
        self.assertEqual(b["max"], {"ia": 0, "propio": "todos"})
        self.assertEqual(b["gasto"], {"creditos": 0, "usd": 0.0, "sin_confirmar": False})
        self.assertEqual(b["fallos"], [])
        self.assertEqual(b["clips"], [{
            "momento": 3, "tipo": "propio", "que": "una calle",
            "desde_s": 12.0, "hasta_s": 15.0, "duracion_s": 3.0,
            "archivo": "broll/m3.mp4", "fuente": str(fuente), "creditos": 0}])

    def test_6_clip_con_rotacion(self):
        c = caso()
        fuente = clip_rotado(c / "vertical.mp4")
        datos = momentos([
            momento(1, 0.0, 8.0, broll=broll("propio", "vertical", archivo=str(fuente),
                                             desde=2.0, hasta=5.0, desde_s=0)),
        ])
        escribir(c / "momentos.json", datos)
        escribir(c / "cortes.json", cortes(12.0))
        r = normal(c / "momentos.json", c / "cortes.json", c / "broll", max_ia=0)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        mp4 = c / "broll" / "m1.mp4"
        v = flujo(mp4)
        self.assertEqual((v["width"], v["height"]), (1080, 1920))
        arriba, abajo = gris_arriba_abajo(mp4)
        self.assertGreater(arriba, 150, f"la imagen salió girada: arriba={arriba:.0f}")
        self.assertLess(abajo, 100, f"la imagen salió girada: abajo={abajo:.0f}")

    def test_7_idempotencia(self):
        c = caso()
        fuente = clip(c / "fuente.mp4")
        datos = momentos([
            momento(1, 0.0, 8.0, broll=broll("propio", "calle", archivo=str(fuente),
                                             desde=1.0, hasta=4.0, desde_s=0)),
        ])
        escribir(c / "momentos.json", datos)
        escribir(c / "cortes.json", cortes(12.0))
        salida = c / "broll"
        r1 = normal(c / "momentos.json", c / "cortes.json", salida, max_ia=0)
        self.assertEqual(r1.returncode, 0, r1.stdout + r1.stderr)
        mp4 = salida / "m1.mp4"
        json1 = (salida / "broll.json").read_bytes()
        mtime1 = mp4.stat().st_mtime_ns

        r2 = normal(c / "momentos.json", c / "cortes.json", salida, max_ia=0)
        self.assertEqual(r2.returncode, 0, r2.stdout + r2.stderr)
        self.assertEqual(mp4.stat().st_mtime_ns, mtime1, "no se rehace el clip que ya está")
        self.assertEqual((salida / "broll.json").read_bytes(), json1)

    def test_8_ia_dos_momentos_todo_bien(self):
        c = caso()
        datos = momentos([
            momento(1, 0.0, 8.0, broll=broll("ia", "una taza", prompt="a cup of coffee",
                                             desde=2.0, hasta=4.0)),
            momento(2, 8.0, 14.0, broll=broll("ia", "una calle", prompt="a street",
                                              desde=9.0, hasta=11.0)),
        ])
        escribir(c / "momentos.json", datos)
        escribir(c / "cortes.json", cortes())
        salida = c / "broll"
        falso = KieFalso()
        with sin_red(falso):
            codigo, texto = correr_en_proceso(
                [c / "momentos.json", c / "cortes.json", salida,
                 "--formato", "reel", "--max-ia", 2])
        self.assertEqual(codigo, 0, texto)
        # el cuerpo que se manda es el de kie.py: texto a video, 9:16, 5 s
        self.assertEqual([cuerpo for _, cuerpo in falso.creadas], [
            kie.cuerpo_t2v("a cup of coffee", "9:16", 5),
            kie.cuerpo_t2v("a street", "9:16", 5)])
        for n, dur in ((1, 2.0), (2, 2.0)):
            mp4 = salida / f"m{n}.mp4"
            self.assertTrue(mp4.is_file(), texto)
            v = flujo(mp4)
            self.assertEqual((v["width"], v["height"]), (1080, 1920))
            self.assertEqual(v["codec_name"], "h264")
            self.assertFalse(tiene_audio(mp4), "el b-roll va sin audio")
            self.assertAlmostEqual(duracion(mp4), dur, delta=0.05)
        b = leer(salida / "broll.json")
        self.assertEqual(b["fallos"], [])
        self.assertEqual(len(b["clips"]), 2)
        self.assertEqual(b["gasto"], {"creditos": 110, "usd": 0.55, "sin_confirmar": False})
        por_momento = {x["momento"]: x for x in b["clips"]}
        for n, tid in ((1, "t1"), (2, "t2")):
            self.assertEqual(por_momento[n]["tipo"], "ia")
            self.assertEqual(por_momento[n]["creditos"], 55)
            self.assertEqual(por_momento[n]["taskId"], tid)
            self.assertNotIn("costo_sin_confirmar", por_momento[n])
            tarea = leer(salida / f"m{n}.tarea.json")
            self.assertEqual(tarea["taskId"], tid)
            self.assertEqual(tarea["momento"], n)
            self.assertEqual(tarea["modelo"], "kling-2.6/text-to-video")
            self.assertEqual(tarea["costo_estimado"], 55)
            self.assertEqual(tarea["duracion"], 5)
            self.assertTrue(tarea["prompt"])
        self.assertRegex(texto, r"0[.,]55")

    def test_9_ia_taskid_en_disco_antes_de_esperar(self):
        c = caso()
        datos = momentos([
            momento(1, 0.0, 8.0, broll=broll("ia", "uno", prompt="one",
                                             desde=2.0, hasta=4.0)),
            momento(2, 8.0, 14.0, broll=broll("ia", "dos", prompt="two",
                                              desde=9.0, hasta=11.0)),
        ])
        escribir(c / "momentos.json", datos)
        escribir(c / "cortes.json", cortes())
        salida = c / "broll"
        vistas = []

        def al_esperar(tid):
            vistas.append(tid)
            for n in (1, 2):
                self.assertTrue((salida / f"m{n}.tarea.json").is_file(),
                                f"m{n}.tarea.json todavía no está en disco al esperar {tid}")

        falso = KieFalso(al_esperar=al_esperar)
        with sin_red(falso):
            codigo, texto = correr_en_proceso(
                [c / "momentos.json", c / "cortes.json", salida, "--max-ia", 2])
        self.assertEqual(codigo, 0, texto)
        self.assertEqual(len(vistas), 2)

    def test_10_ia_tope_no_lanza_el_segundo(self):
        c = caso()
        datos = momentos([
            momento(1, 0.0, 8.0, broll=broll("ia", "uno", prompt="one",
                                             desde=2.0, hasta=4.0)),
            momento(2, 8.0, 14.0, broll=broll("ia", "dos", prompt="two",
                                              desde=9.0, hasta=11.0)),
        ])
        escribir(c / "momentos.json", datos)
        escribir(c / "cortes.json", cortes())
        salida = c / "broll"
        falso = KieFalso()
        with sin_red(falso):
            codigo, texto = correr_en_proceso(
                [c / "momentos.json", c / "cortes.json", salida, "--max-ia", 2,
                 "--tope-creditos", 60])
        self.assertEqual(codigo, 3, texto)
        self.assertEqual(len(falso.creadas), 1, "se lanzó más de una tarea con tope 60")
        b = leer(salida / "broll.json")
        self.assertEqual([x["momento"] for x in b["clips"]], [1])
        fallo = next(f for f in b["fallos"] if f["momento"] == 2)
        self.assertIn("tope", fallo["motivo"])
        self.assertIn("60", fallo["motivo"])
        self.assertEqual(b["gasto"]["creditos"], 55)
        self.assertTrue((salida / "m1.mp4").is_file())
        self.assertFalse((salida / "m2.mp4").exists())

    def test_11_ia_sin_credits_consumed_marca_estimado(self):
        c = caso()
        datos = momentos([
            momento(1, 0.0, 8.0, broll=broll("ia", "una taza", prompt="a cup",
                                             desde=2.0, hasta=4.0)),
        ])
        escribir(c / "momentos.json", datos)
        escribir(c / "cortes.json", cortes(12.0))
        salida = c / "broll"
        falso = KieFalso(sin_credits=True)
        with sin_red(falso):
            codigo, texto = correr_en_proceso(
                [c / "momentos.json", c / "cortes.json", salida, "--max-ia", 1])
        self.assertEqual(codigo, 0, texto)
        b = leer(salida / "broll.json")
        clip = b["clips"][0]
        self.assertEqual(clip["creditos"], 55)
        self.assertTrue(clip["costo_sin_confirmar"])
        self.assertEqual(b["gasto"]["creditos"], 55)
        self.assertAlmostEqual(b["gasto"]["usd"], 0.275, places=6)
        self.assertTrue(b["gasto"]["sin_confirmar"])
        self.assertTrue(leer(salida / "m1.tarea.json")["costo_sin_confirmar"])

    def test_12_ia_real_mayor_que_el_estimado_no_lanza_mas(self):
        c = caso()
        datos = momentos([
            momento(1, 0.0, 8.0, broll=broll("ia", "uno", prompt="one",
                                             desde=2.0, hasta=4.0)),
            momento(2, 8.0, 14.0, broll=broll("ia", "dos", prompt="two",
                                              desde=9.0, hasta=11.0)),
        ])
        escribir(c / "momentos.json", datos)
        escribir(c / "cortes.json", cortes())
        salida = c / "broll"
        guardar_tarea(salida, 1, "t-previa")   # la primera ya cobrada, resuelta en disco
        falso = KieFalso(credits_por={"t-previa": 70})
        falso.no_crear = True
        with sin_red(falso):
            codigo, texto = correr_en_proceso(
                [c / "momentos.json", c / "cortes.json", salida, "--max-ia", 2,
                 "--tope-creditos", 200])
        self.assertEqual(codigo, 3, texto)
        self.assertIn("AVISO costo real 70 > estimado 55 en m1", texto)
        b = leer(salida / "broll.json")
        self.assertEqual({x["momento"]: x["creditos"] for x in b["clips"]}, {1: 70})
        self.assertIn(2, [f["momento"] for f in b["fallos"]])
        self.assertEqual(b["gasto"]["creditos"], 70)
        self.assertTrue((salida / "m1.mp4").is_file())
        self.assertFalse((salida / "m2.mp4").exists())

    def test_13_ia_tarea_fallida_no_se_relanza(self):
        c = caso()
        datos = momentos([
            momento(1, 0.0, 8.0, broll=broll("ia", "una taza", prompt="a cup",
                                             desde=2.0, hasta=4.0)),
        ])
        escribir(c / "momentos.json", datos)
        escribir(c / "cortes.json", cortes(12.0))
        salida = c / "broll"
        falso = KieFalso(estado="fail", fail_msg="contenido rechazado")
        with sin_red(falso):
            codigo1, texto1 = correr_en_proceso(
                [c / "momentos.json", c / "cortes.json", salida, "--max-ia", 1])
        self.assertEqual(codigo1, 3, texto1)
        self.assertEqual(len(falso.creadas), 1)
        b = leer(salida / "broll.json")
        fallo = b["fallos"][0]
        self.assertEqual(fallo["momento"], 1)
        self.assertIn("contenido rechazado", fallo["motivo"])
        self.assertIn("no se relanza sola", fallo["motivo"])
        self.assertEqual(b["gasto"]["creditos"], 55)
        self.assertFalse((salida / "m1.mp4").exists())
        self.assertTrue((salida / "m1.tarea.json").is_file())

        falso.no_crear = True
        with sin_red(falso):
            codigo2, texto2 = correr_en_proceso(
                [c / "momentos.json", c / "cortes.json", salida, "--max-ia", 1])
        self.assertEqual(codigo2, 3, texto2)
        self.assertEqual(len(falso.creadas), 1, "se volvió a crear la tarea fallida")
        self.assertIn("contenido rechazado", texto2)

    def test_14_ia_segunda_corrida_no_cobra_ni_cambia_broll_json(self):
        c = caso()
        datos = momentos([
            momento(1, 0.0, 8.0, broll=broll("ia", "una taza", prompt="a cup",
                                             desde=2.0, hasta=4.0)),
        ])
        escribir(c / "momentos.json", datos)
        escribir(c / "cortes.json", cortes(12.0))
        salida = c / "broll"
        falso = KieFalso()
        with sin_red(falso):
            codigo1, texto1 = correr_en_proceso(
                [c / "momentos.json", c / "cortes.json", salida, "--max-ia", 1])
        self.assertEqual(codigo1, 0, texto1)
        bytes1 = (salida / "broll.json").read_bytes()

        falso.no_crear = True
        falso.no_esperar = True
        falso.no_bajar = True
        with sin_red(falso):
            codigo2, texto2 = correr_en_proceso(
                [c / "momentos.json", c / "cortes.json", salida, "--max-ia", 1])
        self.assertEqual(codigo2, 0, texto2)
        self.assertEqual((salida / "broll.json").read_bytes(), bytes1)

    def test_15_ia_recupera_tarea_ya_creada(self):
        c = caso()
        datos = momentos([
            momento(1, 0.0, 8.0, broll=broll("ia", "una taza", prompt="a cup",
                                             desde=2.0, hasta=4.0)),
        ])
        escribir(c / "momentos.json", datos)
        escribir(c / "cortes.json", cortes(12.0))
        salida = c / "broll"
        guardar_tarea(salida, 1, "t-previa")
        falso = KieFalso()
        falso.no_crear = True
        with sin_red(falso):
            codigo, texto = correr_en_proceso(
                [c / "momentos.json", c / "cortes.json", salida, "--max-ia", 1])
        self.assertEqual(codigo, 0, texto)
        self.assertEqual(falso.esperadas, ["t-previa"])
        self.assertTrue((salida / "m1.mp4").is_file())
        b = leer(salida / "broll.json")
        self.assertEqual(b["clips"][0]["taskId"], "t-previa")
        self.assertEqual(b["clips"][0]["creditos"], 55)

    def test_16_sin_momentos_ia_no_lee_la_clave(self):
        c = caso()
        escribir(c / "momentos.json", momentos([momento(1, 0.0, 8.0),
                                                momento(2, 8.0, 12.0)]))
        escribir(c / "cortes.json", cortes(12.0))
        falso = KieFalso()
        with sin_red(falso):
            codigo, texto = correr_en_proceso(
                [c / "momentos.json", c / "cortes.json", c / "broll", "--max-ia", 0])
        self.assertEqual(codigo, 0, texto)
        self.assertEqual(falso.api_key_llamadas, 0, "se leyó la clave sin b-roll IA")

    def test_17_solo_propio_salta_los_ia(self):
        c = caso()
        datos = momentos([
            momento(1, 0.0, 8.0, broll=broll("ia", "una taza", prompt="a cup",
                                             desde=2.0, hasta=4.0)),
        ])
        escribir(c / "momentos.json", datos)
        escribir(c / "cortes.json", cortes(12.0))
        salida = c / "broll-solo-propio"
        falso = KieFalso()
        with sin_red(falso):
            codigo, texto = correr_en_proceso(
                [c / "momentos.json", c / "cortes.json", salida, "--max-ia", 1,
                 "--solo-propio"])
        self.assertEqual(codigo, 0, texto)
        self.assertEqual(falso.api_key_llamadas, 0)
        self.assertEqual(falso.creadas, [])
        b = leer(salida / "broll.json")
        self.assertEqual(b["clips"], [])
        self.assertEqual(b["fallos"], [])

    def test_18_json_roto(self):
        c = caso()
        (c / "roto.json").write_text("{ esto no es json", encoding="utf-8")
        escribir(c / "cortes.json", cortes())
        r = revisar(c / "roto.json", c / "cortes.json")
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn("roto.json", r.stdout + r.stderr)

        escribir(c / "momentos.json", momentos([]))
        r2 = revisar(c / "momentos.json", c / "no-existe.json")
        self.assertEqual(r2.returncode, 2, r2.stdout + r2.stderr)

    def test_19_sin_momentos_con_broll(self):
        c = caso()
        escribir(c / "momentos.json", momentos([momento(1, 0.0, 8.0),
                                                momento(2, 8.0, 12.0)]))
        escribir(c / "cortes.json", cortes(12.0))
        r = revisar(c / "momentos.json", c / "cortes.json", max_ia=0, max_propio=0)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("OK 0 ia (max 0), 0 propio", r.stdout)

        salida = c / "broll"
        r2 = normal(c / "momentos.json", c / "cortes.json", salida, max_ia=0, max_propio=0)
        self.assertEqual(r2.returncode, 0, r2.stdout + r2.stderr)
        b = leer(salida / "broll.json")
        self.assertEqual(b["clips"], [])
        self.assertEqual(b["fallos"], [])


    # --- ia_imagen (A-051, S-157) ---

    def test_20_revision_ia_imagen_junta_los_errores_y_cuenta_para_el_maximo(self):
        c = caso("revisión ñ")
        foto_real = foto(c / "fotos" / "foto real.png")
        no_imagen = c / "referencia.txt"
        no_imagen.write_text("no es una foto", encoding="utf-8")
        datos = momentos([
            momento(1, 0.0, 8.0, broll={
                "tipo": "ia_imagen", "que": "sin foto", "desde": 2.0, "hasta": 4.0,
                "prompt": "the camera pushes in"}),
            momento(2, 8.0, 14.0, broll={
                "tipo": "ia_imagen", "que": "txt", "desde": 9.0, "hasta": 11.0,
                "referencia": str(no_imagen), "prompt": "the camera pushes in"}),
            momento(3, 14.0, 20.0, broll={
                "tipo": "ia_imagen", "que": "largo", "desde": 15.0, "hasta": 17.0,
                "referencia": str(foto_real), "cambios": "x" * 601,
                "prompt": "the camera pushes in"}),
        ])
        escribir(c / "momentos.json", datos)
        escribir(c / "cortes.json", cortes(24.0))
        r = revisar(c / "momentos.json", c / "cortes.json", max_ia=5)
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("ERRORES: 3", r.stdout)
        self.assertIn("m1", r.stdout)
        self.assertIn("referencia", r.stdout)
        self.assertIn(str(no_imagen), r.stdout)
        self.assertIn("600", r.stdout)
        self.assertNotIn("prompt", r.stdout)

        # ia + ia_imagen: cuentan juntos para --max-ia y se nombran en el OK
        datos = momentos([
            momento(1, 0.0, 8.0, broll=broll("ia", "uno", prompt="one",
                                             desde=2.0, hasta=4.0)),
            momento(2, 8.0, 14.0, broll=b_ia_imagen(
                "una mujer con un frasco", foto_real, desde=9.0, hasta=11.0,
                prompt="she smiles and the camera pushes in")),
        ])
        escribir(c / "momentos.json", datos)
        escribir(c / "cortes.json", cortes())
        r2 = revisar(c / "momentos.json", c / "cortes.json", max_ia=1)
        self.assertEqual(r2.returncode, 1, r2.stdout + r2.stderr)
        self.assertIn("2 b-roll IA, máximo 1", r2.stdout)

        r3 = revisar(c / "momentos.json", c / "cortes.json", max_ia=2)
        self.assertEqual(r3.returncode, 0, r3.stdout + r3.stderr)
        self.assertIn("OK 2 ia (max 2), 0 propio", r3.stdout)
        self.assertRegex(r3.stdout, r"m2 ia_imagen 9\.0-11\.0 s \(2\.0 s\)")

    def test_21_imagenes_hace_la_imagen_comparacion_y_para(self):
        c = caso("Vídeo ñandú ia")
        ref = foto(c / "fotos de Pao" / "foto real.png", 640, 960)
        cambios = "remove the small logo on the shirt"
        prompt = "she smiles and the camera pushes in"
        datos = momentos([
            momento(1, 0.0, 8.0, broll=b_ia_imagen(
                "una mujer con un frasco", ref, desde=2.0, hasta=4.0,
                cambios=cambios, prompt=prompt)),
        ])
        escribir(c / "momentos.json", datos)
        escribir(c / "cortes.json", cortes())
        salida = c / "broll"
        vistas = []

        def al_esperar(tid):
            vistas.append(tid)
            self.assertTrue((salida / "m1.img1.tarea.json").is_file(),
                            "m1.img1.tarea.json todavía no está en disco al esperar")

        falso = KieFalso(al_esperar=al_esperar)
        with sin_red(falso):
            codigo, texto = correr_en_proceso(
                [c / "momentos.json", c / "cortes.json", salida,
                 "--max-ia", 1, "--imagenes", "--motor-imagen", "kie"])
        self.assertEqual(codigo, 0, texto)
        self.assertEqual(len(vistas), 1)
        self.assertEqual(falso.subidas, [(str(ref), "icm-video-editor/Vídeo ñandú ia")])
        self.assertEqual([cuerpo for _, cuerpo in falso.creadas], [
            kie.cuerpo_imagen(ugc_real.prompt_imagen(cambios), "https://kie.test/subido/1",
                              "9:16")])
        self.assertTrue(all(cuerpo["model"] != kie.MODELO_I2V
                            for _, cuerpo in falso.creadas), "no se anima en --imagenes")

        self.assertTrue((salida / "m1.img1.png").is_file())
        comparacion = salida / "m1.img1-comparacion.jpg"
        self.assertTrue(comparacion.is_file())
        self.assertEqual(flujo(comparacion)["height"], 720,
                         "cada foto de la comparación va a 720 px de alto")

        im = leer(salida / "imagenes.json")
        self.assertIn("REVISAR", texto)
        self.assertIn(str(salida / "imagenes.json"), texto)
        self.assertEqual(len(im["imagenes"]), 1)
        entrada = im["imagenes"][0]
        self.assertEqual(entrada["momento"], 1)
        self.assertEqual(entrada["referencia"], str(ref))
        self.assertIsNone(entrada["elegida"])
        self.assertEqual(len(entrada["intentos"]), 1)
        intento = entrada["intentos"][0]
        self.assertEqual(intento["k"], 1)
        self.assertEqual(intento["archivo"], "m1.img1.png")
        self.assertEqual(intento["comparacion"], "m1.img1-comparacion.jpg")
        self.assertEqual(intento["creditos"], 18)
        self.assertFalse(intento["costo_sin_confirmar"])
        self.assertEqual(intento["taskId"], "t1")
        tarea = leer(salida / "m1.img1.tarea.json")
        self.assertEqual(tarea["taskId"], "t1")
        self.assertEqual(tarea["modelo"], kie.MODELO_IMAGEN)

    def test_22_imagenes_segunda_corrida_no_crea_tarea(self):
        c = caso()
        ref = foto(c / "fotos" / "foto.png")
        datos = momentos([
            momento(1, 0.0, 8.0, broll=b_ia_imagen("una mujer", ref, desde=2.0,
                                                   hasta=4.0, prompt="she smiles")),
        ])
        escribir(c / "momentos.json", datos)
        escribir(c / "cortes.json", cortes())
        salida = c / "broll"
        with sin_red(KieFalso()):
            codigo, texto = correr_en_proceso(
                [c / "momentos.json", c / "cortes.json", salida,
                 "--max-ia", 1, "--imagenes", "--motor-imagen", "kie"])
        self.assertEqual(codigo, 0, texto)
        antes = (salida / "imagenes.json").read_bytes()

        falso = KieFalso()
        falso.no_crear = True
        with sin_red(falso):
            codigo2, texto2 = correr_en_proceso(
                [c / "momentos.json", c / "cortes.json", salida,
                 "--max-ia", 1, "--imagenes", "--motor-imagen", "kie"])
        self.assertEqual(codigo2, 0, texto2)
        self.assertEqual(falso.creadas, [])
        self.assertEqual(falso.subidas, [])
        self.assertEqual((salida / "imagenes.json").read_bytes(), antes)

    def test_23_regenerar_parte_de_la_referencia_y_corta_en_tres(self):
        c = caso("Vídeo ñandú ia")
        ref = foto(c / "fotos" / "foto.png")
        datos = momentos([
            momento(1, 0.0, 8.0, broll=b_ia_imagen("una mujer", ref, desde=2.0,
                                                   hasta=4.0, prompt="she smiles")),
        ])
        escribir(c / "momentos.json", datos)
        escribir(c / "cortes.json", cortes())
        salida = c / "broll"
        for esperado in (1, 2, 3):
            falso = KieFalso()
            with sin_red(falso):
                if esperado == 1:
                    codigo, texto = correr_en_proceso(
                        [c / "momentos.json", c / "cortes.json", salida,
                         "--max-ia", 1, "--imagenes", "--motor-imagen", "kie"])
                else:
                    codigo, texto = correr_en_proceso(
                        [c / "momentos.json", c / "cortes.json", salida,
                         "--max-ia", 1, "--regenerar", "1", "--motor-imagen", "kie"])
            self.assertEqual(codigo, 0, texto)
            self.assertEqual(falso.subidas, [(str(ref), "icm-video-editor/Vídeo ñandú ia")],
                             "se parte siempre de la foto real, nunca de la generada")
            im = leer(salida / "imagenes.json")
            intentos = im["imagenes"][0]["intentos"]
            self.assertEqual([i["k"] for i in intentos], list(range(1, esperado + 1)))
            self.assertTrue((salida / f"m1.img{esperado}.png").is_file())

        falso = KieFalso()
        with sin_red(falso):
            codigo, texto = correr_en_proceso(
                [c / "momentos.json", c / "cortes.json", salida,
                 "--max-ia", 1, "--regenerar", "1", "--motor-imagen", "kie"])
        self.assertEqual(codigo, 1, texto)
        self.assertIn("m1: ya tiene 3 intentos", texto)
        self.assertEqual(falso.creadas, [])
        self.assertEqual(falso.subidas, [])

    def test_24_normal_sin_elegida_no_anima(self):
        c = caso()
        ref = foto(c / "fotos" / "foto.png")
        datos = momentos([
            momento(1, 0.0, 8.0, broll=b_ia_imagen("una mujer", ref, desde=2.0,
                                                   hasta=4.0, prompt="she smiles")),
        ])
        escribir(c / "momentos.json", datos)
        escribir(c / "cortes.json", cortes())
        salida = c / "broll"
        foto(salida / "m1.img1.png")
        escribir(salida / "imagenes.json", {"imagenes": [
            {"momento": 1, "referencia": str(ref), "elegida": None, "intentos": [
                {"k": 1, "archivo": "m1.img1.png", "comparacion": "m1.img1-comparacion.jpg",
                 "creditos": 18, "costo_sin_confirmar": False, "taskId": "ti1"}]}]})

        falso = KieFalso()
        with sin_red(falso):
            codigo, texto = correr_en_proceso(
                [c / "momentos.json", c / "cortes.json", salida, "--max-ia", 1])
        self.assertEqual(codigo, 3, texto)
        self.assertEqual(falso.creadas, [], "no se lanza una tarea de video sin elegida")
        self.assertEqual(falso.subidas, [])
        b = leer(salida / "broll.json")
        self.assertEqual([c["momento"] for c in b["clips"]], [])
        fallo = b["fallos"][0]
        self.assertEqual(fallo["momento"], 1)
        self.assertIn("imagen sin elegir", fallo["motivo"])
        self.assertIn("imagenes.json", fallo["motivo"])

    def test_25_normal_anima_la_elegida_y_suma_los_intentos(self):
        c = caso("Vídeo ñandú ia")
        ref = foto(c / "fotos" / "foto.png")
        prompt = "she smiles and the camera pushes in"
        datos = momentos([
            momento(1, 0.0, 8.0, broll=b_ia_imagen(
                "una mujer con un frasco", ref, desde=2.0, hasta=4.0, prompt=prompt)),
        ])
        escribir(c / "momentos.json", datos)
        escribir(c / "cortes.json", cortes())
        salida = c / "broll"
        foto(salida / "m1.img1.png")
        foto(salida / "m1.img2.png")
        escribir(salida / "imagenes.json", {"imagenes": [
            {"momento": 1, "referencia": str(ref), "elegida": 2, "intentos": [
                {"k": 1, "archivo": "m1.img1.png",
                 "comparacion": "m1.img1-comparacion.jpg", "creditos": 18,
                 "costo_sin_confirmar": False, "taskId": "ti1"},
                {"k": 2, "archivo": "m1.img2.png",
                 "comparacion": "m1.img2-comparacion.jpg", "creditos": 18,
                 "costo_sin_confirmar": False, "taskId": "ti2"}]}]})
        vistas = []

        def al_esperar(tid):
            vistas.append(tid)
            self.assertTrue((salida / "m1.tarea.json").is_file(),
                            "m1.tarea.json todavía no está en disco al esperar")

        falso = KieFalso(al_esperar=al_esperar)
        with sin_red(falso):
            codigo, texto = correr_en_proceso(
                [c / "momentos.json", c / "cortes.json", salida, "--max-ia", 1,
                 "--motor-imagen", "kie"])
        self.assertEqual(codigo, 0, texto)
        self.assertEqual(len(vistas), 1)
        self.assertEqual(falso.subidas, [(str(salida / "m1.img2.png"),
                                          "icm-video-editor/Vídeo ñandú ia")])
        self.assertEqual([cuerpo for _, cuerpo in falso.creadas], [
            kie.cuerpo_i2v(prompt, "https://kie.test/subido/1", 5)])

        mp4 = salida / "m1.mp4"
        self.assertTrue(mp4.is_file())
        v = flujo(mp4)
        self.assertEqual((v["width"], v["height"]), (1080, 1920))
        self.assertFalse(tiene_audio(mp4))
        self.assertAlmostEqual(duracion(mp4), 2.0, delta=0.05)

        b = leer(salida / "broll.json")
        self.assertEqual(b["fallos"], [])
        clip = b["clips"][0]
        self.assertEqual(clip["tipo"], "ia_imagen")
        self.assertEqual(clip["fuente"], str(ref))
        self.assertEqual(clip["imagen"], "m1.img2.png")
        self.assertEqual(clip["creditos"], 18 + 18 + 55)
        self.assertNotIn("costo_sin_confirmar", clip)
        self.assertEqual(b["gasto"]["creditos"], 18 + 18 + 55)

    def test_26_ia_imagen_tope_menor_que_el_estimado_no_lanza_nada(self):
        c = caso()
        ref = foto(c / "fotos" / "foto.png")
        datos = momentos([
            momento(1, 0.0, 8.0, broll=b_ia_imagen("una mujer", ref, desde=2.0,
                                                   hasta=4.0, prompt="she smiles")),
        ])
        escribir(c / "momentos.json", datos)
        escribir(c / "cortes.json", cortes())
        salida = c / "broll"
        falso = KieFalso()
        with sin_red(falso):
            codigo, texto = correr_en_proceso(
                [c / "momentos.json", c / "cortes.json", salida,
                 "--max-ia", 1, "--imagenes", "--tope-creditos", 100,
                 "--motor-imagen", "kie"])
        self.assertEqual(codigo, 3, texto)
        self.assertEqual(falso.creadas, [], "se lanzó una tarea con tope 100 y estimado 109")
        self.assertEqual(falso.subidas, [])
        im = leer(salida / "imagenes.json")
        fallo = im["fallos"][0]
        self.assertEqual(fallo["momento"], 1)
        self.assertIn("tope", fallo["motivo"])
        self.assertIn("109", fallo["motivo"])
        self.assertIn("100", fallo["motivo"])
        self.assertIn("FALLOS", texto)

    def test_27_elegida_puesta_a_mano_no_se_pisa(self):
        c = caso()
        ref = foto(c / "fotos" / "foto.png")
        datos = momentos([
            momento(1, 0.0, 8.0, broll=b_ia_imagen("una mujer", ref, desde=2.0,
                                                   hasta=4.0, prompt="she smiles")),
        ])
        escribir(c / "momentos.json", datos)
        escribir(c / "cortes.json", cortes())
        salida = c / "broll"
        foto(salida / "m1.img1.png")
        escribir(salida / "imagenes.json", {"imagenes": [
            {"momento": 1, "referencia": str(ref), "elegida": 2, "intentos": [
                {"k": 1, "archivo": "m1.img1.png",
                 "comparacion": "m1.img1-comparacion.jpg", "creditos": 18,
                 "costo_sin_confirmar": False, "taskId": "ti1"}]}]})

        falso = KieFalso()
        falso.no_crear = True
        with sin_red(falso):
            codigo, texto = correr_en_proceso(
                [c / "momentos.json", c / "cortes.json", salida,
                 "--max-ia", 1, "--imagenes", "--motor-imagen", "kie"])
        self.assertEqual(codigo, 0, texto)
        self.assertEqual(falso.creadas, [])
        self.assertEqual(falso.subidas, [])
        im = leer(salida / "imagenes.json")
        self.assertEqual(im["imagenes"][0]["elegida"], 2)
        self.assertEqual([i["k"] for i in im["imagenes"][0]["intentos"]], [1])

    # --- Google Flow para la imagen de ia_imagen (S-159) ---

    def assertOrdenFlow(self, orden, esperado):
        self.assertEqual(Path(orden[0]).stem.lower(), "node", orden)
        self.assertEqual(Path(orden[1]).parts[-3:], ("_sistema", "flow", "flow_imagen.mjs"),
                         orden)
        self.assertEqual(orden[2:], esperado)

    def un_ia_imagen(self, nombre, n_momentos=1, **extra):
        c = caso(nombre)
        ref = foto(c / "fotos de Pao" / "foto real.png", 640, 960)
        lista = []
        for i in range(n_momentos):
            lista.append(momento(i + 1, 8.0 * i, 8.0 * i + 8.0, broll=b_ia_imagen(
                "una mano con un vaso", ref, desde=8.0 * i + 2.0, hasta=8.0 * i + 4.0,
                prompt="the hand lifts the glass", **extra)))
        escribir(c / "momentos.json", momentos(lista))
        escribir(c / "cortes.json", cortes())
        return c, ref, c / "broll"

    def test_28_imagenes_con_flow_llama_a_node_y_no_a_kie(self):
        cambios = "make the glass a little fuller"
        c, ref, salida = self.un_ia_imagen("Vídeo ñandú flow", cambios=cambios,
                                           persona="parte")
        kief, flow = KieFalso(), FlowFalso()
        kief.no_crear = kief.no_esperar = kief.no_bajar = True
        with sin_red(kief), con_flow(flow):
            codigo, texto = correr_en_proceso(
                [c / "momentos.json", c / "cortes.json", salida, "--max-ia", 1, "--imagenes"])
        self.assertEqual(codigo, 0, texto)
        self.assertEqual(len(flow.llamadas), 1, texto)
        self.assertOrdenFlow(flow.llamadas[0], orden_flow(ref, salida))
        self.assertEqual(flow.prompts, [ugc_real.prompt_imagen(cambios, "parte")])
        self.assertEqual((salida / "m1.img1.prompt.txt").read_text(encoding="utf-8"),
                         ugc_real.prompt_imagen(cambios, "parte"))
        self.assertEqual(kief.subidas, [])
        self.assertEqual(kief.creadas, [])
        self.assertEqual(kief.api_key_llamadas, 0, "con flow no se lee la clave de kie.ai")
        self.assertFalse((salida / "m1.img1.tarea.json").exists())

        comparacion = salida / "m1.img1-comparacion.jpg"
        self.assertTrue(comparacion.is_file())
        self.assertEqual(flujo(comparacion)["height"], 720)
        self.assertIn("REVISAR", texto)
        intento = leer(salida / "imagenes.json")["imagenes"][0]["intentos"][0]
        self.assertEqual(intento["k"], 1)
        self.assertEqual(intento["archivo"], "m1.img1.png")
        self.assertEqual(intento["comparacion"], "m1.img1-comparacion.jpg")
        self.assertEqual(intento["motor"], "flow")
        self.assertEqual(intento["creditos"], 0)
        self.assertEqual(intento["segundos"], 60.8)
        self.assertEqual(intento["proyecto"], "proy-1")
        self.assertNotIn("taskId", intento)

    def test_29_flow_intento_con_png_y_json_ok_no_se_repite(self):
        c, ref, salida = self.un_ia_imagen("idempotencia flow")
        foto(salida / "m1.img1.png", 768, 1376)
        escribir(salida / "m1.img1.png.json", {"ok": True, "proyecto": "proy-viejo",
                                              "segundos": 55.0})
        flow = FlowFalso()
        with sin_red(KieFalso()), con_flow(flow):
            codigo, texto = correr_en_proceso(
                [c / "momentos.json", c / "cortes.json", salida, "--max-ia", 1, "--imagenes"])
        self.assertEqual(codigo, 0, texto)
        self.assertEqual(flow.llamadas, [], "la imagen ya estaba hecha")
        intento = leer(salida / "imagenes.json")["imagenes"][0]["intentos"][0]
        self.assertEqual((intento["motor"], intento["proyecto"], intento["creditos"]),
                         ("flow", "proy-viejo", 0))
        antes = (salida / "imagenes.json").read_bytes()
        with sin_red(KieFalso()), con_flow(flow):
            codigo2, texto2 = correr_en_proceso(
                [c / "momentos.json", c / "cortes.json", salida, "--max-ia", 1, "--imagenes"])
        self.assertEqual(codigo2, 0, texto2)
        self.assertEqual(flow.llamadas, [])
        self.assertEqual((salida / "imagenes.json").read_bytes(), antes)

    def test_30_flow_sin_sesion_corta_el_lote_sin_kie(self):
        c, ref, salida = self.un_ia_imagen("sin sesión", n_momentos=2)
        kief, flow = KieFalso(), FlowFalso(codigo=2)
        kief.no_crear = True
        with sin_red(kief), con_flow(flow):
            codigo, texto = correr_en_proceso(
                [c / "momentos.json", c / "cortes.json", salida, "--max-ia", 2, "--imagenes"])
        self.assertEqual(codigo, 3, texto)
        self.assertEqual(len(flow.llamadas), 1, "sin sesión se corta el lote")
        self.assertEqual((kief.subidas, kief.creadas), ([], []), "no se intenta con kie solo")
        self.assertNotIn("Traceback", texto)
        im = leer(salida / "imagenes.json")
        self.assertEqual(im["fallos"][0]["momento"], 1)
        self.assertIn("SIN SESION: corre node _sistema\\flow\\flow_imagen.mjs --login",
                      im["fallos"][0]["motivo"])
        self.assertTrue(all(not e["intentos"] for e in im["imagenes"]))
        self.assertIn("SIN SESION", texto)
        self.assertEqual([f["momento"] for f in im["fallos"]], [1, 2])
        self.assertIn("no se intento: sin sesion", im["fallos"][1]["motivo"])

    def test_31_flow_falla_un_paso_va_a_fallos_con_el_paso(self):
        for codigo_flow, paso, motivo in ((3, "adjuntar", "no apareció Upload media"),
                                          (4, "esperar", "la imagen no llegó en 240 s")):
            with self.subTest(codigo=codigo_flow):
                c, ref, salida = self.un_ia_imagen(f"falla {codigo_flow} ñ")
                flow = FlowFalso(codigo=codigo_flow, paso=paso, motivo=motivo)
                with sin_red(KieFalso()), con_flow(flow):
                    codigo, texto = correr_en_proceso(
                        [c / "momentos.json", c / "cortes.json", salida, "--max-ia", 1,
                         "--imagenes", "--formato", "largo"])
                self.assertEqual(codigo, 3, texto)
                self.assertNotIn("Traceback", texto)
                self.assertEqual(len(flow.llamadas), 1)
                self.assertOrdenFlow(flow.llamadas[0], orden_flow(ref, salida, aspecto="16:9"))
                im = leer(salida / "imagenes.json")
                fallo = im["fallos"][0]
                self.assertEqual(fallo["momento"], 1)
                self.assertIn(paso, fallo["motivo"])
                self.assertIn(motivo, fallo["motivo"])
                self.assertEqual(im["imagenes"][0]["intentos"], [])

    def test_32_estimado_con_flow_es_solo_el_clip(self):
        c, ref, salida = self.un_ia_imagen("tope flow")
        flow = FlowFalso()
        with sin_red(KieFalso()), con_flow(flow):
            codigo, texto = correr_en_proceso(
                [c / "momentos.json", c / "cortes.json", salida, "--max-ia", 1,
                 "--imagenes", "--tope-creditos", 60])
        self.assertEqual(codigo, 0, texto)
        self.assertEqual(len(flow.llamadas), 1, "con flow el estimado es 55, entra en 60")

        for extra, total in (([], 55), (["--motor-imagen", "kie"], 109)):
            with self.subTest(motor=extra or "flow"):
                c2, _, salida2 = self.un_ia_imagen("tope por defecto")
                with sin_red(KieFalso()), con_flow(FlowFalso()):
                    codigo, texto = correr_en_proceso(
                        [c2 / "momentos.json", c2 / "cortes.json", salida2, "--max-ia", 1]
                        + extra)
                self.assertIn(f"Total: {total} créditos", texto)

    def test_33_persona_en_la_revision(self):
        for valor in ("cara", "parte", "no", True, False):
            with self.subTest(persona=valor):
                c, _, _ = self.un_ia_imagen("persona ok", persona=valor)
                r = revisar(c / "momentos.json", c / "cortes.json", max_ia=1)
                self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        c, _, _ = self.un_ia_imagen("persona mal", persona="otro")
        r = revisar(c / "momentos.json", c / "cortes.json", max_ia=1)
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("ERRORES: 1", r.stdout)
        self.assertIn("persona", r.stdout)
        self.assertIn("otro", r.stdout)

    def test_34_sin_clave_persona_va_parte(self):
        cambios = "make the glass a little fuller"
        c, ref, salida = self.un_ia_imagen("sin persona", cambios=cambios)
        flow = FlowFalso()
        with sin_red(KieFalso()), con_flow(flow):
            codigo, texto = correr_en_proceso(
                [c / "momentos.json", c / "cortes.json", salida, "--max-ia", 1, "--imagenes"])
        self.assertEqual(codigo, 0, texto)
        self.assertEqual(flow.prompts, [ugc_real.prompt_imagen(cambios, "parte")])

    def test_35_normal_sin_motor_tope_es_lo_cobrado_mas_el_clip(self):
        c, ref, salida = self.un_ia_imagen("Vídeo ñandú tope normal")
        foto(salida / "m1.img1.png")
        foto(salida / "m1.img2.png")
        escribir(salida / "imagenes.json", {"imagenes": [
            {"momento": 1, "referencia": str(ref), "elegida": 2, "intentos": [
                {"k": 1, "archivo": "m1.img1.png", "comparacion": "m1.img1-comparacion.jpg",
                 "creditos": 18, "costo_sin_confirmar": False, "taskId": "ti1"},
                {"k": 2, "archivo": "m1.img2.png", "comparacion": "m1.img2-comparacion.jpg",
                 "creditos": 18, "costo_sin_confirmar": False, "taskId": "ti2"}]}]})
        falso = KieFalso()
        with sin_red(falso), con_flow(FlowFalso()):
            codigo, texto = correr_en_proceso(
                [c / "momentos.json", c / "cortes.json", salida, "--max-ia", 1])
        self.assertEqual(codigo, 0, texto)
        self.assertEqual(len(falso.creadas), 1, "tope por defecto: 36 cobrados + 55 del clip")
        self.assertEqual(leer(salida / "broll.json")["gasto"]["creditos"], 18 + 18 + 55)


if __name__ == "__main__":
    unittest.main()
