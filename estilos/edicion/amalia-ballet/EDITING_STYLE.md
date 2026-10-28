# EDITING_STYLE — Amalia Ballet

Gramática de montaje de tres reels de la escuela hacer.cuerpo (Amalia Luna, Arica): `hacer-cuerpo-DXHlGrICgFc`, `hacer-cuerpo-DctLzP5KSK-` y `hacer-cuerpo-DYAKZiJKoP2` (A04-A06 del 2026-10-28). Valores medidos: `medidas.json`. El look de los gráficos no es de este estilo (A-022): lo da el estilo de gráficos del video. Las secciones 1, 5, 6, 7, 12 y 15 dicen lo que hace el referente; al editar se usa de ellas cuándo y cuánto apoyo visual lleva cada función.

**Rasgo central:** las tres referencias no tienen voz. La historia la cuenta el texto en pantalla, una idea por plano, sobre tomas de clase con una canción conocida a volumen pleno. Cuando el video que se edita trae narración (por ejemplo, la voz de la profesora), las reglas de "texto como narrador" pasan a "texto como resumen de lo que se dice" (sección 19).

## 1. Identidad visual

- Estudio luminoso de paredes blancas, barra de madera, suelo gris con colchonetas negras; cámara de celular fija, plano entero. [todas]
- Acentos en rosa (rosa bebé de fondo, magenta, rosa neón) sobre la toma real; negro y blanco para el texto. Colores medidos en `reference-visual.json` → `colores_observados` de cada referencia. Los valores finales los ponen la marca y el estilo de gráficos.
- Tipografía mezclada como firma: serif de alto contraste + caligráfica rosa + letras recortadas de diario + sans negrita en cajas. [hacer-cuerpo-DXHlGrICgFc 0,0-7,1 s]

## 2. Ritmo

Las referencias no se parecen en ritmo (sección 21): se busca la mediana.

- Cuando hay un plano nuevo, dura entre 2,8 y 3,6 s (`ritmo.mediana_entre_eventos_s`, mediana 3,2 s). [hacer-cuerpo-DctLzP5KSK- 10,5-16,0 s]
- Cambios de imagen o de texto: 15,7-33,8 por minuto, mediana 29,5 (`ritmo.cambios_por_min`); uno cada 1,9 s de mediana (`ritmo.s_por_cambio`). Dentro de un plano, el texto cambia o crece a mitad del plano. [hacer-cuerpo-DXHlGrICgFc 3,2 s plano / 3,9 s entra el bloque de recortes]
- No hay tramos quietos: 0 % en las tres (`ritmo.quieto_pct`). Cuando un plano pasa de ~4 s, lleva movimiento propio (la bailarina se mueve) o texto que entra.
- Cuando el video es solo texto y música, el ritmo lo marca la lectura: un bloque de texto queda en pantalla el tiempo de leerlo dos veces (ajustar en el primer render).

## 3. Tratamiento por función narrativa (A-015)

- Cuando es el gancho: el título está en pantalla desde el cuadro 0, sobre una portada rosa lisa que se abre a la toma en ~1 s (sección 8), o directo sobre la toma con la palabra clave escribiéndose. [hacer-cuerpo-DctLzP5KSK- 0-0,9 s; hacer-cuerpo-DXHlGrICgFc 0-0,8 s]
- Cuando se define o explica algo: una frase corta en cita con caja o en serif, sobre una toma del ejercicio que la ilustra. [hacer-cuerpo-DYAKZiJKoP2 3,0-10,2 s]
- Cuando se enumera (implementos, días, horas): lista que entra ítem por ítem, una toma por bloque. [hacer-cuerpo-DYAKZiJKoP2 20,7-23,5 s]
- Cuando se demuestra algo de una app o pantalla: grabación de pantalla a cuadro completo con mano-cursor que toca. [hacer-cuerpo-DctLzP5KSK- 26,3-29,5 s]
- Cuando es el cierre o CTA: la toma más bonita de la clase y una invitación emocional en caligráfica o texto curvo. [hacer-cuerpo-DctLzP5KSK- 29,5-34,4 s]

## 4. Reglas de edición

- Cuando se cambia de idea, se cambia de toma con corte seco (13,9 cortes secos por minuto de mediana, presentes en las tres). [hacer-cuerpo-DYAKZiJKoP2 6,5 s]
- Cuando se cambia de toma, se cambia de ejercicio o de persona; casi no hay jump cuts dentro de la misma toma (1 en las tres). [hacer-cuerpo-DctLzP5KSK- 3,6 s]
- Cuando una toma tiene un momento de técnica vistoso (penché, pierna alta), va al gancho o al cierre. [hacer-cuerpo-DXHlGrICgFc 7,1-11,0 s]
- El corte no busca el golpe de la música (deltas de −767 a +833 ms en hacer-cuerpo-DYAKZiJKoP2): sigue al texto.

## 5. Frases clave (subtítulos continuos)

