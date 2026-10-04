"""Tests de desenfoque.py (S-081): promedio de subcuadros sobre una capa de gráficos
renderizada a un múltiplo de los cuadros por segundo finales, para darle desenfoque de
movimiento. Capas sintéticas con numpy codificadas por tubería con FFmpeg; nunca videos
reales. Carpetas temporales con espacios, tilde y ñ.
"""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np

RAIZ = Path(__file__).resolve().parents[1]
SCRIPT = RAIZ / "desenfoque.py"
ANCHO, ALTO = 160, 120


def ffmpeg(args, entrada=None):
    r = subprocess.run(["ffmpeg", "-y", "-v", "error"] + args,
                       input=entrada, capture_output=True)
    if r.returncode != 0:
        raise RuntimeError("ffmpeg falló: " + r.stderr.decode("utf-8", "replace"))
    return r


def codificar(cuadros, fps, destino):
    """Cuadros RGBA (numpy) por tubería → VP9 con transparencia."""
    crudo = b"".join(np.ascontiguousarray(c, np.uint8).tobytes() for c in cuadros)
    ffmpeg(["-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{ANCHO}x{ALTO}",
            "-r", str(fps), "-i", "-", "-c:v", "libvpx-vp9",
            "-pix_fmt", "yuva420p", "-auto-alt-ref", "0", "-b:v", "0",
            "-crf", "24", str(destino)], entrada=crudo)


def decodificar(ruta):
    """VP9 con transparencia → cuadros RGBA (numpy). libvpx-vp9 antes de -i."""
    r = subprocess.run(["ffmpeg", "-v", "error", "-c:v", "libvpx-vp9",
                        "-i", str(ruta), "-f", "rawvideo", "-pix_fmt", "rgba", "-"],
                       capture_output=True)
    if r.returncode != 0 or not r.stdout:
        raise RuntimeError("no se pudo decodificar: "
                           + r.stderr.decode("utf-8", "replace"))
    return np.frombuffer(r.stdout, np.uint8).reshape(-1, ALTO, ANCHO, 4)


def caja(x, ancho=40, alto=20):
    """Cuadro transparente con una caja roja opaca."""
    cuadro = np.zeros((ALTO, ANCHO, 4), np.uint8)
    cuadro[50:50 + alto, x:x + ancho] = [255, 0, 0, 255]
    return cuadro


def movil(n, paso=8, x0=10):
    """n cuadros de una caja que avanza `paso` px por cuadro."""
    return [caja(x0 + paso * i) for i in range(n)]


def rampa(fila):
    """Ancho de la transición de alfa en cada borde: de casi 0 a casi el máximo."""
    tope = int(fila.max())
    dentro = np.flatnonzero(fila >= 10)
    llenos = np.flatnonzero(fila >= tope - 10)
    if len(dentro) == 0 or len(llenos) == 0:
        return 0, 0
    return int(llenos[0] - dentro[0]), int(dentro[-1] - llenos[-1])


