# ESTADO de la construcción

Actualizado: 2026-10-01 · cuenta A

## Ahora

- Bloques A y B construidos con el piloto `videos/pbravo-cambio-paradigma-reel/` (entregado el 2026-10-01) y una prueba de punta a punta de claude-deep solo (`videos/pbravo-tres-roles-reel`, estilo de edición `servicios-digitales-pbt-ali-abdaal`, A-021: los aprobó el Director en lugar de Pablo; Pablo decide si se quedan). Detalle de esa etapa de la construcción: `git log` y BITACORA.
- 2026-10-03, A-022 y A-023 (Pablo): estilos en dos ramas y cada gráfico hecho para su idea. Construido ese día:
  - Biblioteca: `estilos/edicion/` (los dos estilos que había, movidos con `git mv`), `estilos/graficos/` (el primero: `stickers-pastel`, hecho por claude-deep desde Refero Styles) y `marcas/servicios-digitales-pbt/`. Tests de la fábrica con las rutas nuevas (S-047): herramientas 0 fallas en 196 s, Remotion 0 fallas en 758 s (corridas por el Director).
  - Motor de gráficos: HyperFrames 0.8.114 en `_sistema/hyperframes/` (`CONTEXT.md`: comandos y reglas; `TECNICAS.md` + `tecnicas/`: siete demos de cómo animar un dibujo; `medicion/`: la prueba de transparencia y de exactitud al cuadro).
  - Qué gráfico necesita cada idea y cuándo está bien hecho: `_sistema/graficos/DECIDIR.md` y `REVISAR.md`.
  - Herramientas: `armar_graficos.py` (S-048), `solo_persona` en `armar_plan.py` (S-049) y `qa_graficos.py` (S-050).
  - Etapas nuevas, cada una probada con claude-deep solo entrando por CLAUDE.md: G01 + G02 (crear estilo de gráficos, 15 min), U02 (actualizar estilo de gráficos, 12,6 min, sin ejecutar nada más), U01 (actualizar estilo de edición, 3,5 min), A07 + A08 sin marca ni gráficos (2,3 min), M01 (la marca, con lo medido cuando vivía en A07). Etapas cambiadas: B01, B06, B07, B10, B11, B12.
- Piloto rehecho con el proceso nuevo, `videos/pbravo-cambio-paradigma-reel-2/` (mismo material y script que el piloto; B01 a B05 copiados), todo por claude-deep solo con `icm.ps1`: B06 a la parada de B11 en 54 min, sin preguntas (8 gráficos, cada uno para su idea; `check`, `qa_final.py` y `qa_cara.py` en verde); y una segunda vuelta con cinco notas por tiempo (escritas por el Director en lugar de Pablo) en 44 min, que agrandó esos cinco gráficos y pasó `qa_graficos.py`. Candidato: `videos/pbravo-cambio-paradigma-reel-2/render/candidato.mp4` (vista previa: `render/vista-previa.mp4`).
- Tercera corrida (agente nuevo, desde B06), `videos/pbravo-cambio-paradigma-reel-3/`: llegó a la parada de B11 en 67 min y 311 turnos, sin preguntas, con `check`, `qa_graficos.py`, `qa_final.py` y `qa_cara.py` en verde; 9 gráficos de 8 formas y la regla de zonas aplicada sola (tres con panel, dos a pantalla). Su `ejecucion.md` y el registro (`_sistema/remotion/out/piloto3.jsonl`) mostraron seis fallas de la fábrica, todas corregidas el mismo día como reglas generales:
  - nombres del kit que no existen y colores escritos a mano en los dibujos (un cambio de color del estilo no les llegaba): `revisar_kit.py` (S-051, S-052), regla 12 de `_sistema/hyperframes/CONTEXT.md`, `body` con familia en el kit (G02); ejemplos de `stickers-pastel` y demos de `tecnicas/` pasados a variables (cuadros idénticos antes y después);
  - `rostro.py` y `qa_cara.py` medían la cara hasta 0,25 s tarde (S-053);
  - panel vacío al principio y al final de la ventana: primer golpe en el primer medio segundo, con panel la ventana es la del momento y el fondo del panel no se anima (S-054; DECIDIR §7, B06, B10b, regla 13);
  - contrato: el quinto argumento de `armar_graficos.py` es la carpeta `kit`; a la forma de `visual-moments.json` le faltaba `estilo`; B06 ya no nombra el archivo de otro video como modelo.
