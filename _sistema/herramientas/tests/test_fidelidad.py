"""S-112: fidelidad.py — el video editado medido contra los rangos de su estilo.

Carpeta de video armada en el test (cortes.json, mezcla.wav.json y un candidato de
mentira); el test 06 usa un candidato real de 3 s hecho con FFmpeg.
"""

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERRAMIENTAS = Path(__file__).resolve().parents[1]
FIDELIDAD = HERRAMIENTAS / "fidelidad.py"
sys.path.insert(0, str(HERRAMIENTAS))
import voz  # noqa: E402

MEDIDAS = [
    "ritmo.eventos_por_min",
    "ritmo.mediana_entre_eventos_s",
    "habla.palabras_por_s",
    "habla.tiempo_hablando_pct",
    "habla.pausa_mediana_s",
    "habla.pausa_p90_s",
    "habla.pausas_mas_03_por_min",
    "voz.lufs",
    "efectos.por_min",
    "final.lufs",
]

# Palabras del montaje (inicio, fin) del video de prueba, con D = 10 s.
PALABRAS = [(1.0, 1.4), (1.6, 2.0), (2.1, 2.5), (3.0, 3.6), (4.0, 4.3), (5.0, 5.4)]
DURACION = 10.0


def escribir_json(ruta, obj):
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding="utf-8")


def habla_esperada(palabras=PALABRAS):
    """Lo que voz.py dice de esas palabras: la misma definición que las referencias."""
    return voz._habla(list(palabras)), voz._pausas(voz._huecos(list(palabras)))


def valores_video(D=DURACION, palabras=PALABRAS, n_efectos=3, voz_lufs=-15.0,
                  final_lufs=-14.0, eventos_ppm=5.0, mediana_eventos=2.0):
    """Lo que fidelidad.py tiene que medir del video armado."""
    habla, pausas = habla_esperada(palabras)
    return {
        "ritmo.eventos_por_min": eventos_ppm,
        "ritmo.mediana_entre_eventos_s": mediana_eventos,
        "habla.palabras_por_s": habla["palabras_por_s"],
        "habla.tiempo_hablando_pct": habla["tiempo_hablando_pct"],
        "habla.pausa_mediana_s": pausas["mediana_entre_palabras_s"],
        "habla.pausa_p90_s": pausas["p90_entre_palabras_s"],
        "habla.pausas_mas_03_por_min": round(pausas["n_mas_03"] / D * 60, 3),
        "voz.lufs": voz_lufs,
        "efectos.por_min": round(n_efectos / D * 60, 3),
        "final.lufs": final_lufs,
    }


def candidato_dummy(ruta):
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_bytes(b"candidato de mentira: nadie lo decodifica en estos tests")


def candidato_ffmpeg(ruta):
    """3 s con un corte en 1,5 s: testsrc2 y después rojo."""
    carpeta = ruta.parent
    carpeta.mkdir(parents=True, exist_ok=True)
    for nombre, filtro in (("p1.mp4", "testsrc2=size=320x240:rate=30"),
                           ("p2.mp4", "color=c=red:size=320x240:rate=30")):
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", filtro,
                        "-t", "1.5", "-c:v", "libx264", "-pix_fmt", "yuv420p", nombre],
                       cwd=carpeta, capture_output=True, text=True, encoding="utf-8")
    (carpeta / "lista.txt").write_text("file 'p1.mp4'\nfile 'p2.mp4'\n", encoding="utf-8")
    r = subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0",
                        "-i", "lista.txt", "-c", "copy", str(ruta)], cwd=carpeta,
                       capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode != 0:
        raise RuntimeError("ffmpeg falló armando el candidato: " + r.stderr)


