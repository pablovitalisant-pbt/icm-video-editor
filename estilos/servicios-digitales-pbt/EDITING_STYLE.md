# EDITING_STYLE — Servicios Digitales PBT

Cómo se edita un video con el estilo "Servicios Digitales PBT". Gramática sacada de `referencias/alex-hormozi-21flGkcZO3A` (análisis: `reference-visual.json`, `reference-audio.json`, `reference-narrative.json` en `analisis/`); identidad de marca en `marca/marca.json` (A-011). Formatos: reel (perfil `_sistema/formatos/reel.md`); largo, cuando se construya (A-013).

Cómo leer las reglas:
- Son generales y condicionales: "cuando pasa X, se hace Y". Nada se agrega "porque sí": cada cambio de imagen, texto o sonido cumple una función (v2 §33.4).
- La estructura del video NO sale de aquí: la decide B05 con el raw (A-015). Aquí está cómo se edita cada tipo de tramo cuando aparece.
- Entre corchetes, el ejemplo del referente en segundos, para contrastar la regla con un caso real.
- Los números marcados "(ajustar en el primer render)" son la traducción inicial a 1080 × 1920 y se corrigen con lo que se mida en B12.

## 1. Identidad visual

- Base: la persona hablando a cámara sobre su fondo real, con luz y color naturales (sin looks ni filtros) [TH_A, todo el video].
- Gráficos sobre fondo oscuro de marca `fondo_oscuro` #111111 para ideas, marcos y datos [fondo azul marino #131627 del referente]; sobre fondo claro `fondo_claro` #F9F9F9 cuando se muestra un documento o herramienta concreta [roadmap en blanco, 321-348 s].
- Un solo acento de énfasis por pantalla: `acento_principal` #F26522 (naranja). Lo secundario (círculos, íconos, formas) en `acento_secundario` #E1BFB3. Texto blanco sobre oscuro, #1A1C1C sobre claro. Negativo #D7263D, positivo #25D366.
- Tipografías: Archivo Narrow 700 en MAYÚSCULAS para lo grande (línea fuerte de la frase clave, cifras, títulos); Hanken Grotesk 400/700 para lo chico (línea de contexto, textos de diagramas, listas, rótulos).
- Sin marca de agua permanente [el referente no la usa]. El logo aparece solo en el llamado a la acción o el cierre.

## 2. Ritmo

- Cambio de imagen = corte, jump cut, entrada o salida de frase clave, contador, gráfico o panel.
- Arranque (gancho + prueba + promesa): un cambio cada 0,9-2,5 s y 4-11 palabras por plano [0-38,8 s: 0,88 / 1,39 / 2,53 s por cambio].
- Desarrollo: un cambio cada 4-16 s y 15-60 palabras por plano; las historias son los tramos más quietos [historia 13 s por cambio].
- Llamado a la acción: vuelve a densidad de arranque [CTA 1,9 s por cambio].
- Reel: todo el video usa la densidad de arranque (perfil reel).
- Dónde cae el cambio: ~0,1 s antes de la primera palabra de la idea nueva, casi siempre dentro de ±0,2 s [61 de 70]. Sigue las ideas, no la puntuación: la mayoría cae dentro de una oración [62 %].
- Palabras enfatizadas atraen cambios pero no mandan [29 % de los cambios en énfasis].

## 3. Tratamiento por función narrativa (A-015)

Se aplica a cada tramo que B05 marque con su función. Si la función no está en el video, su regla no se usa.