- Cuarta corrida (agente nuevo, con todo lo anterior), `videos/pbravo-cambio-paradigma-reel-4/`: parada de B11 en 59,5 min y 291 turnos, sin preguntas, con `revisar_kit.py`, `check`, `qa_graficos.py`, `qa_final.py` y `qa_cara.py` en verde. 11 gráficos de 11 formas, distintos de los de la tercera corrida con el mismo script; ningún color escrito a mano; paneles cubiertos toda su ventana. Candidato: `render/candidato.mp4` (vista previa `render/vista-previa.mp4`, hoja `render/hoja.png`). Comprobado sobre esos gráficos que un cambio del estilo les llega: tres variables de color cambiadas en una copia y los gráficos cambian sin tocarlos (`_sistema/remotion/out/prueba-estilo/antes-despues.jpg`).
- De la cuarta corrida salieron dos mejoras más: qué hace cada clave de `visual-moments.json` en el video (el agente leía el código de `Montaje`; ahora está en `_sistema/herramientas/CONTEXT.md`) y la regla del último golpe (S-055: seis de once gráficos mostraban su último elemento menos de 0,8 s). La corrección de un plan con esa regla se probó aparte con claude-deep (solo B06 y el paso 2 de B10b, 2 min 12 s: corrigió los seis gráficos marcados; el plan quedó en `_construccion/_para-borrar/pbravo-cambio-paradigma-reel-5/`; respuesta en `_sistema/remotion/out/pedido-b06-ventanas.json`).
- 2026-10-03 (tarde), A-024: Pablo miró el candidato de la cuarta corrida y dejó nueve notas (elementos que duran muy poco, letreros desbordados, franja blanca sobre el panel, gráficos que entran antes de nombrarse, un dibujo de programador que no se reconoce). Corregidas como reglas generales (S-057 a S-063):
  - pictogramas del motor (`_sistema/hyperframes/iconos/`, Phosphor duotone con línea y relleno por variables); `stickers-pastel` actualizado por U02 con claude-deep (21,6 min);
  - el plan de gráficos se revisa en B06 sin render (`armar_graficos.py --revisar`): `texto` y `pictograma` por golpe, lo que se lee no entra antes de decirse, primer y último golpe, mínimo de dibujos, máximo de golpes por zona;
  - el esqueleto de cada gráfico nace con sus golpes armados (caja, pictogramas, texto, entrada de base, fondo del kit hasta el borde de arriba);
  - antes de renderizar, `check --at` en los segundos de cada gráfico completo y `revisar_kit.py --check`: todo hallazgo de disposición es falla, los pictogramas del plan están y miden el mínimo.
