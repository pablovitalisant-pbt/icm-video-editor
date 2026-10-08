"""Tests de limpiar_video.py (S-092): la herramienta que borra los archivos intermedios
pesados de un video entregado y aprobado (A-035).

Video de mentira armado en una carpeta temporal con espacio, tilde y ñ: archivos chicos
con contenido conocido, comparados por hash antes y después para comprobar qué se borró
y, sobre todo, qué NO se borró. Nunca se toca `videos/` del ICM ni ningún archivo real.

1 MB = 1048576 bytes.
"""

import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]          # _sistema/herramientas
LIMPIAR = RAIZ / "limpiar_video.py"
MB = 1024 * 1024

# Lo que la tabla manda borrar en el video de prueba: (ruta relativa, etapa, bytes).
DELEGABLES = [
    ("graficos/capa.webm", "B10b", 5),
    ("graficos/capa.webm.json", "B10b", 5),
    ("graficos/critica/r1/g01-g1.jpg", "B10c", 5),
    ("montaje/corte-voz.mp4", "B09", 5),
    ("montaje/corte.mp4", "B08", 5),
    ("montaje/mezcla.wav", "B09", MB),
    ("render/candidato.mp4", "B10b", MB // 2),
    ("render/hoja.png", "B10", 5),
    ("render/persona.mp4", "B10", 5),
    ("render/publico/corte-voz.mp4", "B10", 5),
    ("render/publico/fuentes/x.ttf", "B10", 5),
    ("render/publico/logo-pbt.png", "B10", 5),
    ("render/publico/marca.json", "B10", 5),
]

# Lo que nunca se borra, aunque tenga extensión de medio (7 bytes cada uno).
INTOCABLES = [
    "montaje/corte.mp4.json",
    "montaje/cortes.json",
    "montaje/montar.log",
    "montaje/qa-narrativo/qa.json",
    "render/qa-candidato.json",
    "render/qa-cara.json.solo-persona.json",
    "render/render.log",
    "graficos/paquetes.json",
    "graficos/index.html",
    "graficos/check.log",
    "graficos/assets/logo.png",
    "graficos/compositions/g01.html",
    "graficos/estilo/fuentes/x.ttf",
    "graficos/cuadros/a.png",
    "graficos/sobre-video/b.png",
    "graficos/critica/critica.json",
    "graficos/critica/r1/lector.json",
    "graficos/critica/r1/metricas.json",
]


def escribir(carpeta, rel, tamano=1):
    p = Path(carpeta) / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(b"x" * tamano)
    return p


def escribir_texto(carpeta, rel, texto):
    p = Path(carpeta) / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(texto, encoding="utf-8")
    return p


def foto(carpeta):
    """Ruta relativa con / → sha256, de todos los archivos de la carpeta."""
    carpeta = Path(carpeta)
    return {p.relative_to(carpeta).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(carpeta.rglob("*")) if p.is_file()}


def entregado(carpeta):
    """Lo mínimo para que un video se pueda limpiar (sin nada que borrar)."""
    escribir_texto(carpeta, "video.md", "# video\n")
    escribir(carpeta, "final/FINAL.mp4", 1234)
    escribir_texto(carpeta, "final/REPORTE.md", "entregado\n")
    escribir_texto(carpeta, "final/qa-final.json", '{"ok": true}')


def completo(carpeta):
    """El video de prueba con todas las carpetas de la tabla y todo lo intocable."""
    entregado(carpeta)
    escribir_texto(carpeta, "plan/plan.json", "{}")
    escribir_texto(carpeta, "transcripcion/whisperx.json", "{}")
    for rel, _etapa, tam in DELEGABLES:
        escribir(carpeta, rel, tam)
    for rel in INTOCABLES:
        escribir(carpeta, rel, 7)


def linea_listado(ruta, etapa, bytes_):
    return "%.1f MB  %s  (%s)" % (bytes_ / MB, ruta, etapa)


class Base(unittest.TestCase):
    def setUp(self):
        self.base = Path(tempfile.mkdtemp(prefix="limpiar ñ á "))
        self.addCleanup(shutil.rmtree, self.base, ignore_errors=True)
        self.video = self.base / "video de prueba ñ á"

    def correr(self, *extra, carpeta=None):
        return subprocess.run([sys.executable, str(LIMPIAR), str(carpeta or self.video), *extra],
                              capture_output=True, text=True, encoding="utf-8", errors="replace")

    def lineas(self, r):
        return [l for l in r.stdout.splitlines() if l.strip()]

    def limpieza(self):
        return json.loads((self.video / "limpieza.json").read_text(encoding="utf-8"))


class TestLimpiarVideo(Base):
    def test_humo_listar(self):
        """Lista exactamente los archivos de la tabla, con su etapa, sin tocar nada."""
        completo(self.video)
        antes = foto(self.video)
        r = self.correr()
        self.assertEqual(r.returncode, 0, r.stderr)
        esperado = [linea_listado(ruta, etapa, tam) for ruta, etapa, tam in sorted(DELEGABLES)]
        total = sum(tam for _r, _e, tam in DELEGABLES)
        self.assertEqual(self.lineas(r), esperado + [
            "SE PUEDE LIMPIAR: %d archivos, %.1f MB (con --aplicar)" % (len(DELEGABLES), total / MB)])
        self.assertEqual(foto(self.video), antes)
        self.assertFalse((self.video / "limpieza.json").exists())

    def test_humo_aplicar(self):
        """Borra exactamente esos, deja el resto igual y anota la limpieza."""
        completo(self.video)
        antes = foto(self.video)
        r = self.correr("--aplicar")
        self.assertEqual(r.returncode, 0, r.stderr)
        total = sum(tam for _r, _e, tam in DELEGABLES)
        self.assertEqual(self.lineas(r)[-1],
                         "OK limpiado: %d archivos, %.1f MB; queda final/FINAL.mp4"
                         % (len(DELEGABLES), total / MB))
        quedan = {k: v for k, v in antes.items() if k not in {r_ for r_, _e, _t in DELEGABLES}}
        despues = foto(self.video)
        self.assertEqual(set(despues) - set(quedan), {"limpieza.json"})
        self.assertEqual({k: despues[k] for k in quedan}, quedan)
        self.assertEqual(antes["final/FINAL.mp4"], despues["final/FINAL.mp4"])
        d = self.limpieza()
        self.assertEqual(d["video"], self.video.name)
        self.assertEqual(len(d["limpiezas"]), 1)
        entrada = d["limpiezas"][0]
        self.assertEqual(entrada["archivos"], len(DELEGABLES))
        self.assertEqual(entrada["bytes"], total)
        self.assertEqual(
            [(b["ruta"], b["bytes"], b["regenera"]) for b in entrada["borrados"]],
            [(ruta, tam, etapa) for ruta, etapa, tam in sorted(DELEGABLES)])
        self.assertRegex(entrada["fecha"], r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}$")

    def test_etapa_de_cada_regla(self):
        """Cada regla de la tabla con su etapa: la cola del nombre decide B09/B10b."""
        entregado(self.video)
        for rel, _etapa, tam in DELEGABLES:
            escribir(self.video, rel, tam)
        r = self.correr()
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.lineas(r)[:-1],
                         [linea_listado(ruta, etapa, tam) for ruta, etapa, tam in sorted(DELEGABLES)])

    def test_lo_que_nunca_se_borra(self):
        """Solo archivos que no se tocan: nada que limpiar y nada borrado con --aplicar."""
        entregado(self.video)
        for rel in INTOCABLES:
            escribir(self.video, rel, 7)
        antes = foto(self.video)
        r = self.correr()
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.lineas(r), ["NADA QUE LIMPIAR"])
        r = self.correr("--aplicar")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(foto(self.video), antes)

    def test_render_publico_desaparece(self):
        """Se borra todo lo de render/publico/ y la carpeta queda sin subcarpetas ni ella."""
        completo(self.video)
        r = self.correr("--aplicar")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertFalse((self.video / "render" / "publico").exists())
        self.assertTrue((self.video / "render").is_dir())
        self.assertTrue((self.video / "render" / "qa-candidato.json").exists())

    def test_mayusculas_en_la_extension(self):
        entregado(self.video)
        escribir(self.video, "montaje/CORTE.MP4", 5)
        r = self.correr()
        self.assertEqual(self.lineas(r), [linea_listado("montaje/CORTE.MP4", "B08", 5),
                                          "SE PUEDE LIMPIAR: 1 archivos, 0.0 MB (con --aplicar)"])
        self.assertEqual(self.correr("--aplicar").returncode, 0)
        self.assertFalse((self.video / "montaje" / "CORTE.MP4").exists())

    def test_idempotencia(self):
        """La segunda corrida no cambia nada; una tercera con un archivo nuevo agrega entrada."""
        completo(self.video)
        self.assertEqual(self.correr("--aplicar").returncode, 0)
        texto = (self.video / "limpieza.json").read_bytes()
        r = self.correr("--aplicar")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.lineas(r)[-1], "NADA QUE LIMPIAR")
        self.assertEqual((self.video / "limpieza.json").read_bytes(), texto)
        primera = self.limpieza()["limpiezas"][0]
        escribir(self.video, "render/otro.mp4", 5)
        self.assertEqual(self.correr("--aplicar").returncode, 0)
        d = self.limpieza()
        self.assertEqual(len(d["limpiezas"]), 2)
        self.assertEqual(d["limpiezas"][0], primera)
        self.assertEqual(d["limpiezas"][1]["archivos"], 1)

    def test_no_entregado(self):
        """Cada motivo de un video que no se puede limpiar: código 1 y nada borrado."""
        casos = [
            ("falta FINAL.mp4", lambda v: os.remove(v / "final" / "FINAL.mp4"),
             "NO SE PUEDE LIMPIAR: falta final/FINAL.mp4"),
            ("FINAL.mp4 vacío", lambda v: (v / "final" / "FINAL.mp4").write_bytes(b""),
             "NO SE PUEDE LIMPIAR: final/FINAL.mp4 está vacío"),
            ("falta REPORTE.md", lambda v: os.remove(v / "final" / "REPORTE.md"),
             "NO SE PUEDE LIMPIAR: falta final/REPORTE.md"),
            ("falta qa-final.json", lambda v: os.remove(v / "final" / "qa-final.json"),
             "NO SE PUEDE LIMPIAR: falta final/qa-final.json"),
            ("qa-final.json roto", lambda v: escribir_texto(v, "final/qa-final.json", "{roto"),
             "NO SE PUEDE LIMPIAR: final/qa-final.json no es JSON válido"),
            ("qa-final.json sin ok", lambda v: escribir_texto(v, "final/qa-final.json", '{"ok": false}'),
             'NO SE PUEDE LIMPIAR: final/qa-final.json no trae "ok": true'),
        ]
        for i, (nombre, romper, mensaje) in enumerate(casos):
            with self.subTest(caso=nombre):
                video = self.base / ("caso %d ñ" % i)
                entregado(video)
                escribir(video, "montaje/corte.mp4", 5)
                romper(video)
                antes = foto(video)
                r = self.correr("--aplicar", carpeta=video)
                self.assertEqual(r.returncode, 1, r.stderr)
                self.assertEqual(self.lineas(r)[-1], mensaje)
                self.assertEqual(foto(video), antes)

    def test_no_es_carpeta_de_video(self):
        """Carpeta inexistente o sin video.md: código 2."""
        r = self.correr(carpeta=self.base / "no existe ñ")
        self.assertEqual(r.returncode, 2, r.stderr)
        self.assertTrue(self.lineas(r)[-1].startswith("ERROR: no es la carpeta de un video"))
        sin_md = self.base / "sin md"
        entregado(sin_md)
        os.remove(sin_md / "video.md")
        r = self.correr(carpeta=sin_md)
        self.assertEqual(r.returncode, 2, r.stderr)
        self.assertTrue(self.lineas(r)[-1].startswith("ERROR: no es la carpeta de un video"))

    def test_limpieza_json_roto(self):
        """Un limpieza.json ilegible no termina en un borrado."""
        entregado(self.video)
        escribir(self.video, "montaje/corte.mp4", 5)
        escribir_texto(self.video, "limpieza.json", "{roto")
        antes = foto(self.video)
        r = self.correr("--aplicar")
        self.assertEqual(r.returncode, 1, r.stderr)
        self.assertEqual(self.lineas(r)[-1], "NO SE PUEDE LIMPIAR: limpieza.json no es JSON válido")
        self.assertEqual(foto(self.video), antes)

    def test_enlace_no_se_sigue(self):
        """Una unión dentro de render/ no hace borrar nada de afuera."""
        entregado(self.video)
        escribir(self.video, "render/persona.mp4", 5)
        afuera = self.base / "afuera ñ"
        escribir(afuera, "un.mp4", 5)
        enlace = self.video / "render" / "enlace"
        mklink = subprocess.run(["cmd", "/c", "mklink", "/J", str(enlace), str(afuera)],
                                capture_output=True, text=True, encoding="utf-8", errors="replace")
        if mklink.returncode != 0:
            try:
                os.symlink(afuera, enlace, target_is_directory=True)
            except OSError as e:
                self.skipTest("el sistema no deja crear una unión ni un enlace simbólico: %s" % e)
        r = self.correr("--aplicar")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertTrue((afuera / "un.mp4").exists())
        self.assertTrue(any(l.startswith("SALTADO (enlace):") and "enlace" in l for l in self.lineas(r)),
                        self.lineas(r))
        self.assertEqual(self.lineas(r)[-1], "OK limpiado: 1 archivos, 0.0 MB; queda final/FINAL.mp4")
        os.rmdir(enlace)

    def test_archivo_en_uso(self):
        """Un archivo que no se puede borrar: los demás se borran, la limpieza queda incompleta."""
        completo(self.video)
        antes = foto(self.video)
        en_uso = self.video / "montaje" / "corte.mp4"
        with open(en_uso, "rb"):
            r = self.correr("--aplicar")
        self.assertEqual(r.returncode, 1, r.stderr)
        restantes = [ruta for ruta, _e, _t in DELEGABLES if ruta != "montaje/corte.mp4"]
        self.assertTrue(any(l.startswith("NO SE PUDO BORRAR: montaje/corte.mp4") for l in self.lineas(r)),
                        self.lineas(r))
        self.assertEqual(self.lineas(r)[-1],
                         "LIMPIEZA INCOMPLETA: %d borrados, 1 sin borrar" % len(restantes))
        self.assertTrue(en_uso.exists())
        self.assertEqual(foto(self.video)["final/FINAL.mp4"], antes["final/FINAL.mp4"])
        entrada = self.limpieza()["limpiezas"][0]
        self.assertEqual([b["ruta"] for b in entrada["borrados"]], sorted(restantes))

    def test_rutas_con_espacio_tilde_y_enye(self):
        """La carpeta del video y las rutas de adentro llevan espacio, tilde y ñ."""
        video = self.base / "otro video ñandú está"
        entregado(video)
        escribir(video, "montaje/mezcla rápida.wav", 5)
        r = self.correr(carpeta=video)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.lineas(r),
                         [linea_listado("montaje/mezcla rápida.wav", "B09", 5),
                          "SE PUEDE LIMPIAR: 1 archivos, 0.0 MB (con --aplicar)"])
        self.assertEqual(self.correr("--aplicar", carpeta=video).returncode, 0)
        self.assertFalse((video / "montaje" / "mezcla rápida.wav").exists())
        self.assertEqual(json.loads((video / "limpieza.json").read_text(encoding="utf-8"))["video"],
                         video.name)

    def test_autoeval_solo_medios(self):
        """Los medios de graficos/autoeval/ se van con B10c; los .json de adentro quedan (S-099)."""
        entregado(self.video)
        medios = [("graficos/autoeval/p1/bordes/01.png", 5),
                  ("graficos/autoeval/p1/muestras/inicio.png", 5)]
        for rel, tam in medios:
            escribir(self.video, rel, tam)
        for rel in ("graficos/autoeval/p1/puntos.json", "graficos/autoeval/p1/revision.json",
                    "graficos/autoeval/p1/critico.json", "graficos/autoeval/veredicto.json"):
            escribir_texto(self.video, rel, "{}")
        r = self.correr()
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.lineas(r),
                         [linea_listado(rel, "B10c", tam) for rel, tam in medios] +
                         ["SE PUEDE LIMPIAR: 2 archivos, 0.0 MB (con --aplicar)"])
        self.assertEqual(self.correr("--aplicar").returncode, 0)
        for rel, _tam in medios:
            self.assertFalse((self.video / rel).exists(), rel)
        for rel in ("graficos/autoeval/p1/puntos.json", "graficos/autoeval/p1/revision.json",
                    "graficos/autoeval/p1/critico.json", "graficos/autoeval/veredicto.json"):
            self.assertTrue((self.video / rel).exists(), rel)
        self.assertEqual([(b["ruta"], b["regenera"]) for b in self.limpieza()["limpiezas"][0]["borrados"]],
                         [(rel, "B10c") for rel, _tam in medios])
        self.assertEqual(self.lineas(self.correr("--aplicar")), ["NADA QUE LIMPIAR"])

    def test_fondo_y_sueltos_del_motor(self):
        """S-109: los cuadros de la persona (graficos/.fondo/) y las hojas y tiras sueltas
        de graficos/ se borran con B10b; los .md y .json de graficos/ y index.html quedan."""
        entregado(self.video)
        jpg = [("graficos/.fondo/30/00001.jpg", 5), ("graficos/.fondo/30/00002.jpg", 5)]
        for rel, tam in jpg:
            escribir(self.video, rel, tam)
        escribir_texto(self.video, "graficos/.fondo/30/fondo.json", "{}")
        png = [("graficos/hoja-1.png", 7), ("graficos/tira-3.2.png", 7)]
        for rel, tam in png:
            escribir(self.video, rel, tam)
        escribir_texto(self.video, "graficos/index.html", "<html>")
        escribir_texto(self.video, "graficos/tomas.md", "# tomas\n")
        escribir_texto(self.video, "graficos/paquetes.json", "{}")
        r = self.correr("--aplicar")
        self.assertEqual(r.returncode, 0, r.stderr)
        for rel, _tam in jpg + png:
            self.assertFalse((self.video / rel).exists(), rel)
        self.assertFalse((self.video / "graficos" / ".fondo").exists())
        for rel in ("graficos/index.html", "graficos/tomas.md", "graficos/paquetes.json"):
            self.assertTrue((self.video / rel).exists(), rel)
        self.assertEqual(
            [(b["ruta"], b["regenera"]) for b in self.limpieza()["limpiezas"][0]["borrados"]],
            [(rel, "B10b") for rel, _tam in sorted(
                jpg + png + [("graficos/.fondo/30/fondo.json", 0)])])
        self.assertEqual(self.lineas(self.correr("--aplicar")), ["NADA QUE LIMPIAR"])

    def test_nada_que_limpiar(self):
        """Video entregado sin ninguna carpeta de la tabla: NADA QUE LIMPIAR."""
        video = self.base / "solo final"
        escribir_texto(video, "video.md", "# video\n")
        escribir(video, "final/FINAL.mp4", 1234)
        escribir_texto(video, "final/REPORTE.md", "entregado\n")
        escribir_texto(video, "final/qa-final.json", '{"ok": true}')
        antes = foto(video)
        for extra in ((), ("--aplicar",)):
            r = self.correr(*extra, carpeta=video)
            self.assertEqual(r.returncode, 0, r.stderr)
            self.assertEqual(self.lineas(r), ["NADA QUE LIMPIAR"])
        self.assertEqual(foto(video), antes)


