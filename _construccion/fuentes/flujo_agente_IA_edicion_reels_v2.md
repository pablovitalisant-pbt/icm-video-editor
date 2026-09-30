# Flujo completo --- Agente IA para edición profesional de Reels basada en video de referencia

## Objetivo

Construir un sistema en el que un agente de IA reciba un video de
referencia y una carpeta con raw footage, y produzca un Reel profesional
reproduciendo de forma sistemática el ritmo, feeling, emoción, dinámica,
composición, edición visual y diseño sonoro del referente.

El sistema debe convertir el análisis del referente en reglas operativas
y después aplicar esas reglas al material nuevo.

------------------------------------------------------------------------

# 1. Arquitectura conceptual

## 1.1 Video Intelligence Agent

Analiza el video de referencia, su audio, el raw footage, las
transcripciones, el contenido visual y la estructura temporal.

Su función es convertir material audiovisual en información
estructurada.

## 1.2 Editorial Agent

Decide qué material utilizar, en qué orden, qué frases conservar, qué
estructura narrativa construir, qué momentos enfatizar, dónde cortar,
dónde introducir B-roll, motion graphics y silencios, y cómo reproducir
la dinámica del referente.

## 1.3 Editing Engine

Construye cortes, composición, pistas de video y audio, captions,
B-roll, transiciones, zooms, crops, velocidad, máscaras, split screens,
overlays y sincronización.

El núcleo programático es Remotion.

## 1.4 Motion Graphics Engine

Puede utilizar HyperFrames cuando resulte conveniente para
generar/renderizar determinadas composiciones o animaciones.

Remotion sigue siendo el núcleo de la composición general.

## 1.5 QA Agent

Analiza el resultado renderizado y lo compara contra el video de
referencia, `EDITING_STYLE.md`, `EDIT_PLAN.md` y los criterios técnicos
de exportación.

------------------------------------------------------------------------

# 2. Remotion y FFmpeg

## Remotion

Remotion funciona como la capa de composición programática para
timeline, clips, secuencias, textos, captions, animaciones, motion
graphics, overlays, imágenes, video, audio, composiciones, transiciones,
efectos y layouts.

El agente modifica el proyecto y sus parámetros mediante código.

## FFmpeg

FFmpeg funciona como motor multimedia de bajo nivel para extracción de
frames, lectura de metadata, extracción de audio, conversión de
formatos, procesamiento de audio y video, concatenación, codecs,
encoding, muxing y operaciones audiovisuales específicas.

## Relación

``` text
AGENTE IA
   ↓
EDIT_PLAN.md
   ↓
REMOTION PROJECT
   ↓
composición + animación + timeline
   ↓
FFmpeg / render
   ↓
FINAL.mp4
```

Remotion es la capa de composición programática. FFmpeg es el motor
multimedia de bajo nivel. No son alternativas excluyentes.

------------------------------------------------------------------------

# 3. Estructura del proyecto

``` text
/project
    /reference
        reference.mp4

    /raw
        /video
        /audio
        /images
        /other

    /analysis
        reference-technical.json
        reference-visual.json
        reference-audio.json
        reference-narrative.json
        raw-technical.json
        raw-visual.json
        raw-transcript.json
        content-map.json

    EDITING_STYLE.md
    EDIT_PLAN.md

    /remotion
        /src
        /public
        package.json

    /motion
        /hyperframes

    /audio
        /music
        /sfx
        /voice

    /renders
        /previews
        /iterations
        /final

    /qa
        qa-report.md
        comparison-report.md
```

------------------------------------------------------------------------

# 4. FASE 1 --- INGESTA DEL VIDEO DE REFERENCIA

## Paso 1 --- Recibir el video de referencia

Entrada: URL o archivo local.

El agente identifica el recurso y crea una copia de trabajo. No modifica
el original.

Registra nombre original, ubicación original, duración, formato, tamaño
y checksum/hash si el sistema lo utiliza.

## Paso 2 --- Obtener el video

Si procede de una URL:

1.  Obtener el archivo.
2.  Validar que la descarga corresponde al recurso esperado.
3.  Guardarlo en `/reference/reference.mp4`.
4.  Registrar metadata.

Si está en disco:

1.  Identificar el archivo.
2.  Validar que sea legible.
3.  Copiarlo o referenciarlo de forma controlada.
4.  Registrar metadata.

------------------------------------------------------------------------

# 5. FASE 2 --- ANÁLISIS TÉCNICO DEL REFERENTE

## Paso 3 --- Analizar metadata

Extraer duración total, resolución horizontal, resolución vertical,
relación de aspecto, FPS, codec de video, bitrate de video, codec de
audio, sample rate, canales, bitrate de audio, número de pistas y
duración de cada pista.

## Paso 4 --- Construir representación temporal

Construir una representación temporal del video a nivel de frame cuando
sea necesario, permitiendo asociar cualquier evento con timestamp, frame
inicial, frame final y duración.

------------------------------------------------------------------------

# 6. FASE 3 --- REVERSE ENGINEERING VISUAL

## Paso 5 --- Analizar el video frame-by-frame

Detectar todos los eventos visuales relevantes.

Para cada evento registrar timestamp inicial, timestamp final, duración,
frame inicial, frame final, tipo de evento, intensidad, elementos
afectados, relación con audio y función editorial.

## Paso 6 --- Analizar planos

Identificar plano general, plano medio, primer plano, extreme close-up,
plano de producto, captura de pantalla, B-roll, imagen fija, gráfico,
texto sobre video, split screen y composición multicapa.

Registrar duración de cada plano, frecuencia de cambio, patrón de
alternancia y relación con palabras habladas.

## Paso 7 --- Analizar cortes

Para cada corte registrar timestamp, tipo, clip anterior, clip
siguiente, motivo aparente, palabra o evento de audio asociado, cambio
de encuadre, cambio de información visual e intensidad.

Determinar duración media de planos, duración mediana, distribución de
duraciones, frecuencia de cortes, frecuencia de cortes durante frases,
frecuencia de cortes entre frases y frecuencia de cortes en palabras
enfatizadas.

