# Stickers Pastel — sistema de diseño para video

Estilo de gráficos (A-022, A-023). Define solo el look: cómo se ven y cómo se mueven los gráficos. Qué gráfico lleva cada idea de un video se decide por video (`_sistema/graficos/DECIDIR.md`).

Fuente: `fuente/DESIGN-origen.md` (Refero Styles, sistema "Slush"). Colores propios de la fuente. Lienzo de referencia: reel 1080 × 1920.

## 1. Idea del look

Un universo de stickers inflables sobre papel pastel: cada gráfico es una calcomanía recortada a mano con contorno negro grueso, relleno plano y una rotación leve, pegada encima del video. Los colores son aguadas pastel (azul cielo, lavanda, menta, sol) con acentos calientes (naranja ember, violeta), y el texto va en tipografía display gorda y apilada. En cada gráfico manda el dibujo: grande, torcido y pisando a su vecino, con las palabras justas. Lo que lo distingue: nada tiene sombra, nada tiene degradado, todo tiene borde negro y todo entra rebotando como un sticker que se pega y queda torcido.

## 2. Colores por rol

| Rol | Hex | Uso |
|---|---|---|
| Fondo de bloque | `#FFFFFF` Paper White | fondo por defecto de todo bloque con texto |
| Fondo de bloque alterno | `#DCEEFF` Sky Wash | panel, fondo a pantalla completa, banda |
| Fondo de bloque alterno | `#E9CCFF` Lavender | etiquetas, tags, stickers suaves |
| Fondo de bloque alterno | `#55DB9C` Mint Pop | destacado, banda decorativa |
| Fondo de bloque alterno | `#FFD731` Sunburst | relleno de monedas/medallas; nunca detrás de texto |
| Tinta | `#000000` Carbon | todo texto, todo contorno |
| Borde | `#000000` Carbon | contorno de todos los bloques y dibujos |
| Acento 1 (caliente) | `#FB4903` Ember | íconos de sticker, insignias, lo más importante |
| Acento 2 | `#4DA2FF` Electric Blue | solo decoración (cintas, aguadas); nunca texto ni acción |
| Acento 3 | `#5C4ADE` Voltage Violet | stickers secundarios, bloques de cierre |
| Neutro de apoyo | `#CCCCCC` Concrete Gray | fondos de sección neutros |
| Neutro de apoyo | `#E9E9E9` Soft Mist | tintes sutiles, estados apagados |

Reglas de color:

- **Máximo 3 colores de sticker por pantalla** (los seis juntos saturan en un teléfono; en la web funcionan porque la pantalla es grande). Los tres son: uno de fondo, uno de acento caliente, uno de apoyo.
- **Nunca como letra sobre el video:** `#FFFFFF`, `#E9E9E9`, `#DCEEFF`, `#E9CCFF`, `#FFD731`. Son claros y desaparecen sobre ropa o piel clara. Todo texto va en tinta `#000000` sobre un bloque con fondo propio, nunca suelto.
- **`#4DA2FF` (Electric Blue) nunca es color de letra ni de acción**: solo cintas, aguadas y formas decorativas detrás de un bloque.
- Ningún degradado, en ningún lado.

## 3. Tipografías

Las dos de la fuente son de pago (Lateral, Aeonik Pro). Se reemplazan por las alternativas libres que la propia fuente nombra como reemplazo (§9).

| Rol | Familia | Archivo | Pesos | Uso |
|---|---|---|---|---|
| Títulos | **Bowlby One** | `BowlbyOne-Regular.ttf` | 400 (único) | título de bloque, titular de pantalla, número grande. Siempre en MAYÚSCULAS |
| Texto | **Inter** | `Inter-wght.ttf` (variable) | 500 y 700 | cuerpo, ítems de lista, descripciones, etiquetas |
| Números | **Inter** | `Inter-wght.ttf` | 800 | contadores y cifras chicas (Inter tiene `tnum`, la fuente lo pide: los dígitos no bailan al contar) |

- Títulos: Bowlby One, mayúsculas, interlineado **0.82** (aplastado, como pide la fuente), tracking 0.
- Texto y etiquetas: Inter 500/700; las **etiquetas en mayúsculas** con tracking **0.032em** (lo pide la fuente para nav y botones); el cuerpo con tracking **−0.010em**.
- Tamaños **mínimos en px del lienzo 1080 × 1920**:
  - **título: 96 px** (rango 96–200; nunca menos de 96)
  - **texto: 56 px** (rango 56–72)
  - **etiqueta: 44 px** (rango 44–52)
  - número grande: 140–220 px
