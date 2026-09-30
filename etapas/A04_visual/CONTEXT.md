# A04_visual — la gramática visual de la referencia

Un solo trabajo: convertir lo que se ve en la referencia en datos: cada cambio de imagen clasificado, cómo entra cada tipo de elemento cuadro a cuadro, cámara, composición, colores por rol y sincronía con las palabras (v2 §6 pasos 5-16; ejemplo 1 y 3 de `_construccion/fuentes/`). No se decide nada del estilo nuevo: eso es A07.

## Entradas

- `referencias/<id>/reference.mp4`, `referencias/<id>/analisis/reference-technical.json` (fps, duración) y `referencias/<id>/analisis/reference-transcript.json` (A03).
- Referencia: `_sistema/herramientas/CONTEXT.md`, sección eventos.py.
- No cargar: el audio (A05), la narrativa (A06), otros estilos o referencias.

## Proceso

Todo desde la raíz del ICM, en PowerShell. `R` = `referencias\<id>`. Las imágenes se miran de a una; nunca volcar datos por cuadro a la salida (RELEVO §5).

1. Vista general: `ffmpeg -v error -y -i R\reference.mp4 -vf "fps=1/10,scale=240:-1,tile=8x8:padding=4:margin=4" -frames:v 1 R\analisis\_exploracion\vista_cada10s.png` (si dura más de 10 min: `fps=1/N` con N = duración/64). Mirarla: qué tipos de imagen existen (cámara, gráficos, capturas, b-roll, textos).
2. Eventos, en segundo plano (10 min de video ≈ 45 s): `_sistema\herramientas\.venv\Scripts\python.exe _sistema\herramientas\eventos.py R\reference.mp4 R\analisis\eventos --transcript R\analisis\reference-transcript.json`.
3. Clasificar mirando `R\analisis\eventos\hojas\eventos_NN.png` (24 eventos por hoja, antes | después). Por evento: estado antes → estado después, con códigos de estado propios del video (base: los de "estados" en el ejemplo de salida) y qué pasó. Escribir `R\analisis\_exploracion\eventos_clasificados.tsv` (n, t, de, a, qué; separado por tabulador).
4. Cambios bajo el umbral (umbral 4 se pierde jump cuts, frases nuevas, paneles que se arman de a poco y brillos): con `R\analisis\eventos\puntajes.csv` y el Python del entorno, listar (a) picos aislados de 1,5 a 4 cuyos 2 vecinos de cada lado son < 35 % del pico y que están a más de 0,5 s de un evento, y (b) ventanas de 0,5 s con suma de puntajes ≥ 6 sin ningún cuadro ≥ 4. Mirar antes/después (±0,12 s) de 8 a 10 de ellos en una hoja (paso 5, a 1 cuadro por instante) y anotar qué son.
5. Cuadro a cuadro: 1 ejemplo por cada tipo de elemento visto (frase clave, contador, gráfico a pantalla completa, panel o lista, transición entre bloques, zoom). `ffmpeg -v error -y -copyts -ss <t> -t <dur> -i R\reference.mp4 -vf "fps=<F>,scale=320:-2,drawtext=text='%{pts\:flt}':x=5:y=5:fontsize=18:fontcolor=yellow:box=1:boxcolor=black,tile=<C>x<F>:padding=4" -frames:v 1 R\analisis\secuencias\<nombre>.png` con F = 30 para transiciones cortas (< 0,6 s) y 10-15 para armados de 1-2 s. Anotar orden, duración, curva (con freno, con rebote, lineal), dirección, sincronía con la palabra.
6. Métricas: eventos por minuto, mediana entre eventos, densidad del gancho (eventos en los primeros ~25 s contra el resto), tramos quietos, sincronía (mediana de `delta_palabra_ms`, cuántos dentro de ±200 ms, cuántos antes de la palabra).
7. Colores por rol: muestrear píxeles en `R\analisis\eventos\cuadros\` (fondo de gráficos, acento principal, secundario, negativo, positivo, texto). Son aproximados (JPG chico): importa el rol; los valores del estilo los pone la marca en A07.
8. Escribir `R\analisis\reference-visual.json` (formato abajo). Se puede armar con un Python de una vez en `R\analisis\_exploracion\` (modelo: `referencias/alex-hormozi-21flGkcZO3A/analisis/_exploracion/armar_visual.py`).

## Salidas

- `R/analisis/eventos/` (de eventos.py), `R/analisis/secuencias/*.png`, `R/analisis/_exploracion/eventos_clasificados.tsv`.
- `R/analisis/reference-visual.json`: `metricas` (eventos, gancho, tramos quietos, cambios bajo umbral, sincronía con palabras), `estados`, `camara`, `elementos` (por tipo: dónde, forma, cuándo, entrada, salida, ejemplos con segundo), `animaciones`, `colores_observados` (por rol), `composicion_<formato>`, `no_observado`, `eventos` clasificados. Ejemplo completo: `referencias/alex-hormozi-21flGkcZO3A/analisis/reference-visual.json`.
- Sigue A05.

## Revisión

Sin parada de Pablo (A-008). Chequeo: los 70 (o N) eventos tienen clasificación; cada tipo de elemento visto tiene su secuencia cuadro a cuadro; las métricas salen de `eventos.json`, no de memoria.

## Medido

- 2026-09-30, `alex-hormozi-21flGkcZO3A`: 70 eventos (58 cortes, 12 animaciones), 6,8 por minuto, mediana 5,7 s. Gancho: 11 eventos en los primeros 25 s (uno cada ~2,3 s) contra uno cada ~10 s en el resto. Sincronía: mediana +90 ms (el cambio cae ~0,1 s antes de la palabra), 61/70 dentro de ±200 ms, 51/70 antes de la palabra. 32 tramos quietos (44,8 s): gráficos armados que quedan fijos.
- 2026-09-30: bajo el umbral 4 quedaron 29 picos aislados de 1,5-4; mirando 8: 5 jump cuts de la cámara A, 2 frases nuevas, 1 brillo sobre un panel. Los racimos de picos chicos entre 322 y 360 s son b-roll con cámara en movimiento, no edición.
- 2026-09-30: PySceneDetect `detect-adaptive` dio 59 planos y `detect-content --threshold 15` 81: ambos mezclan y se pierden cambios; por eso A04 usa eventos.py (scdet).
- 2026-09-30, costo: 3 hojas de eventos + 5 secuencias + 3 hojas de chequeo + 1 vista general = 12 imágenes para 10 min de video.
- 2026-09-30: en `drawtext`, `-copyts` antes de `-ss` hace que `%{pts\:flt}` muestre el segundo real del video. Para armar una hoja desde cuadros sueltos con `-i f%02d.jpg`, la numeración tiene que empezar en `f01` sin huecos.