- Quinta corrida (`videos/pbravo-cambio-paradigma-reel-6/`, 48,9 min, controles en verde): tiempos, letreros y fondo de panel bien; pero entregó listas de rótulos casi sin dibujos (3 pictogramas en todo el video): de ahí S-061 a S-063. No se le muestra a Pablo como resultado.
- Sexta corrida, con S-061 a S-065 (`videos/pbravo-cambio-paradigma-reel-7/`, 81,6 min con dos vueltas de corrección propias, todos los controles en verde): 8 gráficos con 11 pictogramas reconocibles, textos dentro de su bloque, paneles con fondo hasta arriba, cada cosa entra cuando se nombra, gráficos a pantalla completa agrandados. Los nueve puntos de Pablo revisados por el Director en los cuadros del candidato (`_sistema/remotion/out/p7b/hoja.jpg`): corregidos. Quedan a la vista, para la parada de Pablo: "TU" por "TÚ" en un rótulo, la dirección del sitio partida en dos renglones, y un panel (0:36-0:41) con el contenido chico. Candidato: `render/candidato.mp4`, vista previa `render/vista-previa.mp4`, hoja `render/hoja.png`. Sesión para responder la parada: `icm.ps1 -Sesion 2ca2e8d1-f9a2-4df3-b676-4bac441fe09f`.
- Para mirar en la próxima corrida: en la sexta el agente masterizó la voz en B09 con el valor por defecto de la herramienta y no con el del estilo (la etapa ya dice de dónde sale; lo corrigió solo en B11): ver si se repite. Y la regla 14 del motor sobre no partir una dirección web, escrita después de esa corrida, todavía no pasó por ninguna.
- Sin control todavía: la zona segura en los ejemplos de un estilo (G02/U02; `qa_graficos.py` la mide solo en un video).
- 2026-10-03 (noche), A-025: Pablo le dijo "Inicia el ICM" a otro agente (un chat de Claude) y el agente leyó la construcción, ofreció tres opciones y terminó abriendo `icm.ps1` (claude-deep). Causa: `CLAUDE.md` decía "lo ejecuta un solo agente, claude-deep", "se abre con icm.ps1" y ponía primero la ruta de construcción para "cualquier cuenta de Claude". Corregido: el que ejecuta es el agente que lee; "inicia" es editar un video y, si falta el material, una sola pregunta; la ruta de construcción solo si Pablo la pide; `icm.ps1` es un lanzador opcional. Prueba de entrada con un agente nuevo (claude-deep sin memoria, dos pedidos: "Inicia el ICM <carpeta>" y "Comienza el ICM para hacer un nuevo video"): los dos respondieron en un turno con la parada de inicio. Sin probar con el chat de Claude ni con otros agentes.
- Decisión abierta de Pablo (2026-10-03, noche): con `deepseek-v4-flash` los gráficos no llegan al nivel que quiere (seis corridas, ninguna aprobada). Propuesta del Director sin respuesta todavía: probar la etapa de gráficos de este mismo reel con Opus antes de decidir si se sigue con el ICM, se cambia de modelo o se reduce a una skill más las herramientas.
- 2026-10-03 (noche), A-026: otro agente, creando un estilo de gráficos desde un video de referencia de pantallas de producto (`estilos/graficos/producto-celeste`, de ese agente, sin aprobar), encontró tres reglas del ICM que alejaban el look de la fuente: pictogramas obligatorios (G01, REVISAR), mínimo de pictogramas en `armar_graficos.py` y medición contra fondo liso en `qa_graficos.py`. Corregido: con qué se muestra cada cosa lo define el estilo (G01 §5, REVISAR 3, DECIDIR, regla 11 del motor, B10b, G02), el mínimo de pictogramas es un dato del estilo (S-066; `stickers-pastel` lo pide, 0.5) y el contenido se mide por bordes (S-067). Sin comprobar todavía con una corrida de un video con un estilo sin pictogramas.
- Las consolas de los slices y de los pedidos a claude-deep le aparecían a Pablo en pantalla: lanzarlas ocultas (`Win32_ProcessStartup` con `ShowWindow = 0` en el `Invoke-CimMethod`).
- Pendiente de Pablo: ver el catálogo de `stickers-pastel` (`estilos/graficos/stickers-pastel/catalogo/`; lo aprobó el Director solo para la prueba) y el candidato de la sexta corrida (`-7`); decidir si se quedan los resultados de la prueba del 2026-10-01; su propia prueba de punta a punta con `icm.ps1`.
- Limpieza pendiente (borrar necesita permiso de Pablo): `_construccion/_para-borrar/` (copia de la marca que traía el estilo ali-abdaal y los estilos de prueba `prueba-u01` y `prueba-a0708`, el video de prueba de B01 y `pbravo-cambio-paradigma-reel-5`, el plan de la prueba de la regla del último golpe), `_construccion/borradores/A08_CONTEXT.md`, `B05_CONTEXT.md`, `B06_CONTEXT.md`, `B07-B13_CONTEXT.md`, `B12_CONTEXT.md` (ya pasados a `etapas/`), `videos/pbravo-cambio-paradigma-reel/analisis/silencios-tramo.txt` y `_sistema/remotion/out/` (pruebas, fuera de git).

## Caso piloto (A-012)