class Base(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.dir = Path(tempfile.mkdtemp(prefix="prueba ~ ñ "))

    def correr(self, entrada, nombre, *extra):
        salida = self.dir / nombre
        r = subprocess.run([sys.executable, str(SCRIPT), str(entrada), str(salida),
                            *extra],
                           capture_output=True, text=True, encoding="utf-8",
                           errors="replace")
        return r, salida

    def leer_json(self, salida):
        return json.loads(Path(str(salida) + ".json").read_text(encoding="utf-8"))


class TestDesenfoque(Base):

    def test_1_humo(self):
        """1 s a 120 fps → 30 cuadros a 30 fps con transparencia y JSON completo."""
        entrada = self.dir / "humo 1s.webm"
        codificar([caja(40)] * 120, 120, entrada)
        r, salida = self.correr(entrada, "humo-out.webm", "--obturador", "360")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("OK", r.stdout)
        cuadros = decodificar(salida)
        self.assertEqual(cuadros.shape[0], 30)
        self.assertLess(int(cuadros[..., 3].min()), 255)  # hay transparencia
        datos = self.leer_json(salida)
        for clave in ("entrada", "fps_entrada", "fps", "subcuadros", "usados",
                      "obturador", "cuadros", "ancho", "alto", "duracion_s"):
            self.assertIn(clave, datos, clave)
        self.assertEqual(datos["fps_entrada"], 120)
        self.assertEqual(datos["fps"], 30)
        self.assertEqual(datos["subcuadros"], 4)
        self.assertEqual(datos["usados"], 4)
        self.assertEqual(datos["obturador"], 360)
        self.assertEqual(datos["cuadros"], 30)
        self.assertEqual((datos["ancho"], datos["alto"]), (ANCHO, ALTO))
        self.assertAlmostEqual(datos["duracion_s"], 1.0, delta=0.05)

    def test_2_capa_quieta(self):
        """Una caja que no se mueve sale igual: el promedio no la cambia."""
        entrada = self.dir / "quieta.webm"
        fijo = caja(40)
        codificar([fijo] * 8, 120, entrada)
        base = decodificar(entrada)
        r, salida = self.correr(entrada, "quieta-out.webm")
        self.assertEqual(r.returncode, 0, r.stderr)
        cuadros = decodificar(salida)
        self.assertEqual(cuadros.shape[0], 2)
        for cuadro in cuadros:
            dif = np.abs(cuadro.astype(int) - base[0].astype(int)).mean()
            self.assertLess(dif, 3, dif)

    def test_3_obturador_360_rampa(self):
        """Obturador 360 con K = 4: rampa de 24 px en los dos bordes y centro opaco."""
        entrada = self.dir / "movil.webm"
        codificar(movil(8), 120, entrada)
        r, salida = self.correr(entrada, "movil360.webm", "--obturador", "360")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.leer_json(salida)["usados"], 4)
        fila = decodificar(salida)[0, 60, :, 3].astype(int)
        izquierda, derecha = rampa(fila)
        self.assertAlmostEqual(izquierda, 24, delta=8)
        self.assertAlmostEqual(derecha, 24, delta=8)
        self.assertGreaterEqual(int(fila.max()), 250)

    def test_4_color_del_borde(self):
        """Donde el alfa es parcial el borde sigue rojo, no se oscurece."""
        entrada = self.dir / "color.webm"
        codificar(movil(8), 120, entrada)
        r, salida = self.correr(entrada, "color360.webm", "--obturador", "360")
        self.assertEqual(r.returncode, 0, r.stderr)
        cuadro = decodificar(salida)[0]
        alfa = cuadro[:, :, 3]
        zona = (alfa >= 60) & (alfa <= 200)
        self.assertGreater(int(zona.sum()), 0)
        rojo = cuadro[:, :, 0][zona].astype(int)
        verde = cuadro[:, :, 1][zona].astype(int)
        azul = cuadro[:, :, 2][zona].astype(int)
        self.assertGreaterEqual(int(rojo.min()), 200, int(rojo.min()))
        self.assertLessEqual(int(verde.max()), 60, int(verde.max()))
        self.assertLessEqual(int(azul.max()), 60, int(azul.max()))

    def test_5_obturador_180_mitad(self):
        """Obturador 180 con K = 4: usados 2 y la rampa mide la mitad."""
        entrada = self.dir / "half.webm"
        codificar(movil(8), 120, entrada)
        r360, s360 = self.correr(entrada, "half360.webm", "--obturador", "360")
        self.assertEqual(r360.returncode, 0, r360.stderr)
        fila360 = decodificar(s360)[0, 60, :, 3].astype(int)
        r180, s180 = self.correr(entrada, "half180.webm", "--obturador", "180")
        self.assertEqual(r180.returncode, 0, r180.stderr)
        self.assertEqual(self.leer_json(s180)["usados"], 2)
        fila180 = decodificar(s180)[0, 60, :, 3].astype(int)
        ancho360 = rampa(fila360)[0]
        ancho180 = rampa(fila180)[0]
        self.assertAlmostEqual(ancho180, ancho360 / 2, delta=8)

    def test_6_k_uno(self):
        """Entrada a 30 fps: mismos cuadros y la misma imagen."""
        entrada = self.dir / "k1.webm"
        codificar(movil(4, paso=4), 30, entrada)
        base = decodificar(entrada)
        r, salida = self.correr(entrada, "k1-out.webm")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(self.leer_json(salida)["subcuadros"], 1)
        cuadros = decodificar(salida)
        self.assertEqual(cuadros.shape[0], base.shape[0])
        dif = np.abs(cuadros.astype(int) - base.astype(int)).mean()
        self.assertLess(dif, 3, dif)

    def test_7_fps_que_no_dividen(self):
        """Entrada a 50 fps con --fps 30: K no es entero, código 2 y sin salida."""
        entrada = self.dir / "cincuenta.webm"
        codificar([caja(40)] * 4, 50, entrada)
        r, salida = self.correr(entrada, "cincuenta-out.webm")
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn("50", r.stdout + r.stderr)
        self.assertIn("30", r.stdout + r.stderr)
        self.assertFalse(salida.exists())
        self.assertFalse(Path(str(salida) + ".json").exists())

    def test_8_corrupta_e_inexistente(self):
        """Entrada corrupta o que no existe: código 2 y sin salida ni temporales."""
        corrupta = self.dir / "corrupta.webm"
        corrupta.write_bytes(b"no es un video" * 20)
        r, salida = self.correr(corrupta, "corrupta-out.webm")
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn("corrupta", r.stdout + r.stderr)  # el mensaje nombra la ruta
        self.assertFalse(salida.exists())
        self.assertFalse(Path(str(salida) + ".json").exists())
        falta = self.dir / "falta ñ.webm"
        r2, salida2 = self.correr(falta, "falta-out.webm")
        self.assertEqual(r2.returncode, 2, r2.stdout + r2.stderr)
        self.assertIn("falta", r2.stdout + r2.stderr)
        self.assertFalse(salida2.exists())
        self.assertFalse(Path(str(salida2) + ".json").exists())
        restos = [p.name for p in self.dir.iterdir()
                  if p.name.startswith("corrupta-out") or p.name.startswith("falta-out")]
        self.assertEqual(restos, [])

    def test_9_rutas_con_espacios_tilde_y_ñ(self):
        entrada = self.dir / "capa rápida ñ.webm"
        codificar([caja(40)] * 8, 120, entrada)
        r, salida = self.correr(entrada, "salida desenfocada ñ.webm")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertTrue(salida.exists())
        self.assertTrue(Path(str(salida) + ".json").exists())
        self.assertEqual(decodificar(salida).shape[0], 2)

    def test_10_idempotente(self):
        entrada = self.dir / "idem.webm"
        codificar([caja(40)] * 8, 120, entrada)
        r1, salida = self.correr(entrada, "idem-out.webm")
        self.assertEqual(r1.returncode, 0, r1.stderr)
        json1 = Path(str(salida) + ".json").read_text(encoding="utf-8")
        cuadros1 = decodificar(salida).shape[0]
        r2, _ = self.correr(entrada, "idem-out.webm")
        self.assertEqual(r2.returncode, 0, r2.stderr)
        json2 = Path(str(salida) + ".json").read_text(encoding="utf-8")
        cuadros2 = decodificar(salida).shape[0]
        self.assertEqual(json1, json2)
        self.assertEqual(cuadros1, cuadros2)

    def test_11_promediar(self):
        """La función pura: el color se divide por el alfa promedio, no por N."""
        sys.path.insert(0, str(RAIZ))
        try:
            import desenfoque
        finally:
            sys.path.remove(str(RAIZ))

        transparente = np.zeros((ALTO, ANCHO, 4), np.uint8)
        rojo = caja(40)
        mezcla = desenfoque.promediar([transparente, rojo])
        self.assertEqual(mezcla.dtype, np.uint8)
        self.assertEqual(mezcla.shape, (ALTO, ANCHO, 4))
        self.assertAlmostEqual(int(mezcla[60, 60, 3]), 128, delta=1)
        self.assertEqual(int(mezcla[60, 60, 0]), 255)
        self.assertEqual(int(mezcla[60, 60, 1]), 0)
        self.assertEqual(int(mezcla[60, 60, 2]), 0)
        self.assertEqual(int(mezcla[10, 10, 3]), 0)
        igual = desenfoque.promediar([rojo, rojo])
        self.assertTrue(np.array_equal(igual, rojo))

    def test_12_obturador_por_defecto(self):
        """Sin --obturador el obturador es 180: usados 2 de 4 subcuadros."""
        entrada = self.dir / "defecto.webm"
        codificar(movil(8), 120, entrada)
        r, salida = self.correr(entrada, "defecto-out.webm")
        self.assertEqual(r.returncode, 0, r.stderr)
        datos = self.leer_json(salida)
        self.assertEqual(datos["subcuadros"], 4)
        self.assertEqual(datos["obturador"], 180)
        self.assertEqual(datos["usados"], 2)
        self.assertIn("2 de 4 subcuadros", r.stdout)


if __name__ == "__main__":
    unittest.main()
