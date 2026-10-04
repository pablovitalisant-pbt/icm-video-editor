# ACUERDOS — Contrato del ICM Video Editor

Fuente de la verdad. Si cualquier otro archivo, prompt o conversación lo contradice, manda este documento.

## Cómo se usa

- Se anota en el momento en que se decide, no al final de la sesión.
- Cada acuerdo lleva ID (A-001, A-002, ...), fecha y quién decidió: Pablo, o Claude por delegación de Pablo (A-008).
- Nada se borra. Si un acuerdo cambia, se tacha, se marca "REEMPLAZADO POR A-0XX" y se agrega el nuevo.
- Para consultar: buscar el ID con grep; no hace falta leerlo entero.

---

## Acuerdos vigentes

### Objetivo

**A-001** (2026-09-30, Pablo) — Se crea el workspace ICM `icm-video-editor` en `C:\Users\pablo\Documents\icm-video-editor`. Un agente recibe un video de referencia (URL o archivo) y una carpeta de raw footage, y produce un Reel profesional que reproduce el ritmo, feeling, emoción, dinámica, composición, edición visual y diseño sonoro del referente: convierte el análisis del referente en reglas operativas y las aplica al material nuevo.

### Diseño

**A-002** (2026-09-30, Pablo) — El diseño base es `_construccion/fuentes/flujo_agente_IA_edicion_reels_v2.md` (v2).
- Verificado por Claude el 2026-09-30 con un script de comparación: las secciones 1 a 31 de v2 son idénticas en texto a v1 (solo cambia el formato: saltos de línea, guiones, separadores). v2 = v1 completo + secciones 32 a 51 tomadas de Shortify.
- Si v2 se contradice consigo mismo, mandan los pasos detallados (§4 a §45) sobre los resúmenes (§46 arquitectura, §48 flujo maestro, §49 responsabilidades). Esos resúmenes omiten piezas que siguen vigentes: crear el proyecto Remotion (paso 35), el render final (paso 61), `final-report.md` (paso 62), HyperFrames y FFmpeg en el diagrama de §46 y "cómo reproducir el patrón del referente" en §49.

**A-003** (2026-09-30, Claude) — Complementos al flujo: piezas propuestas en `primera-conversacion.md` que Pablo aceptó ("no dejes NADA afuera") y que quedaron fuera de v1 y de v2. Cada una se integra en su etapa:
- C-1 Análisis técnico de la referencia: medir también la sonoridad (loudness). → A02
- C-2 Ingesta: identificador único por referencia y por Reel. → A01, B01
- C-3 Análisis narrativo: también setup, cambio de ritmo, duración de cada sección, densidad de información y patrón de retención. No se copia el contenido del referente: se extrae su gramática narrativa. → A06
- C-4 `EDITING_STYLE.md` suma secciones propias para: texto en pantalla (distinto de captions), B-roll, color, composición, zoom/punch-in, y "qué NO hacer". → A07
- C-5 El raw puede traer varias cámaras, varias tomas, clips repetidos y audio grabado aparte: se sincronizan cámaras y audio externo antes de transcribir. → B01
- C-6 Render final: 9:16 y metadata explícitos. La validación final revisa también captions, sincronización y volumen. → B13
- C-7 Roles que faltaban en §46: Transcript Analyst (→ A03, B02) y Graphics Planner (→ B06).
- C-8 Queda previsto, opcional y sin construir hasta que Pablo lo pida, un calendario de publicación (`CONTENT_CALENDAR.md`) después del paquete de publicación. → B14
- C-9 Cold read: revisar también si hay números sin fuente. → B05

**A-010** (2026-09-30, Claude) — Arquitectura (plan; se ajusta al construir cada etapa). *Bloques A y B: precisados por A-011.*
- Un solo agente recorre etapas numeradas; los roles de §46 son etapas, no agentes separados. Una etapa puede delegar en un subagente solo si su CONTEXT.md lo dice.
- Bloque A "aprender un estilo": una vez por referencia; produce un estilo reutilizable en `estilos/<id>/` (v2 §31: EDITING_STYLE.md es reutilizable para varios Reels).
- Bloque B "editar un video": una vez por video, usando un estilo; trabaja en `videos/<id>/` (A-013).
- Motor: Remotion como núcleo de composición, FFmpeg para operaciones de bajo nivel, HyperFrames como complemento de motion graphics (v2 §2, §49). Licencia de Remotion: gratis para individuos, también en uso comercial, y para equipos de hasta 3 personas (remotion.dev/docs/license/faq, verificado 2026-09-30).

