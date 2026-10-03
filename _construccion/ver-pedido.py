#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Resumen de un .jsonl de `icm.ps1 -Salida` (stream-json de claude -p): que herramientas
uso el agente y sus ultimos pasos, sin volcar el archivo. Uso:
    python _construccion/ver-pedido.py <archivo.jsonl> [N ultimos pasos]
"""
import json, sys
sys.stdout.reconfigure(encoding="utf-8")
ruta = sys.argv[1]; n = int(sys.argv[2]) if len(sys.argv) > 2 else 8
pasos = []
with open(ruta, encoding="utf-8-sig", errors="replace") as f:
    for linea in f:
        linea = linea.strip()
        if not linea.startswith("{"):
            continue
        try:
            e = json.loads(linea)
        except ValueError:
            continue
        if e.get("type") == "assistant":
            for b in e.get("message", {}).get("content", []):
                if b.get("type") == "tool_use":
                    i = b.get("input", {})
                    d = i.get("command") or i.get("file_path") or i.get("url") or i.get("pattern") or ""
                    pasos.append(f"{b.get('name')}: {str(d)[:150]}")
                elif b.get("type") == "text" and b.get("text", "").strip():
                    pasos.append("TEXTO: " + b["text"].strip()[:200])
        elif e.get("type") == "result":
            pasos.append(f"RESULT ({e.get('duration_ms', 0) // 1000} s, {e.get('num_turns')} turnos): " + str(e.get("result", ""))[:1500])
print(f"{len(pasos)} pasos")
for p in pasos[-n:]:
    print("-", p)
