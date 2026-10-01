---
nombre: Servicios Digitales PBT
slug: servicios-digitales-pbt
dueño: Servicios Digitales PBT (Pablo)
marca: https://www.serviciosdigitalespbt.site/
referencia: referencias/alex-hormozi-21flGkcZO3A
creado: 2026-09-30
aprobado: 2026-09-30 (A-016)
---

# Estilo "Servicios Digitales PBT"

Gramática de edición tomada de la referencia (Alex Hormozi, "How to become rich with social media (my exact playbook)") + identidad de marca de Servicios Digitales PBT: colores, tipografías y logo salen de la marca, no de la referencia (A-011, A-012).

Qué hay en esta carpeta se ve en sus archivos: `EDITING_STYLE.md` y marca (A07), Style System y `GRAPHICS_GUIDE.md` (A08).

## Reutilizar

- Estilo completo para otro dueño (cliente) con la misma gramática: copiar esta carpeta a `estilos/<slug-nuevo>/`, cambiar `estilo.md` y `marca/` (colores por rol, tipografías, logos) y, en `EDITING_STYLE.md`, solo las líneas que nombran colores, tipografías o el botón de la web. La gramática no se vuelve a analizar (A-011).
- Solo una pieza (por ejemplo, las frases clave o los contadores): tomar su sección de `EDITING_STYLE.md` y, cuando exista, su componente del Style System (A08).

## Sonidos

- Kit de efectos en `sonidos/` (golpe grave, drop, ping, click, tics, whoosh, cierre): generado con `_sistema\herramientas\.venv\Scripts\python.exe _sistema\herramientas\sfx_kit.py estilos\servicios-digitales-pbt\sonidos --semilla 7`. Los WAV no van a git (se regeneran iguales); `sonidos/kit.json` sí. Niveles respecto de la voz: `audio.sfx.niveles_db` de `style-system.json`.
- Whoosh y ping de archivo (B11 ronda 1, 2026-10-01: Pablo pidió versiones populares en vez de las sintetizadas): whoosh = "Simple Whoosh" de DRAGON-STUDIO y ping = la campanita "ding" de Daronoxus (cortada a 1,2 s), los dos de Pixabay con la Pixabay Content License (uso comercial sin atribución, no se redistribuyen sueltos). Fuente, página, URL de descarga y licencia en `sonidos/fuentes.json`; los MP3 en `sonidos/originales/` (fuera de git). En una PC nueva: Pablo baja los dos MP3 con el botón Descargar de la `pagina` de cada uno en `fuentes.json` (Pixabay corta las descargas por script: la página y también la `url` del CDN dan 403, verificado el 2026-10-01) a `sonidos/originales/` con el nombre de `archivo`, y se corre el comando de arriba.