**A-011** (2026-09-30, Pablo; detalle de carpetas: Claude) — Repositorio de estilos. *Un estilo = una carpeta con todo: cambiado por A-022 (dos ramas y marca aparte), vigente cuando ESTADO.md diga que la reestructura está hecha.* Cambia el flujo de v2, que analizaba una referencia por cada Reel:
- Un estilo se extrae UNA vez desde un video de referencia (edición, gráficos, sonido, todo) y queda guardado como plantilla. Para editar un Reel se elige un estilo por su nombre; no se analiza ninguna referencia por Reel.
- Cada estilo tiene un nombre personalizado. Con clientes, cada cliente tiene su estilo identificable.
- Un estilo = gramática de edición (sale de la referencia) + identidad de marca (colores, tipografías, logo: salen de la marca del dueño del estilo, no de la referencia).
- Carpetas (Claude): `referencias/<id>/` guarda el video de referencia y su análisis (A01-A06), reutilizable por varios estilos. `estilos/<slug-del-nombre>/` guarda el estilo: `estilo.md` (nombre, dueño, referencia de origen), `EDITING_STYLE.md`, la marca, el Style System y `GRAPHICS_GUIDE.md` (A07-A08). Estilo nuevo para un cliente con la misma gramática = copiar la carpeta del estilo y cambiar la marca (sin volver a analizar la referencia).
- El bloque B recibe el nombre del estilo. La comparación contra la referencia (v2 §24) se hace contra el análisis guardado en `referencias/<id>/`: se compara la gramática (ritmo, cortes, movimientos, sonido); los colores y tipografías se comparan contra la marca.

**A-012** (2026-09-30, Pablo) — Caso piloto:
- Estilo "Servicios Digitales PBT", extraído del último video de Alex Hormozi: https://www.youtube.com/watch?v=21flGkcZO3A
- Colores, tipografías y todo lo de identidad: según la marca de Servicios Digitales PBT, https://www.serviciosdigitalespbt.site/
- Raw footage: `C:\Users\pablo\Videos\Servicios Digitales PBT\Cómo construir\Método pBRAVO\raw.mp4`; el guion está en la misma carpeta.
- (Claude) El raw es muy largo: el piloto usa solo el tramo de la primera idea, "el cambio de paradigma".

**A-013** (2026-09-30, Pablo; detalle: Claude) — Un solo ICM edita los dos formatos: Reel (vertical) y contenido largo (long form). Para el piloto se construye primero el Reel.
- (Claude) El formato es un dato del pedido de edición ("edita este raw con el estilo X, formato reel|largo"). Cada formato tiene su perfil en `_sistema/formatos/<formato>.md`: relación de aspecto y resolución, zonas seguras, duración máxima, ritmo esperado, reglas de gancho, tamaño de captions y entregables (portada en Reel; miniatura y capítulos en largo). Las etapas que dependen del formato leen ese perfil; la cadena de etapas es la misma.
- (Claude) Un estilo guarda la gramática una vez y agrega una sección por formato solo donde la regla cambia.
- (Claude) La carpeta de trabajo del bloque B es `videos/<id>/` (no `reels/`). Nada se escribe con 9:16 fijo fuera del perfil `reel`.
- (Claude) El largo se procesa por tramos (capítulos) donde mirar cuadro por cuadro no es viable. El perfil `largo` se construye cuando el Reel funcione de punta a punta.

**A-014** (2026-09-30, Claude) — La transcripción de la referencia (v2 paso 21) pasa antes del análisis visual y del de audio: los pasos 7, 8 y 20 piden relacionar cortes, zooms y sonidos con la palabra dicha, y sin tiempos por palabra no se puede. Orden del bloque A: A01 ingesta, A02 técnico, A03 transcripción, A04 visual, A05 audio, A06 narrativo, A07 `EDITING_STYLE.md` + marca, A08 Style System y gráficos.

