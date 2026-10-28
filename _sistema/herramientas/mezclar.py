"""mezclar.py (S-035, S-069, S-071) — la pista final del montaje: la voz ya masterizada más cada
efecto del plan en su segundo (B11, EDITING_STYLE §9: los efectos por debajo de la voz salvo el
drop del gancho). Remotion solo reproduce esa pista; esto no arma el montaje.

El nivel de cada efecto (dB respecto de la voz) sale de: `nivel_db` del efecto en efectos.json;
`audio.sfx.niveles_db[tipo]` del estilo; o `archivos[tipo].nivel_db` del catálogo `<kit>/kit.json`
(S-069: la biblioteca de sonidos es global, cualquier estilo usa los sonidos de cualquier otro).

S-071: si el estilo lleva música (`audio.musica` en su style-system.json) y se le pasa una pista
con `--musica`, esta entra como cama debajo de la voz: `nivel_db` bajo la voz mientras hay habla,
`ducking_db` más arriba en las pausas, con los fundidos del estilo; la pista se repite con un
cruce si es más corta que la voz. La música del referente no se usa: la pista es un archivo.

S-079: un efecto cuyo sonido trae `pico_en_golpe` en el catálogo del kit (un sonido que sube
hacia su golpe: un riser) se coloca para que su punto más fuerte caiga en `t`
(`inicio_s` = `t` − `mas_fuerte_en_s`); si eso lo empezaría antes de 0, se recorta por delante
lo que falte. Los demás empiezan en `t`, como siempre. Si más de dos efectos caen dentro de
0,05 s, se mezcla igual pero se avisa (`apilados` en la salida).

S-163: en un video sin voz (A-052) la música es la base: `--sin-voz` usa del primer argumento
solo su duración (puede no tener audio), exige `--musica`, ignora `nivel_db` y `ducking_db` y
deja la mezcla en `audio.voz.lufs` (la sonoridad final); los efectos se refieren a la música ya
ajustada. `--musica-desde S` elige desde qué segundo de la pista se empieza, con voz o sin ella.

Uso: python mezclar.py <voz (mp4 o wav)> <efectos.json> <kit_carpeta> <style-system.json> <salida.wav> [--musica <pista>] [--musica-desde S] [--sin-voz]
     efectos.json: {"efectos": [{"tipo": "ping", "t": 2.0, "nivel_db": -14}]}  (nivel_db opcional)

Escribe <salida>.json con lo medido (y de dónde salió cada nivel, `nivel_de`; y dónde quedó
colocado cada efecto, `inicio_s`) y sale 1 (sin salida) si algo no cierra.
"""

import argparse
import json
import sys
import tempfile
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

# S-071: la cama de música.
MUSICA_VENTANA_S = 0.05          # habla o pausa: energía de la voz en ventanas de 50 ms
MUSICA_PISO_DB = 25.0            # por debajo de voz_ref − 25 dB la ventana no es habla
MUSICA_PAUSA_S = 0.6             # silencio de este largo o más: pausa
MUSICA_CRUCE_S = 0.05            # cruce de cada vuelta cuando la pista es más corta
MUSICA_RAMPA_SUBE_S = 0.5        # la música sube en la pausa
MUSICA_RAMPA_BAJA_S = 0.15       # y vuelve al nivel de habla cuando la voz entra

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


def _nivel_de(efecto, niveles, catalogo, tipo):
    """De dónde sale el nivel del efecto, por orden: del efecto, del estilo o del catálogo
    del kit (`archivos[tipo].nivel_db` de kit.json). Devuelve (nivel_db, origen) o (None, None)."""
    if efecto.get("nivel_db") is not None:
        return float(efecto["nivel_db"]), "efecto"
    if tipo in niveles:
        return float(niveles[tipo]), "estilo"
    entrada = catalogo.get(tipo) or {}
    if entrada.get("nivel_db") is not None:
        return float(entrada["nivel_db"]), "catalogo"
    return None, None