## Paso 8 --- Analizar punch-ins y zooms

Detectar zoom-in, zoom-out, punch-in, punch-out, crop dinámico,
reencuadre, movimiento horizontal y movimiento vertical.

Registrar momento, escala inicial, escala final, duración, easing y
relación con discurso.

## Paso 9 --- Analizar velocidad

Detectar speed ramp, aceleración, desaceleración, cámara rápida, cámara
lenta, freeze frame y pausas visuales.

Registrar velocidad inicial, velocidad final, duración y motivo
editorial.

## Paso 10 --- Analizar transiciones

Identificar hard cut, fade, dip, dissolve, whip, slide, zoom transition,
blur transition, mask transition, shape transition, motion transition,
transición mediante objeto y transición sincronizada con sonido.

Para cada transición registrar timestamp, tipo, duración, dirección,
easing, elementos afectados, SFX asociado y función narrativa.

## Paso 11 --- Analizar captions y textos

Detectar existencia de captions, fuente, peso, tamaño relativo,
posición, alineación, color, colores de énfasis, sombra, outline,
background, caja, animación de entrada, animación de salida, animación
por palabra, animación por letra, resaltado, emojis si existen, iconos y
duración.

Determinar qué palabras reciben tratamiento especial.

## Paso 12 --- Analizar motion graphics

Detectar títulos, lower thirds, callouts, flechas, círculos, líneas,
indicadores, gráficos, tarjetas, barras, contadores, elementos UI,
iconos, ilustraciones, diagramas y overlays.

Registrar tamaño, posición, color, tipografía, animación, duración,
easing, relación con discurso y relación con otros elementos.

## Paso 13 --- Analizar composición

Determinar márgenes, safe areas, posición del rostro, posición del
texto, posición de gráficos, distribución de elementos, jerarquía
visual, densidad visual y zonas vacías.

## Paso 14 --- Analizar split screen

Cuando exista pantalla dividida registrar número de paneles, tamaño,
posición, contenido, relación temporal, bordes, separadores, animación y
motivo editorial.

## Paso 15 --- Analizar background removal

Detectar cuándo aparece, sujeto aislado, tipo de fondo, color, sombra,
borde, feather, tracking y animación del sujeto.

Registrar la función del recurso.

## Paso 16 --- Analizar B-roll

Registrar cuándo aparece, duración, tipo, relación semántica con lo
hablado, si sustituye al talking head, si aparece como overlay, si
aparece en split screen, movimiento aplicado, tratamiento de color,
transición de entrada y transición de salida.

------------------------------------------------------------------------

# 7. FASE 4 --- REVERSE ENGINEERING DEL AUDIO

## Paso 17 --- Analizar voz

Extraer presencia, volumen, dinámica, pausas, silencios, velocidad del
habla, énfasis y cambios de energía.

## Paso 18 --- Analizar música

Detectar existencia, género/estilo, intensidad, tempo aproximado,
estructura, entrada, salida, cambios de intensidad, volumen relativo a
la voz, ducking y silencios musicales.

## Paso 19 --- Analizar sound design

Identificar whooshes, impacts, clicks, pops, hits, risers, drops,
transition sounds, foley, ambience, notification sounds y UI sounds.

Para cada SFX registrar timestamp, duración, tipo, volumen relativo,
evento visual asociado y sincronización.

## Paso 20 --- Analizar sincronización audiovisual

Detectar relaciones como palabra → corte, palabra → zoom, evento visual
→ impact, transición → whoosh y animación → click.

Estas relaciones deben convertirse en reglas reutilizables.

------------------------------------------------------------------------

# 8. FASE 5 --- ANÁLISIS NARRATIVO DEL REFERENTE

## Paso 21 --- Transcribir el referente

Obtener texto completo, timestamps, palabras, pausas y speakers cuando
corresponda.

## Paso 22 --- Identificar estructura narrativa

Determinar las estructuras realmente presentes: hook, contexto,
problema, desarrollo, demostración, contraste, revelación, payoff y CTA.

No asumir que todos los videos contienen todas estas partes.

## Paso 23 --- Analizar densidad narrativa

Medir palabras por segundo, palabras por plano, cortes por frase, cortes
por segundo, cambios visuales por segundo y frecuencia de estímulos.

------------------------------------------------------------------------

# 9. FASE 6 --- CREACIÓN DEL MODELO DE ESTILO

## Paso 24 --- Crear `EDITING_STYLE.md`

Debe contener:

### Identidad visual

-   relación de aspecto
-   resolución
-   estética
-   composición
-   colores
-   contraste
-   tratamiento de imagen

### Ritmo

-   duración de planos
-   frecuencia de cortes
-   patrón de cortes
-   cambios de ritmo
-   momentos de aceleración
-   momentos de pausa

### Narrativa

-   estructura
-   hook
-   desarrollo
-   payoff
-   CTA

### Reglas de edición

-   cuándo cortar
-   cuándo hacer punch-in
-   cuándo usar B-roll
-   cuándo mantener talking head
-   cuándo utilizar silencios

### Captions

-   fuente
-   tamaño
-   posición
-   colores
-   palabras enfatizadas
-   animaciones

### Motion graphics

-   tipos
-   colores
-   tamaños
-   posiciones
-   animaciones
-   easing

### Transiciones

-   tipos
-   duración
-   condiciones de uso

### Sound design

-   tipos
-   sincronización
-   intensidad
-   reglas de uso

### Música

-   estilo
-   intensidad
-   volumen relativo
-   ducking

### Split screens

-   layouts
-   reglas
-   duración

### Background removal

-   condiciones
-   tratamiento visual

### Excepciones

Cualquier comportamiento particular del referente.

Debe incluir ejemplos temporales del video de referencia para que las
reglas abstractas puedan contrastarse con casos reales.

------------------------------------------------------------------------

# 10. FASE 7 --- INGESTA DEL RAW FOOTAGE

## Paso 25 --- Recibir carpeta

Identificar videos, audios, imágenes, fotografías, capturas y recursos
auxiliares.

