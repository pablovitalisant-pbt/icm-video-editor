"""Control automático de que ningún gráfico tape la cara del candidato (B11, S-046).

Renderiza el mismo plan con `solo_persona` (sin ningún gráfico) a escala chica, detecta
la cara en ese video (YuNet, el modelo de `rostro.py`) y mide, cada `--cada` s, qué
fracción de la ZONA DE LOS RASGOS cambia en el candidato (ojos y boca con margen: lo que
tapaba frente, barbilla o barba no cuenta; un lienzo a pantalla completa tampoco). Los
tramos que pasan `--umbral` se imprimen con las capas del plan que caen ahí.

Uso:
  python qa_cara.py <candidato.mp4> <plan.json> <carpeta_publica> <salida.json>
       [--cada 0.5] [--umbral 0.03] [--escala 0.25] [--cara-fija x,y,ancho,alto]
"""

import argparse
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

import cv2
import numpy as np

from rostro import MODELO, UMBRAL_CARA

RAIZ = Path(__file__).resolve().parent          # _sistema/herramientas
REMOTION = RAIZ.parent / "remotion"
LIENZO_ANCHO, LIENZO_ALTO = 1080, 1920
UMBRAL_PX = 40                                   # diferencia por canal que cuenta como "cambió"
PANTALLA_COMPLETA = 0.60                         # fracción del cuadro que ya no es "tapar"


class ErrorQa(Exception):
    """Falla esperada: mensaje por stderr y código 2."""


def tamano_de(escala):
    return round(LIENZO_ANCHO * escala), round(LIENZO_ALTO * escala)


def cuadros_rgb(video, cada, ancho, alto):
    """Cuadros del video cada `cada` s, achicados a `ancho` x `alto`, de a uno (rgb24).
    La muestra `i` es el cuadro que el video muestra en `i × cada` (mismo `round=up`
    y `start_time=0` que `rostro.cuadros`: ver S-053)."""
    cmd = ["ffmpeg", "-v", "error", "-i", str(video),
           "-vf", f"fps=1/{cada}:round=up:start_time=0,scale={ancho}:{alto}",
           "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    tam = ancho * alto * 3
    with tempfile.TemporaryFile() as errores:
        proceso = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=errores)
        try:
            while True:
                crudo = proceso.stdout.read(tam)
                if len(crudo) < tam:
                    break
                yield np.frombuffer(crudo, dtype=np.uint8).reshape(alto, ancho, 3)
            proceso.stdout.close()
            proceso.wait()
        finally:
            if proceso.poll() is None:
                proceso.kill()
        if proceso.returncode != 0:
            errores.seek(0)
            raise ErrorQa("ffmpeg falló: "
                          + errores.read().decode("utf-8", "replace").strip()[:300])


def _cambio(candidato, sin_graficos):
    """Máscara de los píxeles que cambian: diferencia por canal (0-255) mayor que `UMBRAL_PX`."""
    dif = np.abs(candidato.astype(np.int16) - sin_graficos.astype(np.int16))
    return dif.max(axis=2) > UMBRAL_PX


def zona_de(caja):
    """La zona de los rasgos de una fila cruda de YuNet, en el lienzo de `caja`: los ojos y
    las comisuras con margen (0,15 del ancho de la caja a los costados, 0,12 arriba y 0,06
    abajo). Es lo que no se puede tapar; la frente, la barbilla y la barba quedan fuera."""
    _, _, ancho, alto = (float(v) for v in caja[:4])
    xs = [float(caja[4 + 2 * k]) for k in (0, 1, 3, 4)]   # ojos y comisuras (sin la nariz)
    ys = [float(caja[5 + 2 * k]) for k in (0, 1, 3, 4)]
    x0, x1 = min(xs) - 0.15 * ancho, max(xs) + 0.15 * ancho
    y0, y1 = min(ys) - 0.12 * alto, max(ys) + 0.06 * alto
    return [x0, y0, x1 - x0, y1 - y0]


