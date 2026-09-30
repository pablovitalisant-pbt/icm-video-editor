Estoy haciendo un flujo de trabajo paso a paso para que un agente de IA pueda editar videos. El resultado debe ser un video editado de manera profesional  que iguale exactamente el estilo del video de referencia. Son videos para reels. El usuario ya tiene el raw footage grabado y el agente debe editar el video para que tenga el estilo, el feeling, la emoción, la dinámica, de un video de referencia.
Entonces he estado anotando algunos pasos y necesito que me ayudes a mejorar los pasos reordenandolos si fuera necesario y agregando los que yo no he considerado. La generación de animaciones se hara con hyperframes de seguro. Tal vez se pueda usar ese editor de video agentico que se llama revolt o algo parecido.
Estos son los pasos que anoté hasta ahora:
1. Recibe un link o el usuario lo apunta a un video en el hard drive.
2. El agente analiza el video cuadro a cuadro para extraer el estilo de la edición. O sea:
- velocidad de las tomas
- transiciones usadas (tipo, cuándo, por qué)
- efectos de sonido (asociados a elementos, transiciones, foley, etc)
- animaciones (tipo, estilo, colores, cuándo y por qué aparecen)
- tipo de musica de fondo (volumen respecto a la voz principal)
- cuando hay pantalla dividida, qué se ve en cada pantalla.
- hay remove background en algun momento? 
- etc etc etc básicamente analiza todos y cada uno de los elementos que forman el video.
3. El agente escribe un aechivo de estilo de edición del video.
4. El agente recibe o es apuntado a una carpeta con el raw footage a editar.
5. El raw footage es analizado para saber qué dice, en qué momento lo dice.
6. El agente ya teniendo la transcripción completa de todo el raw footage decide la estructura de copywriting a usar para este video según el texto que hay disponible.
7. El agente genera un guión usando los timestamps y el texto de las transcripciones.
8. El agente corta los clips de raw footage y los une en orden para que coincidan exactamente con el guión.
9. Se generan las animaciones y se aplican.
10. Se generan o descargan los efectos de sonido y se ponen donde corresponde.
--
Sí. Tu flujo necesita una modificación importante: **el agente no debería pasar directamente de “transcripción → guion → cortes”**. Antes debe construir un **plan de edición temporal**, porque el estilo del video de referencia no está solamente en el guion, sino en *cuándo* ocurre cada decisión visual y sonora.

Además, confirmé que **HyperFrames encaja muy bien como motor de motion graphics/render agentivo**: trabaja con HTML/CSS/JS, GSAP, Lottie, etc., y está diseñado para que un agente genere y renderice las composiciones de forma determinista. ([Hyperframes][1])

## Flujo que te recomiendo

### FASE 1 — INGESTA

**1. Recibir video de referencia**

Entrada:

* URL, o
* archivo local.

El agente descarga/carga el video y crea un identificador único del proyecto.

---

**2. Analizar técnicamente el video de referencia**

Antes de interpretar el estilo, extraer:

* resolución
* FPS
* duración
* relación de aspecto
* pistas de audio
* loudness
* frecuencia de cortes
* duración de cada plano
* silencios
* cambios de ritmo
* etc.

Esto sirve como datos objetivos.

---

### FASE 2 — REVERSE ENGINEERING DEL ESTILO

**3. Analizar visualmente el video frame-by-frame**

Aquí entra prácticamente todo lo que anotaste:

* duración de cada toma
* tipo de plano
* zooms
* punch-ins
* crops
* reencuadres
* transiciones
* velocidad
* speed ramps
* freeze frames
* B-roll
* overlays
* textos
* captions
* tipografía
* colores
* posición de elementos
* animaciones
* motion graphics
* split screen
* máscaras
* background removal
* imágenes
* gráficos
* efectos
* etc.

Pero hay algo importante:

**no basta con detectar qué ocurre.**

El agente debe registrar **cuándo, durante cuánto tiempo y qué función cumple**.

Por ejemplo:

```text
00:04.20
Evento: punch-in
Duración: 0.32 s
Intensidad: 112%
Motivo probable: enfatizar palabra clave
```

---

**4. Analizar el diseño sonoro**

Separarlo del análisis visual:

