"""Tests de S-012: componente Contador (A08).

Lógica pura: `src/logica/contador.ts` no es un módulo de React, así que se corre
tal cual con `node` (type stripping de Node 22) a través de `tests/contador_check.mjs`,
que imprime un JSON con los casos; las aserciones viven acá.
Visuales: `npx remotion still` + Pillow, contra el render real de la composición.
"""

import json
import subprocess
import unittest
from pathlib import Path

from PIL import Image, ImageChops

from estilo_fijo import props_fijos

RAIZ = Path(__file__).resolve().parents[1]
PROPS_REL = props_fijos("demo-contador.json", "texto")  # S-044: estilo fijo, no el real
PROPS = RAIZ / PROPS_REL
CHECK = RAIZ / "tests" / "contador_check.mjs"
MODULO_CABER = RAIZ / "src" / "logica" / "caber.ts"
SALIDA = RAIZ / "out"
PUBLIC_DIR = "../../estilos/servicios-digitales-pbt/marca"

# `caber.ts` es lógica pura sin React: se corre con node (type stripping) y el
# guion va embebido acá (como test_graficos) para no agregar un archivo puente.
GUION_CABER = """
const {caber} = await import(%s);
console.log(JSON.stringify({
  entra: caber(100, 200, 40, 0.7),
  justo: caber(200, 200, 40, 0.7),
  proporcional: caber(250, 200, 40, 0.7),
  piso: caber(4000, 200, 40, 0.7),
  piso_por_defecto: caber(4000, 200, 40)
}));
"""

# Del style-system.json de servicios-digitales-pbt (A07/A-016).
FONDO_OSCURO = "#111111"
ACENTO_PRINCIPAL = "#F26522"
TEXTO_SOBRE_OSCURO = "#FFFFFF"
ZONA_X = (65, 1015)  # zona_segura x0/x1
CENTRO_Y = 820  # contador.centro_y
BANDA_CIFRA = (700, 920)  # alrededor de centro_y
BANDA_ETIQUETA = (930, 1080)  # debajo de la cifra
FRANJA_CONTADOR = (600, 1090)  # todo el contador, cifra + etiqueta

# Cuadros de la demo (30 fps): 0 antes de 0,2 s; 8 apenas empezada la cuenta
# (0,27 s, ya con la entrada completa); 45 cuenta terminada (1,5 s);
# 72 después de la salida (2,2 s -> cuadro 68).
CUADRO_NADA = 0
CUADRO_MITAD = 8
CUADRO_FIN = 45
CUADRO_SALIDA = 72

VALOR = 3000000


def rgb(hexadecimal):
    h = hexadecimal.lstrip("#")
    return tuple(int(h[i : i + 2], 16) for i in (0, 2, 4))


def logica():
    """Corre el .ts con node y devuelve el JSON con los casos de la lógica pura."""
    r = subprocess.run(
        ["node", "--no-warnings", str(CHECK)],
        cwd=str(RAIZ),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=120,
    )
    if r.returncode != 0:
        raise AssertionError(
            "node no pudo correr contador.ts (%s):\n%s\n%s"
            % (r.returncode, (r.stdout or "")[-2000:], (r.stderr or "")[-2000:])
        )
    return json.loads(r.stdout)


def logica_caber():
    """Corre `caber.ts` con node y devuelve el JSON con los casos de la regla de achique."""
    r = subprocess.run(
        ["node", "--no-warnings", "--input-type=module", "-e", GUION_CABER % repr(MODULO_CABER.as_uri())],
        cwd=str(RAIZ),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=120,
    )
    if r.returncode != 0:
        raise AssertionError(
            "node no pudo correr caber.ts (%s):\n%s\n%s"
            % (r.returncode, (r.stdout or "")[-2000:], (r.stderr or "")[-2000:])
        )
    return json.loads(r.stdout.strip())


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
            "remotion falló (%s):\n%s\n%s"
            % (r.returncode, (r.stdout or "")[-3000:], (r.stderr or "")[-3000:])
        )
    return r


def props_con(nombre, cambios):
    """El contador con estilo fijo, con algunos campos pisados; ruta relativa a RAIZ."""
    props = json.loads(PROPS.read_text(encoding="utf-8"))
    props.update(cambios)
    SALIDA.mkdir(exist_ok=True)
    destino = SALIDA / (nombre + ".json")
    destino.write_text(json.dumps(props, ensure_ascii=False, indent=1), encoding="utf-8")
    return destino.relative_to(RAIZ).as_posix()


def still(nombre, frame, props=PROPS_REL):
    destino = SALIDA / nombre
    if destino.exists():
        destino.unlink()
    remotion_ok("still", "DemoContador", "out/" + nombre, "--frame=%d" % frame, "--props=" + props)
    return Image.open(destino).convert("RGB")


