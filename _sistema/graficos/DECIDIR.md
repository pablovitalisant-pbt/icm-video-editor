# DECIDIR — qué gráfico necesita cada idea

> Del motor anterior a A-039 (2026-10-08). Las etapas usan `_sistema/graficos/FUNCIONES.md` y `_sistema/graficos/DIRIGIR.md`; este archivo queda para leer los videos hechos antes.

Lo lee la etapa que planifica los momentos visuales de un video (B06). Vale para cualquier video y cualquier estilo. El estilo de gráficos dice cómo se ve un gráfico; este archivo dice QUÉ gráfico hacer.

## Principio

Un gráfico existe para que el espectador entienda una idea más rápido de lo que la entiende solo escuchando. Se hace para ESA idea, con las cosas concretas que se dicen en ese momento (sus nombres, sus números, sus objetos). No hay plantillas: dos ideas distintas nunca llevan el mismo gráfico con otro texto.

## 1. Qué ideas llevan gráfico

Lleva gráfico la idea que cumple al menos una:
- tiene estructura (dos cosas que se comparan, pasos, partes, una cosa que causa otra);
- tiene un número o una magnitud;
- nombra algo que se puede mostrar (una herramienta, una pantalla, un objeto, un documento, un lugar);
- es abstracta y una imagen la vuelve concreta;
- es la idea central del video y hay que fijarla.

No lleva gráfico: una transición ("bueno, entonces..."), una repetición de lo que ya se mostró, una anécdota que se entiende sola, un momento en que la cara y el gesto de la persona son el mensaje. Cuántos gráficos entran lo limita la densidad del estilo de edición (`EDITING_STYLE.md` §2): si hay más ideas que lugar, se quedan las que más ganan con verse.

## 2. Método, idea por idea

1. Escribe la idea en una oración: "el espectador tiene que entender que ___". Si no puedes, todavía no hay gráfico.
2. Subraya lo concreto que se dice: nombres, números, objetos, acciones. Eso es el `contenido` y es lo que se va a dibujar.
3. Elige la forma con las preguntas de la sección 3, en orden. La primera que responde sí manda.
4. Decide los golpes: qué aparece cuando se dice qué palabra. El gráfico se arma al ritmo de la voz, por partes; nunca aparece entero de una vez si la idea tiene partes.
5. Pásale las tres pruebas de la sección 5. Si falla una, vuelve al paso 3.

## 3. Elegir la forma

Pregunta, en este orden:

1. ¿Nombra una cosa real que se puede mostrar? → `cosa-real` (se muestra la cosa: su logo, su pantalla, el objeto) o `demostracion` (se ve la acción: el cursor hace clic, el texto se escribe).
2. ¿Hay un número? → `cantidad` (el número es el protagonista), `proporcion` (es una parte de un todo) o `tendencia` (cambia en el tiempo).
3. ¿Hay dos o más cosas y lo que importa es cómo se relacionan? Según la relación:
   - se oponen o se comparan → `comparacion`
   - una se convierte en la otra → `transformacion`
   - una se abre en opciones o caminos → `bifurcacion`
   - van en orden → `proceso` (pasos) o `linea-de-tiempo` (fechas)
   - una manda sobre la otra o la contiene → `jerarquia`
   - se pasan algo entre ellas (quién le da qué a quién) → `relacion`
   - una provoca la otra → `causa-efecto`
   - solo se enumeran → `lista`
4. ¿La persona usa una imagen o una comparación ("es como...")? → `metafora`: se dibuja esa imagen.
5. ¿Presenta un concepto nuevo con nombre? → `definicion`: el nombre y, al lado, qué es en una imagen simple.
6. ¿Plantea una duda o una elección al espectador? → `pregunta`.
7. ¿Pide una acción? → `cta`.
8. Nada de lo anterior, y la oración misma es la idea central → `frase` (solo tipografía). Es el último recurso, no el primero.