| Función | Cómo se edita |
|---|---|
| HOOK | Desde el primer cuadro: entrada con desenfoque a nítido en 0,1 s [0,0-0,1 s], frase clave palabra por palabra, contador si se dice una cifra, drop o golpe grave en la frase fuerte [3,75 s]. Densidad máxima (~1 s por cambio). |
| PRUEBA (cifras, autoridad) | Cada cifra = un cambio: contador que cuenta hasta la cifra dicha + etiqueta en `acento_principal`; captura o b-roll que la respalde si existe; golpe grave en cada corte a otra imagen [4,4-21,1 s]. |
| PROMESA / loop abierto | Frase clave con la línea que abre el loop en `acento_principal`; ping al aparecer [37,7 s "guess what? they're not the same"]. |
| CONTEXTO, PROBLEMA, PUNTO | Gráfico a pantalla completa que se arma en el orden de la narración (marco de dos opuestos = dos columnas) [diagrama 62,7-64,7 s]. "Número uno" = rótulo del número. |
| HISTORIA | Pocos cambios: jump cuts y alguna frase clave en el momento clave; sin efectos [79-118 s]. |
| DEMOSTRACION | Datos reales en pantalla: panel con capturas o lista que se arma fila por fila, brillo para señalar el elemento del que se habla [181,8-183,1 s; 498,97 s]. |
| CONTRASTE / negación | X en `negativo` sobre lo que se descarta; flecha `negativo` abajo / `positivo` arriba [70,9 s; 159,8 s]. |
| REVELACION / concepto con nombre | Gráfico o tarjeta con el nombre del concepto en grande [QUALUME 435 s; VERTICAL VALUE 469-476 s]. |
| CTA | Rótulo de enlace (sección 6) + logo; densidad de arranque; whoosh al volver a la persona [321-359 s]. |
| PASOS | Lista con viñetas al lado (o arriba en reel) de la persona, renglón por renglón con la voz [585,5-599 s]. |
| PAYOFF | Frase clave final en golpes paralelos: cada golpe es una línea nueva [599,8 s]. |
| Cierre del video | Fundido a negro de 0,3-0,5 s con sonido de cierre [620,6 s]. |

## 4. Reglas de edición

- Cortar en el inicio de una idea nueva (sección 2).
- Cambio de encuadre: con dos cámaras se alterna de cámara cada 10-15 s en inicio de frase [cámara B: 6 veces, tramos de 10-15 s]. Con una sola cámara (como el raw del piloto) se reemplaza por jump cut de encuadre 100 % ↔ 115-125 % en el inicio de una frase. Nunca dos jump cuts seguidos en el mismo sentido [8 jump cuts, nunca dos seguidos].
- Zoom animado de énfasis: hasta ~125 % en 0,6-0,9 s con freno al final, cuando la persona muestra un objeto o dice la frase más fuerte; raro: como máximo uno por reel [231,3-232,2 s].
- Siempre se vuelve a la persona después de un gráfico, captura o b-roll [casi todos los bloques de gráficos terminan en "vuelta a cámara"].
- B-roll: cuando se habla de algo que se puede mostrar. Prioridad: material del raw → material autorizado → generado (v2 §43). El b-roll grabado con cámara en mano conserva su movimiento [322-360 s].
- Silencios: se cortan las pausas de más de 0,3 s entre palabras; solo queda una pausa más larga (hasta ~0,6 s) antes de un remate [el referente: mediana 0 s, 90 % de las pausas bajo 0,2 s, 44 de más de 0,6 s en 10 min].

## 5. Frases clave (captions)

- No son subtítulos continuos: aparecen solo en ideas clave (gancho, cifras, conclusiones, loops). En el arranque, más de la mitad del tiempo hay algún texto en pantalla (frase clave, contador o título de gráfico) [estimado mirando 0-38,8 s].
- Dos niveles: línea chica de contexto (Hanken Grotesk 400, tipo oración, blanco) + línea fuerte (Archivo Narrow 700, MAYÚSCULAS, `acento_principal`); o solo la línea fuerte ["What type of content / SHOULD YOU MAKE", 0,1-1,6 s].
- Qué va en la línea fuerte: la palabra o frase que carga la idea (la cifra, la contradicción, el sustantivo o verbo clave); el resto de la oración va en la línea chica o no se escribe ["NOT NECESSARILY / GETS THE MOST REACH", "at my / BOOK LAUNCH"].
- Tamaños en reel (ajustar en el primer render): línea fuerte 100-120 px de alto de letra, máximo 3 palabras por línea y 2 líneas; línea chica 48-56 px. Sombra suave negra (40 %, desenfoque ~12 px) para que se lea sobre cualquier fondo.
- Posición: reel, banda y 1000-1240 centrada (perfil reel); largo, abajo al centro (75-85 % del alto).
- Entrada: palabra por palabra, cada una en el inicio de la palabra dicha, en su lugar final (la línea ya está compuesta y centrada), con fundido + desenfoque de 2-3 cuadros; si la línea crece, se re-centra suave [0,1-1,1 s; 161,3-162,5 s].
- Salida: se apaga en 1-2 cuadros con desenfoque cuando empieza la frase siguiente [1,7 s].

