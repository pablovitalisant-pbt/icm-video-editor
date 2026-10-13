# EDITING_STYLE — Alex Hormozi

Cómo se edita un video con el estilo "Alex Hormozi". Estilo pensado para contenido largo (16:9, perfil `_sistema/formatos/largo.md`), con su traducción a reel (sección 20). Gramática sacada de una referencia: `referencias/alex-hormozi-21flGkcZO3A` ("How to become rich with social media (my exact playbook)", 621 s, 16:9; análisis en `analisis/reference-visual.json`, `reference-audio.json`, `reference-narrative.json`) y de sus medidas juntas en `medidas.json` (una sola referencia: cada rango es un solo valor). No tiene marca (A-043): los colores y letras de aquí son los del estilo; la marca de cada video los reemplaza.

Cómo leer las reglas:
- Son generales y condicionales: "cuando pasa X, se hace Y". Nada se agrega porque sí: cada cambio de imagen, texto o sonido cumple una función.
- La estructura del video NO sale de aquí: la decide B05 con el material (A-015). Aquí está cómo se edita cada tipo de tramo cuando aparece.
- Entre corchetes, el ejemplo de la referencia con su segundo (`[alex-hormozi-21flGkcZO3A 3,75 s]`; abreviado `[ah 3,75 s]`).
- Los tamaños en píxeles marcados "(ajustar en el primer render)" no se midieron.
- El look de los gráficos lo da el estilo de gráficos que se elige para cada video (A-022). De las secciones 1, 5, 6, 7, 12 y 15 se usa cuándo y cuánto apoyo visual lleva cada función, no cómo se ve.

## 1. Identidad visual

- Base: la persona hablando a cámara sobre su fondo real, con luz y color naturales, plano medio centrado [ah TH_A, todo el video].
- Cuando una idea necesita apoyo, se sale de la persona a un gráfico a pantalla completa sobre fondo oscuro liso, y se vuelve a ella [ah 62,66-64,70 s].
- Colores por rol medidos en la referencia (aproximados, `reference-visual.json` → `colores_observados`): fondo de gráficos azul marino #131627, acento principal amarillo limón #F8FF30 (frases clave y títulos), acento secundario morado #6604EF (círculos, íconos, rótulos), texto blanco, negativo rojo ~#C40F22, positivo verde ~#1EE318. Un solo acento de énfasis por pantalla.
- Letras: títulos y línea fuerte en una sans extra negrita en MAYÚSCULAS (en el estilo, Archivo SemiCondensed 900, la más gruesa de `_sistema/fuentes/`); texto chico en sans de peso medio en tipo oración (Hanken Grotesk).
- Sin marca de agua permanente [ah: no hay].

## 2. Ritmo

Medido (`medidas.json`): 9,47 cambios de imagen por minuto, uno cada 6,27 s, 23,8 palabras por plano; 6,76 eventos de corte o animación por minuto con mediana de 5,74 s entre ellos; 7,2 % del tiempo quieto.

- Cambio de imagen = corte, cambio de cámara, jump cut, entrada o salida de frase clave, contador, gráfico o panel.
- Cuando el tramo es de ARRANQUE (gancho, prueba, promesa: en la referencia los primeros 38,8 s, 6,2 % del video), se hace un cambio cada 0,9-2,5 s y 4-11 palabras por plano [ah gancho 0,88 s, credenciales 1,39 s, promesa 2,53 s por cambio].
- Cuando el tramo es de DESARROLLO, un cambio cada 4-16 s y 15-60 palabras por plano; cuanto más personal (historia, desafío), más quieto [ah historia 13 s, desafío 15,9 s por cambio].
- Cuando aparece un llamado a la acción en medio del video, vuelve la densidad de arranque [ah CTA intermedio 1,91 s por cambio, 321-359 s].
- Cada 30-60 s entra un recurso nuevo que sostiene la atención: gráfico, panel, cambio de cámara, loop abierto, numeración [ah `patron_de_retencion`; un bloque de gráficos cada ~40 s].
- Dónde cae el cambio: ~0,1 s antes de la primera palabra de la idea nueva; 61 de 70 dentro de ±0,2 s, 51 de 70 antes de la palabra [ah `sincronia_palabra`]. Sigue las ideas, no la puntuación: 62 % de los cambios caen dentro de una oración (`ritmo.cambios_entre_oraciones_pct` 37,8).
- Palabras enfatizadas atraen cambios pero no mandan (`ritmo.cambios_en_enfasis_pct` 28,6).

