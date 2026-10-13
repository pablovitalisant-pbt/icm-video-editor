# ACUERDOS — Contrato del ICM Video Editor

Fuente de la verdad. Si cualquier otro archivo, prompt o conversación lo contradice, manda este documento.

## Cómo se usa

- Se anota en el momento en que se decide, no al final de la sesión.
- Cada acuerdo lleva ID (A-001, A-002, ...), fecha y quién decidió: Pablo, o alguien por delegación de Pablo (A-008). Dentro de un acuerdo, lo que lleva `(Pablo)` lo dijo Pablo; lo demás es el detalle decidido por delegación.
- Nada se borra. Si un acuerdo cambia, se tacha, se marca "REEMPLAZADO POR A-0XX" y se agrega el nuevo.
- Para consultar: buscar el ID con grep; no hace falta leerlo entero.

---

## Acuerdos vigentes

Los acuerdos A-004, A-005, A-006, A-007 y A-012 no están aquí: solo trataban de cómo se construye el ICM, no de qué hace al ejecutarse (A-032).

### Objetivo

**A-001** (2026-09-30, Pablo) — Se crea el workspace ICM `icm-video-editor` en `C:\Users\pablo\Documents\icm-video-editor`. Un agente recibe un video de referencia (URL o archivo) y una carpeta de raw footage, y produce un Reel profesional que reproduce el ritmo, feeling, emoción, dinámica, composición, edición visual y diseño sonoro del referente: convierte el análisis del referente en reglas operativas y las aplica al material nuevo.

### Diseño

**A-002** (2026-09-30, Pablo) — El diseño base es el documento `flujo_agente_IA_edicion_reels_v2.md` (v2). No está en esta carpeta y no hace falta para ejecutar: las etapas ya traen lo que tomaron de él. Las marcas `v2 §N` y `v2 paso N` que hay en las etapas dicen de qué parte salió cada cosa.
- Verificado el 2026-09-30 con un script de comparación: las secciones 1 a 31 de v2 son idénticas en texto a v1 (solo cambia el formato: saltos de línea, guiones, separadores). v2 = v1 completo + secciones 32 a 51 tomadas de Shortify.
- Si v2 se contradice consigo mismo, mandan los pasos detallados (§4 a §45) sobre los resúmenes (§46 arquitectura, §48 flujo maestro, §49 responsabilidades). Esos resúmenes omiten piezas que siguen vigentes: crear el proyecto Remotion (paso 35), el render final (paso 61), `final-report.md` (paso 62), HyperFrames y FFmpeg en el diagrama de §46 y "cómo reproducir el patrón del referente" en §49.

**A-003** (2026-09-30, por delegación de Pablo) — Complementos al flujo: piezas propuestas en `primera-conversacion.md` que Pablo aceptó ("no dejes NADA afuera") y que quedaron fuera de v1 y de v2. Cada una está integrada en su etapa (las marcas `C-N` de las etapas remiten a esta lista):
- C-1 Análisis técnico de la referencia: medir también la sonoridad (loudness). → A02
- C-2 Ingesta: identificador único por referencia y por Reel. → A01, B01
- C-3 Análisis narrativo: también setup, cambio de ritmo, duración de cada sección, densidad de información y patrón de retención. No se copia el contenido del referente: se extrae su gramática narrativa. → A06
- C-4 `EDITING_STYLE.md` suma secciones propias para: texto en pantalla (distinto de captions), B-roll, color, composición, zoom/punch-in, y "qué NO hacer". → A07
- C-5 El raw puede traer varias cámaras, varias tomas, clips repetidos y audio grabado aparte: se sincronizan cámaras y audio externo antes de transcribir. → B01
- C-6 Render final: 9:16 y metadata explícitos. La validación final revisa también captions, sincronización y volumen. → B13
- C-7 Roles que faltaban en §46: Transcript Analyst (→ A03, B02) y Graphics Planner (→ B06).
- C-8 Queda previsto, opcional y sin construir hasta que Pablo lo pida, un calendario de publicación (`CONTENT_CALENDAR.md`) después del paquete de publicación. → B14
- C-9 Cold read: revisar también si hay números sin fuente. → B05

**A-010** (2026-09-30, por delegación de Pablo) — Arquitectura (plan; se ajusta al construir cada etapa). *Bloques A y B: precisados por A-011.*
- Un solo agente recorre etapas numeradas; los roles de §46 son etapas, no agentes separados. Una etapa puede delegar en un subagente solo si su CONTEXT.md lo dice.
- Bloque A "aprender un estilo": una vez por referencia; produce un estilo reutilizable en `estilos/<id>/` (v2 §31: EDITING_STYLE.md es reutilizable para varios Reels).
- Bloque B "editar un video": una vez por video, usando un estilo; trabaja en `videos/<id>/` (A-013).
- Motor: Remotion como núcleo de composición, FFmpeg para operaciones de bajo nivel, HyperFrames como complemento de motion graphics (v2 §2, §49). Licencia de Remotion: gratis para individuos, también en uso comercial, y para equipos de hasta 3 personas (remotion.dev/docs/license/faq, verificado 2026-09-30).

**A-011** (2026-09-30, Pablo) — Repositorio de estilos. *Un estilo = una carpeta con todo: cambiado por A-022 (dos ramas y marca aparte), en vigor desde el 2026-10-03.* Cambia el flujo de v2, que analizaba una referencia por cada Reel:
- Un estilo se extrae UNA vez desde un video de referencia (edición, gráficos, sonido, todo) y queda guardado como plantilla. Para editar un Reel se elige un estilo por su nombre; no se analiza ninguna referencia por Reel.
- Cada estilo tiene un nombre personalizado. Con clientes, cada cliente tiene su estilo identificable.
- Un estilo = gramática de edición (sale de la referencia) + identidad de marca (colores, tipografías, logo: salen de la marca del dueño del estilo, no de la referencia).
- Carpetas: `referencias/<id>/` guarda el video de referencia y su análisis (A01-A06), reutilizable por varios estilos. `estilos/<slug-del-nombre>/` guarda el estilo: `estilo.md` (nombre, dueño, referencia de origen), `EDITING_STYLE.md`, la marca, el Style System y `GRAPHICS_GUIDE.md` (A07-A08). Estilo nuevo para un cliente con la misma gramática = copiar la carpeta del estilo y cambiar la marca (sin volver a analizar la referencia).
- El bloque B recibe el nombre del estilo. La comparación contra la referencia (v2 §24) se hace contra el análisis guardado en `referencias/<id>/`: se compara la gramática (ritmo, cortes, movimientos, sonido); los colores y tipografías se comparan contra la marca.

**A-013** (2026-09-30, Pablo) — Un solo ICM edita los dos formatos: Reel (vertical) y contenido largo (long form). Para el piloto se construye primero el Reel.
- El formato es un dato del pedido de edición ("edita este raw con el estilo X, formato reel|largo"). Cada formato tiene su perfil en `_sistema/formatos/<formato>.md`: relación de aspecto y resolución, zonas seguras, duración máxima, ritmo esperado, reglas de gancho, tamaño de captions y entregables (portada en Reel; miniatura y capítulos en largo). Las etapas que dependen del formato leen ese perfil; la cadena de etapas es la misma.
- Un estilo guarda la gramática una vez y agrega una sección por formato solo donde la regla cambia.
- La carpeta de trabajo del bloque B es `videos/<id>/` (no `reels/`). Nada se escribe con 9:16 fijo fuera del perfil `reel`.
- El largo se procesa por tramos (capítulos) donde mirar cuadro por cuadro no es viable. El perfil `largo` se construye cuando el Reel funcione de punta a punta.

**A-014** (2026-09-30, por delegación de Pablo) — La transcripción de la referencia (v2 paso 21) pasa antes del análisis visual y del de audio: los pasos 7, 8 y 20 piden relacionar cortes, zooms y sonidos con la palabra dicha, y sin tiempos por palabra no se puede. Orden del bloque A: A01 ingesta, A02 técnico, A03 transcripción, A04 visual, A05 audio, A06 narrativo, A07 `EDITING_STYLE.md` + marca, A08 Style System y gráficos.

**A-015** (2026-09-30, Pablo) — La estructura de copy NO es parte del estilo: se decide por cada video (B05), con el material que trae el raw. Motivo (Pablo): un estilo con una estructura fija haría todos los videos iguales sin importar el tema, y el raw casi nunca trae todos los elementos de la estructura del referente.
- Del análisis narrativo de la referencia (A06) pasa al estilo solo lo que sirve para cualquier estructura: cómo se edita cada función narrativa cuando aparece (gancho, prueba, promesa, demostración, CTA, remate, etc.): densidad de cambios, elementos gráficos, efectos y recursos de retención (A07). El orden y las proporciones del referente no pasan al estilo: quedan como un ejemplo en `referencias/<id>/analisis/reference-narrative.json`, que B05 puede consultar, no seguir.
- B05 arma la estructura desde la transcripción del raw: qué funciones hay de verdad en el material, en qué orden sirven mejor al tema y al formato, con cold read y script lock (v2 §14, §37). Si falta algo importante (por ejemplo, un gancho), lo dice y propone opciones con material del raw; no inventa frases (v2 paso 33: sin voz sintética ni grabación nueva salvo que Pablo lo autorice). El guion bloqueado pasa por Pablo antes del montaje.

