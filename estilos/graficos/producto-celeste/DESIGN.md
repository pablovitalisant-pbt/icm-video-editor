# Producto Celeste — sistema de diseño para video

Estilo de gráficos (A-022, A-023). Define solo el look: cómo se ven y cómo se mueven los gráficos. Qué gráfico lleva cada idea de un video se decide por video (`_sistema/graficos/DECIDIR.md`).

Fuente: `fuente/observado.md` (Short de Jack Roberts, video de referencia visual). Colores propios de la fuente. Lienzo de referencia: reel 1080 × 1920. Versión 2 (2026-10-03): Pablo rechazó la primera ("haz que se vean como los del video de Jack"); ver `CAMBIOS.md`.

## 1. Idea del look

Cada gráfico parece la pantalla de un producto de software en uso, como en el video de la fuente: ventanas de app oscuras, un panel azul noche con barras de colores que brillan, tarjetas blancas con una cifra enorme, una caja de pedido con borde de tres colores, interruptores, fichas de colores como íconos de app; todo de esquinas muy redondeadas, flotando con sombra sobre un fondo claro con degradado celeste o sobre un fondo casi negro con un resplandor azul detrás. Lo que lo distingue: nada se dibuja a mano ni se tuerce; las cosas aparecen de golpe, ya en su lugar, y lo que se mueve es lo de adentro, como en una interfaz que alguien está usando: una barra que crece, una cifra que cuenta, un texto que se escribe, un interruptor que se prende.

## 2. Colores por rol

| Rol | Hex | Uso |
|---|---|---|
| Fondo claro | degradado `#F4F8FF` → `#D3E2FB` → `#C2D4FA` (165°) | fondo de panel y de pantalla completa (por defecto) |
| Fondo oscuro | resplandor `#17326E` al centro → `#0A1024` → `#05070F` | fondo alterno de panel o pantalla: para el resultado, lo "premium", el nombre |
| Fondo vivo | degradado `#6A66FF` → `#4D95FF` → `#39B4FF` (150°) | solo en el gancho, una vez por video |
| Tarjeta clara | `#FFFFFF` | tarjeta con cifra, con chip y botón |
| Ventana | `#151A26` (celdas `#1E2534`) | ventana de app |
| Panel | `#101B3A` Azul noche | línea de tiempo, diagrama |
| Negro | `#0B1220` | botón, píldora, caja de pedido |
| Tinta | `#0B1220` | texto sobre blanco o fondo claro |
| Tinta clara | `#FFFFFF` | texto sobre oscuro; línea de los pictogramas |
| Tinta suave / tenue | `#51607A` / `#9FB0CF` | texto secundario sobre blanco / sobre oscuro |
| Acento | `#1485F8` → `#39B4FF` Azul eléctrico | lo que importa: barra, interruptor, marco, chip, ficha principal |
| Serie 2 | `#7B5CF5` → `#B06CF7` Violeta | segunda cosa de una serie |
| Serie 3 | `#D0388A` → `#F0559E` Magenta | tercera |
| Serie 4 / positivo | `#17A05E` → `#3DDC84` Verde | cuarta; "listo", "sí" |
| Negativo | `#E5484D` | lo que se descarta (no está en la fuente, §9) |
| Chip | `#E3EEFF` con letra en acento | etiqueta chica sobre tarjeta blanca |
| Apagado | `#B9C6DE` sobre claro, `#2B3448` sobre oscuro | pista vacía, interruptor o ficha todavía no nombrados |
| Sombra | `rgba(20,60,140,0.26)` sobre claro, `rgba(0,0,0,0.45)` sobre oscuro | bajo tarjetas y ventanas |
| Brillo | `rgba(57,180,255,0.55)` | resplandor de barras, marco, botón de acento |
| Caja de subtítulo | `rgba(40,46,62,0.72)` | fondo del subtítulo |

Reglas de color:

- **El azul eléctrico manda.** Los colores de serie (violeta, magenta, verde) aparecen solo cuando hay 2 a 4 cosas que se distinguen (barras de una línea de tiempo, roles, pasos); cada cosa conserva su color en su ficha, su barra y su interruptor.
- **Los degradados son parte del look**, pero siempre entre dos tonos del mismo color (o los del fondo): en fondos, fichas, barras, el relleno de una barra de progreso y el borde de la caja de pedido (el único de tres colores).
- **Nunca como letra sobre el video o sobre el fondo claro:** blanco, celestes, apagado. Todo texto va dentro de un bloque: tinta sobre blanco, o blanco sobre ventana, panel o negro.
- **El azul eléctrico como letra:** solo en chips y en cifras grandes.

## 3. Tipografías

