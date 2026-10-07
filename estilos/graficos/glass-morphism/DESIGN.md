# Glass Morphism — sistema de diseño para video

Estilo de gráficos (A-022, A-023). Define solo el look: cómo se ven y cómo se mueven los gráficos. Qué gráfico lleva cada idea de un video se decide por video (`_sistema/graficos/DECIDIR.md`).

Fuente: descripción de Pablo (`fuente/pedido.md`, "Glass Morphism"). Colores propios del estilo. Lienzo de referencia: reel 1080 × 1920.

## 1. Idea del look

Vidrio esmerilado flotando sobre color: cada gráfico es una lámina translúcida y fría que deja ver el video detrás, con el filo iluminado arriba a la izquierda y una sombra suave que la despega del fondo. El color no está en el vidrio —el vidrio es casi blanco— sino en las manchas de degradado que flotan detrás. Lo que lo distingue: **desenfoque real de lo que hay detrás** (`backdrop-filter`), borde fino translúcido en vez de contorno, radios muy grandes, nada torcido y nada con relleno opaco. Si un bloque no deja ver el video detrás, no es de este estilo.

## 2. Colores por rol

| Rol | Valor | Uso |
|---|---|---|
| Vidrio, capa oscura | `#0F172A` @ 62 % | base de **todo** bloque con texto: es la que da contraste |
| Vidrio, velo claro | `#FFFFFF` @ 22 % | degradado encima de la capa oscura (el "reflejo") |
| Tinta | `#FFFFFF` | todo texto y todo número |
| Tinta secundaria | `#E2E8F0` @ 88 % | texto de apoyo, segundas líneas |
| Borde de vidrio | `#FFFFFF` @ 38 % | contorno de todos los bloques y piezas |
| Filo de luz | `#FFFFFF` @ 55 % | solo el borde de arriba (`inset 0 1px 0`), el reflejo |
| Acento 1 (violeta) | `#8B5CF6` | acento principal: lo que importa, el relleno de los pictogramas |
| Acento 2 (cian) | `#22D3EE` | acento de apoyo: barras, trazos, estados "activos" |
| Acento 3 (rosa) | `#F472B6` | segundo acento de las manchas de fondo; nunca con el violeta en la misma pieza |
| Fondo profundo | `#0B1220` | base de las manchas de degradado y de una pantalla completa oscura |
| Sombra | `#020617` @ 45 % | la sombra que despega el vidrio |

Reglas de color:

- **La letra nunca va suelta sobre el video:** `#FFFFFF` y los tres acentos desaparecen sobre piel o ropa clara. Todo texto va sobre vidrio (§4), con su capa oscura debajo.
- **El vidrio nunca es opaco:** la capa oscura va al 62 % y el velo claro al 22 %, siempre con desenfoque. Un bloque blanco o negro sólido no es de este estilo.
- **Máximo 2 acentos por pantalla** (uno principal y uno de apoyo); el tercero solo como mancha de fondo, nunca como color de una pieza.
- **Ningún relleno plano de acento detrás de texto**: los acentos van en pictogramas, barras, trazos y manchas.
- Ningún color cálido: el estilo es frío (violeta, cian, rosa, azul noche).

## 3. Tipografías

Las dos son de Google Fonts, libres, licencia OFL (verificado el 2026-10-05).

| Rol | Familia | Archivo | Pesos | Uso |
|---|---|---|---|---|
| Títulos | **Manrope** | `Manrope-wght.ttf` (variable) | 800 | título de bloque, titular de pantalla, número grande |
| Texto | **Inter** | `Inter-wght.ttf` (variable) | 500 y 600 | cuerpo, ítems de lista, descripciones |
| Etiquetas | **Inter** | `Inter-wght.ttf` | 700 | etiquetas y píldoras |
| Números | **Manrope** | `Manrope-wght.ttf` | 800 | contadores y cifras (`tnum`: los dígitos no bailan al contar) |

- Títulos: Manrope 800, **caja normal** (no mayúsculas: el look es de interfaz, no de cartel), tracking **−0.020em**, interlineado **1.10**.
- Texto: Inter 500/600, interlineado **1.35**, tracking **−0.010em**.
- Etiquetas: Inter 700 en **MAYÚSCULAS**, tracking **0.080em**.
- Tamaños **mínimos en px del lienzo 1080 × 1920**:
  - **título: 96 px** (rango 96–180; nunca menos de 96)
  - **texto: 56 px** (rango 56–72)
  - **etiqueta: 44 px** (rango 44–52)
  - número grande: 140–220 px
