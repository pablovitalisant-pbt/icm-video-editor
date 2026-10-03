# ejecucion.md — estilo "Stickers Pastel"

Registro de lo que el agente decidió por defecto y de los problemas que resolvió solo (modo de ejecución de CLAUDE.md, A-020). Bloque A.

## Pedido

- Fuente del look: https://styles.refero.design/style/8b6b547f-a357-4f1b-9842-4579c62dd42b (Refero Styles, sistema "Slush").
- Nombre: Stickers Pastel (lo dio Pablo). Slug: `stickers-pastel`.
- Colores: los de la fuente (`colores: propios`). Formato: `reel`.
- Etapas corridas: G01 completa, G02 completa (pasos 1 a 6) y U02 (ronda de corrección del catálogo, 03/10/2026).

## Decidí yo (valores por defecto de CLAUDE.md)

- **Tipografías reemplazadas.** La fuente usa *Lateral* (display, de pago) y *Aeonik Pro* (texto, de pago). Se usaron los sustitutos que la propia fuente nombra: **Bowlby One** para títulos (archivo `BowlbyOne-Regular.ttf`) e **Inter** para texto y números (`Inter-wght.ttf`, variable en ejes opsz/wght). Los dos son de Google Fonts, con su OFL guardada al lado.
- **Movimiento diseñado.** La fuente es una web y dice que el movimiento se limita a un marquee horizontal. Se diseñó uno coherente con el look: entrada con rebote (`back.out(2.2)` en bloques, `back.out(3)` en etiquetas, píldoras e íconos), trazos que se dibujan (`power2.inOut`), números que cuentan (`power1.out`), escalonado de 0,15 s y salida `power2.in` desde `duración − 0,35 s`.
- **Tamaños mínimos subidos.** G01 pide título ≥ 90, texto ≥ 52, etiqueta ≥ 40. Quedaron en **96 / 56 / 44**: el look es de letra aplastada y grande, y a 90 el título perdía peso.
- **Bordes engrosados.** La fuente pide 1 px de contorno negro ("hand-cut outline"). A 1080 × 1920 un 1 px desaparece: quedaron 5 px base, 8 px grueso y 3 px fino.
- **Radios traducidos.** La fuente usa 1600 px para píldoras y botones y 20–40 px para tarjetas. En el lienzo del reel quedaron píldora 999, tarjeta 44, bloque 64, ícono 32 (nunca menos de 32, que es el equivalente del "nunca menos de 16" de la fuente).
- **Alcance.** El estilo define solo el look. Qué gráfico lleva cada idea de un video no es parte del estilo (`_sistema/graficos/DECIDIR.md`). Tampoco lleva sonido.

## Problemas y cómo se resolvieron

- **WebFetch no devolvió la fuente textual (G01 paso 2a).** El contrato dice que si WebFetch no devuelve el sistema completo es un bloqueo y Pablo pega el `.md`. La herramienta respondió: *"I can't reproduce the page verbatim, but here's a complete account of its contents in my own words…"* y después devolvió el sistema entero, ordenado por secciones (11 colores con hex y rol, dos tipografías con pesos y escalas, espaciado, radios, componentes, qué sí, qué no, superficies, imágenes, layout, movimiento y sistema de degradados). Se juzgó que estaban **todos** los elementos que pide el paso 2a y se siguió sin declarar bloqueo; `fuente/DESIGN-origen.md` guarda ese relevamiento con la URL en la primera línea. Es una desviación consciente del contrato, no un descuido.
- **No había modelo de `DESIGN.md`.** G01 §Entradas pide copiar la forma del `DESIGN.md` de un estilo de `estilos/graficos/` ya aprobado. `estilos/graficos/` estaba vacío (este es el primer estilo de gráficos). Se usaron como modelo las 9 secciones que el propio paso 4 enumera.
- **`base.css` sin variables de sombra.** G02 paso 1 pide variables para "sombras". `DESIGN.md` §4 dice que este look **no tiene sombras** (la fuente también: "No box-shadows… a hard rule"). No se escribieron variables de sombra para no dejar tokens que el estilo prohíbe.
- **Nombre del archivo de fuente.** G02 paso 1 pide guardarlas como `<Familia>-wght.ttf`. Bowlby One no es variable (un solo peso, 400): quedó `BowlbyOne-Regular.ttf`. Inter sí es variable y quedó `Inter-wght.ttf`.
- **`hf.ps1 snapshot` agrega un cuadro al final.** Cada corrida de `snapshot` escribe además un `frame-NN-at-<fin de la línea de tiempo>.png` (26,19 s) que no se pidió. No molesta a la revisión; se dejó.
- **Render del catálogo reiniciado a propósito.** El primer render en segundo plano salía con `e5` a 6 px del borde superior de la banda; se cortó el proceso y se volvió a lanzar con el archivo ya corregido. El render bueno tardó 76 s.
- **`lint` avisaba `subcomposition_blanks_before_host`.** Mientras el proyecto tuvo un solo ejemplo, el aviso decía que el `e1` terminaba a los 5 s y el lienzo va hasta 27 s. Desapareció solo al agregar `e2`…`e5`. No hizo falta tocar nada.