## 3. Tratamiento por función narrativa (A-015)

Se aplica a cada tramo que B05 marque con su función. Si la función no está en el video, su regla no se usa.

| Función | Cómo se edita |
|---|---|
| HOOK | Desde el primer cuadro: frase clave que entra palabra por palabra, contador si se dice una cifra, drop en la frase que contradice lo esperado. Un cambio cada ~1 s [ah 0-4,4 s; drop 3,75 s]. |
| PRUEBA (cifras, autoridad) | Cada cifra = un cambio: contador que cuenta hasta la cifra dicha + su etiqueta; captura o b-roll que la respalde si el material lo trae; golpe grave en cada corte a otra imagen [ah 4,4-21,1 s]. |
| PROMESA / loop abierto | Frase clave con la línea que abre el loop; ping al aparecer; puede entrar con transición de luz al primer bloque de gráficos [ah 37,7 s; luz 38,67 s]. |
| PUNTO numerado / CONTEXTO | Rótulo del número ("número uno") y gráfico a pantalla completa que se arma en el orden de lo dicho; dos opuestos = dos columnas [ah 38,8-79,1 s; diagrama 62,7 s]. |
| HISTORIA | Casi sin edición: cambio de cámara o jump cut cada 10-15 s y nada más; sin efectos [ah 79,1-118,2 s, 13 s por cambio]. |
| DEMOSTRACION | Datos reales en pantalla: panel al costado con la persona reencuadrada, filas que entran escalonadas, brillo sobre lo que se nombra; el panel queda 30-50 s mientras se habla del tema [ah 181,7-278,4 s]. |
| CONTRASTE / negación | X en negativo sobre lo que se descarta; flecha negativo abajo / positivo arriba [ah 70,94 s; 159,8 s]. |
| CTA intermedio | Densidad de arranque: b-roll o documento en 3D que la cámara recorre, frases cortas, rótulo del enlace que crece con el texto, whoosh al volver a la persona [ah 321,3-359,5 s]. |
| REVELACION / concepto con nombre | Gráfico o tarjeta con el nombre del concepto en grande; contador si hay cifras [ah 380,2-441,1 s; 410,8 s]. |
| MATIZ (responde una objeción) | Gráficos de apoyo cada ~10 s (tuit, cita, ejemplo) y vuelta a la persona [ah 441,1-532,8 s]. |
| DESAFIO | El tramo más quieto: la persona sola, a lo sumo un jump cut [ah 532,8-580,4 s, 15,9 s por cambio]. |
| PASOS | Lista al costado de la persona reencuadrada, renglón por renglón con la voz [ah 585,5-599,9 s]. |
| PAYOFF | Frase clave en golpes paralelos: cada golpe una línea nueva [ah 599,8 s]. |
| Cierre | Fundido a negro con sonido de cierre [ah 620,62 s]. |

## 4. Reglas de edición

- Cortar en el inicio de una idea nueva (sección 2).
- Cuando hay dos cámaras, se pasa a la cámara B al inicio de una frase y se queda 10-15 s; en la referencia, 6 veces en 621 s [ah 79,01 / 109,64 / 149,12 / 243,61 / 495,03 / 599,90 s].
- Cuando hay una sola cámara, el cambio de cámara se reemplaza por jump cut de encuadre (sección 17).
- Siempre se vuelve a la persona después de un gráfico, captura o b-roll [ah casi todos los bloques terminan en "vuelta a cámara"].
- B-roll y capturas: cuando se habla de algo que se puede mostrar y el material lo trae (sección 14). Lo que el material no trae no se inventa.
- Silencios: se cortan las pausas largas; el habla queda a ~3,8 palabras por segundo (`habla.palabras_por_s` 3,8), con el 90 % de las pausas en 0,2 s o menos (`habla.pausa_p90_s`) y la mediana en 0 s; quedan ~18 pausas de más de 0,3 s por minuto (`habla.pausas_mas_03_por_min` 18,3), y las de más de 0,6 s solo antes de un remate [ah 44 de más de 0,6 s en 621 s, máximo 2,1 s].