**A-015** (2026-09-30, Pablo; detalle: Claude) — La estructura de copy NO es parte del estilo: se decide por cada video (B05), con el material que trae el raw. Motivo (Pablo): un estilo con una estructura fija haría todos los videos iguales sin importar el tema, y el raw casi nunca trae todos los elementos de la estructura del referente.
- (Claude) Del análisis narrativo de la referencia (A06) pasa al estilo solo lo que sirve para cualquier estructura: cómo se edita cada función narrativa cuando aparece (gancho, prueba, promesa, demostración, CTA, remate, etc.): densidad de cambios, elementos gráficos, efectos y recursos de retención (A07). El orden y las proporciones del referente no pasan al estilo: quedan como un ejemplo en `referencias/<id>/analisis/reference-narrative.json`, que B05 puede consultar, no seguir.
- (Claude) B05 arma la estructura desde la transcripción del raw: qué funciones hay de verdad en el material, en qué orden sirven mejor al tema y al formato, con cold read y script lock (v2 §14, §37). Si falta algo importante (por ejemplo, un gancho), lo dice y propone opciones con material del raw; no inventa frases (v2 paso 33: sin voz sintética ni grabación nueva salvo que Pablo lo autorice). El guion bloqueado pasa por Pablo antes del montaje.

**A-016** (2026-09-30, Pablo) — Estilo "Servicios Digitales PBT" aprobado tal como quedó en A07: `estilos/servicios-digitales-pbt/EDITING_STYLE.md` y `marca/marca.json` (colores por rol, Archivo Narrow + Hanken Grotesk, rótulo de enlace = botón de la web, reglas de la sección 20 para reel).

**A-017** (2026-10-01, Claude) — Orden real del bloque B después de B05 (precisa A-010): las herramientas resuelven cada aparición en pantalla contra los tiempos del corte real, así que el corte con el audio va al principio de los momentos visuales. B06 momentos visuales (`cortes.py` + `visual-moments.json` anclado a palabras dichas); B07 plan y `EDIT_PLAN.md` (`armar_plan.py`); B08 corte + QA narrativo (`montar.py`, transcripción del corte); B09 voz y mezcla (`master_voz.py`, `sfx_kit.py`, `mezclar.py`); B10 render del candidato con la composición `Montaje` (frases clave, encuadres, gráficos y efectos vienen en el plan: lo que v2 reparte en §18-§20); B11 revisión del candidato y parada de Pablo; B12 entrega (render final, QA técnico, reporte); B13 portada y paquete de publicación (opcional). En A-003, donde dice B13 léase B12 y donde dice B14 léase B13.

### Método de construcción

**A-004** (2026-09-30, Claude; Pablo sugirió PBT-IA) — Construcción híbrida:
- Código (herramientas deterministas: medir, extraer, transcribir, compilar planes, validar; y el proyecto Remotion: Style System y componentes): ciclos PBT-IA. Programador: Claude Code con `claude-deep`, según `~/.claude/PBT-IA-AUTO.md` ("el Programador es siempre claude-deep, nunca claude a secas"). El Director opera el ciclo sin usar a Pablo de mensajero. Detalle: `_construccion/PROGRAMADOR.md`.
- Etapas de juicio (analizar un estilo, decidir la edición, revisar un render): se corren de verdad sobre el caso piloto y lo que funciona se escribe en el CONTEXT.md de la etapa. Un test unitario no valida un juicio; el caso piloto sí.
- Motivo: en el plan Pro los límites son compartidos entre Claude y Claude Code (support.claude.com, artículo 11145838, verificado 2026-09-30). Si el código lo escribe Opus o `claude` a secas, se gasta el mismo cupo; con `claude-deep` el código no gasta cupo de Claude y el Director solo escribe contratos y verifica.

**A-005** (2026-09-30, Claude) — Adaptación de PBT-IA a este ICM:
- Feature flag = ruta en CLAUDE.md: una etapa o herramienta nueva no se agrega a "Rutas del agente editor" hasta quedar documentada. No hay `config/feature-flags.json`.
- La Fase B usa la lista de riesgos de medios de `PROGRAMADOR.md`, no la lista web (hydration, DB).
- Un slice = un contrato autocontenido `_construccion/slices/S-NNN.md`; el programador escribe su resultado en el mismo archivo: `git diff --stat`, salida roja y salida verde de los tests. El diff completo queda en git (el Director lo lee solo si lo necesita).
- Commits: los hace el Director después de verificar con comandos reales, y avisa después (PBT-IA-AUTO). No hay remoto: no hay push.

