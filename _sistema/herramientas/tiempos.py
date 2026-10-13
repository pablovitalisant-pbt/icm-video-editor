"""Cuánto tarda cada etapa, sin contar la espera de la respuesta de la persona (S-130, S-147): cada
etapa anota `inicio` y `fin`; una pausa para preguntar, `espera` y `sigue`; y `aprobado` cierra la
etapa que esperaba a Pablo, como un `fin`. Uso, sobre <carpeta_video>:
  inicio|fin|espera|sigue <etapa> [nota] [--en <ISO>] | pedido [--en <ISO>] [--parada]
  aprobado <etapa> [nota] [--en <ISO>] | --resumen   (va a tiempos.tsv; el resumen a tiempos.json)"""

import json
import os
import sys
from datetime import datetime
from pathlib import Path


class ErrorTiempos(Exception):
    """Un uso o un orden de eventos que no se puede anotar."""


def iso(instante): return instante.isoformat(timespec="seconds") if instante else None


def local(instante): return instante.astimezone().strftime("%m-%d %H:%M:%S") if instante else ""


def con_zona(instante):
    """Sin desfase es hora local (los `.tsv` viejos y `TIEMPOS_AHORA`): así se comparan siempre."""
    return instante.astimezone() if instante.tzinfo is None else instante


def parsear(texto, quien):
    try:
        return con_zona(datetime.fromisoformat(texto))
    except ValueError:
        raise ErrorTiempos(f"{quien} no es un ISO: {texto}")


def ahora():
    fijado = os.environ.get("TIEMPOS_AHORA")
    return parsear(fijado, "TIEMPOS_AHORA") if fijado else datetime.now().astimezone()


def leer(ruta):
    """El .tsv en orden: (instante, evento, etapa, nota)."""
    if not ruta.is_file():
        return []
    filas = []
    for linea in ruta.read_text(encoding="utf-8").splitlines()[1:]:
        campos = (linea.split("\t") + ["", "", "", ""])[:4]
        if campos[0]:
            filas.append((con_zona(datetime.fromisoformat(campos[0])), *campos[1:]))
    return filas


def escribir(carpeta, ruta, filas):
    if not ruta.is_file():
        carpeta.mkdir(parents=True, exist_ok=True)
        ruta.write_text("instante\tevento\tetapa\tnota\n", encoding="utf-8")
    with ruta.open("a", encoding="utf-8", newline="") as archivo:
        archivo.writelines(f"{iso(i)}\t{ev}\t{e}\t{n}\n" for i, ev, e, n in filas)


def momento(filas, en):
    """La hora del evento: `--en` o el reloj. Ni antes del último evento ni en el futuro."""
    instante = parsear(en, "--en") if en else ahora()
    if filas and instante < filas[-1][0]:
        raise ErrorTiempos(f"--en es anterior al último evento ({iso(filas[-1][0])})")
    if instante > ahora():
        raise ErrorTiempos(f"--en es posterior a ahora ({iso(ahora())})")
    return instante


def etapa_abierta(filas):
    """La etapa con un `inicio` sin `fin` ni `aprobado`: solo puede haber una."""
    abiertas = {}
    for _, evento, etapa, _ in filas:
        if evento in ("inicio", "aprobado", "fin"):
            abiertas[etapa] = evento == "inicio"
    return next((etapa for etapa, sigue in abiertas.items() if sigue), None)


def anotar(carpeta, evento, etapa, nota, en=None):
    ruta = carpeta / "tiempos.tsv"
    filas = leer(ruta)
    ultimo = ([ev for _, ev, e, _ in filas if e == etapa] or [""])[-1]
    abierta, espera = ultimo in ("inicio", "espera", "sigue"), ultimo == "espera"
    if evento == "inicio":
        if etapa == "B12" and not any(ev == "aprobado" for _, ev, _, _ in filas):
            raise ErrorTiempos("falta la aprobación: anota aprobado B11 con la respuesta de Pablo")
        otra = etapa_abierta(filas)
        if otra:
            raise ErrorTiempos(f"{otra} está abierta: anota su fin antes de abrir {etapa}")
    if evento == "aprobado" and not espera:
        raise ErrorTiempos(f"{etapa} no tiene una espera abierta: "
                           "anota la espera con --en <hora del mensaje de parada>")
    if evento != "inicio" and not abierta:
        raise ErrorTiempos(f"{etapa} no tiene un inicio abierto")
    if evento == "sigue" and not espera:
        raise ErrorTiempos(f"{etapa} no tiene una espera abierta")
    if evento in ("espera", "fin") and espera:
        raise ErrorTiempos(f"{etapa} tiene una espera abierta (falta su sigue)")
    instante = momento(filas, en)
    nuevas = [(instante, evento, etapa, nota)]
    if evento == "aprobado":
        nuevas.insert(0, (instante, "sigue", etapa, ""))
    escribir(carpeta, ruta, nuevas)
    print(f"OK {evento} {etapa} {iso(instante)}")
    return 0


def pedido(carpeta, en=None, parada=False):
    """El primer evento del video: la etapa `inicio`, del pedido a que el agente arranca."""
    ruta = carpeta / "tiempos.tsv"
    if leer(ruta):
        raise ErrorTiempos("pedido va primero")
    t0, t = momento([], en), ahora()
    medio = [(t0, "espera", "inicio", ""), (t, "sigue", "inicio", "")] if parada else []
    escribir(carpeta, ruta, [(t0, "inicio", "inicio", ""), *medio, (t, "fin", "inicio", "pedido")])
    print(f"OK pedido {iso(t0)}")
    return 0


