# ESTADO de la construcción

Actualizado: 2026-10-01 · cuenta A

## Ahora

- Bloque A TERMINADO: S00, A01-A08 documentadas. El estilo `servicios-digitales-pbt` está listo para editar (tokens, fuentes, kit de efectos, GRAPHICS_GUIDE, 13 componentes en `_sistema/remotion/COMPONENTES.md`).
- Bloque B: B01-B04 documentadas para el piloto (`videos/pbravo-cambio-paradigma-reel/`). B05 (estructura) ESPERA A PABLO: propuesta en `videos/pbravo-cambio-paradigma-reel/ESTRUCTURA.md` (opción 1 recomendada, ~57-60 s, más un CTA solo visual); se le preguntó dos veces. Borrador del CONTEXT en `_construccion/borradores/B05_CONTEXT.md`.
- Herramientas del resto del bloque B ya verdes: `cortes.py`, `montar.py`, `master_voz.py`, `sfx_kit.py`, `mezclar.py`, `armar_plan.py`, `qa_final.py` (ver `_sistema/herramientas/CONTEXT.md`). S-029 composición `Montaje` verde: el reel provisorio ya se renderizó de punta a punta (`_sistema/remotion/out/prueba-piloto/reel.mp4`, QA en verde salvo `pix_fmt`). S-038 (`caja`) verde; segundo render provisorio con títulos centrados.
- Prueba de punta a punta con la opción 1 PROVISORIA (no bloqueada) en `_sistema/remotion/out/prueba-piloto/` (fuera de git): `script-lock.json`, `cortes.json` (59,91 s), `corte.mp4`, `corte-voz.mp4`, `mezcla.wav`, `visual-moments.json`, `plan/` (plan.json, efectos.json, EDIT_PLAN.md). Borrador de B06 en `_construccion/borradores/B06_CONTEXT.md`.
- 2026-10-01: render provisorio con `qa_final.py` en verde (75/75) mandado a Pablo como vista previa 720p (`_sistema/remotion/out/prueba-piloto/reel.mp4` el original, `reel-vista-previa.mp4` la liviana). QA narrativo del corte probado (12/12 líneas).
- Siguiente acción: 1) esperar a Pablo: B05 (estructura) y su opinión del render; 2) con la respuesta de Pablo a B05, escribir `SCRIPT_LOCK.md` + `script-lock.json` en `videos/<id>/`, rehacer cortes/plan si cambió algo, y documentar B05-B13 a medida que cada paso queda verificado en el piloto.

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
| B06 | Momentos visuales: cortes con el audio real + `visual-moments.json` anclado a palabras (A-017) | §33, §34, §39; C-7 | plan |
| B07 | Plan de montaje y `EDIT_PLAN.md` (`armar_plan.py`) | §15 | plan |
| B08 | Corte (`corte.mp4`) + QA narrativo | §16, §17 (35-40) | plan |
| B09 | Voz y mezcla: sonoridad del estilo y efectos del kit | §21 (48-51) | plan |
| B10 | Render del candidato con `Montaje` | §18, §19, §20 (41-47) | plan |
| B11 | Revisión del candidato: cuadros, legibilidad, sincronía, QA por función, iteración; parada de Pablo | §22-§25 (52-59), §40-§42 | plan |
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
