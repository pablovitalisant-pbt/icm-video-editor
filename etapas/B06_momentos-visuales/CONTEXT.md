# B06_momentos-visuales — qué pasa en pantalla en cada momento y por qué

Un solo trabajo: con el script bloqueado y los tiempos reales del corte, decidir cada cambio visual del video y anclarlo a la palabra dicha (v2 §33-34, §39; A-023). Son dos decisiones distintas, cada una con su fuente:

- el montaje (encuadres, zoom, luz, efectos de sonido): lo manda el estilo de edición;
- qué ideas llevan gráfico, para qué y en qué palabras pasa algo: se decide idea por idea con `_sistema/graficos/FUNCIONES.md`. Aquí se decide QUÉ idea y PARA QUÉ; cómo se ve (qué se escribe, qué se dibuja, dónde está la persona) lo decide B10b (A-039).

Sale `videos/<id>/visual-moments.json`.

## Entradas

- `videos/<id>/script-lock.json` y `SCRIPT_LOCK.md` (B05), `content-map.json` (B04), `video.md` (B03: dónde están los ojos, material de apoyo).
- `estilos/edicion/<edicion>/EDITING_STYLE.md`: §2 (ritmo y densidad), §3 (qué funciones llevan apoyo visual), §4, §8, §9 y §17 (cortes, transiciones, efectos, zoom).
- `_sistema/graficos/FUNCIONES.md` (entero).
- `_sistema/hyperframes/iconos/CATALOGO.txt`: los pictogramas con que se dibuja cada cosa (`nombre | categorías | tags`, en inglés). Solo con Grep, por palabra; no se lee entero (1.512 líneas).
- Forma de `visual-moments.json`: la sección "armar_plan.py" de `_sistema/herramientas/CONTEXT.md` (solo esa sección) y, para la clave `grafico`, el paso 4 de este archivo. No hace falta leer el código de las herramientas para confirmar la forma: si algo está mal escrito, el paso 7 lo dice con el momento y la clave.
- NO cargar: el `visual-moments.json` de otro video (la forma está en las dos referencias de arriba; los gráficos de otro video no son modelo de nada), el estilo de gráficos (el look no cambia qué gráfico hace falta), `_sistema/remotion/COMPONENTES.md` (esos componentes ya no se usan en los videos).

## Proceso

1. Lista de cortes con el audio real: `_sistema\herramientas\.venv\Scripts\python.exe _sistema\herramientas\cortes.py "<raw>" videos\<id>\script-lock.json videos\<id>\transcripcion\raw-transcript.json videos\<id>\montaje\cortes.json`. Leer el resumen y los avisos; mirar `palabras` (texto y `montaje_inicio`) y los `segmentos` (cada `corte_antes` "pausa_interna" o "entre_tramos" es un salto de la persona que hay que cubrir).
2. Montaje, por cada fila del script: su función (la de B05) y lo que el estilo de edición hace con ella (encuadre, zoom, efecto). Cada cambio tiene un motivo; nada se agrega solo para mover la pantalla (v2 §33.4).
3. Gráficos, idea por idea, con `_sistema/graficos/FUNCIONES.md`: cuáles ideas llevan gráfico (solo las que, con un gráfico, se entienden mejor: un dato, algo que no se ve, una palabra clave, quién habla, un cambio de bloque, la marca al cerrar), la función que cumple cada uno y los golpes (las palabras en que pasa algo). Las ideas que el estilo de edición marca con apoyo visual (§3) se miran primero. No se decide el texto en pantalla ni la forma.
4. Escribir `visual-moments.json`:
   - arriba: `video`, `estilo` (el slug del estilo de edición), `formato`, `video_archivo` (`corte-voz.mp4`), `audio_archivo` (`mezcla.wav`), `adelanto`, `"solo_persona": true` (el render de `Montaje` sale sin gráficos; los pone B10b), `encuadre`, `zoom`, `luz`, `fundido`, `entrada_desenfoque`;
   - un momento por idea: `n`, `desde`, `hasta`, `funcion`, `texto_hablado`, `motivo`, `capas: []` (siempre vacío), `efectos` y, si la idea lleva gráfico, `grafico`: `{"idea": <la idea en una oración>, "funcion_grafico": <una de las funciones de FUNCIONES.md>, "golpes": [{"en": {"palabra", "desde_s"}, "que": <qué se entiende en ese momento, sin decir cómo se ve>}]}`;
   - sin `paneles`: dónde va la persona mientras hay un gráfico (achicada, corrida, dividida) lo decide B10b, que dibuja el cuadro entero;
   - toda aparición anclada a una palabra (`{palabra, desde_s}`) y no a un segundo; los efectos de sonido, anclados a la misma palabra que el golpe que acompañan.
5. Reglas generales: cada salto de la persona (corte de pausa o entre tramos) cae en un cambio de encuadre (alternando, nunca dos seguidos en el mismo sentido) o bajo un gráfico; densidad del formato (reel: un cambio cada 0,9-2,5 s, contando encuadres y golpes de gráficos; se cumple con cambios de encuadre, nunca haciendo entrar un gráfico antes de que se diga lo que muestra); como máximo un zoom de énfasis (con su fin) y una transición de luz; dos gráficos no se pisan en el tiempo; entre un gráfico y el siguiente quedan al menos 0,3 s.
6. La cara no se tapa nunca (Pablo, 2026-10-01): lo cumple B10b y lo controla la autoevaluación de B10c.
7. Revisar el plan de gráficos antes de seguir (sin render): `_sistema\herramientas\.venv\Scripts\python.exe _sistema\herramientas\momentos_graficos.py --revisar videos\<id>\visual-moments.json videos\<id>\montaje\cortes.json`. Imprime cada gráfico con su ventana, su función y sus golpes, y los errores (un ancla que no se encuentra, un golpe fuera de su momento, dos gráficos que se pisan o a menos de 0,3 s, un gráfico sin idea, función o golpes): se corrigen y se repite hasta `OK`.