- Mayúsculas: títulos y etiquetas sí; el texto corrido no.

## 4. Formas

- **Radios:** píldora `999px` (etiquetas, botones, tags); tarjeta `44px`; bloque elevado/panel `64px`; ícono dentro de sticker `32px`. **Ningún radio menor a 32 px** (la fuente prohíbe menos de 16 px en la web; a escala de video el piso sube a 32).
- **Bordes:** contorno negro sólido en todo bloque y todo dibujo. Grosor base `5px`; bloque grande o sticker principal `8px`; detalle interior `3px`. El borde es lo que hace el efecto "recortado a mano": si un bloque no tiene contorno, no es de este estilo.
- **Sombras:** **ninguna**. La elevación sale del color de fondo y del contorno, igual que en la fuente. Nunca una `box-shadow` ni un degradado.
- **Rotaciones:** los stickers se pegan torcidos y **quedan torcidos**: cada sticker descansa entre `−12°` y `+12°` y no termina en `0°` (solo un bloque de texto solo puede ir derecho). Nunca dos stickers vecinos con la misma rotación ni con el mismo signo.
- **Superposición:** los stickers se pegan **uno encima de otro**: cada par de stickers vecinos se pisa entre `20` y `60 px` (el de arriba tapa un borde del de abajo). Las palabras nunca quedan debajo de otro sticker: el que se pisa es el dibujo, no el texto.
- **Bloque típico:** fondo pastel o blanco + contorno negro de 5 px + radio 44 px + relleno interno 40 px + contenido (título en Bowlby One + texto en Inter).
- **Píldora típica:** radio 999 px, fondo de acento (Lavender / Sunburst / Mint Pop), contorno negro 5 px, etiqueta Inter 700 en mayúsculas, relleno 20 px arriba/abajo y 48 px a los costados.

## 5. Dibujo

Los íconos y las ilustraciones son **stickers planos** (SVG), calcados de la fuente. **El dibujo es el protagonista**: es lo primero que se ve, ocupa más superficie que el texto y cada cosa que el gráfico nombra está dibujada (el texto solo acompaña).

- **Tamaño mínimo:** el dibujo que carga la idea de un gráfico (uno solo) mide **300 px** de lado mayor como mínimo; cada dibujo de una serie (tres pasos, tres ítems, una comparación) mide **200 px** como mínimo. Ningún dibujo mide menos de 200 px: un ícono chico al lado de un renglón de texto es una lámina de presentación, no un gráfico.
- **Relleno plano, no trazo de línea.** Cada figura es una forma cerrada rellena de un color de sticker, con **contorno negro de 6–8 px** (`stroke-linejoin: round`). Nunca un ícono de línea fina ni un ícono de librería.
- **Detalle bajo:** 2 a 4 formas por dibujo. Un cohete son tres formas (cuerpo, punta, aleta), no veinte.
- **Colores:** uno o dos de los seis acentos; el relleno nunca es `#000000` (el negro es solo contorno) ni un degradado.
- **Persona:** cabeza circular + cuerpo trapezoidal, una sola pieza de color, contorno negro; los ojos son dos puntos negros y la boca una línea corta o una sonrisa. Sin nariz, sin pelo detallado, sin ropa dibujada.
- **Objeto:** silueta simple y reconocible de frente (moneda = círculo + marca, billetera = rectángulo redondeado + solapa, cohete = gota + aletas). Se apoya en una píldora de color suave.
- **Flecha:** trazo grueso (14–18 px) con punta triangular rellena, curva suave, `stroke-linecap: round`. Se dibuja en la dirección del movimiento (ver §7).
- **Trazo que se dibuja:** cuando la flecha o un subrayado se animan, llevan `stroke-dasharray`/`stroke-dashoffset` y también opacidad (una punta redonda deja un punto visible antes de empezar).
- Los dibujos son SVG escrito en el archivo; los textos son texto HTML, nunca texto dentro del SVG.

## 6. Composición

