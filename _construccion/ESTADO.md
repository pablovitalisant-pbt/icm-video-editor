# ESTADO de la construcción

Actualizado: 2026-09-30 · cuenta A

## Ahora

- En curso: bloque A del piloto. Hechas: S00, A01, A02, A03, A04.
- A medio hacer: A05. Medido en la exploración (2026-09-30):
  - Voz (vocals.wav de Demucs): −16,7 LUFS, rango 3,5 LU (muy comprimida), pico −0,1 dBTP. Resto (no_vocals.wav): −43,5 LUFS.
  - Fondo: el resto está a −55,5 dBFS en las pausas y −51,5 con voz; la voz a −19,9 dBFS: ~35 dB por encima. En el espectrograma el resto es una cama grave (20-200 Hz) sin contenido armónico visible: no hay música audible (o está ~35 dB bajo la voz).
  - Efectos: con picos > 24 dB sobre la mediana salen 18 sonidos: golpes graves en los cambios del gancho (3,75 caída/boom, 8,25, 10,75, 13,8, 20,0 s), uno en la transición de luz (38,85 s), agudos al cambiar de bloque (140,95, 359,15 s), el final (620,65 s) y foley real de libros (230-232 s). En el espectrograma de 0-30 s también se ven tics agudos mientras corre el contador (5,6-6,6 s) y pings tonales (~2,75 y ~9,4 s). Después de ~40 s casi no hay efectos.
  - Slices lanzados: S-006 `sfx.py` (candidatos + espectrogramas para clasificar) y S-007 `voz.py` (medidas de voz y fondo).
- Siguiente acción:
  1. A05 reverse engineering del audio (voz, música, efectos, sincronía). Hecho: Demucs separó la referencia en `analisis/audio/demucs/htdemucs/reference/` (vocals.wav, no_vocals.wav).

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
| A05 | Reverse engineering del audio | §7 (17-20) | plan |
| A06 | Análisis narrativo | §8 (22-23); C-3 | plan |
| A07 | `EDITING_STYLE.md` + marca del dueño → `estilos/<slug>/`; perfil `_sistema/formatos/reel.md` (A-013) | §9 (24), §32; C-4; ejemplo 1 y 5 | plan |
| A08 | Style System, biblioteca de gráficos, `GRAPHICS_GUIDE.md` (+ hook library opcional) | §35, §36, §38, §39, §43; ejemplo 5 | plan |
| B01 | Ingesta del raw + elegir estilo y formato → `videos/<id>/` (sincronizar cámaras y audio externo) | §10 (25-26); C-2, C-5 | plan |
| B02 | Transcripción del raw | §11 (27-28); C-7 | plan |
| B03 | Análisis visual del raw | §12 (29-30) | plan |
| B04 | `content-map.json` | §13 (31) | plan |
| B05 | Decisión editorial, guion, cold read, `SCRIPT_LOCK.md` | §14 (32-34), §37; C-9 | plan |
| B06 | Visual moments (`visual-moments.json`) | §33, §34, §39; C-7 | plan |
| B07 | `EDIT_PLAN.md` | §15 | plan |
| B08 | Rough cut + QA narrativo | §16, §17 (35-40) | plan |
| B09 | Captions, reencuadres, B-roll y visuales adicionales | §18 (41-44) | plan |
| B10 | Motion graphics y efectos | §19, §20 (45-47) | plan |
| B11 | SFX, música y mezcla | §21 (48-51) | plan |
| B12 | Render candidato, revisión por cuadros, legibilidad, QA por función, comparación e iteración | §22-§25 (52-59), §40-§42 | plan |
| B13 | QA técnico, render final y reporte | §26, §27 (60-62); C-6 | plan |
| B14 | Portada y paquete de publicación (opcional) | §44, §45; C-8 | plan |

Principios y estructura (leer una vez, al diseñar las carpetas `referencias/`, `estilos/` y `videos/`): §3, §28-§31, §47, §50, §51.

## Slices PBT-IA

| ID | Qué | Estado | Commit |
|---|---|---|---|
| S-001 | `_construccion/verificar.py`: control mecánico de A-007 | verde | ver `git log` |
| S-002 | `_sistema/herramientas/tecnico.py`: ficha técnica (A02, B01) | verde | ver `git log` |
| S-003 | `_sistema/herramientas/eventos.py`: eventos visuales + hojas (A04) | verde | ver `git log` |
| S-004 | bug: eventos.py con un evento en el último cuadro | verde | ver `git log` |
| S-005 | `_sistema/herramientas/suaves.py`: cambios bajo el umbral + hojas (A04) | verde | ver `git log` |
