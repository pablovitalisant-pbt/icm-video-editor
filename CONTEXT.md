# ICM Video Editor — a dónde ir

Entra un pedido de Pablo: una carpeta con el material grabado y los dos estilos con que se edita (uno de edición y uno de gráficos), o el pedido de crear o ampliar un estilo. Sale `videos/<id>/final/FINAL.mp4` con su `REPORTE.md`; si el pedido era un estilo, sale el estilo en `estilos/`.

Las reglas que valen en todas las rutas están en `CLAUDE.md`. Este archivo solo dice a dónde ir.

## Inicio: si te piden iniciar, ejecutar o comenzar el ICM

Es para editar un video: la ruta "editar un video" de "Rutas del agente editor", más abajo, ejecutada por ti. No es para informar el estado del proyecto ni para retomar un video anterior (eso se hace solo si Pablo nombra ese video). Editar un video no crea estilos (A-040): los estilos se crean y se amplían con sus propias rutas, antes y aparte.

1. La lista de estilos listos: `_sistema\herramientas\.venv\Scripts\python.exe _sistema\herramientas\estilos.py --lista`. Las marcas que hay: `Get-ChildItem marcas -Directory -Name`. En la misma llamada, la hora de la primera instrucción: `Get-Date -Format s` (A-049); se guarda tal cual para B01, aunque después haya parada de inicio. Si el pedido dice el % semanal del límite del plan ("semanal 12%"), también se guarda para B01; no se pregunta si no viene.
2. Si el pedido es un pedido del agente de ventas ("edita el pedido de <negocio>" o "corrige el pedido de <negocio>", A-055): la ruta de ese nombre en "Rutas del agente editor"; la carpeta del material, la marca y el b-roll no se preguntan, y en la parada del paso 3 solo faltan los estilos. Si no, y el pedido trae la carpeta del material, nombra los dos estilos (por nombre, slug o número de la lista), dice qué marca lleva el video (una de `marcas/`, una nueva, o sin marca; y si va el logo) y dice el b-roll (cuántos b-roll IA, de 0 en adelante, y con qué método: de texto a video, de imagen a video desde fotos reales de referencia (en qué carpeta), o los dos; y si hay b-roll propio: cuántos o todos, y en qué carpeta si no viene en la del material), empieza por la primera etapa de la ruta, sin anunciarlo. La marca y el b-roll nunca se suponen (A-044, A-050): ni por la carpeta, ni por un video anterior, ni por el estilo. Si el pedido dice que el video va sin voz, con la narración en texto en pantalla, se guarda para B01 (`narracion: texto`, A-052); no se pregunta si no viene.
3. Si falta la carpeta, algún estilo, la marca o el b-roll, un solo mensaje y nada más (sin opciones aparte, sin resumen, sin leer más archivos), con las dos listas tal como las da la herramienta (solo las secciones de edición y de gráficos):
   ```
   PARADA inicio: falta <la carpeta del material | el estilo de edición | el estilo de gráficos | la marca | el b-roll>
   Estilos de edición:
   <lista>
   Estilos de gráficos:
   <lista>
   Marcas:
   <lista, o (ninguna)>
   Pregunta: ¿<en qué carpeta está el material (el video grabado y, si hay, el guion y el material de apoyo),> <qué estilo de edición y qué estilo de gráficos uso (número o nombre; si no dices, el 1 de cada lista)> <el video lleva marca (cuál, y si va el logo) o va sin marca> <y cuántos b-roll IA lleva (0 si ninguno; cada uno cuesta créditos de kie.ai), si van de texto a video o de imagen a video desde fotos reales tuyas (en qué carpeta están las fotos), y si lleva b-roll propio (cuántos o todos, y la carpeta si no está con el material)>?
   ```
   Lo que el pedido ya trae no se vuelve a preguntar (se saca de la línea 1 y de la pregunta). Si Pablo responde sin nombrar un estilo, se usa el 1 de esa lista y se anota en el "Decidí yo" de B05. Si responde sin nombrar una marca, el video va sin marca (`ninguna`) y sin logo. Si dice b-roll IA sin el método: de imagen a video si dio una carpeta de fotos de referencia, y si no, de texto a video. Si responde sin decir el b-roll: 0 b-roll IA y, de propio, todos los clips de b-roll que traiga el material (0 si no trae). Una marca nueva (que no está en `marcas/`) pasa por M01.
4. Si un grupo dice `(ninguno)`, o el pedido nombra un estilo que no está en la lista, o trae una referencia (un video o un enlace) en vez de un estilo: un solo mensaje y nada más:
   ```
   BLOQUEO inicio: <el estilo X no existe | no hay estilos de edición | no hay estilos de gráficos | una referencia no es un estilo>
   Pregunta: ¿creo primero el estilo con esas referencias (dime el nombre y las referencias) y después edito el video?
   ```
   Con su sí, se hace la ruta de crear el estilo y, cuando termina, la de editar el video, en el mismo pedido.
## Si te piden construir o cambiar el ICM mismo