**A-016** (2026-09-30, Pablo) — Estilo "Servicios Digitales PBT" aprobado tal como quedó en A07: `estilos/servicios-digitales-pbt/EDITING_STYLE.md` y `marca/marca.json` (colores por rol, Archivo Narrow + Hanken Grotesk, rótulo de enlace = botón de la web, reglas de la sección 20 para reel).

**A-017** (2026-10-01, por delegación de Pablo) — Orden real del bloque B después de B05 (precisa A-010): las herramientas resuelven cada aparición en pantalla contra los tiempos del corte real, así que el corte con el audio va al principio de los momentos visuales. B06 momentos visuales (`cortes.py` + `visual-moments.json` anclado a palabras dichas); B07 plan y `EDIT_PLAN.md` (`armar_plan.py`); B08 corte + QA narrativo (`montar.py`, transcripción del corte); B09 voz y mezcla (`master_voz.py`, `sfx_kit.py`, `mezclar.py`); B10 render del candidato con la composición `Montaje` (frases clave, encuadres, gráficos y efectos vienen en el plan: lo que v2 reparte en §18-§20); B11 revisión del candidato y parada de Pablo; B12 entrega (render final, QA técnico, reporte); B13 portada y paquete de publicación (opcional). En A-003, donde dice B13 léase B12 y donde dice B14 léase B13.

### Forma de trabajo

**A-008** (2026-09-30, Pablo; preferencias que ya dio para sus ICMs) — Lo técnico y de producción se decide por delegación de Pablo, desde los acuerdos y la evidencia: se decide, se anota aquí y se sigue. A Pablo solo le llegan sus paradas (cada etapa define la suya en su CONTEXT.md) y las decisiones de producto o alcance. El ICM lleva reglas generales que sirvan para cualquier video, nunca reglas para un caso o un efecto puntual. Un cambio chico se hace y se entrega rápido. Nada se asume: lo no verificado se declara.

**A-009** (2026-09-30, por delegación de Pablo; mismo criterio que Pablo fijó en icm-remedios-caseros) — Lo que sirva de `icm-remedios-caseros` (WhisperX, PySceneDetect, `edicion.py`, `prosodia.py`, `visual.py`, HyperFrames, motion-broll, el plugin `/watch`, el método de descarga de reels de Facebook) se copia o se instala en este ICM y se vuelve a probar aquí. No hay rutas ni dependencias hacia otros ICMs.

---

### Quién ejecuta el ICM

(A-018 quedó reemplazado por A-025 el 2026-10-03 y su texto se resumió por A-028 el 2026-10-04: nombraba al agente con que se probó el ICM.)

~~**A-018** (2026-10-01, Pablo) — El ICM lo ejecuta un solo agente.~~ REEMPLAZADO POR A-025. Lo que sigue valiendo: nada de lo que el agente editor tiene que hacer (crear un estilo, editar un video) puede depender de herramientas que solo tiene un agente.
- Verificado el 2026-10-01 con un agente de prueba sin pantalla: ve imágenes, busca en la web, lee páginas (también las de Pixabay, con sus descargas) y tiene consola de PowerShell (pwsh 7.6.3).
- Lo que no tiene y cómo se reemplaza: diseño de propuestas → maquetas HTML locales fotografiadas con el Chrome Headless Shell de Remotion (B11); colores y fuentes de una web → HTML/CSS con `Invoke-WebRequest` + captura con el mismo Chrome (A07); bajar un archivo de Pixabay → lo baja Pablo con el botón de la página (Pixabay corta las descargas por script con Cloudflare; B11).

**A-019** (2026-10-01, Pablo) — Las propuestas de diseño de gráficos (B11 paso 5, y al crear un estilo) las genera Google Stitch, gratis, por su servidor MCP oficial (`https://stitch.googleapis.com/mcp`). La clave es de Stitch (Stitch → Settings → API Keys), va en `.env` de la raíz del ICM (fuera de git) y nunca se imprime. Una clave de otro servicio del mismo proveedor no sirve para Stitch.
- (2026-10-04: ninguna etapa usa Stitch hoy; los pasos de diseño salieron a U02 con A-022 y A-023.) Verificado el 2026-10-01 con un script de prueba: la clave responde, el servidor tiene 15 herramientas (`create_project`, `generate_screen_from_text`, `edit_screens`, `generate_variants`, `get_screen`, `list_screens`, sistemas de diseño...). Una pantalla tarda 34-46 s y trae `htmlCode.downloadUrl` (HTML con Tailwind y Google Fonts por CDN) y `screenshot.downloadUrl` (imagen chica, 341 × 512). El HTML se fotografía bien a 1080 × 1920 con el Chrome de Remotion.
- Calidad medida (ANTES/AHORA del piloto): el primer intento siguió el pedido (columnas, colores, tarjetas, x y check) pero con letra chica y media pantalla vacía; con un segundo pedido con tamaños en px (`edit_screens`) salió grande y gruesa, con dos textos que tocan el borde de su tarjeta. Sirve como punto de partida; el agente revisa la foto y corrige con `edit_screens` antes de mostrarla.

**A-020** (2026-10-01, Pablo) — El ICM corre en silencio entre paradas. Pablo da la referencia (URL o archivo) y la carpeta del material, y el próximo mensaje del agente es la primera parada; después sigue en silencio hasta la siguiente, y así. Paradas: B05, B11, el fin (B12) y los bloqueos reales (A07 con estilo nuevo fue parada hasta A-027; la de inicio pregunta además por la música: A-030). Lo que el pedido no dice lo decide el agente con los valores por defecto de `CLAUDE.md` (estilo ya hecho con esa referencia, marca de Servicios Digitales PBT, formato reel, el primer bloque del guion sin video, etc.), lo anota en `ejecucion.md` y lo muestra en el "Decidí yo" de la próxima parada. Dentro de un pedido de edición no se programan componentes: lo que falta va a la parada.
- (Quitado por A-028: aquí se describía el lanzador de un agente en particular.) Lo que sigue valiendo para cualquier agente editor: no borra (salvo la limpieza de un video entregado, con su herramienta: A-035), no hace `git commit`, `push`, `reset`, `checkout`, `clean` ni `restore`, no usa el modo plan ni widgets de preguntas, y la regla de silencio es la de `CLAUDE.md`.