- Estilo a crear: "Servicios Digitales PBT" → `estilos/servicios-digitales-pbt/`
- Referencia: Alex Hormozi, https://www.youtube.com/watch?v=21flGkcZO3A → `referencias/<id>/`
- Marca: https://www.serviciosdigitalespbt.site/
- Raw: `C:\Users\pablo\Videos\Servicios Digitales PBT\Cómo construir\Método pBRAVO\raw.mp4` (guion en la misma carpeta). Solo el tramo "el cambio de paradigma".
- Medido 2026-09-30 (ffprobe): raw de 1741 s (29 min), H.264 guardado 1920×1080 con rotación 90 → se ve vertical 1080×1920; ~30 fps con frame rate promedio no exacto (2109145967/70295759: tratar como VFR); audio AAC mono 48 kHz, pista 0 (el video es la pista 1). Sonoridad −29,1 LUFS integrada (muy baja).
- Tramo: "BLOQUE 1 — EL CAMBIO DE PARADIGMA", líneas 12-69 de `Guion Introducción  al Método pBRAVO.md` (~200 palabras; trae una "Pantalla" ANTES/AHORA). Dónde cae en el raw: se ubica transcribiendo (B02).
- En la misma carpeta: `Slides PNG/` (21 láminas), `Metodo_pBRAVO_Presentacion.pptx` y `Método pBRAVO - Introducción.mp4` (1920×1080, 1689 s: otra edición, no se usa).

## Etapas