def _ganancia(efecto, niveles, catalogo, voz_lufs, kit):
    """La ganancia del efecto: deja su sonoridad a su nivel (dB) de la voz, y de dónde salió.
    Devuelve además dónde empieza (`inicio_s`) y cuánto se le recorta por delante (`recorte_s`):
    un sonido que sube hacia su golpe se adelanta para que su punto más fuerte caiga en `t`."""
    tipo = efecto.get("tipo")
    ruta = Path(kit) / f"{tipo}.wav"
    nivel, origen = _nivel_de(efecto, niveles, catalogo, tipo)
    if nivel is None or not ruta.is_file():
        raise ErrorMezcla(f"el efecto '{tipo}' no está en el kit: {ruta}")
    x = sf.read(str(ruta), always_2d=False)[0]
    medido = sonoridad(x)
    t = float(efecto["t"])
    # S-079: `pico_en_golpe` lo dice el catálogo; sin la clave (o sin kit.json), todo como hoy.
    inicio, recorte = t, 0.0
    entrada = catalogo.get(tipo) or {}
    if entrada.get("pico_en_golpe"):
        inicio = t - float(entrada.get("mas_fuerte_en_s") or 0.0)
        recorte = max(0.0, -inicio)      # lo que le falta para empezar en 0
        inicio = max(0.0, inicio)
    return ruta, t, medido, voz_lufs + nivel - medido, origen, inicio, recorte


def _apilados(efectos, ventana_s=0.05):
    """Los grupos de más de dos efectos cuyo `t` cae dentro de `ventana_s` (S-079), en orden:
    [{"t": el del primero, "tipos": [...]}]. Un instante se informa una sola vez."""
    grupos, actual = [], []
    for ef in sorted(efectos, key=lambda e: e["t"]) + [None]:
        if ef is not None and (not actual or ef["t"] - actual[-1]["t"] <= ventana_s + 1e-9):
            actual.append(ef)
            continue
        if len(actual) > 2:
            grupos.append({"t": round(actual[0]["t"], 2), "tipos": [e["tipo"] for e in actual]})
        actual = [] if ef is None else [ef]
    return grupos


def _tramos_de(hay, ventana_s, pausa_s, dur):
    """De la marca por ventana a los tramos: [(inicio_s, fin_s)] de habla y de pausa. Solo son
    pausas los silencios que llegan a `pausa_s`."""
    habla, pausas, ini = [], [], 0
    for i in range(1, len(hay) + 1):
        if i == len(hay) or hay[i] != hay[ini]:
            tramo = (ini * ventana_s, min(i * ventana_s, dur))
            (habla if hay[ini] else pausas).append(tramo)
            ini = i
    return habla, [t for t in pausas if t[1] - t[0] >= pausa_s]


def tramos_voz(x, sr=SR):
    """(habla, pausas) de la voz, en segundos: `voz_ref` es el percentil 90 de la energía por
    ventanas de 50 ms y hay habla en la ventana que lo supera por menos de MUSICA_PISO_DB. El
    piso va contra esa referencia y no contra un percentil bajo: una voz que no para nunca tiene
    todas las ventanas parecidas y así queda entera como habla (S-070)."""
    x = np.asarray(x, dtype=float)
    if x.ndim > 1:
        x = x.mean(axis=1)
    n = int(MUSICA_VENTANA_S * sr)
    if x.size < n or n < 1:
        return [], []
    v = x[:x.size - x.size % n].reshape(-1, n)
    db = 10.0 * np.log10(np.maximum((v ** 2).mean(axis=1), 1e-20))
    hay = db > float(np.percentile(db, 90)) - MUSICA_PISO_DB
    return _tramos_de(list(hay), MUSICA_VENTANA_S, MUSICA_PAUSA_S, x.size / sr)


def nivel_musica(voz_lufs, musica_lufs, nivel_db, ducking_db=0.0):
    """Las dos ganancias de la cama (dB): la de mientras hay habla (la música queda a `nivel_db`
    de la voz) y la de las pausas, `ducking_db` más arriba."""
    base_db = float(voz_lufs) + float(nivel_db) - float(musica_lufs)
    return base_db, base_db + float(ducking_db or 0.0)


def _vueltas(n_pista, n_voz, cruce_n):
    """Cuántas veces entra la pista para cubrir la voz: cada vuelta avanza lo que dura la pista
    menos el cruce, así que la última empieza antes del final de la anterior."""
    if n_pista >= n_voz:
        return 1
    return 1 + int(np.ceil((n_voz - n_pista) / max(1, n_pista - cruce_n)))


