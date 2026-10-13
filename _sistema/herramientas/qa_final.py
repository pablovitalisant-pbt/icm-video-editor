"""qa_final.py (S-036) — el control de calidad del video final: técnico, de audio, de
sincronía de las frases clave y de legibilidad (B12-B13, v2 §26-27, §40, C-6).
Uso: python qa_final.py <final.mp4> <style-system.json> <formato> <salida.json>
     [--plan <plan.json>] [--cortes <cortes.json>]
Escribe <salida.json>: una entrada por control (`nombre`, `ok`, `medido`, `esperado`,
`detalle`) y `ok` total. Código 0 si todo está en verde; 1 si algo falla (siempre escribe
el JSON). La forma del plan es la de `Montaje` (S-029); la de los cortes, la de `cortes.py`.
"""

import argparse
import json
import subprocess
import sys
import unicodedata
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tecnico as tec  # noqa: E402

TOL_LUFS = 1.0            # el contrato: integrado a ±1 LU del objetivo del estilo
TOL_SINC = 0.15           # el contrato: la palabra de la frase clave a ±0,15 s de cuando se dice
VENTANA_SINC = 1.0        # ±1 s para buscar la palabra dicha con el mismo texto
MAX_DURACION_S = 180.0    # el contrato: el reel no pasa de 3 minutos (solo formato reel)
AVISO_DURACION_S = 60.0   # pasado esto se avisa (no es error)
UMBRAL_NEGRO = 25.5       # 10 % de 255: por debajo, el cuadro se considera negro
CUADRO_S = 1.0 / 30       # un cuadro a 30 fps: lo que pueden diferir video y audio


def _control(nombre, ok, medido, esperado, detalle=""):
    return {"nombre": nombre, "ok": bool(ok), "medido": medido,
            "esperado": esperado, "detalle": detalle}


def _faststart(ruta):
    """`moov` antes de `mdat`: se recorren las cajas de arriba, sin decodificar el video."""
    total = ruta.stat().st_size
    pos, moov, mdat = 0, None, None
    with ruta.open("rb") as f:
        while pos + 8 <= total and (moov is None or mdat is None):
            f.seek(pos)
            cab = f.read(8)
            if len(cab) < 8:
                break
            tam, tipo = int.from_bytes(cab[:4], "big"), cab[4:8].decode("latin-1")
            if tam == 1:                    # caja de 64 bits
                tam = int.from_bytes(f.read(8), "big") or total - pos
            elif tam == 0:                  # hasta el final del archivo
                tam = total - pos
            if tipo == "moov" and moov is None:
                moov = pos
            if tipo == "mdat" and mdat is None:
                mdat = pos
            pos += max(tam, 8)              # max para no quedarse pegado en un tamaño roto
    return moov is not None and mdat is not None and moov < mdat


def _luminancia(ruta, ultimo=False):
    """Media de gris del primer (o del último) cuadro; None si no se pudo leer."""
    orden = ["ffmpeg", "-v", "error", "-nostdin"]
    if ultimo:
        orden += ["-sseof", "-0.05"]
    orden += ["-i", str(ruta), "-frames:v", "1", "-vf", "scale=64:64", "-f", "rawvideo",
              "-pix_fmt", "gray", "-"]
    proceso = subprocess.run(orden, capture_output=True)
    return sum(proceso.stdout) / len(proceso.stdout) if proceso.stdout else None


def _normalizar(texto):
    """Minúsculas, sin tildes ni puntuación: de "Cambiá." queda "cambia"."""
    plano = unicodedata.normalize("NFD", str(texto or ""))
    return "".join(c for c in plano if not unicodedata.combining(c) and c.isalnum()).lower()


def _palabras(texto):
    """Cuenta de palabras (los *asteriscos* de Lista no son palabras)."""
    return [p for p in str(texto or "").replace("*", " ").split() if p]


def _capas(plan):
    """Las capas del plan: las sueltas y las de cada panel."""
    return list(plan.get("capas") or []) + [c for p in (plan.get("paneles") or [])
                                            for c in p.get("capas") or []]


def _recorrer(plan, por_capa):
    """Aplica `por_capa` a cada capa del plan y a las anidadas en `props.hijos`."""
    def capa(c):
        por_capa(c)
        for hijo in (c.get("props") or {}).get("hijos") or []:
            capa(hijo)
    for c in _capas(plan):
        capa(c)


def _palabras_clave(plan):
    """[(texto, inicio_s)] de cada palabra de cada FraseClave, anidadas incluidas."""
    salida = []

    def por_capa(c):
        if c.get("componente") == "FraseClave":
            props = c.get("props") or {}
            salida.extend((w.get("texto"), w.get("inicio_s"))
                          for grupo in ("chica", "fuerte") for w in props.get(grupo) or [])
    _recorrer(plan, por_capa)
    return salida