* música
* volumen relativo voz/música
* SFX
* whooshes
* impacts
* clicks
* pops
* risers
* foley
* silencios
* cortes de música
* sincronización SFX ↔ eventos visuales
* ritmo de los SFX.

---

**5. Analizar la estructura narrativa del referente**

Esto es algo que no estaba explícito en tus pasos.

El agente debe identificar:

* hook
* setup
* desarrollo
* cambio de ritmo
* payoff
* CTA
* duración de cada sección
* densidad de información
* patrón de retención.

No debe intentar copiar el contenido. Debe extraer **la gramática narrativa**.

---

**6. Crear `EDITING_STYLE.md`**

Aquí se consolida todo el análisis.

Yo lo dividiría en:

```text
IDENTIDAD VISUAL
RITMO
ESTRUCTURA NARRATIVA
REGLAS DE CORTE
REGLAS DE TEXTO
REGLAS DE CAPTIONS
REGLAS DE MOTION GRAPHICS
REGLAS DE B-ROLL
REGLAS DE TRANSICIONES
REGLAS DE SOUND DESIGN
REGLAS DE MÚSICA
REGLAS DE COLOR
REGLAS DE COMPOSICIÓN
REGLAS DE SPLIT SCREEN
REGLAS DE ZOOM/PUNCH-IN
REGLAS DE BACKGROUND REMOVAL
REGLAS DE EXCEPCIÓN
```

Y, fundamentalmente:

**ejemplos temporales del video de referencia.**

Así el agente no tiene solamente una descripción abstracta del estilo.

---

# FASE 3 — ANALIZAR EL RAW FOOTAGE

**7. Ingestar la carpeta del raw footage**

Puede haber:

* múltiples cámaras
* múltiples tomas
* clips repetidos
* errores
* silencios
* tomas descartables
* B-roll
* audio separado.

---

**8. Transcribir TODO el material**

Pero además de la transcripción necesitas:

* timestamps palabra por palabra
* speaker
* pausas
* duración
* volumen
* silencios
* frases incompletas
* posibles errores.

---

**9. Analizar visualmente TODO el raw footage**

Este paso es muy importante y falta en tu flujo.

El agente necesita saber **qué material tiene disponible visualmente**.

Por ejemplo:

```text
clip_023.mp4

00:00–00:04
Persona hablando a cámara.

00:04–00:07
Levanta producto.

00:07–00:10
Close-up producto.

00:10–00:13
Persona vuelve a cámara.
```

También debería detectar:

* calidad
* encuadre
* orientación
* rostro
* movimiento
* objetos
* acciones
* expresiones
* cambios de plano
* momentos utilizables
* B-roll potencial.

Esto permite después hacer matching entre **lo que dice + lo que vemos**.

---

# FASE 4 — CONSTRUIR EL VIDEO

**10. Crear el mapa de contenido**

Ahora el agente sabe:

**Referencia:**

> cómo debe verse.

**Raw footage:**

> qué material tiene.

Entonces construye un mapa:

```text
IDEA
↓
FRASE
↓
TIMESTAMP RAW
↓
CLIP
↓
FUNCIÓN VISUAL
↓
TRATAMIENTO SEGÚN ESTILO
```

---

**11. Construir el copy/estructura**

Aquí sí entra tu paso de copywriting.

El agente determina qué estructura puede construir **con el material realmente disponible**.

No debería inventar frases que no existen en el raw footage salvo que el usuario haya autorizado voiceover/TTS.

---

**12. Crear `EDIT_PLAN.md`**

Este es, para mí, uno de los archivos más importantes del sistema.

Ejemplo:

```text
00:00.00–00:01.72
SOURCE: clip_04 00:13.42–00:15.14

VOICE:
"..."

EDIT:
- hard cut
- punch-in 108%
- captions
- emphasis word
- SFX impact
- background music starts

MOTION:
- animated text
- enter from bottom
- 280ms

B-ROLL:
none
```

Y así hasta el final.

**Esto es el verdadero blueprint del video.**

---

# FASE 5 — PRIMER MONTAJE

**13. Construir el rough cut**

Ahora sí:

* cortar clips
* ordenarlos
* sincronizarlos
* eliminar silencios
* ajustar duración
* crear la estructura.