- **La letra no tiene contorno ni sombra dura:** se lee por el contraste del vidrio. Como el vidrio puede quedar claro si el video detrás es claro, todo texto lleva `text-shadow: 0 2px 12px rgba(2,6,23,0.45)` (un halo, no un contorno) y **jamás** va sobre la parte clara del vidrio sin la capa oscura del §2.
- Un título nunca se fuerza a una línea: sin `white-space: nowrap`. Si no entra, se parte en dos líneas; si una palabra sola no entra, se achica la letra hasta 96 px, nunca menos.
- El bloque toma su tamaño del texto (`max-width` sí, `width`/`height` fijos no); el relleno (`--aire-bloque`, 44 px) es el aire de la letra.

## 4. Formas

- **Radios:** píldora `999px`; tarjeta `48px`; panel grande y caja de vidrio principal `64px`; pieza interior (riel, casillero, miniatura) `28px`. **Ningún radio menor a 28 px.**
- **Bordes:** fino y translúcido — `2px solid rgba(255,255,255,0.38)`; el bloque principal, `3px`. Nunca un contorno opaco ni de color: el borde es vidrio, no tinta.
- **Filo de luz:** todo bloque lleva `box-shadow: inset 0 1px 0 rgba(255,255,255,0.55)` — el reflejo del borde de arriba. Es la firma del look; sin él el bloque parece un rectángulo gris.
- **Desenfoque:** `backdrop-filter: blur(40px) saturate(150%)` en paneles y cajas grandes; `blur(24px)` en tarjetas y píldoras. Es lo que deja ver el video detrás; sin él no es vidrio.
- **Sombras:** sí, y siempre suaves y frías — caja grande `0 24px 60px rgba(2,6,23,0.45)`; tarjeta `0 16px 40px rgba(2,6,23,0.38)`; píldora `0 10px 24px rgba(2,6,23,0.35)`. Nunca una sombra dura ni de color.
- **Rotaciones:** **ninguna**. Todo derecho y alineado: el look es de precisión (a diferencia de un look de stickers).
- **Bloque típico:** capa oscura `#0F172A` @ 62 % + degradado a `#FFFFFF` @ 22 % en 135°, `backdrop-filter: blur(40px) saturate(150%)`, borde de 2-3 px translúcido, filo de luz, radio 48 px, relleno interno 44 px, contenido (título Manrope 800 + texto Inter).
- **Píldora típica:** radio 999 px, mismo vidrio, relleno 18 px arriba/abajo y 44 px a los costados, etiqueta Inter 700 en mayúsculas.
- **Mancha de fondo (aurora):** círculo de degradado radial (`#8B5CF6` → `#22D3EE`, o `#F472B6` → `#8B5CF6`) de 700–1400 px, `filter: blur(120px)`, `opacity 0.55`, siempre **detrás** del vidrio. Es lo que da el color; nunca lleva texto encima.
- **Riel de progreso:** barra de 20 px de alto, radio 999, fondo `#0F172A` @ 40 % con borde translúcido; el relleno es un degradado `#8B5CF6` → `#22D3EE`, radio 999, con un brillo blanco @ 60 % en su punta.

## 5. Con qué se muestra cada cosa

El vocabulario del look son **piezas de interfaz de vidrio**: lo que el gráfico nombra se muestra como una pieza de una app flotante. La fuente es una descripción y no trae piezas dibujadas, así que las de acá se diseñan con lo que el look ya tiene (vidrio, acento, pictograma).