Plan (A-010, A-011, A-022, A-023); se ajusta al construir. Bloque A = crear un estilo de edición (una vez por video de referencia). M = la marca de un dueño. G = crear un estilo de gráficos (el look). U = actualizar un estilo sin editar ningún video. B = editar un video (formato reel o largo, A-013) con un estilo de edición y un estilo de gráficos. Piloto: formato reel. Estados: `plan` → `en curso` → `documentada`. Solo `documentada` cuenta como terminada (A-007).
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
| A07 | `EDITING_STYLE.md` del estilo de edición → `estilos/edicion/<slug>/`; perfil `_sistema/formatos/reel.md` (A-013) | §9 (24), §32; C-4; ejemplo 1 y 5 | documentada |
| A08 | Valores de edición (`style-system.json`) y kit de sonidos del estilo de edición | §35, §43 | documentada |
| M01 | Marca de un dueño → `marcas/<dueño>/` (A-022) | §32; C-4 | documentada |
| G01 | Estilo de gráficos: de una fuente (Refero Styles, video, descripción) a `DESIGN.md` → `estilos/graficos/<slug>/` (A-022, A-023) | guía de Jay; Refero Styles | documentada |
| G02 | Estilo de gráficos: kit, ejemplos y catálogo; parada de Pablo | `_sistema/hyperframes/CONTEXT.md` | documentada |
| U01 | Actualizar un estilo de edición sin editar ningún video; parada de Pablo (A-022) | — | documentada |
| U02 | Actualizar un estilo de gráficos sin editar ningún video; parada de Pablo (A-022) | — | documentada |
| B01 | Ingesta del raw + elegir estilo de edición, estilo de gráficos y formato → `videos/<id>/` (sincronizar cámaras y audio externo) | §10 (25-26); C-2, C-5 | documentada |
| B02 | Transcripción del raw | §11 (27-28); C-7 | documentada |
| B03 | Análisis visual del raw | §12 (29-30) | documentada |
| B04 | `content-map.json` | §13 (31) | documentada |
| B05 | Estructura de copy desde el raw (A-015), guion, cold read, `SCRIPT_LOCK.md`; parada de Pablo | §14 (32-34), §37; C-9 | documentada |
| B06 | Momentos visuales: cortes con el audio real + `visual-moments.json` anclado a palabras (A-017); qué gráfico necesita cada idea (`_sistema/graficos/DECIDIR.md`, A-023) | §33, §34, §39; C-7 | documentada |
| B07 | Plan de montaje y `EDIT_PLAN.md` (`armar_plan.py`) | §15 | documentada |
| B08 | Corte (`corte.mp4`) + QA narrativo | §16, §17 (35-40) | documentada |
| B09 | Voz y mezcla: sonoridad del estilo y efectos del kit | §21 (48-51) | documentada |
| B10 | Render del video de la persona con `Montaje` (`solo_persona`) | §18, §19, §20 (41-47) | documentada |
| B10b | Gráficos: uno por idea, escritos en HTML + GSAP, capa transparente de HyperFrames sobre el video → candidato (A-023) | `_sistema/hyperframes/CONTEXT.md`, `_sistema/graficos/REVISAR.md` | documentada |
| B11 | Revisión del candidato: cuadros, legibilidad, sincronía, QA por función, iteración; parada de Pablo | §22-§25 (52-59), §40-§42 | documentada |
| B12 | Entrega: render final, QA técnico (9:16, metadata, captions, sincronía, volumen) y reporte | §26, §27 (60-62); C-6 | documentada |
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
| S-045 | `fondo.ps1`: lanzar en segundo plano con log y `FIN`, y esperarlo (todas las etapas) | verde | ver `git log` |
| S-046 | `qa_cara.py` + `solo_persona` en Montaje: ningún gráfico tapa ojos, nariz ni boca (B11) | verde | ver `git log` |
| S-041 | FraseClave en tarjetas y por golpes (B11) | verde | ver `git log` |
| S-042 | Lista en tarjetas con número, ícono y acento que sigue a la voz (B11) | verde | ver `git log` |
| S-043 | DosColumnas y Flujo en tarjetas, columna apagada; contorno de Marca (B11) | verde | ver `git log` |
| S-047 | Rutas nuevas de estilos y marcas en tests y `sincronizar.py` (A-022) | verde | ver `git log` |
| S-048 | `armar_graficos.py`: de `visual-moments.json` al proyecto HyperFrames de los gráficos (B10b) | verde | ver `git log` |
| S-049 | `armar_plan.py` pasa `solo_persona` de `visual-moments.json` al plan (B07, B10) | verde | ver `git log` |
| S-050 | `qa_graficos.py`: control con números de la capa de gráficos (B10b) | verde | ver `git log` |
| S-051 | `revisar_kit.py`: variables y clases del kit que un gráfico usa y no existen (G02, U02, B10b) | verde | ver `git log` |
| S-052 | `revisar_kit.py`: ningún color escrito a mano en un gráfico | verde | ver `git log` |
| S-053 | `rostro.py` y `qa_cara.py` miden la cara en el segundo exacto; ventana de `armar_graficos.py` | verde | ver `git log` |
| S-054 | Primer golpe al inicio y panel cubierto toda la ventana (`armar_graficos.py`, `qa_graficos.py`) | verde | ver `git log` |
| S-055 | Lo último que aparece en un gráfico alcanza a leerse: último golpe a 1 s o más del fin (`armar_graficos.py`) | verde | ver `git log` |
| S-056 | El error del último golpe dice la palabra, los segundos y hasta dónde se puede alargar (`armar_graficos.py`) | verde | ver `git log` |
| S-057 | `armar_iconos.py`: los pictogramas del motor (Phosphor duotone con línea y relleno por variables) y su catálogo | verde | ver `git log` |
| S-058 | `armar_graficos.py --revisar` para B06, `texto` por golpe, lo que se lee no entra antes de decirse, último golpe a 1,5 s | verde | ver `git log` |
| S-059 | Fondo del panel hasta arriba (`panel_fondo`, esqueleto), `check_at` y copia de los pictogramas (`armar_graficos.py`, `qa_graficos.py`) | verde | ver `git log` |
| S-060 | `revisar_kit.py --check`: todo hallazgo de disposición es falla; marcas que tapan y pictogramas que no existen | verde | ver `git log` |
| S-061 | `armar_graficos.py`: `pictograma` por golpe (existe en el catálogo), mínimo de dibujos y máximo de golpes por zona | verde | ver `git log` |
| S-062 | `revisar_kit.py`: los pictogramas del plan están en el gráfico y miden el mínimo del kit | verde | ver `git log` |
| S-063 | `armar_graficos.py`: el esqueleto trae cada golpe con caja, pictogramas, texto, entrada de base y el color de fondo del kit | verde | ver `git log` |
| S-064 | `armar_graficos.py`: el texto en pantalla lleva la ortografía de lo que se dice (tildes) | verde | ver `git log` |
| S-065 | `qa_graficos.py`: un gráfico a pantalla completa ocupa el 75 % del alto de la zona segura (antes 50 %) | verde | ver `git log` |
| S-066 | `armar_graficos.py`: el mínimo de pictogramas lo pide el estilo (`pictogramas_min` en su `estilo.md`), no la herramienta | verde | ver `git log` |
| S-067 | `qa_graficos.py`: el contenido se mide por bordes (vale sobre fondo liso, degradado o con resplandor) | verde | ver `git log` |