def _cama_pista(pista, vueltas, cruce_n, n_voz):
    """La pista repetida con un cruce de `cruce_n` muestras en cada vuelta, cortada a la voz."""
    n_pista = pista.shape[0]
    paso = max(1, n_pista - cruce_n)
    cama = np.zeros((paso * (vueltas - 1) + n_pista, pista.shape[1]), dtype=np.float32)
    for k in range(vueltas):
        env = np.ones(n_pista, dtype=np.float32)
        if k:
            env[:cruce_n] = np.linspace(0.0, 1.0, cruce_n, dtype=np.float32)
        if k < vueltas - 1:
            env[-cruce_n:] = np.linspace(1.0, 0.0, cruce_n, dtype=np.float32)
        ini = k * paso
        cama[ini:ini + n_pista] += pista * env[:, None]
    return cama[:n_voz]


def _ganancia_pausas(n, base_db, en_pausas_db, pausas, sr=SR):
    """La ganancia de la cama (dB) muestra a muestra: `base_db` mientras hay habla y
    `en_pausas_db` en las pausas, con las rampas (nunca un salto)."""
    g = np.full(n, base_db, dtype=np.float32)
    salto = en_pausas_db - base_db
    if not salto or not pausas:
        return g
    sube_n, baja_n = int(MUSICA_RAMPA_SUBE_S * sr), int(MUSICA_RAMPA_BAJA_S * sr)
    for t0, t1 in pausas:
        i0, i1 = int(t0 * sr), min(n, int(t1 * sr))
        if i1 - i0 < 2:
            continue
        sube, baja = min(i1, i0 + sube_n), max(i0, i1 - baja_n)
        if sube < baja:                          # la pausa da para las dos rampas
            g[i0:sube] += salto * np.linspace(0.0, 1.0, sube - i0, dtype=np.float32)
            g[sube:baja] += salto
            g[baja:i1] += salto * np.linspace(1.0, 0.0, i1 - baja, dtype=np.float32)
        else:                                    # apenas más larga que las rampas: un pico
            medio = i0 + (i1 - i0) // 2
            g[i0:medio] += salto * np.linspace(0.0, 1.0, medio - i0, dtype=np.float32)
            g[medio:i1] += salto * np.linspace(1.0, 0.0, i1 - medio, dtype=np.float32)
    return g


def _fundidos(n, entra_n, entrada_n, salida_n):
    """La envolvente de la cama: silencio hasta `entra_n`, fundido de entrada y de salida."""
    env = np.zeros(n, dtype=np.float32)
    fin = min(n, entra_n + entrada_n)
    env[entra_n:fin] = (np.linspace(0.0, 1.0, fin - entra_n, dtype=np.float32)
                        if fin > entra_n else 1.0)
    env[fin:] = 1.0
    if salida_n > 0:
        env[n - salida_n:] *= np.linspace(1.0, 0.0, salida_n, dtype=np.float32)
    return env


def _decodificar(ruta, destino, canales, nombre):
    """FFmpeg decodifica a `canales` a 48 kHz (float). Devuelve la ruta del WAV."""
    proceso = mv._correr(["ffmpeg", "-y", "-v", "error", "-nostdin", "-i", str(ruta),
                          "-ac", str(canales), "-ar", str(SR), "-c:a", "pcm_f32le",
                          str(destino)])
    if proceso.returncode != 0:
        raise ErrorMezcla(f"ffmpeg no pudo leer {nombre}: {ruta}: "
                          + mv._texto(proceso.stderr).strip()[:COLA])
    x, _ = sf.read(str(destino), always_2d=(canales > 1), dtype="float32")
    if x.size == 0:
        raise ErrorMezcla(f"{nombre} no tiene audio: {ruta}")
    return x


def _duracion_contenedor(ruta):
    """La duración del contenedor: el corte de un video sin voz puede no tener audio."""
    proceso = mv._correr(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                          "-of", "default=nw=1:nk=1", str(ruta)])
    try:
        return float(mv._texto(proceso.stdout).strip())
    except ValueError:
        raise ErrorMezcla(f"no se pudo medir la duración del corte: {ruta}")