## Salidas

- `videos/<id>/montaje/cortes.json`, `videos/<id>/visual-moments.json`.
- Sigue B07 (plan y EDIT_PLAN).

## Revisión

Sin parada de Pablo (lo ve en el candidato de B11). Chequeo propio: `_sistema\herramientas\momentos_graficos.py --revisar` dice `OK` (paso 7) y cada `grafico` dice qué se entiende mejor gracias a él (`FUNCIONES.md`).

## Medido

- 2026-10-01, `pbravo-cambio-paradigma-reel`: `cortes.json` de 59,91 s en 8 tramos → 15 segmentos (7 cortes entre tramos y 7 de pausa, 3,36 s de silencio quitado; piso −68,3 dB, umbral −58,3 dB), al instante; un aviso de corte en habla continua (tramo 3, "hasta hace muy poco"). `visual-moments.json`: 11 momentos, 13 cortes de encuadre (1,08 ↔ 1,25 anclado abajo, 1,0 en los paneles), un zoom de énfasis, una transición de luz, 14 efectos.
- 2026-10-01, prueba de punta a punta (auditoría): cortes.py da lo mismo que el piloto (59,91 s, 15 segmentos).
- 2026-10-03, `pbravo-cambio-paradigma-reel-2` (el piloto rehecho con el proceso nuevo, un agente solo): 11 momentos, 8 con gráfico, de 8 formas distintas (frase, definición, bifurcación, lista, comparación, negación, jerarquía, cta), cada uno con su contenido concreto (por ejemplo, para "dos alternativas": una ampolleta, un camino que se abre en dos, una persona con una pantalla de código y otra con un billete); 3 momentos sin gráfico, con su motivo. 16 cortes de encuadre. Para saber la forma de `visual-moments.json` el agente tuvo que leer el código de `_sistema\herramientas\armar_plan.py` tres veces: por eso la forma completa está ahora en `_sistema/herramientas/CONTEXT.md`.
- 2026-10-03, mismo video: no puso ningún panel y mandó a la franja libre gráficos de tres y cuatro dibujos (la bifurcación y la lista): salieron de unos 150 px, casi sin leerse. De ahí la regla de `_sistema/graficos/DECIDIR.md` §7: en una franja, uno o dos elementos; con tres o más, panel o pantalla.
- 2026-10-03, `pbravo-cambio-paradigma-reel-3` (tercera corrida, un agente nuevo, solo, de B06 a la parada de B11: 67 min y 311 turnos, sin ninguna pregunta): 9 gráficos de 8 formas (transformación, frase × 2, bifurcación, proceso, comparación, negación, jerarquía, cta); la regla de zonas la aplicó solo: tres con panel (bifurcación, proceso, jerarquía), dos de `pantalla` y cuatro de franja. Lo que falló y quedó corregido: a la forma documentada le faltaba la clave `estilo` (`_sistema\herramientas\armar_plan.py` falló una vez y el agente leyó el código); miró el `visual-moments.json` de otro video como modelo (ya no se nombra ninguno); y un momento con panel empezaba 1,6 s antes de su primer golpe: panel vacío sobre la persona (regla del primer golpe en `_sistema/graficos/DECIDIR.md` §7, controlada por `_sistema\herramientas\armar_graficos.py` desde S-054).
- 2026-10-03, `pbravo-cambio-paradigma-reel-4` (cuarta corrida, agente nuevo, con las correcciones de la tercera; de B06 a la parada de B11: 59,5 min y 291 turnos, sin preguntas): 12 momentos, 11 con gráfico, 11 formas distintas y distintas de las de la corrida anterior con el mismo script (frase, transformación, cosa-real, bifurcación, relación, proceso, proporción, negación, jerarquía, comparación, cta); primer golpe de cada gráfico a 0,02 s o menos del inicio; los tres con panel con la ventana del momento. `_sistema\herramientas\armar_plan.py` y `_sistema\herramientas\armar_graficos.py` a la primera. Sin el modelo de otro video, el agente leyó el código de `Montaje` para saber qué hace cada clave (encuadre, zoom, paneles): quedó escrito en `_sistema/herramientas/CONTEXT.md`, sección de `_sistema\herramientas\armar_plan.py`. Seis de los once gráficos tenían el último golpe a menos de 0,8 s del fin: regla del último golpe (DECIDIR §7, S-055).
- 2026-10-03, quinta y sexta corrida (`pbravo-cambio-paradigma-reel-6` y `-reel-7`, agentes nuevos, tras las nueve notas de Pablo sobre la cuarta): el paso 7 (`_sistema\herramientas\armar_graficos.py --revisar`) marcó en la quinta un texto que entraba 0,66 s antes de decirse y el agente lo corrigió en una pasada; en la sexta dio `OK` con 8 gráficos, de 1 a 4 golpes cada uno, 11 pictogramas elegidos del catálogo (ampolleta, código, reloj de arena, billete, llave, robot, engranaje, ventana, prohibido, persona) y cada texto anclado a la palabra que lo nombra ("TU IDEA" en "idea", no al principio de la oración). En la quinta, sin la clave `pictograma`, el plan pedía dibujos solo en el `que` y el video salió con listas de rótulos: de ahí S-061.