### Dos cuentas y documentación

**A-006** (2026-09-30, Pablo) — El ICM se construye con dos cuentas de Claude: la cuenta A (la de Pablo) y una cuenta B (segunda cuenta Pro, solo para este ICM) que sigue cuando A agota sus límites de sesión o semanales.
- Todo lo necesario para seguir vive en esta carpeta. Nada depende de la memoria, el Proyecto ni las preferencias de una cuenta.
- Toda sesión arranca con `_construccion/RELEVO.md`: en 3 lecturas sabe dónde está y qué sigue, gastando el mínimo de tokens.
- Cada sesión deja una línea en `_construccion/BITACORA.md`.
- (Claude) La carpeta es un repo git local: cada cosa integrada = un commit; `git log` muestra qué hizo cada sesión.

**A-007** (2026-09-30, Pablo) — REGLA ESTRICTA: comprobado = integrado.
- Apenas una etapa, una herramienta o un hallazgo queda comprobado, se integra al ICM en ese mismo momento, antes de cualquier otra acción.
- Prohibido empezar la etapa siguiente, programar otra cosa o decirle "listo" a Pablo mientras haya algo comprobado sin integrar.
- Dentro de una etapa, cada hallazgo comprobado (un comando que funciona, una medida, un umbral, un error y su arreglo) se escribe en el momento en la sección "Medido" del CONTEXT.md de la etapa, y se actualiza "Ahora" en `ESTADO.md`. Si la sesión se corta por límite, la otra cuenta retoma sin perder nada.
- Integrar una etapa = los 5 pasos de "Cerrar una etapa" en `_construccion/RELEVO.md`, con `python _construccion/verificar.py` en verde.

### Forma de trabajo

**A-008** (2026-09-30, Pablo; preferencias que ya dio para sus ICMs) — Claude decide lo técnico y de producción desde los acuerdos y la evidencia: decide, lo anota aquí y sigue. A Pablo solo le llegan sus paradas (cada etapa define la suya en su CONTEXT.md) y las decisiones de producto o alcance. El ICM lleva reglas generales que sirvan para cualquier video, nunca reglas para un caso o un efecto puntual. Un cambio chico se hace y se entrega rápido. Nada se asume: lo no verificado se declara.

**A-009** (2026-09-30, Claude; mismo criterio que Pablo fijó en icm-remedios-caseros) — Lo que sirva de `icm-remedios-caseros` (WhisperX, PySceneDetect, `edicion.py`, `prosodia.py`, `visual.py`, HyperFrames, motion-broll, el plugin `/watch`, el método de descarga de reels de Facebook) se copia o se instala en este ICM y se vuelve a probar aquí. No hay rutas ni dependencias hacia otros ICMs.

---

### Quién ejecuta el ICM

(A-018 quedó reemplazado por A-025 el 2026-10-03: claude-deep fue el agente con que se probó el ICM, no el único que lo puede ejecutar.)

**A-018** (2026-10-01, Pablo; detalle: Claude) — El ICM lo ejecuta UN SOLO agente: `claude-deep` (Claude Code con DeepSeek, desde PowerShell en la PC de Pablo). Nada de lo que el agente editor tiene que hacer (crear un estilo, editar un video) puede depender de herramientas que ese agente no tiene: Claude Design / Artifacts, el navegador integrado de Claude, Windows-MCP, la VM de Cowork.
- Verificado el 2026-10-01 con `_construccion\probar-agente.ps1` (claude-deep, modelo `deepseek-v4-flash`, headless): ve imágenes con Read (leyó bien el texto de una tarjeta y el color de fondo), busca con WebSearch, lee páginas con WebFetch (también las de Pixabay, con sus descargas), y tiene dos consolas: `PowerShell` (pwsh 7.6.3) y `Bash` (Git Bash).
- Lo que no tiene y cómo se reemplaza: diseño de propuestas → maquetas HTML locales fotografiadas con el Chrome Headless Shell de Remotion (B11); colores y fuentes de una web → HTML/CSS con `Invoke-WebRequest` + captura con el mismo Chrome (A07); bajar un archivo de Pixabay → lo baja Pablo con el botón de la página (Pixabay corta las descargas por script con Cloudflare; B11).