## 5. Frases clave (captions)

- Subtítulos continuos: NO. El texto aparece solo en ideas clave (gancho, cifras, conclusiones, loops) [ah `no_observado`: "subtitulos continuos durante todo el video"].
- Dos niveles: línea chica de contexto (peso medio, tipo oración, blanca) + línea fuerte (extra negrita, MAYÚSCULAS, acento principal); o solo la fuerte [ah "What type of content / SHOULD YOU MAKE", 0,1-1,6 s].
- Línea fuerte: la palabra o frase que carga la idea (la cifra, la contradicción, el sustantivo o verbo clave) [ah "NOT NECESSARILY / GETS THE MOST REACH", 2,74 s].
- Cuándo: en el arranque, casi siempre hay algún texto en pantalla; en el desarrollo, solo en frases que cierran una idea o en golpes del remate [ah 0-38,8 s; 599,8 s].
- Posición en largo: abajo al centro, 75-85 % del alto (perfil largo). Línea fuerte ~80 px de alto de letra, línea chica ~40 px (ajustar en el primer render).
- Entrada: palabra por palabra, cada una en el inicio de la palabra dicha, en su lugar final, con fundido y desenfoque de 2-3 cuadros [ah 0,1-1,1 s].
- Salida: se apaga en 1-2 cuadros con desenfoque cuando empieza la frase siguiente [ah 1,7 s].

## 6. Texto en pantalla (distinto de las frases clave)

- Contador: cifra enorme blanca que entra con desenfoque y cuenta rápido hasta la cifra dicha, con su etiqueta en el acento principal [ah 1,67-2,74 s; 410,8-411,9 s]. Medido: 0,58 por minuto (`visual.CONTADOR`).
- Títulos de gráficos en MAYÚSCULAS extra negrita en el acento principal; textos secundarios blancos; dentro de un párrafo, las palabras clave en el acento [ah tuit 453-469 s].
- Tarjeta de título (nombre de un concepto o recurso): foto + título grande + subtítulo chico, arriba a la izquierda [ah 397,8 s].
- Rótulo de enlace: texto en MAYÚSCULAS dentro de una caja del acento secundario, abajo a la izquierda; la caja crece de izquierda a derecha con el texto [ah 355,6-358,3 s]. Medido: 0,29 por minuto (`visual.ROTULO_ENLACE`, todo dentro del CTA).
- Aviso legal: texto blanco muy chico abajo al centro, solo si el tema lo pide [ah ~79 s].

## 7. Motion graphics y animación

- Cuando una idea se explica mejor dibujada, gráfico a pantalla completa; en la referencia ~15 bloques en 621 s (uno cada ~40 s), de 2 a 35 s, típico 5-8 s [ah `elementos.grafico_pantalla_completa`].
- Nunca aparece completo: sus partes entran en el orden de lo dicho (`visual.GRAFICO_SE_ARMA`, `visual.PANEL_SE_ARMA`) [ah 43,24-55,89 s].
- Asentamiento: al entrar, a ~105 % y baja a 100 % en ~0,4 s con freno; después queda quieto [ah 62,7-63,1 s]. Los gráficos armados quedan fijos: 32 tramos quietos en 621 s [ah `tramos_quietos`].
- Pop con rebote: círculos e íconos crecen 0 → ~110 % → 100 % en ~0,25 s [ah 161,27-161,53 s].
- Escalonado: filas de una lista o panel entran de a una, 0,1-0,15 s entre sí, cada una en 0,2-0,3 s [ah 181,8-183,1 s].
- Máquina de escribir para rótulos de diagramas, ~25 caracteres por segundo [ah 62,8-63,4 s; 381,95 s].
- Brillo: barrido de luz sobre un elemento mientras se habla de él (`visual.BRILLO` 0,19 por minuto) [ah 498,97 s].
- Documento en perspectiva (3D) que la cámara recorre y en el que se acerca a un detalle, para mostrar una herramienta o recurso completo (`visual.MOV_3D` 0,97 por minuto, todo dentro del CTA) [ah 321,6-348 s].

## 8. Transiciones

Medido (`medidas.json` → `transicion`): `CORTE_SECO` 5,12 por minuto; `TRANS_LUZ`, `TRANS_DESENFOQUE` y `TRANS_NEGRO` 0,097 por minuto cada una (una vez en el video).

