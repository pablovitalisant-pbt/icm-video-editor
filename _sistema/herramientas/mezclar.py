"""mezclar.py (S-035) — la pista final del montaje: la voz ya masterizada más cada efecto del
plan en su segundo, al nivel del estilo (B11, EDITING_STYLE §9: los efectos por debajo de la
voz salvo el drop del gancho). Remotion solo reproduce esa pista; esto no arma el montaje.

Uso: python mezclar.py <voz (mp4 o wav)> <efectos.json> <kit_carpeta> <style-system.json> <salida.wav>
     efectos.json: {"efectos": [{"tipo": "ping", "t": 2.0, "nivel_db": -14}]}  (nivel_db opcional)

Escribe <salida>.json con lo medido y sale 1 (sin salida) si algo no cierra.
"""

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import soundfile as sf

import master_voz as mv          # _correr, _texto, _pistas, _medir, ErrorMaster: ya probados

SR = 48000
VENTANA_S = 0.4                  # sonoridad de corto plazo: ventanas de 400 ms
FADE_S = 0.05                    # fundido del efecto que pasa el final
MARGEN_PICO_DB = 0.5             # el techo del limitador se deja 0,5 dB abajo (como master_voz)
LIM_MIN, LIM_MAX = 0.0625, 1.0   # alimiter solo acepta el límite en esta escala
COLA = 400

# Ponderación K (EBU R128) a 48 kHz.
K1_B, K1_A = [1.53512485958697, -2.69169618940638, 1.19839281085285], \
             [1.0, -1.69065929318241, 0.73248077421585]
K2_B, K2_A = [1.0, -2.0, 1.0], [1.0, -1.99004745483398, 0.99007225036621]


class ErrorMezcla(Exception):
    pass


def _biquad(x, b, a):
    y = np.empty_like(x)
    x1 = x2 = y1 = y2 = 0.0
    for i in range(x.size):
        v = b[0] * x[i] + b[1] * x1 + b[2] * x2 - a[1] * y1 - a[2] * y2
        y[i] = v
        x2, x1 = x1, x[i]
        y2, y1 = y1, v
    return y


def sonoridad(x):
    """Sonoridad (LUFS) del efecto por ventanas de 400 ms (el efecto entero si es más corto,
    que es donde ebur128 todavía no tiene bloque): el máximo, sin gating. Los efectos del kit
    son mono y el upmix a estéreo de FFmpeg conserva la energía (−3 dB por canal), así que su
    sonoridad al colocarlos es la misma que la del mono: por eso se mide en mono."""
    x = np.asarray(x, dtype=float)
    if x.ndim == 1:
        x = x[:, None]
    y = x
    for b, a in ((K1_B, K1_A), (K2_B, K2_A)):
        y = np.stack([_biquad(y[:, c], b, a) for c in range(y.shape[1])], axis=1)
    z = (y ** 2).sum(axis=1)
    n = len(z)
    ancho = min(int(VENTANA_S * SR), n)
    salto = max(1, int(0.1 * SR))
    p = max(z[i:i + ancho].mean() for i in range(0, max(1, n - ancho + 1), salto))
    return -0.691 + 10 * np.log10(p) if p > 0 else -np.inf


def _ganancia(efecto, niveles, voz_lufs, kit):
    """La ganancia del efecto: deja su sonoridad a `niveles[tipo]` dB de la voz."""
    tipo = efecto.get("tipo")
    if tipo not in niveles:
        raise ErrorMezcla(f"el efecto '{tipo}' no está en el kit: {kit}")
    ruta = Path(kit) / f"{tipo}.wav"
    if not ruta.is_file():
        raise ErrorMezcla(f"el efecto '{tipo}' no está en el kit: {ruta}")
    x = sf.read(str(ruta), always_2d=False)[0]
    medido = sonoridad(x)
    nivel = float(efecto.get("nivel_db", niveles[tipo]))
    return ruta, float(efecto["t"]), medido, voz_lufs + nivel - medido


def _filtro(voz_dur, efectos, limiter_db):
    """El grafo: la voz y cada efecto a estéreo, el efecto en su muestra exacta (adelay en
    muestras), fundido si pasa el final; la suma, y el limitador del techo si hace falta."""
    partes = ["[0:a]aresample=%d,aformat=sample_fmts=flt:channel_layouts=stereo[voice]" % SR]
    etiquetas = ["[voice]"]
    for k, ef in enumerate(efectos):
        etiqueta = "[fx%d]" % (k + 1)
        cadena = ("[%d:a]aresample=%d,aformat=sample_fmts=flt:channel_layouts=stereo,"
                  "volume=%.4fdB,adelay=%dS:all=1"
                  % (k + 1, SR, ef["ganancia_db"], int(round(ef["t"] * SR))))
        resto = voz_dur - ef["t"]
        if resto < ef["dur"]:
            fade = min(FADE_S, resto)
            cadena += ",atrim=end=%.6f,afade=t=out:st=%.6f:d=%.6f" % (resto, resto - fade, fade)
        partes.append(cadena + etiqueta)
        etiquetas.append(etiqueta)
    if len(etiquetas) > 1:
        partes.append("%samix=inputs=%d:duration=first:normalize=0:dropout_transition=0[mix]"
                      % ("".join(etiquetas), len(etiquetas)))
        base = "[mix]"
    else:
        base = "[voice]"
    cola = []
    if limiter_db is not None:
        cola.append("aresample=%d" % (4 * SR))
        cola.append("alimiter=limit=%.8f:attack=1.0:release=50.0:level=disabled" % limiter_db)
        cola.append("aresample=%d" % SR)
    cola.append("atrim=duration=%.6f" % voz_dur)
    partes.append(base + ",".join(cola) + "[out]")
    return ";".join(partes)


