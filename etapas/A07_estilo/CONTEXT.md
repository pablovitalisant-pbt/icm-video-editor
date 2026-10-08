# A07_estilo — escribir el estilo de edición: la gramática del referente

Un solo trabajo: convertir el análisis de las referencias del estilo (A04-A06 de cada una; una o más, A-040) en reglas generales de edición, traducidas a cada formato (v2 §9 paso 24, §32; C-4; A-011, A-013, A-015, A-022, A-040). Al agregar una referencia a un estilo que ya existe, esta etapa se rehace entera con todas. Sale `estilos/edicion/<slug>/EDITING_STYLE.md`.

El estilo de edición manda sobre el montaje: ritmo, cortes, jump cuts, zoom, transiciones, sonido, música, voz, y CUÁNDO una idea lleva apoyo visual. Cómo se ven los gráficos no es parte de este estilo: lo da el estilo de gráficos que se elige para cada video (A-022).

## Entradas

- `estilos/edicion/<slug>/estilo.md` (A01: nombre, dueño, marca y la lista `referencias`).
- `estilos/edicion/<slug>/medidas.json` (paso 1): las medidas de todas las referencias juntas, con su rango, y lo que no coincide entre ellas.
- `estilos/edicion/<slug>/ajustes.md`, si existe: los cambios que pidió Pablo con U01; mandan sobre lo que digan las referencias.
- De cada referencia de la lista: `referencias/<id>/analisis/reference-visual.json`, `reference-audio.json`, `reference-narrative.json` y `reference-technical.json` (A02-A06). No hace falta volver a mirar hojas ni espectrogramas: si una regla necesita un dato que no está en esos JSON, se vuelve a la etapa que lo mide.
- La marca del dueño: `marcas/<dueño>/marca.json` (por defecto Pablo: `marcas/servicios-digitales-pbt/`, A-020). Si no existe, primero `etapas/M01_marca/CONTEXT.md`.
- Perfil de cada formato que se vaya a usar: `_sistema/formatos/reel.md` (el de largo, cuando exista).
- Modelo: `estilos/edicion/servicios-digitales-pbt/` (`EDITING_STYLE.md`, `estilo.md`).

## Proceso

1. Juntar las medidas: `_sistema\herramientas\.venv\Scripts\python.exe _sistema\herramientas\juntar.py estilos\edicion\<slug>\medidas.json <cada referencia de la lista, en su orden>` (por ejemplo `referencias\alex-hormozi-21flGkcZO3A`). Si sale con código 1, a esa referencia le falta la etapa que dice la línea: se hace y se vuelve aquí. Comprobar que `marcas/<dueño>/marca.json` existe; si falta, hacer M01 y volver.
2. Si el formato no tiene perfil en `_sistema/formatos/`, escribirlo (técnico, zonas seguras verificadas en la web con fuente, composición, ritmo, entregables). Datos de plataformas: buscarlos, citarlos y fecharlos.
3. Escribir `estilos/edicion/<slug>/EDITING_STYLE.md` con estas 21 secciones: identidad visual, ritmo, tratamiento por función narrativa, reglas de edición, frases clave, texto en pantalla, motion graphics y animación, transiciones, diseño sonoro, música, voz, paneles y pantalla dividida, quitar el fondo, b-roll, color, composición, zoom y punch-in, qué NO hacer, excepciones, traducción del referente a cada formato, referencias y diferencias. Cada regla: general y condicional ("cuando pasa X, se hace Y"), con el ejemplo de una referencia entre corchetes, con su id y su segundo (`[jack-roberts-wSZOGKzo3qE 12,3 s]`). La estructura narrativa del referente no pasa al estilo (A-015). Los tamaños en píxeles que no se midieron se marcan "(ajustar en el primer render)".
   - Las secciones que hablan de textos y gráficos (1, 5, 6, 7, 12 y 15) se escriben como lo que hace el referente: de ellas, al editar un video se usa cuándo y cuánto apoyo visual lleva cada función (con la sección 2 y la 3), no cómo se ve. El look lo da el estilo de gráficos.
   - La sección 5 dice si hay subtítulos continuos (todo lo que se dice, escrito) y, si hay (A-041): cuántas palabras por vez, cuándo cambian (de golpe o con animación), mayúsculas o no, color, si la palabra que se dice cambia de color, caja o contorno detrás, alto de letra y altura en pantalla por composición, cada cosa con su ejemplo. A08 lo vuelve valores.
   - Las secciones 8 (transiciones) y 17 (zoom y reencuadre) dicen cuántas por minuto y de qué tipo con las clases de `medidas.json` (`transicion`: `TRANS_*`; `visual`: `ZOOM_ANIMADO`, `JUMP_CUT`, `MOV_3D`, `SIN_EDICION` para cámara en mano), con los tipos que B06 puede pedir (A-041): zooms `suave` o `golpe`; cámara `empuje`, `paneo` o `temblor`; transiciones `destello`, `fundido_negro`, `desenfoque`, `zoom`, `barrido` o la luz.
   - La sección 9 nombra los efectos con los nombres de `sonidos/efectos/kit.json` (la biblioteca es una sola para todos los estilos, A-031; su `efectos/PAUTA.md` dice qué efecto va con cada cosa que pasa en pantalla).
   - La sección 10 dice si el estilo lleva música y, si la lleva: a cuántos dB bajo la voz (`musica.bajo_la_voz_db` de `reference-audio.json`), si baja cuando la persona habla y cuánto (`musica.ducking_db`), dónde entra y sale, y su carácter (dos o tres palabras de ritmo y energía: con eso se elige la pista). La música del referente no se usa: la pista sale del material del video o de `sonidos/musica/`.
   - Varias referencias (A-040): lo que hacen todas es regla; un número es su rango de `medidas.json` (mínimo–máximo) con la mediana como valor a buscar. Lo que no coincide (`contradicciones` de `medidas.json`): manda lo que hace la mayoría; con empate, la primera referencia de la lista. Una clase que aparece solo en algunas referencias es una regla condicional ("cuando pasa X") si se ve a qué responde; si no, se deja fuera. No son del estilo y no se usan como regla: las clases `DESCARTE_VOZ`, `INCIERTO`, `COLA`, `FOLEY`, `SIN_EDICION` y las de música (`MUSICA`, `MUSICA_*`).
   - La sección 21 lista las referencias (id y de dónde salió cada una), las contradicciones con lo que se decidió en cada una y, si las referencias no se parecen en ritmo (más de la mitad de las medidas `ritmo.*` con "varía mucho"), lo dice en la primera línea.
   - Al final, `ajustes.md` (si existe): cada línea se aplica encima de lo que dicen las referencias, en la sección que toca, con la marca "(ajuste de Pablo, <fecha>)". Si un ajuste choca con una referencia nueva, manda el ajuste.
