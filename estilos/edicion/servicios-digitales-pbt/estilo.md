---
nombre: Servicios Digitales PBT
slug: servicios-digitales-pbt
referencias:
- referencias/alex-hormozi-21flGkcZO3A
creado: 2026-09-30
aprobado: 2026-09-30 (A-016)
---

# Estilo "Servicios Digitales PBT"

Estilo de edición (A-022): la gramática de montaje tomada de la referencia (Alex Hormozi, "How to become rich with social media (my exact playbook)"): ritmo, cortes, zoom, transiciones, sonido. No tiene marca: la elige cada video (A-043). El look de los gráficos no es de este estilo: cada video lo combina con un estilo de gráficos de `estilos/graficos/`.

Qué hay en esta carpeta: `EDITING_STYLE.md` (A07), `style-system.json` (A08), `CAMBIOS.md` (U01). `GRAPHICS_GUIDE.md` es historia: cómo se usaban los componentes de gráficos de Remotion en los videos anteriores al 2026-10-03 (A-023); ninguna etapa lo lee.

## Reutilizar

- El estilo es del ICM y no tiene marca (A-042, A-043): la marca la elige cada video al editarse. Para un estilo parecido, se copia esta carpeta con otro `slug` y otro `nombre`.

## Sonidos

- Los sonidos no están en esta carpeta: son los de la biblioteca `sonidos/efectos/` de la raíz del ICM, la misma para todos los estilos (A-031; `sonidos/CONTEXT.md`).
- Este estilo usa `golpe_grave`, `drop`, `ping`, `click`, `tics`, `whoosh` y `cierre`. Cuándo va cada uno: `EDITING_STYLE.md` §9. A qué nivel respecto de la voz: `audio.sfx.niveles_db` de `style-system.json`.
- `whoosh` y `ping` son los de archivo que eligió Pablo (B11 ronda 1, 2026-10-01: pidió versiones populares en vez de las sintetizadas): "Simple Whoosh" de DRAGON-STUDIO y la campanita "ding" de Daronoxus, de Pixabay. Su fuente y su licencia están en `sonidos/efectos/fuentes.json`.
- Música: no lleva (`audio.musica` en `null`).
