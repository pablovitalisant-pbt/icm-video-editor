---
nombre: Servicios Digitales PBT Ali Abdaal
slug: servicios-digitales-pbt-ali-abdaal
dueño: Servicios Digitales PBT (Pablo)
marca: marcas/servicios-digitales-pbt
referencia: referencias/ali-abdaal-gtRqbbiWU30
creado: 2026-10-01
---

# Estilo "Servicios Digitales PBT Ali Abdaal"

Estilo de edición (A-022): la gramática de montaje tomada de la referencia (Ali Abdaal, "The 5 Key Principles of Productivity"): ritmo, cortes, zoom, transiciones, sonido. La marca del dueño está en `marcas/servicios-digitales-pbt/`. El look de los gráficos no es de este estilo: cada video lo combina con un estilo de gráficos de `estilos/graficos/`.

Qué hay en esta carpeta: `EDITING_STYLE.md` (A07), `style-system.json` (A08), `CAMBIOS.md` (U01). `GRAPHICS_GUIDE.md` es historia: cómo se usaban los componentes de gráficos de Remotion en los videos anteriores al 2026-10-03 (A-023); ninguna etapa lo lee.

## Reutilizar

- La misma gramática para otro dueño: copiar esta carpeta a `estilos/edicion/<slug-nuevo>/`, cambiar `estilo.md` (nombre, `marca: marcas/<dueño>`) y, en `style-system.json`, `colores` y `tipografias` con los de esa marca. La gramática no se vuelve a analizar (A-011).

## Sonidos

- Los sonidos no están en esta carpeta: son los de la biblioteca `sonidos/efectos/` de la raíz del ICM, la misma para todos los estilos (A-031; `sonidos/CONTEXT.md`).
- Cuáles usa este estilo y cuándo: `EDITING_STYLE.md` §9. A qué nivel respecto de la voz: `audio.sfx.niveles_db` de `style-system.json`.
- Música: no lleva (`audio.musica` en `null`).