4. Completar `estilos/edicion/<slug>/estilo.md`: `marca: marcas/<dueño>` y cómo reutilizar el estilo (copiar la carpeta con otro nombre; la marca no se copia).

## Salidas

- `estilos/edicion/<slug>/medidas.json` y `EDITING_STYLE.md`.
- `_sistema/formatos/<formato>.md`, si no existía.
- Sigue A08 (valores de edición).

## Revisión

Sin parada de Pablo (A-027): el agente no se detiene a pedir la aprobación del estilo. Chequeo propio antes de seguir a A08:
- están las 21 secciones;
- cada valor con número sale de `medidas.json` (su rango y su mediana) o de un JSON de una referencia, y lo dice;
- cada línea de `contradicciones` de `medidas.json` (salvo las de clases que no son del estilo) está en la sección 21 con lo que se decidió;
- si existe `ajustes.md`, cada una de sus líneas está aplicada y marcada;
- cada regla es condicional ("cuando pasa X, se hace Y") y lleva su ejemplo del referente en segundos, o la marca "(ajustar en el primer render)";
- ninguna regla copia el orden ni las proporciones narrativas del referente (A-015);
- la sección 10 dice si el referente lleva música y con qué dato lo dice (`reference-audio.json` → `musica`, A05) y, si la lleva, su nivel bajo la voz, el ducking y el carácter;
- cada efecto de la sección 9 existe en `sonidos/efectos/kit.json`.

El nombre del estilo, si salió por defecto, se anota en `estilos/edicion/<slug>/ejecucion.md`. Pablo ve el estilo en la parada de B05 del video que lo usa (ahí va en "Mirar" la tabla de la sección 20) y lo cambia cuando quiera con `etapas/U01_actualizar-edicion/CONTEXT.md`.

## Medido

- 2026-09-30: zonas seguras de Reels (14 % arriba, 35 % abajo, 21 % × 40 % abajo a la derecha, 6 % a los costados) tomadas de Hopper HQ, que las atribuye a Meta; no se encontró la página de Meta con esos números.
- 2026-10-03: A07 sin los pasos de marca (ahora M01), probada junto con A08 (ver su Medido): la marca se tomó de `marcas/servicios-digitales-pbt/` sin copiarla.
