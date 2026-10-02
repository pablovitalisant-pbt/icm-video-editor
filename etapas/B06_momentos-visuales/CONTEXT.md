# B06_momentos-visuales — qué pasa en pantalla en cada momento y por qué

Un solo trabajo: con el script bloqueado y los tiempos reales del corte, decidir cada cambio visual (frase clave, gráfico, panel, encuadre, efecto) con su función y anclarlo a la palabra dicha (v2 §33-34, §39; C-7 Graphics Planner). Sale `videos/<id>/visual-moments.json`.

## Entradas

- `videos/<id>/script-lock.json` y `SCRIPT_LOCK.md` (B05), `content-map.json` (B04), `video.md` (B03: dónde están los ojos, material de apoyo).
- `estilos/<slug>/GRAPHICS_GUIDE.md` (qué componente para cada función, cuándo sí y cuándo no) y `EDITING_STYLE.md` §2 (densidad), §9 (efectos).
- `_sistema/remotion/COMPONENTES.md` (props de cada componente).

## Proceso

1. Lista de cortes con el audio real: `_sistema\herramientas\.venv\Scripts\python.exe _sistema\herramientas\cortes.py "<raw>" videos\<id>\script-lock.json videos\<id>\transcripcion\raw-transcript.json videos\<id>\montaje\cortes.json`. Leer el resumen y los avisos; mirar `palabras` (texto y `montaje_inicio`) y los `segmentos` (cada `corte_antes` "pausa_interna" o "entre_tramos" es un salto de la persona que hay que cubrir).
2. Por cada fila del script: su función (la de B05) y su tratamiento según la GRAPHICS_GUIDE. Cada cambio visual tiene un motivo; nada se agrega solo para mover la pantalla (v2 §33.4).
3. Escribir `visual-moments.json` (forma: contrato S-037 y la sección de `_sistema\herramientas\armar_plan.py` en `_sistema/herramientas/CONTEXT.md`; modelo: `videos/pbravo-cambio-paradigma-reel/visual-moments.json`): un momento por idea, cada aparición anclada a una palabra (`{palabra, desde_s}`) y no a un segundo; frases clave con el texto tal como se dice; ítems de listas y pasos anclados a la palabra que los nombra; efectos anclados al mismo cambio de imagen.
4. Reglas generales: cada salto de la persona (corte de pausa o entre tramos) cae en un cambio de encuadre (alternando, nunca dos seguidos en el mismo sentido), en un gráfico o en un panel; densidad del formato (reel: un cambio cada 0,9-2,5 s); como máximo un zoom de énfasis (con su fin) y una transición de luz; la frase clave solo en ideas clave (no subtítulos continuos); un solo color de énfasis por pantalla; el rótulo y la frase clave no comparten la banda; en los paneles, `persona_ojos_y` = la altura de los ojos medida en B03 (con el encuadre en 1,0 durante el panel).
5. La cara no se tapa nunca (Pablo, 2026-10-01): de los ojos a la barbilla (B03, `rostro.json`, llevados a la escala y al anclaje del encuadre de cada momento) no puede quedar bajo ninguna capa ni bajo el panel (el panel termina por encima de los ojos con margen). Si el estilo no reencuadra a la persona (jump cut con escala 1) y así la cara cae en la banda de la frase clave o bajo el panel, se la sube igual con el encuadre del perfil (escala 1,2 anclada abajo, como `videos/pbravo-cambio-paradigma-reel`) y se anota en `ejecucion.md`. La frase clave se mueve solo con `frase_clave.banda_y` del estilo (una para todo el video; `caja` la puede bajar pero no subir, medido en S-046). Lo comprueba B11 con números (`_sistema\herramientas\qa_cara.py`).

## Salidas

- `videos/<id>/montaje/cortes.json`, `videos/<id>/visual-moments.json`.
- Sigue B07 (plan y EDIT_PLAN).

## Revisión

Sin parada de Pablo (la verá en el render de B12).

## Medido

- 2026-10-01, `pbravo-cambio-paradigma-reel`: `cortes.json` de 59,91 s en 8 tramos → 15 segmentos (7 cortes entre tramos y 7 de pausa, 3,36 s de silencio quitado; piso −68,3 dB, umbral −58,3 dB), al instante; un aviso de corte en habla continua (tramo 3, "hasta hace muy poco"). `visual-moments.json`: 11 momentos, 13 cortes de encuadre (1,08 ↔ 1,25 anclado abajo, 1,0 en los paneles), un zoom de énfasis, una transición de luz, 14 efectos.
- 2026-10-01, prueba de punta a punta (auditoría): cortes.py da lo mismo que el piloto (59,91 s, 15 segmentos).