**A-019** (2026-10-01, Pablo; detalle: Claude) — Las propuestas de diseño de gráficos (B11 paso 5, y al crear un estilo) las genera Google Stitch, gratis, por su servidor MCP oficial (`https://stitch.googleapis.com/mcp`). La clave es de Stitch (Stitch → Settings → API Keys), va en `.env` de la raíz del ICM (fuera de git) y nunca se imprime. Una clave de AI Studio / Gemini no sirve para Stitch.
- Verificado el 2026-10-01 con `_construccion\probar-stitch.ps1`: la clave responde, el servidor tiene 15 herramientas (`create_project`, `generate_screen_from_text`, `edit_screens`, `generate_variants`, `get_screen`, `list_screens`, sistemas de diseño...). Una pantalla tarda 34-46 s y trae `htmlCode.downloadUrl` (HTML con Tailwind y Google Fonts por CDN) y `screenshot.downloadUrl` (imagen chica, 341 × 512). El HTML se fotografía bien a 1080 × 1920 con el Chrome de Remotion.
- Calidad medida (ANTES/AHORA del piloto): el primer intento siguió el pedido (columnas, colores, tarjetas, x y check) pero con letra chica y media pantalla vacía; con un segundo pedido con tamaños en px (`edit_screens`) salió grande y gruesa, con dos textos que tocan el borde de su tarjeta. Sirve como punto de partida; el agente revisa la foto y corrige con `edit_screens` antes de mostrarla.