Vale para cualquier pedido de construir, seguir construyendo, terminar, programar, arreglar, mejorar o cambiar el ICM: sus etapas, sus herramientas, sus reglas o estos archivos de entrada. Ese trabajo no se hace desde esta carpeta (A-032): aquí solo se editan videos y se crean o actualizan estilos. Un solo mensaje y nada más (sin leer más archivos, sin correr comandos, sin informar el estado de la carpeta, sin proponer pendientes):
```
BLOQUEO inicio: cambiar el ICM mismo no es un trabajo de este workspace; aquí solo se editan videos y se crean o actualizan estilos
Pregunta: ¿quieres editar un video o trabajar un estilo?
```
Cambiar un estilo (su look, sus cortes, sus sonidos) sí es de aquí: U01 o U02, en la tabla de abajo.

## Rutas del agente editor

Una etapa que no aparece aquí no existe para el agente editor. Cada ruta se puede pedir sola: actualizar o crear un estilo no ejecuta ninguna etapa de edición de video.

| Si Pablo pide | Ir a |
|---|---|
| cambiar, agregar o quitar algo de un estilo de gráficos (el look: colores, letras, formas, movimiento) | `etapas/U02_actualizar-graficos/CONTEXT.md`, y nada más |
| cambiar, agregar o quitar algo de un estilo de edición (cortes, ritmo, zoom, transiciones, sonidos) | `etapas/U01_actualizar-edicion/CONTEXT.md`, y nada más |
| crear un estilo de gráficos (nombre + una o más fuentes: imágenes, videos, enlaces de Refero Styles o una descripción) | `etapas/G01_look/CONTEXT.md` y después `etapas/G02_kit-y-catalogo/CONTEXT.md` (sin parada: A-027) |
| agregar fuentes a un estilo de gráficos que ya existe | `etapas/G01_look/CONTEXT.md` ("Agregar fuentes") y después `etapas/G02_kit-y-catalogo/CONTEXT.md` |
| crear un estilo de edición (nombre + una o más referencias: videos o enlaces) | si Pablo no dijo qué referencias llevan música de fondo, primero la parada de abajo ("Música de las referencias"); después, por cada referencia, en orden: `etapas/A01_ingesta-referencia/CONTEXT.md`, `etapas/A02_analisis-tecnico/CONTEXT.md`, `etapas/A03_transcripcion-referencia/CONTEXT.md`, `etapas/A04_visual/CONTEXT.md`, `etapas/A05_audio/CONTEXT.md` y `etapas/A06_narrativa/CONTEXT.md`; con todas analizadas, `etapas/A07_estilo/CONTEXT.md` y `etapas/A08_sistema-de-estilo/CONTEXT.md` (sin parada: A-027) |
| agregar referencias a un estilo de edición que ya existe | lo mismo que crear, solo con las referencias nuevas: A01 ("Agregar a un estilo") a A06 para cada una, y después A07 y A08 de nuevo con todas. Lo que Pablo cambió a mano (`ajustes.md`) se conserva |
| la marca de un dueño nuevo | `etapas/M01_marca/CONTEXT.md` (parada de Pablo) |
| seguir un estilo a medias | `_sistema\herramientas\.venv\Scripts\python.exe _sistema\herramientas\estilos.py --estado <slug>`: su línea `SIGUIENTE` dice la etapa (y la referencia) con que se sigue |
| editar un video (estilo de edición + estilo de gráficos + formato + material) | `etapas/B01_ingesta-video/CONTEXT.md`; después `etapas/B02_transcripcion-raw/CONTEXT.md`, `etapas/B03_visual-raw/CONTEXT.md`, `etapas/B04_mapa-contenido/CONTEXT.md`, `etapas/B05_estructura/CONTEXT.md` (parada de Pablo), `etapas/B06_momentos-visuales/CONTEXT.md`, `etapas/B06b_broll/CONTEXT.md` (en segundo plano, mientras siguen B07 a B09), `etapas/B07_plan/CONTEXT.md`, `etapas/B08_corte/CONTEXT.md`, `etapas/B09_voz-y-mezcla/CONTEXT.md`, `etapas/B10_render/CONTEXT.md`, `etapas/B10b_graficos/CONTEXT.md`, `etapas/B10c_critica/CONTEXT.md` y `etapas/B11_revision/CONTEXT.md` (parada de Pablo), `etapas/B12_entrega/CONTEXT.md`. B13 (portada y textos de publicación) todavía no está documentada: si Pablo la pide, parar y avisar |
| seguir un video a medias (Pablo lo nombra) | `videos/<id>/ejecucion.md` (qué etapas se hicieron) y las salidas que ya existen en `videos/<id>/` (cada CONTEXT.md de la ruta "editar un video" dice las suyas): seguir con la primera etapa de esa ruta que no tiene sus salidas, y de ahí en orden. Si el video trae `limpieza.json`, fue limpiado después de entregarse: cómo se vuelve a tener su candidato está en `etapas/B14_limpieza/CONTEXT.md`, "Reabrir un video limpiado" |
| ver qué pedidos del agente de ventas esperan edición o corrección ("qué pedidos hay") | `etapas/B01_ingesta-video/CONTEXT.md`, "Pedido del agente de ventas (A-055)", paso 1, y nada más |
| editar un pedido del agente de ventas ("edita el pedido de <negocio>") | `etapas/B01_ingesta-video/CONTEXT.md`, "Pedido del agente de ventas (A-055)", y de ahí la ruta "editar un video": el material, la marca y el b-roll salen del pedido; solo los dos estilos los dice Pablo |
| corregir un pedido del agente de ventas ("corrige el pedido de <negocio>") | `etapas/B01_ingesta-video/CONTEXT.md`, "Pedido del agente de ventas (A-055)", paso 6, y de ahí `etapas/B11_revision/CONTEXT.md` y `etapas/B12_entrega/CONTEXT.md` |
| corregir un video ya entregado con lo que pidió el cliente (Pablo lo nombra y trae las correcciones) | `etapas/B11_revision/CONTEXT.md`, "Correcciones del cliente (A-053)", y de ahí `etapas/B12_entrega/CONTEXT.md` |
| limpiar un video entregado, liberar su espacio (Pablo lo nombra, o dice todos los entregados) | `etapas/B14_limpieza/CONTEXT.md`, y nada más |
| construir, seguir construyendo, programar, arreglar o cambiar el ICM mismo | no es una ruta: el mensaje de "Si te piden construir o cambiar el ICM mismo", más arriba, y nada más |