def _render(voz, efectos, filtro, salida, voz_dur):
    orden = ["ffmpeg", "-y", "-v", "error", "-nostdin", "-i", str(voz)]
    for ef in efectos:
        orden += ["-i", str(ef["ruta"])]
    orden += ["-filter_complex", filtro, "-map", "[out]", "-c:a", "pcm_s24le",
              "-ar", str(SR), str(salida)]
    proceso = mv._correr(orden)
    if proceso.returncode != 0:
        raise ErrorMezcla("ffmpeg no pudo mezclar: "
                          + mv._texto(proceso.stderr).strip()[:COLA])


def main(argv=None):
    p = argparse.ArgumentParser(description="La pista final: voz + efectos del estilo (B11).")
    p.add_argument("voz")
    p.add_argument("efectos")
    p.add_argument("kit")
    p.add_argument("estilo")
    p.add_argument("salida")
    args = p.parse_args(argv)
    salida = Path(args.salida)
    try:
        for nombre, ruta in (("voz", args.voz), ("efectos.json", args.efectos),
                             ("estilo", args.estilo)):
            if not Path(ruta).is_file():
                raise ErrorMezcla(f"no existe el archivo de {nombre}: {ruta}")
        if not Path(args.kit).is_dir():
            raise ErrorMezcla(f"no existe la carpeta del kit: {args.kit}")
        _, tiene_audio, voz_dur = mv._pistas(args.voz)
        if not tiene_audio:
            raise ErrorMezcla(f"la voz no tiene audio: {args.voz}")
        if voz_dur is None:
            raise ErrorMezcla(f"no se pudo medir la duración de la voz: {args.voz}")
        voz_medida = mv._medir(args.voz)
        estilo = json.loads(Path(args.estilo).read_text(encoding="utf-8"))["audio"]
        niveles = estilo["sfx"]["niveles_db"]
        tp_max = float(estilo["voz"]["tp_max"])

        plan = json.loads(Path(args.efectos).read_text(encoding="utf-8")).get("efectos", [])
        efectos = []
        for ef in plan:
            if not 0.0 <= float(ef["t"]) <= voz_dur:
                raise ErrorMezcla(f"t fuera de la voz: {ef.get('t')} (la voz dura "
                                  f"{voz_dur:.3f} s)")
            ruta, t, medido, ganancia = _ganancia(ef, niveles, voz_medida["integrado_lufs"],
                                                  args.kit)
            efectos.append({"tipo": ef["tipo"], "t": t, "ruta": ruta, "dur":
                            sf.info(str(ruta)).duration, "ganancia_db": ganancia,
                            "sonoridad_lufs": medido})
    except (ErrorMezcla, mv.ErrorMaster, KeyError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    salida.parent.mkdir(parents=True, exist_ok=True)
    try:
        limiter_db = None
        _render(args.voz, efectos, _filtro(voz_dur, efectos, None), salida, voz_dur)
        mezcla = mv._medir(salida)
        if mezcla["pico_verdadero_dbtp"] > tp_max:
            limiter_db = max(LIM_MIN, min(LIM_MAX, 10.0 ** ((tp_max - MARGEN_PICO_DB) / 20.0)))
            _render(args.voz, efectos, _filtro(voz_dur, efectos, limiter_db), salida, voz_dur)
            mezcla = mv._medir(salida)
    except (ErrorMezcla, mv.ErrorMaster) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    datos = {"voz": {"archivo": str(args.voz), "duracion_s": round(voz_dur, 6),
                     **voz_medida},
             "efectos": [{"tipo": e["tipo"], "t": e["t"],
                          "ganancia_db": round(e["ganancia_db"], 2),
                          "sonoridad_lufs": round(e["sonoridad_lufs"], 2)} for e in efectos],
             "mezcla": mezcla, "limitador": limiter_db is not None, "objetivo": {"tp_max": tp_max}}
    Path(str(salida) + ".json").write_text(
        json.dumps(datos, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"OK {args.salida}")
    print(json.dumps({k: mezcla[k] for k in ("integrado_lufs", "rango_lra",
                                             "pico_verdadero_dbtp")}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    sys.exit(main())
