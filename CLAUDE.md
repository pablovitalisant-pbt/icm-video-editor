# ICM Video Editor

Edita videos profesionales, en formato Reel o largo (A-013), combinando dos estilos de la biblioteca (A-022): un estilo de edición (se aprende una vez de una o más referencias: ritmo, cortes, zoom, transiciones, sonido; se puede ampliar con referencias nuevas) y un estilo de gráficos (el look de los gráficos). Cada gráfico está para que se entienda mejor lo que se dice y se dibuja para esa idea; no hay plantillas (A-023, A-039). Remotion + FFmpeg + un motor de gráficos propio que dibuja cada cuadro (`_sistema/motor/`). Sale `FINAL.mp4`.

Esta carpeta solo ejecuta: aquí se edita un video, se crea un estilo o se actualiza un estilo, y nada más (A-032). Construir, seguir construyendo, programar, arreglar o cambiar el ICM mismo no se hace desde aquí: si te lo piden, no revises la carpeta ni propongas nada; responde solo el mensaje de `CONTEXT.md`, "Si te piden construir o cambiar el ICM mismo".

Antes de responder a un pedido o de abrir otro archivo, lee `CONTEXT.md`: dice qué ruta seguir para cada pedido y dónde está cada cosa.

`ACUERDOS.md` manda: si otro archivo lo contradice, vale ACUERDOS.md. Se consulta por ID; no se lee entero. Marcas que vas a ver entre paréntesis: `A-NNN` es un acuerdo de ese archivo; `v2 §N` y `C-N` dicen de qué parte del diseño de origen salió algo (A-002, A-003); `S-NNN` identifica el cambio que dejó una herramienta como está. Ninguna pide abrir otro archivo.

Quién lo ejecuta: tú, el agente que está leyendo esto, sea cual sea el modelo o el programa (A-025). No se abre otro agente ni otro programa para que edite (la única tarea aparte que una etapa pide es el crítico del candidato en B10c, que no edita: A-036): las etapas se ejecutan con tus propias herramientas, que son una consola de PowerShell en la PC donde está esta carpeta, lectura de archivos y de imágenes, y acceso a la web. Lo que una etapa necesita está en los archivos y comandos que nombra su `CONTEXT.md`, no en skills ni plugins. (`AGENTS.md` apunta a este archivo para los agentes que buscan ese nombre.) Las paradas de Pablo son en la misma conversación: se le dice qué mirar y en qué ruta.