def mascara(im, color, tol, cerca):
    """Píxeles a menos de `tol` de `color` (cerca) o a más (cerca=False)."""
    fondo = Image.new("RGB", im.size, color)
    diferencia = ImageChops.difference(im, fondo).convert("L")
    return diferencia.point(lambda v: 255 if (v <= tol) == cerca else 0, mode="L")


def cuenta(im, color, tol, cerca=True):
    return mascara(im, color, tol, cerca).histogram()[255]


def bbox_color(im, color, tol, cerca=True):
    return mascara(im, color, tol, cerca).getbbox()


def bbox_texto(im):
    """Bounding box de todo lo que se separa del fondo (sombra incluida, tol 20)."""
    return bbox_color(im, rgb(FONDO_OSCURO), 20, cerca=False)


def banda(im, y):
    return im.crop((0, y[0], im.width, y[1]))


class TestContador(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        SALIDA.mkdir(exist_ok=True)
        cls.logica = logica()

    def test_1_formatear_al_estilo_chileno(self):
        f = self.logica["formatear"]
        self.assertEqual(f["millones"], "3.000.000", "miles con punto: %s" % f["millones"])
        self.assertEqual(f["decimal"], "1.234,5", "decimal con coma: %s" % f["decimal"])
        self.assertEqual(f["cero"], "0", "el cero no lleva separador: %s" % f["cero"])

    def test_2_formatear_numeros_grandes_y_separadores_del_estilo(self):
        f = self.logica["formatear"]
        self.assertEqual(
            f["miles_de_millones"], "1.234.567.890.123", "miles de millones: %s" % f["miles_de_millones"]
        )
        self.assertEqual(
            f["separadores_al_reves"], "1,234,567.89", "los separadores no salen del estilo: %s" % f["separadores_al_reves"]
        )

    def test_3_valor_creciente_clavado_en_los_extremos(self):
        v = self.logica["valor"]
        self.assertEqual(v["antes"], 0, "hay valor antes de inicio_s: %s" % v["antes"])
        self.assertEqual(v["final"], VALOR, "no llega exacto al valor final: %s" % v["final"])
        self.assertEqual(v["muy_despues"], VALOR, "el valor sigue contando despues del conteo: %s" % v["muy_despues"])
        self.assertEqual(v["texto_final"], "3.000.000", "el texto final no es el valor formateado: %s" % v["texto_final"])
        self.assertEqual(v["texto_despues"], "3.000.000", "el texto cambia despues del conteo: %s" % v["texto_despues"])

        p = self.logica["progreso"]
        self.assertEqual(p["antes"], 0.0)
        self.assertEqual(p["justo_en_inicio"], 0.0)
        self.assertEqual(p["justo_en_fin"], 1.0)
        self.assertEqual(p["despues"], 1.0)
        self.assertTrue(0.0 < p["mitad"] < 1.0, "la mitad no esta entre 0 y 1: %s" % p["mitad"])

        muestras = self.logica["muestras"]
        for t, valor in muestras:
            if t < 0.2:
                self.assertEqual(valor, 0, "hay valor en t=%s: %s" % (t, valor))
            if t >= 1.2:
                self.assertEqual(valor, VALOR, "el valor no esta clavado en t=%s: %s" % (t, valor))
        for (t1, v1), (t2, v2) in zip(muestras, muestras[1:]):
            self.assertLessEqual(v1, v2 + 1e-9, "el valor bajo de t=%s (%s) a t=%s (%s)" % (t1, v1, t2, v2))

    def test_4_cuadro_0_nada_alrededor_del_centro(self):
        im = still("contador-0.png", CUADRO_NADA)
        f = banda(im, FRANJA_CONTADOR)
        self.assertEqual(cuenta(f, rgb(ACENTO_PRINCIPAL), 12), 0, "hay acento_principal antes de la entrada")
        self.assertEqual(cuenta(f, rgb(TEXTO_SOBRE_OSCURO), 60), 0, "hay texto blanco antes de la entrada")

    def test_5_cuadro_45_cifra_y_etiqueta_dentro_de_la_zona(self):
        im = still("contador-45.png", CUADRO_FIN)
        self.assertGreater(cuenta(banda(im, BANDA_CIFRA), rgb(TEXTO_SOBRE_OSCURO), 60), 0, "no hay cifra en blanco")
        self.assertGreater(
            cuenta(banda(im, BANDA_ETIQUETA), rgb(ACENTO_PRINCIPAL), 12), 0, "no hay etiqueta en acento_principal"
        )

        caja = bbox_texto(im)
        self.assertIsNotNone(caja, "el cuadro 45 quedo vacio")
        izq, _, der, _ = caja
        self.assertGreaterEqual(izq, ZONA_X[0], "el contador se sale por la izquierda: %s" % (caja,))
        self.assertLessEqual(der, ZONA_X[1] + 1, "el contador se sale por la derecha: %s" % (caja,))

        centro = bbox_texto(banda(im, BANDA_CIFRA))
        self.assertIsNotNone(centro, "no hay cifra alrededor de centro_y")
        medio = (centro[1] + centro[3]) / 2 + BANDA_CIFRA[0]
        self.assertLessEqual(abs(medio - CENTRO_Y), 30, "la cifra no esta centrada en centro_y: %s" % medio)

    def test_6_cifra_mas_angosta_a_mitad_de_la_cuenta(self):
        im12 = still("contador-12.png", CUADRO_MITAD)
        im45 = still("contador-45.png", CUADRO_FIN)
        c12 = bbox_texto(banda(im12, BANDA_CIFRA))
        c45 = bbox_texto(banda(im45, BANDA_CIFRA))
        self.assertIsNotNone(c12, "no hay cifra en el cuadro 12")
        self.assertIsNotNone(c45, "no hay cifra en el cuadro 45")
        self.assertLessEqual(c12[2] - c12[0], c45[2] - c45[0], "la cifra no crece con la cuenta: %s vs %s" % (c12, c45))

    def test_7_cuadro_72_vacio(self):
        im = still("contador-72.png", CUADRO_SALIDA)
        f = banda(im, FRANJA_CONTADOR)
        self.assertEqual(cuenta(f, rgb(ACENTO_PRINCIPAL), 12), 0, "quedo acento_principal despues de la salida")
        self.assertEqual(cuenta(f, rgb(TEXTO_SOBRE_OSCURO), 60), 0, "quedo texto despues de la salida")

    def test_9_caber_entra_proporcional_o_piso(self):
        c = logica_caber()
        self.assertEqual(c["entra"], 40, "si entra, el tamano: %s" % c["entra"])
        self.assertEqual(c["justo"], 40, "si entra justo, el tamano: %s" % c["justo"])
        self.assertAlmostEqual(
            c["proporcional"], 32, places=6, msg="no entra: no es proporcional: %s" % c["proporcional"]
        )
        self.assertAlmostEqual(c["piso"], 28, places=6, msg="muy largo: no cae en el piso 0,7: %s" % c["piso"])
        self.assertAlmostEqual(
            c["piso_por_defecto"], 28, places=6, msg="el piso por defecto no es 0,7: %s" % c["piso_por_defecto"]
        )

    def test_10_cifra_gigante_respeta_el_piso_y_la_etiqueta_acompana(self):
        # 999.999.999.999.999 a 200 px no entra ni achicada al 70 %: la cifra cae en el piso.
        props = props_con("props-contador-piso", {"valor": 999999999999999})
        im = still("contador-piso.png", CUADRO_FIN, props)
        normal = still("contador-45.png", CUADRO_FIN)

        grande = bbox_texto(banda(im, (650, 912)))
        lleno = bbox_texto(banda(normal, (650, 912)))
        self.assertIsNotNone(grande, "no se renderizo la cifra gigante")
        self.assertIsNotNone(lleno, "no se renderizo la cifra normal")
        alto_grande = grande[3] - grande[1]
        alto_lleno = lleno[3] - lleno[1]
        self.assertLess(
            alto_grande, alto_lleno, "la cifra gigante no se achico: %s vs %s" % (alto_grande, alto_lleno)
        )
        self.assertGreaterEqual(
            alto_grande, 0.68 * alto_lleno, "la cifra bajo del piso del 70 %%: %s vs %s" % (alto_grande, alto_lleno)
        )

        etiqueta_grande = bbox_color(banda(im, (912, 1120)), rgb(ACENTO_PRINCIPAL), 12)
        etiqueta_llena = bbox_color(banda(normal, (912, 1120)), rgb(ACENTO_PRINCIPAL), 12)
        self.assertIsNotNone(etiqueta_grande, "no hay etiqueta debajo de la cifra gigante")
        self.assertIsNotNone(etiqueta_llena, "no hay etiqueta debajo de la cifra normal")
        hueco_grande = etiqueta_grande[1] + 912 - (grande[3] + 650)
        hueco_lleno = etiqueta_llena[1] + 912 - (lleno[3] + 650)
        self.assertLess(
            hueco_grande, hueco_lleno, "la etiqueta no acompano el achique: %s vs %s" % (hueco_grande, hueco_lleno)
        )

    def test_8_numero_gigante_se_achica_hasta_caber(self):
        # Extra (no pedido en el contrato): cubre la rama de ajuste de ancho.
        props = props_con("props-contador-gigante", {"valor": 1234567890123})
        im = still("contador-gigante.png", CUADRO_FIN, props)

        caja = bbox_texto(im)
        self.assertIsNotNone(caja, "no se renderizo la cifra gigante")
        self.assertGreaterEqual(caja[0], ZONA_X[0], "no se achico: %s" % (caja,))
        self.assertLessEqual(caja[2], ZONA_X[1] + 1, "no se achico: %s" % (caja,))


if __name__ == "__main__":
    unittest.main(verbosity=2)
