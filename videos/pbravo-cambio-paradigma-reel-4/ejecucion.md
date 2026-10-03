# ejecucion.md — video `pbravo-cambio-paradigma-reel-4`

Registro de lo que el agente decidió por defecto y de los problemas que resolvió solo (modo de ejecución de CLAUDE.md, A-020). Bloques B06 a B11.

## Pedido

- "Edita el video videos\pbravo-cambio-paradigma-reel-4. B01 a B05 ya estan hechas y aprobadas (el script esta bloqueado: SCRIPT_LOCK.md, script-lock.json). Sigue desde B06 hasta la parada de B11. No mires ni copies nada de otros videos de la carpeta videos\."
- El material y el script son los mismos que `pbravo-cambio-paradigma-reel`; lo que cambia es el proceso de gráficos (A-023): cada gráfico se dibuja para su idea.
- Etapas corridas: B06 → B11.

## Decidí yo (valores por defecto de CLAUDE.md)

### B06 — momentos visuales

- **La franja libre no alcanzaba con la escala 1,05; el encuadre sube a la persona.** `estilos/edicion/servicios-digitales-pbt` usa jump cut de escala 1,0 a 1,25 anclado abajo (A: `jump_cut.escala_min 1.0 / escala_max 1.25 / escala_cerrada 1.2`). Con el material de B03 (ojos en y 769, p10-p90 737-805; cara de 605 px) y escala 1,0 los ojos quedan fuera de la banda del perfil reel (560-760) y no queda espacio abajo para la franja. Se usaron **dos estados, 1,05 y 1,20, con `origen_y 0.75`** (p = 1440): los ojos quedan en 735 (abierto) y 635 (cerrado), los dos dentro de la banda, y la franja libre queda entre 198 y 260 px según el estado. B03 ya pedía subir la imagen ~110 px para dejar los ojos en ~660: 1,05 con origen 0,75 los deja en 735, que es la banda del perfil. Se anota acá porque B06 paso 6 lo pide cuando el estilo no deja lugar para los gráficos de zona `banda`.
- **Los cortes alternan y nunca hay dos seguidos en el mismo sentido** (15 cortes; secuencia arriba-abajo-arriba…). El corte de 30,59 no cambia de escala a propósito: cae dentro del zoom de énfasis y un tercer salto en 4 s seguidos se vería nervioso.
- **El zoom de énfasis se multiplica con el encuadre.** `ZoomEnfasis` va anidado dentro de `Encuadre`: 1,05 × 1,25 = 1,3125. Para que la cara no se vaya de cuadro, el zoom ancla en `origen_y 0.45` (p2 = 864) y no en el 0,75 del encuadre: así los ojos quedan en ~703 durante el zoom (dentro de la banda). Va del corte de 30,59 al de 34,605, sobre "Hoy tienes una posibilidad completamente diferente".
- **Los tres paneles van sobre el estado 1,05 y con `persona_ojos_y 735`**, que es la altura de los ojos con ese estado; el `desplazamiento` de `DisenoPanel` (cara_y [1050,1200] → 1125) baja a la persona hasta que los ojos quedan en 1125. Los tres momentos con panel (bifurcación, proceso, jerarquía) son los que llevan tres o más elementos (DECIDIR §7: en una franja, uno o dos).
- **El momento con panel termina en la palabra, no en el corte.** El momento 10 (jerarquía) cierra en 51,75, al terminar "artificiales", y no en el corte de 51,955: si llegaba al corte, el panel quedaba a 0,198 s del gráfico siguiente y B06 paso 5 pide al menos 0,3 s entre gráficos. La persona vuelve a subir 0,2 s antes del jump cut.
- **La comparación del cierre se anticipa ~2,7 s.** `SCRIPT_LOCK.md` (aprobado por Pablo) reserva los últimos ~4 s del reel al CTA solo visual: rótulo SERVICIOSDIGITALESPBT.SITE con el logo de la marca. Por eso el gráfico de comparación (equipo de IAs = equipo senior) cierra en 55,7, con su tercer golpe en "profesional" (55,135), y el rótulo del CTA entra en 56,056 con "tal". Queda dicho antes de decirlo: es el precio de respetar el lock aprobado; queda para que Pablo lo vea en B11.
- **El giro "Hoy tienes una posibilidad completamente diferente." no lleva gráfico** (4,0 s, el tramo más largo sin cambio de imagen; el promedio del reel es 1,02 s por cambio y EDITING_STYLE §2 pide 0,9-2,5 s). Lo lleva el único zoom de énfasis, que es lo que §4 pide para la frase más fuerte, y un gráfico ahí repetiría la función CONTRASTE que ya cargan el de proporción (m 8) y el de negación (m 9). Queda anotado para que Pablo lo juzgue en B11.
- **Los `whoosh` van anclados al segundo del corte, no a una palabra.** §9 los pide "al volver de un bloque de gráficos a la persona" y §9 pide que el efecto arranque con el cambio de imagen (±0,05 s). Anclarlos a la palabra más cercana los movería 0,06-0,36 s del corte e incumpliría ese margen; el `whoosh` no acompaña a un golpe, así que la regla "anclado a la misma palabra que el golpe" no le aplica.

### B10b — gráficos sobre el video