- **Caja de vidrio** (el recurso base): la pieza de §4. Lleva el título o el dato. 900–950 px de ancho como máximo; alto por contenido.
- **Píldora:** etiqueta corta, estado o paso ("PASO 1", "ANTES"). 1 a 3 palabras.
- **Tarjeta:** caja chica (280–440 px de ancho) con pictograma arriba y rótulo abajo; para series de dos o tres.
- **Panel:** caja grande a todo el ancho útil (950 px) desde y 270 a y 960, cuando la persona baja. Adentro van sus piezas, no texto suelto.
- **Riel de progreso / barra:** para una cifra que se compara (porcentaje de casos, duración, cantidad). Se llena con el degradado de acento y lleva su etiqueta al lado, no adentro.
- **Interruptor:** casilla de vidrio de 120 × 64 px con perilla blanca; para dos estados ("sí / no", "antes / después").
- **Pictogramas del motor** (`_sistema/hyperframes/CONTEXT.md`, "Pictogramas"): son el dibujo del estilo. Se visten con **línea blanca** (`--icono-linea: #FFFFFF`) y **relleno del acento 1** (`--icono-relleno: #8B5CF6`), translúcido; a diferencia de un look de stickers no llevan contorno propio. La idea **no se dibuja a mano libre**: se busca el pictograma que la cosa **es** (diente → `tooth`; persona → `user`; dinero → `coins`; tiempo → `clock`) y se compone.
- **Tamaño mínimo de los pictogramas:** el que carga la idea, **280 px** de lado; los de una serie (dos o tres), **200 px**. Cuadrado siempre (`width` = `height`).
- **Pictograma + vidrio:** el pictograma va **dentro** de una pieza de vidrio (tarjeta o caja), nunca suelto sobre el video: el vidrio es lo que le da fondo.
- **Prohibido que un gráfico sea solo texto:** toda pieza o lleva pictograma, o lleva barra/riel/interruptor. Una caja de vidrio con tres renglones y nada más es una lámina, no un gráfico.
- Lo que une a los pictogramas (una flecha entre dos tarjetas, un camino, un signo) se dibuja a mano con trazo de 10–14 px, `stroke-linecap: round`, en cian `#22D3EE` con un brillo blanco @ 50 %; es lo único que se dibuja a mano.

## 6. Composición

- **Lienzo:** 1080 × 1920. Zona segura del reel: **x 65–1015**, **y 270–1250** (`_sistema/formatos/reel.md`).
- **Márgenes:** 65 px a los costados; aire interno de bloque 44 px (`--aire-bloque`); separación entre piezas 32 px; nada toca el borde de una pieza.
- **Zona segura:** ninguna pieza ni texto sale de 65–1015 / 270–1250. La mancha de fondo (aurora) sí puede sangrar y salirse del lienzo: es fondo, no contenido.
- **Sobre el video, todo va en vidrio** (§2, §4). Nunca letra suelta sobre la persona.
- **Sin panel (lo normal):** las piezas de vidrio flotan sobre el video — una caja al medio, o dos o tres tarjetas en fila, o una caja con su barra. En cada pieza, el filo de luz y la sombra son lo que la despegan; no hace falta franja de fondo.
- **Gráfico con panel** (la persona baja y el gráfico usa la parte de arriba del lienzo; cuándo, lo decide el plan del video): una **aurora** de dos manchas ocupa de y 0 a y 960 a todo el ancho y a sangre (por detrás), y encima van las piezas de vidrio entre y 270 y y 960, llenándolo.
- **Gráfico a pantalla completa:** fondo `#0B1220` con dos o tres manchas de degradado (violeta, cian, rosa) a sangrar, y el contenido de vidrio dentro de la zona segura; lo más importante entre y 500 y y 1100.
- **Cuánto ocupa un gráfico:** una caja de vidrio va entre el 50 % y el 88 % del ancho útil (475–835 px de contenido, 950 px como máximo); una serie de tres tarjetas ocupa el ancho útil repartido con 32 px de separación. Nunca tres cajas de texto apiladas: si hay tres cosas, van en fila de tarjetas.
- **Alineación:** todo izquierda-derecha derecho, centrado o alineado a la izquierda dentro de las piezas; **nada torcido** (§4). Un bloque con texto toma su tamaño del texto (`max-width` sí, `width`/`height` fijos no).
- **Menos texto:** 1 a 4 palabras por caja; 1 o 2 en una píldora. El pictograma y la barra dicen el resto.
- **Sin rótulos:** prohibido un texto que solo nombre el tipo de gráfico ("COMPARACIÓN", "TRES PASOS", "QUÉ INCLUYE", "LISTA"). El gráfico no se presenta a sí mismo (REVISAR §11).
- **Zonas que nunca se tapan:** los rasgos de la cara (ojos, nariz, boca), salvo en un gráfico a pantalla completa. Tampoco la zona segura de abajo a la derecha (x > 853, y > 1150): ahí van los botones de la app.

## 7. Movimiento

