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

- Títulos: Bowlby One, mayúsculas, interlineado **0.95** (aplastado, como pide la fuente, pero sin que las dos líneas se toquen), tracking 0.
- Texto y etiquetas: Inter 500/700; las **etiquetas en mayúsculas** con tracking **0.032em** (lo pide la fuente para nav y botones); el cuerpo con tracking **−0.010em**.
- Tamaños **mínimos en px del lienzo 1080 × 1920**:
  - **título: 96 px** (rango 96–200; nunca menos de 96)
  - **texto: 56 px** (rango 56–72)
  - **etiqueta: 44 px** (rango 44–52)
  - número grande: 140–220 px
- Mayúsculas: títulos y etiquetas sí; el texto corrido no.

Ninguna letra toca ni pasa el borde de su bloque (REVISAR §9). Para eso:

- **Un título nunca se fuerza a una línea:** `white-space: nowrap` está prohibido. Si no entra, se parte en dos líneas (el interlineado de 0.95 es el que las separa sin que se toquen); si una palabra sola no entra, se achica la letra hasta el mínimo de 96 px, nunca menos.
- **El bloque toma su tamaño del texto:** sin `width` ni `height` fijos (`max-width` sí). Con el interlineado aplastado, la letra de un título se sale un poco de su línea: el relleno del bloque (`--aire-bloque`, 40 px) es lo que le deja aire a los cuatro lados.
- **Un texto que se sale de su bloque no es un detalle de `check`:** se corrige agrandando el bloque (si hay lugar) o achicando la letra hasta el mínimo. Nunca con `data-layout-allow-overflow`.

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

- **Las cosas se dibujan con los pictogramas del motor** (`_sistema/hyperframes/CONTEXT.md`, "Pictogramas"): 1.512 dibujos que se reconocen al instante, con la línea y el relleno del estilo. `<svg width="300" height="300"><use href="iconos/iconos.svg#i-user"/></svg>`. Una figura dibujada a mano con círculos y rectángulos (una persona al lado de un rectángulo azul "programador") no se reconoce: no se usa. El pictograma se elige por lo que la cosa **es** (`programador` → una persona + `i-code` chico encima; `dinero` → `i-coins`; `idea` → `i-lightbulb`), no por lo que se le parece.
- **A mano se dibuja solo lo que los une o lo que no existe:** flechas, caminos, barras, marcos, un signo. Con el mismo vestido que los pictogramas (trazo negro grueso y relleno plano de un acento).
- **Vestido de sticker: línea negra y relleno plano de un color del estilo.** Las dos variables del pictograma salen del kit: `--icono-linea: var(--color-borde)` (línea negra) y `--icono-relleno: var(--color-acento-1)` (o el `-2`/`-3`, `var(--color-fondo-sol)`...). El relleno nunca es `#000000` (el negro es la línea) ni un degradado. La línea del pictograma **es** su contorno (mide 1/16 de su lado): no se le agrega otro `stroke` ni se lo mete en un segundo borde.
- **Tamaño mínimo:** el dibujo que carga la idea de un gráfico (uno solo) mide **300 px** de lado como mínimo; cada dibujo de una serie (tres pasos, tres ítems, una comparación) mide **200 px** como mínimo. Ningún dibujo mide menos de 200 px: un ícono chico al lado de un renglón de texto es una lámina de presentación, no un gráfico. El pictograma es cuadrado y se le da el mismo `width` y `height`.
- **Una idea casi nunca es un pictograma solo:** se componen dos o tres con lo que los une dibujado a mano, o se superponen para una figura más precisa (una persona + `i-code` chico arriba a la derecha = programador).
- **Colores:** uno o dos rellenos de los seis del §2 por dibujo.
- **Flecha:** trazo grueso (14–18 px) con punta triangular rellena, curva suave, `stroke-linecap: round`. Se dibuja en la dirección del movimiento (ver §7).
- **Trazo que se dibuja:** cuando la flecha o un subrayado se animan, llevan `stroke-dasharray`/`stroke-dashoffset` y también opacidad (una punta redonda deja un punto visible antes de empezar). Un pictograma no se dibuja por trazo (`strokeDashoffset` no aplica: sus líneas son rellenos): entra entero, escalando.
- Los dibujos son SVG escrito en el archivo; los textos son texto HTML, nunca texto dentro del SVG.

## 6. Composición