- **El logo de la marca no se dibuja: se copia.** `marcas/servicios-digitales-pbt/logo-pbt.png` quedó en `graficos/assets/logo-pbt.png` y en g12 va sobre una placa blanca con el borde del kit, sin ningún color escrito a mano (el `img` no lleva color propio). Es la excepción que el propio B10b paso 4 prevé.
- **Los dibujos en serie se hicieron de 200 px, el mínimo del kit.** g06 (reloj, billete, lápiz), g10 (tres robots) y g11 (tres cabezas de robot y tres personas) van en fila: `--dibujo-min` 200 px. Los dibujos que van solos (g02, g03, g04, g05, g09) pasan de 300.
- **g09: el dibujo se ensanchó a 700 px** (persona al teclado 85-385, monitor 420-625, la X encima). El rectángulo libre "arriba" tiene 950 px de ancho y `qa_graficos.py` pide que el contenido que lo toca ocupe al menos la mitad: con el dibujo de 500 px quedaba en 47 %.
- **Salida en dos tiempos para el último golpe cuando cae a menos de 0,5 s del fin.** El elemento del último golpe (g05, g09, g11) sale con su propia animación poco después de entrar, y el resto del gráfico sale a `duracion_s − 0,35`. Si el gráfico entero se fuera junto, el golpe no llegaría a verse (así lo mide `check`: el primer cuadro con opacidad ≥ 0,5 tiene que caer antes de `t + 0,4`).
- **g11: "EQUIPO SENIOR" va en dos líneas** dentro de la píldora de 360 px: con la letra del kit (44 px, el mínimo de etiqueta) no entra en una línea y se salía del borde.
- **Para mirar un gráfico se pide el cuadro en tiempo del video** (`--at <desde_s + golpe + 0,5>`), no en tiempo del gráfico: `index.html` arma la capa entera y cada gráfico aparece en su `desde_s`.

## Medido

### B06 (2026-10-03)

- `montaje/cortes.json`: 59,91 s en 8 tramos → 15 segmentos (7 cortes entre tramos y 7 de pausa, 3,36 s de silencio quitado; piso −68,3 dB, umbral −58,3 dB), al instante. Un aviso de corte en habla continua (tramo 3, "hasta hace muy poco").
- `visual-moments.json`: 12 momentos, 11 con gráfico, 11 formas distintas (frase, transformación, cosa-real, bifurcación, relación, proceso, proporción, negación, jerarquía, comparación, cta), ninguna repetida en dos seguidos y una sola `frase` (1 de 11, debajo del tercio que pide DECIDIR §6). 15 cortes de encuadre, 1 zoom de énfasis con su fin, 1 transición de luz, 21 efectos. 3 paneles.

### B10b (2026-10-03)

- `revisar_kit.py`: `OK 12 archivos: usan 20 variables y 1 clases del kit`. `lint`: 0 errores, 0 warnings. `check --json`: `"ok": true`.
- La capa (`hf.ps1 render --format webm`) en segundo plano con `fondo.ps1`: `FIN 0 148 s` → `capa.webm` 3,5 MB y 59,9 s (captura 1 m 19,6 s, encode 1 m 2,6 s, GPU por hardware).
- Los cuadros para mirar cada gráfico se piden en **tiempo del video** (`index.html` arma la capa entera): el "último golpe + 0,5 s" se pasa de la salida en los gráficos cuyo último golpe cae cerca del fin, así que ahí se pidió el cuadro justo antes de la salida (g01 5,75; g02 7,58; g05 23,85; g08 41,15; g09 46,33; g11 55,33). Las hojas se armaron con `hstack`+`vstack` de a dos por fila.
- **g01: la tarjeta de acento "LA CAMBIA" tapaba el final de "LA NECESIDAD DE DIRECCIÓN".** Estaba en `top 1052px` y la fila de abajo arranca en 1146; la tarjeta (168 px de alto) le comía las últimas letras justo en el golpe de la palabra "cambia". Pasó a `top 990px; height 146px`: el borde inferior queda en 1136, 10 px arriba de la fila, y de paso el `rasgos` (471-1004) queda cubierto solo 0,7 % (el control `cara` pide menos de 3 %). Se rehízo capa (`FIN 0 148 s`), `qa_graficos.py` `OK 11 gráficos` y el candidato.
- `candidato.mp4`: `ffmpeg` sobre `persona.mp4` con la receta del paso 8 (`-c:v libvpx-vp9` antes de `-i capa.webm` para no perder el alfa): h264 1080×1920 yuv420p 30 fps 59,9 s, 88.859.038 bytes.

### B11 (2026-10-03)

- `qa_final.py`: `OK` → `"ok": true` en `render/qa-candidato.json` (formato y sonoridad, 15 controles).
- `qa_cara.py` en segundo plano: `OK ningun grafico tapa la cara (119 muestras con cara)`, 0 tramos, `FIN 0 109 s`.
- Hoja de 32 cuadros (`render/hoja.png`): los tiempos salen de los 35 golpes de los 11 gráficos (0,45 a 58,31), menos tres repetidos, más 32,5 s — el tramo sin gráfico del zoom de énfasis, para mirarlo. Todos los gráficos se leen, ninguno repite al anterior, el CTA cierra.
- `render/vista-previa.mp4` en 720p (8,6 MB) porque el candidato pesa 84,7 MB.