- Entre planos: corte seco, siempre [ah 53 de 56 cambios de imagen].
- Transición de luz (`luz`, ~0,3 s): una sola vez, para entrar al primer bloque grande de gráficos después de la promesa [ah 38,67 s].
- Desenfoque (`desenfoque`): una sola vez, para entrar a un gráfico que explica la idea central de un tramo [ah 291,19 s].
- Fin: `fundido_negro` de 0,3-0,5 s [ah 620,62 s].
- Ni barridos ni deslizamientos [ah `no_observado`].

## 9. Diseño sonoro

Medido: 1,45 efectos por minuto (`efectos.por_min`); 11 de los 15 efectos están en los primeros 40 s. Nombres de `sonidos/efectos/kit.json`.

- Los efectos arrancan con el cambio de imagen (mediana −9 ms) [ah `efectos.sincronia`].
- `golpe_grave`: en cada corte a otro tipo de imagen o entrada de gráfico durante el arranque; no en los jump cuts (`sonido.GOLPE_GRAVE` 0,58 por minuto) [ah 7,95 / 10,50 / 13,55 / 19,75 / 25,55 / 38,55 s].
- `drop`: una vez, en la frase más fuerte del gancho (`sonido.DROP_BOOM` 0,097 por minuto) [ah 3,75 s].
- `ping` cuando aparece una frase clave o una cifra (`sonido.PING` 0,19 por minuto) [ah 2,80 / 20,25 s]; `click` cuando aparece texto o arranca un contador (`sonido.CLICK` 0,29 por minuto) [ah 7,15 / 23,95 / 353,60 s]; `tics` mientras corre un contador [ah 5,6-6,6 s].
- `whoosh` al volver de un bloque de gráficos o b-roll a la persona (`sonido.WHOOSH` 0,19 por minuto) [ah 140,85 / 359,15 s].
- `cierre` con el fundido final (`sonido.CIERRE`) [ah 620,65 s].
- Fuera del arranque y del CTA, casi sin efectos: la voz queda sola [ah 4 efectos en 580 s].
- Nivel: por debajo de la voz; solo el `drop` del gancho puede pasarla.
- El sonido real de la escena (foley) se conserva [ah libros, 230-236 s].

## 10. Música

- Sin música de fondo. Dato: `reference-audio.json` → `musica.hay` = false (lo que queda sin la voz está 35,6 dB bajo ella, sin notas: `voz.sobre_fondo_db` 35,6; `musica.cobertura` 0), y Pablo lo confirmó el 2026-10-11 (`musica_declarada: no` en `ingesta.json`).

## 11. Voz

- Sonoridad integrada −14,0 LUFS (ajuste de Pablo, 2026-10-11: la voz más arriba; la referencia mide −16,7), rango 3-4 LU (compresión fuerte y pareja), pico verdadero ≤ −1 dBTP.
- Voz expresiva y rápida: 3,8 palabras por segundo, habla el 65 % del tiempo (`habla.tiempo_hablando_pct`).
- Si el material viene bajo, se sube y se comprime hasta lo de arriba.

## 12. Paneles y pantalla dividida

- Cuando se muestran datos, ejemplos o una colección mientras se habla, la persona se corre a un tercio y el panel ocupa el otro lado (~30 % a la derecha), que se oscurece casi a negro; el panel se arma escalonado y queda 30-50 s [ah 181,71-278,38 s; 381,95 s].
- Cuando hay pasos o una lista corta, la lista va al costado de la persona reencuadrada [ah 585,55-605,74 s].
- No hay pantalla dividida entre dos personas [ah `no_observado`].

## 13. Quitar el fondo

- Cuando se habla de una colección entera ("todos estos videos"), la persona recortada delante de un muro de capturas o ejemplos; poco frecuente [ah 33,67-38,6 s].

## 14. B-roll

- Cuando se nombra algo que existe en el material (capturas, fotos, otras filmaciones de quien habla), a pantalla completa; puede llevar contador o frase clave encima [ah 4-21 s; 321,6-359 s].
- Capturas con deriva lenta (zoom o paneo suave) mientras están en pantalla.
- El b-roll filmado en mano conserva su movimiento (`visual.SIN_EDICION`) [ah 326-345 s].
- Lo que el material no trae no se inventa (A-040).

