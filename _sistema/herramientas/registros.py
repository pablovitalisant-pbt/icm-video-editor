"""Los tokens que gastó el agente en un video, leídos del registro que deja el programa que lo
corrió (S-148): las sesiones de Claude Code y de Codex que trabajaron ese video, con el modelo y los
tokens de cada mensaje. No pone precios (eso es S-149). Como módulo: leer_registros(id_video,
desde, hasta, costos, rutas=None) -> dict."""

import glob
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

CLAVES = ("input_tokens", "cached_input_tokens", "output_tokens")   # el orden importa
# Criterio viejo (respaldo): `videos` + separadores + el id, que no sigue con letra, número, `-`,
# `_` ni `.`. El nuevo (S-148): el comando de `tiempos.py`, con el id seguido de espacio o comillas.
IDS = re.compile(r"videos[\\/]+([A-Za-z0-9._-]+)(?![A-Za-z0-9._-])")
CORRIDO = re.compile(r"tiempos\.py\s+videos[\\/]+([A-Za-z0-9._-]+)(?=\s|[\"'])")
USO = "uso: registros.py <id_video> <desde ISO> <hasta ISO> <costos.json> <salida.json> [--registro <ruta> ...]"


class ErrorRegistros(Exception):
    """Un uso o un archivo que no se puede leer."""


def instante(texto):
    """ISO con desfase (o en `Z`) a un instante con zona. Sin desfase: la hora local de esta PC."""
    momento = datetime.fromisoformat(texto.replace("Z", "+00:00"))
    return momento if momento.tzinfo else momento.replace(tzinfo=datetime.now().astimezone().tzinfo)


def dentro(texto, inicio, fin):
    """Si la hora ISO de un mensaje cae en la ventana (una hora que no se entiende, no)."""
    try:
        return inicio <= instante(texto) <= fin
    except (TypeError, ValueError):
        return False