### Música de las referencias (crear o ampliar un estilo de edición)

Si el pedido no dice qué referencias llevan música de fondo, un solo mensaje y nada más (A-030):
```
PARADA crear-estilo: falta saber qué referencias llevan música
Pregunta: ¿cuáles de estas referencias llevan música de fondo? <lista numerada de las referencias> (números, "todas" o "ninguna")
```
La respuesta se guarda en A01 (`musica_declarada` de cada referencia) y la usa A05. Una referencia ya analizada no se pregunta.

## Dónde está cada cosa

| Qué | Dónde |
|---|---|
| Reglas que valen en todas las rutas (modo de ejecución, mensaje de parada, valores por defecto, cómo se corren los comandos) | `CLAUDE.md` |
| Decisiones con ID (se consulta por ID, no se lee entero) | `ACUERDOS.md` |
| Etapas | `etapas/<ID>_<nombre>/CONTEXT.md` (bloques: A estilo de edición, M marca, G estilo de gráficos, U actualizar un estilo, B editar un video) |
| Estilos de edición (de un video de referencia) | `estilos/edicion/<slug>/` (`estilo.md`, `EDITING_STYLE.md`, `style-system.json`, `CAMBIOS.md`) |
| Imágenes en Google Flow (herramienta propia, sesión de la cuenta de Pablo) | `_sistema/flow/CONTEXT.md` |
| B-roll de un video (clips preparados, gasto de kie.ai) | `videos/<id>/broll/` (`broll.json`); cómo se genera, `etapas/B06b_broll/CONTEXT.md` |
| Sonidos: efectos y música, los mismos para cualquier estilo | `sonidos/CONTEXT.md` (`sonidos/efectos/kit.json`, `sonidos/musica/pistas.json`) |
| Estilos de gráficos (el look) | `estilos/graficos/<slug>/` (`estilo.md`, `guia.md`, `referencia/`, `muestra/`, `CAMBIOS.md`) |
| Marcas (colores, tipografías, logos de cada dueño; la elige cada video, A-043) | `marcas/<dueño>/` |
| Letras de los estilos | `_sistema/fuentes/CONTEXT.md` |
| Análisis de cada video de referencia | `referencias/<id>/` |
| Videos editados | `videos/<id>/` |
| Para qué está un gráfico y cómo se revisa el candidato antes de mostrarlo | `_sistema/graficos/FUNCIONES.md`, `_sistema/graficos/CRITICA.md` |
| Los gráficos: cutaways de motion-broll del kit de motion graphics, que vive fuera del ICM en una versión fija (A-056) | `etapas/B10b_graficos/CONTEXT.md`; la versión, `_sistema/kit/kit.json`; si está bien instalado, `_sistema\herramientas\.venv\Scripts\python.exe _sistema\herramientas\kit.py --verificar` |
| Instalar el ICM (y el kit) en este PC o en otro | `INSTALAR.cmd` (doble clic); revisar sin instalar: `pwsh -NoProfile -ExecutionPolicy Bypass -File _sistema\instalar\instalar.ps1 -Verificar` |
| Motor de los gráficos (cómo se escribe el programa, resortes, comandos de render) | `_sistema/motor/CONTEXT.md` |
| Herramientas | `_sistema/herramientas/CONTEXT.md` |
| Perfiles de formato (reel, largo) | `_sistema/formatos/<formato>.md` |

## Qué no se abre

- De `videos/` y `referencias/`, solo las carpetas del pedido en curso, más el archivo de otro video o de otra referencia que una etapa nombre como modelo.
- `_sistema/herramientas/tests/`, `_sistema/remotion/tests/` y `_sistema/remotion/out/`: pruebas del código; ninguna etapa las usa.