def cara_y_rasgos(cuadro, detector, escala):
    """(cara, rasgos) de la cara más grande del cuadro chico, en px de 1080 × 1920.
    Sin cara: (None, None)."""
    alto, ancho = cuadro.shape[:2]
    detector.setInputSize((ancho, alto))
    _, caras = detector.detect(cv2.cvtColor(cuadro, cv2.COLOR_RGB2BGR))
    if caras is None or len(caras) == 0:
        return None, None
    caja = max(caras, key=lambda c: float(c[2]) * float(c[3]))
    f = 1.0 / escala
    a_lleno = lambda zona: [round(float(v) * f) for v in zona]
    return a_lleno(caja[:4]), a_lleno(zona_de(caja))


def pantalla_completa(candidato, sin_graficos):
    """True si cambió más del 60 % del cuadro entero: un lienzo a pantalla completa
    reemplaza a la persona a propósito, no la tapa."""
    return float(_cambio(candidato, sin_graficos).mean()) > PANTALLA_COMPLETA


def medir_cuadro(candidato, sin_graficos, cara, escala, umbral):
    """(tapado, ok) de un cuadro: fracción de la zona de `cara` que cambió.
    `cara` va en px de 1080 × 1920; None (sin cara) devuelve (None, None) y no cuenta."""
    if cara is None:
        return None, None
    cambio = _cambio(candidato, sin_graficos)
    alto, ancho = cambio.shape
    x0 = max(0, int(round(cara[0] * escala)))
    y0 = max(0, int(round(cara[1] * escala)))
    x1 = min(ancho, int(round((cara[0] + cara[2]) * escala)))
    y1 = min(alto, int(round((cara[1] + cara[3]) * escala)))
    if x1 <= x0 or y1 <= y0:
        return 0.0, True
    tapado = float(cambio[y0:y1, x0:x1].mean())
    return tapado, tapado <= umbral


def tramos_de(muestras, cada):
    """Las muestras que fallan (ok is False), agrupadas si no las separa más de cada × 1,5."""
    tramos = []
    for m in muestras:
        if m.get("ok") is not False:
            continue
        t = m["t"]
        if tramos and t - tramos[-1]["hasta"] <= cada * 1.5:
            tramos[-1]["hasta"] = t
            tramos[-1]["max_tapado"] = max(tramos[-1]["max_tapado"], m["tapado"])
        else:
            tramos.append({"desde": t, "hasta": t, "max_tapado": m["tapado"]})
    return tramos


def etiqueta_capa(capa):
    texto = (capa.get("props") or {}).get("texto")
    return f'{capa["componente"]} "{texto}"' if texto else capa["componente"]


def _pisa(capa, desde, hasta):
    return capa["desde_s"] < hasta and capa["hasta_s"] > desde


def capas_en(plan, desde, hasta):
    """Lo que el plan muestra en [desde, hasta]: "panel" y las capas que caen ahí."""
    nombres = []
    for panel in plan.get("paneles") or []:
        if _pisa(panel, desde, hasta):
            nombres.append("panel")
            nombres += [etiqueta_capa(c) for c in panel.get("capas") or [] if _pisa(c, desde, hasta)]
    nombres += [etiqueta_capa(c) for c in plan.get("capas") or [] if _pisa(c, desde, hasta)]
    return nombres