No modificar originales.

## Paso 26 --- Analizar metadata

Para cada archivo registrar nombre, duración, resolución, FPS, codec,
bitrate, audio, orientación y tamaño.

------------------------------------------------------------------------

# 11. FASE 8 --- TRANSCRIPCIÓN DEL RAW FOOTAGE

## Paso 27 --- Transcribir todo

Obtener texto, timestamps, palabras, pausas, speaker y confianza si el
motor la proporciona.

La transcripción debe conservar correspondencia exacta entre texto y
tiempo.

## Paso 28 --- Detectar segmentos

Identificar silencios, errores, repeticiones, frases incompletas, tomas
duplicadas, pausas largas y segmentos potencialmente descartables.

No eliminar automáticamente contenido sin decisión editorial.

------------------------------------------------------------------------

# 12. FASE 9 --- ANÁLISIS VISUAL DEL RAW

## Paso 29 --- Analizar cada clip

Detectar personas, rostros, productos, objetos, acciones, gestos,
expresiones, movimiento, encuadre, cámara, orientación, cambios de
escena, B-roll disponible y calidad visual.

## Paso 30 --- Crear índice semántico

Cada clip queda asociado a contenido hablado, contenido visual,
timestamps, acciones, objetos, expresiones y posibles usos editoriales.

------------------------------------------------------------------------

# 13. FASE 10 --- MAPA DE CONTENIDO

## Paso 31 --- Crear `content-map.json`

Relacionar:

``` text
IDEA
↓
FRASE
↓
TIMESTAMP
↓
CLIP
↓
CONTENIDO VISUAL
↓
FUNCIÓN EDITORIAL
```

Ejemplo:

``` text
Frase:
"El problema no era vender."

Timestamp:
00:01.420–00:02.630

Clip:
camera_03.mp4

Visual:
rostro hablando a cámara

Uso:
hook

Tratamiento:
punch-in + caption enfatizado
```

------------------------------------------------------------------------

# 14. FASE 11 --- DECISIÓN EDITORIAL

## Paso 32 --- Determinar estructura

Utilizar material disponible, transcripción, `EDITING_STYLE.md`,
objetivos del video y duración objetivo.

Decidir qué estructura narrativa es posible con el material real.

## Paso 33 --- Seleccionar frases

Seleccionar material disponible, salvo autorización explícita para
voiceover, TTS, grabación adicional o generación de voz.

Cada frase debe conservar su timestamp original.

## Paso 34 --- Construir copy estructural

Ordenar las unidades disponibles en la estructura compatible con el
estilo: hook, desarrollo, demostración, payoff y CTA cuando
correspondan.

------------------------------------------------------------------------

# 15. FASE 12 --- CREAR `EDIT_PLAN.md`

Es el blueprint concreto del Reel.

Para cada segmento especificar timestamp final, archivo fuente,
timestamp de origen, texto hablado, tipo de corte, encuadre, zoom, crop,
velocidad, B-roll, captions, motion graphics, transición, SFX, música,
volumen, background removal, split screen, duración y motivo editorial.

Ejemplo:

``` text
00:00.000–00:01.700

SOURCE:
camera_04.mp4
00:13.420–00:15.120

VOICE:
"[texto]"

VIDEO:
hard cut
punch-in 108%

CAPTION:
estilo referencia
palabra clave resaltada

MOTION:
entrada desde abajo
duración 280 ms

SFX:
impact sincronizado con palabra clave

MUSIC:
continúa

PURPOSE:
hook
```

------------------------------------------------------------------------

# 16. FASE 13 --- CONSTRUCCIÓN DEL ROUGH CUT

## Paso 35 --- Crear proyecto Remotion

Definir duración, FPS, resolución y relación de aspecto.

## Paso 36 --- Construir timeline

Crear video tracks, audio tracks, sequences, clips, cortes, silencios y
orden narrativo.

## Paso 37 --- Montar contenido

Primera versión: cortes, orden, timing, voz y estructura.

No intentar completar todavía todos los efectos.

## Paso 38 --- Renderizar rough cut

Generar preview.

------------------------------------------------------------------------

# 17. FASE 14 --- QA NARRATIVO DEL ROUGH CUT

## Paso 39 --- Analizar

Comprobar claridad, estructura, hook, ritmo, continuidad, frases
redundantes, silencios no deseados, duración y coherencia con referente.

## Paso 40 --- Corregir

Si falla:

1.  identificar problema
2.  modificar `EDIT_PLAN.md`
3.  modificar composición
4.  volver a renderizar

No continuar con efectos visuales complejos mientras la estructura siga
fallando.

------------------------------------------------------------------------

# 18. FASE 15 --- APLICACIÓN DEL ESTILO VISUAL

## Paso 41 --- Aplicar captions

Implementar las reglas de `EDITING_STYLE.md`.

## Paso 42 --- Aplicar punch-ins y reencuadres

Implementar zoom, crop, pan, tracking, cambios de escala y cambios de
posición.

## Paso 43 --- Insertar B-roll

Prioridad:

1.  B-roll disponible en raw footage.
2.  Material adicional autorizado.
3.  Material generado cuando sea necesario.

La selección debe responder al contenido hablado y al patrón del
referente.

## Paso 44 --- Generar visuales adicionales

Cuando no exista material apropiado: imágenes, clips, gráficos,
ilustraciones y composiciones.

Mantener el estilo visual establecido.

------------------------------------------------------------------------

# 19. FASE 16 --- MOTION GRAPHICS

## Paso 45 --- Generar motion graphics

Utilizar Remotion y, cuando sea conveniente, HyperFrames para títulos,
callouts, gráficos, overlays, UI, indicadores, flechas, formas,
diagramas y elementos animados.

## Paso 46 --- Aplicar animaciones

Respetar timing, easing, duración, dirección, escala, opacidad,
posición, color y jerarquía.

------------------------------------------------------------------------

# 20. FASE 17 --- EFECTOS VISUALES

## Paso 47 --- Aplicar efectos

Cuando estén presentes en el estilo:

-   blur
-   background removal
-   masking
-   tracking
-   glow
-   overlays
-   distortion
-   freeze frame
-   speed ramp
-   split screen
-   composiciones multicapa

No introducir efectos que contradigan el estilo.

------------------------------------------------------------------------

# 21. FASE 18 --- SOUND DESIGN

## Paso 48 --- Seleccionar/generar SFX

Utilizar biblioteca existente, recursos autorizados o generación de
audio cuando corresponda.

## Paso 49 --- Sincronizar SFX

Sincronizar con cortes, palabras, movimientos, apariciones,
transiciones, animaciones y eventos visuales.

## Paso 50 --- Aplicar música

Seleccionar una pista compatible y aplicar volumen, ducking, fade-in,
fade-out, cambios de intensidad, silencios y sincronización.

## Paso 51 --- Mezclar audio

Controlar voz, música, SFX y ambience.

Comprobar inteligibilidad de voz, ausencia de clipping, consistencia de
niveles y balance.

------------------------------------------------------------------------

# 22. FASE 19 --- RENDER CANDIDATO

## Paso 52 --- Renderizar video completo

Generar versión candidata.

------------------------------------------------------------------------

# 23. FASE 20 --- AI VIDEO REVIEW

## Paso 53 --- Analizar visualmente el render

El agente debe analizar el video producido, no solamente el código.

Revisar composición, cortes, captions, timing, animaciones, B-roll,
transiciones, zooms, split screens, background removal, motion graphics
y continuidad visual.

## Paso 54 --- Analizar audio

Revisar voz, música, SFX, sincronización, volumen, silencios, clipping y
mezcla.

------------------------------------------------------------------------

# 24. FASE 21 --- COMPARACIÓN CONTRA EL REFERENTE

## Paso 55 --- Comparar

### Ritmo

-   duración de planos
-   frecuencia de cortes
-   densidad visual

### Narrativa

-   estructura
-   hook
-   progresión
-   payoff

### Visual

-   encuadre
-   zoom
-   captions
-   B-roll
-   motion graphics
-   composición

### Audio

-   música
-   SFX
-   silencios
-   mezcla

### Dinámica

-   cambios de estímulo
-   aceleraciones
-   pausas
-   énfasis

## Paso 56 --- Crear `comparison-report.md`

Identificar desviaciones concretas.

Ejemplo:

``` text
PROBLEMA:
El video nuevo mantiene el mismo plano durante 4.2 s.

REFERENCIA:
La duración equivalente es 1.8 s.

ACCIÓN:
Crear dos cortes adicionales.
```

Otro ejemplo:

``` text
PROBLEMA:
El caption de la segunda sección aparece 180 ms tarde.

ACCIÓN:
Mover la entrada 180 ms hacia adelante.
```

------------------------------------------------------------------------

# 25. FASE 22 --- ITERACIÓN AUTOMÁTICA

## Paso 57 --- Corregir desviaciones

Modificar `EDIT_PLAN.md`, código Remotion, assets, timing, audio y
motion graphics.

## Paso 58 --- Renderizar nueva versión

Generar nuevo render.

## Paso 59 --- Revisar nuevamente

Repetir:

``` text
RENDER
↓
REVIEW
↓
COMPARE
↓
FIX
```

hasta cumplir los criterios de aceptación.

Debe existir un límite configurable de iteraciones para evitar ciclos
infinitos.

------------------------------------------------------------------------

# 26. FASE 23 --- CONTROL DE CALIDAD TÉCNICO

## Paso 60 --- Validar archivo final

Comprobar:

-   archivo existente
-   archivo reproducible
-   duración correcta
-   resolución correcta
-   FPS correcto
-   relación de aspecto correcta
-   codec correcto
-   bitrate correcto
-   audio presente
-   sample rate correcto
-   canales correctos
-   ausencia de frames corruptos
-   ausencia de clips faltantes
-   ausencia de assets faltantes
-   ausencia de errores de render

------------------------------------------------------------------------

# 27. FASE 24 --- EXPORTACIÓN

## Paso 61 --- Render final

Generar:

``` text
/final/FINAL.mp4
```

con los parámetros definidos para Reels.

## Paso 62 --- Crear reporte final

Guardar:

``` text
/final/final-report.md
```

Debe incluir duración, resolución, FPS, audio, número de iteraciones,
problemas corregidos, assets utilizados y estado de QA.

------------------------------------------------------------------------

# 28. RESULTADO FINAL

El sistema entrega:

``` text
FINAL.mp4
```

y conserva:

``` text
reference.mp4
EDITING_STYLE.md
EDIT_PLAN.md
content-map.json
reference-technical.json
reference-visual.json
reference-audio.json
reference-narrative.json
raw-transcript.json
raw-visual.json
comparison-report.md
final-report.md
Remotion project
assets
renders
```

------------------------------------------------------------------------

# 29. PRINCIPIO CENTRAL

El sistema no debe intentar simplemente "editar un video".

Debe transformar el problema en una cadena de representaciones:

``` text
VIDEO DE REFERENCIA
        ↓
DATOS TÉCNICOS
        ↓
ANÁLISIS VISUAL
        ↓
ANÁLISIS AUDIO
        ↓
ANÁLISIS NARRATIVO
        ↓
EDITING_STYLE.md
        ↓
RAW FOOTAGE
        ↓
TRANSCRIPCIÓN
        ↓
ANÁLISIS VISUAL DEL RAW
        ↓
CONTENT MAP
        ↓
DECISIÓN EDITORIAL
        ↓
EDIT_PLAN.md
        ↓
REMOTION PROJECT
        ↓
ROUGH CUT
        ↓
QA
        ↓
CAPTIONS
        ↓
B-ROLL
        ↓
MOTION GRAPHICS
        ↓
EFECTOS VISUALES
        ↓
SFX
        ↓
MÚSICA
        ↓
MEZCLA
        ↓
RENDER
        ↓
AI VIDEO REVIEW
        ↓
COMPARACIÓN CON REFERENCIA
        ↓
CORRECCIÓN
        ↓
RENDER FINAL
        ↓
QA TÉCNICO
        ↓
FINAL.mp4
```