La fuente es una descripción: no trae movimiento. Se diseña uno coherente con el look (A-023): **un look de vidrio se desliza y se asienta**. Nada rebota y nada gira (un vidrio que salta deja de parecer vidrio). Desde el 2026-10-04 (A-033) todo lo que entra se mueve con resortes (`_sistema/hyperframes/CONTEXT.md`, "Resortes") y ninguna entrada ni salida es solo opacidad.

| Elemento | Entrada (la opacidad, de 0 a 1 en 2 cuadros: `duration: 0.066`) | Dureza / curva |
|---|---|---|
| Caja de vidrio / panel | sube y se asienta: `scale 0.94, y 28` → `scale 1, y 0` | `Resortes.hacia("medio", ...)` |
| Píldora / etiqueta | `scale 0.90, y 14` → `scale 1, y 0` | `Resortes.hacia("seco", ...)` |
| Tarjeta de una serie | igual que la caja, con `stagger 0.10 s` | `Resortes.hacia("medio", ...)` |
| Texto | sube tras una máscara (el kit trae `.k-mascara`: `overflow: hidden` y, adentro, el texto es un bloque para que su caja sea la de su renglón; `yPercent 110` → `0`); nunca solo opacidad | `Resortes.hacia("pesado", ...)` |
| Pictograma | `scale 0.60, rotation −6` → `scale 1, rotation 0` (entra torcido y **se endereza**: acá el derecho es el reposo) | `Resortes.hacia({ respuesta: 0.3, amortiguacion: 0.6 }, ...)` (rebote corto) |
| Mancha de fondo (aurora) | crece y se queda: `scale 1.18, x −40` → `scale 1, x 0` | `power2.out`, 1.20 s, una sola vez |
| Riel / barra | se llena de 0 a su valor: `scaleX 0` → `scaleX 1`, `transformOrigin 0% 50%` | `power2.inOut`, 0.80 s |
| Trazo dibujado a mano | se dibuja: `strokeDasharray` = largo, `strokeDashoffset` = largo, `opacity 0` → `0, 1` | `power2.inOut`, 0.70 s |
| Número | cuenta de `0` al valor con `onUpdate` | `power1.out`, 0.90 s |

- **Se asienta derecho:** a diferencia de un look de stickers, todo termina en `0°` y alineado. El pictograma es lo único que entra torcido y se endereza.
- **Escalonado:** los elementos de una misma serie entran con `stagger 0.10 s`; los golpes de un gráfico se separan **0.12–0.18 s** entre sí (nunca todos juntos, nunca más de 0.4 s de espera). El paso siguiente entra cuando el anterior ya se leyó (`Resortes.mitad`), no cuando terminó de asentarse.
- **El vidrio no se anima por su desenfoque:** animar `backdrop-filter` cuadro a cuadro cuesta y se ve sucio. El vidrio entra con escala, posición y opacidad; el desenfoque queda fijo.
- **Destacado:** cuando algo se resalta, un solo pulso `scale 1 → 1.02 → 1` y el borde sube a `#FFFFFF` @ 70 %, en 0.30 s (`power2.inOut`), una vez. Nada late.
- **Reposo:** desde el último golpe hasta la salida, el grupo entero del gráfico crece muy lento, de `scale 1` a `1.015` (curva `none`, una sola vez, `transformOrigin` en su centro); la aurora, además, se corre 20 px. Es un empuje continuo, no un pulso.
- **Salida:** las piezas suben, `y −60`, `power2.in`, 0.30 s, y la opacidad baja recién en los últimos 2 cuadros; empieza **0.35 s antes** de que termine la ventana del gráfico. Sale limpio; no queda nada a medias. Otras salidas del motor ("Entrar, salir y quedarse") valen cuando cuentan la idea: una pieza tapada por la que la reemplaza, o la caja que se achica hacia la pieza siguiente.
- **Nunca:** una entrada o una salida que sea solo opacidad, rebote (`jugueton`) en el vidrio o en el texto, giros de reposo, `repeat: -1`, bucles infinitos, parpadeos, animaciones de CSS (`transition`, `@keyframes`), degradados animados.

## 8. Qué sí y qué no

**Sí**