- No hay subtítulos continuos: no hay voz que transcribir. [todas]
- Cuando el video trae narración, las frases clave del estilo de gráficos resumen lo dicho (2-8 palabras) en vez de escribirlo todo; si se agregan subtítulos, van de a una frase corta, sin palabra resaltada (ajustar en el primer render).

## 6. Texto en pantalla (distinto de los subtítulos, C-4)

- Cuando entra un concepto, va en dos voces tipográficas: una palabra común (serif blanca) + la palabra clave grande (caligráfica rosa). [hacer-cuerpo-DXHlGrICgFc 0-0,8 s "¿Qué es? / Barré"; 7,1 s "Si estás en / Arica"]
- Cuando el concepto es un trío, va en letras recortadas apiladas que cambian de recorte cada ~0,25 s. [hacer-cuerpo-DXHlGrICgFc 3,9-7,1 s; hacer-cuerpo-DYAKZiJKoP2 0-3,0 s]
- Cuando se explica, cita: sans negrita chica en cajas blancas por renglón con comillas rosadas. [hacer-cuerpo-DYAKZiJKoP2 3,9 s]
- Cuando hay datos (horas, precios, cupos), en lista o rótulos con caja; la palabra clave en rosa. [hacer-cuerpo-DctLzP5KSK- 7,4-9,4 s]
- El texto va en el tercio superior o bajo la bailarina, nunca encima de ella. [todas]

## 7. Motion graphics y animación

- Cuando entra un texto: fundido de 0,3-0,5 s, o escritura (la caligráfica se traza en ~0,8 s; máquina de escribir con cursor). [hacer-cuerpo-DXHlGrICgFc 0-0,8 s; 19,1 s]
- Cuando hay lista: ítems escalonados de arriba abajo en ~0,4 s en total. [hacer-cuerpo-DXHlGrICgFc 11,9-12,4 s]
- Cuando hay una pieza "objeto" (nota del celular, ventana Y2K): entra con pop y su texto se escribe solo. [hacer-cuerpo-DctLzP5KSK- 16,0-20,4 s]
- Sale con fundido o con el corte.

## 8. Transiciones

- Entre planos: corte seco (presente en las 3; 11,8-15,7 por minuto, mediana 13,9).
- Cuando el video abre con portada rosa: la portada se abre a la toma en ~0,8-1 s con una mancha líquida (`TRANS_MANCHA`, hacer-cuerpo-DctLzP5KSK- 0,4 s) o un papel rasgado en diagonal (`TRANS_PAPEL`, hacer-cuerpo-DYAKZiJKoP2 1,0 s). Una sola por video, al inicio. En B06, el tipo más cercano es `barrido` (ajustar en el primer render).
- Cuando se entra a una pantalla de celular: zoom de paso hacia la pantalla (`TRANS_ZOOM`, hacer-cuerpo-DctLzP5KSK- 21,2 s y 25,5 s); en B06, `zoom`.
- No hay destellos, fundidos a negro ni desenfoques.

## 9. Diseño sonoro

- Sin efectos de sonido: 0 por minuto en las tres (`efectos.por_min`). Lo que sfx.py encontró en hacer-cuerpo-DYAKZiJKoP2 es el golpe de caja de la canción (clase `MUSICA`, no es del estilo).
- Excepción condicional: cuando el video trae grabación de pantalla con mano que toca, se permite `click` del kit en el toque (ajustar en el primer render).

## 10. Música

- Lleva música, siempre (declarada por Pablo en las tres; `reference-audio.json` → `musica.hay: true`).
- Carácter: pop bailable o funk/disco conocido, alegre, 92-118 BPM (`musica.tempo_bpm`, mediana 113).
- Sin voz, la música va al frente durante todo el video (sonoridad final ~−14 LUFS, `final.lufs`).
- Cuando el video trae narración: la música baja bajo la voz. Las referencias no tienen voz, así que el nivel bajo la voz no se midió (el −3,6 dB de `musica.bajo_la_voz_db` es contra la voz cantada de la canción, no sirve): empezar en ~15 dB bajo la voz y subir en las pausas (ajustar en el primer render).
- Entra en el cuadro 0 y sale al final, sin fundido de entrada.
- La pista no se toma de las referencias: sale del material del video o de `sonidos/musica/` (hoy vacía: `pistas.json` sin pistas).

## 11. Voz

- No hay voz en off ni persona hablando en las referencias. Cuando el video trae narración, es la única voz y manda el ritmo (sección 19).

## 12. Paneles y pantalla dividida

- No hay pantalla dividida. Cuando se muestra una app o la vida en el celular: mano con celular, y la imagen de fondo en blanco y negro para que resalten los colores de la pantalla. [hacer-cuerpo-DctLzP5KSK- 20,5-25,5 s]

## 13. Quitar el fondo

- No se usa. [todas]

## 14. B-roll

- Cuando se dice dónde queda la escuela: paneo lento del estudio (repisas rosadas, espejo, barras). [hacer-cuerpo-DXHlGrICgFc 15,9 s; hacer-cuerpo-DctLzP5KSK- 6,8 s]
- Cuando se habla de implementos: plano vacío de la barra con la pelota y las mancuernas. [hacer-cuerpo-DYAKZiJKoP2 1,0-3,0 s]
- No hay b-roll de stock ni IA.

