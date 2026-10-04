# ICM Video Editor

Edita videos profesionales, en formato Reel o largo (A-013), combinando dos estilos de la biblioteca (A-022): un estilo de edición (se aprende una vez de un video de referencia: ritmo, cortes, zoom, transiciones, sonido) y un estilo de gráficos (el look de los gráficos). Cada gráfico se dibuja para la idea que apoya; no hay plantillas (A-023). Remotion + FFmpeg + HyperFrames. Sale `FINAL.mp4`.

`ACUERDOS.md` manda: si otro archivo lo contradice, vale ACUERDOS.md.

Quién lo ejecuta: tú, el agente que está leyendo esto, sea cual sea el modelo o el programa (A-025). No se abre otro agente ni otro programa para que edite: las etapas se ejecutan con tus propias herramientas, que son una consola de PowerShell en la PC donde está esta carpeta, lectura de archivos y de imágenes, y acceso a la web. Lo que una etapa necesita está en los archivos y comandos que nombra su `CONTEXT.md`, no en skills ni plugins. (`AGENTS.md` apunta a este archivo para los agentes que buscan ese nombre.) Las paradas de Pablo son en la misma conversación: se le dice qué mirar y en qué ruta.

## Si te piden iniciar, ejecutar o comenzar el ICM

Es para editar un video: la ruta "editar con una referencia y una carpeta de material" de "Rutas del agente editor", ejecutada por ti. No es para construir el ICM, ni para leer `_construccion/`, ni para informar el estado del proyecto, ni para retomar un video anterior (eso se hace solo si Pablo nombra ese video).

- Si el pedido trae la carpeta del material: empieza por la primera etapa de la ruta, sin anunciarlo.
- Si no la trae, un solo mensaje y nada más (sin opciones, sin resumen, sin leer más archivos):
  ```
  PARADA inicio: falta el material del video
  Pregunta: ¿en qué carpeta está el material (el video grabado y, si hay, el guion y el material de apoyo)? Si quieres el estilo de edición de otro video, dame también esa referencia (URL o archivo).
  ```