Una sola familia, como la fuente: sans geométrica gruesa. La de la fuente no se identificó; se usa **Manrope** (Google Fonts, OFL), la libre más parecida a la vista (§9).

| Rol | Familia | Archivo | Pesos | Uso |
|---|---|---|---|---|
| Títulos y cifras | **Manrope** | `Manrope-wght.ttf` (variable, 200-800) | 800 | nombre de la cosa, cifra, título |
| Texto | **Manrope** | `Manrope-wght.ttf` | 700 | rótulos, ítems, etiquetas, píldoras |
| Subtítulos | **Manrope** | `Manrope-wght.ttf` | 800 | subtítulos continuos |

- Tipo oración siempre ("Director técnico"). Sin mayúsculas sostenidas, sin cursivas.
- Interlineado 1.08 en títulos, 1.2 en texto; tracking −0.02em en títulos, −0.03em en cifras.
- Tamaños **mínimos en px del lienzo 1080 × 1920**: **título 92** (92-150), **texto 54** (54-68), **etiqueta 42** (42-50), cifra grande 150-240, subtítulo 62.
- Un título nunca se fuerza a una línea (`white-space: nowrap` prohibido, salvo una palabra sola, un nombre propio o una dirección web: ahí se achica la letra hasta el mínimo). El bloque toma su tamaño del texto: sin `width` ni `height` fijos (`max-width` y `min-width` sí); el relleno del bloque (`--aire-bloque`, 44 px) es el aire a los cuatro lados.
- Un texto que se sale de su bloque se corrige agrandando el bloque o achicando la letra hasta el mínimo; nunca con `data-layout-allow-overflow`.

## 4. Formas

- **Radios:** tarjeta, ventana, panel y caja de pedido `44px`; ficha `52px`; píldora, barra, interruptor `999px`; chip y detalle `20px`.
- **Bordes:** tarjeta blanca, 2 px `#C3D3F0`; ventana, panel y píldora oscura, 2 px blanco al 10 %; caja de pedido, 8 px con degradado azul → violeta → verde; marco de luz (para destacar), 6 px azul claro con resplandor.
- **Sombras:** suave y ancha: `0 26px 64px` azulada sobre claro; `0 30px 70px` negra sobre oscuro. Barras, marco y botón de acento llevan resplandor de su color (`0 0 22-34px`).
- **Rotaciones:** ninguna. Todo derecho. Nada se pisa: 26-44 px de aire entre bloques.
- **Piezas del look** (clases del kit):
  - **Ventana de app** (`k-ventana`): bloque oscuro con tres puntos apagados arriba a la izquierda (`k-puntos`) y su contenido adentro.
  - **Panel de línea de tiempo** (`k-panel`): filas de nombre (tinta tenue) + barra de su color de serie (`k-barra`), cada barra en su tramo.
  - **Tarjeta de cifra** (`k-tarjeta`): chip arriba, cifra enorme en tinta, botón negro (`k-boton`) abajo.
  - **Caja de pedido** (`k-pedido`): texto blanco que se escribe + botón redondo blanco de enviar.
  - **Píldora con interruptor** (`k-pildora` + `k-interruptor`): nombre de una cosa que se prende.
  - **Barra de progreso** (`k-pista` / `k-pista-oscura` + `k-relleno`).
  - **Marco de luz** (`k-marco`): alrededor de lo que se destaca.

## 5. Dibujo

La fuente no tiene ilustraciones: muestra pantallas de un producto. Aquí las cosas que un gráfico nombra se dibujan con los pictogramas del motor (`_sistema/hyperframes/CONTEXT.md`, "Pictogramas"), vestidos como **íconos de app**.

- **Cada pictograma va dentro de una ficha** (`k-ficha`): cuadrado de radio 52 px con degradado de su color de serie (`k-serie-1` a `k-serie-4`; por defecto, azul) y sombra, y el pictograma centrado ocupando ~75 % de la ficha. Las fichas viven dentro de las piezas del look (en una ventana, sobre un panel, en una tarjeta) o sueltas sobre el fondo del gráfico.
- **Vestido:** línea blanca (`--icono-linea: var(--color-tinta-clara)`) y relleno velado (`--icono-relleno: var(--color-velo)`, blanco al 30 %). Una ficha apagada (cosa todavía no nombrada) es gris azulado oscuro `#2B3448`, y se prende mostrando su capa de color (`k-ficha-luz`, opacidad 0 → 1).
- **Tamaño mínimo:** el pictograma principal de un gráfico (uno solo) mide **280 px** de lado como mínimo (su ficha: 360 px o más); cada pictograma de una serie, **160 px** como mínimo (su ficha: 220 px o más). Siempre cuadrado. Los dibujos son protagonistas: no son íconos al lado de un renglón de texto.
- **Una idea casi nunca es un pictograma solo:** dos o tres fichas con lo que las une, o una ficha chica superpuesta en la esquina de otra.
- **A mano se dibuja lo que las une:** barras (§4), conectores rectos o en ángulo recto de 8 px en acento con punta triangular, una curva fina con punto brillante que va de una pieza a otra (como en la fuente), el cursor de puntero, un tilde o una X en un círculo. Con `stroke-linecap: round`.
- Los dibujos son SVG en el archivo; los textos son texto HTML, nunca texto dentro del SVG.