def _preparar_musica(voz_ruta, ruta, cfg, voz_dur, ref_lufs, tmp, sin_voz=False,
                     desde_s=0.0, marcar_desde=False):
    """La cama de música en un WAV y lo que el `.json` cuenta de ella: la pista decodificada a
    estéreo 48 kHz desde `desde_s`, repetida con cruce hasta cubrir la voz (o cortada), con la
    ganancia del estilo (ducking en las pausas) y los fundidos. Sin voz, la música es la base:
    queda en `ref_lufs` (la sonoridad final del estilo) y no hay ducking."""
    cfg = cfg or {}
    if not sin_voz and cfg.get("nivel_db") is None:
        raise ErrorMezcla(f"la música del estilo no tiene nivel_db: {ruta}")
    nivel_db = float(cfg.get("nivel_db") or 0.0)
    ducking_db = float(cfg.get("ducking_db", 0.0) or 0.0)
    entra_s = float(cfg.get("entra_s", 0.0) or 0.0)
    entrada_s = float(cfg.get("fundido_entrada_s", 0.5 if cfg else 0.0) or 0.0)
    salida_s = float(cfg.get("fundido_salida_s", 1.5 if cfg else 0.0) or 0.0)
    aviso = None if cfg else "el estilo no dice fundidos de musica: sin fundidos"
    tmp = Path(tmp)
    pista = _decodificar(ruta, tmp / "musica 48k.wav", 2, "la pista de música")
    dur_pista = pista.shape[0] / SR
    n_desde = int(round(float(desde_s) * SR))
    if n_desde >= pista.shape[0]:
        raise ErrorMezcla(f"--musica-desde {desde_s:g} pasa el largo de la pista "
                          f"({dur_pista:.3f} s)")
    if n_desde:
        pista = pista[n_desde:]
        sf.write(str(tmp / "musica desde.wav"), pista, SR, subtype="FLOAT")
        musica_lufs = mv._medir(tmp / "musica desde.wav")["integrado_lufs"]
    else:
        musica_lufs = mv._medir(tmp / "musica 48k.wav")["integrado_lufs"]
    if sin_voz:
        base_db = en_pausas_db = ref_lufs - musica_lufs
        pausas = []
    else:
        base_db, en_pausas_db = nivel_musica(ref_lufs, musica_lufs, nivel_db, ducking_db)
        # ponytail: la voz se decodifica a mono solo para ubicar las pausas (la energía no
        # necesita el estéreo); una voz de 10 min son ~115 MB en float32.
        _, pausas = tramos_voz(_decodificar(voz_ruta, tmp / "voz 48k.wav", 1, "la voz"))
    n_voz = int(voz_dur * SR)
    cruce_n = int(MUSICA_CRUCE_S * SR)
    vueltas = _vueltas(pista.shape[0], n_voz, cruce_n)
    cama = _cama_pista(pista, vueltas, cruce_n, n_voz)
    env = _fundidos(n_voz, int(entra_s * SR), int(entrada_s * SR), int(salida_s * SR))
    gramo = 10.0 ** (_ganancia_pausas(n_voz, base_db, en_pausas_db, pausas) / 20.0)
    cama *= (env * gramo)[:, None]
    ruta_cama = tmp / "cama.wav"
    sf.write(str(ruta_cama), cama, SR, subtype="FLOAT")
    info = {"archivo": str(ruta), "duracion_pista_s": round(dur_pista, 6),
            "vueltas": vueltas,
            "ganancia_db": round(base_db, 2),
            "con_voz_lufs": round(ref_lufs + nivel_db, 2),
            "en_pausas_lufs": (round(ref_lufs + nivel_db + ducking_db, 2)
                               if pausas else None),
            "entra_s": entra_s, "fundidos_s": [entrada_s, salida_s]}
    if marcar_desde:
        info["desde_s"] = desde_s
    return ruta_cama, info, aviso