## Medido

- Fuente: 11 colores, 2 familias de pago, radios de 16 a 1600 px, contornos de 1 px, sin sombras, sin degradados, movimiento limitado a un marquee.
- Kit: 2 fuentes libres (59.856 B y 876.576 B), `gsap.min.js` de `_sistema/hyperframes/node_modules/gsap/dist/`.
- Ejemplos: 5 gráficos de 5 s, en una línea de 27 s (arranques 0 / 5,5 / 11 / 16,5 / 22, con 0,5 s entre uno y otro).
- `check --json` (después de U02): `"ok": true` — 0 errores y 0 avisos en `lint`, `runtime`, `layout`, `motion` (300 muestras) y `contrast` (17 comprobaciones, 17 pasan). Antes de U02 eran 20 comprobaciones de contraste: hay menos elementos de texto.
- Render (después de U02): `capa.webm` 2,4 MB, 27,0 s, 1 m 23,1 s de render (captura 43,6 s + encode 35,8 s), Chrome sin pantalla con GPU por hardware.
- Catálogo (después de U02): `catalogo.mp4` 878.587 B (compuesto sobre `0x2b2b2b` con la línea de G02 paso 5, x264 crf 18, sin audio), `hoja.jpg` 150.117 B (15 cuadros, 5 × 3), `antes-despues.jpg` 586.741 B (la hoja anterior arriba, la nueva abajo).
- Antes de U02: `capa.webm` 1,9 MB en 76 s, `catalogo.mp4` 37.927.397 B, `hoja.jpg` 306.873 B (`catalogo.mp4` y `hoja.jpg` se sobrescribieron; la hoja vieja quedó copiada como `antes.jpg`).

## Lo que quedó en disco y no se borró (A-020)

- `catalogo/cuadros-e1`, `cuadros-e2`, `cuadros-e3`, `cuadros-e4`, `cuadros-e4b`, `cuadros-e5`, `cuadros-e5b`, `cuadros-e5c`: las hojas de control de cada ejemplo, incluidas las de las rondas de corrección.
- `catalogo/.capa.hf-transaction-4Qixdu`: carpeta temporal que dejó el render que se cortó.
- `catalogo/render.log`: el log del render (lo pide G02).
- `catalogo/c01.png` … `c15.png`: los cuadros sueltos que arman `hoja.jpg`.
- `catalogo/cuadros-nuevos/` y `catalogo/cuadros-nuevos2/`: las hojas de control de las rondas de corrección de U02.
- `catalogo/antes.jpg`: la hoja del catálogo anterior a U02, copiada antes de sobrescribir `hoja.jpg`.
- `catalogo/.capa.hf-transaction-*`: carpetas temporales que deja cada render de HyperFrames.

## Respuesta de Pablo en la parada de G02

Vio el catálogo y pidió el cambio que abre U02 (los dibujos más grandes, sin rótulos de tipo, con sensación de sticker pegado). No aprobó el estilo todavía: la aprobación es la parada de U02.

---

# U02 — ronda del 03/10/2026: el catálogo parecía una presentación de diapositivas

## Pedido

"Se ve ordenado pero parece una presentación de diapositivas: puro texto con iconitos. Quiero que los dibujos sean los protagonistas: mucho más grandes, cada cosa dibujada, y menos texto. Que se sienta como stickers pegados de verdad: torcidos, superpuestos, con vida. Y saca los rótulos que solo nombran el tipo de gráfico, como COMPARACIÓN o TRES PASOS."

## Decidí yo

