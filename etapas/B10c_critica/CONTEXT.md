# B10c_critica — autoevaluación del candidato, como máximo 3 pasadas

Un solo trabajo: antes de que Pablo vea el candidato, mirarlo ya renderizado en cada borde, arreglar lo que falle y volver a mirar, con un tope de 3 pasadas (A-036). Lo que quede después de la tercera no se sigue intentando: va a la parada de B11. Sale el candidato revisado.

## Entradas

- `videos/<id>/render/candidato.mp4` y `videos/<id>/graficos/paquetes.json` (B10b), `videos/<id>/montaje/cortes.json` (B08).
- `estilos/edicion/<edicion>/medidas.json`: los rangos medidos en las referencias del estilo de edición del video (A-040; `<edicion>` en `videos/<id>/video.md`).
- `_sistema/graficos/CRITICA.md`: qué se mira, qué cuenta como falla, la forma de `revision.json` y de `critico.json`, y el veredicto.
- `etapas/B10c_critica/LECTOR.md`: el contrato del crítico aparte (se le pasa por su ruta; se lee entero solo si no se puede abrir un crítico aparte).
- Para arreglar (paso 6): `videos/<id>/graficos/clips.md`, los clips de `videos/<id>/graficos/motion/clips/`, `videos/<id>/graficos/cutaways.json` y `etapas/B10b_graficos/CONTEXT.md` (pasos 4 a 8: cómo se arma, se mira, se renderiza y se pone un clip; A-056).
- NO cargar: `graficos/critica/` (vueltas con nota de antes de A-036), el `metricas.json` de `movimiento.py`, ni el código de los gráficos para revisar (se revisa lo que se ve).

## Proceso

La primera pasada es la 1 (`p1`). Una pasada son los pasos 1 a 5, en orden.