## 15. Color

- Imagen natural de celular, sin gradación marcada; el rosa lo ponen los gráficos. `color.py` no midió persona en ninguna referencia (`SIN PERSONA`): no hay objetivo de color.

## 16. Composición

- Bailarina centrada, plano entero, en la mitad inferior; texto en el tercio superior o bajo ella. [todas]
- Fuera del 14 % de arriba y del 35 % de abajo (zonas seguras del perfil `reel`), salvo listas cortas que en el referente bajan hasta ~75 % (ajustar en el primer render).

## 17. Zoom y punch-in

- No hay zoom sobre la persona ni movimientos de cámara simulados. El único zoom animado es para entrar a una pantalla de celular (3,5 por minuto en una referencia). Los paneos del estudio son de la toma (`SIN_EDICION`).

## 18. Qué NO hacer

- No poner texto encima de la bailarina ni tapar la línea de la pierna.
- No usar efectos de sonido de "reel de negocios" (whoosh, golpes, dings).
- No usar jump cuts sobre la persona ni zoom de énfasis.
- No usar más de una transición de portada por video.
- No escribir párrafos: máximo 3 renglones cortos por bloque.

## 19. Excepciones

- Cuando el video tiene narración (voz de la profesora): la voz manda el corte; el texto en pantalla resume la idea de cada frase en 2-8 palabras con las mismas voces tipográficas (sección 6); la música baja bajo la voz (sección 10).
- Cuando el video enseña ejercicios: cada ejercicio es un plano o dos con su nombre en caligráfica o recortes y su corrección clave en cita con caja. (Condicional nuevo, derivado de la sección 6; ajustar en el primer render.)

## 20. Traducción del referente al formato reel (resumen)

| En el referente (reels 9:16 de hacer.cuerpo) | En este estilo, reel 9:16 |
|---|---|
| Sin voz, texto como narrador | Igual si no hay voz; con voz, el texto resume |
| Plano nuevo cada ~3,2 s, corte seco | Igual: mediana 3,2 s, corte seco |
| Portada rosa que se abre con mancha o papel | Una vez, al inicio, ~1 s |
| Serif + caligráfica rosa + recortes + cajas | Lo decide el estilo de gráficos (A-022) |
| Canción pop/funk conocida a volumen pleno | Pista alegre 92-118 BPM; bajo la voz si hay narración |
| Sin efectos | Igual |

## 21. Referencias y diferencias

**Las 3 referencias no se parecen en ritmo**: 3 de las 8 medidas `ritmo.*` dan "varía mucho" (15,7-33,8 cambios por minuto; 1,65-3,4 s por cambio; 0,11-0,72 palabras por plano). Se usa la mediana.

| Referencia | Duración | Qué aporta |
|---|---|---|
| `hacer-cuerpo-DXHlGrICgFc` (instagram.com/reel/DXHlGrICgFc, 2026-04-14) | 22,9 s | Caligráfica que se escribe, recortes que tiemblan, horas en neón, máquina de escribir. Canción pop latina. |
| `hacer-cuerpo-DctLzP5KSK-` (instagram.com/reel/DctLzP5KSK-, 2026-08-31) | 34,4 s | Portada con mancha rosa, rótulos con caja, nota del celular, celular en B/N, app y pago, texto curvo. Funk/disco 92 BPM. |
| `hacer-cuerpo-DYAKZiJKoP2` (instagram.com/reel/DYAKZiJKoP2, 2026-05-06) | 30,5 s | Portada con papel rasgado, citas en caja, ARICA espaciada, listas rosadas. Pop 113 BPM. |

Contradicciones (`medidas.json`) y qué se decidió:

- `ritmo.cambios_por_min`, `ritmo.s_por_cambio`, `ritmo.palabras_por_plano` varían mucho: se usa la mediana (sección 2).
- `habla.palabras_por_s`, `voz.lra`: miden la voz cantada de las canciones, no una narración; no se usan.
- `musica.cobertura` (0,26-0,98) y `musica.ducking_db` (0,4-1,4): la cobertura baja sale de que Demucs se lleva la voz cantada; con música declarada en las tres, hay música todo el video. El ducking no aplica sin voz (sección 10).
- `FRASE_NUEVA`, `RECORTES_TIEMBLAN`: en una sola referencia cada una, pero responden a algo visible (entra un dato / entra un trío): reglas condicionales de la sección 6.
- `MANCHA_REVELA`/`TRANS_MANCHA` y `PAPEL_RASGADO`/`TRANS_PAPEL`: una cada una, ambas para abrir la portada: regla condicional de la sección 8 (una u otra).
- `ZOOM_ANIMADO`/`TRANS_ZOOM`: solo al entrar a un celular: condicional (secciones 8 y 17).
- `MUSICA` y `SIN_EDICION`: no son del estilo.
