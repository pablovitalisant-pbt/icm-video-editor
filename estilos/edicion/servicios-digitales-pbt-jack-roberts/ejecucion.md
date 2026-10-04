# Ejecución — estilo de edición "Servicios Digitales PBT Jack Roberts"

Pedido de Pablo (2026-10-03): material `C:\Users\pablo\Videos\Servicios Digitales PBT\Cómo construir\Método pBRAVO\raw.mp4`; estilo de edición y de animaciones de https://www.youtube.com/shorts/wSZOGKzo3qE; reel de 30 a 90 s sobre los roles con los que trabaja el Método pBRAVO.

## Herramientas del agente (esta corrida)

- Agente: un asistente de IA en su app de escritorio, con consola de PowerShell en la PC y lectura de archivos dentro de `C:\Users\pablo\Documents`. El lector de imagenes no devuelve imagenes de mas de ~700 KB: las hojas se miran en copias JPG reducidas (`referencias/<id>/analisis/_exploracion/ver/`), partidas en tiras si hace falta.

## A01

- Decisión por defecto: nombre del estilo = `<marca> <canal de la referencia>` → "Servicios Digitales PBT Jack Roberts" (slug `servicios-digitales-pbt-jack-roberts`). Dueño y marca: Pablo, `marcas/servicios-digitales-pbt`.
- Problema resuelto: el filtro de formato de A01 (`height<=1080`) en un video vertical (1080 × 1920) deja afuera el 1080p y baja 480 × 854 (formato 135). Se volvió a bajar con `-f "137+140-20" --force-overwrites` (H.264 1080 × 1920 + AAC, audio original en inglés: el video trae 20 pistas dobladas automáticas). Para un vertical el filtro tiene que ser por ancho (`width<=1080`) y por idioma original.

## A03-A06

- A03: WhisperX 21 s; 9 segmentos, 102 palabras, 0 sin tiempo (ingles).
- A04: vista general cada 1 s (el video dura 30 s; el paso 1 dice cada 10 s). 26 eventos y 3 suaves, todos clasificados; 7 secuencias en `analisis/secuencias/` (JPG, 200 px por cuadro).
- A05: Demucs 23 s. sfx.py dio 0 candidatos: hay una cama de musica continua 13 dB bajo la voz y ningun efecto sobresale. `sfx_clasificados.tsv` queda vacio.
- A06: 6 secciones; narrativa.py bien.

## A07

- Decision: el referente lleva musica continua; el ICM no tiene de donde sacar musica con licencia ni herramienta que la mezcle (`mezclar.py` mezcla voz + efectos). Regla del estilo: musica solo si Pablo aporta el archivo; si no, sin musica.
- Decision: sin efectos de sonido por defecto (el referente no tiene ninguno que sobresalga).
- Decision: subtitulos en grafico completo en y 1150-1230 (el referente los pone en y ~1250, borde de la zona segura del reel).

## U01 (2026-10-04): efectos de sonido

- Pedido de Pablo: 'El estilo debe incluir efectos de sonido.' No dijo cuáles ni a qué volumen.
- Decisión: un efecto por cambio de imagen. Whoosh en cortes a pantalla completa (−14 dB respecto de la voz; antes −20), click en cada pieza que aparece (−16), ping cuando algo se prende o se confirma (−16; antes −14), golpe grave al tachar (−10; antes −8), tics con contadores (−20). Sin drop ni cierre.
- Los sonidos son los del kit sintetizado (`sfx_kit.py --semilla 7`); no se buscaron versiones de archivo (U01 paso 3) porque el pedido no fue cambiar un sonido.

## U01 (2026-10-04), segunda vuelta: la pauta de efectos de Pablo

- Pablo pegó una guía de efectos para Reels y pidió que sea el estilo de efectos de este estilo, y bajar los que falten. §9 reescrito como tabla (cuándo → efecto → sonido → nivel) con sus tres reglas de oro.
- Bajados de Mixkit, con la lista aprobada por Pablo: pop, ding, teclado, obturador, magia, riser, error, dinero (vistas previas en MP3, 1,2 MB). Elegidos por nombre y posición en su categoría: no se pueden oír desde aquí.
- Licencia: leída la descripción de la licencia gratuita en la página oficial de información de Mixkit (uso comercial sin atribución, no revender tal cual); el texto completo de la licencia de efectos de sonido no se pudo leer (se abre en una ventana de la página).
- `sfx_kit.py` no acepta nombres nuevos en `fuentes.json`: los 8 van con `sonidos/extra.json` + `sonidos/armar_extra.py`. `mezclar.py` los toma sin cambios.
- Niveles iniciales: pop, ding, whoosh, obturador, magia, dinero −14; click, riser, error −16; teclado −18; golpe grave −10.
- Efectos de humor de la pauta (risas, ASMR): no se usan. ping, tics y cierre del kit: fuera de la pauta, no se usan.