def mensaje(t, modelo, entrada, cinco, una, lectura, salida, limites=None):
    """Un mensaje con las claves de la salida. Los límites de la cuenta, si el formato los trae."""
    principal = (limites or {}).get("primary") or {}
    reinicio = principal.get("resets_at")
    return {"t": t, "modelo": modelo, "entrada": entrada, "cache_escritura_5m": cinco,
            "cache_escritura_1h": una, "cache_lectura": lectura, "salida": salida,
            "limite_pct": principal.get("used_percent"),
            "limite_ventana_min": principal.get("window_minutes"),
            "limite_reinicio": (datetime.fromtimestamp(reinicio, timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
                                if isinstance(reinicio, (int, float)) else None),
            "plan": (limites or {}).get("plan_type")}


def mensaje_claude(datos):
    """El mensaje de una línea de Claude Code, como {id: mensaje}, o {} si no trae uno."""
    cuerpo = datos.get("message") or {}
    uso = cuerpo.get("usage") if datos.get("type") == "assistant" else None
    if not isinstance(uso, dict) or cuerpo.get("model") == "<synthetic>":
        return {}
    escritura = uso.get("cache_creation") or {}
    cinco = escritura.get("ephemeral_5m_input_tokens") or 0
    una = escritura.get("ephemeral_1h_input_tokens") or 0
    if not escritura:                      # sin `cache_creation`, todo va a 5m
        cinco, una = uso.get("cache_creation_input_tokens") or 0, 0
    return {cuerpo.get("id") or datos.get("uuid"): mensaje(
        datos.get("timestamp"), cuerpo.get("model"), uso.get("input_tokens") or 0, cinco, una,
        uso.get("cache_read_input_tokens") or 0, uso.get("output_tokens") or 0)}


def leer_archivo(archivo, id_video, inicio, fin, formato=None):
    """Una sola pasada por el archivo: los mensajes de la ventana, los ids para los que corrió
    `tiempos.py`, si el buscado aparece nombrado, sus líneas rotas y su formato. Línea por línea."""
    mensajes, videos, rotas, nombra, codex, corrio = [], [], 0, False, False, False
    por_id, total, modelo = {}, None, None
    try:
        manejador = open(archivo, encoding="utf-8", errors="replace")
    except OSError as exc:
        print(f"AVISO: no se puede abrir {archivo}: {exc}", file=sys.stderr)
        return {"mensajes": [], "videos": [], "rotas": 0, "nombra": False, "formato": None}
    with manejador:
        for linea in manejador:
            if "videos" in linea:            # el criterio es textual: se busca en la línea cruda
                videos = list(dict.fromkeys(videos + CORRIDO.findall(linea)))
                corrio = corrio or id_video in videos
                nombra = nombra or id_video in IDS.findall(linea)      # el criterio viejo
            if ('"usage"' not in linea and "token_count" not in linea
                    and "turn_context" not in linea):
                continue
            try:
                datos = json.loads(linea)
            except ValueError:
                rotas += 1
                continue
            if not isinstance(datos, dict):
                continue
            if datos.get("type") == "assistant":
                por_id.update(mensaje_claude(datos))     # el mismo id: vale la última línea
                continue
            if datos.get("type") == "turn_context":
                modelo = (datos.get("payload") or {}).get("model")
                continue
            carga = datos.get("payload") or {}
            acumulado = (carga.get("info") or {}).get("total_token_usage")
            if (datos.get("type") != "event_msg" or carga.get("type") != "token_count"
                    or not isinstance(acumulado, dict)):
                continue
            codex = True
            ahora = [acumulado.get(clave) or 0 for clave in CLAVES]
            salto = [nuevo - viejo for nuevo, viejo in zip(ahora, total or [0, 0, 0])]
            total = ahora
            if not any(salto):                           # un evento repetido no es un mensaje
                continue
            mensajes.append(mensaje(datos.get("timestamp"), modelo, salto[0] - salto[1], 0, 0,
                                    salto[1], salto[2], carga.get("rate_limits")))
    return {"mensajes": [m for m in list(por_id.values()) + mensajes
                         if dentro(m["t"], inicio, fin)],
            "videos": videos[:20], "rotas": rotas, "nombra": nombra, "corrio": corrio,
            "formato": formato or ("codex" if codex else "claude-code")}


def leer_registros(id_video, desde, hasta, costos, rutas=None):
    """El gasto de `id_video` en la ventana [desde, hasta], en la forma del JSON de salida."""
    try:
        inicio, fin = instante(desde), instante(hasta)
    except (TypeError, ValueError) as exc:
        raise ErrorRegistros(f"desde/hasta no son horas ISO: {exc}")
    try:
        config = json.loads(Path(costos).read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise ErrorRegistros(f"no se puede leer {costos}: {exc}")
    if not isinstance(config, dict):
        raise ErrorRegistros(f"{costos} no tiene la forma de costos.json")
    candidatos = []                     # los archivos de los patrones modificados en la ventana
    for registro in config.get("registros") or []:
        patron = str(Path(str(registro.get("patron"))).expanduser())
        for ruta in glob.glob(patron, recursive=True):
            punto = Path(ruta)
            try:
                if punto.is_file() and punto.stat().st_mtime >= inicio.timestamp():
                    candidatos.append((punto, registro.get("formato")))
            except OSError:
                continue
    leidos = {str(archivo): leer_archivo(archivo, id_video, inicio, fin, formato)
              for archivo, formato in candidatos}      # cada archivo, una sola vez
    alguna = any(leido["corrio"] for leido in leidos.values())   # si alguna sesión es del video
    criterio = "registro" if rutas else ("tiempos" if alguna else "nombra")
    if criterio == "nombra" and leidos:                # ninguna sesión corrió tiempos.py: valen
        print(f"ninguna sesión corrió tiempos.py para {id_video}: se usan las que lo nombran",
              file=sys.stderr)                         # las que lo nombran, y se avisa
    elegidas, otras = [], set()
    for ruta in rutas or []:                           # con --registro, esas rutas y nada más
        archivo = Path(ruta).expanduser()
        if archivo.is_file():
            elegidas.append(archivo)
        else:
            print(f"AVISO: no se puede abrir {archivo}", file=sys.stderr)
    for archivo, _ in candidatos:
        leido = leidos[str(archivo)]
        if criterio == "registro" or not leido["corrio" if criterio == "tiempos" else "nombra"]:
            if leido["mensajes"]:
                otras.add(str(archivo))                # otro trabajo, con mensajes en la ventana
            continue
        elegidas.append(archivo)
        if leido["formato"] == "claude-code":          # la sesión `X.jsonl` tiene al lado `X/`
            elegidas += sorted((archivo.parent / archivo.stem / "subagents").glob("*.jsonl"))
    sesiones, mensajes = [], []
    for indice, archivo in enumerate(dict.fromkeys(elegidas)):
        leido = leidos.get(str(archivo)) or leer_archivo(archivo, id_video, inicio, fin)
        for un_mensaje in leido["mensajes"]:
            un_mensaje["sesion"] = indice
            mensajes.append(un_mensaje)
        sesiones.append({"ruta": str(archivo), "formato": leido["formato"],
                         "mensajes": len(leido["mensajes"]), "videos": leido["videos"],
                         "lineas_rotas": leido["rotas"]})
    mensajes.sort(key=lambda un_mensaje: un_mensaje["t"])
    otras -= {sesion["ruta"] for sesion in sesiones}
    return {"video": id_video, "desde": desde, "hasta": hasta, "sesiones": sesiones,
            "mensajes": mensajes, "otras_sesiones": {"n": len(otras), "rutas": sorted(otras)[:20]},
            "criterio": criterio}


def main():
    args = sys.argv[1:]
    if (len(args) < 5 or len(args) % 2 == 0
            or any(args[i] != "--registro" for i in range(5, len(args), 2))):
        raise ErrorRegistros(USO)
    datos = leer_registros(*args[:4], rutas=args[6::2] or None)
    destino = Path(args[4])
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_text(json.dumps(datos, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"OK {len(datos['mensajes'])} mensajes de {len(datos['sesiones'])} sesiones\n{args[4]}")
    return 0


if __name__ == "__main__":
    for flujo in (sys.stdout, sys.stderr):
        flujo.reconfigure(encoding="utf-8")
    try:
        sys.exit(main())
    except ErrorRegistros as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        sys.exit(2)
