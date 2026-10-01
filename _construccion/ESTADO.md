# ESTADO de la construcción

Actualizado: 2026-09-30 · cuenta A

## Ahora

- En curso: bloque A del piloto. Hechas: S00, A01, A02, A03, A04, A05, A06, A07; del bloque B, B01 a B04 (`videos/pbravo-cambio-paradigma-reel/`). Siguiente del bloque B: B05, parada de Pablo. B02 en curso: raw transcrito entero (WhisperX small, 447 s; `videos/pbravo-cambio-paradigma-reel/transcripcion/raw-transcript.json`) y segmentado (`raw-segmentos.json`); el Bloque 1 se dice entre 18,0 y 131,8 s de una sola toma (`ubicacion-tramo.json`: líneas 2-12 del guion entre 56,9 y 131,8 s; la línea 1 dicha con otras palabras en 18,0-44,8 s). B02 documentada.
- A medio hacer: A08. Hecho: tokens del estilo en `estilos/servicios-digitales-pbt/style-system.json` (colores, tipografías, tamaños reel, tiempos de animación, sacados de EDITING_STYLE.md). S-010 verde (proyecto Remotion base en `_sistema/remotion/`, remotion 4.0.531). S-011 FraseClave verde. S-012 Contador verde. S-013 primitivas de gráfico verde. S-014 composición verde (ajustes en S-018). S-015 transiciones verde. Catálogo de componentes en `_sistema/remotion/COMPONENTES.md`. Cola de slices de Remotion, en serie (todos tocan Root.tsx): S-015 transiciones (verde), S-022 Encuadre + ZoomEnfasis (verde), S-016 Marca + Lista (verde), S-026 Flujo + DosColumnas (verde: el gráfico ANTES/AHORA del piloto), S-017 fuentes como archivos del estilo (verde), S-018 ajustes de DisenoPanel/TarjetaTitulo/RotuloEnlace, S-023 ajustes de Contador/MaquinaEscribir/Brillo. En paralelo (herramientas Python del bloque B): S-020 segmentos.py (verde), S-021 ubicar.py (verde), S-024 rostro.py (verde), S-025 unidades.py (verde), S-027 cortes.py (verde), S-028 montar.py (verde), S-030 master_voz.py y S-031 sfx_kit.py (B11). Probado con el raw: corte de 59,5 s de la opción 1 en `_sistema/remotion/out/prueba-piloto/`. Contrato listo: S-029 composición Montaje (va después de S-026, S-017, S-018, S-023). Contratos escritos en `_construccion/slices/`. Borradores: `estilos/servicios-digitales-pbt/GRAPHICS_GUIDE.md` y `_construccion/borradores/A08_CONTEXT.md` (pasa a `etapas/A08_sistema-de-estilo/` al cerrar A08). Después: catálogo para mirar contra las secuencias de A04.
- Siguiente acción:
  1. A08 Style System (tokens de marca + componentes Remotion de frase clave, contador, gráfico, panel, rótulo de enlace) y `GRAPHICS_GUIDE.md`. Instalar Remotion (S00). Estilo aprobado (A-016).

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
| A08 | Style System, biblioteca de gráficos, `GRAPHICS_GUIDE.md` (+ hook library opcional) | §35, §36, §38, §39, §43; ejemplo 5 | plan |
| B01 | Ingesta del raw + elegir estilo y formato → `videos/<id>/` (sincronizar cámaras y audio externo) | §10 (25-26); C-2, C-5 | documentada |
| B02 | Transcripción del raw | §11 (27-28); C-7 | documentada |
| B03 | Análisis visual del raw | §12 (29-30) | documentada |
| B04 | `content-map.json` | §13 (31) | documentada |
| B05 | Estructura de copy desde el raw (A-015), guion, cold read, `SCRIPT_LOCK.md`; parada de Pablo | §14 (32-34), §37; C-9 | plan |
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
| S-029 | Composición Montaje: el video entero desde un plan en JSON (B09-B10) | en curso | — |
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
