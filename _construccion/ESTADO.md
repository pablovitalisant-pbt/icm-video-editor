# ESTADO de la construcción

Actualizado: 2026-10-01 · cuenta A

## Ahora

- Bloque A TERMINADO (A01-A08). Bloque B: B01-B11 documentadas con el piloto (orden real en A-017). Falta B12 (entrega; borrador en `_construccion/borradores/B12_CONTEXT.md`) y B13 (opcional, solo si Pablo lo pide).
- Piloto `videos/pbravo-cambio-paradigma-reel/`: Pablo aprobó la estructura (opción 1 + CTA visual, `SCRIPT_LOCK.md` v1). Candidato renderizado (`render/candidato.mp4`, 59,9 s), `qa_final.py` 75/75 en verde, QA narrativo 8/8. Es idéntico al provisorio que Pablo ya recibió como vista previa.
- B11, ronda 1 (Pablo vio el candidato): voz, volumen y oclusivas bien. Pide: (1) textos grandes, bold y legibles de un vistazo (letras delgadas y el naranja como color de letra sobre el video no se leen); (2) gráficos menos aburridos, diseñados con Claude Design y animados con Remotion; (3) whoosh y ping: no quitarlos, cambiarlos por versiones populares.
- Hecho para la ronda 2: lienzo de Claude Design "Gráficos PBT — propuestas" (https://claude.ai/artifact/CPjeDX3QERb3rt974n2Z69): 3 direcciones (A Caja, B Tarjetas, C Gigante) x 5 pantallas reales del piloto (gancho en 2 golpes, lista, antes/ahora, CTA), anchos de texto medidos con las fuentes reales. Fuente propuesta para títulos: Archivo variable (wght 100-900, wdth 62-125; OFL; github.com/google/fonts `ofl/archivo`), copia de prueba en `_sistema/remotion/out/disenos/`.
- Sonidos candidatos (Pixabay Content License: uso comercial sin atribución; no se redistribuyen sueltos, ya fuera de git): whoosh "Simple Whoosh" de DRAGON-STUDIO (https://pixabay.com/sound-effects/film-special-effects-simple-whoosh-382724/, 432.100 descargas al 2026-10-01); ping "ding" de Daronoxus vía Freesound (https://pixabay.com/sound-effects/film-special-effects-ding-101492/, 295.318 descargas). Descartado el `ding` de `@remotion/sfx`: su página dice que no tiene licencia libre.
- Siguiente acción: Pablo elige dirección de gráficos y da el OK para bajar los dos sonidos. Después: slices de restyle (tokens + FraseClave paginada en golpes, Lista, DosColumnas, RotuloEnlace), kit de sonidos con archivos reales, re-render del candidato y ronda 2 de B11. Con su OK final: B12 (`final/FINAL.mp4`, `qa-final.json`, `REPORTE.md`), documentarla y rutearla.
- Limpieza pendiente (borrar necesita permiso de Pablo): `_construccion/borradores/A08_CONTEXT.md`, `B05_CONTEXT.md`, `B06_CONTEXT.md`, `B07-B13_CONTEXT.md` (ya pasados a `etapas/`), `videos/pbravo-cambio-paradigma-reel/analisis/silencios-tramo.txt` y `_sistema/remotion/out/` (pruebas, fuera de git).

## Caso piloto (A-012)

- Estilo a crear: "Servicios Digitales PBT" → `estilos/servicios-digitales-pbt/`
- Referencia: Alex Hormozi, https://www.youtube.com/watch?v=21flGkcZO3A → `referencias/<id>/`
- Marca: https://www.serviciosdigitalespbt.site/
- Raw: `C:\Users\pablo\Videos\Servicios Digitales PBT\Cómo construir\Método pBRAVO\raw.mp4` (guion en la misma carpeta). Solo el tramo "el cambio de paradigma".
- Medido 2026-09-30 (ffprobe): raw de 1741 s (29 min), H.264 guardado 1920×1080 con rotación 90 → se ve vertical 1080×1920; ~30 fps con frame rate promedio no exacto (2109145967/70295759: tratar como VFR); audio AAC mono 48 kHz, pista 0 (el video es la pista 1). Sonoridad −29,1 LUFS integrada (muy baja).
- Tramo: "BLOQUE 1 — EL CAMBIO DE PARADIGMA", líneas 12-69 de `Guion Introducción  al Método pBRAVO.md` (~200 palabras; trae una "Pantalla" ANTES/AHORA). Dónde cae en el raw: se ubica transcribiendo (B02).
- En la misma carpeta: `Slides PNG/` (21 láminas), `Metodo_pBRAVO_Presentacion.pptx` y `Método pBRAVO - Introducción.mp4` (1920×1080, 1689 s: otra edición, no se usa).

## Etapas

Plan (A-010, A-011); se ajusta al construir. Bloque A = crear un estilo (una vez por estilo). Bloque B = editar un video (formato reel o largo, A-013) con un estilo elegido por nombre. Piloto: formato reel. Estados: `plan` → `en curso` → `documentada`. Solo `documentada` cuenta como terminada (A-007).
"Fuentes": secciones (§) y pasos de `fuentes/flujo_agente_IA_edicion_reels_v2.md`; C-n = complementos de A-003; "ejemplo" = `fuentes/ejemplo de REVERSE ENGINEER PROMPT...md` (solo referencia).

| ID | Etapa | Fuentes | Estado |
|---|---|---|---|
| S00 | Herramientas → `_sistema/herramientas/`: base (Python + venv, FFmpeg, yt-dlp) y, a medida que cada etapa lo necesite, lo demás (WhisperX, PySceneDetect, OpenCV, Remotion, HyperFrames; de remedios lo útil, A-009) | §2, §49 | documentada |
| A01 | Ingesta de la referencia → `referencias/<id>/` | §4 (pasos 1-2); C-2 | documentada |
| A02 | Análisis técnico de la referencia | §5 (3-4); C-1 | documentada |
| A03 | Transcripción de la referencia con tiempo por palabra (A-014) | §8 (paso 21); C-7 | documentada |
| A04 | Reverse engineering visual | §6 (5-16); ejemplo 1 y 3 | documentada |
| A05 | Reverse engineering del audio | §7 (17-20) | documentada |
| A06 | Análisis narrativo | §8 (22-23); C-3 | documentada |
| A07 | `EDITING_STYLE.md` + marca del dueño → `estilos/<slug>/`; perfil `_sistema/formatos/reel.md` (A-013) | §9 (24), §32; C-4; ejemplo 1 y 5 | documentada |
| A08 | Style System, biblioteca de gráficos, `GRAPHICS_GUIDE.md` (+ hook library opcional) | §35, §36, §38, §39, §43; ejemplo 5 | documentada |
| B01 | Ingesta del raw + elegir estilo y formato → `videos/<id>/` (sincronizar cámaras y audio externo) | §10 (25-26); C-2, C-5 | documentada |
| B02 | Transcripción del raw | §11 (27-28); C-7 | documentada |
| B03 | Análisis visual del raw | §12 (29-30) | documentada |
| B04 | `content-map.json` | §13 (31) | documentada |
| B05 | Estructura de copy desde el raw (A-015), guion, cold read, `SCRIPT_LOCK.md`; parada de Pablo | §14 (32-34), §37; C-9 | documentada |
| B06 | Momentos visuales: cortes con el audio real + `visual-moments.json` anclado a palabras (A-017) | §33, §34, §39; C-7 | documentada |
| B07 | Plan de montaje y `EDIT_PLAN.md` (`armar_plan.py`) | §15 | documentada |
| B08 | Corte (`corte.mp4`) + QA narrativo | §16, §17 (35-40) | documentada |
| B09 | Voz y mezcla: sonoridad del estilo y efectos del kit | §21 (48-51) | documentada |
| B10 | Render del candidato con `Montaje` | §18, §19, §20 (41-47) | documentada |
| B11 | Revisión del candidato: cuadros, legibilidad, sincronía, QA por función, iteración; parada de Pablo | §22-§25 (52-59), §40-§42 | documentada |
| B12 | Entrega: render final, QA técnico (9:16, metadata, captions, sincronía, volumen) y reporte | §26, §27 (60-62); C-6 | plan |
| B13 | Portada y paquete de publicación (opcional) | §44, §45; C-8 | plan |

Principios y estructura (leer una vez, al diseñar las carpetas `referencias/`, `estilos/` y `videos/`): §3, §28-§31, §47, §50, §51.

## Slices PBT-IA

| ID | Qué | Estado | Commit |
|---|---|---|---|
| S-001 | `_construccion/verificar.py`: control mecánico de A-007 | verde | ver `git log` |
| S-002 | `_sistema/herramientas/tecnico.py`: ficha técnica (A02, B01) | verde | ver `git log` |
| S-003 | `_sistema/herramientas/eventos.py`: eventos visuales + hojas (A04) | verde | ver `git log` |
| S-004 | bug: eventos.py con un evento en el último cuadro | verde | ver `git log` |
| S-005 | `_sistema/herramientas/suaves.py`: cambios bajo el umbral + hojas (A04) | verde | ver `git log` |
| S-006 | `_sistema/herramientas/sfx.py`: efectos + espectrogramas (A05) | verde | ver `git log` |
| S-007 | `_sistema/herramientas/voz.py`: voz y fondo (A05, B) | verde | ver `git log` |
| S-008 | `_sistema/herramientas/narrativa.py`: densidad por sección (A06, B) | verde | ver `git log` |
| S-009 | narrativa.py: `criterios` guarda las reglas | verde | ver `git log` |
| S-010 | `_sistema/remotion/`: proyecto Remotion base (A08) | verde | ver `git log` |
| S-011 | Componente FraseClave (A08) | verde | ver `git log` |
| S-012 | Componente Contador (A08) | verde | ver `git log` |
| S-013 | Primitivas de gráfico: Lienzo, Pop, Escalonado, MaquinaEscribir, Brillo (A08) | verde | ver `git log` |
| S-014 | DisenoPanel, RotuloEnlace, TarjetaTitulo (A08) | verde (con ajustes en S-018) | ver `git log` |
| S-019 | `inventario.py`: inventario de la carpeta del raw (B01; corre en paralelo con los de Remotion) | verde | ver `git log` |
| S-015 | Transiciones: EntradaDesenfoque, TransicionLuz, FundidoNegro (A08) | verde (borde del desenfoque en S-023) | ver `git log` |
| S-020 | `segmentos.py`: pausas, repeticiones y palabras dudosas del raw (B02) | verde | ver `git log` |
| S-021 | `ubicar.py`: dónde se dice cada línea del guion en el raw (B02-B04) | verde | ver `git log` |
| S-024 | `rostro.py`: dónde está la cara de la persona en el raw (B03) | verde | ver `git log` |
| S-022 | Encuadre (jump cut) y ZoomEnfasis de la persona (A08) | verde | ver `git log` |
| S-016 | Marca y Lista (A08) | verde | ver `git log` |
| S-026 | Flujo y DosColumnas (A08) | verde | ver `git log` |
| S-017 | Fuentes como archivos del estilo (A08) | verde | ver `git log` |
| S-018 | Ajustes de DisenoPanel, TarjetaTitulo y RotuloEnlace (A08) | verde (fondo del panel en S-023) | ver `git log` |
| S-023 | Ajustes de Contador, MaquinaEscribir, Brillo, EntradaDesenfoque, fuentes y DisenoPanel (A08) | verde | ver `git log` |
| S-029 | Composición Montaje: el video entero desde un plan en JSON (B09-B10) | verde (posición de capas en S-038) | ver `git log` |
| S-038 | Montaje: posición de cada capa (`caja`) (B09-B10) | verde | ver `git log` |
| S-025 | `unidades.py`: el tramo en oraciones con sus tiempos (B04) | verde | ver `git log` |
| S-027 | `cortes.py`: lista de cortes con el audio real y tiempos raw → montaje (B08) | verde | ver `git log` |
| S-028 | `montar.py`: el corte del raw según la lista de cortes (B08) | verde | ver `git log` |
| S-030 | `master_voz.py`: la voz a la sonoridad del estilo (B11) | verde (rango dinámico en S-032) | ver `git log` |
| S-032 | `master_voz.py`: rango dinámico dentro del objetivo (B11) | verde (el caso real sigue en S-034) | ver `git log` |
| S-033 | `cortes.py`: no cortar adentro de una palabra (B08) | verde | ver `git log` |
| S-034 | `master_voz.py`: subir la voz con limitador, sin modo dinámico (B11) | verde | ver `git log` |
| S-031 | `sfx_kit.py`: el kit de efectos del estilo, generado (B11) | verde | ver `git log` |
| S-035 | `mezclar.py`: voz + efectos a la sonoridad del estilo (B11) | verde | ver `git log` |
| S-036 | `qa_final.py`: control técnico, audio, sincronía y legibilidad (B12-B13) | verde | ver `git log` |
| S-037 | `armar_plan.py`: de los momentos visuales al plan de Montaje (B06-B07) | verde | ver `git log` |
| S-039 | `sfx_kit.py`: sonidos tomados de un archivo real (`sonidos/fuentes.json`) (B09) | verde | ver `git log` |
| S-040 | Tratamiento "tarjetas": base (`logica/tarjetas.ts`), pesos desde los tokens, panel claro, rótulo de enlace (B11) | verde | ver `git log` |
| S-044 | Tests de la fábrica con estilos fijos de prueba (`tests/estilos/`, `props_fijos`) | verde | ver `git log` |
| S-041 | FraseClave en tarjetas y por golpes (B11) | verde | ver `git log` |
| S-042 | Lista en tarjetas con número, ícono y acento que sigue a la voz (B11) | verde | ver `git log` |
| S-043 | DosColumnas y Flujo en tarjetas, columna apagada; contorno de Marca (B11) | verde | ver `git log` |
