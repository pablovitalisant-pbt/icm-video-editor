---
nombre: Servicios Digitales PBT
slug: servicios-digitales-pbt
dueño: Servicios Digitales PBT (Pablo)
marca: marcas/servicios-digitales-pbt
referencia: referencias/alex-hormozi-21flGkcZO3A
creado: 2026-09-30
aprobado: 2026-09-30 (A-016)
---

# Estilo "Servicios Digitales PBT"

Estilo de edición (A-022): la gramática de montaje tomada de la referencia (Alex Hormozi, "How to become rich with social media (my exact playbook)"): ritmo, cortes, zoom, transiciones, sonido. La marca del dueño está en `marcas/servicios-digitales-pbt/`. El look de los gráficos no es de este estilo: cada video lo combina con un estilo de gráficos de `estilos/graficos/`.

Qué hay en esta carpeta: `EDITING_STYLE.md` (A07), `style-system.json` y `sonidos/` (A08), `CAMBIOS.md` (U01). `GRAPHICS_GUIDE.md` es historia: cómo se usaban los componentes de gráficos de Remotion en los videos anteriores al 2026-10-03 (A-023); ninguna etapa lo lee.

## Reutilizar

- La misma gramática para otro dueño: copiar esta carpeta a `estilos/edicion/<slug-nuevo>/`, cambiar `estilo.md` (nombre, `marca: marcas/<dueño>`) y, en `style-system.json`, `colores` y `tipografias` con los de esa marca. La gramática no se vuelve a analizar (A-011).

## Sonidos

- Kit de efectos en `sonidos/` (golpe grave, drop, ping, click, tics, whoosh, cierre): generado con `_sistema\herramientas\.venv\Scripts\python.exe _sistema\herramientas\sfx_kit.py estilos\edicion\servicios-digitales-pbt\sonidos --semilla 7`. Los WAV no van a git (se regeneran iguales); `sonidos/kit.json` sí. Niveles respecto de la voz: `audio.sfx.niveles_db` de `style-system.json`.
- Whoosh y ping de archivo (B11 ronda 1, 2026-10-01: Pablo pidió versiones populares en vez de las sintetizadas): whoosh = "Simple Whoosh" de DRAGON-STUDIO y ping = la campanita "ding" de Daronoxus (cortada a 1,2 s), los dos de Pixabay con la Pixabay Content License (uso comercial sin atribución, no se redistribuyen sueltos). Fuente, página, URL de descarga y licencia en `sonidos/fuentes.json`; los MP3 en `sonidos/originales/` (fuera de git). En una PC nueva: Pablo baja los dos MP3 con el botón Descargar de la `pagina` de cada uno en `fuentes.json` (Pixabay corta las descargas por script: la página y también la `url` del CDN dan 403, verificado el 2026-10-01) a `sonidos/originales/` con el nombre de `archivo`, y se corre el comando de arriba.
