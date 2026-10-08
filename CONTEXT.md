# ICM Video Editor — a dónde ir

Entra un pedido de Pablo: una carpeta con el material grabado y, si quiere, un video de referencia. Sale `videos/<id>/final/FINAL.mp4` con su `REPORTE.md`; si el pedido era un estilo, sale el estilo en `estilos/`.

Las reglas que valen en todas las rutas están en `CLAUDE.md`. Este archivo solo dice a dónde ir.

## Inicio: si te piden iniciar, ejecutar o comenzar el ICM

Es para editar un video: la ruta "editar con una referencia y una carpeta de material" de "Rutas del agente editor", más abajo, ejecutada por ti. No es para informar el estado del proyecto ni para retomar un video anterior (eso se hace solo si Pablo nombra ese video).

- Si el pedido trae la carpeta del material: empieza por la primera etapa de la ruta, sin anunciarlo (única excepción: la pregunta por la música, más abajo).
- Si no la trae, un solo mensaje y nada más (sin opciones, sin resumen, sin leer más archivos):
  ```
  PARADA inicio: falta el material del video
  Pregunta: ¿en qué carpeta está el material (el video grabado y, si hay, el guion y el material de apoyo)? Si quieres el estilo de edición de otro video, dame también esa referencia (URL o archivo) y dime si ese video lleva música de fondo (sí o no).
  ```
- Si trae la carpeta y una referencia con la que todavía no hay estilo de edición, pero no dice si esa referencia lleva música: un solo mensaje y nada más (A-030):
  ```
  PARADA inicio: falta saber si la referencia lleva música
  Pregunta: ¿el video de referencia lleva música de fondo? (sí o no)
  ```
  La respuesta se guarda en A01 (`musica_declarada`) y la usa A05. Si ya hay estilo de edición con esa referencia, o el pedido no trae referencia, no se pregunta: lo dice el estilo.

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
| editar con una referencia y una carpeta de material (lo normal; modo de ejecución de `CLAUDE.md`) | si ya hay estilo de edición con esa referencia, directo a "editar un video"; si no, primero "crear un estilo de edición" y después "editar un video", en el mismo pedido |
| cambiar, agregar o quitar algo de un estilo de gráficos (el look: colores, letras, formas, movimiento) | `etapas/U02_actualizar-graficos/CONTEXT.md`, y nada más |
| cambiar, agregar o quitar algo de un estilo de edición (cortes, ritmo, zoom, transiciones, sonidos) | `etapas/U01_actualizar-edicion/CONTEXT.md`, y nada más |
| crear un estilo de gráficos (desde un enlace de Refero Styles, un video o una descripción) | `etapas/G01_look/CONTEXT.md` y después `etapas/G02_kit-y-catalogo/CONTEXT.md` (sin parada: A-027) |
| crear un estilo de edición (nombre + video de referencia) | `etapas/A01_ingesta-referencia/CONTEXT.md`; después, en orden: `etapas/A02_analisis-tecnico/CONTEXT.md`, `etapas/A03_transcripcion-referencia/CONTEXT.md`, `etapas/A04_visual/CONTEXT.md`, `etapas/A05_audio/CONTEXT.md`, `etapas/A06_narrativa/CONTEXT.md`, `etapas/A07_estilo/CONTEXT.md`, `etapas/A08_sistema-de-estilo/CONTEXT.md` (sin parada: A-027) |
| la marca de un dueño nuevo | `etapas/M01_marca/CONTEXT.md` (parada de Pablo) |
| seguir un estilo a medias | ver qué salidas ya existen en `referencias/<id>/`, `estilos/edicion/<slug>/` o `estilos/graficos/<slug>/` (cada CONTEXT.md dice las suyas) y seguir con la primera etapa sin salida |
| editar un video (estilo de edición + estilo de gráficos + formato + material) | `etapas/B01_ingesta-video/CONTEXT.md`; después `etapas/B02_transcripcion-raw/CONTEXT.md`, `etapas/B03_visual-raw/CONTEXT.md`, `etapas/B04_mapa-contenido/CONTEXT.md`, `etapas/B05_estructura/CONTEXT.md` (parada de Pablo), `etapas/B06_momentos-visuales/CONTEXT.md`, `etapas/B07_plan/CONTEXT.md`, `etapas/B08_corte/CONTEXT.md`, `etapas/B09_voz-y-mezcla/CONTEXT.md`, `etapas/B10_render/CONTEXT.md`, `etapas/B10b_graficos/CONTEXT.md`, `etapas/B10c_critica/CONTEXT.md` y `etapas/B11_revision/CONTEXT.md` (parada de Pablo), `etapas/B12_entrega/CONTEXT.md`. B13 (portada y textos de publicación) todavía no está documentada: si Pablo la pide, parar y avisar |
| seguir un video a medias (Pablo lo nombra) | `videos/<id>/ejecucion.md` (qué etapas se hicieron) y las salidas que ya existen en `videos/<id>/` (cada CONTEXT.md de la ruta "editar un video" dice las suyas): seguir con la primera etapa de esa ruta que no tiene sus salidas, y de ahí en orden. Si el video trae `limpieza.json`, fue limpiado después de entregarse: cómo se vuelve a tener su candidato está en `etapas/B14_limpieza/CONTEXT.md`, "Reabrir un video limpiado" |
| limpiar un video entregado, liberar su espacio (Pablo lo nombra, o dice todos los entregados) | `etapas/B14_limpieza/CONTEXT.md`, y nada más |
| construir, seguir construyendo, programar, arreglar o cambiar el ICM mismo | no es una ruta: el mensaje de "Si te piden construir o cambiar el ICM mismo", más arriba, y nada más |

