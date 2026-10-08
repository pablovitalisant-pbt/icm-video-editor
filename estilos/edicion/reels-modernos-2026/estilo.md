---
nombre: Reels Modernos 2026
slug: reels-modernos-2026
dueño: Servicios Digitales PBT (Pablo)
marca: marcas/servicios-digitales-pbt
referencias:
- referencias/bart-slodyczka-skMWcNE3Fko
- referencias/duncan-rogoff-learn-claude-code-VovQsKaz5xc
- referencias/jay-e-robonuggets-4Lg1cQtOjJc
- referencias/neil-patel-diy-uzJGtkA
- referencias/jack-roberts-AEcyhoHKuaI
- referencias/brock-mesarich-ai-for-non-techies-ntQEs_4h_Bc
- referencias/nick-automates-nAK_Vr_yyqo
creado: 2026-10-08
aprobado: 2026-10-08 (chequeo de A08, sin parada: A-027)
---

# Estilo "Reels Modernos 2026"

Estilo de edición (A-022): la gramática de montaje tomada de 7 referencias (Bart Slodyczka, Duncan Rogoff, Jay E | RoboNuggets, Neil Patel, Jack Roberts, Brock Mesarich | AI for Non Techies, Nick Automates): ritmo, cortes, zoom, transiciones, sonido. La marca del dueño está en `marcas/servicios-digitales-pbt/`. El look de los gráficos no es de este estilo: cada video lo combina con un estilo de gráficos de `estilos/graficos/`.

Qué hay en esta carpeta: `EDITING_STYLE.md` (A07), `style-system.json` (A08), `CAMBIOS.md` (U01).

## Sonidos

- Los sonidos no están en esta carpeta: son los de la biblioteca `sonidos/efectos/` de la raíz del ICM, la misma para todos los estilos (A-031; `sonidos/CONTEXT.md`).
- Este estilo usa cuatro: `golpe_grave` (al abrir el gancho), `click` (por ítem de un catálogo o una ronda), `ding` y `pop` (cuando aparece la pieza que carga la idea) — `EDITING_STYLE.md` §9.
- Música: sí, cama continua ~15 dB bajo la voz, sin ducking (`style-system.json` → `audio.musica`).

## Cómo reutilizar

- Para un estilo parecido con otro dueño, se copia esta carpeta con otro nombre y se cambia `slug`, `nombre` y `marca` en `estilo.md`. La marca no se copia: cada estilo apunta a la suya en `marcas/<dueño>/`.
- Al agregar referencias nuevas (A-040), se rehacen A03-A06 de cada una, `juntar.py` con todas y A07-A08 enteros; `CAMBIOS.md` lleva el renglón con las referencias agregadas.