**A-021** (2026-10-01, en una prueba de punta a punta: se respondió en lugar de Pablo; Pablo todavía no lo vio) — Estilo "Servicios Digitales PBT Ali Abdaal" aprobado en A07, con una corrección de Pablo: la gramática del referente (Ali Abdaal, "The 5 Key Principles of Productivity", https://www.youtube.com/watch?v=gtRqbbiWU30) queda tal como salió del análisis, pero el **tratamiento del texto es `tarjetas`**, no texto suelto: letra gruesa y legible en tarjeta sólida con borde y sombra dura, el mismo tratamiento que el estilo "Servicios Digitales PBT" (decisión de Pablo del 2026-10-01 para el otro estilo, reafirmada acá).
- Gramática medida en `referencias/ali-abdaal-gtRqbbiWU30/analisis/`: edición muy calmada y sin recursos de montaje — 38 eventos en 636 s (5,38 cambios/min, 10,96 s por cambio, 45 palabras por plano), sin cámara B, sin zoom, sin reencuadre, sin paneles, sin recorte de fondo. El texto es el único recurso: una lista de pasos que se acumula, un rótulo de una línea y una tarjeta a pantalla completa. No hay frases clave ni subtítulos en el referente y no se agregan. No hay música sostenida ni efectos de sonido (0 candidatos por encima del umbral en 630 s).
- Id `referencias/ali-abdaal-gtRqbbiWU30`, estilo `estilos/servicios-digitales-pbt-ali-abdaal` (marca copiada de `estilos/servicios-digitales-pbt/marca/`, A-020). `EDITING_STYLE.md` completo en `estilos/servicios-digitales-pbt-ali-abdaal/`.
- Borrado el 2026-10-05 por pedido de Pablo: ese estilo de edición (`estilos/edicion/servicios-digitales-pbt-ali-abdaal/`) y el video de esa prueba (`videos/pbravo-tres-roles-reel`). Nunca tuvo fecha en `aprobado`. El análisis de la referencia sigue en `referencias/ali-abdaal-gtRqbbiWU30/`.

**A-022** (2026-10-03, Pablo) — Estilos en dos ramas, biblioteca combinable y actualización de estilos sin correr el ICM. Cambia A-011: un estilo ya no es una sola carpeta con edición, gráficos y marca.
- (Pablo) Dos ramas. Estilo de edición: cortes, jump cuts, transiciones, efectos de sonido y lo demás del montaje; sale de un video de referencia. Estilo de gráficos: cómo se ven y se mueven los gráficos que el agente genera; se diseña aparte.
- (Pablo) Biblioteca que crece y mejora: para cada video se elige un estilo de edición y un estilo de gráficos, y se combinan libremente.
- (Pablo) Lo más importante: cualquier estilo de las dos ramas se actualiza cuando Pablo quiera (agregar, cambiar, quitar) por una ruta propia, sin ejecutar el ICM completo.
- (Pablo) Todo el ICM tiene que dar resultado profesional de punta a punta y se construye para que cualquier IA lo pueda ejecutar: lo que una etapa necesita está en sus archivos y en comandos, no en skills, plugins ni capacidades propias de un modelo. No se comparan modelos.
- (Pablo) ChatCut: descartado.
- Carpetas: `estilos/edicion/<slug>/`, `estilos/graficos/<slug>/` y `marcas/<dueño>/` (la marca deja de copiarse dentro de cada estilo). Lo que une las ramas es un vocabulario único de funciones en `_sistema/`: el estilo de edición dice cuándo va cada función; el de gráficos, cómo se ve. Un estilo de gráficos = sistema de diseño (`DESIGN.md`) + piezas en código, una por función + catálogo renderizado. Cada estilo lleva `CAMBIOS.md` (fecha, qué, por qué). El trabajo creativo se hace al crear o actualizar el estilo; al editar un video el agente usa las piezas.
- El detalle (rutas, migración de los dos estilos que había y orden de trabajo) quedó en una propuesta que Pablo aprobó el 2026-10-03, sin su comparación de modelos.
- Motor de las piezas: HyperFrames (HTML + GSAP, Apache-2.0), instalado en `_sistema/hyperframes/`. Los gráficos se renderizan como capa transparente (WebM con alfa) y FFmpeg la pone sobre el video; Remotion (`Montaje`) queda para la edición: persona, encuadre, zoom, luz, fundido. Medido en la PC de Pablo: transparencia real, exacto al cuadro, contenido por variables, sin red al renderizar (`_sistema/hyperframes/CONTEXT.md`). *Los componentes de Remotion salen de las rutas del editor: A-023.*
- Vigencia: en vigor desde el 2026-10-03; las etapas trabajan con `estilos/edicion/`, `estilos/graficos/` y `marcas/`.

**A-023** (2026-10-03, Pablo) — Cada gráfico se hace para la idea que apoya; no hay plantillas. Cambia el detalle de A-022 ("al editar un video el agente usa las piezas").
- (Pablo) En los dos videos hechos el agente usó los mismos gráficos, como una plantilla, cambiando solo el texto. Eso no puede ser: el gráfico de cada parte del video se hace específicamente para graficar la idea que la persona está diciendo y ayudar a entenderla rápido.
- (Pablo) Refero Styles (`https://styles.refero.design/`) se usa como fuente de estilos de gráficos. El primer estilo de prueba se elige por delegación.
- El estilo de gráficos define solo el look: sistema de diseño (`DESIGN.md`), kit (`kit/base.css`, fuentes, GSAP) y ejemplos que muestran el look aplicado. Los ejemplos no son plantillas: no se copia su composición.
- Qué gráfico necesita cada idea se decide con `_sistema/graficos/DECIDIR.md` (de la estructura de la idea a la forma visual, con lo concreto que se dice como contenido, y la prueba del cambio de texto). Cuándo está bien hecho: `_sistema/graficos/REVISAR.md`.
- Cada gráfico de un video es un archivo HTML + GSAP escrito para esa idea (`videos/<id>/graficos/compositions/<id>.html`), con sus apariciones ancladas a las palabras; HyperFrames los renderiza juntos como una capa transparente y FFmpeg la pone sobre el video de la persona (`Montaje` con `solo_persona`). Reglas del motor: `_sistema/hyperframes/CONTEXT.md`.
- Los 13 componentes de gráficos de Remotion (el look "tarjetas" de los dos primeros videos) salen de las rutas del agente editor. Quedan en `_sistema/remotion/` para reproducir esos dos videos; no se borran.

**A-026** (2026-10-03, Pablo: "¿hay algo escrito en el ICM que lo impida, como un estilo hardcodeado?") — Ninguna regla del ICM fija el look: lo fija el estilo. Corrige el último punto de A-024.
- (Pablo) Pidió un estilo de gráficos como los de un video de referencia (pantallas de producto, fondos con degradado y resplandor) y el agente respondió que tres reglas del ICM lo alejaban: pictogramas obligatorios en G01 y REVISAR, el mínimo de pictogramas en `armar_graficos.py`, y `qa_graficos.py` midiendo contra un fondo liso.
- Las tres eran reglas escritas ese mismo día, pensadas para un estilo y redactadas como generales. Quedan así: con qué se muestra cada cosa (piezas de interfaz, ilustraciones, pictogramas, capturas) lo define la sección 5 del `DESIGN.md` de cada estilo, copiando el recurso de su fuente; los pictogramas son un recurso disponible; el mínimo de pictogramas lo pide el estilo en su `estilo.md` (`pictogramas_min`); los fondos pueden ser cualquier `background` de CSS y los controles miden igual.
- Lo que sí es general y sigue: nada entra antes de nombrarse, el texto no se sale de su bloque, lo último que aparece alcanza a leerse, la cara no se tapa, el fondo de un panel cubre hasta arriba.

**A-025** (2026-10-03, Pablo) — El ICM lo ejecuta cualquier agente de IA. Reemplaza a A-018.
- (Pablo) El agente con que se venía probando el ICM era solo eso, el de las pruebas: no es obligación usarlo. "Un ICM es para que lo ejecute cualquier agente de IA."
- (Pablo) Un agente al que se le dice "inicia el ICM" tiene que empezar a editar un video, no leer la construcción, ni ofrecer opciones, ni abrir otro agente.
- El que ejecuta es el agente que lee `CLAUDE.md`, con sus propias herramientas (consola de PowerShell en la PC del ICM, lectura de archivos e imágenes, web). `CONTEXT.md` dice qué hacer ante "inicia": la ruta de editar un video; si falta la carpeta del material, una sola pregunta. (Cambiado por A-032: la construcción ya no está en esta carpeta ni tiene ruta desde aquí.)
- Las etapas no pueden exigir nada que solo tenga un agente. (El lanzador opcional que quedaba salió del ICM: A-028.)
- El modo de ejecución en silencio entre paradas (A-020) sigue, para cualquier agente.

**A-024** (2026-10-03, Pablo: las nueve notas de la cuarta corrida) — Lo que un gráfico muestra se reconoce, se lee y llega a tiempo.
- (Pablo) Notas sobre `videos/pbravo-cambio-paradigma-reel-4`: elementos que aparecen tan rápido que nadie alcanza a leerlos; letreros con las letras desbordadas; con la pantalla dividida, una franja blanca arriba sin usar ("ese espacio debe ser usado por completo respetando las guías de seguridad del lienzo"); gráficos que aparecen demasiado pronto, sin contexto todavía, y desconcentran; un dibujo de programador que "no transmite de manera inmediata e inequívoca la idea de un programador".
- Nada entra antes de nombrarse: cada golpe declara el `texto` que muestra y `_sistema\herramientas\armar_graficos.py` controla, ya en B06 (`--revisar`), que no entre antes de que se diga. Después del último golpe quedan al menos 1,5 s.
- Ninguna letra toca ni pasa el borde de su bloque: `check` se corre en los segundos donde cada gráfico está completo y `_sistema\herramientas\revisar_kit.py --check` trata todo hallazgo de disposición como falla.
- Con panel, el fondo del gráfico cubre desde el borde de arriba del lienzo y a todo el ancho; el contenido queda dentro de la zona segura.
- Las cosas se dibujan con pictogramas (Phosphor Icons, MIT, en `_sistema/hyperframes/iconos/`), vestidos con las variables de cada estilo; a mano se dibuja lo que los une. Sigue valiendo A-023: qué pictogramas, cómo se componen y cómo se mueven se decide para cada idea; un pictograma es vocabulario, no plantilla. Pablo lo confirma o lo cambia al ver el resultado.

### Sin aprobaciones de estilo, sin modelos, sin ventanas; música y sonidos (2026-10-04)

**A-027** (2026-10-04, Pablo) — Crear un estilo no tiene parada: el agente no se detiene a pedir la aprobación del estilo de edición (A07) ni del look de los gráficos (G02). Cambia la lista de paradas de A-020.
- (Pablo) "Que el agente no se detenga a pedir la aprobación del estilo" ni "la aprobación del look de los gráficos".
- En lugar de la parada, cada etapa tiene su chequeo propio (Revisión de A07, A08, G01 y G02). Cuando pasa, el agente fecha `aprobado` en el `estilo.md` del estilo y sigue; esa fecha es la que lo hace elegible.
- Pablo ve el estilo nuevo en la parada de B05 (va en "Mirar" y en "Decidí yo", sin pregunta) y en el candidato de B11, y lo cambia cuando quiera con U01 o U02. Si el pedido era solo crear un estilo, termina con un mensaje `FIN`.
- Siguen como estaban: M01 (marca nueva) y las paradas de U01 y U02 (cuando Pablo pide cambiar un estilo, ve el cambio antes de que quede anotado en `CAMBIOS.md`).

**A-028** (2026-10-04, Pablo) — El ICM no nombra ningún modelo, agente ni programa de IA. Completa A-025.
- (Pablo) "Eliminar todas y cada una de las referencias que existan en el ICM" al agente de las pruebas "o a cualquier otro modelo que esté hardcodeado. El ICM debe ser posible de recorrer de igual manera de punta a punta por cualquier agente de IA."
- En el ICM se habla de un solo rol: el agente editor, que es quien lee `CLAUDE.md` y ejecuta. Es una excepción a "nada se borra": los nombres se quitaron también de los acuerdos anteriores y de las mediciones de las etapas. El texto original está en la historia de git (hasta el commit `1d777cb`).
- Los lanzadores de un agente en particular no son parte del ICM: salieron de esta carpeta.
- Se mantienen los nombres de archivo `CLAUDE.md` y `AGENTS.md`: son los nombres con que los agentes buscan el archivo de entrada, no una instrucción de usar un modelo. `AGENTS.md` apunta a `CLAUDE.md`.
- No se toca lo que se dice dentro de los videos (transcripciones en `videos/`).

**A-029** (2026-10-04, Pablo) — Nada que el ICM lance abre una ventana en la pantalla.
- (Pablo) "Las ventanas de PowerShell que se abren se deben abrir en silencio, o sea que el usuario no vea ventanas raras de terminales abrirse de la nada."
- Medido el 2026-10-04 en la PC de Pablo: el único punto de las etapas y herramientas que lanza un proceso suelto es `_sistema\herramientas\fondo.ps1` (`Invoke-CimMethod Win32_Process Create`), y cada lanzamiento abre una ventana de terminal. El mismo lanzamiento con `ProcessStartupInformation` = `Win32_ProcessStartup` con `ShowWindow = 0` no abre ninguna, tampoco sus hijos (Python → FFmpeg → Node: 0 ventanas nuevas en 5 s).
- Estado: hecho el 2026-10-04 (S-068). `_sistema\herramientas\fondo.ps1` lanza oculto: 0 ventanas nuevas, medido con un comando que llama a Python y a FFmpeg.

**A-030** (2026-10-04, Pablo) — Música: el agente sabe si la referencia la lleva y la mezcla en el video.
- (Pablo) Caso del 2026-10-03: una referencia con música y efectos mezclados; el agente solo distingue voz y resto, y no supo qué era. "Si no hay manera de hacer que el agente sepa si es o no es música, que le pregunte al usuario al principio", en la parada donde se piden el material y la referencia.
- Desde hoy, por declaración: la parada de inicio pregunta si la referencia lleva música; A01 lo guarda (`musica_declarada` en `ingesta.json`) y A05 lo usa para separar la música (lo sostenido) de los efectos (lo suelto). Lo que dijo Pablo manda sobre lo que se ve en el espectrograma.
- Estado: hecho el 2026-10-04. A05 mide la música con `musica.py` (S-070) y la cruza con lo que dijo Pablo; A07 y A08 la llevan al estilo (`EDITING_STYLE.md` §10, `audio.musica`); B09 elige la pista y la mezcla con `mezclar.py --musica` (S-071); B05 le dice a Pablo qué pista se va a usar o que no hay ninguna, y B12 lo deja en el reporte.
- De dónde sale la pista, en este orden: la que trae el material del video (`musica:` en `video.md`), una de `sonidos/musica/pistas.json`, o ninguna (el video sale sin música y se avisa). La biblioteca de música empieza vacía: las pistas las elige Pablo (U01).
- La música del referente no se usa (es de otro): el estilo guarda cómo se usa (si hay, a qué nivel, dónde entra y sale); la pista sale de la biblioteca de sonidos (A-031) o de la carpeta del material.

**A-031** (2026-10-04, Pablo) — La biblioteca de sonidos es global: cualquier video usa cualquier sonido. Cambia A-022 en lo que toca a `estilos/edicion/<slug>/sonidos/`.
- (Pablo) "Que la biblioteca de efectos de sonido sea global, es decir, que cualquier estilo de video pueda usar los sonidos de cualquier otro estilo. Los sfx son para el video que lo necesite."
- Una sola carpeta `sonidos/` en la raíz (`efectos/` y `musica/`) con su catálogo. Los estilos de edición dejan de tener sonidos propios y guardan solo cuándo va cada sonido y a qué nivel (`EDITING_STYLE.md` §9, `audio.sfx.niveles_db`).
- Medido el 2026-10-04: los tres kits comparten 5 de sus 7 sonidos byte a byte; `ping` y `whoosh` tienen dos versiones (sintetizada y de archivo) y un estilo sumó 8 sonidos de archivo con un script propio porque `sfx_kit.py` solo acepta sus 7 nombres.
- Estado: hecho el 2026-10-04 (S-069 y la migración). La biblioteca es `sonidos/` (`sonidos/CONTEXT.md`): 15 efectos y un catálogo de música, vacío todavía. A08, B06, B09 y U01 trabajan con ella; los estilos ya no tienen carpeta `sonidos/`.
- `ping` y `whoosh` de la biblioteca son los de archivo que eligió Pablo el 2026-10-01 (los que usaban dos de los tres estilos y todos los videos hechos con ellos); las versiones sintetizadas, que Pablo había pedido cambiar, no quedaron. El tercer estilo usaba el `whoosh` sintetizado: ahora usa el de la biblioteca.

### Este workspace solo ejecuta (2026-10-04)

**A-032** (2026-10-04, Pablo) — La construcción del ICM está separada de su ejecución. Cambia A-025 y A-028 en lo que decían de la construcción.
- (Pablo) "¿Por qué está mezclada la construcción del ICM con el workflow propiamente tal del ICM? Eso generó ayer que el agente no supiera si tenía que hacer un video o construir el ICM." "Separa la construcción de la ejecución de este ICM."
- Esta carpeta es solo el workspace que se ejecuta: editar un video, crear un estilo, actualizar un estilo. Cómo se construye, se prueba o se cambia el ICM (método, estado, contratos de código, fuentes del diseño) no es parte de este workspace y no está en esta carpeta.
- Ningún archivo de esta carpeta apunta hacia la construcción ni nombra sus roles. Aquí hay un solo rol: el agente editor.
- La entrada son dos archivos, como pide el método ICM: `CLAUDE.md` (dónde estás y las reglas que valen siempre) y `CONTEXT.md` (qué ruta seguir para cada pedido y dónde está cada cosa).
- Si desde aquí se le pide a un agente cambiar el ICM mismo (sus etapas, herramientas o reglas), no lo hace: lo dice y para (`CONTEXT.md`, "Rutas del agente editor"). Cambiar un estilo sí es de aquí (U01, U02).
- Salieron de este archivo los acuerdos que solo trataban de cómo se construye: A-004, A-005, A-006, A-007 y A-012.
- Queda dentro, porque va junto al código que prueba: los tests de las herramientas (`_sistema/herramientas/tests/`, `_sistema/remotion/tests/`). Ninguna etapa los usa.

### Gráficos en movimiento (2026-10-04)

**A-033** (2026-10-04, Pablo) — Los gráficos se revisan en movimiento, se critican en vueltas con nota y se animan con resortes.
- (Pablo) "Si bien hemos mejorado muchísimo, todavía estamos lejos de alcanzar la excelencia en el diseño de las animaciones." "Todas y cada una de las cosas que nos sirven de ese repositorio [...] las pasadas [de crítica] y la mejora en todo el resto de cosas sí las vamos a implementar."
- Fuente: un kit público para hacer videos de producto en código, con su video explicativo, que Pablo dejó en su carpeta de descargas el 2026-10-03. Se toman las ideas; su código no se copia (no declara licencia).
- Medido el 2026-10-04 sobre el mejor candidato que había (60 s, 8 gráficos, 22 golpes): los gráficos se revisaban en cuadros sueltos de su pose final y nadie miraba el movimiento; dos golpes se leían 0,25 y 0,5 s tarde sin que ningún control lo marcara; todo quedaba quieto entre golpes; las entradas de base del esqueleto eran fundidos.
- Se adopta:
  1. Ver el movimiento: tiras de 12 cuadros seguidos por golpe y en los momentos más rápidos, y números (cuándo se lee cada golpe, cómo entra, cuánto queda quieto): `movimiento.py`.
  2. Crítica en vueltas (etapa B10c): ocho notas de 1 a 10 con evidencia, topes automáticos, los tres peores problemas corregidos por vuelta, tres vueltas como mínimo y cinco como máximo: `_sistema/graficos/CRITICA.md` y `critica.py`.
  3. Resortes en lugar de curvas a ojo, con una dureza por tipo de elemento: `resortes.js`.
  4. Una entrada o una salida nunca es solo opacidad; hay un vocabulario de maneras de entrar, de salir y de quedarse en pantalla.
  5. Cada golpe se lee en su palabra (hasta 0,15 s después de su segundo).
  6. Profundidad sin brillo y una lista de lugares comunes que no se usan (`_sistema/graficos/REVISAR.md` 13 a 16).
  7. El sonido que sube hacia un momento llega a su punto más fuerte en el golpe, no empieza en él.
  8. Desenfoque de movimiento en el render final de la capa de gráficos: `desenfoque.py`.
  9. Antes del render se controla lo que hace que un cuadro dependa del anterior.
- No se adopta, y por qué: su motor de render (el de aquí ya es exacto al cuadro); la música sintetizada sobre una grilla de compases y la voz generada (aquí manda la voz grabada de la persona); la captura de la marca desde un sitio web (aquí la marca es M01); el crítico como otro agente (A-025: un solo agente; lo reemplaza una etapa que juzga solo lo que se ve, sin abrir el código). Esto último cambió el mismo día: A-034.
- Estado: hecho el 2026-10-04 (S-073 a S-082), cada pieza probada con material real: `movimiento.py`, `critica.py`, `resortes.js`, el esqueleto con movimiento de `armar_graficos.py`, el control `prohibido` de `revisar_kit.py`, `pico_en_golpe` en `sfx_kit.py` y `mezclar.py`, la demo `t8`, `desenfoque.py` y `capa_final.py`; la etapa B10c, `CRITICA.md`, `REVISAR.md` 13 a 16, las reglas 15 a 17 del motor, G01 y G02, y el `DESIGN.md` §7 de los dos estilos de gráficos.
- Lo que cambió respecto de la fuente: el desenfoque se renderiza gráfico por gráfico (el motor no puede con un reel entero a 240 cuadros por segundo: pide 119 GB de disco temporal). Desde el 2026-10-05, con 16 subcuadros por cuadro en lugar de 8 (S-089, S-091: el gráfico se renderiza a la mitad de velocidad y en MOV): una entrada muy rápida deja una estela y no contornos separados. (El crítico como etapa del mismo agente duró una corrida: A-034.)
- Comprobado el 2026-10-04: la etapa B10c entera con un agente sobre un video (78 min, 4 vueltas; de ahí salieron S-083, S-084 y A-034), y los ejemplos y el catálogo de los dos estilos de gráficos rehechos con U02 (Pablo todavía no vio esos catálogos).

**A-034** (2026-10-04, Pablo) — En la crítica de los gráficos (B10c) la nota la pone un lector de contexto limpio, no quien los corrige. Cambia A-033 en eso.
- (Pablo) "Sí, que en B10c la nota la ponga un lector de contexto limpio."
- Medido el 2026-10-04 en la primera corrida de B10c: sobre la última vuelta de un video, con las mismas imágenes y el mismo `CRITICA.md`, el agente que había corregido los gráficos puso idea 8, legibilidad 9, movimiento 9, ritmo 8, look 9, sincronía 9, composición 8 y terminación 8; un lector que no los había hecho puso 6, 6, 7, 7, 7, 8, 7 y 7, y nombró fallas de la lista que se ven en las imágenes y que el otro no anotó. Los topes que comprueba la herramienta se cumplían; los que dependen de mirar, no.
- Qué es el lector: una tarea o un subagente que abre el agente que ejecuta la etapa, con el contexto limpio; lee su contrato (`etapas/B10c_critica/LECTOR.md`), las imágenes y los números de la vuelta, y escribe sus notas en `r<N>/lector.json`. No edita ni corrige. Las notas no se tocan a mano: los topes los aplica `critica.py`.
- Con A-025 (cualquier agente ejecuta el ICM): si el programa del agente no puede abrir un lector aparte, la etapa no se bloquea; el mismo agente sigue `LECTOR.md`, lo deja dicho (`"quien": "mismo"`) y Pablo lo ve en la parada de B11.
- No cambia: un solo agente ejecuta y corrige; el lector no es otro agente editor.
- Estado: contratos escritos el 2026-10-04 (`CRITICA.md`, `LECTOR.md`, B10c, B11). `critica.py` lee la forma nueva (S-085, 19 tests). Probado el lector solo, con su contrato y el pedido de la etapa, sobre la última vuelta de un video: 3 min 42 s, dejó `lector.json` bien formado y las notas que valen fueron idea 6, legibilidad 6, movimiento 6, ritmo 8, look 6, sincronía 9, composición 6 y terminación 8 (cinco fallas vistas). Comprobada la etapa entera el 2026-10-04 con un agente y un lector abierto por vuelta (122 min, 5 vueltas, `TOPE` con ritmo 7 y lo demás en 8 o más; detalle en el "Medido" de B10c). Límite: dos lectores no ven lo mismo sobre las mismas imágenes.
**A-035** (2026-10-05, Pablo) — Un video entregado y aprobado se limpia: se borran sus archivos intermedios pesados, que las etapas pueden volver a generar. Cambia A-020 en eso ("no borra").
- (Pablo) "¿Es posible que una vez terminado un video y que haya sido aprobado, se eliminen los archivos que se hayan usado para hacer el video pero que ya no se estén usando? Me parece que estamos almacenando gigas y gigas de información que se está comiendo rápido el espacio libre en el disco duro."
- Medido el 2026-10-05: un reel de 60 s ocupa entre 0,6 y 0,75 GB en `videos/<id>/`; unos 0,56 GB son los cortes, la mezcla, los renders, la copia pública del render, la capa de gráficos y las imágenes de la crítica. Lo que no se vuelve a generar (el `FINAL.mp4`, el reporte, el plan, los textos, el código de los gráficos) pesa entre 0,1 y 0,2 GB.
- Qué se borra y qué no lo decide una sola herramienta (`_sistema/herramientas/limpiar_video.py`), y solo en un video con `final/FINAL.mp4`, su reporte y su QA en verde. El agente sigue sin borrar nada a mano (A-020).
- Cuándo: solo cuando Pablo lo pide para ese video (etapa B14). Nunca sola al terminar B12.
- Queda anotado qué se borró (`videos/<id>/limpieza.json`). Cambiar después un video limpiado obliga a regenerar desde el material original, que vive fuera de esta carpeta: si ese material ya no está, el video se queda como está en su `FINAL.mp4`.
- Estado: hecho el 2026-10-05 (S-092, etapa B14). Probado sobre una copia de un video entregado: 215 archivos y 671 MB borrados de 768, con `FINAL.mp4` igual byte a byte; y un agente nuevo, con el pedido de seguir ese video ya limpiado, volvió a tener su candidato desde el material original en 44 min, sin preguntas (mismos 59,90 s y 1.797 cuadros, misma sonoridad, parecido de imagen 0,996 con el candidato de antes).

### Revisión de los gráficos (2026-10-07)

**A-036** (2026-10-07, Pablo) — La revisión del candidato es una autoevaluación con tope de 3 pasadas; se acaban las vueltas con nota. Cambia A-033 punto 2 y A-034.
- (Pablo) "Ese sistema de vueltas y revisiones está MALO." Pidió reemplazar el sistema de correcciones por el de un kit público de edición de video (licencia MIT): su paso de autoevaluación, y nada más. "La idea es que el ICM no se tarde más de 1 hora en completarse de punta a punta."
- Medido el 2026-10-07 en un reel de 55,6 s con 8 gráficos: la corrida entera tardó 4 h 49 min hasta la parada de B11; las vueltas de B10c, 3 h 18 min (cinco vueltas, cerró por tope, con la nota de `idea` en 6 las cinco porque la crítica pedía algo que el material no tiene); B01 a B10, unos 34 min.
- Se adopta, como en la fuente: (1) se mira el video renderizado, no el código, en cada borde (cada corte del montaje y la entrada y la salida de cada gráfico), ±1,5 s, con una imagen que junta tira de cuadros, onda del audio y palabras; además los primeros 2 s, los últimos 2 s y tres puntos del medio. (2) En cada borde, fallas de sí o no: salto o destello, pico en la onda, algo tapado por un gráfico, un gráfico desfasado o con cuadros que no son; en las muestras: color parejo, texto legible, coherencia. (3) Se mide, no se supone: duración contra la esperada, sonoridad integrada, pico verdadero y nivel de cada tramo. (4) Un crítico aparte, una sola vez, en la primera pasada: un veredicto y los problemas ordenados del peor al menos malo, con segundo, evidencia y arreglo; se arreglan los cinco primeros. (5) Si algo falla: arreglar, volver a renderizar, volver a evaluar. Máximo 3 pasadas; lo que quede no se sigue intentando: va a Pablo en la parada de B11.
- Sale: las ocho notas de 1 a 10, las veinte fallas con tope, el mínimo de tres vueltas, el lector en cada vuelta y la medición del movimiento por vuelta. Lo de gusto (si el gráfico explica bien la idea) lo decide Pablo en B11.
- Estado: hecho el 2026-10-07 (S-096 a S-099): `vista_tiempo.py`, `autoeval.py` (`--pasada` y `--veredicto`), `CRITICA.md`, el crítico (`etapas/B10c_critica/LECTOR.md`), B10c, B11 y la limpieza de B14. `critica.py` y la medición por vuelta de `movimiento.py` quedan sin uso en B10c.

### Reencuadre del material apaisado (2026-10-07)

**A-037** (2026-10-07, Pablo) — El material apaisado se pasa a vertical toma por toma, siguiendo a la persona; con dos o tres personas en cuadro se encuadra a quien habla y, si no se sabe quién habla, se apilan.
- (Pablo) Que el agente pueda recortar bien un video cuando aparecen distintas personas en distintas tomas del material. De las dos maneras propuestas para los planos de dos o tres personas eligió "recorte a quien habla, con caída al apilado".
- Medido el 2026-10-07 en un testimonio apaisado de 1920 × 1080 con planos de una y de dos personas: el ICM no tenía cómo pasarlo a vertical (`rostro.py` guarda la cara más grande y una mediana para todo el video; `Montaje` solo escala y mueve en Y); la persona quedó en una banda de 463 px abajo, con las cabezas cortadas. Una revisión hecha por otro programa sobre el mismo material, con una sola X fija por persona para todo el video, dejó gente fuera del cuadro y no pudo con el plano de dos.
- Quién habla, medido ese día sobre tres tramos de ese material (10 cuadros por segundo, apertura de la mandíbula de cada cara): el que más mueve la boca de un cuadro al siguiente ganó 8 de 8, 6 de 8 y 6 de 7 ventanas de 1 s, y en los tres tramos el ganador fue quien hablaba. La apertura de los labios sola, o comparada con la onda de la voz, se equivoca cuando quien escucha sonríe.
- Se adopta: (1) en B03 una herramienta mide, en cada toma (cada unidad del habla partida en los cortes de plano del material), cuántas personas hay, dónde está cada una cuadro a cuadro y quién mueve la boca; propone el encuadre de cada toma: una persona → esa; dos o tres → quien habla si gana dos tercios de las ventanas de 1 s, si no, apiladas; nadie → el cuadro entero sobre un fondo desenfocado. Deja una hoja con las ventanas dibujadas; el agente la mira y puede cambiar el encuadre de una toma en el archivo. (2) En B08 otra herramienta hornea el corte vertical con esos encuadres: la ventana queda quieta si la persona cabe en ella y la sigue suavemente si no; lo que se sale se avisa. (3) Si el material ya es vertical, nada de esto corre.
- Estado: hecho el 2026-10-07 (S-100 a S-103): `encuadres.py` en B03, `reencuadre.py` en B08. Probado sobre ese testimonio: 42 tomas, quien habla encuadrado en 28, las dos personas apiladas en 5; el vertical de 55,6 s en 31 s de render, con las caras enteras.

### Motor de gráficos nuevo (2026-10-08)

**A-039** (2026-10-08, Pablo) — Los gráficos de un video son un solo programa que dibuja cada cuadro final, persona incluida; quien los hace decide cómo se ven, y cada gráfico está para que se entienda mejor lo que se dice. Reemplaza el motor de A-022/A-023 (HyperFrames, un archivo por gráfico, kit y esqueleto) y lo que A-024, A-026 y A-033 decían de él; A-036 (autoevaluación) sigue.
- (Pablo) "Todo el motor de gráficos hay que hacerlo desde cero", a partir del método de un curso público de motion design hecho con código. Con libertad para usar toda la pantalla, encima del cuerpo, dividirla en dos o cualquier otra forma creativa que aporte. Los motion graphics no son un adorno: simplifican, muestran lo invisible, refuerzan el guion, dan estructura, identifican a quien habla y elevan la marca (`_sistema/graficos/FUNCIONES.md`); "las animaciones están puestas a la fuerza porque no aportan al entendimiento de la idea" fue su juicio de una prueba. Look: "liquid glass morphism" desde una imagen suya. Sigue la meta de menos de 1 hora de punta a punta.
- Medido el 2026-10-08 con cuatro pruebas sobre los primeros 23,4 s de un testimonio: el método da en 6 a 11 minutos y por centavos un tratamiento que cambia de composición entre momentos y explica (contexto de quién habla, la relación entre las dos personas, un proceso en el tiempo) cuando el encargo exige la función de cada gráfico, una referencia del look, un plan antes del código y crítica sobre cuadros fijos. Sin la referencia y con los textos dados, salían rótulos.
- Se adopta: el motor `_sistema/motor/` (`anima.mjs`: resortes de forma cerrada; `render.mjs`: el programa recibe el cuadro de la persona de cada segundo y dibuja el cuadro final; hojas de cuadros sueltos sin render completo). B06 decide qué ideas llevan gráfico, su función y sus golpes, sin forma ni texto (`momentos_graficos.py`); B10b decide y escribe el tratamiento con `_sistema/graficos/DIRIGIR.md` y el estilo (`guia.md` + `referencia/`); B10c revisa el candidato (A-036) y vuelve a renderizar con el motor. Sale el desenfoque de movimiento final (A-033 punto 8) y los controles del motor anterior.
- Los estilos de gráficos dicen `motor: seek`; los del motor anterior quedan para los videos ya hechos. El estilo de edición sigue mandando cuándo va un gráfico (B06, A-022).
- Estado: hecho el 2026-10-08 (S-104 a S-109; etapas B06, B10b, B10c, B11, B14, G01, G02, U02; estilo `liquid-glass`). Falta una corrida de punta a punta con un agente nuevo.

**A-040** (2026-10-08, Pablo) — Los estilos se crean aparte de la edición, con nombre propio, desde una o más referencias, y se pueden ampliar después. Editar un video usa estilos que ya están listos.
- (Pablo) Un creador de estilos de edición y otro de estilos de gráficos, los dos con más de una referencia; un estilo se puede ampliar días después con otra referencia; al iniciar, el agente pregunta los estilos y muestra la lista de nombres disponibles; así cada edición encuentra los estilos listos y no los crea en el momento. Meta: que lo editado con un estilo quede igual o mejor que sus referencias.
- Se adopta: la lista sale de `estilos.py --lista` (inicio de `CONTEXT.md`); el estilo de edición junta las medidas de todas sus referencias en `medidas.json` (`juntar.py`): lo común es regla, lo que varía es rango, lo que se contradice se decide por mayoría y queda escrito (§21 de `EDITING_STYLE.md`). El de gráficos nombra en `guia.md` de qué fuente sale cada punto. Los cambios que pide Pablo (U01, U02) viven en `ajustes.md` y se vuelven a aplicar al ampliar. `estilos.py --estado` dice qué etapa sigue.
- Control de fidelidad en B10c: el candidato se mide con las mismas definiciones que las referencias y se compara con sus rangos (`fidelidad.py`). Lo que el material no permite (b-roll que no existe, otra cámara) no se intenta; generar b-roll queda para más adelante (Pablo).
- Medido el 2026-10-08: las medidas que dejan las herramientas tienen la misma forma en todas las referencias; los JSON escritos a mano en A04-A06 no (por eso `juntar.py` lee solo las primeras). Ver el inventario de lo que se mide y se ejecuta: falta ejecutar subtítulos palabra por palabra, color del video, más de un zoom, otras transiciones, movimiento de cámara y cambios de velocidad.
- Estado: hecho el 2026-10-08 (S-110 a S-113; inicio de `CONTEXT.md`, `CLAUDE.md`, A01, A07, A08, U01, G01, G02, U02, B01, B10c). Falta crear un estilo con varias referencias de punta a punta con un agente nuevo.

**A-041** (2026-10-08, Pablo) — Lo que el ICM medía pero no ejecutaba se ejecuta: subtítulos palabra por palabra, color del video, varios zooms, movimientos de cámara, más transiciones, velocidad del habla y pausas según el estilo.
- (Pablo) "subtítulos palabra por palabra, color del video, más de un zoom, otras transiciones, movimiento de cámara, cambios de velocidad y pausas según el estilo."
- Se adopta: cada cosa cierra el ciclo medir → estilo → ejecutar → fidelidad. Subtítulos: el estilo de edición dice cómo son (`formatos.<formato>.subtitulos`), `subtitulos.py` arma los bloques y el motor los dibuja con `_sistema/motor/subtitulos.mjs` donde la composición de cada momento los deja. Color: `color.py` mide la imagen de la persona (A02), el estilo guarda el objetivo (`color`) y B08 lleva el corte a ese color. Velocidad y pausas: el estilo guarda `montaje` (de las medidas de las referencias) y B06 corta y acelera con `cortes.py` (el montaje de B08 aplica el mismo factor, con el tono intacto). Zooms, cámara y transiciones: B06 los pide en `visual-moments.json` y `Montaje` los dibuja (`Movimiento.tsx`, `Transicion.tsx`); A04 clasifica las transiciones de cada referencia.
- Medido el 2026-10-08 sobre ortodoncia con el estilo de Jack Roberts: el habla se acelera ×1,15 (2,85 → 3,28 palabras/s; el tope es 1,15); el color llega al objetivo en luma, contraste, saturación y temperatura en 9 s; los subtítulos se dibujan con la letra y la caja del estilo.
- Estado: hecho el 2026-10-08 (S-114 a S-123). Falta medir los subtítulos de una referencia con lectura de texto (hoy A07 los describe mirando) y una corrida de punta a punta.
**A-042** (2026-10-08, Pablo) — Los estilos son del ICM, no de la marca de un cliente: el ICM los ofrece para que cualquier usuario obtenga buenos resultados de forma fácil y rápida. Van a git.
- (Pablo) "Los estilos sí deben entrar en git. Ya no son estilos de marca del cliente, ahora son estilos que el ICM ofrece para que los usuarios obtengan excelentes resultados de manera fácil y rápida."
- Se adopta: `estilos/` entero va a git, con las imágenes de referencia y la muestra de los estilos de gráficos (`.gitignore`); también van los análisis de texto de las referencias de cada estilo (`referencias/<id>/ingesta.json` y `analisis/`), porque con ellos se vuelve a juntar un estilo al ampliarlo. Los videos y audios de las referencias siguen fuera (se vuelven a bajar con A01).
- Estado: hecho el 2026-10-08 para lo que hay en git. Pendiente de decidir: qué cambia en los estilos (hoy llevan `dueño` y `marca`) ahora que no son de un cliente.
**A-043** (2026-10-08, Pablo) — La marca la pone cada video, no el estilo.
- (Pablo, sobre la propuesta: "si los estilos son del ICM, lo lógico es que la marca la ponga cada video y no el estilo") "Tienes toda la razón. Apruebo ese cambio."
- Se adopta: los estilos (de edición y de gráficos) no tienen `dueño` ni `marca`; traen sus colores por rol y sus letras, que viven en `_sistema/fuentes/`. Cada video elige su marca (`video.md` → `marca`, por defecto la de Pablo; `ninguna` si va sin marca). Con marca, sus colores por rol y sus letras reemplazan a los del estilo (`armar_plan.py --marca` en B07; B10b en los gráficos y los subtítulos) y su logo va donde una pieza identifica a quien habla o cierra; la gramática sigue siendo la del estilo.
- Estado: hecho el 2026-10-08 (S-127; A01, A07, A08, B01, B07, B10, B10b, G01, M01, el motor y los estilos que había).
- CAMBIADO POR A-044 (2026-10-08): ~~por defecto la de Pablo~~ y ~~su logo va donde una pieza identifica a quien habla o cierra~~. Ahora no hay marca por defecto y el logo va solo si se pide.
**A-044** (2026-10-08, Pablo) — Arreglos de la prueba punta a punta del 2026-10-08: sin marca por defecto, gráficos que aportan, textos que caben, persona bien recortada, sin cuadro negro al final y tiempos medidos por etapa.
- (Pablo) "NO SE DEBE ASUMIR NUNCA QUE MAS DE UN VIDEO PERTENECE A LA MISMA MARCA." "Si el usuario no entrega elementos de marca al iniciar NO SE DEBE ASUMIR QUE EL VIDEO DEBE LLEVAR UNA MARCA. Y tampoco hay que asignarle una marca o un propietario al video, a menos que el usuario lo diga explícitamente."
- Marca: la parada de inicio pregunta si el video lleva marca, cuál y si va el logo. Si la respuesta no nombra una marca, `marca: ninguna` (sin dueño, sin colores ni letras de marca, sin logo). Que otro video haya llevado una marca no dice nada de este. Con marca, el logo va solo si se pidió (`video.md` → `logo: si`); ningún video cierra con el logo porque sí.
- Gráficos: decorar está prohibido. Cada pieza (también tiras, props, texturas, flores, soles, estrellas) representa algo que se dice en ese momento o el tema del video; si no se puede decir qué idea representa, no va. Con subtítulos, ningún texto de un gráfico repite las palabras del subtítulo de ese momento: el gráfico muestra otra cosa (la imagen, el dato, la relación); lo controla `textos_graficos.py` (S-132).
- Textos: se miden primero y el marco se hace a su medida (`_sistema/motor/texto.mjs`, S-131).
- Persona: se recorta una sola vez con `recorte.py` (S-128) y la página la recibe recortada y con su contorno (`--recorte`, S-129). Ningún filtro sobre el lienzo entero en cada cuadro: medido el 2026-10-08, el contorno con 6 `drop-shadow` era el 92 % del render (999 → 82 ms por cuadro sin él).
- Final: la persona se renderiza sin fundido y el motor pone el fundido sobre el cuadro entero (`--fundido`, S-129). Causa medida: el fundido quemado en la persona más el recorte dejaban una caja negra en el último segundo.
- Tiempos: cada etapa anota su inicio y su fin, y cada parada su espera, con `tiempos.py` (S-130); el resumen da el trabajo de cada etapa sin la espera de la respuesta.
- Medido el 2026-10-08 sobre `pbravo-medicina-reel` (59 s): el recorte, 7,4 min (250 ms por cuadro); el candidato con la persona recortada, su contorno y el fundido del motor, 6,5 min (218 ms por cuadro, con otros procesos a la vez) contra 29 min de antes; el final sin caja negra.
- Estado: hecho el 2026-10-08 (S-128 a S-133). Falta una corrida de punta a punta con un agente.
**A-045** (2026-10-09, Pablo) — Arreglos de la segunda prueba punta a punta (`pbravo-medicina-reel-2`): la persona va adelante de los gráficos, su borde cortado no se ve, y los videos anteriores no son una fuente.
- (Pablo) "En muchas oportunidades sale la cabeza recortada. El hombre que habla queda por detrás de los elementos gráficos varias veces." "¿Por qué el agente parece que consulta bastante los proyectos anteriores, los videos anteriores?"
- Medido: `persona.mp4` trae la cabeza cortada por el encuadre en varios tramos; recortada y bajada, la línea recta del borde queda sobre la cabeza. El agente abrió otros videos 22 veces (valores, formatos, cómo se resolvió algo antes), en parte porque B01, B04 y B12 nombraban archivos de videos viejos como modelo.
- Se adopta: la persona va adelante (encima de ella solo los subtítulos, salvo en zona `pantalla`); el borde cortado de su cuadro va pegado al borde de la pantalla; un control del motor lo mide (`--control`, S-134) y B10b lo deja en código 0. Los otros videos de `videos/` no se abren; las etapas ya no nombran modelos de videos viejos.
- Medido con el control sobre ese candidato: 109 de 109 cuadros con la persona tapada y 93 con el borde cortado a la vista; lo vio Pablo, ningún control lo había marcado.
- Estado: hecho el 2026-10-09 (S-134; CLAUDE.md, DIRIGIR, B01, B04, B10b, B12, motor).
**A-046** (2026-10-09, Pablo) — Menos tiempo en B10b y B10c sin quitarle libertad al agente; las muestras de los estilos se controlan pero no son plantillas.
- (Pablo) "La idea es que el agente no tenga nada que haga las veces de plantilla, para que toda la creatividad del agente pueda ser usada sin restricciones." "Luego de eso ataca el tiempo de B10b y B10c (51 + 39 min)."
- Medido en la corrida del 2026-10-09: de los 90 min de B10b y B10c, unos 23 fueron herramientas y el resto el modelo pensando y escribiendo (unas 490 llamadas de 6 a 11 s). El razonamiento no se puede acotar desde el ICM: el servicio del modelo ignora el presupuesto de pensamiento y el nivel de esfuerzo no cambió la salida en una prueba (630 a 780 tokens con los tres niveles). Lo que sí se puede quitar es trabajo repetido.
- Se adopta: (1) B10c, desde la pasada 2, solo mira lo que cambió o estaba mal (lo igual y bien hereda su ok, S-135); (2) al arreglar solo gráficos, se vuelven a renderizar solo sus tramos (`--tramos`, S-136) y el motor comprueba los segundos de afuera (un cuadro cada 0,25 s); si algo de afuera cambió, hace el render completo solo (S-138; Pablo: "la idea es que nunca quede una parte vieja si el agente re renderiza alguno de los tramos"; medido: 104 s con la comprobación contra unos 220 s del candidato entero); (3) un archivo propio no se vuelve a leer entero (el programa de gráficos se había leído 29 veces). B10b no lee la muestra del estilo (no es una plantilla). Las 7 muestras pasan el control de la persona (S-137 lo extiende a `fondo(t)`); tres se rehicieron (liquid-glass, minimalista-plano, tipografia-cinetica) y la guía de tipografia-cinetica se ajustó a A-045.
- Estado: hecho el 2026-10-09 (S-135 a S-138; B10b, B10c, G02, CRITICA, CLAUDE.md, motor). Falta medir el tiempo en la próxima corrida punta a punta.
**A-047** (2026-10-09, Pablo) — Las cosas se dibujan con pictogramas tratados según el estilo, no a mano.
- (Pablo, sobre `pbravo-medicina-reel-3`, 1 h 34 min de punta a punta) "Lo único que todavía veo deficiente son los elementos gráficos que dibuja deep seek… parecen garabatos de niño de 5 años más que recortes de papel." Sobre la propuesta de tratar el pictograma como materia prima: "me parece muy bien, siempre y cuando no alargue demasiado el tiempo total".
- Causa: el motor de A-039 no tenía acceso a los 1.512 pictogramas del motor anterior; el agente trazaba ojos, relojes y personas con `lineTo`.
- Se adopta: `_sistema/motor/pictogramas.mjs` (S-139, S-141, S-142) dibuja cualquier pictograma de Phosphor Icons 2.1.1 (MIT) en los seis pesos (S-140), con silueta, temblor de trazo a mano, una parte o recorte de papel con borde y sombra; cada combinación se calcula una vez (no suma tiempo por cuadro). DIRIGIR: las cosas con pictogramas, a mano solo geometría simple. Cada guía de estilo tiene un punto "Pictogramas" (G01) y su muestra usa uno (G02). No es una plantilla: es un vocabulario de dibujos; qué, dónde y cómo lo decide cada video.
- Estado: hecho el 2026-10-09 (S-139 a S-142; motor, DIRIGIR, G01, G02, guías de los 7 estilos). Siguiente: la prueba con Opus (pedida por Pablo).
**A-048** (2026-10-09, Pablo) — Se sigue con DeepSeek; la variedad de la composición se mide.
- (Pablo, tras comparar DeepSeek y Opus en B10b y B10c sobre el mismo video) "Realmente no hay gran diferencia… si bien Opus usó background de colores… y en algunos momentos sacó al sujeto del marco… son muy similares… tal vez me conviene con DeepSeek." Sobre medir la variedad: "sí por favor".
- Medido el 2026-10-09: DeepSeek 44 min (B10b 20, B10c 23); Opus unos 41 min de trabajo (se cortó 2 h por el límite de sesión de la cuenta) y 10,78 USD a precio de lista. La diferencia visible fue la variedad: DeepSeek repitió el mismo plano (la persona del mismo tamaño y altura, solo cambiando de lado); Opus cambió tamaño, altura y fondo.
- Se adopta: el control de la persona guarda dónde quedó la persona y una huella del cuadro (S-143); `variedad.py` (S-144 a S-146) marca el momento que se ve igual al anterior (también en espejo) y la monotonía (un mismo tamaño y altura de la persona en más de la mitad de los momentos). B10b lo deja en código 0. No dice cómo componer: solo que no se repita. Medido sobre los dos candidatos: DeepSeek 9 repeticiones y `MONOTONO: media-centro en 12 de 16`; Opus 3 repeticiones y sin monotonía.
- Estado: hecho el 2026-10-09 (S-143 a S-146; B10b, motor, herramientas). Falta una corrida punta a punta con DeepSeek para medir si con el control varía como Opus.
**A-049** (2026-10-13, Pablo) — Cada video dice cuánto tardó y cuánto costó, de la primera instrucción a la aprobación de B11.
- (Pablo) "Calcular el tiempo total que toma editar un video desde la primera instrucción hasta que se aprueba la parada B11, con marcas de tiempo para todas las etapas." "Calcular el gasto en API del agente que esté ejecutando el ICM, independientemente de si usa la API de DeepSeek o tokens del plan Pro o cualquier otra IA [...] cuánto me cuesta editar cada video." Con un plan: "con el % del límite usado podemos dividir por el costo del plan ese porcentaje para aproximar el gasto real del plan por cada corrida."
- Medido el 2026-10-13: los `tiempos.tsv` de los videos del 2026-10-12 no anotan lo de antes de B01, dejan B11 abierta sin espera (unas 10 h de espera de Pablo contadas como trabajo) y no tienen aprobación; un agente no ve sus propios tokens: los ve el programa que lo corre, en su registro de sesión (con modelo y tokens por respuesta); el % del límite de un plan lo trae el registro de uno de los dos programas de la PC y el del otro no.
- Se adopta: `tiempos.py` anota `pedido` (la hora de la primera instrucción, tomada en "Inicio") y `aprobado B11`, y no deja abrir una etapa con otra abierta (S-147). El costo lo calcula una herramienta desde el registro del programa (S-148, S-149): medido si hay registro; declarado si el agente ve su gasto; estimado (minutos de trabajo × tasa medida) si no, siempre dicho de cuál. Con un plan, a precio de API y prorrateado por el % del límite usado (precio mensual × % × ventana / mes); si otra sesión corrió a la vez, el prorrateo se marca como compartido. Precios, planes y dónde están los registros: `_sistema/costos/costos.json`.
- Excepción acotada a A-028, aprobada por Pablo: `_sistema/costos/costos.json` y las herramientas que lo leen nombran modelos y programas, como datos de medición (el precio es de un modelo; el formato del registro, de un programa). Ninguna instrucción del ICM dice qué modelo o programa usar.
- Estado: hecho el 2026-10-13 (S-147 a S-149; `costos.json`, CLAUDE.md, CONTEXT.md, B01, B11, B12). Medido con los registros reales: `pbravo-medicina-reel-3` 0,59 USD (403 respuestas, igual a una cuenta a mano); su prueba con el otro modelo, 9,85 USD a precio de API. Falta: una corrida punta a punta.
- (Pablo, 2026-10-13) Ejecuta el ICM con su plan desde las conversaciones de la app de escritorio, porque desde ahí lo sigue y aprueba permisos en el celular. Medido ese día con una línea de estado de prueba: esas conversaciones corren en la nube, no dejan registro de sesión en la PC ni leen su configuración local (0 lecturas, 0 sesiones nuevas). Para ellas, camino manual aprobado por Pablo: dice el % semanal del menú en su primer mensaje y al aprobar B11; B01 y B11 lo anotan en `video.md` (`limite_inicio`, `limite_fin`) y B12 lo pasa a `costo.py --limite`; el costo a precio de API sale estimado (minutos × tasa de `costos.json`, marcado como tal). `costo.py` usa el % declarado aunque no haya registro (S-150).

## Historial de cambios

- 2026-09-30 — Creación: A-001 a A-010.
- 2026-09-30 — A-011 repositorio de estilos (precisa A-010), A-012 caso piloto.
- 2026-09-30 — A-013 un ICM para Reel y largo. A-014 transcripción de la referencia antes del análisis visual.
- 2026-09-30 — A-015 la estructura de copy se decide por video (B05), no en el estilo.
- 2026-09-30 — A-016 estilo Servicios Digitales PBT aprobado.
- 2026-10-01 — A-017 orden real del bloque B (B06-B13).
- 2026-10-01 — A-018 el ICM lo ejecuta un solo agente (reemplazado por A-025).
- 2026-10-01 — A-019 propuestas de diseño con Google Stitch.
- 2026-10-01 — A-020 el ICM corre en silencio entre paradas.
- 2026-10-01 — A-021 estilo "Servicios Digitales PBT Ali Abdaal" aprobado (tratamiento `tarjetas`).
- 2026-10-03 — A-022 estilos en dos ramas (edición y gráficos), biblioteca combinable y ruta para actualizar estilos (cambia A-011).
- 2026-10-03 — A-023 cada gráfico se hace para su idea (HyperFrames, sin plantillas); Refero Styles como fuente de estilos de gráficos.
- 2026-10-03 — A-024 lo que un gráfico muestra se reconoce, se lee y llega a tiempo (notas de Pablo sobre la cuarta corrida): pictogramas, texto dentro de su bloque, fondo de panel completo, nada entra antes de nombrarse.
- 2026-10-03 — A-025 el ICM lo ejecuta cualquier agente (reemplaza A-018); "inicia" es editar un video.
- 2026-10-03 — A-026 ninguna regla del ICM fija el look (pictogramas y fondo liso dejan de ser obligatorios; los pide cada estilo). Corrige A-024.
- 2026-10-04 — A-027 crear un estilo no tiene parada (A07 y G02 dejan de pedir aprobación; cambia A-020).
- 2026-10-04 — A-028 el ICM no nombra ningún modelo, agente ni programa de IA (completa A-025; los lanzadores salen del ICM).
- 2026-10-04 — A-029 nada que el ICM lance abre una ventana (S-068).
- 2026-10-04 — A-030 música: se pregunta en la parada de inicio; medirla y mezclarla, por construir (S-070, S-071).
- 2026-10-04 — A-031 biblioteca de sonidos global en `sonidos/` (S-069 y migración; cambia A-022).
- 2026-10-04 — A-032 este workspace solo ejecuta: la construcción salió de la carpeta (con ella, A-004 a A-007 y A-012); las rutas pasan a `CONTEXT.md`. Cambia A-025 y A-028.
- 2026-10-04 — A-033 gráficos en movimiento: tiras y medidas del movimiento, crítica en vueltas, resortes, entradas y salidas sin fundido, desenfoque.
- 2026-10-04 — A-034 en B10c la nota la pone un lector de contexto limpio (cambia A-033; medido: quien corrige se pone 1 a 3 puntos más).
- 2026-10-05 — A-033 y A-034, sin cambiar lo acordado: desenfoque con 16 subcuadros (S-089, S-091) y reglas de forma del lector (S-088: una nota bajo 8 lleva su falla; la falla 17 se dice como disposición de cada gráfico), medidas con tres lectores a la vez sobre la misma vuelta.
- 2026-10-05 — A-035 un video entregado se limpia cuando Pablo lo pide (cambia A-020: algo se borra, y lo borra una herramienta).
- 2026-10-05 — Pablo borra el estilo de edición de A-021 y su video de prueba, y las cuatro corridas del piloto que no se entregaron (`pbravo-cambio-paradigma-reel-2`, `-3`, `-4` y `-6`); los tres videos entregados quedan limpios (B14).
- 2026-10-07 — A-036 la revisión del candidato es una autoevaluación con tope de 3 pasadas (cambia A-033 punto 2 y A-034).
- 2026-10-07 — A-037 el material apaisado se pasa a vertical toma por toma: a quien habla, o apiladas si no se sabe.
- 2026-10-08 — A-039 motor de gráficos nuevo: un programa que dibuja cada cuadro, gráficos por su función, libertad de composición.
- 2026-10-08 — A-040 creadores de estilos aparte de la edición, con varias referencias, ampliables y con control de fidelidad.
- 2026-10-08 — A-041 subtítulos, color, zooms, cámara, transiciones, velocidad y pausas según el estilo.
- 2026-10-08 — A-042 los estilos son del ICM y van a git.
- 2026-10-08 — A-043 la marca la elige cada video; los estilos traen sus propios colores y letras.
- 2026-10-08 — A-044 sin marca por defecto, gráficos sin decoración ni repetición del subtítulo, textos que caben, recorte de la persona una vez, fundido final en el motor y tiempos por etapa (cambia A-043).
- 2026-10-13 — A-049 tiempo de cada video hasta la aprobación de B11 y su costo, con prorrateo del plan (excepción acotada a A-028).
- 2026-10-09 — A-048 se sigue con DeepSeek; variedad de la composición medida (`variedad.py`).
- 2026-10-09 — A-047 las cosas se dibujan con pictogramas tratados según el estilo.
- 2026-10-09 — A-046 menos trabajo repetido en B10b y B10c (herencia de la autoevaluación, render por tramos) y muestras controladas que no son plantillas.
- 2026-10-09 — A-045 la persona adelante de los gráficos, su borde cortado nunca a la vista, y los videos anteriores no son una fuente.