| Forma | Qué se dibuja | Ejemplo de idea |
|---|---|---|
| `cosa-real` | la cosa nombrada, reconocible | "lo hice con una hoja de cálculo" → una hoja con sus celdas |
| `demostracion` | una pantalla simple donde pasa la acción | "le escribes lo que quieres y te lo arma" → el texto se escribe y aparece el resultado |
| `cantidad` | el número grande, con su unidad y qué mide | "tardé 3 días" → un 3 que cuenta, "días" |
| `proporcion` | el todo y la parte marcada | "8 de cada 10 no terminan" → diez figuras, ocho apagadas |
| `tendencia` | una línea o barras que suben o bajan | "cada mes cuesta menos" → la curva que cae |
| `comparacion` | las dos cosas lado a lado, con el mismo tamaño y lo que las distingue | "antes un equipo, ahora una persona" → cinco figuras frente a una |
| `transformacion` | la primera cosa cambiando hasta ser la segunda | "la idea se vuelve producto" → la ampolleta se transforma en una app |
| `bifurcacion` | un punto que se abre en ramas | "tenías dos alternativas" → un camino que se divide en dos, cada rama con su destino |
| `proceso` | pasos conectados que se encienden en orden | "primero defines, después construyes, después pruebas" |
| `linea-de-tiempo` | una línea con hitos | "en 2020 esto no existía, hoy lo usa todo el mundo" |
| `jerarquia` | niveles, capas o un organigrama | "arriba decides tú; abajo se ejecuta" |
| `relacion` | actores unidos por flechas con lo que se pasan | "tú le explicas al director y él le pide al programador" |
| `causa-efecto` | A, una flecha, B (o una cadena) | "si no hay contrato, el código se desordena" |
| `lista` | ítems que se acumulan, cada uno con SU propio ícono | "necesitas tres cosas: una idea, un plan y paciencia" |
| `metafora` | la imagen que usó la persona | "es como dirigir una orquesta" → la batuta y los instrumentos |
| `definicion` | el término y su imagen | "esto se llama contrato: qué entra y qué sale" |
| `pregunta` | la pregunta, con sus opciones si las hay | "¿y si no sabes programar?" |
| `cta` | la acción y dónde hacerla | "el enlace está en mi perfil" |
| `frase` | la oración, con una palabra destacada | "la IA no elimina la dirección: la cambia" |

Si ninguna forma calza, describe el gráfico con tus palabras en `forma` (por ejemplo `mapa`, `receta`, `balanza`): la lista es una ayuda, no un límite.

## 4. El contenido manda

- Se dibuja lo que se dice. Si la persona dice "programador", hay una figura con un teclado o una pantalla con código; no una caja con la palabra PROGRAMADOR.
- Cada cosa se tiene que reconocer al instante y sin su rótulo. En `contenido` se escribe con qué imagen se muestra, la más directa y conocida: un programador es una pantalla con código (`</>`), no una persona genérica; el dinero es un billete o monedas; una idea es una ampolleta. Si la imagen deja la duda "¿qué es eso?", es la imagen equivocada. Con qué recurso se muestra (una pieza de interfaz, una ilustración, un pictograma) lo dice el estilo de gráficos del video; aquí se decide qué imagen es.
- Cada ítem de una lista, cada paso y cada lado de una comparación lleva su propia imagen (un ícono dibujado para eso), además de sus pocas palabras.
- El dibujo va primero y va grande; el texto lo acompaña. Si al describir el gráfico lo primero que nombras es un título o una lista de renglones, todavía es una lámina de presentación: vuelve a la sección 3.
- Poco texto: 1 a 5 palabras por elemento. El gráfico no es un subtítulo; lo que se lee tiene que caber en un vistazo.
- Los números van como números, con su unidad.
- Una sola idea por gráfico. Si la oración tiene dos ideas, son dos gráficos o se elige una.

## 5. Las tres pruebas

1. La del cambio de texto: si le cambias las palabras por las de otra idea y el gráfico sigue sirviendo, es una plantilla. Rehacer hasta que solo sirva para esta idea.
2. La de los 2 segundos: alguien que ve el gráfico 2 segundos sin sonido tiene que poder decir de qué trata.
3. La del sonido apagado: los golpes tienen que contar la idea en orden (primero esto, después esto otro), igual que la voz.

## 6. Variedad dentro de un video

- Dos gráficos seguidos no usan la misma forma, salvo que el contenido lo pida (dos comparaciones reales seguidas).
- En un video, `frase` no pasa de un tercio de los gráficos.
- Si dos ideas del video comparten forma, cambian la composición (horizontal y vertical, centro y esquina, entra de otro lado) y, sobre todo, el dibujo.

## 7. Lo que se escribe en `visual-moments.json`

Por cada momento con gráfico, la clave `grafico`:

```json
"grafico": {
  "idea": "antes solo había dos caminos para hacer un software",
  "forma": "bifurcacion",
  "contenido": ["una ampolleta (la idea)", "camino 1: una pantalla con código (aprender a programar)", "camino 2: billetes (pagarle a un programador)"],
  "zona": "banda",
  "golpes": [
    {"en": {"palabra": "idea", "desde_s": 9.0}, "que": "aparece la ampolleta", "pictograma": "lightbulb", "texto": ""},
    {"en": {"palabra": "dos", "desde_s": 13.0}, "que": "de la ampolleta salen dos caminos", "pictograma": "", "texto": ""},
    {"en": {"palabra": "aprendías", "desde_s": 14.0}, "que": "el camino 1 llega a su pantalla de código", "pictograma": "code", "texto": "APRENDER"},
    {"en": {"palabra": "buscabas", "desde_s": 16.0}, "que": "el camino 2 llega a sus billetes", "pictograma": "money", "texto": "PAGAR"}
  ]
}
```