- **Lienzo:** 1080 × 1920. Zona segura del reel: **x 65–1015**, **y 270–1250** (`_sistema/formatos/reel.md`).
- **Márgenes:** 65 px a los costados; aire interno de bloque 40 px (`--aire-bloque`); separación entre bloques 32–48 px; nada toca el borde de un bloque. **Un bloque con texto no tiene `width` ni `height` fijos**: toma su tamaño del texto (`max-width` sí), y el relleno de 40 px es el aire que la letra tiene a los cuatro lados.
- **Tarjeta con dibujo y rótulo** (una serie de pasos o de ítems): la regla anterior vale igual para su rótulo. La tarjeta se dimensiona con `min-width`/`min-height` (nunca un `width` fijo) y lleva 40 px de relleno a los costados: si la palabra más larga no entra, **la tarjeta crece**; la letra no se pega al borde ni se sale.
- **Serie de tres tarjetas con rótulo en una fila:** tres tarjetas de 330 px con su relleno y su pisada miden 950 px justos, o sea la zona segura entera. Entran solo si las de los extremos giran poco (±3°): un giro de ±7° agranda la caja de cada tarjeta unos 25 px por lado y la fila se sale de 65–1015. La del medio no toca los bordes: puede girar más (hasta 7°). Si hace falta más inclinación, va una fila de dos, no de tres.
- **Sobre el video, todo texto va en un bloque con fondo propio** (blanco o pastel) con su contorno negro. Nunca letra suelta sobre la persona: no se lee.
- **Banda de abajo** (comparación, cifra, CTA): y **1010–1250**, x **65–1015**. El dibujo puede subir por encima de la banda (hasta y 900): el sticker se pega encima, no entra en una caja.
- **Banda de arriba** (etiqueta, título corto): y **270–480**.
- **Sin panel (lo normal):** un proceso o una lista son **solo sus stickers pegados** sobre el video, cada uno con su propio fondo (§2). Nada de una franja de fondo a todo el ancho: eso es una lámina de presentación. El panel se usa solo si un texto largo necesita fondo para leerse.
- **Gráfico con panel** (la persona baja y el gráfico usa la parte de arriba del lienzo; cuándo, lo decide el plan del video): fondo liso Sky Wash (`--fondo-panel`) desde el borde de arriba del lienzo hasta y 960 y a todo el ancho, sin borde; el contenido va entre y 270 y y 960 y lo llena: stickers grandes, cada bloque con su fondo blanco y su contorno.
- **Gráfico a pantalla completa:** fondo liso Sky Wash (`--fondo-pantalla`) en todo el lienzo; el contenido dentro de la zona segura.
- **Cuánto ocupa un gráfico:** manda el dibujo: los stickers van grandes y se pisan entre sí (20–60 px, §4). Un bloque de texto suelto ocupa entre el 40 % y el 80 % del ancho útil (≈380–760 px); una serie de dos o tres dibujos ocupa el ancho útil repartido en partes que se superponen. Nunca tres bloques de texto apilados.
- **Menos texto:** 1 a 3 palabras por elemento. El texto dice lo que el dibujo no dice solo.
- **Sin rótulos:** prohibido un texto que solo nombre el tipo de gráfico ("COMPARACIÓN", "TRES PASOS", "QUÉ INCLUYE", "LISTA"). El gráfico no se presenta a sí mismo (REVISAR §11).
- **Alineación:** a la izquierda dentro de los bloques; los stickers pueden sangrar un poco de su bloque o de su banda (hasta 60 px) y pisarse entre sí, pero nunca salir de la zona segura ni tapar los rasgos de la cara.
- **Zonas que nunca se tapan:** los rasgos de la cara (ojos, nariz, boca), salvo que el gráfico sea a pantalla completa.

## 7. Movimiento

La fuente es una web y no describe movimiento ("printed collage, not a kinetic experience"). Se diseña uno coherente con el look (A-023): **un look de stickers rebota**. Los stickers caen, rebotan y se pegan torcidos; el texto no rebota. Desde el 2026-10-04 (A-033) todo lo que entra se mueve con resortes (`_sistema/hyperframes/CONTEXT.md`, "Resortes") y ninguna entrada ni salida es solo opacidad.

`<giro>` es el giro de reposo del sticker (§4, entre −12° y +12°, nunca 0°): el sticker no se endereza al pegarse.