def render_solo_persona(json_sp, mp4_sp, publica, escala):
    cmd = ["cmd", "/c", "npx", "remotion", "render", "Montaje", str(mp4_sp),
           "--props=" + str(json_sp), "--public-dir=" + str(publica), "--scale=%s" % escala]
    r = subprocess.run(cmd, cwd=str(REMOTION), capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    if r.returncode != 0:
        ultimas = "\n".join(((r.stdout or "") + (r.stderr or "")).strip().splitlines()[-15:])
        raise ErrorQa(f"el render con solo_persona falló ({r.returncode}):\n{ultimas}")


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="¿Algún gráfico tapa la cara del candidato? (B11, S-046).")
    parser.add_argument("candidato")
    parser.add_argument("plan")
    parser.add_argument("carpeta_publica")
    parser.add_argument("salida")
    parser.add_argument("--cada", type=float, default=0.5)
    parser.add_argument("--umbral", type=float, default=0.03)
    parser.add_argument("--escala", type=float, default=0.25)
    parser.add_argument("--cara-fija", help="x,y,ancho,alto de la zona medida en px de 1080 × 1920 (solo tests)")
    args = parser.parse_args(argv)

    # El render corre con cwd = _sistema/remotion: las rutas tienen que ser absolutas.
    candidato = Path(os.path.abspath(args.candidato))
    plan_ruta = Path(os.path.abspath(args.plan))
    publica = Path(os.path.abspath(args.carpeta_publica))
    salida = Path(os.path.abspath(args.salida))

    try:
        if not candidato.is_file():
            raise ErrorQa(f"no existe el archivo: {candidato}")
        if not publica.is_dir():
            raise ErrorQa(f"no existe la carpeta publica: {publica}")
        plan = json.loads(plan_ruta.read_text(encoding="utf-8"))
        plan["solo_persona"] = True
        json_sp = Path(str(salida) + ".solo-persona.json")
        mp4_sp = Path(str(salida) + ".solo-persona.mp4")
        json_sp.parent.mkdir(parents=True, exist_ok=True)
        json_sp.write_text(json.dumps(plan, ensure_ascii=False, indent=1), encoding="utf-8")
        if mp4_sp.exists():
            mp4_sp.unlink()
        render_solo_persona(json_sp, mp4_sp, publica, args.escala)

        ancho, alto = tamano_de(args.escala)
        cara_fija = [float(v) for v in args.cara_fija.split(",")] if args.cara_fija else None
        detector = None
        if cara_fija is None:
            if not MODELO.is_file():
                raise ErrorQa(f"no está el modelo de caras: {MODELO}")
            detector = cv2.FaceDetectorYN.create(str(MODELO), "", (ancho, alto), UMBRAL_CARA)

        muestras = []
        sin_graficos = cuadros_rgb(mp4_sp, args.cada, ancho, alto)
        con_graficos = cuadros_rgb(candidato, args.cada, ancho, alto)
        for i, (cand, sin) in enumerate(zip(con_graficos, sin_graficos)):
            if cara_fija is not None:
                cara = rasgos = cara_fija
            else:
                cara, rasgos = cara_y_rasgos(sin, detector, args.escala)
            lleno = pantalla_completa(cand, sin)
            tapado, ok = ((None, None) if lleno
                          else medir_cuadro(cand, sin, rasgos, args.escala, args.umbral))
            muestras.append({"t": round(i * args.cada, 3), "cara": cara, "rasgos": rasgos,
                             "tapado": None if tapado is None else round(tapado, 4),
                             "ok": ok, "pantalla_completa": lleno})
    except ErrorQa as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2

    tramos = [{"desde": t["desde"], "hasta": t["hasta"],
               "max_tapado": round(t["max_tapado"], 4),
               "capas": capas_en(plan, t["desde"], t["hasta"])}
              for t in tramos_de(muestras, args.cada)]
    resultado = {"candidato": str(candidato), "plan": str(plan_ruta),
                 "cada_s": args.cada, "umbral": args.umbral, "escala": args.escala,
                 "ok": not tramos, "muestras": muestras, "tramos": tramos}
    salida.parent.mkdir(parents=True, exist_ok=True)
    salida.write_text(json.dumps(resultado, indent=2, ensure_ascii=False) + "\n",
                      encoding="utf-8")

    if tramos:
        for tr in tramos:
            print(f'TAPA LA CARA {tr["desde"]:.1f}-{tr["hasta"]:.1f} s '
                  f'(max {tr["max_tapado"] * 100:.0f} %): {", ".join(tr["capas"])}')
        return 1
    con_cara = sum(1 for m in muestras if m["cara"] is not None)
    print(f"OK ningun grafico tapa la cara ({con_cara} muestras con cara)")
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    sys.exit(main())