## 15. Color

- Persona (ajuste de Pablo, 2026-10-11): color fresco, vibrante y luminoso, nunca apagado ni oscurecido. Objetivo: luma media 0,46, contraste 0,82, saturación 0,44, temperatura 0,0 (neutra), tinte −0,03, a fuerza 1,0. (La referencia mide un plano oscuro: luma 0,293, contraste 0,677, saturación 0,354; no se sigue.)
- Gráficos: solo los colores por rol (sección 1). Máximo un acento de énfasis por pantalla.

## 16. Composición

- Largo (perfil `largo`): persona centrada; en reencuadres ocupa ~40 % a un lado; frase clave abajo al centro; panel a la derecha ~30 %; gráficos centrados con márgenes amplios y mucho espacio vacío [ah `composicion_16_9`].
- Reel: sección 20.

## 17. Zoom y punch-in

Medido: `JUMP_CUT` 0,58 por minuto, `ZOOM_ANIMADO` 0,097 por minuto.

- Jump cut de encuadre (zoom `golpe`): plano normal ↔ plano cerrado (~115-125 %) al inicio de una frase, sin animación; nunca dos seguidos en el mismo sentido [ah 78,01 / 535,20 s; 8 en 621 s].
- Zoom animado (zoom `suave`): hasta ~125 % en 0,6-0,9 s con freno, cuando la persona muestra un objeto o dice la frase más fuerte de un tramo; como máximo uno cada ~10 min [ah 231,3-232,2 s].
- Cámara `empuje`, `paneo` o `temblor` sobre la persona: no se usan [ah: cámara fija].
- Capturas y documentos: deriva lenta mientras están en pantalla.

## 18. Qué NO hacer

- Barridos, deslizamientos o transiciones de plantilla entre planos.
- Subtítulos continuos durante todo el video.
- Música de fondo.
- Efectos en los jump cuts o sin un cambio de imagen que los justifique; efectos en historias o desafíos.
- La densidad del arranque durante todo un largo.
- Más de un color de énfasis por pantalla.
- Emojis.
- Texto, cifras o caras fuera de la zona segura del formato.
- Un texto que dura menos que lo que toma leerlo.
- Copiar el contenido de la referencia (temas, cifras, historias): de ella se toma solo la gramática.

## 19. Excepciones

- El foley real de la escena se conserva aunque no sea un efecto diseñado.
- El b-roll filmado en mano conserva su movimiento.
- El aviso legal chico solo aparece si el tema lo pide.
- Un CTA en medio del video vuelve a la densidad de arranque (sección 2).

## 20. Traducción de la referencia a cada formato

| En la referencia (16:9, 621 s) | Largo 16:9 | Reel 9:16 |
|---|---|---|
| Densidad alta solo en los primeros 38,8 s | Igual: arranque denso, desarrollo 4-16 s por cambio | Densidad de arranque en todo el reel |
| Cámara B cada 10-15 s | Igual si hay dos cámaras; si no, jump cut | Jump cut 100 % ↔ 115-125 % |
| Frase clave abajo al centro (75-85 %) | Igual | Banda y 1000-1240 (perfil reel) |
| Panel a la derecha (~30 %), persona a un tercio | Igual | Panel arriba (y 270-960), persona debajo |
| Gráficos a pantalla completa cada ~40 s | Igual | Bloques de 2-4 s |
| Efectos concentrados en el arranque y el CTA | Igual | Con la frecuencia del arranque, solo en cambios de tipo de imagen, cifras y frases clave |
| Sin música | Sin música | Sin música |

## 21. Referencias y diferencias

- `referencias/alex-hormozi-21flGkcZO3A`: Alex Hormozi, "How to become rich with social media (my exact playbook)", https://www.youtube.com/watch?v=21flGkcZO3A, 621 s, 1920 × 1080 a 29,97 cuadros por segundo; analizada el 2026-09-30 (A01-A06); transiciones de A04 clasificadas el 2026-10-11 con los códigos de A-041; música declarada por Pablo el 2026-10-11 (no).
- Contradicciones: ninguna (una sola referencia).
- La misma referencia es la de `estilos/edicion/servicios-digitales-pbt` (reel, 2026-09-30). Este estilo es para largo, sin marca y con los colores y letras medidos en la referencia.