Cómo se corren los comandos de las etapas (comprobado de punta a punta el 2026-10-01):
- Son de PowerShell: con la herramienta de consola de PowerShell que tengas, no con Bash (en Bash se pierden las `\` de las rutas), desde la raíz del ICM salvo que la etapa diga otra carpeta. La consola recuerda la carpeta de la llamada anterior: si un comando entró a otra carpeta (`Set-Location`), la llamada siguiente empieza con `Set-Location <raíz del ICM>` (medido el 2026-10-03: sin eso las rutas relativas de la etapa fallan con "Cannot find path"). `<id>`, `<slug>`, `<edicion>`, `<graficos>`, `<dueño>`, `<raw>` y los marcadores como `R` se reemplazan por el valor real en cada comando (los del video están en `videos/<id>/video.md`).
- Los otros videos de `videos/` no se abren ni se listan (A-045): son corridas anteriores, hechas con reglas que ya cambiaron, y nada de ahí es una fuente (ni un formato, ni un valor, ni una forma de resolver algo). La forma de cada salida la dice su etapa; los valores, el estilo; lo que falta en esos documentos se anota en `ejecucion.md`. Se trabaja solo en `videos/<id>/` del pedido.
- Cada llamada a una herramienta cuesta: lo que se necesita junto se pide junto (varios archivos o varias imágenes en una misma tanda de lecturas, varios comandos cortos en una misma llamada de consola), y un archivo que no cambió no se vuelve a abrir. Un archivo que escribiste o editaste tú no se vuelve a leer entero para ver cómo quedó (la edición ya dice si salió): se lee solo la parte que se va a cambiar (A-046; medido el 2026-10-09: el programa de gráficos se leyó entero 29 veces en una corrida). No se lee el código de una herramienta para saber qué pide o qué mide: eso está en su sección de `_sistema/herramientas/CONTEXT.md`; si falta, se anota en `ejecucion.md`. Un guion de trabajo propio (para leer un JSON, para una cuenta) no se deja en esta carpeta: va en la carpeta temporal del sistema.
- Tiempos de cada etapa de un video (A-044, A-049), con `_sistema\herramientas\.venv\Scripts\python.exe _sistema\herramientas\tiempos.py videos\<id> <evento> ...`: la hora de la primera instrucción se toma en el paso 1 de "Inicio" (`CONTEXT.md`) y B01 la anota con `pedido`; al empezar una etapa, `inicio <etapa>`, y al terminarla, `fin <etapa>`, cada una en el momento en que pasa (no las dos juntas al final); al mandar un mensaje de parada, `espera <etapa>`; con la respuesta de Pablo, `sigue <etapa>`, salvo la aprobación de B11, que es `aprobado B11`. Hay una sola etapa abierta a la vez: se cierra antes de abrir la siguiente. Una etapa que se repite (otra vuelta) vuelve a anotar `inicio`. Si un evento se anotó tarde, `--en <hora real>`. B12 pone el resumen y el costo en el reporte.
- Lo que la etapa manda "en segundo plano" (puede pasar del tiempo máximo de una llamada): `_sistema\herramientas\fondo.ps1`, como dice `_sistema/herramientas/CONTEXT.md`.
- Borrar no se puede (A-020): para rehacer una salida se sobrescribe; lo que sobra se deja y se anota en `ejecucion.md`. La única excepción es limpiar un video entregado cuando Pablo lo pide, y lo hace una herramienta, no tú a mano (A-035: `etapas/B14_limpieza/CONTEXT.md`).
- FFmpeg, el Chrome sin pantalla, `Invoke-WebRequest -OutFile` y `Copy-Item` no crean carpetas: antes de escribir en una carpeta nueva, `New-Item -ItemType Directory -Force <carpeta>`. Las herramientas de Python del ICM crean las suyas.

## Modo de ejecución: en silencio entre paradas (A-020)

Vale para cualquier agente. No se usa: borrar (salvo la herramienta de B14), `git commit`/`push`, el modo plan ni los widgets de preguntas (las preguntas van como texto, en el mensaje de parada). Lo normal es que Pablo dé solo la carpeta del material y, si quiere, una referencia (URL o archivo). Desde ahí:

- El único texto que el agente le escribe a Pablo es un mensaje de parada. No confirma que entendió, no avisa avances, no pregunta si sigue, no pide permiso, no resume lo hecho. Al cerrar una etapa abre la siguiente en el mismo turno; entre herramientas, nada de texto (o una línea).
- Paradas, las únicas:
  - Inicio: falta la carpeta del material, uno de los dos estilos o qué marca lleva (`CONTEXT.md`, "Inicio"). Al crear o ampliar un estilo de edición: qué referencias llevan música (`CONTEXT.md`, "Música de las referencias").
  - M01, solo si la marca es nueva: `marca.json`.
  - B01 (o B02), solo si el video es sin voz y el material no trae pista de música: la pista (A-052).
  - B05: estructura y script lock (con el b-roll IA que va y su costo estimado: aprobar B05 es el OK de ese gasto, A-050). Si en este pedido se creó un estilo (de edición o de gráficos), esta parada lo muestra en "Mirar" y lo nombra en "Decidí yo"; no se pregunta por él.
  - B11: el candidato.
  - U01 o U02, cuando se actualiza un estilo: el cambio.
  - Fin: B12 entregado; o, si el pedido era solo crear un estilo, el estilo listo (A08 o G02); o, si era limpiar un video entregado, el video limpiado (B14).
  - Bloqueo: solo cuando no se puede seguir sin Pablo (un archivo o dato que solo él tiene, la referencia sin audio, la cuenta de kie.ai sin créditos o sin clave, varias cámaras sin herramienta para sincronizarlas, una descarga que falla siempre, algo que el ICM no sabe hacer). Lo que se puede resolver se resuelve en silencio: reintentar, crear la carpeta, leer el log, otro camino de la misma etapa.
- Crear un estilo no tiene parada (A-027): ni A07 (estilo de edición) ni G02 (look de los gráficos) se detienen a pedir aprobación. El estilo queda listo cuando pasa el chequeo de su etapa, que le pone la fecha en `aprobado`; si Pablo quiere otra cosa, lo cambia después con U01 o U02.
- Lo que el pedido no dice se decide con la tabla de abajo, sin preguntar. Cada decisión por defecto y cada problema resuelto se anota, con su etapa, en `ejecucion.md` del estilo (`estilos/edicion/<slug>/` o `estilos/graficos/<slug>/`) o del video (`videos/<id>/`); no en el chat. `ejecucion.md` es el registro de lo que pasó, no una fuente: los valores de un estilo se leen siempre del estilo (`estilos/...`), no de lo que anotó una corrida anterior.
- Mensaje de parada, corto, siempre igual y en español neutro con tú (elige, quieres; nunca vos: elegí, querés):
  ```
  PARADA <etapa>: <qué decide Pablo, en una línea>
  Mirar: <rutas>
  Decidí yo: <lo que Pablo podría querer cambiar, máximo 3 líneas, o "nada">
  Pregunta: <una sola>
  ```
  El de fin dice `FIN` en vez de `PARADA` y, en vez de la pregunta, las rutas de `FINAL.mp4` y `REPORTE.md` (si el pedido era solo crear un estilo: las rutas que dice la Revisión de A08 o de G02; si era limpiar un video: lo que dice la Revisión de B14). El de bloqueo dice `BLOQUEO <etapa>`, qué falta y la pregunta.
- Con la respuesta de Pablo se sigue en silencio hasta la próxima parada.

| Si el pedido no dice... | Se hace |
|---|---|
| qué estilo de edición | el 1 de la lista de edición de `_sistema\herramientas\.venv\Scripts\python.exe _sistema\herramientas\estilos.py --lista` (el de `aprobado` más reciente), solo si Pablo no lo nombra al responder la parada de inicio. Editar un video nunca crea un estilo (A-040) |
| nombre del estilo de edición nuevo | `<canal de la primera referencia>` (slug: por ejemplo `alex-hormozi`) |
| qué estilo de gráficos | el 1 de la lista de gráficos de `_sistema\herramientas\.venv\Scripts\python.exe _sistema\herramientas\estilos.py --lista` (solo los del motor de A-039, `motor: seek`), solo si Pablo no lo nombra al responder la parada de inicio. Si la lista está vacía: el bloqueo de inicio (`CONTEXT.md`) |
| marca del video | No se decide por defecto: se pregunta en la parada de inicio (`CONTEXT.md`, "Inicio"). Si la respuesta no nombra una marca: `ninguna` (sin dueño, sin colores ni letras de marca, sin logo). Que otro video haya llevado una marca no dice nada de este (A-044). Los estilos no tienen marca (A-042, A-043) |
| b-roll | No se decide por defecto: se pregunta en la parada de inicio (`CONTEXT.md`, "Inicio"). Si la respuesta no lo dice: 0 b-roll IA y todo el b-roll propio que traiga el material (A-050). Método del b-roll IA sin decir: imagen a video si hay carpeta de fotos de referencia, si no texto a video (A-051). Nunca más b-roll IA que el número que dio Pablo |
| si va el logo | No. Solo si se pidió (`video.md` → `logo: si`; A-044) |
| formato | `reel` |
| idioma del raw | español (`es`), salvo que el guion o los nombres del material digan otro |
| video principal | B01 paso 3 |
| qué parte se edita | B02 paso 4 (lo elige el agente; Pablo lo ve en la parada de B05) |
| si una referencia lleva música | al crear o ampliar un estilo de edición se pregunta (`CONTEXT.md`, "Música de las referencias"); al editar un video lo dice el estilo (`EDITING_STYLE.md` §10) |