Todavía **sin intentar terminar todos los efectos**.

Primero hay que comprobar que el video funciona como pieza narrativa.

---

**14. Generar preview del rough cut**

El agente lo analiza nuevamente.

Comprueba:

* ¿se entiende?
* ¿el hook funciona?
* ¿hay partes lentas?
* ¿hay frases redundantes?
* ¿hay saltos incómodos?
* ¿la duración corresponde al estilo?

Si falla → modifica `EDIT_PLAN.md`.

---

# FASE 6 — APLICAR EL ESTILO

**15. Aplicar captions**

No simplemente transcribirlos.

Aplicar las reglas del `EDITING_STYLE.md`:

* tipografía
* tamaño
* posición
* colores
* palabras enfatizadas
* animación
* timing.

---

**16. Generar B-roll / visuales adicionales**

Cuando el raw footage no alcanza para reproducir el estilo.

Aquí el agente puede decidir:

```text
RAW FOOTAGE
      ↓
¿Existe visual apropiado?
   ↙          ↘
 SÍ            NO
 ↓              ↓
usar raw      generar B-roll
```

---

**17. Generar motion graphics con HyperFrames**

Aquí utilizaría HyperFrames específicamente para:

* títulos
* textos animados
* gráficos
* overlays
* callouts
* indicadores
* UI
* diagramas
* transiciones gráficas
* composiciones complejas.

HyperFrames está precisamente diseñado para que un agente genere estas composiciones y después las renderice frame-by-frame. ([Hyperframes][2])

---

**18. Aplicar transformaciones sobre el footage**

Por ejemplo:

* punch-ins
* zoom
* crop
* pan
* tracking
* speed changes
* masking
* background removal
* split screen.

Esto debería formar parte del **motor de edición**, no de HyperFrames necesariamente.

---

**19. Generar/aplicar SFX**

Aquí usaría el `EDIT_PLAN.md` como fuente:

```text
evento visual → SFX correspondiente
```

Así no se agregan sonidos arbitrariamente.

---

**20. Música**

Seleccionar/generar música compatible con el estilo y automatizar:

* volumen
* ducking
* entradas
* salidas
* cambios de intensidad
* silencios.

---

# FASE 7 — CONTROL DE CALIDAD

Esta parte te falta completamente y es crítica.

**21. Renderizar versión candidata**

---

**22. El agente revisa el video renderizado**

No solamente revisa el código.

Tiene que revisar **el video final**.

Idealmente:

* frame sampling
* análisis de segmentos
* audio
* sincronización
* captions
* cortes
* errores visuales.

---

**23. Comparar contra el video de referencia**

Crear algo parecido a:

```text
REFERENCE
      ↓
STYLE MODEL
      ↓
EDITED VIDEO
      ↓
COMPARISON
      ↓
DEVIATIONS
```

Detectar:

* ritmo demasiado lento
* demasiados cortes
* captions incorrectos
* animaciones fuera de estilo
* SFX faltantes
* música demasiado fuerte
* composición diferente
* exceso de B-roll
* etc.

---

**24. Iterar automáticamente**

El agente corrige.

Luego:

```text
RENDER
↓
REVIEW
↓
COMPARE
↓
FIX
↓
RENDER
```

Hasta que se cumplan los criterios de aceptación.

---

# FASE 8 — ENTREGA

**25. Render final**

Configuración:

* 9:16
* resolución final
* FPS
* bitrate
* audio
* metadata.

---

**26. Validación final**

Comprobar:

* duración
* resolución
* FPS
* audio
* ausencia de frames corruptos
* ausencia de clips faltantes
* captions
* sincronización
* volumen
* archivo reproducible.

---

**27. Entregar `FINAL.mp4` + archivos del proyecto**

Y conservar:

```text
/reference
/raw
/transcript
/analysis
/EDITING_STYLE.md
/EDIT_PLAN.md
/project
/renders
/final
```

---

## El flujo completo quedaría así

