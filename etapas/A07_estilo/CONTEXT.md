# A07_estilo — escribir el estilo de edición: la gramática del referente

Un solo trabajo: convertir el análisis de la referencia (A04-A06) en reglas generales de edición, traducidas a cada formato (v2 §9 paso 24, §32; C-4; A-011, A-013, A-015, A-022). Sale `estilos/edicion/<slug>/EDITING_STYLE.md`.

El estilo de edición manda sobre el montaje: ritmo, cortes, jump cuts, zoom, transiciones, sonido, música, voz, y CUÁNDO una idea lleva apoyo visual. Cómo se ven los gráficos no es parte de este estilo: lo da el estilo de gráficos que se elige para cada video (A-022).

## Entradas

- `estilos/edicion/<slug>/estilo.md` (A01: nombre, dueño, marca, referencia).
- `referencias/<id>/analisis/reference-visual.json`, `reference-audio.json`, `reference-narrative.json` y `reference-technical.json` (A02-A06). No hace falta volver a mirar hojas ni espectrogramas: si una regla necesita un dato que no está en esos JSON, se vuelve a la etapa que lo mide.
- La marca del dueño: `marcas/<dueño>/marca.json` (por defecto Pablo: `marcas/servicios-digitales-pbt/`, A-020). Si no existe, primero `etapas/M01_marca/CONTEXT.md`.
- Perfil de cada formato que se vaya a usar: `_sistema/formatos/reel.md` (el de largo, cuando exista).
- Modelo: `estilos/edicion/servicios-digitales-pbt/` (`EDITING_STYLE.md`, `estilo.md`).

## Proceso

1. Comprobar que `marcas/<dueño>/marca.json` existe; si falta, hacer M01 y volver.
2. Si el formato no tiene perfil en `_sistema/formatos/`, escribirlo (técnico, zonas seguras verificadas en la web con fuente, composición, ritmo, entregables). Datos de plataformas: buscarlos, citarlos y fecharlos.
3. Escribir `estilos/edicion/<slug>/EDITING_STYLE.md` con estas 20 secciones: identidad visual, ritmo, tratamiento por función narrativa, reglas de edición, frases clave, texto en pantalla, motion graphics y animación, transiciones, diseño sonoro, música, voz, paneles y pantalla dividida, quitar el fondo, b-roll, color, composición, zoom y punch-in, qué NO hacer, excepciones, traducción del referente a cada formato. Cada regla: general y condicional ("cuando pasa X, se hace Y"), con el ejemplo del referente en segundos entre corchetes. La estructura narrativa del referente no pasa al estilo (A-015). Los tamaños en píxeles que no se midieron se marcan "(ajustar en el primer render)".
   - Las secciones que hablan de textos y gráficos (1, 5, 6, 7, 12 y 15) se escriben como lo que hace el referente: de ellas, al editar un video se usa cuándo y cuánto apoyo visual lleva cada función (con la sección 2 y la 3), no cómo se ve. El look lo da el estilo de gráficos.
4. Completar `estilos/edicion/<slug>/estilo.md`: `marca: marcas/<dueño>` y cómo reutilizar el estilo (copiar la carpeta con otro nombre; la marca no se copia).

## Salidas

- `estilos/edicion/<slug>/EDITING_STYLE.md`.
- `_sistema/formatos/<formato>.md`, si no existía.
- Sigue A08 (valores de edición y kit de sonidos).

## Revisión

Parada de Pablo: lee `EDITING_STYLE.md` y aprueba o corrige (el estilo va a mandar en el montaje de todos los videos que lo usen). Mensaje de parada con el formato de CLAUDE.md (modo de ejecución, A-020): en "Mirar", `EDITING_STYLE.md` (la tabla de la sección 20); en "Decidí yo", el nombre del estilo si salió por defecto.

## Medido

- 2026-09-30: zonas seguras de Reels (14 % arriba, 35 % abajo, 21 % × 40 % abajo a la derecha, 6 % a los costados) tomadas de Hopper HQ, que las atribuye a Meta; no se encontró la página de Meta con esos números.
- 2026-10-03: A07 sin los pasos de marca (ahora M01), probada junto con A08 (ver su Medido): la marca se tomó de `marcas/servicios-digitales-pbt/` sin copiarla.