## Dónde está cada cosa

| Qué | Dónde |
|---|---|
| Reglas que valen en todas las rutas (modo de ejecución, mensaje de parada, valores por defecto, cómo se corren los comandos) | `CLAUDE.md` |
| Decisiones con ID (se consulta por ID, no se lee entero) | `ACUERDOS.md` |
| Etapas | `etapas/<ID>_<nombre>/CONTEXT.md` (bloques: A estilo de edición, M marca, G estilo de gráficos, U actualizar un estilo, B editar un video) |
| Estilos de edición (de un video de referencia) | `estilos/edicion/<slug>/` (`estilo.md`, `EDITING_STYLE.md`, `style-system.json`, `CAMBIOS.md`) |
| Sonidos: efectos y música, los mismos para cualquier estilo | `sonidos/CONTEXT.md` (`sonidos/efectos/kit.json`, `sonidos/musica/pistas.json`) |
| Estilos de gráficos (el look) | `estilos/graficos/<slug>/` (`estilo.md`, `guia.md`, `referencia/`, `muestra/`, `CAMBIOS.md`) |
| Marcas (colores, tipografías, logos de cada dueño) | `marcas/<dueño>/` |
| Análisis de cada video de referencia | `referencias/<id>/` |
| Videos editados | `videos/<id>/` |
| Para qué está un gráfico, cómo se decide y se revisa el tratamiento gráfico y cómo se revisa el candidato antes de mostrarlo | `_sistema/graficos/FUNCIONES.md`, `_sistema/graficos/DIRIGIR.md`, `_sistema/graficos/CRITICA.md` |
| Motor de los gráficos (cómo se escribe el programa, resortes, comandos de render) | `_sistema/motor/CONTEXT.md` |
| Herramientas | `_sistema/herramientas/CONTEXT.md` |
| Perfiles de formato (reel, largo) | `_sistema/formatos/<formato>.md` |

## Qué no se abre

- De `videos/` y `referencias/`, solo las carpetas del pedido en curso, más el archivo de otro video o de otra referencia que una etapa nombre como modelo.
- `_sistema/herramientas/tests/`, `_sistema/remotion/tests/` y `_sistema/remotion/out/`: pruebas del código; ninguna etapa las usa.
