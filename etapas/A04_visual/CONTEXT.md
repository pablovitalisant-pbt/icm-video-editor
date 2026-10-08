# A04_visual — la gramática visual de la referencia

Un solo trabajo: convertir lo que se ve en la referencia en datos: cada cambio de imagen clasificado, cómo entra cada tipo de elemento cuadro a cuadro, cámara, composición, colores por rol y sincronía con las palabras (v2 §6 pasos 5-16). No se decide nada del estilo nuevo: eso es A07.

## Entradas

- `referencias/<id>/reference.mp4`, `referencias/<id>/analisis/reference-technical.json` (fps, duración) y `referencias/<id>/analisis/reference-transcript.json` (A03).
- Referencia: `_sistema/herramientas/CONTEXT.md`, sección eventos.py.
- No cargar: el audio (A05), la narrativa (A06), otros estilos o referencias.

## Proceso

Todo desde la raíz del ICM, en PowerShell. `R` = `referencias\<id>` (marcador: en cada comando va la ruta real). Las imágenes se miran de a una; nunca volcar datos por cuadro a la salida. Antes del paso 1: `New-Item -ItemType Directory -Force R\analisis\_exploracion, R\analisis\secuencias` (FFmpeg no crea carpetas; medido el 2026-10-01).

1. Vista general: `ffmpeg -v error -y -i R\reference.mp4 -vf "fps=1/10,scale=240:-1,tile=8x8:padding=4:margin=4" -frames:v 1 R\analisis\_exploracion\vista_cada10s.png` (si dura más de 10 min: `fps=1/N` con N = duración/64). Mirarla: qué tipos de imagen existen (cámara, gráficos, capturas, b-roll, textos).
2. Eventos (10 min de video ≈ 45 s; si puede pasar del tiempo máximo de una llamada, en segundo plano con `_sistema\herramientas\fondo.ps1`): `_sistema\herramientas\.venv\Scripts\python.exe _sistema\herramientas\eventos.py R\reference.mp4 R\analisis\eventos --transcript R\analisis\reference-transcript.json`.
3. Clasificar mirando `R\analisis\eventos\hojas\eventos_NN.png` (24 eventos por hoja, antes | después). Por evento: estado antes → estado después, con códigos de estado propios del video (base: los de "estados" en el ejemplo de salida) y qué pasó. Escribir `R\analisis\_exploracion\eventos_clasificados.tsv`, separado por tabulador, con este encabezado exacto en la primera fila: `n t de a que transicion` (las columnas separadas por tabulador) (una columna más, si hace falta, va después de `transicion`). `transicion` (A-041) dice cómo se pasa de una imagen a la otra en ese evento: `CORTE_SECO`, `TRANS_DESTELLO` (flash blanco), `TRANS_NEGRO` (pasa por negro), `TRANS_DESENFOQUE`, `TRANS_ZOOM` (zoom de paso), `TRANS_BARRIDO` (la imagen se va de lado, borrosa), `TRANS_LUZ` (luz que cruza) u otra nueva con `TRANS_` (se agrega a esta lista); vacía si el evento no es un cambio de imagen.
4. Cambios bajo el umbral (umbral 4 se pierde jump cuts, frases nuevas, paneles que se arman de a poco, brillos): `_sistema\herramientas\.venv\Scripts\python.exe _sistema\herramientas\suaves.py R\reference.mp4 R\analisis\eventos --transcript R\analisis\reference-transcript.json` → `R\analisis\eventos\suaves.json` + hojas `suaves_NN.png`. Mirar TODAS las hojas y clasificar cada candidato con una de estas clases: JUMP_CUT, FRASE_CRECE, FRASE_NUEVA, FRASE_SALE, CONTADOR, ZOOM_ANIMADO, GRAFICO_SE_ARMA, PANEL_SE_ARMA, MOV_3D, BRILLO, ROTULO_ENLACE, SIN_EDICION (movimiento de la persona o de una cámara en mano), u otra nueva si aparece (se agrega a esta lista). Escribir `R\analisis\_exploracion\suaves_clasificados.tsv`, separado por tabulador, con el encabezado exacto `n t tipo clase` (las columnas separadas por tabulador) (una descripción, si hace falta, va en una columna `que` después de `clase`). En `clase` va solo el código de la lista (MAYÚSCULAS con `_`), nunca una descripción: la junta de A07 descarta lo que no es un código.
5. Cuadro a cuadro: 1 ejemplo por cada tipo de elemento visto (frase clave, contador, gráfico a pantalla completa, panel o lista, transición entre bloques, zoom). `ffmpeg -v error -y -copyts -ss <t> -t <dur> -i R\reference.mp4 -vf "fps=<F>,scale=320:-2,drawtext=text='%{pts\:flt}':x=5:y=5:fontsize=18:fontcolor=yellow:box=1:boxcolor=black,tile=<C>x<F>:padding=4" -frames:v 1 R\analisis\secuencias\<nombre>.png` con F = 30 para transiciones cortas (< 0,6 s) y 10-15 para armados de 1-2 s. Anotar orden, duración, curva (con freno, con rebote, lineal), dirección, sincronía con la palabra.
6. Métricas: eventos por minuto, mediana entre eventos, densidad del gancho (eventos en los primeros ~25 s contra el resto), tramos quietos, sincronía (mediana de `delta_palabra_ms`, cuántos dentro de ±200 ms, cuántos antes de la palabra).
7. Colores por rol: muestrear píxeles en `R\analisis\eventos\cuadros\` (fondo de gráficos, acento principal, secundario, negativo, positivo, texto). Son aproximados (JPG chico): importa el rol; los valores del estilo los pone la marca en A07.
8. Escribir `R\analisis\reference-visual.json` (formato abajo). Se puede armar con un Python de una vez en `R\analisis\_exploracion\` (modelo: `referencias/alex-hormozi-21flGkcZO3A/analisis/_exploracion/armar_visual.py`; se copia a `R\analisis\_exploracion\`, se cambian los textos y se corre con esa carpeta como carpeta actual, porque usa rutas relativas a ella).

## Salidas

- `R/analisis/eventos/` (de eventos.py y suaves.py), `R/analisis/secuencias/*.png`, `R/analisis/_exploracion/eventos_clasificados.tsv` y `suaves_clasificados.tsv`.
- `R/analisis/reference-visual.json`: `metricas` (eventos, gancho, tramos quietos, cambios bajo umbral, sincronía con palabras), `estados`, `camara`, `elementos` (por tipo: dónde, forma, cuándo, entrada, salida, ejemplos con segundo), `animaciones`, `colores_observados` (por rol), `composicion_<formato>`, `no_observado`, `eventos` clasificados, `suaves` clasificados. Ejemplo completo: `referencias/alex-hormozi-21flGkcZO3A/analisis/reference-visual.json`.
- Sigue A05.

## Revisión

Sin parada de Pablo (A-008). Chequeo: todos los eventos y todos los suaves tienen clasificación; cada tipo de elemento visto tiene su secuencia cuadro a cuadro; las métricas salen de `eventos.json`, no de memoria.

## Medido

- 2026-09-30, `alex-hormozi-21flGkcZO3A`: 70 eventos (58 cortes, 12 animaciones), 6,8 por minuto, mediana 5,7 s. Gancho: 11 eventos en los primeros 25 s (uno cada ~2,3 s) contra uno cada ~10 s en el resto. Sincronía: mediana +90 ms (el cambio cae ~0,1 s antes de la palabra), 61/70 dentro de ±200 ms, 51/70 antes de la palabra. 32 tramos quietos (44,8 s): gráficos armados que quedan fijos.
- 2026-09-30: suaves.py dio 48 candidatos (29 picos, 19 graduales), todos clasificados: 10 movimiento sin edición, 10 documento 3D moviéndose, 6 contadores, 6 jump cuts, 8 frases (crece, nueva, sale), 3 rótulo de enlace (elemento que las hojas de eventos no habían mostrado), 2 brillos, 2 armados, 1 zoom animado. Con los 2 jump cuts que ya eran eventos: 8 jump cuts en 621 s.
- 2026-09-30: PySceneDetect `detect-adaptive` dio 59 planos y `detect-content --threshold 15` 81: ambos mezclan y se pierden cambios; por eso A04 usa eventos.py (scdet).
- 2026-09-30, costo: 3 hojas de eventos + 5 secuencias + 3 hojas de chequeo + 1 vista general = 12 imágenes para 10 min de video.
- 2026-09-30: en `drawtext`, `-copyts` antes de `-ss` hace que `%{pts\:flt}` muestre el segundo real del video. Para armar una hoja desde cuadros sueltos con `-i f%02d.jpg`, la numeración tiene que empezar en `f01` sin huecos.
- 2026-10-01, prueba de punta a punta (auditoría), 90 s: la vista general (paso 1) falló sin la carpeta `_exploracion` (FFmpeg: "Could not open file"); creada la carpeta, bien. eventos.py 11 s (23 eventos), suaves.py 3 s (7 candidatos); el modelo armar_visual.py copiado a `_exploracion` y corrido desde ahí, bien.
- 2026-10-01, prueba de punta a punta (un agente solo, `ali-abdaal-gtRqbbiWU30`, 636 s): FFmpeg imprime `Fontconfig error: Cannot load default config file` con `drawtext`, pero el segundo se dibuja igual en las secuencias: no afecta.
