# ICM Video Editor

Edita videos profesionales, en formato Reel o largo (A-013), con un estilo del repositorio (A-011): cada estilo se aprende una vez de un video de referencia (ritmo, cortes, captions, gráficos, sonido) y lleva la marca de su dueño. Remotion + FFmpeg (+ HyperFrames). Sale `FINAL.mp4`.

`ACUERDOS.md` manda: si otro archivo lo contradice, vale ACUERDOS.md.

Quién lo ejecuta: un solo agente, `claude-deep` (Claude Code + DeepSeek, en PowerShell en la PC de Pablo; A-018). Todo lo que piden las etapas se hace con sus herramientas: consola PowerShell, Read (también imágenes), WebSearch, WebFetch y Stitch. Las paradas de Pablo son en la misma conversación: se le dice qué mirar y en qué ruta.

Cómo se corren los comandos de las etapas (comprobado de punta a punta el 2026-10-01):
- Son de PowerShell: con la herramienta PowerShell, no con Bash (en Bash se pierden las `\` de las rutas), desde la raíz del ICM salvo que la etapa diga otra carpeta. `<id>`, `<slug>`, `<raw>` y los marcadores como `R` se reemplazan por la ruta real en cada comando.
- Lo que la etapa manda "en segundo plano" (puede pasar del tiempo máximo de una llamada): `_sistema\herramientas\fondo.ps1`, como dice `_sistema/herramientas/CONTEXT.md`.
- Borrar no se puede (A-020): para rehacer una salida se sobrescribe; lo que sobra se deja y se anota en `ejecucion.md`.
- FFmpeg, el Chrome sin pantalla, `Invoke-WebRequest -OutFile` y `Copy-Item` no crean carpetas: antes de escribir en una carpeta nueva, `New-Item -ItemType Directory -Force <carpeta>`. Las herramientas de Python del ICM crean las suyas.

## Modo de ejecución: en silencio entre paradas (A-020)

Se abre con `pwsh -NoProfile -File icm.ps1` en la carpeta del ICM (la primera vez, Claude Code pregunta si se confía en la carpeta: sí; sin consola, `-Pedido` y `-Salida`, ver el encabezado de `icm.ps1`): claude-deep en modo de permisos auto, sin preguntas (prohibidos: Bash, borrar, `git commit`/`push`, el modo plan y el widget de preguntas). Lo normal es que Pablo dé solo la referencia (URL o archivo) y la carpeta del material. Desde ahí:

- El único texto que el agente le escribe a Pablo es un mensaje de parada. No confirma que entendió, no avisa avances, no pregunta si sigue, no pide permiso, no resume lo hecho. Al cerrar una etapa abre la siguiente en el mismo turno; entre herramientas, nada de texto (o una línea).
- Paradas, las únicas:
  - A07, solo si el estilo es nuevo: EDITING_STYLE y marca.
  - B05: estructura y script lock.
  - B11: el candidato (y, si Pablo pide cambiar el diseño o los sonidos, las de B11 pasos 5 y 6).
  - Fin: B12 entregado.
  - Bloqueo: solo cuando no se puede seguir sin Pablo (un archivo o dato que solo él tiene, la referencia sin audio, varias cámaras sin herramienta para sincronizarlas, una descarga que falla siempre, algo que el ICM no sabe hacer). Lo que se puede resolver se resuelve en silencio: reintentar, crear la carpeta, leer el log, otro camino de la misma etapa.
- Lo que el pedido no dice se decide con la tabla de abajo, sin preguntar. Cada decisión por defecto y cada problema resuelto se anota, con su etapa, en `ejecucion.md` del estilo (`estilos/<slug>/`, bloque A) o del video (`videos/<id>/`, bloque B); no en el chat.
- Mensaje de parada, corto, siempre igual y en español neutro con tú (elige, quieres; nunca vos: elegí, querés):
  ```
  PARADA <etapa>: <qué decide Pablo, en una línea>
  Mirar: <rutas>
  Decidí yo: <lo que Pablo podría querer cambiar, máximo 3 líneas, o "nada">
  Pregunta: <una sola>
  ```
  El de fin dice `FIN` en vez de `PARADA` y, en vez de la pregunta, las rutas de `FINAL.mp4` y `REPORTE.md`. El de bloqueo dice `BLOQUEO <etapa>`, qué falta y la pregunta.
- Con la respuesta de Pablo se sigue en silencio hasta la próxima parada.

| Si el pedido no dice... | Se hace |
|---|---|
| qué estilo | el que ya se hizo con esa referencia (un `estilos/*/estilo.md` cuyo `referencia` es `referencias/<id>`; el `<id>` sale como en A01 paso 1) y se salta el bloque A; si no hay, uno nuevo (bloque A) |
| nombre del estilo nuevo | `<marca> <canal de la referencia>` (slug: por ejemplo `servicios-digitales-pbt-alex-hormozi`) |
| dueño y marca | Pablo, Servicios Digitales PBT: en A07 se copia `marca/` de `estilos/servicios-digitales-pbt/` en vez de sacarla de la web |
| formato | `reel` |
| idioma del raw | español (`es`), salvo que el guion o los nombres del material digan otro |
| video principal | B01 paso 3 |
| qué parte se edita | B02 paso 4 (lo elige el agente; Pablo lo ve en la parada de B05) |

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
| editar con una referencia y una carpeta de material (lo normal; modo de ejecución de arriba) | si ya hay estilo con esa referencia, directo a "editar un video"; si no, primero "crear un estilo nuevo" y después "editar un video", en el mismo pedido |
| crear un estilo nuevo (nombre + referencia + marca) | `etapas/A01_ingesta-referencia/CONTEXT.md`; después, en orden: `etapas/A02_analisis-tecnico/CONTEXT.md`, `etapas/A03_transcripcion-referencia/CONTEXT.md`, `etapas/A04_visual/CONTEXT.md`, `etapas/A05_audio/CONTEXT.md`, `etapas/A06_narrativa/CONTEXT.md`, `etapas/A07_estilo/CONTEXT.md`, `etapas/A08_sistema-de-estilo/CONTEXT.md` |
| seguir un estilo a medias | ver qué salidas ya existen en `referencias/<id>/` y `estilos/<slug>/` (cada CONTEXT.md dice las suyas) y seguir con la primera etapa sin salida |
| editar un video (estilo + formato + material) | `etapas/B01_ingesta-video/CONTEXT.md`; después `etapas/B02_transcripcion-raw/CONTEXT.md`, `etapas/B03_visual-raw/CONTEXT.md`, `etapas/B04_mapa-contenido/CONTEXT.md` , `etapas/B05_estructura/CONTEXT.md` (parada de Pablo), `etapas/B06_momentos-visuales/CONTEXT.md`, `etapas/B07_plan/CONTEXT.md`, `etapas/B08_corte/CONTEXT.md`, `etapas/B09_voz-y-mezcla/CONTEXT.md`, `etapas/B10_render/CONTEXT.md` y `etapas/B11_revision/CONTEXT.md` (parada de Pablo), `etapas/B12_entrega/CONTEXT.md`. B13 (portada y textos de publicación) todavía no está documentada: si Pablo la pide, parar y avisar |