def _textos(plan):
    """[(texto, aparece_s, hasta_s)] de cada texto que tiene que poder leerse. La FraseClave
    no entra (se lee mientras se dice); `hasta_s` es el de la capa que lo contiene."""
    salida = []

    def por_capa(c):
        comp, props, hasta = c.get("componente"), c.get("props") or {}, c.get("hasta_s")
        pares = []
        if comp == "TarjetaTitulo":
            pares = [(props.get("titulo"), props.get("inicio_s")),
                     (props.get("subtitulo"), props.get("inicio_s"))]
        elif comp in ("RotuloEnlace", "MaquinaEscribir"):
            pares = [(props.get("texto"), props.get("inicio_s"))]
        elif comp in ("Lista", "Flujo"):
            clave = "items" if comp == "Lista" else "pasos"
            pares = [(i.get("texto"), i.get("aparece_s")) for i in props.get(clave) or []]
        elif comp == "DosColumnas":
            for col in (props.get("izquierda"), props.get("derecha")):
                if col:
                    pares.append((col.get("titulo"), col.get("titulo_aparece_s")))
                    pares += [(i.get("texto"), i.get("aparece_s")) for i in col.get("items") or []]
        salida.extend((t, a, hasta) for t, a in pares if t)
    _recorrer(plan, por_capa)
    return salida


def _velocidad(cortes):
    """Palabras de los cortes por segundo hablado (lo que dura cada palabra, sin las pausas)."""
    palabras = cortes.get("palabras") or []
    hablado = sum(max(0.0, float(w.get("montaje_fin", 0.0))
                      - float(w.get("montaje_inicio", 0.0))) for w in palabras)
    return len(palabras) / hablado if hablado > 0 else 0.0


def _controles_tecnico(ruta, estilo, formato):
    """Lo medido sobre el archivo: tamaño, rotación, fps, códecs, faststart, duración,
    sincronía a/v y primer cuadro. Devuelve (controles, audio)."""
    ficha = tec.describir(ruta)
    v, a, c = (ficha.get("video") or {}, ficha.get("audio") or {},
               ficha.get("contenedor") or {})
    esp = (estilo.get("formatos") or {}).get(formato) or {}
    ancho, alto = v.get("ancho"), v.get("alto")
    quiere = (esp.get("ancho"), esp.get("alto"))
    total = c.get("duracion_s")
    dv, da = v.get("duracion_s") or total, a.get("duracion_s") or total
    desvio = None if dv is None or da is None else abs(dv - da)
    fps, cfr = v.get("fps"), v.get("cfr")
    fps_esp = esp.get("fps")
    rapido, primero = _faststart(ruta), _luminancia(ruta)
    filas = [
        ("dimensiones", (ancho, alto) == quiere, f"{ancho}x{alto}",
         f"{quiere[0]}x{quiere[1]}",
         "" if (ancho, alto) == quiere else "no es el tamaño del perfil"),
        ("rotación", v.get("rotacion") == 0, v.get("rotacion"), 0,
         "" if v.get("rotacion") == 0 else "hay rotación en la metadata"),
        ("fps", bool(cfr) and fps is not None and fps_esp is not None
         and abs(fps - fps_esp) < 1e-6, fps, fps_esp,
         "" if cfr else "el frame rate no es constante"),
        ("códec de video", v.get("codec") == "h264", v.get("codec"), "h264", ""),
        ("pix_fmt", v.get("pix_fmt") == "yuv420p", v.get("pix_fmt"), "yuv420p", ""),
        ("códec de audio", a.get("codec") == "aac", a.get("codec"), "aac", ""),
        ("sample rate", a.get("sample_rate") == 48000, a.get("sample_rate"), 48000, ""),
        ("estéreo", a.get("canales") == 2, a.get("canales"), 2,
         "" if a.get("canales") == 2 else "el audio no es estéreo"),
        ("faststart", rapido, rapido, True, "" if rapido else "el moov va después del mdat"),
        # el tope de 3 min y el aviso de 60 s son del reel; otro formato (largo) no tiene tope
        ("duración", total is not None and (formato != "reel" or total <= MAX_DURACION_S), total,
         f"≤ {MAX_DURACION_S:.0f} s" if formato == "reel" else f"sin tope ({formato})",
         "aviso: pasa de 60 s" if formato == "reel" and total and total > AVISO_DURACION_S else ""),
        ("sincronía a/v", desvio is not None and desvio <= CUADRO_S,
         None if desvio is None else round(desvio, 4), f"≤ {CUADRO_S:.4f} s",
         "" if desvio is None or desvio <= CUADRO_S else "el video y el audio no duran lo mismo"),
        ("primer cuadro", primero is not None and primero > UMBRAL_NEGRO,
         None if primero is None else round(primero, 1), "no negro", ""),
    ]
    return [_control(*f) for f in filas], a


def _controles_audio(audio, estilo):
    """Sonoridad integrada y pico verdadero contra el objetivo de la voz del estilo."""
    voz = (estilo.get("audio") or {}).get("voz") or {}
    medido = audio.get("loudness") or {}
    integrado, pico = medido.get("integrado_lufs"), medido.get("pico_verdadero_dbtp")
    lufs, tp_max = voz.get("lufs"), voz.get("tp_max")
    son = None not in (integrado, lufs) and abs(integrado - lufs) <= TOL_LUFS
    pico_ok = None not in (pico, tp_max) and pico <= tp_max
    return [_control("sonoridad", son, integrado, f"{lufs} ±{TOL_LUFS} LU",
                     "" if son else "la sonoridad integrada se sale del objetivo"),
            _control("pico", pico_ok, pico, f"≤ {tp_max} dBTP",
                     "" if pico_ok else "el pico verdadero pasa el techo")]