def _filtro(voz_dur, efectos, limiter_db, musica_idx=None):
    """El grafo: la voz y cada efecto a estéreo, el efecto en su muestra exacta (adelay en
    muestras), fundido si pasa el final; la suma, y el limitador del techo si hace falta."""
    partes = ["[0:a]aresample=%d,aformat=sample_fmts=flt:channel_layouts=stereo[voice]" % SR]
    etiquetas = ["[voice]"]
    for k, ef in enumerate(efectos):
        etiqueta = "[fx%d]" % (k + 1)
        cadena = ("[%d:a]aresample=%d,aformat=sample_fmts=flt:channel_layouts=stereo"
                  % (k + 1, SR))
        if ef.get("recorte_s"):
            # S-079: el sonido que sube se recorta por delante y se coloca desde 0.
            cadena += ",atrim=start=%.6f,asetpts=PTS-STARTPTS" % ef["recorte_s"]
        cadena += (",volume=%.4fdB,adelay=%dS:all=1"
                   % (ef["ganancia_db"], int(round(ef["inicio_s"] * SR))))
        resto = voz_dur - ef["inicio_s"]
        if resto < ef["dur"] - ef.get("recorte_s", 0.0):
            fade = min(FADE_S, resto)
            cadena += ",atrim=end=%.6f,afade=t=out:st=%.6f:d=%.6f" % (resto, resto - fade, fade)
        partes.append(cadena + etiqueta)
        etiquetas.append(etiqueta)
    if musica_idx is not None:
        partes.append("[%d:a]aresample=%d,aformat=sample_fmts=flt:channel_layouts=stereo[mus]"
                      % (musica_idx, SR))
        etiquetas.append("[mus]")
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