------------------------------------------------------------------------

# 30. Separación definitiva de responsabilidades

## El agente decide

-   qué material utilizar
-   qué estructura utilizar
-   dónde cortar
-   cuándo cambiar de plano
-   cuándo hacer zoom
-   cuándo usar B-roll
-   cuándo usar motion graphics
-   cuándo usar captions
-   cuándo usar SFX
-   cuándo usar música
-   cuándo aplicar background removal
-   cuándo utilizar split screen
-   cómo reproducir el patrón del referente
-   cuándo una versión necesita corrección

## Remotion ejecuta

-   timeline
-   composición
-   secuencias
-   video
-   audio
-   texto
-   captions
-   animaciones
-   layouts
-   overlays
-   motion graphics
-   sincronización
-   composición multicapa

## FFmpeg ejecuta

-   operaciones multimedia de bajo nivel
-   extracción
-   conversión
-   procesamiento
-   encoding
-   muxing
-   operaciones audiovisuales específicas

## HyperFrames complementa

Generación/render de determinadas composiciones de motion graphics
cuando resulte más conveniente que implementarlas directamente en
Remotion.

## QA Agent verifica

-   fidelidad al estilo
-   calidad narrativa
-   calidad visual
-   calidad sonora
-   sincronización
-   calidad técnica

------------------------------------------------------------------------

# 31. Artefactos centrales del sistema

## `EDITING_STYLE.md`

Responde:

> ¿Cómo debe editarse un video para reproducir el estilo del referente?

Es reutilizable para múltiples videos que deban seguir el mismo estilo.

## `EDIT_PLAN.md`

Responde:

> ¿Exactamente cómo debe editarse este video concreto?

Es específico para un Reel.

## `content-map.json`

Responde:

> ¿Qué material disponible corresponde a cada idea, frase y evento
> visual?

## `comparison-report.md`

Responde:

> ¿En qué se diferencia el resultado del estilo de referencia y qué debe
> corregirse?

La separación fundamental es:

``` text
ESTILO
   ≠
CONTENIDO
   ≠
PLAN DE EDICIÓN
   ≠
CONTROL DE CALIDAD
```

Esta separación permite que el sistema pueda aprender y reutilizar
estilos sin mezclar las reglas del estilo con el contenido particular de
un Reel.

------------------------------------------------------------------------

# 32. Integración de mejoras derivadas del sistema Shortify

Esta sección incorpora al flujo las ideas del documento de referencia
analizado, pero únicamente aquellas que son compatibles con nuestro
objetivo: construir un sistema capaz de aprender un lenguaje audiovisual
a partir de una referencia y ejecutarlo sobre material nuevo.

No se adopta como requisito la estructura específica de Shortify, su
duración fija, sus CTAs, sus plataformas concretas ni su estilo visual.
Se incorporan principios de análisis, planificación visual,
reutilización de componentes y control de calidad.

## 32.1 Principio nuevo: el sistema aprende un lenguaje audiovisual

El objetivo no es construir un agente que simplemente "edite videos".

El sistema debe convertir una referencia audiovisual en un conjunto de
reglas ejecutables y reutilizables:

``` text
VIDEO DE REFERENCIA
        ↓
ANÁLISIS
        ↓
EDITING_STYLE.md
        ↓
STYLE SYSTEM
        ↓
COMPONENTES VISUALES REUTILIZABLES
        ↓
APLICACIÓN AL NUEVO CONTENIDO
```

Esto permite que una misma identidad de edición pueda aplicarse a
múltiples Reels sin volver a descubrir desde cero cómo funcionan sus
captions, gráficos, transiciones, animaciones, composición y ritmo.

------------------------------------------------------------------------

# 33. Visual Moments

## 33.1 Objetivo

Antes de construir el `EDIT_PLAN.md`, el sistema debe descomponer cada
unidad narrativa en pequeños momentos visuales.

Una frase hablada no necesariamente corresponde a un único recurso
visual. Una misma frase puede requerir varios cambios visuales para
mantener el ritmo y comunicar cada elemento importante.

El nuevo flujo es:

``` text
SCRIPT
   ↓
VISUAL MOMENTS
   ↓
EDIT_PLAN.md
   ↓
REMOTION
```

## 33.2 Información de cada Visual Moment

Cada momento debe contener como mínimo:

-   timestamp de inicio dentro del video final
-   timestamp de final
-   texto o fragmento hablado asociado
-   fuente de la frase
-   archivo de origen
-   timestamp del material de origen
-   función editorial
-   elemento visual principal
-   recurso visual utilizado
-   tratamiento visual
-   movimiento
-   caption
-   motion graphic
-   B-roll
-   SFX
-   música
-   transición
-   motivo editorial

Ejemplo:

``` json
{
  "start": "00:01.000",
  "end": "00:02.000",
  "spoken_text": "Este repositorio tiene 56000 estrellas.",
  "function": "NUMBER",
  "visual": {
    "type": "screenshot",
    "source": "github.png",
    "focus": "star_count"
  },
  "motion": {
    "type": "punch_in",
    "scale": 1.12
  },
  "caption": {
    "text": "56.000 ESTRELLAS",
    "emphasis": "number"
  },
  "sfx": "impact",
  "purpose": "emphasize_claim"
}
```

## 33.3 Funciones editoriales

El agente debe clasificar cada línea o fragmento cuando corresponda
como:

-   HOOK
-   CLAIM
-   NUMBER
-   LIST
-   STEP
-   PROMPT
-   EXPLANATION
-   CONTRAST
-   DEMONSTRATION
-   OPINION
-   REVELATION
-   PAYOFF
-   CTA

La lista no es obligatoria para todos los videos. Solo deben utilizarse
las funciones realmente presentes en el material y compatibles con el
objetivo del Reel.

## 33.4 Regla fundamental

Cada cambio visual debe tener una función. El sistema no debe introducir
gráficos, zooms, SFX, animaciones o cortes solamente para aumentar
artificialmente la actividad de la pantalla.