1. Armar la pasada (1 a 2 min con un reel de 60 s): `_sistema\herramientas\.venv\Scripts\python.exe _sistema\herramientas\autoeval.py videos\<id> --pasada <N>`. Deja en `videos\<id>\graficos\autoeval\p<N>\` las imágenes de cada borde y de las muestras, `puntos.json` y la planilla `revision.json`. Si tu consola corta antes, se lanza con `_sistema\herramientas\fondo.ps1` (log `videos\<id>\graficos\autoeval.log`). Después, la fidelidad al estilo (A-040; ~10 s con un reel de 56 s): `_sistema\herramientas\.venv\Scripts\python.exe _sistema\herramientas\fidelidad.py videos\<id> estilos\edicion\<edicion>\medidas.json --estilo estilos\edicion\<edicion>\style-system.json` (con `--estilo` revisa además que estén los subtítulos que pide el estilo; el color se mide en `montaje\corte-voz.mp4`). Deja `videos\<id>\fidelidad\fidelidad.json`; `FUERA <k>` lista lo que queda fuera del rango de las referencias.
2. Solo en la pasada 1, el crítico aparte: abrir una tarea o un subagente de tu programa que empiece con el contexto limpio (sin esta conversación), que pueda leer archivos e imágenes, escribir un archivo y correr un comando. Su pedido, tal cual, con el video puesto: `Eres el crítico del candidato de un video. Lee etapas/B10c_critica/LECTOR.md y haz solo lo que dice, para el video <id>. No sigas CLAUDE.md ni CONTEXT.md.` No se le cuenta qué se quiso hacer. Mientras trabaja se sigue con el paso 3. Deja `videos/<id>/graficos/autoeval/p1/critico.json`; si devuelve el JSON en su respuesta, se guarda en esa ruta sin cambiarle nada. Si tu programa no puede abrir uno aparte, lo haces tú después del paso 3, siguiendo `LECTOR.md`, con `"quien": "mismo"`.
3. Mirar las imágenes de `p<N>\bordes\` y `p<N>\muestras\` cuya clave está en `null` en `revision.json` (en tandas, ninguna dos veces; desde la pasada 2, las heredadas no se miran: son iguales a las de la pasada anterior y estaban bien, A-046) con `_sistema/graficos/CRITICA.md`, y llenar `p<N>\revision.json`: cada `null` se reemplaza por `{"ok": true}` o por `{"ok": false, "falla": <tipo>, "que": <segundo y lo que se ve>}`.
4. Solo en la pasada 1: esperar a que el crítico termine.
5. Veredicto: `_sistema\herramientas\.venv\Scripts\python.exe _sistema\herramientas\autoeval.py videos\<id> --veredicto`.
   - Código 2 (forma): lo de `revision.json` se corrige como dice cada línea; lo de `critico.json` se le pide de nuevo al crítico (el mismo pedido, más las líneas del error). Se repite este paso.
   - `LISTO` o `TOPE` (código 0): paso 7.
   - `ARREGLAR` (código 1): paso 6.
   - Si la fidelidad del paso 1 dio `FUERA` y esta no es la pasada 3, sus líneas también van al paso 6, aunque el veredicto sea `LISTO`.
6. Arreglar todas las fallas que lista el veredicto, cada una donde nace:
   - de un gráfico (`desfasado`, `legibilidad`, un `salto` en la entrada o la salida de un cutaway, un problema del crítico sobre un gráfico) → su clip en `videos/<id>/graficos/motion/clips/` (o su entrada y salida en `cutaways.json`), con las reglas del paso 5 de `etapas/B10b_graficos/CONTEXT.md`; se arma, se mira y se renderiza solo ese clip (pasos 4 a 6 de B10b) y después los pasos 7 y 8 de B10b. Si para arreglarlo hay que mover un golpe a otra palabra o cambiar qué gráfico lleva una idea: `visual-moments.json` (B06) y de ahí B07 en adelante, como dice el paso 3 de `etapas/B11_revision/CONTEXT.md`;
   - del corte, del audio o de la persona (`salto` de la persona, `pico_audio`, una falla medida de duración, pico o nivel) → la etapa que lo produce (B08, B09 o B10), con su comando, y después el paso 6 de B10b;
   - de la fidelidad (`fuera` de `fidelidad.json`): ritmo (`ritmo.*`) → más o menos cambios de imagen en `visual-moments.json` (B06: jump cuts, zoom, gráficos) y de ahí B07 en adelante; habla y pausas (`habla.*`) → B06 paso 1, `cortes.py` con un `--pausa_max` menor o mayor, y de ahí B07 en adelante; efectos por minuto → la lista de efectos (B07) y B09; música y sonoridad → B09; color (`color.*`) → B08, `color.py --igualar` con otra `--fuerza`; subtítulos que faltan → B10b paso 1 y su programa. Si la fidelidad choca con `EDITING_STYLE.md` (por ejemplo, §9 nombra efectos y el rango medido es 0 porque la música los tapó en la referencia), manda `EDITING_STYLE.md` y se anota en `ejecucion.md`;
   - lo que pide algo que el material no tiene, o que no se puede arreglar sin romper una regla del estilo: no se intenta; se anota en `ejecucion.md` y va a "Decidí yo" de B11.
   Con lo arreglable arreglado: si solo se tocaron clips o `cutaways.json`, los pasos 6 a 8 de B10b para esos clips (`cutaways.py` y el render de subtítulos y fundido son del video entero, unos minutos); si cambió algo de antes (corte, audio, persona, `visual-moments.json`), de B10 en adelante (en segundo plano con `_sistema\herramientas\fondo.ps1` si tu consola corta antes). Con `OK`, paso 1 con la pasada N + 1. Si en esta pasada no había nada arreglable, no se renderiza: paso 7.
7. Listo: el candidato de la última pasada es el que va a B11.

Sin voz (`narracion: texto` en `video.md`, A-052): en la fidelidad, las líneas de habla y pausas (`habla.*`) no se arreglan (no hay narración; en un estilo sin voz miden la voz cantada de las canciones) y no se usa `--estilo` (no lleva subtítulos); van a `ejecucion.md` como "no aplica sin voz". Una falla `desfasado` es un texto que entra antes o después de su golpe en `cortes.json`.

## Salidas

- `videos/<id>/graficos/autoeval/p<N>/` por pasada (imágenes, `puntos.json`, `revision.json`; en la 1, `critico.json`) y `videos/<id>/graficos/autoeval/veredicto.json`.
- `videos/<id>/fidelidad/fidelidad.json` (la de la última pasada).
- `videos/<id>/render/candidato.mp4`.
- Sigue B11 (revisión). Van en "Decidí yo" de su parada: si el veredicto fue `TOPE`, las fallas que quedaron (de `veredicto.json`); lo que quedó en `fuera` de la última fidelidad; lo que no se intentó en el paso 6; y si el crítico fue el mismo agente (la línea `AVISO`).

## Revisión

Sin parada de Pablo (la parada es B11). Chequeo propio antes de seguir: `autoeval.py --veredicto` da `LISTO` o `TOPE`.

## Medido

- Hasta el 2026-10-07 esta etapa eran vueltas con ocho notas puestas por un lector aparte (A-033, A-034; el texto está en la historia de git). Medido el 2026-10-07 en un reel de 55,6 s con 8 gráficos: 3 h 18 min y cinco vueltas, cierre por tope, con la nota de `idea` en 6 las cinco porque se pedía algo que el material no tenía; la capa final falló al instante con "g01 y g02 se pisan". Por eso A-036.
- 2026-10-07, paso 1 sobre ese mismo candidato: 20 bordes (17 cortes y las entradas y salidas de 8 gráficos, juntos cuando caen a menos de 0,5 s), 5 muestras, 0 fallas medidas (duración igual a la esperada, −13,5 LUFS, pico −1,7 dBTP), 1 min 32 s, 29 MB de imágenes. La imagen del borde de 7,55 s muestra un cuadro blanco en la franja de la persona a los 7,49 s.
- 2026-10-07, la etapa entera con un agente nuevo sobre ese video (pedido: seguir el video desde B10c hasta la parada de B11; 33 min en total, B11 incluida, sin preguntas): pasada 1 en unos 7 min con el crítico aparte (subagente, `"quien": "aparte"`), `ARREGLAR` con 7 fallas (dos cortes que caen en un destello blanco del propio material, el gráfico que sale todavía visible sobre el que entra, el cierre vacío casi 1 s, los primeros cuadros borrosos por una entrada con desenfoque que el estilo prohíbe); arregló las tres arreglables (una en el gráfico, una en el plan, B07 y B10) y volvió a renderizar con `vuelta_graficos.py` (874 s, la capa 716 s); pasada 2: las tres arregladas, bien; las otras tres no se podían arreglar sin mover cortes del script aprobado o adelantar un golpe a antes de su palabra, así que pasó al paso 7 sin otro render y fueron a "Decidí yo". El paso 7 falló como antes (`capa_final.py`: "g01 y g02 se pisan").
- 2026-10-08, fidelidad (A-040) del candidato de `pbravo-ortodoncia-reel` (anterior a A-039) contra `servicios-digitales-pbt-jack-roberts` (una referencia de 29,6 s): 10 s, `FUERA 8`. El video cambia de imagen 15 veces por minuto y la referencia 52; habla más lento (2,85 contra 3,52 palabras/s) con más pausas largas (14 contra 2 por minuto); no lleva música y el estilo sí. Los efectos salen fuera porque en la referencia la música tapa los efectos y se midieron 0 (manda §9 del estilo).