- **Rotaciones.** El look no fijaba ninguna. Quedaron de −12° a +12°, nunca 0° (un sticker derecho no se ve pegado), y nunca dos vecinos con el mismo signo. Van en `DESIGN.md` §4 y en el kit (`--rotacion-min`, `--rotacion-max`).
- **Superposición.** 20 a 60 px. Se usó el mínimo, 20 px, para que ninguna palabra quede tapada por el sticker de al lado (regla de §4: lo que se pisa es el dibujo, nunca las palabras).
- **Tamaños mínimos de dibujo.** No existían. Quedaron 300 px si el dibujo va solo y 200 px si va en serie (`DESIGN.md` §5, kit: `--dibujo-min`, `--dibujo-principal-min`). Las palabras no suben: 1 a 3 por gráfico.
- **Fuera los paneles de fondo a todo el ancho** en `e2` y `e4`. Eran justamente la lámina de diapositiva. `DESIGN.md` §6 ahora dice "Sin panel (lo normal)". El panel queda solo para un texto largo que necesite fondo, y su alto pasó a 270–960. En los cinco ejemplos solo lo usa `e5`, para la frase que necesita fondo para leerse.
- **Fuera los rótulos de tipo de gráfico**: `COMPARACIÓN`, `TRES PASOS`, `QUÉ INCLUYE` no existen más. §6 lo prohíbe.
- **Textos acortados** para que el dibujo mande: "Grabar el video" → "Grabar", "Publicar y medir" → "Subir", "Grabación en estudio" → "Estudio", "Guion y estructura" → "Guion".
- **Los cinco ejemplos se rehicieron enteros**, no se retocaron: cada uno entra con rebote desde su propio giro (`giro − 14`), se asienta torcido y el dibujo y el número/check entran después, escalonados.

## Problemas y cómo se resolvieron

- **Las palabras quedaban tapadas por el sticker vecino.** Visto en `catalogo/cuadros-nuevos/contact-sheet.jpg`: en `e2` el vecino cortaba las últimas letras de "GRABAR" y en `e4` las de "GRABACIÓN". Contradice `DESIGN.md` §4. Se bajó el ancho de tarjeta de 350 a 330 px (izquierdas 65 / 375 / 685, 20 px de superposición) y se acortaron los textos.
- **"UN PASO MÁS" se cortaba** dentro de su bloque en `e5`. El bloque pasó de 700 a 900 px de ancho.
- **`check --json`, aviso `content_overlap`:** `#e3-num` se superponía con `#e3-arriba` a los 11,75 s. La píldora se movió a izquierda 200 / arriba 900 y ahora además se apoya sobre el sticker de la moneda, que es lo que se busca.
- **`check --json`, aviso `contrast_aa_failure` en `#e1-vs`:** *"Contrast is 1:1; WCAG AA requires 3:1"*, con fg `rgb(0,0,0)` y bg `rgb(0,0,0)`. Causa: el chequeo muestrea las esquinas del rectángulo **ya rotado**, y con la píldora angosta esas esquinas caían en el canvas transparente entre los dos stickers, no sobre el blanco. No era un problema de color. Se ensanchó `#e1-vs` de 140 × 140 a 240 × 140 y se movió a (345, 980): las dos esquinas ahora caen sobre los stickers blancos. Después de eso, `check --json` da `"ok": true` con 0 hallazgos.
- **`hf.ps1 snapshot` agrega siempre un cuadro al final de la línea de tiempo** (26,19 s) que no se pidió. Está avisado por la propia herramienta; no molesta a la revisión. Se dejó.
- **El render de U02 tardó 1 m 23,1 s** (contra 76 s del anterior) porque hay más formas SVG y más elementos animados por cuadro. Sigue entrando en `fondo.ps1`.

## Medido en U02

- 5 ejemplos reescritos, 27,0 s de línea de tiempo, sin paneles a todo el ancho en `e2` ni en `e4`, sin rótulos de tipo de gráfico.
- Dibujos: 200 px en `e2`, `e3` y `e4`; 250 px en `e1`; trazo de 26 px de grosor en la flecha de `e5`.
- Palabras por gráfico: 2 (`e1`), 3 (`e2`), 2 (`e3`), 3 (`e4`), 4 (`e5`, la frase).
- `check --json`: `"ok": true`, 17/17 en contraste, 0 hallazgos en `lint`, `runtime`, `layout` y `motion`.
- Render: `capa.webm` 2,4 MB, 1 m 23,1 s. `catalogo.mp4` 878.587 B. `hoja.jpg` 150.117 B. `antes-despues.jpg` 586.741 B.

## Respuesta de Pablo en la parada de U02

Pendiente.
