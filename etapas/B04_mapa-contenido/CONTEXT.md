# B04_mapa-contenido — cada oración del tramo con su idea, su función posible y su material

Un solo trabajo: armar `videos/<id>/content-map.json`, que relaciona idea → oración → tiempos → clip → lo que se ve → funciones editoriales posibles → material de apoyo (v2 §13 paso 31). Es el insumo de B05: no decide estructura ni corta nada.

## Entradas

- `videos/<id>/video.md` (tramo, visual, material de apoyo) y `videos/<id>/transcripcion/` (B02).
- `estilos/edicion/<edicion>/EDITING_STYLE.md` §3: la lista de funciones narrativas del estilo y cómo se edita cada una.

## Proceso

1. Oraciones del tramo con sus tiempos: `_sistema\herramientas\.venv\Scripts\python.exe _sistema\herramientas\unidades.py videos\<id>\transcripcion\raw-transcript.json videos\<id>\transcripcion\unidades-tramo.json --desde <inicio del tramo − 1> --hasta <fin + 1>`. Leer las unidades (texto y tiempos).
2. Agrupar las oraciones en ideas (una idea = lo que se puede decir en un título). Cada idea con un id (I1, I2…).
3. A cada oración: `clip`, `visual` (qué se ve en ese momento, de B03), `idea`, `funciones_posibles` (las de EDITING_STYLE §3 que la oración puede cumplir; más de una si corresponde), `notas` (por qué, y si es larga, qué parte es la fuerte) y `material_apoyo` (lámina, captura o video que la ilustra, si hay).
4. `faltan`: funciones que el estilo usa y el tramo no trae (gancho, prueba, CTA…), dichas tal cual. No se inventan frases para cubrirlas (v2 paso 33).
5. Escribir `videos/<id>/content-map.json` con: `video`, `fecha`, `etapa`, `fuentes`, `tramo`, `funciones` (de dónde salen), `ideas` [{`id`, `idea`, `unidades`, `desde`, `hasta`}], `unidades` [{`n`, `texto`, `desde`, `hasta`, `duracion_s`, `clip`, `visual`, `idea`, `funciones_posibles`, `notas`, `material_apoyo`}], `faltan`. Modelo: `videos/pbravo-cambio-paradigma-reel/content-map.json`.

## Salidas

- `videos/<id>/transcripcion/unidades-tramo.json` y `videos/<id>/content-map.json`.
- Sigue B05 (estructura, cold read y script lock: parada de Pablo).

## Revisión

Sin parada de Pablo. El agente comprueba que cada oración del tramo está en el mapa y que los tiempos son los de `unidades-tramo.json`.

## Medido

- 2026-09-30, `pbravo-cambio-paradigma-reel`: 21 oraciones (94 s hablados en 114 s de tramo), 7 ideas; falta CTA y no hay cifras (PRUEBA).
- 2026-10-01, prueba de punta a punta (auditoría): unidades.py da las mismas 21 oraciones que el piloto.