Cómo se corren los comandos de las etapas (comprobado de punta a punta el 2026-10-01):
- Son de PowerShell: con la herramienta de consola de PowerShell que tengas, no con Bash (en Bash se pierden las `\` de las rutas), desde la raíz del ICM salvo que la etapa diga otra carpeta. La consola recuerda la carpeta de la llamada anterior: si un comando entró a otra carpeta (`Set-Location`), la llamada siguiente empieza con `Set-Location <raíz del ICM>` (medido el 2026-10-03: sin eso las rutas relativas de la etapa fallan con "Cannot find path"). `<id>`, `<slug>`, `<edicion>`, `<graficos>`, `<dueño>`, `<raw>` y los marcadores como `R` se reemplazan por el valor real en cada comando (los del video están en `videos/<id>/video.md`).
- Lo que la etapa manda "en segundo plano" (puede pasar del tiempo máximo de una llamada): `_sistema\herramientas\fondo.ps1`, como dice `_sistema/herramientas/CONTEXT.md`.
- Borrar no se puede (A-020): para rehacer una salida se sobrescribe; lo que sobra se deja y se anota en `ejecucion.md`.
- FFmpeg, el Chrome sin pantalla, `Invoke-WebRequest -OutFile` y `Copy-Item` no crean carpetas: antes de escribir en una carpeta nueva, `New-Item -ItemType Directory -Force <carpeta>`. Las herramientas de Python del ICM crean las suyas.

## Modo de ejecución: en silencio entre paradas (A-020)

Vale para cualquier agente. No se usa: borrar, `git commit`/`push`, el modo plan ni los widgets de preguntas (las preguntas van como texto, en el mensaje de parada). Lo normal es que Pablo dé solo la carpeta del material y, si quiere, una referencia (URL o archivo). Desde ahí:

- El único texto que el agente le escribe a Pablo es un mensaje de parada. No confirma que entendió, no avisa avances, no pregunta si sigue, no pide permiso, no resume lo hecho. Al cerrar una etapa abre la siguiente en el mismo turno; entre herramientas, nada de texto (o una línea).
- Paradas, las únicas:
  - M01, solo si la marca es nueva: `marca.json`.
  - A07, solo si el estilo de edición es nuevo: EDITING_STYLE.
  - G02, solo si el estilo de gráficos es nuevo: el catálogo.
  - B05: estructura y script lock.
  - B11: el candidato.
  - U01 o U02, cuando se actualiza un estilo: el cambio.
  - Fin: B12 entregado.
  - Bloqueo: solo cuando no se puede seguir sin Pablo (un archivo o dato que solo él tiene, la referencia sin audio, varias cámaras sin herramienta para sincronizarlas, una descarga que falla siempre, algo que el ICM no sabe hacer). Lo que se puede resolver se resuelve en silencio: reintentar, crear la carpeta, leer el log, otro camino de la misma etapa.
- Lo que el pedido no dice se decide con la tabla de abajo, sin preguntar. Cada decisión por defecto y cada problema resuelto se anota, con su etapa, en `ejecucion.md` del estilo (`estilos/edicion/<slug>/` o `estilos/graficos/<slug>/`) o del video (`videos/<id>/`); no en el chat.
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
| qué estilo de edición | el que ya se hizo con esa referencia (un `estilos/edicion/*/estilo.md` cuyo `referencia` es `referencias/<id>`; el `<id>` sale como en A01 paso 1) y se salta el bloque A; si no hay, uno nuevo (bloque A). Si el pedido no trae referencia: el estilo de edición con la fecha más reciente en el campo `aprobado` de su `estilo.md` (un estilo sin esa fecha no está aprobado) |
| nombre del estilo de edición nuevo | `<marca> <canal de la referencia>` (slug: por ejemplo `servicios-digitales-pbt-alex-hormozi`) |
| qué estilo de gráficos | el de fecha más reciente en el campo `aprobado` entre los `estilos/graficos/*/estilo.md`. Si no hay ninguno aprobado: bloqueo; se le pide a Pablo la fuente del look (un enlace de Refero Styles, un video o una descripción) |
| dueño y marca | Pablo, Servicios Digitales PBT: `marcas/servicios-digitales-pbt/` |
| formato | `reel` |
| idioma del raw | español (`es`), salvo que el guion o los nombres del material digan otro |
| video principal | B01 paso 3 |
| qué parte se edita | B02 paso 4 (lo elige el agente; Pablo lo ve en la parada de B05) |

Lanzador opcional: `icm.ps1` abre Claude Code con DeepSeek (`claude-deep`) en esta carpeta, para quien quiera ejecutar el ICM con ese agente desde una consola. No es parte del ICM: un agente que ya está leyendo esto no lo usa ni lo necesita.

## ¿A qué vienes?

| Si vienes a... | Lee |
|---|---|
| editar un video, o crear o actualizar un estilo (lo normal: "inicia", "ejecuta", "edita", "haz un video") | "Rutas del agente editor", abajo |
| construir o cambiar el ICM mismo, solo si Pablo lo pide con esas palabras ("seguir construyendo el ICM", "como Director") | `_construccion/RELEVO.md` |
| programar un slice PBT-IA, solo si te pasaron el contrato | `_construccion/PROGRAMADOR.md` y el contrato `_construccion/slices/S-NNN.md` |

## Dónde está cada cosa

| Qué | Dónde |
|---|---|
| Contrato del proyecto (decisiones con ID) | `ACUERDOS.md` |
| Estado de la construcción del ICM (no se lee para editar un video) | `_construccion/ESTADO.md` |
| Etapas | `etapas/<ID>_<nombre>/CONTEXT.md` (bloques: A estilo de edición, M marca, G estilo de gráficos, U actualizar un estilo, B editar un video) |
| Estilos de edición (de un video de referencia) | `estilos/edicion/<slug>/` (`estilo.md`, `EDITING_STYLE.md`, `style-system.json`, `sonidos/`, `CAMBIOS.md`) |
| Estilos de gráficos (el look) | `estilos/graficos/<slug>/` (`estilo.md`, `DESIGN.md`, `kit/`, `ejemplos/`, `catalogo/`, `CAMBIOS.md`) |
| Marcas (colores, tipografías, logos de cada dueño) | `marcas/<dueño>/` |
| Análisis de cada video de referencia | `referencias/<id>/` |
| Videos editados | `videos/<id>/` |
| Qué gráfico necesita cada idea, y cuándo está bien hecho | `_sistema/graficos/DECIDIR.md`, `_sistema/graficos/REVISAR.md` |
| Motor de los gráficos (comandos y reglas) | `_sistema/hyperframes/CONTEXT.md` |
| Herramientas | `_sistema/herramientas/CONTEXT.md` |
| Perfiles de formato (reel, largo) | `_sistema/formatos/<formato>.md` |
| Fuentes del diseño del ICM | `_construccion/fuentes/` — solo las secciones que indica ESTADO.md |

## Rutas del agente editor

Una etapa que no aparece aquí no existe para el agente editor. Cada ruta se puede pedir sola: actualizar o crear un estilo no ejecuta ninguna etapa de edición de video.

| Si Pablo pide | Ir a |
|---|---|
| editar con una referencia y una carpeta de material (lo normal; modo de ejecución de arriba) | si ya hay estilo de edición con esa referencia, directo a "editar un video"; si no, primero "crear un estilo de edición" y después "editar un video", en el mismo pedido |
| cambiar, agregar o quitar algo de un estilo de gráficos (el look: colores, letras, formas, movimiento) | `etapas/U02_actualizar-graficos/CONTEXT.md`, y nada más |
| cambiar, agregar o quitar algo de un estilo de edición (cortes, ritmo, zoom, transiciones, sonidos) | `etapas/U01_actualizar-edicion/CONTEXT.md`, y nada más |
| crear un estilo de gráficos (desde un enlace de Refero Styles, un video o una descripción) | `etapas/G01_look/CONTEXT.md` y después `etapas/G02_kit-y-catalogo/CONTEXT.md` (parada de Pablo) |
| crear un estilo de edición (nombre + video de referencia) | `etapas/A01_ingesta-referencia/CONTEXT.md`; después, en orden: `etapas/A02_analisis-tecnico/CONTEXT.md`, `etapas/A03_transcripcion-referencia/CONTEXT.md`, `etapas/A04_visual/CONTEXT.md`, `etapas/A05_audio/CONTEXT.md`, `etapas/A06_narrativa/CONTEXT.md`, `etapas/A07_estilo/CONTEXT.md` (parada de Pablo), `etapas/A08_sistema-de-estilo/CONTEXT.md` |
| la marca de un dueño nuevo | `etapas/M01_marca/CONTEXT.md` (parada de Pablo) |
| seguir un estilo a medias | ver qué salidas ya existen en `referencias/<id>/`, `estilos/edicion/<slug>/` o `estilos/graficos/<slug>/` (cada CONTEXT.md dice las suyas) y seguir con la primera etapa sin salida |
| editar un video (estilo de edición + estilo de gráficos + formato + material) | `etapas/B01_ingesta-video/CONTEXT.md`; después `etapas/B02_transcripcion-raw/CONTEXT.md`, `etapas/B03_visual-raw/CONTEXT.md`, `etapas/B04_mapa-contenido/CONTEXT.md`, `etapas/B05_estructura/CONTEXT.md` (parada de Pablo), `etapas/B06_momentos-visuales/CONTEXT.md`, `etapas/B07_plan/CONTEXT.md`, `etapas/B08_corte/CONTEXT.md`, `etapas/B09_voz-y-mezcla/CONTEXT.md`, `etapas/B10_render/CONTEXT.md`, `etapas/B10b_graficos/CONTEXT.md` y `etapas/B11_revision/CONTEXT.md` (parada de Pablo), `etapas/B12_entrega/CONTEXT.md`. B13 (portada y textos de publicación) todavía no está documentada: si Pablo la pide, parar y avisar |