class TestFidelidad(Base):
    def test_hojas_y_cuadros_se_borran(self):
        """S-123: los medios de fidelidad/eventos/ se van con B10c; los .json quedan."""
        entregado(self.video)
        medios = [("fidelidad/eventos/cuadros/0001.jpg", 5),
                  ("fidelidad/eventos/hojas/eventos_01.png", 5)]
        for rel, tam in medios:
            escribir(self.video, rel, tam)
        for rel in ("fidelidad/fidelidad.json", "fidelidad/eventos/eventos.json"):
            escribir_texto(self.video, rel, "{}")
        r = self.correr()
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.lineas(r),
                         [linea_listado(rel, "B10c", tam) for rel, tam in medios] +
                         ["SE PUEDE LIMPIAR: 2 archivos, 0.0 MB (con --aplicar)"])
        self.assertEqual(self.correr("--aplicar").returncode, 0)
        for rel, _tam in medios:
            self.assertFalse((self.video / rel).exists(), rel)
        for rel in ("fidelidad/fidelidad.json", "fidelidad/eventos/eventos.json"):
            self.assertTrue((self.video / rel).exists(), rel)
        self.assertEqual([(b["ruta"], b["regenera"])
                          for b in self.limpieza()["limpiezas"][0]["borrados"]],
                         [(rel, "B10c") for rel, _tam in medios])

    def test_corte_sin_color_es_b08(self):
        """S-123: montaje/corte-sin-color.mp4 entra por la regla de montaje, etapa B08."""
        entregado(self.video)
        escribir(self.video, "montaje/corte-sin-color.mp4", 5)
        r = self.correr()
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.lineas(r)[0],
                         linea_listado("montaje/corte-sin-color.mp4", "B08", 5))


if __name__ == "__main__":
    unittest.main()
