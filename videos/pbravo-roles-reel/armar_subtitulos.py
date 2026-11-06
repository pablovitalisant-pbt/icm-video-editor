# Subtitulos continuos del estilo de edicion (EDITING_STYLE §5): 1 a 3 palabras, cambian de golpe, sin animacion.
# Arma un proyecto HyperFrames aparte (videos/<id>/subtitulos) con el kit del estilo de graficos (clase k-subtitulo).
# Uso, desde la raiz del ICM: python videos/<id>/armar_subtitulos.py videos/<id> estilos/graficos/<slug>/kit
import json, os, shutil, sys, html

video, kit = sys.argv[1], sys.argv[2]
cortes = json.load(open(os.path.join(video, "montaje", "cortes.json"), encoding="utf-8"))
paquetes = json.load(open(os.path.join(video, "graficos", "paquetes.json"), encoding="utf-8"))
dur = float(cortes["resumen"]["duracion_s"])

# lo que la transcripcion automatica escribio mal (SCRIPT_LOCK manda)
CORRIGE = {"cloud": "Claude", "Cloud": "Claude", "sea": "se ha", "director": "Director", "técnico,": "Técnico,", "técnico": "Técnico",
           "programador,": "Programador,", "programador": "Programador"}
palabras = []
for p in sorted(cortes["palabras"], key=lambda p: p["montaje_inicio"]):
    t = p["texto"].strip()
    if t == "GPT." and palabras and palabras[-1]["t"] == "chat":
        palabras[-1]["t"] = "ChatGPT."
        continue
    palabras.append({"t": CORRIGE.get(t, t), "ini": p["montaje_inicio"], "fin": p["montaje_fin"]})
# mayuscula al empezar oracion
for i, p in enumerate(palabras):
    if i == 0 or palabras[i - 1]["t"][-1] in ".?!":
        p["t"] = p["t"][0].upper() + p["t"][1:]

SOLAS = {"herramienta", "trabajadores", "roles", "Claude", "ChatGPT.", "Codex.", "Programador,", "ejecuta.", "decides,"}
grupos, actual = [], []
def cierra():
    global actual
    if actual:
        grupos.append({"texto": " ".join(p["t"] for p in actual), "ini": actual[0]["ini"]})
        actual = []
for i, p in enumerate(palabras):
    if p["t"] in SOLAS:
        # una palabra corta suelta (una, como, o, el) se queda con la palabra fuerte
        if not (len(actual) == 1 and len(actual[0]["t"]) <= 4):
            cierra()
        actual.append(p); cierra(); continue
    largo = sum(len(q["t"]) + 1 for q in actual) + len(p["t"])
    if actual and (len(actual) >= 3 or largo > 16 or p["ini"] - actual[-1]["fin"] > 0.35):
        cierra()
    actual.append(p)
    if p["t"][-1] in ".?!,":
        cierra()
cierra()
# una palabra muy corta sola (y, o, el) pasa al grupo siguiente si entra
i = 0
while i < len(grupos) - 1:
    g, sig = grupos[i], grupos[i + 1]
    if " " not in g["texto"] and len(g["texto"]) <= 3 and g["texto"][-1] not in ".?!," and len(g["texto"]) + len(sig["texto"]) <= 18:
        sig["texto"] = g["texto"] + " " + sig["texto"]; sig["ini"] = g["ini"]; del grupos[i]
    else:
        i += 1
for g in grupos:
    g["texto"] = g["texto"].replace("sabes que", "sabes qué")
for i, g in enumerate(grupos):
    g["fin"] = grupos[i + 1]["ini"] if i + 1 < len(grupos) else min(dur, palabras[-1]["fin"] + 0.5)

# donde va: sobre la costura si hay pantalla partida (grafico con panel), abajo si no
partida = [(g["desde_s"], g["hasta_s"]) for g in paquetes["graficos"] if g.get("panel")]
def centro_y(t):
    # partida: 932 y no 960, para no tocar la zona de los ojos cuando la persona se inclina (qa_cara, 2026-10-04)
    return 932 if any(a <= t < b for a, b in partida) else 1190

