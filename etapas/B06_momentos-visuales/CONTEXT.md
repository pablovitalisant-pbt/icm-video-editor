# B06_momentos-visuales — qué pasa en pantalla en cada momento y por qué

Un solo trabajo: con el script bloqueado y los tiempos reales del corte, decidir cada cambio visual del video y anclarlo a la palabra dicha (v2 §33-34, §39; A-023). Son dos decisiones distintas, cada una con su fuente:

- el montaje (encuadres, zoom, luz, paneles, efectos de sonido): lo manda el estilo de edición;
- qué gráfico necesita cada idea: se decide idea por idea con `_sistema/graficos/DECIDIR.md`. Aquí se decide QUÉ gráfico; se dibuja en B10b.

Sale `videos/<id>/visual-moments.json`.

## Entradas

- `videos/<id>/script-lock.json` y `SCRIPT_LOCK.md` (B05), `content-map.json` (B04), `video.md` (B03: dónde están los ojos, material de apoyo).
- `estilos/edicion/<edicion>/EDITING_STYLE.md`: §2 (ritmo y densidad), §3 (qué funciones llevan apoyo visual), §4, §8, §9 y §17 (cortes, transiciones, efectos, zoom).
- `_sistema/graficos/DECIDIR.md` (entero).
- `_sistema/hyperframes/iconos/CATALOGO.txt`: los pictogramas con que se dibuja cada cosa (`nombre | categorías | tags`, en inglés). Solo con Grep, por palabra; no se lee entero (1.512 líneas).
- Forma de `visual-moments.json`: la sección "armar_plan.py" de `_sistema/herramientas/CONTEXT.md` (solo esa sección) y, para la clave `grafico`, `_sistema/graficos/DECIDIR.md` §7. No hace falta leer el código de las herramientas para confirmar la forma: si algo está mal escrito, el paso 7 lo dice con el momento y la clave.
- NO cargar: el `visual-moments.json` de otro video (la forma está en las dos referencias de arriba; los gráficos de otro video no son modelo de nada), el estilo de gráficos (el look no cambia qué gráfico hace falta), `_sistema/remotion/COMPONENTES.md` (esos componentes ya no se usan en los videos).

## Proceso

1. Lista de cortes con el audio real: `_sistema\herramientas\.venv\Scripts\python.exe _sistema\herramientas\cortes.py "<raw>" videos\<id>\script-lock.json videos\<id>\transcripcion\raw-transcript.json videos\<id>\montaje\cortes.json`. Leer el resumen y los avisos; mirar `palabras` (texto y `montaje_inicio`) y los `segmentos` (cada `corte_antes` "pausa_interna" o "entre_tramos" es un salto de la persona que hay que cubrir).
2. Montaje, por cada fila del script: su función (la de B05) y lo que el estilo de edición hace con ella (encuadre, zoom, efecto). Cada cambio tiene un motivo; nada se agrega solo para mover la pantalla (v2 §33.4).
3. Gráficos, idea por idea, con el método de `_sistema/graficos/DECIDIR.md`: cuáles ideas llevan gráfico, la oración de cada idea, su contenido concreto, su forma, sus golpes y las tres pruebas. Revisar la lista completa del video con su §6 (variedad): si dos gráficos seguidos quedaron con la misma forma, o más de un tercio son `frase`, se replantean.
4. Escribir `visual-moments.json`:
   - arriba: `video`, `estilo` (el slug del estilo de edición), `formato`, `video_archivo` (`corte-voz.mp4`), `audio_archivo` (`mezcla.wav`), `adelanto`, `"solo_persona": true` (el render de `Montaje` sale sin gráficos; los pone B10b), `encuadre`, `zoom`, `luz`, `fundido`, `entrada_desenfoque`;
   - un momento por idea: `n`, `desde`, `hasta`, `funcion`, `texto_hablado`, `motivo`, `capas: []` (siempre vacío), `efectos` y, si la idea lleva gráfico, `grafico` (DECIDIR §7);
   - si el gráfico necesita espacio y la persona tiene que seguir a la vista: `"paneles": [{"capas": [], "persona_ojos_y": <altura de los ojos medida en B03, con el encuadre en 1,0 durante el panel>}]` en ese momento (la persona baja al empezar el momento y sube al terminar, con corte seco: el momento empieza en la palabra del primer golpe del gráfico y el gráfico no lleva `desde` ni `hasta` propios);
   - toda aparición anclada a una palabra (`{palabra, desde_s}`) y no a un segundo; los efectos de sonido, anclados a la misma palabra que el golpe que acompañan.