def _control_fundido(ruta, plan):
    """Si el plan cierra con `fundido`, el último cuadro tiene que ser casi negro."""
    if not (plan and plan.get("fundido")):
        return []
    ultimo = _luminancia(ruta, ultimo=True)
    return [_control("fundido final", ultimo is not None and ultimo < UMBRAL_NEGRO,
                     None if ultimo is None else round(ultimo, 1), "casi negro")]


def _controles_sincronia(plan, cortes):
    """Cada palabra de cada FraseClave: la dicha con el mismo texto, a ±0,15 s."""
    dichas = cortes.get("palabras") or []
    controles = []
    for texto, inicio in _palabras_clave(plan):
        nombre = f'sincronía "{texto}"'
        clave = _normalizar(texto)
        cerca = [] if inicio is None else [
            w for w in dichas if _normalizar(w.get("texto")) == clave
            and abs(float(w["montaje_inicio"]) - float(inicio)) <= VENTANA_SINC]
        if inicio is None or not cerca:
            controles.append(_control(nombre, False, None, f"±{TOL_SINC} s",
                                      "la palabra no tiene inicio_s en el plan" if inicio is None
                                      else "palabra en pantalla que no se dice"))
            continue
        hallado = min((float(w["montaje_inicio"]) for w in cerca),
                      key=lambda x: abs(x - float(inicio)))
        ok = abs(hallado - float(inicio)) <= TOL_SINC
        controles.append(_control(nombre, ok, round(hallado, 3),
                                  f"{float(inicio):.2f} ±{TOL_SINC} s",
                                  "" if ok else f'"{texto}" se dice en {hallado:.2f} s, '
                                                f"no en {float(inicio):.2f} s"))
    return controles


def _controles_legibilidad(plan, cortes):
    """Cada texto tiene que quedar en pantalla el tiempo que tarda en decirse en voz alta."""
    velocidad = _velocidad(cortes)
    controles = []
    for texto, aparece, hasta in _textos(plan):
        if velocidad <= 0 or aparece is None or hasta is None:
            continue
        necesario, disponible = len(_palabras(texto)) / velocidad, float(hasta) - float(aparece)
        ok = disponible >= necesario
        controles.append(_control(
            f'legibilidad "{texto}"', ok, round(disponible, 2), round(necesario, 2),
            "" if ok else f"necesita {necesario:.2f} s y está {disponible:.2f} s "
                          f"({velocidad:.2f} palabras/s)"))
    return controles


def analizar(final, estilo, formato, plan, cortes):
    """Todos los controles del video final, en orden."""
    controles, audio = _controles_tecnico(final, estilo, formato)
    controles += _controles_audio(audio, estilo) + _control_fundido(final, plan)
    if plan is not None and cortes is not None:
        controles += _controles_sincronia(plan, cortes) + _controles_legibilidad(plan, cortes)
    return controles


def _leer(ruta, que):
    if ruta is None:
        return None
    try:
        return json.loads(Path(ruta).read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise tec.ErrorTecnico(f"no se pudo leer {que} ({ruta}): {exc}") from exc


def main(argv=None):
    parser = argparse.ArgumentParser(description="Control de calidad del video final (B12-B13).")
    parser.add_argument("final")
    parser.add_argument("estilo")
    parser.add_argument("formato")
    parser.add_argument("salida")
    parser.add_argument("--plan")
    parser.add_argument("--cortes")
    args = parser.parse_args(argv)

    salida = Path(args.salida)
    salida.parent.mkdir(parents=True, exist_ok=True)
    try:
        estilo = _leer(args.estilo, "el estilo")
        if args.formato not in (estilo.get("formatos") or {}):
            raise tec.ErrorTecnico(f"el estilo no tiene el formato '{args.formato}'")
        controles = analizar(Path(args.final), estilo, args.formato,
                             _leer(args.plan, "el plan"), _leer(args.cortes, "los cortes"))
    except (tec.ErrorTecnico, KeyError) as exc:
        # Siempre queda el JSON: quien lo mire tiene que poder ver por qué no se pudo medir.
        salida.write_text(json.dumps({"controles": [], "ok": False, "error": str(exc)},
                                     indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    ok = all(c["ok"] for c in controles)
    salida.write_text(json.dumps({"archivo": str(args.final), "formato": args.formato,
                                  "ok": ok, "controles": controles},
                                 indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    if not ok:
        fallan = ", ".join(c["nombre"] for c in controles if not c["ok"])
        print(f"ERROR: {sum(not c['ok'] for c in controles)} control(es) en rojo: {fallan}",
              file=sys.stderr)
        return 1
    print(f"OK {args.salida}")
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    sys.exit(main())