**A-020** (2026-10-01, Pablo; detalle: Claude) — El ICM corre en silencio entre paradas. Pablo da la referencia (URL o archivo) y la carpeta del material, y el próximo mensaje del agente es la primera parada; después sigue en silencio hasta la siguiente, y así. Paradas: A07 (solo con estilo nuevo), B05, B11, el fin (B12) y los bloqueos reales. Lo que el pedido no dice lo decide el agente con los valores por defecto de `CLAUDE.md` (estilo ya hecho con esa referencia, marca de Servicios Digitales PBT, formato reel, el primer bloque del guion sin video, etc.), lo anota en `ejecucion.md` y lo muestra en el "Decidí yo" de la próxima parada. Dentro de un pedido de edición no se programan componentes: lo que falta va a la parada.
- Cómo se abre: `pwsh -NoProfile -File icm.ps1` en la carpeta del ICM. Usa las variables de la función `claude-deep` del perfil (sin copiar la clave) y arranca Claude Code en modo de permisos `auto`, el que Pablo usa con claude-deep (verificado el 2026-10-01 con DeepSeek: los comandos corren sin preguntar y lo prohibido se rechaza). Prohibido por `--disallowedTools` (vale en todo modo): Bash, AskUserQuestion, EnterPlanMode, `Remove-Item`, `git commit`/`push`/`reset`/`checkout`/`clean`/`restore` y borrar proyectos de Stitch; permitido sin clasificador: leer y escribir archivos, web y Stitch; la regla de silencio va en `--append-system-prompt`. En auto, un permiso amplio como `PowerShell(*)` se ignora y cada comando pasa por el clasificador; si bloquea 3 veces seguidas o 20 en total, Claude Code vuelve a preguntar (documentación de Claude Code, permission modes). `-Modo dontAsk` es la alternativa sin clasificador: lo no permitido se rechaza sin preguntar. Va todo por la línea de comandos y no en `.claude/settings.json`, porque las reglas `allow` del proyecto no se aplican hasta aceptar la confianza de la carpeta y nunca en `claude -p`.
**A-021** (2026-10-01, prueba de punta a punta de claude-deep: respondió Claude en el lugar de Pablo; Pablo todavía no lo vio) — Estilo "Servicios Digitales PBT Ali Abdaal" aprobado en A07, con una corrección de Pablo: la gramática del referente (Ali Abdaal, "The 5 Key Principles of Productivity", https://www.youtube.com/watch?v=gtRqbbiWU30) queda tal como salió del análisis, pero el **tratamiento del texto es `tarjetas`**, no texto suelto: letra gruesa y legible en tarjeta sólida con borde y sombra dura, el mismo tratamiento que el estilo "Servicios Digitales PBT" (decisión de Pablo del 2026-10-01 para el otro estilo, reafirmada acá).
- (Claude) Gramática medida en `referencias/ali-abdaal-gtRqbbiWU30/analisis/`: edición muy calmada y sin recursos de montaje — 38 eventos en 636 s (5,38 cambios/min, 10,96 s por cambio, 45 palabras por plano), sin cámara B, sin zoom, sin reencuadre, sin paneles, sin recorte de fondo. El texto es el único recurso: una lista de pasos que se acumula, un rótulo de una línea y una tarjeta a pantalla completa. No hay frases clave ni subtítulos en el referente y no se agregan. No hay música sostenida ni efectos de sonido (0 candidatos por encima del umbral en 630 s).
- (Claude) Id `referencias/ali-abdaal-gtRqbbiWU30`, estilo `estilos/servicios-digitales-pbt-ali-abdaal` (marca copiada de `estilos/servicios-digitales-pbt/marca/`, A-020). `EDITING_STYLE.md` completo en `estilos/servicios-digitales-pbt-ali-abdaal/`.

**A-022** (2026-10-03, Pablo; detalle: Claude) — Estilos en dos ramas, biblioteca combinable y actualización de estilos sin correr el ICM. Cambia A-011: un estilo ya no es una sola carpeta con edición, gráficos y marca.
- (Pablo) Dos ramas. Estilo de edición: cortes, jump cuts, transiciones, efectos de sonido y lo demás del montaje; sale de un video de referencia. Estilo de gráficos: cómo se ven y se mueven los gráficos que el agente genera; se diseña aparte.
- (Pablo) Biblioteca que crece y mejora: para cada video se elige un estilo de edición y un estilo de gráficos, y se combinan libremente.
- (Pablo) Lo más importante: cualquier estilo de las dos ramas se actualiza cuando Pablo quiera (agregar, cambiar, quitar) por una ruta propia, sin ejecutar el ICM completo.
- (Pablo) Todo el ICM lo ejecuta claude-deep (A-018 sigue) y tiene que dar resultado profesional de punta a punta. Además se construye para que cualquier IA lo pueda ejecutar: lo que una etapa necesita está en sus archivos y en comandos, no en skills, plugins ni capacidades propias de un modelo. No se comparan modelos.
- (Pablo) ChatCut: descartado.
- (Claude) Carpetas: `estilos/edicion/<slug>/`, `estilos/graficos/<slug>/` y `marcas/<dueño>/` (la marca deja de copiarse dentro de cada estilo). Lo que une las ramas es un vocabulario único de funciones en `_sistema/`: el estilo de edición dice cuándo va cada función; el de gráficos, cómo se ve. Un estilo de gráficos = sistema de diseño (`DESIGN.md`) + piezas en código, una por función + catálogo renderizado. Cada estilo lleva `CAMBIOS.md` (fecha, qué, por qué). El trabajo creativo se hace al crear o actualizar el estilo; al editar un video el agente usa las piezas.
- (Claude) Detalle, rutas, migración de los dos estilos que hay y orden de trabajo: `_construccion/borradores/PROPUESTA_estilos-dos-ramas.md` (aprobada por Pablo el 2026-10-03, sin la comparación de modelos de su sección 6.2).
- (Claude, 2026-10-03) Motor de las piezas: HyperFrames (HTML + GSAP, Apache-2.0), instalado en `_sistema/hyperframes/`. Los gráficos se renderizan como capa transparente (WebM con alfa) y FFmpeg la pone sobre el video; Remotion (`Montaje`) queda para la edición: persona, encuadre, zoom, luz, fundido. Medido en la PC de Pablo: transparencia real, exacto al cuadro, contenido por variables, sin red al renderizar (`_sistema/hyperframes/CONTEXT.md`). *Los componentes de Remotion salen de las rutas del editor: A-023.*
- Vigencia: hasta que `_construccion/ESTADO.md` diga que la reestructura está hecha, las etapas siguen funcionando con `estilos/<slug>/` (A-011).

**A-023** (2026-10-03, Pablo; detalle: Claude) — Cada gráfico se hace para la idea que apoya; no hay plantillas. Cambia el detalle de A-022 ("al editar un video el agente usa las piezas").
- (Pablo) En los dos videos hechos el agente usó los mismos gráficos, como una plantilla, cambiando solo el texto. Eso no puede ser: el gráfico de cada parte del video se hace específicamente para graficar la idea que la persona está diciendo y ayudar a entenderla rápido.
- (Pablo) Refero Styles (`https://styles.refero.design/`) se usa como fuente de estilos de gráficos. El primer estilo de prueba lo elige Claude.
- (Claude) El estilo de gráficos define solo el look: sistema de diseño (`DESIGN.md`), kit (`kit/base.css`, fuentes, GSAP) y ejemplos que muestran el look aplicado. Los ejemplos no son plantillas: no se copia su composición.
- (Claude) Qué gráfico necesita cada idea se decide con `_sistema/graficos/DECIDIR.md` (de la estructura de la idea a la forma visual, con lo concreto que se dice como contenido, y la prueba del cambio de texto). Cuándo está bien hecho: `_sistema/graficos/REVISAR.md`.
- (Claude) Cada gráfico de un video es un archivo HTML + GSAP escrito para esa idea (`videos/<id>/graficos/compositions/<id>.html`), con sus apariciones ancladas a las palabras; HyperFrames los renderiza juntos como una capa transparente y FFmpeg la pone sobre el video de la persona (`Montaje` con `solo_persona`). Reglas del motor: `_sistema/hyperframes/CONTEXT.md`.
- (Claude) Los 13 componentes de gráficos de Remotion (el look "tarjetas" de los dos primeros videos) salen de las rutas del agente editor. Quedan en `_sistema/remotion/` para reproducir esos dos videos; no se borran.

**A-026** (2026-10-03, Pablo: "¿hay algo escrito en el ICM que lo impida, como un estilo hardcodeado?"; detalle: Claude) — Ninguna regla del ICM fija el look: lo fija el estilo. Corrige el último punto de A-024.
- (Pablo) Pidió un estilo de gráficos como los de un video de referencia (pantallas de producto, fondos con degradado y resplandor) y el agente respondió que tres reglas del ICM lo alejaban: pictogramas obligatorios en G01 y REVISAR, el mínimo de pictogramas en `armar_graficos.py`, y `qa_graficos.py` midiendo contra un fondo liso.
- (Claude) Las tres eran reglas del Director del mismo día, pensadas para un estilo y escritas como generales. Quedan así: con qué se muestra cada cosa (piezas de interfaz, ilustraciones, pictogramas, capturas) lo define la sección 5 del `DESIGN.md` de cada estilo, copiando el recurso de su fuente; los pictogramas son un recurso disponible; el mínimo de pictogramas lo pide el estilo en su `estilo.md` (`pictogramas_min`); los fondos pueden ser cualquier `background` de CSS y los controles miden igual.
- (Claude) Lo que sí es general y sigue: nada entra antes de nombrarse, el texto no se sale de su bloque, lo último que aparece alcanza a leerse, la cara no se tapa, el fondo de un panel cubre hasta arriba.

**A-025** (2026-10-03, Pablo) — El ICM lo ejecuta cualquier agente de IA. Reemplaza a A-018.
- (Pablo) "claude-deep siempre fue simplemente el agente con el que estoy probando el ICM, pero no es obligación usar claude-deep para ejecutar el ICM. Un ICM es para que lo ejecute cualquier agente de IA."
- (Pablo) Un agente al que se le dice "inicia el ICM" tiene que empezar a editar un video, no leer la construcción, ni ofrecer opciones, ni abrir otro agente.
- (Claude) El que ejecuta es el agente que lee `CLAUDE.md`, con sus propias herramientas (consola de PowerShell en la PC del ICM, lectura de archivos e imágenes, web). `CLAUDE.md` dice qué hacer ante "inicia": la ruta de editar un video; si falta la carpeta del material, una sola pregunta. La ruta de construcción (`_construccion/RELEVO.md`) se toma solo si Pablo la pide con esas palabras.
- (Claude) `icm.ps1` queda como lanzador opcional de un agente en particular (Claude Code con DeepSeek). Las etapas no pueden exigir nada que solo tenga un agente.
- (Claude) Lo que A-018 y A-020 decían de `claude-deep` vale como historia de las pruebas; el modo de ejecución en silencio entre paradas (A-020) sigue, para cualquier agente.

**A-024** (2026-10-03, Pablo: las nueve notas de la cuarta corrida; detalle: Claude) — Lo que un gráfico muestra se reconoce, se lee y llega a tiempo.
- (Pablo) Notas sobre `videos/pbravo-cambio-paradigma-reel-4`: elementos que aparecen tan rápido que nadie alcanza a leerlos; letreros con las letras desbordadas; con la pantalla dividida, una franja blanca arriba sin usar ("ese espacio debe ser usado por completo respetando las guías de seguridad del lienzo"); gráficos que aparecen demasiado pronto, sin contexto todavía, y desconcentran; un dibujo de programador que "no transmite de manera inmediata e inequívoca la idea de un programador".
- (Claude) Nada entra antes de nombrarse: cada golpe declara el `texto` que muestra y `_sistema\herramientas\armar_graficos.py` controla, ya en B06 (`--revisar`), que no entre antes de que se diga. Después del último golpe quedan al menos 1,5 s.
- (Claude) Ninguna letra toca ni pasa el borde de su bloque: `check` se corre en los segundos donde cada gráfico está completo y `_sistema\herramientas\revisar_kit.py --check` trata todo hallazgo de disposición como falla.
- (Claude) Con panel, el fondo del gráfico cubre desde el borde de arriba del lienzo y a todo el ancho; el contenido queda dentro de la zona segura.
- (Claude) Las cosas se dibujan con pictogramas (Phosphor Icons, MIT, en `_sistema/hyperframes/iconos/`), vestidos con las variables de cada estilo; a mano se dibuja lo que los une. Sigue valiendo A-023: qué pictogramas, cómo se componen y cómo se mueven se decide para cada idea; un pictograma es vocabulario, no plantilla. Pablo lo confirma o lo cambia al ver el resultado.

## Historial de cambios

- 2026-09-30 — Creación: A-001 a A-010.
- 2026-09-30 — A-011 repositorio de estilos (precisa A-010), A-012 caso piloto.
- 2026-09-30 — A-013 un ICM para Reel y largo. A-014 transcripción de la referencia antes del análisis visual.
- 2026-09-30 — A-015 la estructura de copy se decide por video (B05), no en el estilo.
- 2026-09-30 — A-016 estilo Servicios Digitales PBT aprobado.
- 2026-10-01 — A-017 orden real del bloque B (B06-B13).
- 2026-10-01 — A-018 el ICM lo ejecuta un solo agente, claude-deep.
- 2026-10-01 — A-019 propuestas de diseño con Google Stitch.
- 2026-10-01 — A-020 el ICM corre en silencio entre paradas (`icm.ps1`).
- 2026-10-01 — A-021 estilo "Servicios Digitales PBT Ali Abdaal" aprobado (tratamiento `tarjetas`).
- 2026-10-03 — A-022 estilos en dos ramas (edición y gráficos), biblioteca combinable y ruta para actualizar estilos (cambia A-011).
- 2026-10-03 — A-023 cada gráfico se hace para su idea (HyperFrames, sin plantillas); Refero Styles como fuente de estilos de gráficos.
- 2026-10-03 — A-024 lo que un gráfico muestra se reconoce, se lee y llega a tiempo (notas de Pablo sobre la cuarta corrida): pictogramas, texto dentro de su bloque, fondo de panel completo, nada entra antes de nombrarse.
- 2026-10-03 — A-025 el ICM lo ejecuta cualquier agente (reemplaza A-018); "inicia" es editar un video; `icm.ps1` es un lanzador opcional.
- 2026-10-03 — A-026 ninguna regla del ICM fija el look (pictogramas y fondo liso dejan de ser obligatorios; los pide cada estilo). Corrige A-024.