out = os.path.join(video, "subtitulos")
os.makedirs(os.path.join(out, "compositions"), exist_ok=True)
if os.path.isdir(os.path.join(out, "estilo")):
    shutil.rmtree(os.path.join(out, "estilo"))
shutil.copytree(kit, os.path.join(out, "estilo"))

# un grupo que cruza un cambio de estado (partida <-> completa) se parte en dos apariciones, cada una en su lugar
bordes = sorted(set([a for a, b in partida] + [b for a, b in partida]))
tramos = []
for g in grupos:
    ini = g["ini"]
    for b in bordes:
        if ini + 0.05 < b < g["fin"] - 0.05:
            tramos.append({"texto": g["texto"], "ini": ini, "fin": b}); ini = b
    tramos.append({"texto": g["texto"], "ini": ini, "fin": g["fin"]})
grupos = tramos

filas, sets = [], []
for i, g in enumerate(grupos):
    y = centro_y(g["ini"] + 0.01)
    filas.append('    <div class="sub-fila" id="sub-%d" style="top: %dpx"><div class="k-subtitulo">%s</div></div>' % (i, y - 43, html.escape(g["texto"])))
    sets.append('        tl.set(S + "#sub-%d", { opacity: 1 }, %.3f);' % (i, g["ini"]))
    if g["fin"] < dur - 0.02:
        sets.append('        tl.set(S + "#sub-%d", { opacity: 0 }, %.3f);' % (i, g["fin"]))
comp = """<template id="sub-template">
  <div id="root" data-composition-id="sub" data-width="1080" data-height="1920" data-duration="%.3f">
%s
    <style>
    [data-composition-id="sub"] .sub-fila { position: absolute; left: 0; width: 1080px; height: 86px; display: flex; justify-content: center; align-items: center; opacity: 0; }
    </style>
    <script src="estilo/vendor/gsap.min.js"></script>
    <script>
      (function () {
        var S = '[data-composition-id="sub"] ';
        var tl = gsap.timeline({ paused: true });
%s
        tl.set({}, {}, %.3f);
        window.__timelines = window.__timelines || {};
        window.__timelines["sub"] = tl;
      })();
    </script>
  </div>
</template>
""" % (dur, "\n".join(filas), "\n".join(sets), dur)
open(os.path.join(out, "compositions", "sub.html"), "w", encoding="utf-8").write(comp)

index = """<!doctype html>
<html lang="es">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1080, height=1920" />
    <link rel="stylesheet" href="estilo/base.css" />
    <script src="estilo/vendor/gsap.min.js"></script>
    <style>
      * { margin: 0; padding: 0; box-sizing: border-box; }
      html, body { margin: 0; width: 1080px; height: 1920px; overflow: hidden; background: transparent; }
      #root { position: relative; width: 1080px; height: 1920px; overflow: hidden; }
      .capa { position: absolute; top: 0; left: 0; width: 100%%; height: 100%%; pointer-events: none; }
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-width="1080" data-height="1920" data-start="0" data-duration="%.3f">
      <div id="sub-capa" class="capa" data-composition-id="sub" data-composition-src="compositions/sub.html"
        data-start="0" data-duration="%.3f" data-track-index="1"></div>
      <script>
        window.__timelines = window.__timelines || {};
        const tl = gsap.timeline({ paused: true });
        window.__timelines["main"] = tl;
      </script>
    </div>
  </body>
</html>
""" % (dur, dur)
open(os.path.join(out, "index.html"), "w", encoding="utf-8").write(index)
json.dump({"duration": dur, "assertions": []}, open(os.path.join(out, "index.motion.json"), "w", encoding="utf-8"))
json.dump(grupos, open(os.path.join(out, "grupos.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("OK", len(grupos), "grupos ->", out)
print(" | ".join(g["texto"] for g in grupos))