| Elemento | Entrada (la opacidad, de 0 a 1 en 2 cuadros: `duration: 0.066`) | Dureza / curva |
|---|---|---|
| Bloque / sticker grande | cae y se pega: `scale 0.8, rotation <giro − 14°>, y 60` → `scale 1, rotation <giro>, y 0` | `Resortes.hacia("jugueton", ...)` |
| Etiqueta / píldora | `scale 0, rotation <giro − 16°>` → `scale 1, rotation <giro>` | `Resortes.hacia({ respuesta: 0.3, amortiguacion: 0.5 }, ...)` (rebote corto) |
| Dibujo / sticker | `scale 0, rotation <giro − 20°>` → `scale 1, rotation <giro>`, `transformOrigin 50% 50%` | `Resortes.hacia("jugueton", ...)` |
| Texto | sube tras una máscara (contenedor con `overflow: hidden`, `yPercent 110` → `0`), o `y 40` → `y 0` si va dentro de un sticker | `Resortes.hacia("pesado", ...)`: el texto no rebota |
| Trazo (flecha, subrayado) | se dibuja: `strokeDasharray = largo, strokeDashoffset = largo, opacity 0` → `strokeDashoffset 0, opacity 1` | `power2.inOut`, 0.70–0.90 s |
| Número | cuenta de `0` al valor con `onUpdate` | `power1.out`, 0.90 s |

- **Se asienta torcido y con vida:** la entrada termina en el `<giro>` de reposo, nunca en `0°`. El rebote lo da el resorte (pasa unos grados del giro y vuelve). Un sticker que termina derecho o alineado con su vecino deja de parecer pegado.
- **Escalonado:** los elementos de una misma lista entran con `stagger 0.15 s`; los golpes de un gráfico se separan **0.12–0.18 s** entre sí (nunca todos juntos, nunca más de 0.4 s de espera). Los stickers de una serie se pegan en orden, cada uno pisando al anterior. Lo siguiente entra cuando lo anterior ya se leyó (`Resortes.mitad`), no cuando terminó de rebotar.
- **Destacado:** cuando algo se resalta, un solo pulso `scale 1 → 1.06 → 1` en 0.3 s (`power2.inOut`), una vez. No late ni parpadea.
- **Reposo:** desde el último golpe hasta la salida, el grupo entero del gráfico crece muy lento, de `scale 1` a `1.03` (curva `none`, una sola vez, `transformOrigin` en su centro). Es un empuje continuo, no un pulso: nada late.
- **Salida:** los stickers se van hacia abajo, `y 80`, `power2.in`, 0.25 s, y la opacidad baja recién en los últimos 2 cuadros; empieza **0.35 s antes** de que termine la ventana del gráfico. Sale limpio; no queda nada a medias. Otras salidas del motor ("Entrar, salir y quedarse") valen cuando cuentan la idea: un sticker tapado por el que lo reemplaza.
- **Nunca:** una entrada o una salida que sea solo opacidad, rebote en el texto, `repeat: -1`, bucles infinitos, giros continuos, parpadeos, animaciones de CSS (`transition`, `@keyframes`), degradados animados.

## 8. Qué sí y qué no

**Sí**

- Todo bloque y todo dibujo lleva contorno negro: es lo que hace el efecto sticker.
- Usar pastel de fondo + un acento caliente (`#FB4903` o `#5C4ADE`) para lo que importa.
- Radios generosos (píldora 999, tarjeta 44) y rotaciones leves en los stickers.
- Título en Bowlby One en mayúsculas e interlineado aplastado (0.95) — motivo: es la firma del look.
- **Dibujar cada cosa con el pictograma del motor que la representa** (§5), vestido de sticker (línea negra + relleno de un color del estilo) — motivo: se reconoce al instante, sin leer el rótulo (REVISAR §3).
- **Componer la idea con dos o tres pictogramas** (o superponerlos) y dibujar a mano solo lo que los une (flechas, caminos, barras) — motivo: una idea concreta ("programador", "vender") casi nunca es un pictograma solo.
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
- **Dibujar a mano una figura que existe como pictograma** (una persona con círculos, un rectángulo por una pantalla) — motivo: no se reconoce (REVISAR §3); el pictograma correcto se busca en `iconos/CATALOGO.txt`.
- **Forzar un título a una línea con `white-space: nowrap`** — motivo: la letra se sale o toca el borde de su bloque (REVISAR §9); se parte en dos líneas o se achica hasta el mínimo.
- **Un bloque con `width`/`height` fijos para el texto** — motivo: la letra no entra; el bloque toma su tamaño del texto. Vale también para el rótulo de una tarjeta: una tarjeta de ancho fijo sin relleno lateral deja que "ESTUDIO" cruce su borde (§6).
- **Tapar un texto que se sale con `data-layout-allow-overflow`** — motivo: la herramienta lo rechaza, y el problema se corrige agrandando el bloque o achicando la letra.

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