- **Desenfoque real detrás de cada pieza** (`backdrop-filter`) — motivo: es el look; sin él es una caja gris.
- **Capa oscura + velo claro** en todo bloque con texto — motivo: el vidrio solo no da contraste sobre un video cualquiera.
- **Filo de luz arriba** (`inset 0 1px 0`) en todo bloque — motivo: es lo que se lee como "vidrio" y no como rectángulo.
- El **color en las manchas de fondo**, no en el vidrio — motivo: el vidrio es frío y casi blanco; el color viene de atrás.
- Radios grandes (48–64 px) y bordes finos (2–3 px) — motivo: son la firma del look.
- **Dibujar cada cosa con el pictograma del motor** (§5), vestido de blanco con relleno de acento — motivo: se reconoce al instante sin leer (REVISAR §3).
- **Pictograma + barra/riel/interruptor** en cada gráfico — motivo: un vidrio con tres renglones es una lámina (REVISAR §11).
- Máximo 2 acentos por pantalla — motivo: tres acentos sobre video compiten y se lee peor.
- Todo texto sobre vidrio — motivo: sobre el video, la letra suelta no se lee.
- Pocas palabras: 1 a 4 por caja — motivo: el pictograma y la barra dicen el resto.

**No**

- **Un bloque opaco** (blanco, negro o de color sólido) — motivo: deja de ser vidrio.
- **Animarlo todo con `jugueton`** (rebote) o dejar una pieza torcida — motivo: un vidrio que salta o queda torcido no parece vidrio.
- **Cualquier color cálido** — motivo: el estilo es frío.
- **Contorno opaco o de color** — motivo: el borde es vidrio (blanco translúcido), no tinta.
- **El acento como relleno plano detrás de texto** — motivo: el texto pierde contraste y parece otro look.
- **Animar el desenfoque** — motivo: cuesta y se ve sucio (§7).
- **Rótulos que nombran el tipo de gráfico** ("COMPARACIÓN", "TRES PASOS", "QUÉ INCLUYE") — motivo: el gráfico no se presenta a sí mismo (REVISAR §11).
- **Un pictograma suelto sobre el video** (sin vidrio detrás) — motivo: no tiene fondo y desaparece.
- **Un pictograma de menos de 200 px al lado de un renglón** — motivo: vuelve la lámina de presentación.
- **Dibujar a mano una figura que existe como pictograma** — motivo: no se reconoce (REVISAR §3).
- **Forzar un título a una línea con `white-space: nowrap`**, o darle `width`/`height` fijos a un bloque de texto — motivo: la letra se sale o toca el borde de su bloque (REVISAR §9).
- **Tapar un texto que se sale con `data-layout-allow-overflow`** — motivo: la herramienta lo rechaza; se corrige agrandando el bloque o achicando la letra.
- **Manchas de degradado animadas en bucle** — motivo: bucles infinitos prohibidos por el motor (§7).

## 9. Origen

- **Fuente:** descripción de Pablo (2026-10-05): "los gráficos necesito que sean en estilo Glass Morphism" (`fuente/pedido.md`). No hubo enlace de Refero Styles ni video.
- **Tomado tal cual de la fuente:** el nombre y la idea: paneles translúcidos con desenfoque de fondo, borde fino claro, radios grandes y sombras suaves sobre un fondo de color vivo.
- **Adaptado para video:**
  - **Contraste:** el vidrio de la web va sobre fondos claros controlados; sobre un video cualquiera (una bata blanca, una ventana) el blanco translúcido desaparece. Se le agrega la capa oscura del §2 y un halo de sombra al texto.
  - **Tamaños:** de la escala web al teléfono. Mínimos: título ≥ 96, texto ≥ 56, etiqueta ≥ 44 px; el piso de radio sube a 28 px; los pictogramas, a 280/200 px.
  - **Bordes:** el `1px` de la web es invisible en video: pasa a 2-3 px, y se agrega el filo de luz de 1 px arriba (en la web lo da el `border-top` de 1 px, que acá no se ve).
  - **Desenfoque:** de `blur(16px)` típico de la web a `blur(40px) saturate(150%)`: en un lienzo de 1080 px de ancho el desenfoque chico no se nota.
  - **Piezas:** la fuente describe el material, no las piezas. Se diseñaron las de §5 (caja, píldora, tarjeta, panel, riel, interruptor) con ese material.
  - **Movimiento agregado:** la fuente no describe movimiento. Se diseñó el de §7 —deslizamiento con resortes, nada de rebote— coherente con un material de precisión.
  - **Pictogramas:** se adoptan los del motor (Phosphor duotone) con línea blanca y relleno de acento, para no dibujar a mano lo que ya existe.