------------------------------------------------------------------------

# 34. Visual Moments JSON

Crear:

``` text
/analysis/visual-moments.json
```

Este archivo se convierte en el puente entre la decisión editorial y la
ejecución visual.

Debe responder:

> ¿Qué debe estar ocurriendo visualmente en cada momento del video final
> y por qué?

Debe conservar referencias exactas al material original para que
cualquier decisión pueda rastrearse hasta el raw footage.

------------------------------------------------------------------------

# 35. Style System

## 35.1 De EDITING_STYLE.md a sistema ejecutable

`EDITING_STYLE.md` continúa siendo la especificación humana y conceptual
del lenguaje audiovisual.

Pero debe existir además un sistema ejecutable que traduzca esas reglas
a componentes y parámetros.

``` text
EDITING_STYLE.md
       ↓
STYLE SYSTEM
       ↓
REMOTION COMPONENTS
```

## 35.2 Qué debe definir el Style System

-   tipografías
-   pesos tipográficos
-   tamaños
-   colores
-   colores de énfasis
-   posiciones
-   márgenes
-   safe zones
-   tratamiento de rostros
-   zooms
-   duración de captions
-   animaciones de entrada
-   animaciones de salida
-   easing
-   transiciones
-   estilos de B-roll
-   composición
-   densidad visual
-   tratamiento de screenshots
-   tratamiento de números
-   tratamiento de listas
-   tratamiento de pasos
-   tratamiento de prompts
-   tratamiento de CTAs
-   comportamiento del audio
-   reglas de SFX
-   reglas de música
-   excepciones

## 35.3 Regla

`EDITING_STYLE.md` explica las reglas.

El Style System las convierte en elementos ejecutables.

------------------------------------------------------------------------

# 36. Biblioteca de gráficos reutilizables

El sistema debe evitar generar desde cero cada elemento gráfico que
aparezca en cada video.

Crear:

``` text
/remotion/src/components/graphics/
```

con componentes reutilizables.

Ejemplo conceptual:

``` text
graphics/
    HookGraphic
    ClaimGraphic
    NumberGraphic
    ListGraphic
    StepsGraphic
    PromptGraphic
    ComparisonGraphic
    PayoffGraphic
    CtaGraphic
```

Los nombres concretos pueden cambiar según el sistema final.

## 36.1 Graphics Guide

Crear:

``` text
GRAPHICS_GUIDE.md
```

Debe indicar:

-   qué componente utilizar para cada función editorial
-   cuándo utilizarlo
-   cuándo no utilizarlo
-   parámetros disponibles
-   duración recomendada
-   animación de entrada
-   animación de salida
-   posición
-   tamaño
-   relación con captions
-   relación con voz
-   relación con SFX
-   excepciones

Ejemplo:

``` text
NUMBER
→ NumberGraphic
→ utilizar cuando el dato numérico sea editorialmente importante
→ sincronizar entrada con la pronunciación del número
→ utilizar SFX solamente si el estilo de referencia lo justifica
```

------------------------------------------------------------------------

# 37. Script Cold Read y Script Lock

## 37.1 Cold Read

Antes de bloquear el guion, el agente debe leerlo como si no conociera
el contexto previo.

Debe comprobar:

-   comprensión inmediata
-   referencias ambiguas
-   frases que dependen de información ausente
-   números que requieren contexto
-   frases excesivamente largas
-   repetición
-   transiciones narrativas débiles
-   función de cada línea
-   duración estimada
-   claridad del CTA cuando exista

## 37.2 Script Lock

Una vez aprobado el guion, se crea:

``` text
SCRIPT_LOCK.md
```

El montaje posterior debe trabajar sobre esta versión bloqueada.

Si durante el montaje aparece un problema que exige cambiar el texto, el
cambio debe volver al proceso editorial y generar una nueva versión del
script antes de modificar silenciosamente la edición.

Esto evita que el agente cambie simultáneamente contenido y montaje sin
trazabilidad.

------------------------------------------------------------------------

# 38. Hook Library

Como módulo opcional, crear:

``` text
analysis/hook-library.json
```

Puede almacenar patrones de hooks estudiados a partir de referencias o
contenidos previamente aprobados.

Cada entrada puede contener:

-   texto
-   estructura
-   función
-   duración
-   patrón visual
-   patrón de edición
-   fuente
-   contexto
-   datos de rendimiento cuando existan y estén disponibles

La biblioteca no sustituye el análisis del material actual ni obliga a
utilizar una estructura determinada.

------------------------------------------------------------------------

# 39. Reglas de decisión visual

El agente debe conectar la función de una frase con un tratamiento
visual.

Ejemplo:

``` text
CLAIM
↓
visual que demuestra o representa el claim

NUMBER
↓
tratamiento visual que hace legible el número

LIST
↓
composición de lista

STEP
↓
visual secuencial

PROMPT
↓
screenshot o representación del prompt

COMPARISON
↓
composición comparativa
```

La referencia audiovisual tiene prioridad cuando existe una regla
explícita de estilo para ese caso.

------------------------------------------------------------------------

# 40. One-Second / Legibility Test

Cada elemento visual debe ser comprensible dentro del tiempo durante el
cual permanece en pantalla.

El QA debe comparar:

``` text
DURACIÓN DEL ELEMENTO
vs.
TIEMPO NECESARIO PARA PERCIBIR / LEER / COMPRENDER
```

Ejemplo:

``` text
GRAPHIC:
0.72 s

READING TIME ESTIMATED:
1.80 s

RESULT:
FAIL

ACTION:
Increase duration or simplify graphic.
```

El test aplica especialmente a:

-   captions
-   números
-   listas
-   screenshots
-   prompts
-   gráficos
-   lower thirds
-   callouts
-   instrucciones
-   comparaciones

------------------------------------------------------------------------

# 41. Frame-Based Visual QA

El QA no debe limitarse al código fuente ni al hecho de que Remotion
haya producido un render válido.

El agente debe inspeccionar el video renderizado.

Flujo:

``` text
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

## 41.1 Qué debe inspeccionar

-   composición
-   encuadre
-   rostro
-   captions
-   legibilidad
-   duración de elementos
-   cortes
-   punch-ins
-   B-roll
-   motion graphics
-   transiciones
-   split screens
-   background removal
-   máscaras
-   overlays
-   continuidad
-   densidad visual
-   sincronización entre palabra y elemento visual

------------------------------------------------------------------------

# 42. QA por función editorial

Además de comparar el video contra la referencia, el agente debe
comprobar que cada recurso visual cumple la función para la cual fue
introducido.

Ejemplo:

``` text
FUNCIÓN:
Demostrar una cifra.

RECURSO:
Animación de número.

QA:
¿La cifra es visible?
¿Es correcta?
¿Aparece cuando se pronuncia?
¿Permanece el tiempo suficiente?
¿El movimiento ayuda o distrae?
```

Esto evita evaluar solamente la estética y permite evaluar la eficacia
comunicativa.

------------------------------------------------------------------------

# 43. Biblioteca de componentes y aprendizaje del estilo

La combinación de:

``` text
EDITING_STYLE.md
GRAPHICS_GUIDE.md
STYLE SYSTEM
REMOTION COMPONENTS
VISUAL MOMENTS
```

permite que el sistema pase de un modelo de "edición improvisada" a un
modelo de "lenguaje audiovisual reutilizable".

Una vez validado un estilo, los siguientes videos deberían reutilizar
componentes existentes en lugar de reconstruirlos.

------------------------------------------------------------------------

# 44. Paquete final de publicación

La edición termina con `FINAL.mp4`, pero el flujo puede continuar con un
módulo independiente de publicación.

``` text
FINAL.mp4
    ↓
POST PACKAGE
```

Crear:

``` text
/final/post-package/
    instagram-caption.md
    facebook-caption.md
    tiktok-caption.md
    youtube-description.md
    linkedin-post.md
    cover-spec.md
```

Solo generar las plataformas necesarias para el proyecto.

Este módulo no debe modificar el video final.

------------------------------------------------------------------------

# 45. Cover como pieza independiente

La portada debe tratarse como una pieza gráfica propia y no simplemente
como un frame seleccionado al azar del video.

Crear:

``` text
COVER_SPEC.md
```

Debe definir:

-   concepto visual
-   frame o imagen base
-   texto
-   jerarquía
-   tipografía
-   color
-   composición
-   elemento principal
-   tratamiento de rostro/producto
-   relación con el estilo del Reel

------------------------------------------------------------------------

# 46. Arquitectura de agentes actualizada

La división recomendada queda así:

``` text
                    ┌──────────────────────┐
                    │  REFERENCE ANALYST   │
                    └──────────┬───────────┘
                               ↓
                    EDITING_STYLE.md
                               ↓
                    ┌──────────────────────┐
                    │   STYLE SYSTEM       │
                    └──────────┬───────────┘
                               ↓
                    GRAPHICS LIBRARY

RAW FOOTAGE ────────────────┐
                             ↓
                    ┌──────────────────────┐
                    │ RAW ANALYST          │
                    └──────────┬───────────┘
                               ↓
                         TRANSCRIPT
                               ↓
                    ┌──────────────────────┐
                    │ CONTENT MAPPER       │
                    └──────────┬───────────┘
                               ↓
                       CONTENT-MAP.JSON
                               ↓
                    ┌──────────────────────┐
                    │ SCRIPT EDITOR        │
                    └──────────┬───────────┘
                               ↓
                         SCRIPT_LOCK.md
                               ↓
                    ┌──────────────────────┐
                    │ VISUAL MOMENTS       │
                    │ AGENT                │
                    └──────────┬───────────┘
                               ↓
                     VISUAL-MOMENTS.JSON
                               ↓
                    ┌──────────────────────┐
                    │ EDITORIAL AGENT      │
                    └──────────┬───────────┘
                               ↓
                         EDIT_PLAN.md
                               ↓
                    ┌──────────────────────┐
                    │ REMOTION             │
                    │ EDITING ENGINE       │
                    └──────────┬───────────┘
                               ↓
                    ┌──────────────────────┐
                    │ QA / REVIEW AGENT    │
                    └──────────┬───────────┘
                               ↓
                    COMPARISON-REPORT.MD
                               ↓
                    FIX → RENDER → REVIEW
                               ↓
                           FINAL.MP4
                               ↓
                        POST PACKAGE
```

------------------------------------------------------------------------

# 47. Estructura de proyecto actualizada

``` text
/project
    /reference
        reference.mp4

    /raw
        /video
        /audio
        /images
        /other

    /analysis
        reference-technical.json
        reference-visual.json
        reference-audio.json
        reference-narrative.json
        raw-technical.json
        raw-visual.json
        raw-transcript.json
        content-map.json
        visual-moments.json
        hook-library.json

    EDITING_STYLE.md
    GRAPHICS_GUIDE.md
    SCRIPT_LOCK.md
    EDIT_PLAN.md

    /remotion
        /src
            /components
                /graphics
            /compositions
            /styles
        /public
        package.json

    /motion
        /hyperframes

    /audio
        /music
        /sfx
        /voice

    /renders
        /previews
        /iterations
        /final

    /qa
        qa-report.md
        comparison-report.md

    /final
        FINAL.mp4
        final-report.md
        COVER_SPEC.md
        /post-package
            instagram-caption.md
            facebook-caption.md
            tiktok-caption.md
            youtube-description.md
            linkedin-post.md
```

------------------------------------------------------------------------

# 48. Flujo maestro actualizado

El flujo completo queda definitivamente así:

``` text
REFERENCE VIDEO
        ↓
INGEST REFERENCE
        ↓
TECHNICAL ANALYSIS
        ↓
VISUAL REVERSE ENGINEERING
        ↓
AUDIO REVERSE ENGINEERING
        ↓
NARRATIVE ANALYSIS
        ↓
EDITING_STYLE.md
        ↓
STYLE SYSTEM
        ↓