- **Lienzo:** 1080 × 1920. Zona segura del reel: **x 65–1015**, **y 270–1250** (`_sistema/formatos/reel.md`).
- **Márgenes:** 65 px a los costados; aire interno de bloque 40 px; separación entre bloques 32–48 px; nada toca el borde de un bloque.
- **Sobre el video, todo texto va en un bloque con fondo propio** (blanco o pastel) con su contorno negro. Nunca letra suelta sobre la persona: no se lee.
- **Banda de abajo** (comparación, cifra, CTA): y **1010–1250**, x **65–1015**. El dibujo puede subir por encima de la banda (hasta y 900): el sticker se pega encima, no entra en una caja.
- **Banda de arriba** (etiqueta, título corto): y **270–480**.
- **Sin panel (lo normal):** un proceso o una lista son **solo sus stickers pegados** sobre el video, cada uno con su propio fondo (§2). Nada de una franja de fondo a todo el ancho: eso es una lámina de presentación. El panel se usa solo si un texto largo necesita fondo para leerse.
- **Panel** (solo si hace falta fondo): y **270–960**, fondo propio a todo el ancho, con la persona debajo; el texto va adentro del panel. El alto lo fija el contenido: el panel abraza sus stickers, no deja franjas vacías.
- **Cuánto ocupa un gráfico:** manda el dibujo: los stickers van grandes y se pisan entre sí (20–60 px, §4). Un bloque de texto suelto ocupa entre el 40 % y el 80 % del ancho útil (≈380–760 px); una serie de dos o tres dibujos ocupa el ancho útil repartido en partes que se superponen. Nunca tres bloques de texto apilados.
- **Menos texto:** 1 a 3 palabras por elemento. El texto dice lo que el dibujo no dice solo.
- **Sin rótulos:** prohibido un texto que solo nombre el tipo de gráfico ("COMPARACIÓN", "TRES PASOS", "QUÉ INCLUYE", "LISTA"). El gráfico no se presenta a sí mismo (REVISAR §11).
- **Alineación:** a la izquierda dentro de los bloques; los stickers pueden sangrar un poco de su bloque o de su banda (hasta 60 px) y pisarse entre sí, pero nunca salir de la zona segura ni tapar los rasgos de la cara.
- **Zonas que nunca se tapan:** los rasgos de la cara (ojos, nariz, boca), salvo que el gráfico sea a pantalla completa.

## 7. Movimiento

La fuente es una web y no describe movimiento ("printed collage, not a kinetic experience"). Se diseña uno coherente con el look (A-023): **un look de stickers rebota**. Todo entra con rebote y rotación, se pega, y sale rápido.

`<giro>` es el giro de reposo del sticker (§4, entre −12° y +12°, nunca 0°): el sticker no se endereza al pegarse.

| Elemento | Entrada | Curva / duración |
|---|---|---|
| Bloque / sticker grande | `scale 0.8, rotation <giro − 14°>, y 60, opacity 0` → `scale 1, rotation <giro>, y 0, opacity 1` | `back.out(2.2)`, 0.35 s |
| Etiqueta / píldora | `scale 0, rotation <giro − 16°>` → `scale 1, rotation <giro>` | `back.out(3)`, 0.25 s |
| Texto | `y 40, opacity 0` → `y 0, opacity 1` | `power2.out`, 0.30 s |
| Dibujo / sticker | `scale 0, rotation <giro − 20°>` → `scale 1, rotation <giro>`, `transformOrigin 50% 50%` | `back.out(3)`, 0.30 s |
| Trazo (flecha, subrayado) | `strokeDasharray = largo, strokeDashoffset = largo, opacity 0` → `strokeDashoffset 0, opacity 1` | `power2.inOut`, 0.70–0.90 s |
| Número | cuenta de `0` al valor con `onUpdate` | `power1.out`, 0.90 s |

- **Se asienta torcido y con vida:** la entrada termina en el `<giro>` de reposo, nunca en `0°`. El rebote lo da el propio `back.out` (pasa unos grados del giro y vuelve). Un sticker que termina derecho o alineado con su vecino deja de parecer pegado.
- **Escalonado:** los elementos de una misma lista entran con `stagger 0.15 s`; los golpes de un gráfico se separan **0.12–0.18 s** entre sí (nunca todos juntos, nunca más de 0.4 s de espera). Los stickers de una serie se pegan en orden, cada uno pisando al anterior.
- **Destacado:** cuando algo se resalta, un solo pulso `scale 1 → 1.06 → 1` en 0.3 s (`power2.inOut`), una vez. No late ni parpadea.
- **Salida:** `opacity 0, y 80`, `power2.in`, 0.25 s, empezando a **0.35 s antes** de que termine la ventana del gráfico. Sale limpio; no queda nada a medias.
- **Nunca:** `repeat: -1`, bucles infinitos, giros continuos, parpadeos, animaciones de CSS (`transition`, `@keyframes`), degradados animados. Un sticker se pega una vez y se queda quieto.