def armar_video(carpeta, D=DURACION, palabras=PALABRAS, n_efectos=3, voz_lufs=-15.0,
                final_lufs=-14.0, eventos_ppm=5.0, mediana_eventos=2.0,
                eventos_json=True, eventos_fresco=True, musica=None, hay_voz=True,
                omitir=(), candidato=False, corte_voz=False, subtitulos=None, formato=None):
    """Carpeta de video completa: montaje/, render/candidato.mp4 y, si toca,
    fidelidad/eventos/eventos.json con su fecha respecto de la del candidato.

    S-121: `corte_voz` agrega `montaje/corte-voz.mp4` (3 s gris, sin cara);
    `subtitulos` = N escribe `graficos/subtitulos.json` con N bloques; `formato`
    escribe `video.md` con la línea de formato `Formato: <formato>`."""
    escribir_json(carpeta / "montaje" / "cortes.json", {
        "resumen": {"duracion_s": D},
        "segmentos": [{"montaje_desde": 0.0, "montaje_hasta": D}],
        "palabras": [{"marco": i, "montaje_inicio": a, "montaje_fin": b}
                     for i, (a, b) in enumerate(palabras)]})
    escribir_json(carpeta / "montaje" / "mezcla.wav.json", {
        "voz": {"integrado_lufs": voz_lufs} if hay_voz else {"archivo": "porcion.wav"},
        "efectos": [{"tipo": f"e{i}", "t": float(i)} for i in range(n_efectos)],
        "mezcla": {"integrado_lufs": final_lufs},
        "musica": musica})
    candidato_ruta = carpeta / "render" / "candidato.mp4"
    (candidato_ffmpeg if candidato else candidato_dummy)(candidato_ruta)
    if corte_voz:
        r = subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i",
                            "color=c=gray:s=360x640:r=24:d=3", "-c:v", "libx264",
                            "-pix_fmt", "yuv420p", str(carpeta / "montaje" / "corte-voz.mp4")],
                           capture_output=True, text=True, encoding="utf-8", errors="replace")
        if r.returncode != 0:
            raise RuntimeError("ffmpeg falló armando el corte-voz: " + r.stderr)
    if subtitulos is not None:
        escribir_json(carpeta / "graficos" / "subtitulos.json",
                      {"activo": True, "formato": "reel",
                       "bloques": [{"n": i, "texto": f"bloque {i}"} for i in range(subtitulos)]})
    if formato is not None:
        (carpeta / "video.md").write_text(f"- Formato: `{formato}` (`_sistema/formatos/`).\n",
                                          encoding="utf-8")
    if eventos_json:
        eventos = carpeta / "fidelidad" / "eventos" / "eventos.json"
        escribir_json(eventos, {"resumen": {"eventos_por_minuto": eventos_ppm,
                                            "mediana_entre_eventos_s": mediana_eventos}})
        base = candidato_ruta.stat().st_mtime
        sello = base + 60 if eventos_fresco else base - 60
        os.utime(eventos, (sello, sello))
    for rel in omitir:
        (carpeta / rel).unlink()
    return carpeta


def medidas_json(ruta, valores, n=2, n_cero=(), musica=False, color=None):
    """medidas.json como lo escribe juntar.py: banda min/max/mediana y `n` por medida.
    `color` (S-121): dict `{clave: valor}` que agrega `color.<clave>` con esa banda."""
    metricas = {nombre: {"min": v, "max": v, "mediana": v, "n": n}
                for nombre, v in valores.items()}
    for nombre, v in (color or {}).items():
        metricas[f"color.{nombre}"] = {"min": v, "max": v, "mediana": v, "n": n}
    for nombre in n_cero:
        metricas[nombre] = {"min": None, "max": None, "mediana": None, "n": 0}
    escribir_json(ruta, {"referencias": ["r1", "r2"], "metricas": metricas,
                         "musica": {"hay": musica}})
    return ruta


# S-121: las seis medidas de color que fidelidad.py compara (color.py --medir).
COLORES = ["color.luma_media", "color.contraste", "color.saturacion",
           "color.temperatura", "color.tinte", "color.vineta"]


def escribir_estilo(ruta, formatos):
    """style-system.json con solo los `formatos` que el test necesita."""
    escribir_json(ruta, {"formatos": formatos})
    return ruta


# S-113: tolerancia mínima por unidad (la que el contrato del estilo no ve).
MINIMOS = {"_s": 0.1, "_pct": 3.0, "_por_min": 1.0, "habla.palabras_por_s": 0.1}


def tolerancia_esperada(nombre, mediana):
    """Máximo entre el 15 % de la mediana y el mínimo de su unidad (1,5 en dB)."""
    if nombre in ("voz.lufs", "final.lufs"):
        return 1.5
    minimo = max((v for c, v in MINIMOS.items() if nombre.endswith(c)
                  or nombre.endswith(c.lstrip("_"))), default=0.0)
    return round(max(0.15 * abs(mediana), minimo), 3)