## 6. Texto en pantalla (distinto de las frases clave, C-4)

- Contador: cifra enorme (Archivo Narrow 700, blanco, sombra suave) que entra con desenfoque y cuenta rápido hacia arriba hasta la cifra dicha; su etiqueta en `acento_principal` debajo o encima [1,7-2,7 s; 410,8-411,9 s].
- Títulos de gráficos: Archivo Narrow 700 MAYÚSCULAS en `acento_principal`; textos secundarios en Hanken Grotesk blanco; dentro de un párrafo, las palabras clave en `acento_principal` [tuit 453-469 s].
- Rótulos de diagramas: máquina de escribir (sección 7).
- Tarjeta de título (nombre de un concepto o recurso): foto + título grande + subtítulo chico, arriba a la izquierda en largo; arriba al centro en reel [397,8 s].
- Rótulo de enlace (CTA): igual al botón de la web: caja `acento_principal`, radio 4 px, texto blanco Hanken Grotesk 700 MAYÚSCULAS con espaciado 0,1 em; la caja crece de izquierda a derecha con el texto [355,6-358,3 s].
- Aviso legal: texto blanco muy chico abajo al centro, solo si el tema lo pide [~79 s].

## 7. Motion graphics y animación

- Gráficos a pantalla completa: nunca aparecen completos; sus partes entran en el orden de la narración. Bloques de 5-8 s típicos (2-35 s) en largo; en reel, de 2-4 s para mantener la densidad.
- Asentamiento: al entrar, el gráfico está a ~105 % y baja a 100 % en ~0,4 s con freno; después queda quieto [62,7-63,1 s].
- Pop con rebote: círculos e íconos crecen 0 → ~110 % → 100 % en ~0,25 s; una foto dentro de un círculo sube desde abajo con máscara [161,27-161,53 s].
- Escalonado: filas o ítems de una lista entran de a uno, 0,1-0,15 s entre sí, cada uno en 0,2-0,3 s [181,8-183,1 s].
- Máquina de escribir: letra por letra, ~25 caracteres por segundo [62,8-63,4 s].
- Brillo: barrido de luz sobre un elemento para señalarlo mientras se habla de él [498,97 s].
- Documento en perspectiva (3D) que la cámara recorre y en el que se acerca a un detalle: para mostrar una herramienta o recurso completo [321-348 s].
- Íconos de línea (Material Symbols Outlined) en blanco o `acento_secundario`; formas de fondo en `acento_secundario`.

## 8. Transiciones

- Entre planos: corte seco, siempre [70 eventos: ningún barrido ni deslizamiento].
- Transición de luz (destello o quemado de película, ~0,3 s) solo para entrar a un bloque grande de gráficos; como máximo una por reel [38,57-38,9 s].
- Fin: fundido a negro (0,3-0,5 s).

## 9. Diseño sonoro

- Los efectos arrancan exactamente con el cambio de imagen (±0,05 s) [mediana −9 ms].
- Golpe grave (~0,3 s, 20-150 Hz): en cada corte a otro tipo de imagen o entrada de gráfico durante el arranque; no en los jump cuts [7,95 / 10,50 / 13,55 / 19,75 / 25,55 / 38,55 s].
- Drop con retumbo (~2,7 s): una vez, en la frase más fuerte del gancho [3,75 s].
- Ping (tono corto) o click al aparecer una frase clave o una cifra [2,80 / 7,15 / 20,25 / 23,95 s]; tics seguidos mientras corre un contador [5,6-6,6 s].
- Whoosh corto al volver de un bloque de gráficos o b-roll a la persona [140,85 / 359,15 s].
- Sonido de cierre con el fundido final [620,65 s].
- Fuera del arranque, casi sin efectos: la voz queda sola [4 efectos en 580 s]. En reel (todo arranque) se usan con la frecuencia del arranque, pero solo en cambios de tipo de imagen, cifras y frases clave.
- Nivel: por debajo de la voz; solo el drop del gancho puede pasarla.
- Foley real de la escena se conserva [libros, 230-236 s].