def resumen(carpeta):
    filas = leer(carpeta / "tiempos.tsv")
    if not filas:
        raise ErrorTiempos(f"no hay tiempos en {carpeta}")
    etapas, abiertas, esperas = [], {}, {}
    for instante, evento, etapa, _ in filas:
        if evento == "inicio":
            actual = {"etapa": etapa, "inicio": instante, "fin": None, "espera_s": 0.0,
                      "vuelta": sum(1 for e in etapas if e["etapa"] == etapa) + 1}
            etapas.append(actual)
            abiertas[etapa] = actual
            esperas.pop(etapa, None)
        elif evento == "espera":
            esperas[etapa] = instante
        elif evento == "sigue":
            abiertas[etapa]["espera_s"] += (instante - esperas.pop(etapa)).total_seconds()
        else:                                            # fin o aprobado
            abiertas.pop(etapa)["fin"] = instante
            esperas.pop(etapa, None)
    primero, ultimo = filas[0][0], filas[-1][0]
    for etapa, desde in esperas.items():
        abiertas[etapa]["espera_s"] += (ultimo - desde).total_seconds()
    for e in etapas:
        e["total_s"] = ((e["fin"] or ultimo) - e["inicio"]).total_seconds()
        e["trabajo_s"] = e["total_s"] - e["espera_s"]
    aprobado = next((i for i, ev, _, _ in reversed(filas) if ev == "aprobado"), None)
    pedido_hora = etapas[0]["inicio"] if etapas and etapas[0]["etapa"] == "inicio" else None
    desde = pedido_hora or primero
    hasta = None
    if aprobado:
        dentro = [e for e in etapas if e["inicio"] < aprobado]
        reloj = (aprobado - desde).total_seconds()
        cubierto = sum((min(e["fin"] or ultimo, aprobado) - e["inicio"]).total_seconds() for e in dentro)
        hasta = {"total_s": reloj, "sin_registro_s": max(0.0, reloj - cubierto),
                 "trabajo_s": sum(e["trabajo_s"] for e in dentro), "espera_s": sum(e["espera_s"] for e in dentro)}
    avisos = [f"{e['etapa']} vuelta {e['vuelta']} dura 0 s (inicio y fin anotados juntos)"
              for e in etapas if e["fin"] and e["total_s"] == 0]
    avisos += [f"{e['etapa']} quedó abierta" for e in etapas if e["fin"] is None and e is not etapas[-1]]
    avisos += [f"{etapa} tiene una espera sin sigue" for etapa in esperas]
    avisos += [f"sin pedido: el tiempo empieza en {etapas[0]['etapa']}"] if etapas and not pedido_hora else []
    total, espera = (ultimo - primero).total_seconds(), sum(e["espera_s"] for e in etapas)
    datos = {"etapas": [{**e, "inicio": iso(e["inicio"]), "fin": iso(e["fin"])} for e in etapas],
             "total_s": total, "espera_s": espera, "trabajo_s": total - espera,
             "pedido": iso(pedido_hora), "aprobado": iso(aprobado), "hasta_aprobacion": hasta,
             "avisos": avisos}
    (carpeta / "tiempos.json").write_text(
        json.dumps(datos, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    nombres = [e["etapa"] + (" (abierta)" if e["fin"] is None else "") for e in etapas] + ["etapa"]
    ancho = max(len(nombre) for nombre in nombres)
    print(f"{'etapa':<{ancho}}{'vuelta':>7}{'inicio':>16}{'fin':>16}{'trabajo':>9}{'espera':>8}")
    for nombre, e in zip(nombres, etapas):
        print(f"{nombre:<{ancho}}{e['vuelta']:>7}{local(e['inicio']):>16}{local(e['fin']):>16}"
              f"{e['trabajo_s'] / 60:>9.1f}{e['espera_s'] / 60:>8.1f}")
    print(f"Total: {(total - espera) / 60:.1f} min de trabajo + {espera / 60:.1f} min de espera")
    if hasta:
        print(f"Pedido -> aprobado: {hasta['total_s'] / 60:.1f} min (trabajo {hasta['trabajo_s'] / 60:.1f}"
              f" + espera {hasta['espera_s'] / 60:.1f} + sin registro {hasta['sin_registro_s'] / 60:.1f})")
    for aviso in avisos:
        print(f"AVISO {aviso}")
    return 0


def main():
    args = sys.argv[1:]
    if len(args) < 2:
        raise ErrorTiempos("uso: tiempos.py <carpeta_video> <evento> ... (los eventos, en el encabezado)")
    carpeta, resto = Path(args[0]), args[1:]
    if resto[0] == "--resumen":
        return resumen(carpeta)
    libres, en, parada = [], None, False
    while resto:
        cabeza = resto.pop(0)
        if cabeza == "--parada":
            parada = True
        elif cabeza == "--en":
            if not resto:
                raise ErrorTiempos("--en necesita un ISO")
            en = resto.pop(0)
        elif not cabeza.startswith("--"):
            libres.append(cabeza)
    if libres and libres[0] == "pedido":
        return pedido(carpeta, en, parada)
    if parada:
        raise ErrorTiempos("--parada es solo de pedido")
    if libres and libres[0] in ("inicio", "fin", "espera", "sigue", "aprobado") and len(libres) > 1 and libres[1]:
        return anotar(carpeta, libres[0], libres[1], " ".join(libres[2:]), en)
    raise ErrorTiempos(f"evento desconocido: {' '.join(args[1:])}")


if __name__ == "__main__":
    for flujo in (sys.stdout, sys.stderr):
        flujo.reconfigure(encoding="utf-8")
    try:
        sys.exit(main())
    except ErrorTiempos as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        sys.exit(2)