def correr(carpeta, medidas, estilo=None):
    if not FIDELIDAD.exists():
        raise AssertionError("todavía no existe fidelidad.py")
    args = [sys.executable, str(FIDELIDAD), str(carpeta), str(medidas)]
    if estilo is not None:
        args += ["--estilo", str(estilo)]
    return subprocess.run(args, capture_output=True, text=True, encoding="utf-8",
                          errors="replace")


def leer(carpeta):
    return json.loads((carpeta / "fidelidad" / "fidelidad.json").read_text(encoding="utf-8"))


class TestFidelidad(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.raiz = Path(self._tmp.name)
        self.medidas = self.raiz / "medidas.json"

    def tearDown(self):
        self._tmp.cleanup()

    def test_01_todo_dentro(self):
        carpeta = armar_video(self.raiz / "v1", musica={"archivo": "cama.wav"})
        medidas_json(self.medidas, valores_video(), musica=True)
        res = correr(carpeta, self.medidas)
        self.assertEqual(res.returncode, 0, res.stderr)
        d = leer(carpeta)
        self.assertEqual(d["fuera"], [])
        self.assertEqual(list(d["metricas"]), MEDIDAS)
        self.assertEqual(d["duracion_s"], DURACION)
        self.assertEqual(d["tolerancia"], {"relativa": 0.15, "db": 1.5, "minimos": MINIMOS})
        self.assertEqual(d["musica"], {"estilo": True, "video": True, "estado": "dentro"})
        for nombre in MEDIDAS:
            self.assertEqual(d["metricas"][nombre]["estado"], "dentro", nombre)
        # el habla, con la misma definición que voz.py
        habla, pausas = habla_esperada()
        m = d["metricas"]
        self.assertEqual(m["habla.palabras_por_s"]["video"], habla["palabras_por_s"])
        self.assertEqual(m["habla.tiempo_hablando_pct"]["video"], habla["tiempo_hablando_pct"])
        self.assertEqual(m["habla.pausa_mediana_s"]["video"], pausas["mediana_entre_palabras_s"])
        self.assertEqual(m["habla.pausa_p90_s"]["video"], pausas["p90_entre_palabras_s"])
        self.assertEqual(m["habla.pausas_mas_03_por_min"]["video"], 18.0)
        self.assertEqual(m["efectos.por_min"]["video"], 18.0)
        self.assertIn("habla.palabras_por_s", res.stdout)
        self.assertIn("FIEL", res.stdout)

    def test_02_fuera(self):
        carpeta = armar_video(self.raiz / "v2", musica={"archivo": "cama.wav"})
        valores = valores_video()
        valores["habla.palabras_por_s"] = 3.0   # el video habla más lento que el estilo
        valores["final.lufs"] = -16.0           # 2 dB más fuerte que el máximo
        medidas_json(self.medidas, valores, musica=True)
        res = correr(carpeta, self.medidas)
        self.assertEqual(res.returncode, 1, res.stderr)
        self.assertIn("FUERA 2", res.stdout)
        self.assertIn("habla.palabras_por_s 1,360 · banda 2,550–3,450 · BAJO", res.stdout)
        self.assertIn("final.lufs -14,000 · banda -17,500–-14,500 · SOBRE", res.stdout)
        d = leer(carpeta)
        self.assertEqual(d["metricas"]["habla.palabras_por_s"]["estado"], "bajo")
        self.assertEqual(d["metricas"]["final.lufs"]["estado"], "sobre")
        self.assertEqual(d["fuera"], [
            "habla.palabras_por_s: 1.360 bajo la banda 2.550–3.450",
            "final.lufs: -14.000 sobre la banda -17.500–-14.500"])

    def test_03_tolerancias(self):
        # 10 % bajo el mínimo: sigue dentro (la tolerancia es 15 % de la mediana)
        carpeta = armar_video(self.raiz / "v3a")
        valores = valores_video()
        valores["ritmo.eventos_por_min"] = 5.0 / 0.9
        medidas_json(self.medidas, valores)
        res = correr(carpeta, self.medidas)
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertEqual(leer(carpeta)["metricas"]["ritmo.eventos_por_min"]["estado"], "dentro")
        # 20 % bajo el mínimo: fuera
        carpeta = armar_video(self.raiz / "v3b")
        valores = valores_video()
        valores["ritmo.eventos_por_min"] = 5.0 / 0.8
        medidas_json(self.medidas, valores)
        res = correr(carpeta, self.medidas)
        self.assertEqual(res.returncode, 1, res.stderr)
        self.assertEqual(leer(carpeta)["metricas"]["ritmo.eventos_por_min"]["estado"], "bajo")
        # en dB la tolerancia es 1,5: 1,4 dB abajo sigue dentro
        carpeta = armar_video(self.raiz / "v3c")
        valores = valores_video()
        valores["voz.lufs"] = -15.0 + 1.4
        medidas_json(self.medidas, valores)
        res = correr(carpeta, self.medidas)
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertEqual(leer(carpeta)["metricas"]["voz.lufs"]["estado"], "dentro")
        # 1,6 dB abajo: fuera
        carpeta = armar_video(self.raiz / "v3d")
        valores = valores_video()
        valores["voz.lufs"] = -15.0 + 1.6
        medidas_json(self.medidas, valores)
        res = correr(carpeta, self.medidas)
        self.assertEqual(res.returncode, 1, res.stderr)
        self.assertEqual(leer(carpeta)["metricas"]["voz.lufs"]["estado"], "bajo")

    def test_04_sin_dato(self):
        carpeta = armar_video(self.raiz / "v4", hay_voz=False,
                              musica={"archivo": "cama.wav"})
        medidas_json(self.medidas, valores_video(), musica=True,
                     n_cero=["ritmo.eventos_por_min"])
        res = correr(carpeta, self.medidas)
        self.assertEqual(res.returncode, 0, res.stderr)
        m = leer(carpeta)["metricas"]
        self.assertEqual(m["ritmo.eventos_por_min"]["estado"], "sin_dato_estilo")
        self.assertEqual(m["voz.lufs"]["estado"], "sin_dato_video")
        self.assertIsNone(m["voz.lufs"]["video"])
        self.assertEqual(leer(carpeta)["fuera"], [])

    def test_05_musica(self):
        # el estilo lleva música y el video no
        carpeta = armar_video(self.raiz / "v5a")
        medidas_json(self.medidas, valores_video(), musica=True)
        res = correr(carpeta, self.medidas)
        self.assertEqual(res.returncode, 1, res.stderr)
        d = leer(carpeta)
        self.assertEqual(d["musica"], {"estilo": True, "video": False, "estado": "fuera"})
        self.assertIn("el estilo lleva música y el video no", d["fuera"])
        # el estilo no lo decide: no se compara
        carpeta = armar_video(self.raiz / "v5b", musica={"archivo": "cama.wav"})
        medidas_json(self.medidas, valores_video(), musica="empate")
        res = correr(carpeta, self.medidas)
        self.assertEqual(res.returncode, 0, res.stderr)
        d = leer(carpeta)
        self.assertEqual(d["musica"], {"estilo": "empate", "video": True,
                                       "estado": "sin_comparar"})
        self.assertEqual(d["fuera"], [])

    def test_06_eventos_viejo_o_ausente(self):
        valores = valores_video()
        # el ritmo es lo que se mide del eventos.json regenerado, no lo que trae el estilo
        medidas_json(self.medidas, valores, musica=False,
                     n_cero=["ritmo.eventos_por_min", "ritmo.mediana_entre_eventos_s"])
        # más viejo que el candidato: se rehace con eventos.py
        carpeta = armar_video(self.raiz / "v6a", candidato=True, eventos_fresco=False)
        res = correr(carpeta, self.medidas)
        self.assertEqual(res.returncode, 0, res.stderr)
        generado = json.loads((carpeta / "fidelidad" / "eventos" / "eventos.json")
                              .read_text(encoding="utf-8"))
        self.assertTrue(generado["eventos"], "no se detectó el corte del candidato")
        d = leer(carpeta)
        self.assertEqual(d["metricas"]["ritmo.eventos_por_min"]["video"],
                         generado["resumen"]["eventos_por_minuto"])
        self.assertEqual(d["metricas"]["ritmo.mediana_entre_eventos_s"]["video"],
                         generado["resumen"]["mediana_entre_eventos_s"])
        # ausente: se genera igual
        carpeta = armar_video(self.raiz / "v6b", candidato=True, eventos_json=False)
        res = correr(carpeta, self.medidas)
        self.assertEqual(res.returncode, 0, res.stderr)
        generado = json.loads((carpeta / "fidelidad" / "eventos" / "eventos.json")
                              .read_text(encoding="utf-8"))
        self.assertEqual(leer(carpeta)["metricas"]["ritmo.eventos_por_min"]["video"],
                         generado["resumen"]["eventos_por_minuto"])

    def test_07_falta_mezcla(self):
        carpeta = armar_video(self.raiz / "v7", omitir=["montaje/mezcla.wav.json"])
        medidas_json(self.medidas, valores_video())
        res = correr(carpeta, self.medidas)
        self.assertEqual(res.returncode, 2, res.stderr)
        self.assertFalse((carpeta / "fidelidad" / "fidelidad.json").exists())

    def test_08_estable(self):
        carpeta = armar_video(self.raiz / "v8", musica={"archivo": "cama.wav"})
        medidas_json(self.medidas, valores_video(), musica=True)
        primera = correr(carpeta, self.medidas)
        self.assertEqual(primera.returncode, 0, primera.stderr)
        bytes_uno = (carpeta / "fidelidad" / "fidelidad.json").read_bytes()
        segunda = correr(carpeta, self.medidas)
        self.assertEqual(segunda.returncode, 0, segunda.stderr)
        self.assertEqual(bytes_uno, (carpeta / "fidelidad" / "fidelidad.json").read_bytes())

    def test_09_rutas(self):
        base = self.raiz / "videos ñ con espacio"
        carpeta = armar_video(base / "video id", musica={"archivo": "cama.wav"})
        medidas = base / "medi das ñ.json"
        medidas_json(medidas, valores_video(), musica=True)
        res = correr(carpeta, medidas)
        self.assertEqual(res.returncode, 0, res.stderr)
        d = leer(carpeta)
        self.assertEqual(d["medidas"], str(medidas))
        self.assertEqual(d["fuera"], [])

    def test_14_color_sin_persona(self):
        # S-121: con `color.*` en el estilo, fidelidad mide `montaje/corte-voz.mp4` con
        # color.py; un corte gris no tiene cara → SIN PERSONA → sin_dato_video.
        bandas = {"luma_media": 0.5, "contraste": 0.2, "saturacion": 0.3,
                  "temperatura": 0.05, "tinte": 0.0, "vineta": 1.0}
        carpeta = armar_video(self.raiz / "c1", corte_voz=True)
        medidas_json(self.medidas, valores_video(), color=bandas)
        res = correr(carpeta, self.medidas)
        self.assertEqual(res.returncode, 0, res.stderr)
        m = leer(carpeta)["metricas"]
        for nombre in COLORES:
            self.assertEqual(m[nombre]["estado"], "sin_dato_video", nombre)
            self.assertIsNone(m[nombre]["video"], nombre)
        self.assertEqual(leer(carpeta)["fuera"], [])
        # color.py dejó su medición en fidelidad/color.json (medidas null sin persona)
        medido = json.loads((carpeta / "fidelidad" / "color.json").read_text(encoding="utf-8"))
        self.assertIsNone(medido["medidas"])
        # sin corte-voz.mp4 también es sin_dato_video (y no corre color.py)
        carpeta = armar_video(self.raiz / "c2")
        res = correr(carpeta, self.medidas)
        self.assertEqual(res.returncode, 0, res.stderr)
        m = leer(carpeta)["metricas"]
        for nombre in COLORES:
            self.assertEqual(m[nombre]["estado"], "sin_dato_video", nombre)
        self.assertFalse((carpeta / "fidelidad" / "color.json").exists())

    def test_15_color_medido(self):
        # S-121: si `fidelidad/color.json` es más nuevo que el corte, se usa lo medido.
        bandas = {"luma_media": 0.5, "contraste": 0.2, "saturacion": 0.3,
                  "temperatura": 0.05, "tinte": 0.0, "vineta": 1.0}
        carpeta = armar_video(self.raiz / "cm", corte_voz=True)
        medidas_json(self.medidas, valores_video(), color=bandas)
        corte = carpeta / "montaje" / "corte-voz.mp4"
        color = carpeta / "fidelidad" / "color.json"
        escribir_json(color, {"medidas": {"luma_media": 0.60, "contraste": 0.2,
                                          "saturacion": 0.3, "temperatura": 0.05,
                                          "tinte": 0.02, "vineta": 1.0}})
        sello = corte.stat().st_mtime + 60
        os.utime(color, (sello, sello))
        res = correr(carpeta, self.medidas)
        self.assertEqual(res.returncode, 1, res.stderr)
        m = leer(carpeta)["metricas"]
        self.assertEqual(m["color.luma_media"]["video"], 0.6)
        self.assertEqual(m["color.luma_media"]["estado"], "sobre")     # 0.60 > 0.5 + 0.075
        self.assertEqual(m["color.luma_media"]["banda"], [0.425, 0.575])
        # la tolerancia mínima de color es 0,03 (tinte: mediana 0 → 0,03 manda)
        self.assertEqual(m["color.tinte"]["tolerancia"], 0.03)
        self.assertEqual(m["color.tinte"]["estado"], "dentro")         # 0.02 ≤ 0.03
        for nombre in ("color.contraste", "color.saturacion", "color.temperatura",
                       "color.vineta"):
            self.assertEqual(m[nombre]["estado"], "dentro", nombre)
        self.assertIn("color.luma_media: 0.600 sobre la banda", leer(carpeta)["fuera"][0])

    def test_16_subtitulos(self):
        # S-121: `--estilo` y si el video lleva los subtítulos que el estilo pide.
        activo = escribir_estilo(self.raiz / "e_activo.json",
                                 {"reel": {"subtitulos": {"palabras_max": 3}}})
        apagado = escribir_estilo(self.raiz / "e_apagado.json",
                                  {"reel": {"subtitulos": {"activo": False}}})
        # 1) el estilo los lleva y el video no los tiene
        carpeta = armar_video(self.raiz / "s1")
        medidas_json(self.medidas, valores_video())
        res = correr(carpeta, self.medidas, activo)
        self.assertEqual(res.returncode, 1, res.stderr)
        d = leer(carpeta)
        self.assertEqual(d["subtitulos"], {"estilo": True, "video": None, "estado": "fuera"})
        self.assertIn("subtitulos: el estilo los lleva y el video no", d["fuera"])
        # 2) con 3 bloques: dentro
        carpeta = armar_video(self.raiz / "s2", subtitulos=3)
        res = correr(carpeta, self.medidas, activo)
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertEqual(leer(carpeta)["subtitulos"],
                         {"estilo": True, "video": 3, "estado": "dentro"})
        # 3) `activo: false`: dentro sin mirar el archivo
        carpeta = armar_video(self.raiz / "s3")
        res = correr(carpeta, self.medidas, apagado)
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertEqual(leer(carpeta)["subtitulos"],
                         {"estilo": False, "video": None, "estado": "dentro"})
        # 4) sin --estilo: sin_comparar
        carpeta = armar_video(self.raiz / "s4")
        res = correr(carpeta, self.medidas)
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertEqual(leer(carpeta)["subtitulos"]["estado"], "sin_comparar")
        # 5) el formato sale de video.md: `largo` mira formatos.largo, no reel
        carpeta = armar_video(self.raiz / "s5", formato="largo")
        largo = escribir_estilo(self.raiz / "e_largo.json",
                                {"reel": {"subtitulos": {"activo": False}},
                                 "largo": {"subtitulos": {"palabras_max": 6}}})
        res = correr(carpeta, self.medidas, largo)
        self.assertEqual(res.returncode, 1, res.stderr)
        self.assertEqual(leer(carpeta)["subtitulos"],
                         {"estilo": True, "video": None, "estado": "fuera"})


class TestToleranciaMinima(unittest.TestCase):
    """S-113: con una sola referencia la banda no puede ser un punto."""

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.raiz = Path(self._tmp.name)
        self.medidas = self.raiz / "medidas.json"

    def tearDown(self):
        self._tmp.cleanup()

    def test_10_minimo_de_segundos(self):
        # mediana 0 en el estilo: la banda se abre ± 0,1 s (el paso de voz.py)
        palabras = [(1.0, 1.4), (1.5, 1.9), (2.0, 2.4)]   # pausas de 0,1 s
        carpeta = armar_video(self.raiz / "v10a", palabras=palabras)
        valores = valores_video(palabras=palabras)
        valores["habla.pausa_mediana_s"] = 0.0
        medidas_json(self.medidas, valores)
        res = correr(carpeta, self.medidas)
        self.assertEqual(res.returncode, 0, res.stderr)
        m = leer(carpeta)["metricas"]["habla.pausa_mediana_s"]
        self.assertEqual(m["video"], 0.1)
        self.assertEqual(m["tolerancia"], 0.1)
        self.assertEqual(m["estado"], "dentro")
        # la medida redondea a un decimal: el paso siguiente es 0,2 s
        palabras = [(1.0, 1.4), (1.6, 2.0), (2.2, 2.6)]   # pausas de 0,2 s
        carpeta = armar_video(self.raiz / "v10b", palabras=palabras)
        valores = valores_video(palabras=palabras)
        valores["habla.pausa_mediana_s"] = 0.0
        medidas_json(self.medidas, valores)
        res = correr(carpeta, self.medidas)
        self.assertEqual(res.returncode, 1, res.stderr)
        m = leer(carpeta)["metricas"]["habla.pausa_mediana_s"]
        self.assertEqual(m["video"], 0.2)
        self.assertEqual(m["estado"], "sobre")

    def test_11_minimo_de_pct(self):
        # 15 % de 10 es 1,5: manda el mínimo de 3,0
        carpeta = armar_video(self.raiz / "v11")
        valores = valores_video()
        valores["habla.tiempo_hablando_pct"] = 10.0
        medidas_json(self.medidas, valores)
        correr(carpeta, self.medidas)
        m = leer(carpeta)["metricas"]["habla.tiempo_hablando_pct"]
        self.assertEqual(m["tolerancia"], 3.0)
        self.assertEqual(m["banda"], [7.0, 13.0])

    def test_12_minimo_de_por_min(self):
        # mediana 0: la banda es ± 1 por minuto
        carpeta = armar_video(self.raiz / "v12a", D=200.0, n_efectos=3)
        valores = valores_video(D=200.0, n_efectos=3)
        valores["efectos.por_min"] = 0.0
        medidas_json(self.medidas, valores)
        res = correr(carpeta, self.medidas)
        self.assertEqual(res.returncode, 0, res.stderr)
        m = leer(carpeta)["metricas"]["efectos.por_min"]
        self.assertEqual(m["video"], 0.9)
        self.assertEqual(m["tolerancia"], 1.0)
        self.assertEqual(m["estado"], "dentro")
        carpeta = armar_video(self.raiz / "v12b", D=200.0, n_efectos=4)
        valores = valores_video(D=200.0, n_efectos=4)
        valores["efectos.por_min"] = 0.0
        medidas_json(self.medidas, valores)
        res = correr(carpeta, self.medidas)
        self.assertEqual(res.returncode, 1, res.stderr)
        m = leer(carpeta)["metricas"]["efectos.por_min"]
        self.assertEqual(m["video"], 1.2)
        self.assertEqual(m["estado"], "sobre")

    def test_13_tolerancia_por_medida(self):
        carpeta = armar_video(self.raiz / "v13", musica={"archivo": "cama.wav"})
        valores = valores_video()
        medidas_json(self.medidas, valores, musica=True)
        res = correr(carpeta, self.medidas)
        self.assertEqual(res.returncode, 0, res.stderr)
        d = leer(carpeta)
        self.assertEqual(d["tolerancia"], {"relativa": 0.15, "db": 1.5,
                                           "minimos": MINIMOS})
        for nombre, mediana in valores.items():
            self.assertEqual(d["metricas"][nombre]["tolerancia"],
                             tolerancia_esperada(nombre, mediana), nombre)
        # y la que se usó es la de la banda
        m = d["metricas"]["habla.pausa_mediana_s"]
        self.assertEqual(m["banda"], [0.3, 0.5])
        self.assertEqual(d["metricas"]["ritmo.eventos_por_min"]["banda"], [4.0, 6.0])


if __name__ == "__main__":
    unittest.main()