## 10. Música

- Sin música de fondo [el resto quedaba 35,6 dB bajo la voz y sin notas: no hay música audible].

## 11. Voz

- Sonoridad integrada −16,7 LUFS (±1), rango 3-4 LU (compresión fuerte y pareja), pico verdadero ≤ −1 dBTP [referente: −16,7 LUFS, 3,5 LU, −0,1 dBTP].
- Si el raw viene bajo (el del piloto: −29,1 LUFS), se sube y se comprime hasta lo de arriba.

## 12. Paneles y pantalla dividida

- Persona + panel: cuando se muestran datos, ejemplos o una colección mientras se habla (capturas, lista de videos, cifras). En largo, la persona se corre a un tercio y el otro lado se oscurece casi a negro; en reel, el panel va arriba y la persona debajo (perfil reel). El panel se arma escalonado y queda mientras se habla del tema [183-278 s, 30-50 s en largo].
- Persona + lista o gráfico al costado: para pasos, viñetas o un gráfico chico [585-605 s].
- No hay pantalla dividida entre dos personas [no observado].

## 13. Quitar el fondo

- Persona recortada delante de un muro de capturas o ejemplos: cuando se habla de una colección entera ("todos estos videos") [33-38,6 s]. Poco frecuente.

## 14. B-roll

- Para mostrar lo que se nombra: capturas de la web o de redes, fotos o filmaciones del propio dueño del estilo, a pantalla completa; puede llevar contador o frase clave encima [4-21 s].
- Capturas con deriva lenta (zoom o paneo suave) mientras están en pantalla.

## 15. Color

- Persona: color natural, exposición y balance de blancos corregidos a neutro; sin looks.
- Gráficos: solo colores de la marca por rol (sección 1). Máximo un acento de énfasis por pantalla.

## 16. Composición

- Reel: zonas seguras, bandas y diseños de `_sistema/formatos/reel.md`.
- Largo: persona centrada; en reencuadres ocupa ~40 % a un lado; frase clave abajo al centro; panel a la derecha ~30 %; gráficos centrados con márgenes amplios y mucho espacio vacío.

## 17. Zoom y punch-in

- Jump cut de encuadre 100 % ↔ 115-125 % (sección 4); corte seco, sin animación.
- Zoom animado de énfasis (sección 4): uno como máximo por reel.
- Capturas y documentos: deriva lenta mientras están en pantalla.

## 18. Qué NO hacer

- Barridos, deslizamientos o transiciones de plantilla entre planos.
- Subtítulos continuos palabra por palabra durante todo el video.
- Música de fondo.
- Efectos de sonido en los jump cuts o sin un cambio de imagen que los justifique.
- Más de un color de énfasis por pantalla; colores fuera de la marca (salvo negativo/positivo).
- Emojis.
- Texto, cifras o caras fuera de las zonas seguras del formato.
- Un texto que dura menos que lo que toma leerlo (prueba de legibilidad, v2 §40).
- Copiar el contenido del referente (temas, cifras, historias): de él se toma solo la gramática.

## 19. Excepciones

- El foley real de la escena se conserva aunque no sea un efecto diseñado.
- El b-roll grabado en mano conserva su movimiento.
- El aviso legal chico solo aparece si el tema lo pide.

## 20. Traducción del referente al formato reel (resumen)

| En el referente (largo 16:9) | En este estilo, reel 9:16 |
|---|---|
| Densidad alta solo en los primeros 39 s | Densidad de arranque en todo el reel |
| Cámara B lateral cada 10-15 s | Con una cámara: jump cut 100 % ↔ 115-125 % |
| Frase clave abajo al centro | Banda y 1000-1240, fuera del 35 % de abajo |
| Panel a la derecha (~30 %) | Panel arriba (y 270-960), persona debajo |
| Amarillo #F8FF30 / azul marino #131627 / morado #6604EF | Naranja #F26522 / #111111 / beige #E1BFB3 |
| Tipografía extra negrita del referente | Archivo Narrow 700 (títulos) y Hanken Grotesk (texto), de la web |
| Rótulo de enlace en caja morada | Botón de la web: caja naranja, texto blanco |
| Sin música, efectos concentrados en el arranque | Igual: sin música; efectos con la frecuencia del arranque |