- `idea`: la oración del paso 1.
- `forma`: la de la sección 3.
- `contenido`: lo concreto que se va a dibujar, elemento por elemento.
- `zona`: cuánto lugar necesita el gráfico. Con la persona a cuadro, lo libre es una franja arriba de los ojos y otra abajo de la boca, cada una de unos 200 a 300 px de alto en un reel: ahí entra poco.
  - `banda`: el gráfico convive con la persona en una de esas franjas, sin taparle ojos ni boca. Solo para gráficos de uno o dos elementos: una frase, un número con su unidad, un rótulo, un dibujo solo.
  - `banda` + panel: tres o más elementos dibujados (una bifurcación, un proceso, una lista, una relación) y la persona tiene que seguir a la vista. El momento lleva `"paneles": [{"capas": [], "persona_ojos_y": ...}]`: `Montaje` baja a la persona y el gráfico usa el panel (en un reel, unos 690 px de alto).
  - `pantalla`: el gráfico ocupa todo el lienzo y la persona no se ve mientras dura. Para la idea que necesita todo el espacio (una comparación de dos columnas, un sistema con varios actores) o que cierra una sección. Una o dos piezas chicas (un rótulo y un logo, una frase corta) no llenan la zona segura (en un reel, 950 × 980 px): van en `banda`, o el `contenido` suma lo que de verdad acompaña a la idea, dibujado (la acción que se pide, la cosa de la que se habla). No se elige `pantalla` para después rellenarla con una tarjeta.
- `golpes`: cada parte que aparece, anclada a la palabra que la nombra (nunca a un segundo escrito a mano), con cuatro claves: `en` (el ancla), `que` (qué aparece y cómo), `pictograma` (opcional: si en ese golpe aparece un pictograma del motor, su nombre en el catálogo, o una lista de nombres; `""` o nada si no aparece ninguno) y `texto` (las palabras que se leen en pantalla en ese golpe, tal como van escritas, con su ortografía completa: tildes, ñ y signos; `""` si no muestra palabras). La imagen va primero y el texto es su rótulo corto (1 a 3 palabras), no un renglón suelto. Si el estilo de gráficos del video dibuja con pictogramas (su `estilo.md` trae `pictogramas_min`), esa parte de los golpes tiene que llevar uno, salvo en las formas `frase`, `cta` y `pregunta`; si el estilo muestra las cosas de otra manera (piezas de interfaz, ilustraciones), en `que` se describe la pieza y `pictograma` se usa solo donde de verdad va un ícono. El pictograma se busca con Grep en `_sistema/hyperframes/iconos/CATALOGO.txt` por lo que la cosa es, en inglés y con varias palabras (programador → `code`, `laptop`, `terminal-window`; esperar → `clock`, `hourglass`; pagar → `money`, `coins`), y se elige el que se reconoce al instante sin rótulo. Un gráfico no lleva más golpes de los que entran: 4 en una franja, 4 en un panel, 5 a pantalla completa; si la idea tiene más partes, son dos gráficos. Tres reglas de tiempo:
  - Nada entra antes de nombrarse. El espectador que ve aparecer algo que la persona todavía no dijo se distrae: no sabe qué es. Si la oración tarda en llegar a la palabra, el gráfico empieza más tarde y mientras tanto se ve a la persona; no se ancla el primer elemento a la primera palabra de la oración para "tener algo en pantalla". Un título o un marco que solo anuncia lo que viene tampoco entra antes.
  - El primer golpe cae en el primer medio segundo de la ventana: un gráfico no aparece vacío. La ventana (el `desde` del momento, o el del gráfico) empieza en la palabra de ese primer golpe.
  - Después del último golpe la ventana sigue al menos 1,5 s: lo último que aparece tiene que alcanzar a leerse. Cómo se cumple la del último golpe, en este orden: (1) alargar el `hasta` del gráfico: sin panel puede pasar el fin de su momento, hasta 0,3 s antes de que empiece el gráfico siguiente; (2) si no alcanza (o el gráfico tiene panel y el momento siguiente no se puede correr), anclar ese golpe a una palabra anterior de la misma frase. El segundo real de cada palabra está en `palabras` (`texto`, `montaje_inicio`) de `montaje/cortes.json`; el `desde_s` de un ancla es solo desde dónde se busca la palabra, y lo anclado entra 0,1 s antes de ella.
- `desde` y `hasta` (opcionales): si el gráfico no dura todo el momento. Con panel no se usan: la persona baja y sube con el momento, así que la ventana del gráfico es la del momento, y es el momento el que empieza en la palabra del primer golpe.

El ejemplo muestra la forma del dato. No se copia su contenido en ningún video.
