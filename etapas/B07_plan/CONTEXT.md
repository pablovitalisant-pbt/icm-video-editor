# B07_plan — de los momentos visuales al plan del video y al EDIT_PLAN

Un solo trabajo: resolver cada ancla de `visual-moments.json` con los tiempos reales del corte y sacar el plan que renderiza `Montaje` (el video de la persona: encuadres, zoom, paneles, luz, fundido), la lista de efectos para la mezcla y `EDIT_PLAN.md` para leer (v2 §15; A-017).

## Entradas

- `videos/<id>/visual-moments.json` y `videos/<id>/montaje/cortes.json` (B06).
- `estilos/edicion/<edicion>/style-system.json`.

## Proceso

1. `_sistema\herramientas\.venv\Scripts\python.exe _sistema\herramientas\armar_plan.py videos\<id>\visual-moments.json videos\<id>\montaje\cortes.json estilos\edicion\<edicion>\style-system.json videos\<id>\plan --marca marcas\<dueño>\marca.json` (la marca de `video.md`, A-043: sus colores por rol y sus letras van sobre los del estilo; si `video.md` dice `marca: ninguna`, sin `--marca`). Si sale con error, trae todos los problemas juntos (ancla que no se encuentra, tiempos al revés, capas fuera del video, momentos que se pisan): corregir `visual-moments.json` y repetir. La clave `grafico` de cada momento no la usa esta herramienta (la usa B10b). La clave `broll` sí: cada b-roll entra al plan con su ventana (`broll/m<n>.mp4`, A-050) y `Montaje` lo pone a pantalla completa sobre la persona. Como `visual-moments.json` trae `"solo_persona": true`, el plan sale con esa clave y `Montaje` renderiza solo a la persona.
2. Leer `videos/<id>/plan/EDIT_PLAN.md`: una fila por momento con sus efectos. Contar la densidad a mano (el resumen no suma los cortes de encuadre ni los golpes de los gráficos): en reel, un cambio cada 0,9-2,5 s.

## Salidas

- `videos/<id>/plan/plan.json` (props de `Montaje`), `efectos.json` (para B09), `EDIT_PLAN.md`.
- Sigue B08 (corte).

## Revisión

Sin parada de Pablo.

## Medido

- 2026-10-01, `pbravo-cambio-paradigma-reel`: 11 momentos → 11 capas, 2 paneles, 14 efectos, en menos de un segundo.
- 2026-10-01, prueba de punta a punta (auditoría): con el `visual-moments.json` del piloto, el mismo plan (11 capas, 2 paneles, 15 efectos; archivos del mismo tamaño).
- 2026-10-03, `pbravo-cambio-paradigma-reel-2`: `_sistema\herramientas\armar_plan.py` con momentos sin capas y con la clave `grafico`: sin errores; el plan sale con `solo_persona` (S-049).