## 6. Composición

- **Lienzo:** 1080 × 1920. Zona segura del reel: **x 65-1015**, **y 270-1250** (`_sistema/formatos/reel.md`).
- **Todo centrado y en grilla:** eje central o 2-3 columnas iguales; márgenes 65 px; aire entre bloques 26-44 px; aire interno 44 px.
- **Gráfico con panel** (la persona baja y el gráfico usa la parte de arriba): fondo claro (`--fondo-panel`, clase `k-fondo-claro`) desde el borde de arriba del lienzo hasta y 960 y a todo el ancho, sin borde; como alterno, `k-fondo-oscuro`. El contenido va entre y 270 y y 930 y lo llena: fichas arriba y una ventana o un panel debajo, o una sola pieza grande.
- **Gráfico a pantalla completa:** el mismo fondo (`--fondo-pantalla`) en todo el lienzo; contenido dentro de la zona segura, ocupando al menos 70 % del ancho y 75 % del alto, con la pieza protagonista arriba o al centro.
- **Alternar fondos:** en un video, claro y oscuro se alternan como en la fuente (claro para explicar, oscuro para el nombre y el resultado); no más de dos gráficos seguidos con el mismo fondo. El vivo, solo en el gancho.
- **Sobre el video** (franja libre, sin panel): una sola pieza con fondo propio (tarjeta, ventana o caja de pedido) y su sombra; nunca letra ni ficha sueltas sobre la persona.
- **Subtítulos** (si el estilo de edición los pide): una línea de 1 a 3 palabras, Manrope 800 de 62 px, blanco, en una caja `rgba(40,46,62,0.72)` de radio 18 px con relleno 6 × 22 px (`k-subtitulo`), centrada. Sin animación: cambia de golpe.
- **Menos texto:** 1 a 3 palabras por elemento. Sin rótulos que nombren el tipo de gráfico.
- **Zonas que nunca se tapan:** los rasgos de la cara, salvo a pantalla completa.

## 7. Movimiento

Tomado de la fuente: las cosas aparecen ya en su lugar y lo que se anima es lo de adentro. Sin rebote, sin giros. Desde el 2026-10-04 (A-033) todo lo que entra se mueve con resortes sin rebote (`_sistema/hyperframes/CONTEXT.md`, "Resortes") y ninguna entrada ni salida es solo opacidad.

| Elemento | Entrada (la opacidad, de 0 a 1 en 2 cuadros: `duration: 0.066`) | Dureza / curva |
|---|---|---|
| Tarjeta / ventana / panel / caja | crece desde su centro: `scale 0.6` → `scale 1`, `transformOrigin 50% 50%` | `Resortes.hacia("medio", ...)` |
| Ficha / objeto protagonista | `scale 0.4` → `scale 1` | `Resortes.hacia("medio", ...)` |
| Píldora / chip / botón | `scale 0.8` → `scale 1` | `Resortes.hacia({ respuesta: 0.22, amortiguacion: 1 }, ...)` (seco y sin rebote) |
| Texto dentro de un bloque | sube tras una máscara (`yPercent 110` → `0` en un contenedor con `overflow: hidden`), o `y 16` → `y 0` | `Resortes.hacia("pesado", ...)` |
| Texto que se escribe | letra por letra, 30 caracteres por segundo (`onUpdate` sobre el largo del texto) | `none` |
| Barra de línea de tiempo / relleno de progreso | `scaleX 0` → `scaleX 1` (o su fracción), `transformOrigin 0% 50%` | `power2.inOut`, 0.5-0.7 s |
| Conector / curva | `strokeDashoffset largo → 0` con opacidad | `power2.inOut`, 0.35 s |
| Número | cuenta hasta el valor con `onUpdate` | `power2.out`, 0.6-0.9 s |
| Interruptor | la perilla se desliza, `x 0 → 34`, y la capa de luz se enciende con ella | `Resortes.hacia({ respuesta: 0.22, amortiguacion: 1 }, ...)` |
| Ficha que se prende | `k-ficha-luz` crece desde la ficha: `scale 0.8` → `scale 1` | `Resortes.hacia("medio", ...)` |

