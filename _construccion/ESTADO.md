# ESTADO de la construcción

Actualizado: 2026-09-30 · cuenta A

## Ahora

- En curso: bloque A del piloto. Hechas: S00, A01, A02, A03.
- A medio hacer: A04, exploración en `referencias/alex-hormozi-21flGkcZO3A/analisis/_exploracion/`:
  - `vista_cada10s.png` (1 cuadro cada 10 s): talking head sentado, fondo azul oscuro, 2 ángulos de cámara; gráficos a pantalla completa sobre azul marino (diagramas, mapas, tortas, tuits) en blanco, amarillo y morado; paneles laterales con capturas; textos clave abajo al centro (línea chica blanca + línea grande amarilla en mayúsculas); tarjetas de título.
  - PySceneDetect: `detect-adaptive` → 59 planos (10,5 s promedio, 112 s de proceso); `detect-content --threshold 15 --min-scene-len 6` → 81 planos (7,7 s promedio). Falta comprobar mirando cuadros si hay jump cuts que ninguno detecta y cuáles son zooms animados.
  - FFmpeg `scdet` (320 px de ancho, 90 s en 2 s): en 0-90 s hay ~22 picos de puntaje ≥ 4 (un cambio visual cada ~4 s, contra 10,5 s de PySceneDetect: PySceneDetect se pierde cambios). Los picos altos (12-41) son cortes o entradas de gráficos; los racimos de 4-9 seguidos (ej. 16,5-19,9 s) son animaciones; los tramos con puntaje 0,000 exacto (ej. 28,5-31,2 s) son gráficos quietos a pantalla completa. Decisión: A04 detecta eventos con `scdet`, no con PySceneDetect → slice S-003 `eventos.py` (eventos + tramos quietos + hojas antes/después).
  - Hecho: `eventos.py` sobre la referencia completa → `analisis/eventos/`: 70 eventos (58 cortes, 12 animaciones), 6,8 por minuto, mediana 5,7 s entre eventos; 32 tramos quietos (44,8 s); 3 hojas. Sigue: mirar las 3 hojas y clasificar cada evento (cambio de ángulo, jump cut, entra/sale gráfico, texto, panel, zoom), comprobar si umbral 4 se pierde jump cuts, secuencias cuadro a cuadro de 2-3 animaciones de gráficos, y escribir `analisis/reference-visual.json` + CONTEXT de A04.
  - OJO tokens: `metadata=print` de `scdet` imprime TODOS los cuadros; nunca volcarlo a la salida (costó ~40 mil tokens). Siempre a archivo y resumir.
- Siguiente acción:
  1. A04 visual. Exploración hecha (ver "A medio hacer").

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
| A04 | Reverse engineering visual | §6 (5-16); ejemplo 1 y 3 | plan |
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
