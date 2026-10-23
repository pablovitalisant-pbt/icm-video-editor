"""Tests de armar_plan.py (S-037): de los momentos visuales al plan de `Montaje` (B06-B07).

`cortes.json` sintético: las palabras con sus tiempos de montaje, sin audio ni video (el
ancla se resuelve contra `montaje_inicio`, no se mide nada). El `style-system.json` es el
real del estilo (se copia entero al plan). Carpetas temporales con espacios, tildes y ñ.
Nunca medios reales de Pablo.
"""

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
ARMAR = RAIZ / "armar_plan.py"
ESTILO = RAIZ.parents[1] / "estilos" / "edicion" / "servicios-digitales-pbt" / "style-system.json"

DURACION = 10.0
PALABRAS = [
    ("pues", 0.05, 0.30),
    ("La", 0.40, 0.60),
    ("inteligencia", 0.60, 1.10),
    ("artificial", 1.10, 1.50),
    ("NO", 1.60, 1.80),
    ("ELIMINA", 1.80, 2.20),
    ("necesidad", 2.50, 3.00),
    ("equipo", 3.10, 3.60),
    ("de", 3.70, 3.90),
    ("direccion", 3.90, 4.40),
    ("sino", 4.60, 4.90),
    ("que", 5.00, 5.20),
    ("cambia", 5.40, 5.90),
    ("equipo", 8.00, 8.50),
    ("hoy", 9.00, 9.30),
]


def cortes_json():
    return {"palabras": [{"texto": t, "raw_inicio": i, "raw_fin": f,
                          "montaje_inicio": i, "montaje_fin": f, "tramo": 1}
                         for t, i, f in PALABRAS],
            "segmentos": [], "resumen": {"duracion_s": DURACION}}


def base(**extra):
    vm = {"video": "demo", "estilo": "servicios-digitales-pbt", "formato": "reel",
          "video_archivo": "corte.mp4", "audio_archivo": "mezcla.wav",
          "encuadre": {"origen_y": 1.0, "cortes": [{"en": 0, "escala": 1.0}]},
          "fundido": True, "entrada_desenfoque": True, "momentos": []}
    vm.update(extra)
    return vm