GRAPHICS GUIDE + REUSABLE COMPONENTS
        ↓
RAW FOOTAGE INGEST
        ↓
RAW TRANSCRIPTION
        ↓
RAW VISUAL ANALYSIS
        ↓
CONTENT-MAP.JSON
        ↓
EDITORIAL DECISION
        ↓
SCRIPT
        ↓
COLD READ QA
        ↓
SCRIPT LOCK
        ↓
VISUAL MOMENTS
        ↓
VISUAL-MOMENTS.JSON
        ↓
EDIT_PLAN.md
        ↓
ROUGH CUT
        ↓
NARRATIVE QA
        ↓
CAPTIONS
        ↓
PUNCH-INS / REFRAMES
        ↓
B-ROLL
        ↓
MOTION GRAPHICS
        ↓
VISUAL EFFECTS
        ↓
SFX
        ↓
MUSIC
        ↓
AUDIO MIX
        ↓
CANDIDATE RENDER
        ↓
FRAME-BASED AI VISUAL REVIEW
        ↓
ONE-SECOND / LEGIBILITY TEST
        ↓
REFERENCE COMPARISON
        ↓
COMPARISON-REPORT.md
        ↓
FIX
        ↓
RENDER AGAIN
        ↓
REVIEW AGAIN
        ↓
TECHNICAL QA
        ↓
FINAL.mp4
        ↓
COVER
        ↓
POST PACKAGE
```

------------------------------------------------------------------------

# 49. Separación definitiva de responsabilidades

## Agentes

Los agentes toman decisiones.

Deben decidir:

-   qué material utilizar
-   qué frases utilizar
-   qué estructura narrativa utilizar
-   qué momentos visuales crear
-   dónde cortar
-   qué encuadre utilizar
-   cuándo hacer punch-in
-   qué B-roll utilizar
-   qué gráfico utilizar
-   cuándo mostrarlo
-   qué caption utilizar
-   qué SFX utilizar
-   qué música utilizar
-   cuándo introducir silencio
-   qué transiciones utilizar
-   cuándo utilizar background removal
-   cuándo utilizar split screen
-   qué problemas tiene el render
-   qué debe corregirse

## Remotion

Remotion ejecuta la composición programática:

-   timeline
-   sequences
-   video
-   audio
-   texto
-   captions
-   animaciones
-   layouts
-   overlays
-   motion graphics
-   composición multicapa
-   sincronización
-   componentes reutilizables

## FFmpeg

FFmpeg ejecuta operaciones de bajo nivel:

-   extracción de frames
-   extracción de audio
-   lectura/procesamiento de medios
-   conversión
-   codecs
-   encoding
-   muxing
-   procesamiento técnico
-   operaciones auxiliares de render

## HyperFrames

Puede complementar Remotion para determinados elementos de motion
graphics cuando resulte más conveniente.

## QA Agent

Verifica:

-   fidelidad al estilo
-   estructura narrativa
-   claridad
-   ritmo
-   legibilidad
-   calidad visual
-   diseño sonoro
-   sincronización
-   funcionamiento de gráficos
-   funcionamiento de componentes
-   calidad técnica

------------------------------------------------------------------------

# 50. Artefactos centrales del sistema

  -----------------------------------------------------------------------
  Artefacto                           Pregunta que responde
  ----------------------------------- -----------------------------------
  `EDITING_STYLE.md`                  ¿Cómo se debe editar para
                                      reproducir este lenguaje
                                      audiovisual?

  `GRAPHICS_GUIDE.md`                 ¿Qué componente visual corresponde
                                      a cada función y cómo se utiliza?

  `SCRIPT_LOCK.md`                    ¿Cuál es el texto definitivo que
                                      debe montar el editor?

  `content-map.json`                  ¿Qué material disponible
                                      corresponde a cada idea y frase?

  `visual-moments.json`               ¿Qué debe ocurrir visualmente en
                                      cada momento?

  `EDIT_PLAN.md`                      ¿Cómo se debe montar exactamente
                                      este Reel?

  `comparison-report.md`              ¿En qué se diferencia el resultado
                                      de la referencia?

  `qa-report.md`                      ¿Cumple el resultado los criterios
                                      narrativos, visuales, sonoros y
                                      técnicos?

  `COVER_SPEC.md`                     ¿Cómo debe construirse la portada?
  -----------------------------------------------------------------------

La separación fundamental continúa siendo:

``` text
STYLE
≠
CONTENT
≠
SCRIPT
≠
VISUAL MOMENTS
≠
EDIT PLAN
≠
QA
```

------------------------------------------------------------------------

# 51. Principio final del sistema

El sistema no debe intentar resolver toda la edición en una sola
generación.

Debe trabajar como una cadena de decisiones verificables:

``` text
ANALIZAR
→ MODELAR
→ PLANIFICAR
→ EJECUTAR
→ RENDERIZAR
→ OBSERVAR
→ COMPARAR
→ CORREGIR
→ VOLVER A RENDERIZAR
```

El resultado deseado no es solamente un video que "se vea bien".

El resultado es un sistema reproducible en el que:

1.  la referencia se convierte en un lenguaje audiovisual explícito;
2.  el material nuevo se convierte en un mapa semántico y temporal;
3.  el guion se bloquea antes de la ejecución visual;
4.  cada frase se transforma en decisiones visuales mediante Visual
    Moments;
5.  esas decisiones se convierten en un `EDIT_PLAN.md` ejecutable;
6.  Remotion construye el video mediante componentes reutilizables;
7.  FFmpeg realiza las operaciones de medios de bajo nivel;
8.  el agente inspecciona el render real;
9.  el sistema compara el resultado contra la referencia;
10. las desviaciones se convierten en acciones concretas;
11. el sistema itera hasta cumplir los criterios de aceptación;
12. finalmente produce el video, portada y paquete de publicación.

Este diseño permite que el sistema no dependa de una única plantilla de
Reel. El mismo motor puede aprender diferentes lenguajes audiovisuales
mediante diferentes `EDITING_STYLE.md`, Style Systems y bibliotecas de
componentes.
