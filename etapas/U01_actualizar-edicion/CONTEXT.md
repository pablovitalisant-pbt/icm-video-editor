# U01_actualizar-edicion — cambiar un estilo de edición sin editar ningún video

Un solo trabajo: aplicar a un estilo de edición lo que Pablo pide (agregar, cambiar o quitar una regla de montaje, un valor o un sonido) y dejarlo anotado (A-022). No se ejecuta ninguna otra etapa, salvo que Pablo quiera verlo aplicado.

## Entradas

- El pedido de Pablo, en sus palabras. Puede traer notas por tiempo sobre un video ("0:15 — ese corte es muy brusco"): cada nota se ubica en `videos/<id>/plan/EDIT_PLAN.md` (qué pasa en ese segundo).
- El estilo: `estilos/edicion/<slug>/` (`EDITING_STYLE.md`, `style-system.json`, `CAMBIOS.md`).
- Si el pedido toca un sonido o la música: `sonidos/CONTEXT.md` (la biblioteca es una sola para todos los estilos, A-031).
- NO cargar: estilos de gráficos, `referencias/` (salvo que el pedido sea "como en el referente": entonces, solo el JSON de `referencias/<id>/analisis/` que tenga ese dato).

## Proceso

1. Entender el pedido y decir a qué pertenece. Si es de un solo momento de un solo video, no es del estilo: se corrige en `visual-moments.json` de ese video (B06). Si vale para todos los videos que se editen con este estilo, sigue aquí:

   | El pedido habla de | Regla en `EDITING_STYLE.md` | Valor en `style-system.json` |
   |---|---|---|
   | ritmo, cada cuánto cambia la imagen | §2 | — |
   | qué lleva apoyo visual según la función | §3 | — |
   | cortes, jump cuts, pausas | §4 | `animacion.jump_cut` |
   | transiciones | §8 | `animacion.transicion_luz`, `fundido_final`, `entrada_video` |
   | efectos de sonido: cuáles, cuándo, volumen | §9 | `audio.sfx.niveles_db`; los sonidos mismos están en `sonidos/efectos/` |
   | música: si lleva, nivel, ducking, carácter | §10 | `audio.musica`; las pistas están en `sonidos/musica/` |
   | voz: volumen, compresión | §11 | `audio.voz` |
   | zoom y reencuadre | §17 | `animacion.zoom_enfasis`, `formatos.<formato>.persona` |
   | algo que hay que hacer siempre o nunca | §18 | — |

   Lo que habla de cómo se VEN los gráficos no es de este estilo: `etapas/U02_actualizar-graficos/CONTEXT.md`.
2. Aplicar el cambio: primero la regla en `EDITING_STYLE.md` (general: "cuando pasa X, se hace Y"), después el valor en `style-system.json` si lo hay. Un valor no se cambia sin su regla. Si el pedido no trae cantidad ("un poco", "más rápido", "casi no se note"), se elige un paso moderado (volumen: 3 dB; "casi no se note": 12 dB; tiempos y escalas: un 20 %), y el valor de antes y el de después van en el "Decidí yo" de la parada para que Pablo lo corrija.
3. Si el pedido es cambiar o agregar un sonido, o agregar una pista de música: buscar versiones con licencia verificada que permita uso comercial en video (por ejemplo la Pixabay Content License) y evidencia de que son conocidas (WebFetch de la página: descargas y reproducciones). Parada de Pablo: se le dan las páginas para que escuche y elija. Lo que elige lo BAJA ÉL con el botón Descargar de la página (Pixabay corta las descargas por script) a `sonidos\efectos\originales\` (un efecto) o a `sonidos\musica\` (una pista); se carga como dice `sonidos/CONTEXT.md` ("Agregar o cambiar un efecto", "Agregar una pista de música"). Un nombre de efecto que ya existe cambia ese sonido para todos los estilos: si Pablo lo quiere solo para este, entra con otro nombre y `EDITING_STYLE.md` §9 y `audio.sfx.niveles_db` de este estilo pasan a usarlo.
4. Parada de Pablo (abajo), con el cambio dicho en una línea: la regla antes y la regla después.
5. Si Pablo quiere verlo aplicado: se vuelve a montar el último video editado con este estilo, sin tocar su `final/`: B06 (solo si la regla cambia qué pasa en pantalla), B07, B09, B10 y B10b pasos 8 y 9 (la capa de gráficos no cambia). Se le da la ruta del candidato nuevo.
6. Al aprobar, el cambio en `estilos/edicion/<slug>/ajustes.md` (A-040; si no existe, se crea con el encabezado `# Ajustes de Pablo — <nombre del estilo>` y la línea `Mandan sobre lo que digan las referencias. A07 y A08 los vuelven a aplicar cuando se agregan referencias.`): una línea `AAAA-MM-DD · §<sección> · <la regla nueva> · <clave = valor nuevo de style-system.json, si hay>`. Si un ajuste nuevo reemplaza a uno anterior sobre lo mismo, se reemplaza esa línea. Y una línea en `estilos/edicion/<slug>/CAMBIOS.md`: `AAAA-MM-DD · qué pidió Pablo (con sus palabras) · qué se cambió (sección de EDITING_STYLE.md, clave de style-system.json, archivos) · por qué`.

## Salidas

- `EDITING_STYLE.md`, `style-system.json` y `ajustes.md` actualizados y, si el pedido tocó un sonido o una pista, `sonidos/` (`efectos/fuentes.json` y `kit.json`, o `musica/pistas.json`); la línea en `CAMBIOS.md` (se escribe después de que Pablo aprueba; si la conversación termina en la parada, es lo primero que se hace al retomarla). `ejecucion.md` del estilo: lo que se decidió sin que el pedido lo dijera.

## Revisión

Parada de Pablo: aprueba el cambio o lo corrige. Mensaje de parada con el formato de CLAUDE.md, con `PARADA U01`.

## Medido

- 2026-10-03, copia de prueba de `servicios-digitales-pbt` (un agente solo, entrando por CLAUDE.md con el pedido en palabras: "los efectos de sonido están muy fuertes... bájalos un poco, y que el whoosh casi no se note"): 3,5 min, 30 turnos. Cambió primero la regla (EDITING_STYLE §9 y una línea en §18) y después `audio.sfx.niveles_db` (todos −3 dB; whoosh de −12 a −24), no tocó los WAV (el nivel se aplica al mezclar), dejó `ejecucion.md` y paró con la regla de antes y la de después. No ejecutó ninguna otra etapa. La prueba se hizo sobre una copia; el estilo real no se tocó.
- 2026-10-03: el paso de sonidos nuevos (3) no se probó en esta vuelta; su procedimiento es el que se midió en B11 el 2026-10-01 con el whoosh y la campanita de Pixabay.