## 8. Qué sí y qué no

**Sí**

- Todo bloque y todo dibujo lleva contorno negro: es lo que hace el efecto sticker.
- Usar pastel de fondo + un acento caliente (`#FB4903` o `#5C4ADE`) para lo que importa.
- Radios generosos (píldora 999, tarjeta 44) y rotaciones leves en los stickers.
- Título en Bowlby One en mayúsculas e interlineado aplastado (0.82) — motivo: es la firma del look.
- Máximo 3 colores de sticker por pantalla — motivo: en un teléfono, más satura y no se entiende.
- Todo texto sobre un bloque con fondo propio — motivo: sobre el video, la letra suelta no se lee.
- Que el dibujo sea lo primero que se ve: grande (§5), torcido (§4) y pisando a su vecino — motivo: es lo que hace que se sienta una calcomanía pegada y no una lámina de texto.
- Pocas palabras: 1 a 3 por elemento — motivo: el dibujo cuenta la idea, el texto solo la precisa.

**No**

- Ninguna sombra (`box-shadow`) — motivo: la fuente no usa ninguna y delata el estilo.
- Ningún degradado — motivo: "Do not use gradients anywhere", y rompe el relleno plano del sticker.
- Ningún radio por debajo de 32 px — motivo: las esquinas duras no son de este look.
- `#4DA2FF` como color de letra o de acción — motivo: es decorativo, y no contrasta.
- Ningún color claro (`#FFFFFF`, `#FFD731`, `#E9CCFF`...) como letra sobre el video — motivo: desaparece.
- Nada que gire o parpadee sin parar — motivo: el look es de stickers pegados, no de movimiento continuo.
- Nada de texto dentro del SVG ni imágenes de texto — motivo: `check` mide legibilidad y contraste del texto HTML.
- Rótulos que nombran el tipo de gráfico ("COMPARACIÓN", "TRES PASOS", "QUÉ INCLUYE", "LISTA") — motivo: el gráfico no se presenta a sí mismo (REVISAR §11).
- Dejar un sticker derecho (`0°`) o sin pisar a su vecino — motivo: así se pierde el efecto de calcomanía pegada.
- Un dibujo de menos de 200 px al lado de un renglón de texto — motivo: vuelve la lámina de presentación.

## 9. Origen

- **Fuente:** Refero Styles, `https://styles.refero.design/style/8b6b547f-a357-4f1b-9842-4579c62dd42b` (sistema "Slush", "inflatable sticker universe on pastel paper"). Copia en `fuente/DESIGN-origen.md`.
- **Tomado tal cual:** los once colores con sus hex y sus roles; la regla de contorno negro de 1 px ("hand-cut outline"); la ausencia total de sombras y de degradados; la prohibición del azul como color de acción; la escala de radios relativa (píldora completa, tarjeta redondeada, ícono chico); los stickers planos con contorno y rotación; el tipo display gordo con interlineado aplastado; los reemplazos de fuente que la propia fuente nombra.
- **Adaptado para video:**
  - **Tamaños:** la web se lee a 1440 px de ancho y en la mano; el reel se ve en un teléfono. Los mínimos suben (título ≥ 96, texto ≥ 56, etiqueta ≥ 44) y el piso de radio sube de 16 a 32 px.
  - **Grosor de borde:** 1 px de la web es invisible en video; pasa a 5 px base y 8 px en los stickers principales, para conservar el mismo peso visual.
  - **Contraste sobre video:** en la web todo va sobre papel claro; sobre un video la letra clara desaparece, así que todo texto va en un bloque con fondo propio y tinta negra (§2).
  - **Colores por pantalla:** la fuente pide los seis stickers juntos por pantalla; en un teléfono eso satura, así que se limita a 3 (§2).
  - **Tipografías reemplazadas:** Lateral (de pago) → **Bowlby One**; Aeonik Pro (de pago) → **Inter**. Las dos son las alternativas libres que la propia fuente nombra como reemplazo, y las dos están en Google Fonts (verificado, licencia OFL).
  - **Movimiento agregado:** la fuente no describe movimiento (es un collage impreso). Se diseñó el de §7 —entradas con rebote y rotación, salida limpia— coherente con el look de stickers.
  - **Lo que no se trae:** las cintas 3D con grano y el marquee en bucle continuo. Las cintas son un render 3D que el ICM no produce como SVG plano, y el bucle infinito está prohibido por el motor (§7).