def _render(voz, efectos, filtro, salida, voz_dur, musica=None):
    orden = ["ffmpeg", "-y", "-v", "error", "-nostdin", "-i", str(voz)]
    for ef in efectos:
        orden += ["-i", str(ef["ruta"])]
    if musica is not None:
        orden += ["-i", str(musica)]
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
    p.add_argument("--musica", help="la pista de música del estilo, si el estilo la lleva")
    p.add_argument("--musica-desde", type=float,
                   help="segundo de la pista donde empieza (0 por defecto)")
    p.add_argument("--sin-voz", action="store_true",
                   help="el corte no trae la voz: la música es la base del audio")
    args = p.parse_args(argv)
    salida = Path(args.salida)
    tmp, cama, info_musica, aviso = None, None, None, None
    try:
        for nombre, ruta in (("voz", args.voz), ("efectos.json", args.efectos),
                             ("estilo", args.estilo)):
            if not Path(ruta).is_file():
                raise ErrorMezcla(f"no existe el archivo de {nombre}: {ruta}")
        if not Path(args.kit).is_dir():
            raise ErrorMezcla(f"no existe la carpeta del kit: {args.kit}")
        # S-163: sin voz solo se usa la duración del corte; el audio no entra.
        if args.sin_voz and args.musica is None:
            raise ErrorMezcla("un video sin voz necesita la pista de música")
        if args.musica_desde is not None and args.musica is None:
            raise ErrorMezcla("--musica-desde necesita --musica: no hay pista que empezar")
        voz_medida = None
        if args.sin_voz:
            voz_dur = _duracion_contenedor(args.voz)
        else:
            _, tiene_audio, voz_dur = mv._pistas(args.voz)
            if not tiene_audio:
                raise ErrorMezcla(f"la voz no tiene audio: {args.voz}")
            if voz_dur is None:
                raise ErrorMezcla(f"no se pudo medir la duración de la voz: {args.voz}")
            voz_medida = mv._medir(args.voz)
        estilo = json.loads(Path(args.estilo).read_text(encoding="utf-8"))["audio"]
        niveles = estilo["sfx"]["niveles_db"]
        tp_max = float(estilo["voz"]["tp_max"])
        # En sin voz la música se ajusta a la sonoridad final del estilo y los efectos se
        # refieren a ella; con voz, a la voz masterizada.
        ref_lufs = (float(estilo["voz"]["lufs"]) if args.sin_voz
                    else voz_medida["integrado_lufs"])
        # S-071: la cama de música, solo si el estilo la lleva y se le dio pista.
        musica_cfg = estilo.get("musica")
        if args.musica is None:
            if musica_cfg is not None:
                print("AVISO: el estilo lleva música y no se dio pista", file=sys.stderr)
        else:
            if musica_cfg is None and not args.sin_voz:
                raise ErrorMezcla("el estilo no lleva música")
            if not Path(args.musica).is_file():
                raise ErrorMezcla(f"no existe la pista de música: {args.musica}")
            tmp = tempfile.TemporaryDirectory(prefix="mezcla musica ")
            cama, info_musica, aviso = _preparar_musica(
                args.voz, args.musica, musica_cfg, voz_dur, ref_lufs, tmp.name,
                sin_voz=args.sin_voz, desde_s=args.musica_desde or 0.0,
                marcar_desde=args.musica_desde is not None)
        # S-069: el catálogo del kit da el nivel de los sonidos que el estilo no nombró.
        catalogo = {}
        ruta_kit = Path(args.kit) / "kit.json"
        if ruta_kit.is_file():
            try:
                catalogo = json.loads(ruta_kit.read_text(encoding="utf-8")).get("archivos", {})
            except ValueError as exc:
                raise ErrorMezcla(f"kit.json mal formado ({ruta_kit}): {exc}")

        plan = json.loads(Path(args.efectos).read_text(encoding="utf-8")).get("efectos", [])
        efectos = []
        for ef in plan:
            if not 0.0 <= float(ef["t"]) <= voz_dur:
                raise ErrorMezcla(f"t fuera de la voz: {ef.get('t')} (la voz dura "
                                  f"{voz_dur:.3f} s)")
            ruta, t, medido, ganancia, origen, inicio, recorte = _ganancia(
                ef, niveles, catalogo, ref_lufs, args.kit)
            efectos.append({"tipo": ef["tipo"], "t": t, "ruta": ruta, "dur":
                            sf.info(str(ruta)).duration, "ganancia_db": ganancia,
                            "sonoridad_lufs": medido, "nivel_de": origen,
                            "inicio_s": inicio, "recorte_s": recorte})
    except (ErrorMezcla, mv.ErrorMaster, KeyError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    # S-079: más de dos efectos en el mismo instante: se mezcla igual, pero se avisa.
    apilados = _apilados(efectos)
    for grupo in apilados:
        print(f"AVISO: {len(grupo['tipos'])} efectos en el mismo instante "
              f"(t = {grupo['t']:.2f} s): {', '.join(grupo['tipos'])}")

    if aviso:
        print("AVISO: " + aviso, file=sys.stderr)

    salida.parent.mkdir(parents=True, exist_ok=True)
    # S-163: sin voz, el primer argumento no aporta audio: la mezcla lleva un silencio del
    # largo del corte y la música es la base.
    voz_render = args.voz
    if args.sin_voz:
        voz_render = Path(tmp.name) / "silencio.wav"
        sf.write(str(voz_render),
                 np.zeros((int(round(voz_dur * SR)), 2), dtype=np.float32), SR,
                 subtype="FLOAT")
    indice = 1 + len(efectos) if cama is not None else None
    try:
        limiter_db = None
        _render(voz_render, efectos, _filtro(voz_dur, efectos, None, indice), salida, voz_dur,
                cama)
        mezcla = mv._medir(salida)
        if mezcla["pico_verdadero_dbtp"] > tp_max:
            limiter_db = max(LIM_MIN, min(LIM_MAX, 10.0 ** ((tp_max - MARGEN_PICO_DB) / 20.0)))
            _render(voz_render, efectos, _filtro(voz_dur, efectos, limiter_db, indice), salida,
                    voz_dur, cama)
            mezcla = mv._medir(salida)
    except (ErrorMezcla, mv.ErrorMaster) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    voz_json = {"archivo": str(args.voz), "duracion_s": round(voz_dur, 6)}
    if voz_medida is not None:
        voz_json.update(voz_medida)
    datos = {"voz": voz_json,
             "efectos": [{"tipo": e["tipo"], "t": e["t"],
                          "ganancia_db": round(e["ganancia_db"], 2),
                          "sonoridad_lufs": round(e["sonoridad_lufs"], 2),
                          "nivel_de": e["nivel_de"],
                          "inicio_s": round(e["inicio_s"], 6)} for e in efectos],
             "mezcla": mezcla, "limitador": limiter_db is not None, "objetivo": {"tp_max": tp_max},
             "musica": info_musica, "apilados": apilados}
    # S-163: las claves nuevas solo cuando se usan las opciones nuevas (sin ellas, el `.json`
    # de hoy queda igual, byte a byte).
    if args.sin_voz or args.musica_desde is not None:
        datos["modo"] = "sin_voz" if args.sin_voz else "voz"
    if aviso:
        datos["aviso"] = aviso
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