5. Reglas generales: cada salto de la persona (corte de pausa o entre tramos) cae en un cambio de encuadre (alternando, nunca dos seguidos en el mismo sentido) o bajo un gráfico de zona `pantalla` o un panel; densidad del formato (reel: un cambio cada 0,9-2,5 s, contando encuadres y golpes de gráficos; se cumple con cambios de encuadre, nunca haciendo entrar un gráfico antes de que se diga lo que muestra); como máximo un zoom de énfasis (con su fin) y una transición de luz; dos gráficos no se pisan en el tiempo; entre un gráfico y el siguiente quedan al menos 0,3 s.
6. La cara no se tapa nunca (Pablo, 2026-10-01): si el estilo no reencuadra a la persona (jump cut con escala 1) y así no queda lugar para los gráficos de zona `banda`, se la sube igual con el encuadre del perfil (escala 1,2 anclada abajo) y se anota en `ejecucion.md`. Dónde está la cara en cada gráfico lo mide B10b sobre el video ya renderizado, y B11 lo controla con números (`_sistema\herramientas\qa_cara.py`).
7. Revisar el plan de gráficos antes de seguir (sin render): `_sistema\herramientas\.venv\Scripts\python.exe _sistema\herramientas\armar_graficos.py --revisar videos\<id>\visual-moments.json videos\<id>\montaje\cortes.json estilos\edicion\<edicion>\style-system.json`. Imprime cada gráfico con sus golpes (segundo, palabra del ancla, texto, pictograma, qué aparece) y los problemas: un golpe sin `texto` o sin `pictograma`, un pictograma que no existe, un gráfico con pocos dibujos o con más golpes de los que entran en su zona, un texto que entra antes de que se diga, un primer golpe tarde, un último golpe a menos de 1,5 s del fin, una ventana propia en un gráfico con panel, gráficos que se pisan. Cada mensaje trae los segundos y qué hacer. Se corrige `visual-moments.json` y se repite hasta `OK`. Después, leer la tabla golpe por golpe: lo que aparece en cada uno, ¿ya se está diciendo en ese segundo? (también los dibujos sin texto: la herramienta solo puede controlar las palabras).

## Salidas

- `videos/<id>/montaje/cortes.json`, `videos/<id>/visual-moments.json`.
- Sigue B07 (plan y EDIT_PLAN).

## Revisión

Sin parada de Pablo (lo ve en el candidato de B11). Chequeo propio: `_sistema\herramientas\armar_graficos.py --revisar` dice `OK` (paso 7), cada `grafico` pasa las tres pruebas de `_sistema/graficos/DECIDIR.md` §5, y la lista del video cumple su §6.

## Medido

- 2026-10-01, `pbravo-cambio-paradigma-reel`: `cortes.json` de 59,91 s en 8 tramos → 15 segmentos (7 cortes entre tramos y 7 de pausa, 3,36 s de silencio quitado; piso −68,3 dB, umbral −58,3 dB), al instante; un aviso de corte en habla continua (tramo 3, "hasta hace muy poco"). `visual-moments.json`: 11 momentos, 13 cortes de encuadre (1,08 ↔ 1,25 anclado abajo, 1,0 en los paneles), un zoom de énfasis, una transición de luz, 14 efectos.
- 2026-10-01, prueba de punta a punta (auditoría): cortes.py da lo mismo que el piloto (59,91 s, 15 segmentos).
- 2026-10-03, `pbravo-cambio-paradigma-reel-2` (el piloto rehecho con el proceso nuevo, claude-deep solo): 11 momentos, 8 con gráfico, de 8 formas distintas (frase, definición, bifurcación, lista, comparación, negación, jerarquía, cta), cada uno con su contenido concreto (por ejemplo, para "dos alternativas": una ampolleta, un camino que se abre en dos, una persona con una pantalla de código y otra con un billete); 3 momentos sin gráfico, con su motivo. 16 cortes de encuadre. Para saber la forma de `visual-moments.json` el agente tuvo que leer el código de `_sistema\herramientas\armar_plan.py` tres veces: por eso la forma completa está ahora en `_sistema/herramientas/CONTEXT.md`.
- 2026-10-03, mismo video: no puso ningún panel y mandó a la franja libre gráficos de tres y cuatro dibujos (la bifurcación y la lista): salieron de unos 150 px, casi sin leerse. De ahí la regla de `_sistema/graficos/DECIDIR.md` §7: en una franja, uno o dos elementos; con tres o más, panel o pantalla.
- 2026-10-03, `pbravo-cambio-paradigma-reel-3` (tercera corrida, agente nuevo, claude-deep solo, de B06 a la parada de B11: 67 min y 311 turnos, sin ninguna pregunta): 9 gráficos de 8 formas (transformación, frase × 2, bifurcación, proceso, comparación, negación, jerarquía, cta); la regla de zonas la aplicó solo: tres con panel (bifurcación, proceso, jerarquía), dos de `pantalla` y cuatro de franja. Lo que falló y quedó corregido: a la forma documentada le faltaba la clave `estilo` (`_sistema\herramientas\armar_plan.py` falló una vez y el agente leyó el código); miró el `visual-moments.json` de otro video como modelo (ya no se nombra ninguno); y un momento con panel empezaba 1,6 s antes de su primer golpe: panel vacío sobre la persona (regla del primer golpe en `_sistema/graficos/DECIDIR.md` §7, controlada por `_sistema\herramientas\armar_graficos.py` desde S-054).
- 2026-10-03, `pbravo-cambio-paradigma-reel-4` (cuarta corrida, agente nuevo, con las correcciones de la tercera; de B06 a la parada de B11: 59,5 min y 291 turnos, sin preguntas): 12 momentos, 11 con gráfico, 11 formas distintas y distintas de las de la corrida anterior con el mismo script (frase, transformación, cosa-real, bifurcación, relación, proceso, proporción, negación, jerarquía, comparación, cta); primer golpe de cada gráfico a 0,02 s o menos del inicio; los tres con panel con la ventana del momento. `_sistema\herramientas\armar_plan.py` y `_sistema\herramientas\armar_graficos.py` a la primera. Sin el modelo de otro video, el agente leyó el código de `Montaje` para saber qué hace cada clave (encuadre, zoom, paneles): quedó escrito en `_sistema/herramientas/CONTEXT.md`, sección de `_sistema\herramientas\armar_plan.py`. Seis de los once gráficos tenían el último golpe a menos de 0,8 s del fin: regla del último golpe (DECIDIR §7, S-055).