- **Escalonado:** las partes de una serie entran de a una, **0.15-0.30 s** entre sí si se nombran juntas, o cada una en su palabra.
- **Destacado:** el marco de luz aparece alrededor (0.15 s), y lo demás puede bajar a opacidad 0.45. No late ni parpadea.
- **Reposo:** lo que se queda en pantalla más de 2 s crece muy lento, de `scale 1` a `1.03`, hasta la salida (curva `none`, una sola vez).
- **Salida:** todo el contenido junto se achica y baja, `scale 0.97, y 40`, `power2.in`, 0.2 s, y la opacidad baja recién en los últimos 2 cuadros; empieza **0.35 s antes** de que termine la ventana del gráfico. El fondo de un panel no entra ni sale.
- **Nunca:** una entrada o una salida que sea solo opacidad, rebotes (`jugueton`, `back.out`, `elastic`), giros, deslizamientos largos desde fuera del lienzo, `repeat: -1`, parpadeos, animaciones de CSS.

## 8. Qué sí y qué no

**Sí**

- Piezas de interfaz (ventana, panel de barras, tarjeta de cifra, caja de pedido, píldoras con interruptor) — motivo: es lo que muestra la fuente.
- Fondo claro con degradado o fondo oscuro con resplandor, alternados — motivo: es el ritmo visual de la fuente.
- Fichas de colores con el pictograma en blanco, grandes — motivo: se reconocen sin leer y se ven como íconos de app.
- Barras y marcos con resplandor de su color — motivo: es el brillo del look.
- Animar lo de adentro — motivo: parece una interfaz en uso y nunca queda una imagen quieta.
- Todo derecho, centrado, en grilla, con aire; tipo oración en Manrope 800.

**No**

- Rotaciones, stickers, cosas que se pisan, contornos negros gruesos — motivo: no es este look.
- Rebotes o giros al entrar — motivo: la fuente entra seca, con freno.
- Degradados entre colores distintos fuera del borde de la caja de pedido; más de 4 colores de serie — motivo: ensucia.
- Mayúsculas sostenidas — motivo: la fuente escribe en tipo oración.
- Letra o ficha sueltas sobre el video — motivo: no se leen; van en una pieza con fondo.
- Texto dentro del SVG; `white-space: nowrap` en un título de varias palabras; bloques de texto con `width` fijo; `data-layout-allow-overflow`.
- Un pictograma de menos de 160 px al lado de un renglón de texto — motivo: es una lámina de presentación.
- Copiar las pantallas, el logo o las miniaturas de la fuente — motivo: son de otro; de ella se toma el look.

## 9. Origen

- **Fuente:** video de referencia visual, Short de Jack Roberts (`https://www.youtube.com/shorts/wSZOGKzo3qE`), copia en `fuente/`; lo observado y medido, en `fuente/observado.md`.
- **Tomado tal cual:** los tres fondos (claro con degradado celeste, casi negro con resplandor azul, azul-violeta del gancho); las piezas (tarjeta blanca de cifra con chip y botón negro, ventana de app oscura, panel azul noche con barras azul-violeta-magenta-verde que brillan, caja de pedido con borde de tres colores y botón de enviar, píldoras oscuras con interruptor azul, barra de progreso, marco azul con resplandor); las esquinas muy redondeadas y la sombra ancha; el tipo oración en sans geométrica gruesa; la caja gris del subtítulo; y el movimiento (aparición seca con freno, partes de a una, barra que crece, cifra que cuenta, texto que se escribe, interruptores).
- **Adaptado para video del ICM:**
  - **Dibujos:** la fuente muestra capturas y dispositivos 3D de un producto real. Un video de este ICM explica ideas y no tiene ese producto: las cosas se nombran con pictogramas en fichas tipo ícono de app, dentro de las mismas piezas (A-024 pide que cada cosa se reconozca con su pictograma).
  - **Tipografía:** Manrope (Google Fonts, OFL; `METADATA.pb` responde 200, verificado el 2026-10-03).
  - **Colores exactos:** valores limpios dentro de los rangos medidos. El rojo negativo y los apagados no están en la fuente.
  - **Tamaños:** mínimos de letra y de dibujo para teléfono; los textos de interfaz de la fuente (10-20 px) no se traen.
  - **Salida:** la fuente sale con corte seco; aquí el contenido se apaga en 0,15 s antes del final de su ventana (regla 13 del motor).
  - **No se trae:** los teléfonos y portátiles en 3D girando y el mosaico de miniaturas del cierre (son material del canal de la fuente).
- **Aviso para B10b:** `qa_graficos.py` mide el contenido contra el color de las esquinas del fondo; con estos fondos con degradado sus controles `zona_segura` y `tamano` pueden dar fallas falsas. Se confirma mirando el cuadro.
