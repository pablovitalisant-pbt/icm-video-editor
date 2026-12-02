# B05_estructura — qué se dice, en qué orden: estructura, lectura en frío y script lock

Un solo trabajo: decidir con el material del raw qué frases van y en qué orden, para la función y el formato del video, y bloquearlo con Pablo (v2 §14 pasos 32-34, §37; A-015; C-9). Sale `videos/<id>/SCRIPT_LOCK.md` y `script-lock.json`. Después de esto el montaje no cambia el texto sin volver aquí.

## Entradas

- `videos/<id>/content-map.json` (B04) y `video.md`.
- `estilos/edicion/<edicion>/EDITING_STYLE.md` §2-§3 (ritmo y tratamiento por función) y el perfil del formato (duración recomendada).

## Proceso

1. Duración objetivo según el formato (perfil: en reel, 45-60 s para mejor alcance, 3 min como máximo) y lo que pida Pablo.
2. Estructura desde el material (A-015): qué funciones hay de verdad en el `content-map.json`, cuál sirve de gancho (la idea más fuerte o contraintuitiva que se entienda sin contexto; si no hay, decirlo), qué se cuenta, cómo cierra. No se copia el orden de la referencia ni se inventan frases (v2 paso 33: nada de voz sintética ni grabaciones nuevas salvo que Pablo lo autorice).
3. Selección: cada fila = una oración o un tramo continuo del raw, con sus tiempos de `content-map.json`. Se puede reordenar y saltear oraciones; partir una oración solo en una pausa o en el borde de una palabra. Estimar la duración con las pausas recortadas.
4. Armar dos opciones si hay una decisión real (largo, gancho): la recomendada y la alternativa, con lo que queda afuera y por qué.
5. Lectura en frío de la recomendada (v2 §37.1): se entiende sin contexto, referencias ambiguas, frases que dependen de algo que quedó afuera, números sin contexto o sin fuente (C-9: se marcan), frases largas, repeticiones, transiciones, función de cada línea, duración, CTA.
6. Escribir `videos/<id>/ESTRUCTURA.md` (opciones + lectura en frío + gráficos previstos) y parar con el mensaje de parada de CLAUDE.md (modo de ejecución de CLAUDE.md, A-020): en "Mirar", `ESTRUCTURA.md` y, si en este pedido se creó un estilo, lo que lo muestra (`estilos/edicion/<edicion>/EDITING_STYLE.md`, la tabla de la sección 20; `estilos/graficos/<graficos>/catalogo/hoja.jpg`): se muestra, no se pregunta por él (A-027); en "Decidí yo", lo que salió por defecto (tramo, video principal, formato, estilo creado en este pedido, a qué cliente se le entrega: `entrega_andres` de `video.md`, A-054) y, si `video.md` trae `pedido_cliente` (A-055), qué pidió el cliente y cómo lo respetan las opciones de estructura; si algo de lo pedido no se puede hacer con el material, se dice ahí y, si el estilo de edición lleva música (`audio.musica` de su `style-system.json`), la pista prevista (la de `musica:` en `video.md` o una de `sonidos/musica/pistas.json`) o que no hay ninguna y el video saldría sin música; y el b-roll (A-050): `b-roll: <broll_ia> IA, <método> (≈ <créditos> créditos de kie.ai, USD <× 0,005>, estimado: 55 por clip de texto a video; hasta 109 por clip de imagen a video, que son hasta 3 imágenes de 18 y el clip de 55) + <n o todos> propio` (con 0 IA: `b-roll: sin IA`); aprobar la estructura es el OK de ese gasto y de nada más; la pregunta, cuál opción.
7. Con la respuesta: `videos/<id>/SCRIPT_LOCK.md` (versión, fecha, quién aprobó, tabla de filas con función, texto, tiempos del raw, y lo que va sin voz, como un CTA visual) y `videos/<id>/script-lock.json` ({`version`, `aprobado`, `tramos` [{`n`, `funcion`, `desde`, `hasta`, `texto`, `pausa_final`?}], `sin_voz` [{`que`, `donde`}]}): el que lee `_sistema\herramientas\cortes.py` en B06. Si Pablo da una pista de música, su ruta se anota en `musica:` de `videos/<id>/video.md`.

### Sin voz (A-052)

Con `narracion: texto` el texto en pantalla es la narración y lo escribe el agente (con `EDITING_STYLE.md` §2, §3, §6 y §19, y el guion o el texto que traiga el material o el pedido, que mandan). Cambian los pasos 2, 3 y 7; la parada es la misma.

- Selección (pasos 2-3): bloques en orden. Cada bloque = un plano de `content-map.json` (clip, desde, hasta) + su función + sus golpes de texto: lo que aparece de una vez, en el orden en que aparece. Cada golpe se lee en `caracteres / 17` s (5/6 s como mínimo; o `formatos.<formato>.texto.cps_max` del estilo): los golpes de un bloque tienen que caber en su plano. El largo de los planos sigue el ritmo del estilo (§2). Ningún dato que no esté en el material, el guion o el pedido.
- Lectura en frío (paso 5): se lee solo el texto, en orden, como lo leería alguien que no oye nada.
- Antes de parar, se comprueba que todo cabe: se escribe el `script-lock.json` provisorio (forma de abajo) y se corre `_sistema\herramientas\.venv\Scripts\python.exe _sistema\herramientas\cortes_texto.py videos\<id>\script-lock.json videos\<id>\montaje\cortes-prueba.json` (con `--cps <cps_max>` si el estilo lo trae); si dice que un texto no cabe, se alarga el plano o se acorta el texto. `ESTRUCTURA.md` muestra cada bloque con su plano, sus golpes y cuánto dura; en "Decidí yo", la pista de música y desde qué segundo de la pista empieza (`musica_desde:` en `video.md`; por defecto donde la pista sube de energía, medido en su onda (una imagen de la onda con FFmpeg `showwavespic`), no al azar).
- Paso 7: `script-lock.json` = `{version, aprobado, narracion: "texto", formato, bloques: [{n, funcion, clip, desde, hasta, golpes: [{texto}]}]}`; `SCRIPT_LOCK.md` con la misma tabla. Lo lee `_sistema\herramientas\cortes_texto.py` en B06.

## Salidas

- `videos/<id>/ESTRUCTURA.md`, `SCRIPT_LOCK.md`, `script-lock.json`.
- Sigue B06 (momentos visuales).

## Revisión

Parada de Pablo: aprueba la estructura (o la cambia). Si en el montaje aparece un problema que obliga a cambiar el texto, se vuelve aquí y sale una versión nueva del script lock (v2 §37.2).

## Medido

- 2026-10-01, `pbravo-cambio-paradigma-reel`: 21 oraciones disponibles (94 s hablados) → opción 1 de 8 tramos (~60 s) abriendo con la idea más contraintuitiva ("la IA no elimina la necesidad de dirección, la cambia") y opción 2 de ~78 s en el orden de la grabación; el tramo no traía CTA hablado, se propuso uno solo visual. Pablo eligió la opción 1 con el CTA visual. El texto de cada tramo sale de `transcripcion/unidades-tramo.json`.
- 2026-10-01: Pablo tardó en contestar; mientras tanto se construyó y probó el resto del bloque B con la opción recomendada como provisoria (sin bloquearla). Funcionó: con la respuesta solo hubo que escribir el script lock.