class ArmarPlan(unittest.TestCase):
    def setUp(self):
        # Carpeta con espacios, tildes y ñ: la ruta de Windows que rompe todo.
        self.tmp = Path(tempfile.mkdtemp(prefix="plan ñ á "))
        self.cortes = self.tmp / "cortes.json"
        self.cortes.write_text(json.dumps(cortes_json(), ensure_ascii=False),
                               encoding="utf-8")

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def correr(self, vm, palabras=None, salida=None, marca=None):
        vm_path = self.tmp / "visual-moments.json"
        vm_path.write_text(json.dumps(vm, ensure_ascii=False, indent=2), encoding="utf-8")
        cortes = self.cortes
        if palabras is not None:
            cortes = self.tmp / "cortes-2.json"
            cortes.write_text(json.dumps({"palabras": palabras, "segmentos": [],
                                          "resumen": {"duracion_s": DURACION}},
                                         ensure_ascii=False), encoding="utf-8")
        salida = salida or (self.tmp / "salida")
        cmd = [sys.executable, str(ARMAR), str(vm_path), str(cortes), str(ESTILO), str(salida)]
        if marca is not None:
            cmd += ["--marca", str(marca)]
        r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8",
                           errors="replace")
        return r, salida

    def marca_json(self, datos, nombre="marca"):
        """Una `marca.json` en su carpeta; devuelve la ruta del archivo."""
        carpeta = self.tmp / nombre
        carpeta.mkdir(parents=True, exist_ok=True)
        archivo = carpeta / "marca.json"
        archivo.write_text(json.dumps(datos, ensure_ascii=False), encoding="utf-8")
        return archivo

    @staticmethod
    def un_momento():
        return {"n": 1, "desde": 0, "hasta": DURACION, "funcion": "HOOK",
                "texto_hablado": "-", "motivo": "-",
                "capas": [{"componente": "MaquinaEscribir", "props": {"texto": "X"}}]}

    def test_1_frase_clave_con_las_palabras_dichas(self):
        capa = {"componente": "FraseClave",
                "desde": {"palabra": "La", "desde_s": 0.3},
                "hasta": {"palabra": "sino", "desde_s": 4.0},
                "props": {"chica": "La inteligencia artificial", "fuerte": "NO ELIMINA"}}
        vm = base(momentos=[{"n": 1, "desde": {"palabra": "La", "desde_s": 0.3},
                             "hasta": {"palabra": "sino", "desde_s": 4.0},
                             "texto_hablado": "La inteligencia artificial no elimina",
                             "funcion": "HOOK", "motivo": "abre", "capas": [capa]}])
        r, salida = self.correr(vm)
        self.assertEqual(r.returncode, 0, r.stderr)
        plan = json.loads((salida / "plan.json").read_text(encoding="utf-8"))
        c = plan["capas"][0]
        self.assertEqual(c["desde_s"], 0.3)
        self.assertEqual(c["hasta_s"], 4.5)
        self.assertEqual(c["props"]["chica"],
                         [{"texto": "La", "inicio_s": 0.4},
                          {"texto": "inteligencia", "inicio_s": 0.6},
                          {"texto": "artificial", "inicio_s": 1.1}])
        self.assertEqual(c["props"]["fuerte"],
                         [{"texto": "NO", "inicio_s": 1.6},
                          {"texto": "ELIMINA", "inicio_s": 1.8}])
        self.assertEqual(c["props"]["salida_s"], 4.5)
        self.assertEqual(plan["video"]["duracion_s"], DURACION)
        self.assertEqual(plan["estilo"]["estilo"], "servicios-digitales-pbt")
        self.assertEqual(plan["audio"], {"archivo": "mezcla.wav"})
        self.assertEqual(plan["fundido"], {"fin_s": DURACION})

    def test_2_adelanto_nunca_negativo(self):
        capas = [{"componente": "MaquinaEscribir", "desde": {"palabra": "pues"},
                  "props": {"texto": "HOLA"}},
                 {"componente": "MaquinaEscribir", "desde": {"palabra": "hoy"},
                  "props": {"texto": "CHAU"}}]
        vm = base(momentos=[{"n": 1, "desde": 0, "hasta": DURACION, "funcion": "HOOK",
                             "texto_hablado": "-", "motivo": "-", "capas": capas}])
        r, salida = self.correr(vm)
        self.assertEqual(r.returncode, 0, r.stderr)
        plan = json.loads((salida / "plan.json").read_text(encoding="utf-8"))
        self.assertEqual(plan["capas"][0]["desde_s"], 0.0)     # 0,05 − 0,1 → 0
        self.assertEqual(plan["capas"][1]["desde_s"], 8.9)     # 9,00 − 0,1
        self.assertEqual(plan["capas"][0]["props"]["inicio_s"], 0.0)
        self.assertEqual(plan["capas"][1]["props"]["inicio_s"], 8.9)

    def test_3_palabra_repetida_toma_la_de_despues_del_ancla(self):
        capa = {"componente": "MaquinaEscribir",
                "desde": {"palabra": "equipo", "desde_s": 5.0}, "props": {"texto": "X"}}
        vm = base(momentos=[{"n": 1, "desde": 0, "hasta": DURACION, "funcion": "HOOK",
                             "texto_hablado": "-", "motivo": "-", "capas": [capa]}])
        r, salida = self.correr(vm)
        self.assertEqual(r.returncode, 0, r.stderr)
        plan = json.loads((salida / "plan.json").read_text(encoding="utf-8"))
        self.assertEqual(plan["capas"][0]["desde_s"], 7.9)     # el "equipo" de 8,0 s

    def test_4_lista_y_dos_columnas_con_anclas(self):
        panel = {"persona_ojos_y": 769, "capas": [
            {"componente": "Lista", "props": {"x0": 65, "y0": 520,
             "items": [{"texto": "Uno", "aparece": {"palabra": "hoy"}}]}}]}
        dos = {"componente": "DosColumnas", "props": {
            "izquierda": {"titulo": "ANTES", "titulo_aparece": {"palabra": "que",
                                                                "desde_s": 5.0},
                          "forma": "lista",
                          "items": [{"texto": "U", "aparece": {"palabra": "equipo",
                                                               "desde_s": 7.5}}]},
            "derecha": {"titulo": "AHORA", "titulo_aparece": {"palabra": "cambia",
                                                              "desde_s": 5.0},
                        "forma": "lista", "items": []}}}
        vm = base(momentos=[{"n": 1, "desde": 0, "hasta": DURACION, "funcion": "HOOK",
                             "texto_hablado": "-", "motivo": "-",
                             "capas": [dos], "paneles": [panel]}])
        r, salida = self.correr(vm)
        self.assertEqual(r.returncode, 0, r.stderr)
        plan = json.loads((salida / "plan.json").read_text(encoding="utf-8"))
        self.assertEqual(plan["paneles"][0]["desde_s"], 0)
        self.assertEqual(plan["paneles"][0]["hasta_s"], DURACION)
        self.assertEqual(plan["paneles"][0]["persona_ojos_y"], 769)
        item = plan["paneles"][0]["capas"][0]["props"]["items"][0]
        self.assertNotIn("aparece", item)
        self.assertEqual(item["aparece_s"], 8.9)               # 9,00 − 0,1
        izq = plan["capas"][0]["props"]["izquierda"]
        self.assertNotIn("titulo_aparece", izq)
        self.assertEqual(izq["titulo_aparece_s"], 4.9)         # 5,00 − 0,1
        self.assertEqual(izq["items"][0]["aparece_s"], 7.9)    # 8,00 − 0,1
        self.assertEqual(plan["capas"][0]["props"]["derecha"]["titulo_aparece_s"], 5.3)

    def test_5_efecto_y_capa_comparten_tiempo(self):
        capa = {"componente": "MaquinaEscribir",
                "desde": {"palabra": "cambia", "desde_s": 5.0}, "props": {"texto": "X"}}
        vm = base(momentos=[{"n": 1, "desde": 0, "hasta": DURACION, "funcion": "HOOK",
                             "texto_hablado": "-", "motivo": "-", "capas": [capa],
                             "efectos": [{"tipo": "ping",
                                          "en": {"palabra": "cambia", "desde_s": 5.0}}]}])
        r, salida = self.correr(vm)
        self.assertEqual(r.returncode, 0, r.stderr)
        plan = json.loads((salida / "plan.json").read_text(encoding="utf-8"))
        efectos = json.loads((salida / "efectos.json").read_text(encoding="utf-8"))
        self.assertEqual(efectos["efectos"], [{"tipo": "ping", "t": 5.3}])
        self.assertEqual(plan["capas"][0]["desde_s"], efectos["efectos"][0]["t"])

    def test_6_errores_juntos_y_nada_escrito(self):
        capas = [{"componente": "MaquinaEscribir", "desde": {"palabra": "inexistente"},
                  "props": {"texto": "X"}},
                 {"componente": "RotuloEnlace", "desde": 2.0, "hasta": 1.0,
                  "props": {"texto": "WEB"}}]
        vm = base(momentos=[{"n": 1, "desde": 0, "hasta": 3, "funcion": "HOOK",
                             "texto_hablado": "-", "motivo": "-", "capas": capas}])
        r, salida = self.correr(vm)
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertIn("inexistente", r.stderr)
        self.assertIn("momento 1", r.stderr)
        self.assertIn("hasta", r.stderr)
        self.assertFalse((salida / "plan.json").exists())
        self.assertFalse((salida / "efectos.json").exists())
        self.assertFalse((salida / "EDIT_PLAN.md").exists())

    def test_7_edit_plan_una_fila_por_momento(self):
        vm = base(encuadre={"origen_y": 1.0,
                            "cortes": [{"en": 0, "escala": 1.0},
                                       {"en": {"palabra": "hoy"}, "escala": 1.25}]},
                  momentos=[
                      {"n": 1, "desde": 0, "hasta": 3, "funcion": "HOOK",
                       "texto_hablado": "uno", "motivo": "a",
                       "capas": [{"componente": "MaquinaEscribir", "props":
                                  {"texto": "X"}}]},
                      {"n": 2, "desde": 3, "hasta": 7, "funcion": "CONTEXTO",
                       "texto_hablado": "dos", "motivo": "b",
                       "efectos": [{"tipo": "ping", "en": {"palabra": "que",
                                                           "desde_s": 5.0}}]},
                      {"n": 3, "desde": 7, "hasta": 9.5, "funcion": "CTA",
                       "texto_hablado": "tres", "motivo": "c"}])
        r, salida = self.correr(vm)
        self.assertEqual(r.returncode, 0, r.stderr)
        md = (salida / "EDIT_PLAN.md").read_text(encoding="utf-8")
        filas = [ln for ln in md.splitlines() if ln.startswith("|") and ln[2:3].isdigit()]
        self.assertEqual(len(filas), 3)
        self.assertIn("10,00", md)
        self.assertIn("2", md)                 # dos cambios de imagen
        self.assertIn("ping", md)
        self.assertEqual(plan_efectos(salida), [{"tipo": "ping", "t": 4.9}])


    def test_8_palabras_desordenadas_toma_la_primera_dicha(self):
        """`cortes.palabras` no viene ordenado por tiempo de montaje: el hook es el tramo 1
        aunque en el raw esté al final (así sale del piloto real). El ancla tiene que tomar
        la palabra más temprana del montaje, no la primera de la lista."""
        desordenadas = [{"texto": t, "raw_inicio": i, "raw_fin": f, "montaje_inicio": i,
                         "montaje_fin": f, "tramo": 99}
                        for t, i, f in [("hoy", 9.0, 9.3),      # el de más tarde, primero
                                        ("La", 0.4, 0.6),
                                        ("hoy", 2.0, 2.3),      # el de más temprano, después
                                        ("equipo", 8.0, 8.5)]]
        capas = [{"componente": "MaquinaEscribir", "desde": {"palabra": "La"},
                  "props": {"texto": "X"}},
                 {"componente": "MaquinaEscribir", "desde": {"palabra": "hoy"},
                  "props": {"texto": "Y"}}]
        vm = base(momentos=[{"n": 1, "desde": 0, "hasta": DURACION, "funcion": "HOOK",
                             "texto_hablado": "-", "motivo": "-", "capas": capas}])
        r, salida = self.correr(vm, palabras=desordenadas)
        self.assertEqual(r.returncode, 0, r.stderr)
        plan = json.loads((salida / "plan.json").read_text(encoding="utf-8"))
        self.assertEqual(plan["capas"][0]["desde_s"], 0.3)     # "La" de 0,40 s
        self.assertEqual(plan["capas"][1]["desde_s"], 1.9)     # "hoy" de 2,00 s, no la de 9,0


    def test_9_caja_se_copia_tal_cual_tambien_anidada(self):
        """S-038: `caja` va del visual-moments.json al plan sin tocarla, en la capa suelta
        y en la anidada en `Lienzo`."""
        caja = {"x": 65, "y": 700, "ancho": 950, "alto": 300,
                "alinear": "centro", "vertical": "centro"}
        anidada = {"x": 10, "y": 20, "ancho": 100, "alto": 50}
        capas = [
            {"componente": "MaquinaEscribir", "desde": {"palabra": "La"},
             "props": {"texto": "X"}, "caja": caja},
            {"componente": "Lienzo", "desde": {"palabra": "pues"},
             "props": {"fondo": "oscuro", "hijos": [
                 {"componente": "MaquinaEscribir", "props": {"texto": "Y"}, "caja": anidada}]}},
        ]
        vm = base(momentos=[{"n": 1, "desde": 0, "hasta": DURACION, "funcion": "HOOK",
                             "texto_hablado": "-", "motivo": "-", "capas": capas}])
        r, salida = self.correr(vm)
        self.assertEqual(r.returncode, 0, r.stderr)
        plan = json.loads((salida / "plan.json").read_text(encoding="utf-8"))
        self.assertEqual(plan["capas"][0]["caja"], caja)
        self.assertEqual(plan["capas"][1]["props"]["hijos"][0]["caja"], anidada)


    def test_10_solo_persona_true_llega_al_plan(self):
        """S-049: `"solo_persona": true` arriba de `visual-moments.json` sale en el plan
        (desde A-023 `Montaje` renderiza solo a la persona y los gráficos van aparte)."""
        vm = base(solo_persona=True, momentos=[
            {"n": 1, "desde": 0, "hasta": DURACION, "funcion": "HOOK",
             "texto_hablado": "-", "motivo": "-",
             "capas": [{"componente": "MaquinaEscribir", "props": {"texto": "X"}}]}])
        r, salida = self.correr(vm)
        self.assertEqual(r.returncode, 0, r.stderr)
        plan = json.loads((salida / "plan.json").read_text(encoding="utf-8"))
        self.assertIs(plan["solo_persona"], True)
        self.assertEqual(plan_efectos(salida), [])

    def test_11_sin_la_clave_o_false_el_plan_no_cambia(self):
        """S-049: sin la clave (o en `false`) el plan no la lleva y es idéntico byte a byte
        al de hoy: los videos ya hechos no cambian."""
        momento = {"n": 1, "desde": 0, "hasta": DURACION, "funcion": "HOOK",
                   "texto_hablado": "-", "motivo": "-",
                   "capas": [{"componente": "MaquinaEscribir", "props": {"texto": "X"}}]}
        sin_clave, salida_a = self.correr(base(momentos=[momento]),
                                          salida=self.tmp / "salida-sin")
        self.assertEqual(sin_clave.returncode, 0, sin_clave.stderr)
        con_false, salida_b = self.correr(base(solo_persona=False, momentos=[momento]),
                                          salida=self.tmp / "salida-false")
        self.assertEqual(con_false.returncode, 0, con_false.stderr)
        plan_a = json.loads((salida_a / "plan.json").read_text(encoding="utf-8"))
        plan_b = json.loads((salida_b / "plan.json").read_text(encoding="utf-8"))
        self.assertNotIn("solo_persona", plan_a)
        self.assertNotIn("solo_persona", plan_b)
        for nombre in ("plan.json", "efectos.json", "EDIT_PLAN.md"):
            self.assertEqual((salida_a / nombre).read_bytes(), (salida_b / nombre).read_bytes(),
                             nombre)

    def test_12_solo_persona_que_no_es_booleano_es_problema(self):
        """S-049: `"si"` y `1` no son booleanos: error, con los demás, y no escribe nada."""
        for valor in ("si", 1):
            with self.subTest(valor=valor):
                vm = base(solo_persona=valor, momentos=[
                    {"n": 1, "desde": 0, "hasta": DURACION, "funcion": "HOOK",
                     "texto_hablado": "-", "motivo": "-"}])
                salida = self.tmp / f"salida-malo-{valor}"
                r, _ = self.correr(vm, salida=salida)
                self.assertEqual(r.returncode, 1, r.stdout)
                self.assertIn("solo_persona", r.stderr)
                self.assertFalse(salida.exists())


    def test_13_zooms_y_camara_a_segundos_ordenados_y_con_sus_por_defecto(self):
        """S-119: `zooms` y `camara` se resuelven como el `zoom` viejo y salen ordenados por
        tiempo; lo que no viene se completa con el estilo (`escala`) o el valor por defecto."""
        escala = json.loads(ESTILO.read_text(encoding="utf-8"))["animacion"]["zoom_enfasis"]["escala_final"]
        zooms = [  # el de mas adelante primero: la salida va ordenada
            {"en": {"palabra": "cambia", "desde_s": 5.0},
             "hasta": {"palabra": "equipo", "desde_s": 7.5}, "origen_y": 0.3},
            {"en": {"palabra": "inteligencia", "desde_s": 0.3},
             "hasta": {"palabra": "NO", "desde_s": 1.0}, "origen_y": 0.4,
             "escala": 1.4, "tipo": "golpe"},
        ]
        camara = [{"tipo": "empuje", "desde": {"palabra": "pues"},
                   "hasta": {"palabra": "artificial", "desde_s": 0.9}}]
        vm = base(zooms=zooms, camara=camara, momentos=[
            {"n": 1, "desde": 0, "hasta": DURACION, "funcion": "HOOK",
             "texto_hablado": "-", "motivo": "-"}])
        r, salida = self.correr(vm)
        self.assertEqual(r.returncode, 0, r.stderr)
        plan = json.loads((salida / "plan.json").read_text(encoding="utf-8"))
        self.assertEqual(plan["zooms"], [
            {"inicio_s": 0.5, "hasta_s": 1.5, "origen_y": 0.4, "escala": 1.4, "tipo": "golpe"},
            {"inicio_s": 5.3, "hasta_s": 7.9, "origen_y": 0.3, "escala": escala, "tipo": "suave"},
        ])
        self.assertEqual(plan["camara"], [
            {"tipo": "empuje", "desde_s": 0.0, "hasta_s": 1.0,
             "intensidad": 0.5, "direccion": "derecha", "origen_y": 0.35}])

    def test_14_zooms_pisados_y_valores_malos_son_error_sin_escribir(self):
        """S-119: los errores de `zooms` y `camara` salen con los demas y no se escribe nada."""
        momento = {"n": 1, "desde": 0, "hasta": DURACION, "funcion": "HOOK",
                   "texto_hablado": "-", "motivo": "-"}
        pisados = [{"en": {"palabra": "inteligencia", "desde_s": 0.3},
                    "hasta": {"palabra": "necesidad", "desde_s": 2.4}, "origen_y": 0.35},
                   {"en": {"palabra": "NO"},
                    "hasta": {"palabra": "necesidad", "desde_s": 2.4}, "origen_y": 0.35}]
        casos = [
            ("pisados", base(zooms=pisados, momentos=[momento]), ("1.5", "2.4")),
            ("escala", base(zooms=[{"en": 0.5, "hasta": 1.5, "origen_y": 0.35, "escala": 2}],
                            momentos=[momento]), ("escala",)),
            ("tipo", base(camara=[{"tipo": "zoom-in", "desde": 0, "hasta": 2}],
                          momentos=[momento]), ("camara",)),
        ]
        for nombre, vm, esperados in casos:
            with self.subTest(caso=nombre):
                salida = self.tmp / ("salida-" + nombre)
                r, _ = self.correr(vm, salida=salida)
                self.assertEqual(r.returncode, 1, r.stdout)
                for texto in esperados:
                    self.assertIn(texto, r.stderr)
                self.assertFalse((salida / "plan.json").exists())
                self.assertFalse((salida / "efectos.json").exists())

    def test_15_un_plan_de_hoy_solo_suma_las_dos_listas_vacias(self):
        """S-119: un `visual-moments.json` con el `zoom` de siempre da el plan de hoy mas
        `zooms: []` y `camara: []` (los planes viejos se dibujan igual)."""
        zoom = {"en": {"palabra": "inteligencia", "desde_s": 0.3},
                "hasta": {"palabra": "NO", "desde_s": 1.0}, "origen_y": 0.35}
        momento = {"n": 1, "desde": 0, "hasta": DURACION, "funcion": "HOOK",
                   "texto_hablado": "-", "motivo": "-"}
        r, salida = self.correr(base(zoom=zoom, momentos=[momento]))
        self.assertEqual(r.returncode, 0, r.stderr)
        plan = json.loads((salida / "plan.json").read_text(encoding="utf-8"))
        self.assertEqual(plan["zoom"], {"inicio_s": 0.5, "hasta_s": 1.5, "origen_y": 0.35})
        self.assertEqual(plan["zooms"], [])
        self.assertEqual(plan["camara"], [])
        r2, salida2 = self.correr(base(zoom=zoom, zooms=[], camara=[], momentos=[momento]),
                                  salida=self.tmp / "salida-explicita")
        self.assertEqual(r2.returncode, 0, r2.stderr)
        for nombre in ("plan.json", "efectos.json", "EDIT_PLAN.md"):
            self.assertEqual((salida / nombre).read_bytes(), (salida2 / nombre).read_bytes(), nombre)


    def test_16_transiciones_resueltas_ordenadas_y_con_sus_por_defecto(self):
        """S-120: `transiciones` se resuelve como los demas anclas; salen ordenadas por su
        centro y lo que no viene se completa con el `dur_s` por defecto de cada tipo."""
        trans = [  # la de mas adelante primero: la salida va ordenada
            {"tipo": "destello", "en": {"palabra": "cambia", "desde_s": 5.0}},
            {"tipo": "barrido", "en": {"palabra": "artificial", "desde_s": 0.9},
             "dur_s": 0.4, "direccion": "derecha"},
            {"tipo": "zoom", "en": {"palabra": "necesidad"}},
        ]
        vm = base(transiciones=trans, momentos=[
            {"n": 1, "desde": 0, "hasta": DURACION, "funcion": "HOOK",
             "texto_hablado": "-", "motivo": "-"}])
        r, salida = self.correr(vm)
        self.assertEqual(r.returncode, 0, r.stderr)
        plan = json.loads((salida / "plan.json").read_text(encoding="utf-8"))
        self.assertEqual(plan["transiciones"], [
            {"tipo": "barrido", "centro_s": 1.0, "dur_s": 0.4, "direccion": "derecha"},
            {"tipo": "zoom", "centro_s": 2.4, "dur_s": 0.3, "direccion": "izquierda"},
            {"tipo": "destello", "centro_s": 5.3, "dur_s": 0.2, "direccion": "izquierda"},
        ])

    def test_17_transiciones_que_se_pisan_o_mal_son_error_sin_escribir(self):
        """S-120: dos que se pisan, una que pisa la `luz`, `dur_s` fuera de [0,1; 1,0] y un
        `tipo` desconocido salen juntos y no se escribe nada."""
        momento = {"n": 1, "desde": 0, "hasta": DURACION, "funcion": "HOOK",
                   "texto_hablado": "-", "motivo": "-"}
        trans = [
            {"tipo": "destello", "en": 2.4},                    # [2,3; 2,5]
            {"tipo": "fundido_negro", "en": 2.5, "dur_s": 0.4},  # [2,3; 2,7] se pisa
            {"tipo": "zoom", "en": 5.3},                         # [5,15; 5,45] pisa la luz
            {"tipo": "desenfoque", "en": 7.0, "dur_s": 2},       # fuera de [0,1; 1,0]
            {"tipo": "giro", "en": 8.0},                         # tipo desconocido
        ]
        vm = base(transiciones=trans, luz={"en": {"palabra": "cambia", "desde_s": 5.0}},
                  momentos=[momento])
        salida = self.tmp / "salida-trans-malas"
        r, _ = self.correr(vm, salida=salida)
        self.assertEqual(r.returncode, 1, r.stdout)
        for texto in ("transici", "pisa", "luz", "dur_s", "giro"):
            self.assertIn(texto, r.stderr)
        self.assertFalse((salida / "plan.json").exists())
        self.assertFalse((salida / "efectos.json").exists())
        self.assertFalse((salida / "EDIT_PLAN.md").exists())

    def test_18_sin_transiciones_el_plan_de_hoy_solo_suma_la_lista_vacia(self):
        """S-120: un `visual-moments.json` sin `transiciones` da el plan de hoy mas
        `transiciones: []` (y lo mismo que con la clave explicita vacia)."""
        momento = {"n": 1, "desde": 0, "hasta": DURACION, "funcion": "HOOK",
                   "texto_hablado": "-", "motivo": "-"}
        r, salida = self.correr(base(momentos=[momento]))
        self.assertEqual(r.returncode, 0, r.stderr)
        plan = json.loads((salida / "plan.json").read_text(encoding="utf-8"))
        self.assertEqual(plan["transiciones"], [])
        r2, salida2 = self.correr(base(transiciones=[], momentos=[momento]),
                                  salida=self.tmp / "salida-explicita-n")
        self.assertEqual(r2.returncode, 0, r2.stderr)
        for nombre in ("plan.json", "efectos.json", "EDIT_PLAN.md"):
            self.assertEqual((salida / nombre).read_bytes(), (salida2 / nombre).read_bytes(),
                             nombre)


    def test_19_sin_marca_el_plan_no_cambia(self):
        """S-127: sin `--marca` el plan no lleva la clave `marca` y el `estilo` es el archivo
        del estilo tal cual (nada de la marca se cuela)."""
        r, salida = self.correr(base(momentos=[self.un_momento()]))
        self.assertEqual(r.returncode, 0, r.stderr)
        plan = json.loads((salida / "plan.json").read_text(encoding="utf-8"))
        original = json.loads(ESTILO.read_text(encoding="utf-8"))
        self.assertNotIn("marca", plan)
        self.assertEqual(plan["estilo"], original)

    def test_20_marca_pone_sus_colores_y_sus_letras_y_deja_la_gramatica(self):
        """S-127: los colores por rol y las letras de la marca reemplazan a los del estilo;
        los demas colores, `texto`, `animacion`, `formatos` y `audio` quedan iguales; la ruta
        de la carpeta de la marca sale en `plan["marca"]`."""
        archivo = self.marca_json({
            "colores": {"acento_principal": {"hex": "#ABCDEF"}, "fondo_oscuro": "#010203"},
            "tipografias": {"titulos": {"familia": "Nueva Titulos", "archivo": "fuentes/n.ttf",
                                        "rango_peso": "100 700"}}})
        r, salida = self.correr(base(momentos=[self.un_momento()]), marca=archivo)
        self.assertEqual(r.returncode, 0, r.stderr)
        plan = json.loads((salida / "plan.json").read_text(encoding="utf-8"))
        original = json.loads(ESTILO.read_text(encoding="utf-8"))
        self.assertEqual(plan["marca"], str(archivo.parent))
        estilo = plan["estilo"]
        self.assertEqual(estilo["colores"]["acento_principal"], "#ABCDEF")
        self.assertEqual(estilo["colores"]["fondo_oscuro"], "#010203")
        self.assertEqual(estilo["colores"]["texto_secundario"],
                         original["colores"]["texto_secundario"])
        self.assertEqual(estilo["tipografias"]["titulos"]["familia"], "Nueva Titulos")
        self.assertEqual(estilo["tipografias"]["titulos"]["archivo"], "fuentes/n.ttf")
        self.assertEqual(estilo["tipografias"]["titulos"]["rango_peso"], "100 700")
        self.assertEqual(estilo["tipografias"]["titulos"]["peso"],
                         original["tipografias"]["titulos"]["peso"])
        self.assertEqual(estilo["tipografias"]["titulos"]["mayusculas"],
                         original["tipografias"]["titulos"]["mayusculas"])
        self.assertEqual(estilo["tipografias"]["texto"], original["tipografias"]["texto"])
        self.assertEqual(estilo["animacion"], original["animacion"])
        self.assertEqual(estilo["formatos"], original["formatos"])
        self.assertEqual(estilo["audio"], original["audio"])

    def test_21_marca_con_familia_sin_archivo_avisa_y_deja_la_del_estilo(self):
        """S-127: `texto` con familia pero sin `archivo` no se cambia y sale el AVISO."""
        archivo = self.marca_json({"tipografias": {"texto": {"familia": "Otra"}}})
        r, salida = self.correr(base(momentos=[self.un_momento()]), marca=archivo)
        self.assertEqual(r.returncode, 0, r.stderr)
        plan = json.loads((salida / "plan.json").read_text(encoding="utf-8"))
        original = json.loads(ESTILO.read_text(encoding="utf-8"))
        self.assertEqual(plan["estilo"]["tipografias"]["texto"], original["tipografias"]["texto"])
        self.assertIn("AVISO", r.stderr)
        self.assertIn("texto", r.stderr)

    def test_22_rol_de_la_marca_que_el_estilo_no_tiene_se_agrega(self):
        """S-127: un rol nuevo de la marca entra a `colores` sin sacar los del estilo."""
        archivo = self.marca_json({"colores": {"nuevo_rol": "#123456"}})
        r, salida = self.correr(base(momentos=[self.un_momento()]), marca=archivo)
        self.assertEqual(r.returncode, 0, r.stderr)
        plan = json.loads((salida / "plan.json").read_text(encoding="utf-8"))
        original = json.loads(ESTILO.read_text(encoding="utf-8"))
        self.assertEqual(plan["estilo"]["colores"]["nuevo_rol"], "#123456")
        for rol, hex_ in original["colores"].items():
            self.assertEqual(plan["estilo"]["colores"][rol], hex_, rol)

    def test_23_marca_que_no_existe_codigo_dos_y_nada_escrito(self):
        """S-127: `--marca` a un archivo que no existe deja salir con 2 y no escribe el plan;
        con una marca buena, en cambio, sale bien."""
        buena = self.marca_json({"colores": {"acento_principal": "#000000"}}, nombre="marca-ok")
        r_ok, _ = self.correr(base(momentos=[self.un_momento()]), marca=buena,
                              salida=self.tmp / "salida-ok")
        self.assertEqual(r_ok.returncode, 0, r_ok.stderr)
        falta = self.tmp / "no-existe" / "marca.json"
        salida = self.tmp / "salida-marca-falta"
        r, _ = self.correr(base(momentos=[self.un_momento()]), marca=falta, salida=salida)
        self.assertEqual(r.returncode, 2, r.stdout)
        self.assertFalse((salida / "plan.json").exists())
        self.assertFalse((salida / "efectos.json").exists())
        self.assertFalse((salida / "EDIT_PLAN.md").exists())

    def test_24_marca_en_carpeta_con_espacio_tilde_y_ene(self):
        """S-127: la ruta de la marca con espacio, tilde y ñ funciona igual."""
        archivo = self.marca_json({"colores": {"acento_principal": "#FEDCBA"}},
                                  nombre="marca ñ á")
        r, salida = self.correr(base(momentos=[self.un_momento()]), marca=archivo)
        self.assertEqual(r.returncode, 0, r.stderr)
        plan = json.loads((salida / "plan.json").read_text(encoding="utf-8"))
        self.assertEqual(plan["estilo"]["colores"]["acento_principal"], "#FEDCBA")
        self.assertEqual(plan["marca"], str(archivo.parent))


    def test_25_broll_anclado_a_palabras_sale_en_el_plan(self):
        """S-154: la clave `broll` de un momento sale en `plan.json` como
        `{src, desde_s, hasta_s}`, con las anclas resueltas como las demás (0,1 s antes de
        la palabra); sin `desde`/`hasta` la ventana es la del momento."""
        m1 = {"n": 1, "desde": 0, "hasta": 0.3, "funcion": "HOOK",
              "texto_hablado": "-", "motivo": "-"}
        m2 = {"n": 2, "desde": {"palabra": "La", "desde_s": 0.3},
              "hasta": {"palabra": "sino", "desde_s": 4.0}, "funcion": "CONTEXTO",
              "texto_hablado": "-", "motivo": "-",
              "broll": {"tipo": "ia", "que": "una mano", "prompt": "x",
                        "desde": {"palabra": "inteligencia", "desde_s": 0.5},
                        "hasta": {"palabra": "NO", "desde_s": 1.5}}}
        m3 = {"n": 3, "desde": 4.5, "hasta": DURACION, "funcion": "CIERRE",
              "texto_hablado": "-", "motivo": "-",
              "broll": {"tipo": "propio", "que": "un plano", "archivo": "x.mp4"}}
        r, salida = self.correr(base(momentos=[m1, m2, m3]))
        self.assertEqual(r.returncode, 0, r.stderr)
        plan = json.loads((salida / "plan.json").read_text(encoding="utf-8"))
        self.assertEqual(plan["broll"], [
            {"src": "broll/m2.mp4", "desde_s": 0.5, "hasta_s": 1.5},
            {"src": "broll/m3.mp4", "desde_s": 4.5, "hasta_s": DURACION}])
        md = (salida / "EDIT_PLAN.md").read_text(encoding="utf-8")
        self.assertIn("b-roll ia", md)
        self.assertIn("una mano", md)
        self.assertIn("b-roll propio", md)

    def test_26_sin_broll_el_plan_es_el_de_hoy(self):
        """S-154: sin `broll` el `plan.json` no lleva la clave y tiene exactamente las
        claves de hoy; el `EDIT_PLAN.md` no nombra ningún b-roll."""
        momento = {"n": 1, "desde": 0, "hasta": DURACION, "funcion": "HOOK",
                   "texto_hablado": "-", "motivo": "-",
                   "capas": [{"componente": "MaquinaEscribir", "props": {"texto": "X"}}]}
        r, salida = self.correr(base(momentos=[momento]))
        self.assertEqual(r.returncode, 0, r.stderr)
        plan = json.loads((salida / "plan.json").read_text(encoding="utf-8"))
        self.assertNotIn("broll", plan)
        self.assertEqual(set(plan), {
            "estilo", "formato", "video", "audio", "encuadre", "zoom", "zooms", "camara",
            "transiciones", "paneles", "capas", "luz", "fundido", "entrada_desenfoque"})
        md = (salida / "EDIT_PLAN.md").read_text(encoding="utf-8")
        self.assertNotIn("b-roll", md)

    def test_27_broll_invertido_o_fuera_del_video_es_error_sin_escribir(self):
        """S-154: `hasta` ≤ `desde` (también con anclas) o la ventana fuera de [0, duración]
        salen con los demás errores y no se escribe nada."""
        casos = [
            ("invertido", {"tipo": "ia", "que": "x", "desde": 3.0, "hasta": 2.0}),
            ("fuera", {"tipo": "ia", "que": "x", "desde": 9.0, "hasta": 11.0}),
            ("anclas-al-revés", {"tipo": "ia", "que": "x",
                                 "desde": {"palabra": "NO", "desde_s": 1.5},
                                 "hasta": {"palabra": "inteligencia", "desde_s": 0.5}}),
        ]
        for nombre, broll in casos:
            with self.subTest(caso=nombre):
                vm = base(momentos=[
                    {"n": 1, "desde": 0, "hasta": DURACION, "funcion": "HOOK",
                     "texto_hablado": "-", "motivo": "-", "broll": broll}])
                salida = self.tmp / ("salida-broll-" + nombre)
                r, _ = self.correr(vm, salida=salida)
                self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
                self.assertIn("b-roll", r.stderr)
                self.assertFalse((salida / "plan.json").exists())
                self.assertFalse((salida / "efectos.json").exists())
                self.assertFalse((salida / "EDIT_PLAN.md").exists())


def plan_efectos(salida):
    return json.loads((salida / "efectos.json").read_text(encoding="utf-8"))["efectos"]


if __name__ == "__main__":
    unittest.main()
