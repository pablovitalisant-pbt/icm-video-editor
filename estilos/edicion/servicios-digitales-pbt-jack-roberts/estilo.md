---
nombre: Servicios Digitales PBT Jack Roberts
slug: servicios-digitales-pbt-jack-roberts
dueño: Servicios Digitales PBT (Pablo)
marca: marcas/servicios-digitales-pbt
referencias:
- referencias/jack-roberts-wSZOGKzo3qE
creado: 2026-10-03
aprobado: 2026-10-03 (Pablo, parada A07)
---

# Estilo "Servicios Digitales PBT Jack Roberts"

Estilo de edición (A-022): la gramática de montaje tomada de la referencia (Jack Roberts, "Turn Any Screenshot into a Video with AI", Short de YouTube de 30 s, https://www.youtube.com/shorts/wSZOGKzo3qE): ritmo, cortes, zoom, transiciones, sonido. La marca del dueño está en `marcas/servicios-digitales-pbt/`. El look de los gráficos no es de este estilo: cada video lo combina con un estilo de gráficos de `estilos/graficos/`.

Qué hay en esta carpeta: `EDITING_STYLE.md` (A07), `style-system.json` (A08), `CAMBIOS.md` (U01), `ejecucion.md` (decisiones por defecto y problemas resueltos al crearlo).

## Reutilizar

- La misma gramática para otro dueño: copiar esta carpeta a `estilos/edicion/<slug-nuevo>/`, cambiar `estilo.md` (nombre, `marca: marcas/<dueño>`) y, en `style-system.json`, `colores` y `tipografias` con los de esa marca. La marca no se copia.

## Sonidos

- Los sonidos no están en esta carpeta: son los de la biblioteca `sonidos/efectos/` de la raíz del ICM, la misma para todos los estilos (A-031; `sonidos/CONTEXT.md`).
- El estilo sigue la pauta de efectos de Pablo (`EDITING_STYLE.md` §9; la pauta está en `sonidos/efectos/PAUTA.md`). Usa `pop`, `ding`, `click`, `teclado`, `whoosh`, `obturador`, `magia`, `riser`, `drop`, `golpe_grave`, `error` y `dinero`. A qué nivel respecto de la voz: `audio.sfx.niveles_db` de `style-system.json`.
- Música: la lleva (`EDITING_STYLE.md` §10; `audio.musica`: 13 dB bajo la voz, sin ducking). El estilo no trae ninguna pista: sale del material del video o de `sonidos/musica/`; sin pista, el video sale sin música y se avisa.
