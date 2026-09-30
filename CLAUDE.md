# ICM Video Editor

Edita Reels profesionales: recibe un video de referencia y una carpeta de raw footage, aprende el lenguaje audiovisual del referente (ritmo, cortes, captions, gráficos, sonido) y lo aplica al material nuevo con Remotion + FFmpeg (+ HyperFrames). Sale `FINAL.mp4`.

`ACUERDOS.md` manda: si otro archivo lo contradice, vale ACUERDOS.md.

## ¿A qué vienes?

| Si vienes a... | Lee | 
|---|---|
| construir o seguir construyendo el ICM (cualquier cuenta de Claude) | `_construccion/RELEVO.md` |
| programar un slice PBT-IA (Claude Code) | `_construccion/PROGRAMADOR.md` y el contrato `_construccion/slices/S-NNN.md` que te pasaron |
| crear un estilo o editar un Reel | "Rutas del agente editor", abajo |

## Dónde está cada cosa

| Qué | Dónde |
|---|---|
| Contrato del proyecto (decisiones con ID) | `ACUERDOS.md` |
| Estado de la construcción y siguiente acción | `_construccion/ESTADO.md` |
| Fuentes del diseño (flujo v1 y v2, conversación, Shortify, ejemplo) | `_construccion/fuentes/` — solo las secciones que indica ESTADO.md |
| Etapas terminadas | `etapas/<ID>_<nombre>/CONTEXT.md` (existen solo las documentadas) |
| Herramientas | `_sistema/herramientas/CONTEXT.md` (cuando exista) |

## Rutas del agente editor

Se llena a medida que cada etapa queda documentada (A-005, A-007). Una etapa que no aparece aquí no existe para el agente editor.

| Si Pablo pide | Ir a |
|---|---|
| crear un estilo nuevo (nombre + referencia + marca) | `etapas/A01_ingesta-referencia/CONTEXT.md`; después, en orden: `etapas/A02_analisis-tecnico/CONTEXT.md` |
| seguir un estilo a medias | ver qué salidas ya existen en `referencias/<id>/` y `estilos/<slug>/` (cada CONTEXT.md dice las suyas) y seguir con la primera etapa sin salida |
| editar un Reel | todavía no se puede: el bloque B no está construido |
