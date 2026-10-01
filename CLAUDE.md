# ICM Video Editor

Edita videos profesionales, en formato Reel o largo (A-013), con un estilo del repositorio (A-011): cada estilo se aprende una vez de un video de referencia (ritmo, cortes, captions, gráficos, sonido) y lleva la marca de su dueño. Remotion + FFmpeg (+ HyperFrames). Sale `FINAL.mp4`.

`ACUERDOS.md` manda: si otro archivo lo contradice, vale ACUERDOS.md.

Quién lo ejecuta: un solo agente, `claude-deep` (Claude Code + DeepSeek, en PowerShell en la PC de Pablo; A-018). Todo lo que piden las etapas se hace con sus herramientas: consola PowerShell o Bash, Read (también imágenes), WebSearch y WebFetch. Las paradas de Pablo son en la misma conversación: se le dice qué mirar y en qué ruta.

Cómo se corren los comandos de las etapas (comprobado de punta a punta el 2026-10-01):
- Son de PowerShell: con la herramienta PowerShell, no con Bash (en Bash se pierden las `\` de las rutas), desde la raíz del ICM salvo que la etapa diga otra carpeta. `<id>`, `<slug>`, `<raw>` y los marcadores como `R` se reemplazan por la ruta real en cada comando.
- Lo que la etapa manda "en segundo plano" (puede pasar del tiempo máximo de una llamada): `_sistema\herramientas\fondo.ps1`, como dice `_sistema/herramientas/CONTEXT.md`.
- FFmpeg, el Chrome sin pantalla, `Invoke-WebRequest -OutFile` y `Copy-Item` no crean carpetas: antes de escribir en una carpeta nueva, `New-Item -ItemType Directory -Force <carpeta>`. Las herramientas de Python del ICM crean las suyas.

## ¿A qué vienes?

| Si vienes a... | Lee | 
|---|---|
| construir o seguir construyendo el ICM (cualquier cuenta de Claude) | `_construccion/RELEVO.md` |
| programar un slice PBT-IA (Claude Code) | `_construccion/PROGRAMADOR.md` y el contrato `_construccion/slices/S-NNN.md` que te pasaron |
| crear un estilo o editar un video | "Rutas del agente editor", abajo |

## Dónde está cada cosa

| Qué | Dónde |
|---|---|
| Contrato del proyecto (decisiones con ID) | `ACUERDOS.md` |
| Estado de la construcción y siguiente acción | `_construccion/ESTADO.md` |
| Fuentes del diseño (flujo v1 y v2, conversación, Shortify, ejemplo) | `_construccion/fuentes/` — solo las secciones que indica ESTADO.md |
| Etapas terminadas | `etapas/<ID>_<nombre>/CONTEXT.md` (existen solo las documentadas) |
| Herramientas | `_sistema/herramientas/CONTEXT.md` |
| Perfiles de formato (reel, largo) | `_sistema/formatos/<formato>.md` |
| Estilos (repositorio, A-011) | `estilos/<slug>/` (estilo.md, EDITING_STYLE.md, marca/) |
| Componentes de video (Remotion) | `_sistema/remotion/COMPONENTES.md` |

## Rutas del agente editor

Se llena a medida que cada etapa queda documentada (A-005, A-007). Una etapa que no aparece aquí no existe para el agente editor.

| Si Pablo pide | Ir a |
|---|---|
| crear un estilo nuevo (nombre + referencia + marca) | `etapas/A01_ingesta-referencia/CONTEXT.md`; después, en orden: `etapas/A02_analisis-tecnico/CONTEXT.md`, `etapas/A03_transcripcion-referencia/CONTEXT.md`, `etapas/A04_visual/CONTEXT.md`, `etapas/A05_audio/CONTEXT.md`, `etapas/A06_narrativa/CONTEXT.md`, `etapas/A07_estilo/CONTEXT.md`, `etapas/A08_sistema-de-estilo/CONTEXT.md` |
| seguir un estilo a medias | ver qué salidas ya existen en `referencias/<id>/` y `estilos/<slug>/` (cada CONTEXT.md dice las suyas) y seguir con la primera etapa sin salida |
| editar un video (estilo + formato + material) | `etapas/B01_ingesta-video/CONTEXT.md`; después `etapas/B02_transcripcion-raw/CONTEXT.md`, `etapas/B03_visual-raw/CONTEXT.md`, `etapas/B04_mapa-contenido/CONTEXT.md` , `etapas/B05_estructura/CONTEXT.md` (parada de Pablo), `etapas/B06_momentos-visuales/CONTEXT.md`, `etapas/B07_plan/CONTEXT.md`, `etapas/B08_corte/CONTEXT.md`, `etapas/B09_voz-y-mezcla/CONTEXT.md`, `etapas/B10_render/CONTEXT.md` y `etapas/B11_revision/CONTEXT.md` (parada de Pablo), `etapas/B12_entrega/CONTEXT.md`. B13 (portada y textos de publicación) todavía no está documentada: si Pablo la pide, parar y avisar |