```text
VIDEO DE REFERENCIA
        ↓
ANÁLISIS TÉCNICO
        ↓
ANÁLISIS VISUAL FRAME-BY-FRAME
        ↓
ANÁLISIS AUDIO / SOUND DESIGN
        ↓
ANÁLISIS NARRATIVO
        ↓
EDITING_STYLE.md
        │
        │
        └──────────────────┐
                           ↓
                     RAW FOOTAGE
                           ↓
                    TRANSCRIPCIÓN
                           ↓
                 ANÁLISIS VISUAL RAW
                           ↓
                  MAPA DE CONTENIDO
                           ↓
                ESTRUCTURA / COPY
                           ↓
                    EDIT_PLAN.md
                           ↓
                     ROUGH CUT
                           ↓
                       REVIEW
                           ↓
                  CAPTIONS + B-ROLL
                           ↓
              MOTION GRAPHICS
                    (HyperFrames)
                           ↓
                 TRANSFORMACIONES
                           ↓
                      SFX
                           ↓
                     MÚSICA
                           ↓
                   FULL RENDER
                           ↓
                  AI VIDEO REVIEW
                           ↓
              COMPARACIÓN REFERENCIA
                           ↓
                    AUTO-CORRECCIÓN
                           ↓
                  RENDER FINAL
                           ↓
                 QUALITY CONTROL
                           ↓
                     FINAL.mp4
```

### Y una distinción arquitectónica importante

Yo **no haría que HyperFrames sea “el editor de video completo”**.

Lo usaría como **motor de composición/motion graphics dentro de un sistema de edición mayor**. HyperFrames no es un NLE tradicional: su modelo es definir composiciones mediante HTML/CSS/media y renderizarlas de manera determinista. ([GitHub][3])

Por tanto, tu sistema debería tener conceptualmente:

**1. Video Intelligence Agent**
Entiende referencia + raw.

**2. Editorial Agent**
Decide qué debe ocurrir y cuándo.

**3. Editing Engine**
Hace cortes, composición, audio, velocidad, etc.

**4. Motion Graphics Engine**
HyperFrames.

**5. QA Agent**
Mira el resultado y lo compara con la referencia.

Y **Revolt**, antes de incorporarlo, habría que identificar exactamente cuál herramienta tienes en mente; no encontré en esta búsqueda una fuente suficientemente clara para afirmar que sea el editor agentivo que estás pensando. No lo asumiría.

La pieza que considero más importante de todo este diseño es **`EDITING_STYLE.md` + `EDIT_PLAN.md`**: uno describe **cómo editar**, el otro describe **exactamente cómo editar este video concreto**.

[1]: https://hyperframes.app/?utm_source=chatgpt.com "HyperFrames | Turn URL, Data & Articles into Video Online"
[2]: https://hyperframes.app/docs/1-startup/2-quickstart?utm_source=chatgpt.com "Quickstart"
[3]: https://github.com/heygen-com/hyperframes/blob/main/README.md?utm_source=chatgpt.com "hyperframes/README.md at main · heygen-com/hyperframes · GitHub"

--
Remotion.dev
--
Sí: **Remotion.dev** era el que tenías en mente, y cambia bastante mi recomendación anterior.

Remotion es mucho más apropiado para tu arquitectura porque permite representar un video como una **composición programática en React**, con frames, pistas, video, audio, texto, animaciones y demás elementos; además permite renderizar el resultado como MP4. ([Remotion][1])

De hecho, Remotion tiene actualmente un **Editor Starter** oficial con timeline, canvas, assets, captions y rendering, y su documentación muestra explícitamente cómo construir un editor basado en múltiples tracks. ([Remotion][2])

### Entonces yo cambiaría esta parte de la arquitectura

En vez de:

> HyperFrames + “algún editor agentivo”

haría:

```text
                    AGENTE EDITOR
                         │
             ┌───────────┴───────────┐
             ↓                       ↓
      EDITING_STYLE.md          EDIT_PLAN.md
             │                       │
             └───────────┬───────────┘
                         ↓
                  REMOTION PROJECT
                         ↓
              ┌─────────────────────┐
              │       TIMELINE      │
              │                     │
              │ Video tracks        │
              │ Audio tracks        │
              │ Captions            │
              │ B-roll              │
              │ SFX                 │
              │ Motion graphics     │
              │ Transitions         │
              └──────────┬──────────┘
                         ↓
                    PREVIEW
                         ↓
                   AI REVIEW
                         ↓
                  CORRECCIONES
                         ↓
                  REMOTION RENDER
                         ↓
                    FINAL MP4
```

Y **HyperFrames lo dejaría como una herramienta especializada**, si realmente aporta algo que Remotion no resuelva suficientemente bien para determinados motion graphics.

Hay otra cosa particularmente interesante: Remotion tiene actualmente APIs para editar programáticamente el código de una composición mediante codemods, incluyendo modificar elementos, props, animaciones y composiciones. Eso encaja muy bien con un agente que necesita **editar el proyecto de video directamente**, en lugar de controlar un editor gráfico mediante clicks. ([Remotion][3])

Por eso, para el sistema que estás diseñando, **Remotion debería ser el núcleo del motor de edición/render**, no simplemente una herramienta secundaria.

[Remotion.dev](https://www.remotion.dev/?utm_source=chatgpt.com)

[1]: https://www.remotion.dev/docs/the-fundamentals?utm_source=chatgpt.com "The fundamentals | Remotion | Make videos programmatically"
[2]: https://www.remotion.dev/docs/editor-starter/features?utm_source=chatgpt.com "Features in the Editor Starter | Remotion | Make videos programmatically"
[3]: https://www.remotion.dev/docs/codemods/?utm_source=chatgpt.com "@remotion/codemods | Remotion | Make videos programmatically"

--
Qué diferencia hay entre remotion y ffmpg
--
La diferencia fundamental es esta:

> **FFmpeg procesa video. Remotion programa una composición de video.**

### Comparación

|                            | **FFmpeg**             | **Remotion**                          |
| -------------------------- | ---------------------- | ------------------------------------- |
| Naturaleza                 | Motor multimedia       | Framework de video programático       |
| Principalmente             | Procesamiento/render   | Construcción de composiciones         |
| Cortar clips               | Excelente              | Sí                                    |
| Unir clips                 | Excelente              | Sí                                    |
| Convertir formatos         | Excelente              | No es su objetivo                     |
| Manipular audio            | Excelente              | Sí, dentro de la composición          |
| Texto animado              | Posible, pero incómodo | Muy bueno                             |
| Captions animados          | Posible                | Muy bueno                             |
| Motion graphics            | Posible                | Excelente                             |
| Timeline compleja          | Comandos/filtros       | Estructura programática               |
| Reutilizar estilos         | Más difícil            | Muy fácil                             |
| Agente de IA editando      | Puede generar comandos | Puede modificar código/props          |
| Preview visual interactivo | No es su función       | Sí, especialmente con Remotion Editor |
| Render final MP4           | Sí                     | Sí, usando FFmpeg internamente        |

### Para tu proyecto

Tu agente podría pensar:

> "En 00:03.2 quiero hacer un punch-in, cambiar el caption, introducir un B-roll durante 1.4 segundos, hacer aparecer este gráfico y poner un whoosh exactamente cuando aparece."

Con **FFmpeg**, el agente tendría que traducir eso a una cadena de filtros/comandos bastante compleja.

Con **Remotion**, puede construir una composición que conceptualmente diga:

```text
00:00–00:03
    video principal

00:03–00:04.4
    video principal + punch-in
    caption animado
    B-roll
    SFX

00:04.4
    transición
```

Y Remotion se encarga del render.

### Pero hay una cosa importante

**No son competidores directos.**

Remotion utiliza tecnologías del ecosistema FFmpeg para determinadas tareas de vídeo/renderizado. FFmpeg es el motor de bajo nivel; Remotion es una capa mucho más orientada a **crear videos mediante código**.

Para **tu agente editor**, yo plantearía:

```text
                 AGENTE IA
                     ↓
              EDIT_PLAN.md
                     ↓
                REMOTION
                     ↓
          ┌──────────┴──────────┐
          ↓                     ↓
    composición            procesamiento
    y animaciones              ↓
          ↓                  FFmpeg
          └──────────┬──────────┘
                     ↓
                  MP4
```

En otras palabras:

**Remotion = cerebro estructural del video.**
**FFmpeg = músculo de procesamiento/render.**

Y esto encaja especialmente bien con tu objetivo de **reproducir sistemáticamente el estilo de un video de referencia**, porque puedes convertir las reglas detectadas del referente en componentes y parámetros reutilizables de Remotion.

--
Excelente!
Entonces ¿Puedes escribir ahora el flujo completo con todo lo que hemos acordado? Por favor no dejes NADA afuera, o sea, no pongas "etc" en ningún lado, necesito el mayor grado de detalle posible. Y si puedes enviarmelo como un archivo descargable .md sería espectacular.
--
Listo. Preparé el flujo completo en Markdown, incluyendo las fases, pasos, artefactos (`EDITING_STYLE.md`, `EDIT_PLAN.md`, `content-map.json`, `comparison-report.md`), arquitectura Remotion + FFmpeg + HyperFrames y el ciclo automático de QA/iteración.

[Descargar el flujo completo en .md](sandbox:/mnt/data/flujo_agente_IA_edicion_reels.md)

--
Súper bueno. ¿Qué podemos usar para nuestro flujo de lo que dice dl pdf adjunto? ("C:\Users\pablo\Documents\icm-raw-footage-editor\shortify.pdf")
--
Sí. Revisé el PDF y **hay varias ideas que encajan muy bien con nuestro flujo**, pero no conviene copiar Shortify tal cual: nosotros estamos construyendo algo más general, capaz de **analizar una referencia y reproducir su lenguaje audiovisual**, mientras que Shortify está mucho más orientado a convertir **un tema → un short de ~30 segundos**.

Lo que yo incorporaría es esto:

### 1. «Visual Moments» antes de construir la edición

Esta es probablemente la incorporación más importante.

El PDF plantea que **una línea del guion no necesariamente corresponde a un solo recurso visual**. Hay que descomponer cada frase en pequeños momentos visuales y decidir qué ocurre en pantalla en cada uno.

Por ejemplo:

```text
"Este repositorio tiene 56.000 estrellas"

00:00–00:01
→ mostrar nombre/logo del repositorio

00:01–00:02
→ mostrar 56.000

00:02–00:03
→ zoom/reveal sobre el dato
```

Esto mejora muchísimo nuestro actual:

```text
SCRIPT → EDIT_PLAN
```

y lo convertiría en:

```text
SCRIPT
   ↓
VISUAL_MOMENTS
   ↓
EDIT_PLAN
   ↓
REMOTION
```

Esto debería ser un artefacto propio:

```text
analysis/visual-moments.json
```

---

### 2. Biblioteca de gráficos + guía de uso

El PDF propone algo muy interesante: **no generar cada gráfico desde cero**.

Crearíamos una biblioteca de componentes visuales:

```text
/graphics
    /hook
    /claim
    /number
    /list
    /steps
    /prompt
    /comparison
    /payoff
    /cta
```

Y además:

```text
GRAPHICS_GUIDE.md
```

que diga:

```text
CLAIM
→ usar GraphicClaim01

NUMBER
→ usar GraphicNumber02

LIST
→ usar GraphicList01

PROMPT
→ usar GraphicPrompt01
```

Esto encaja perfectamente con Remotion.

La gran ventaja: **nuestro agente aprende nuestro lenguaje visual una vez y después reutiliza componentes**.

---

### 3. El concepto de «Style Guide» se vuelve todavía más potente

Nosotros ya tenemos:

```text
EDITING_STYLE.md
```

Pero el PDF aporta una idea importante: el estilo no debe ser solamente una descripción.

Debe especificar cosas concretas como:

* tipografías
* colores
* tamaños
* posición
* comportamiento de captions
* animaciones de entrada
* animaciones de salida
* duración
* safe zones
* composición
* cuándo usar cada gráfico
* qué NO hacer

Eso convierte `EDITING_STYLE.md` en algo mucho más cercano a un **sistema de diseño audiovisual ejecutable**.

Y eso me parece fundamental.

---

### 4. «Cold Read» del guion

Antes de generar voz/avatar, el PDF hace una revisión del guion como si lo escuchara alguien que no conoce el contexto.

Lo incorporaría así:

```text
SCRIPT
   ↓
COLD_READ_QA
   ↓
SCRIPT_LOCK
   ↓
VOICE / AVATAR
```

El agente debe comprobar:

* ¿Se entiende cada frase sin contexto?
* ¿Hay referencias ambiguas?
* ¿Hay números sin fuente?
* ¿Hay frases demasiado largas?
* ¿Cada línea tiene una función?
* ¿El CTA está correcto?
* ¿El guion está dentro de la duración objetivo?

Y **una vez bloqueado el guion, no se modifica automáticamente**.

Esto encaja muy bien con nuestra filosofía de contratos antes de ejecutar.

---

### 5. Hook con evidencia, no generado «porque suena bien»

El PDF tiene otra idea potente: estudiar hooks que realmente funcionaron y conservar su estructura.

Para nuestro sistema podríamos crear:

```text
HOOK_LIBRARY.md
```

o mejor:

```text
analysis/hook-library.json
```

con:

```json
{
  "hook": "...",
  "source": "...",
  "performance": "...",
  "pattern": "...",
  "structure": "..."
}
```

Pero **no lo metería obligatoriamente en el flujo de edición basado en referencia**.

Lo pondría como módulo opcional:

```text
TOPIC
 ↓
HOOK ANALYSIS
 ↓
SCRIPT
```

---

### 6. Disector como subagente especializado

Esto sí lo adoptaría directamente.

El PDF propone dividir tareas entre subagentes en lugar de pedirle a un único agente:

> «Haz todo el video».

Nuestro sistema podría tener:

```text
Reference Analyst
Raw Footage Analyst
Transcript Analyst
Content Mapper
Script Editor
Visual Moments Analyst
Graphics Planner
Editor
QA Reviewer
```

Y especialmente:

```text
Visual Moments Agent
```

que recibe:

```text
EDIT_PLAN.md
+
SCRIPT
+
CONTENT-MAP
+
EDITING_STYLE.md
```

y devuelve:

```text
visual-moments.json
```

---

### 7. QA mirando realmente los frames

Esto coincide muchísimo con lo que ya habíamos planteado, pero el PDF refuerza una regla importante:

**No basta con que el código compile ni con que Remotion renderice correctamente.**

El agente tiene que extraer frames del resultado y examinarlos.

Algo así:

```text
RENDER
 ↓
FRAME EXTRACTION
 ↓
AI VISUAL REVIEW
 ↓
PROBLEMS
 ↓
FIX
 ↓
RENDER AGAIN
```

Y podemos adoptar una regla del PDF:

> Cada elemento visual tiene que justificar su existencia.

Eso encaja perfectamente con nuestro `comparison-report.md`.

---

### 8. El «one-second test»

Esta regla del PDF me gusta mucho para nuestro QA:

**Si un gráfico o screenshot aparece durante poco tiempo, debe poder entenderse rápidamente.**

Entonces nuestro QA puede detectar:

```text
Graphic duration: 0.72s
Estimated reading time: 1.8s

→ FAIL
```

Y generar:

```text
ACTION:
Increase graphic duration to 1.9s
```

Eso es mucho más útil que simplemente preguntarle al modelo:

> «¿Te parece que quedó bien?»

---

### 9. Regla «qué mostrar» según lo que se está diciendo

El PDF propone clasificar cada línea según su función:

```text
CLAIM
NUMBER
LIST
STEP
PROMPT
OPINION
HOOK
PAYOFF
```

Y después decidir automáticamente qué visual corresponde.

Esto lo podemos integrar directamente a `visual-moments.json`:

```text
spoken line
      ↓
editorial function
      ↓
visual treatment
```

Ejemplo:

```text
LINE:
"56.000 personas lo han usado."

FUNCTION:
NUMBER

VISUAL:
Large animated number

SOURCE:
real screenshot

MOTION:
count-up

SFX:
impact
```

Esto es exactamente el tipo de razonamiento que queremos que haga el agente.

---

### 10. Captions por plataforma

El PDF separa el contenido audiovisual de:

```text
Instagram caption
Facebook caption
TikTok caption
YouTube caption
LinkedIn caption
```

Eso lo agregaría **después del video**, como módulo de publicación:

```text
FINAL VIDEO
 ↓
POST PACKAGE
 ├── Instagram caption
 ├── Facebook caption
 ├── TikTok caption
 ├── YouTube description
 ├── LinkedIn post
 └── Cover
```

No mezclaría esto con el motor de edición.

---

### 11. Cover como producto separado

También incorporaría:

```text
COVER_SPEC.md
```

porque la portada no debería ser simplemente:

> «elige un frame del video».

El PDF trata la portada como una pieza diseñada específicamente.

Nuestro agente debería producir:

```text
video
+
cover
+
post copy
+
CTA
```

como un paquete.

---

### 12. Cadencia y programación

Esto ya está fuera del editor propiamente tal, pero podemos dejar preparado el flujo:

```text
FINAL.mp4
 ↓
POST PACKAGE
 ↓
SCHEDULE
```

Incluso podríamos tener posteriormente:

```text
CONTENT_CALENDAR.md
```

---

## Lo que NO copiaría del PDF

Hay varias cosas que pertenecen específicamente a Shortify y **no deberían contaminar nuestro sistema**:

* La estructura fija de 30–34 segundos.
* Las tres «lanes» de contenido.
* El CTA obligatorio de comentario.
* La lógica específica de Instagram/Facebook/TikTok.
* El avatar como elemento obligatorio.
* La metodología específica de selección de topics.
* El sistema de costos concreto del autor.
* Su estilo visual concreto.
* Su biblioteca de gráficos concreta.

Eso es **la implementación particular de Shortify**, no la arquitectura que estamos construyendo.

---

# Entonces nuestro flujo mejoraría así

La arquitectura que tenemos ahora:

```text
REFERENCE
    ↓
REFERENCE ANALYSIS
    ↓
EDITING_STYLE.md
    ↓
RAW FOOTAGE
    ↓
TRANSCRIPT
    ↓
CONTENT MAP
    ↓
EDITORIAL DECISION
    ↓
EDIT_PLAN.md
    ↓
REMOTION
    ↓
QA
    ↓
FINAL
```

Después de incorporar lo bueno del PDF:

```text
REFERENCE
    ↓
REFERENCE ANALYSIS
    ↓
EDITING_STYLE.md
    ↓
STYLE SYSTEM
    ↓
GRAPHICS_LIBRARY
    ↓
RAW FOOTAGE
    ↓
TRANSCRIPT
    ↓
CONTENT MAP
    ↓
SCRIPT
    ↓
SCRIPT LOCK
    ↓
VISUAL MOMENTS
    ↓
EDIT_PLAN.md
    ↓
ROUGH CUT
    ↓
VISUAL BUILD
    ↓
MOTION GRAPHICS
    ↓
SFX + MUSIC
    ↓
RENDER
    ↓
FRAME-BY-FRAME QA
    ↓
REFERENCE COMPARISON
    ↓
FIX
    ↓
RENDER AGAIN
    ↓
FINAL
    ↓
COVER + PLATFORM COPY
    ↓
POST PACKAGE
```

Y hay una idea del PDF que considero especialmente valiosa para **nuestro objetivo**:

> **No construir un agente que «edita videos». Construir un sistema que aprende un lenguaje audiovisual y después lo ejecuta.**

Eso encaja exactamente con nuestra idea de `EDITING_STYLE.md` + biblioteca de gráficos + componentes Remotion + QA contra la referencia. 

--
Perfecto. Por favor actualiza el archivo .md y vuelve a enviarmelo.
--
Listo. Actualicé el flujo completo incorporando lo que rescatamos del PDF:

* **Visual Moments**
* `visual-moments.json`
* **Style System**
* biblioteca de gráficos reutilizables
* `GRAPHICS_GUIDE.md`
* **Cold Read + Script Lock**
* `SCRIPT_LOCK.md`
* Hook Library
* reglas de decisión visual
* **One-Second / Legibility Test**
* revisión frame-by-frame del render
* QA por función editorial
* arquitectura de agentes actualizada
* estructura de proyecto actualizada
* Cover como pieza independiente
* paquete de publicación
* flujo maestro completo actualizado
* separación definitiva de responsabilidades entre agentes, Remotion, FFmpeg, HyperFrames y QA

[**Descargar el archivo .md actualizado — v2**](sandbox:/mnt/data/flujo_agente_IA_edicion_reels_v2.md)


--

