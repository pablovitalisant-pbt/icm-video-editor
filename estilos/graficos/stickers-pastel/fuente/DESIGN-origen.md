https://styles.refero.design/style/8b6b547f-a357-4f1b-9842-4579c62dd42b

# Slush — sistema de diseño (Refero Styles)

Theme: light. Descrito en la fuente como "inflatable sticker universe on pastel paper".

## Colores

| Nombre | Hex | Rol |
|---|---|---|
| Carbon | `#000000` | texto principal, bordes de tarjeta, relleno del CTA, marca del logo; produce el efecto de contorno de sticker recortado a mano |
| Paper White | `#ffffff` | lienzo de la página, superficie de tarjetas, relleno de botones con contorno, texto sobre relleno oscuro |
| Sky Wash | `#dceeff` | fondo del hero, suelo pastel azul pálido |
| Concrete Gray | `#cccccc` | fondo secundario de sección / interludio neutro |
| Soft Mist | `#e9e9e9` | tintes sutiles, estados deshabilitados |
| Electric Blue | `#4da2ff` | color de marca dominante; cintas 3D, aguadas. Solo decorativo, no es color de acción |
| Mint Pop | `#55db9c` | aguada verde para destacados y bandas decorativas |
| Lavender | `#e9ccff` | aguada de acento más suave para tarjetas, etiquetas, relleno de stickers |
| Ember | `#fb4903` | acento más caliente; íconos de sticker, insignias |
| Sunburst | `#ffd731` | relleno de monedas de sticker; no va como fondo de texto |
| Voltage Violet | `#5c4ade` | violeta ancla profundo; stickers de billetera, tarjetas QR, CTA secundarios |

## Tipografías

- **Lateral** (solo display): peso 800, 70–640 px, interlineado 0.75–0.80, tracking normal. Reemplazos que nombra la fuente: Druk, Bowlby One, Antonio. Se usa para la marca y los banderines de sección, de modo que las letras "se apilan en bloques escultóricos".
- **Aeonik Pro** (toda la UI y el cuerpo): pesos 500 y 700, 12–64 px, interlineado 1.00–1.56; tracking −0.010em en cuerpo, 0.030em en nav/botones, 0.032em en etiquetas en mayúsculas. Reemplazos que nombra la fuente: Inter, Satoshi, General Sans. OpenType: `"ss01" on, "tnum"`.
- Escala tipográfica: caption 12/1.56; body-lg 15/1.39; subheading 24/1.2; heading-sm 30/1.1; heading 64/1; display 200/0.8; display-lg 640/0.75.

## Espaciado y retícula

Unidad base 4 px; escala 4, 8, 12, 16, 20, 24, 28, 32, 40, 44, 48, 60, 80, 128, 180, 224 px. Ancho máximo de página 1440 px, separación entre secciones 48 px, relleno de tarjeta 24 px, separación entre elementos 4–12 px.

## Radios

Nav, píldoras y botones 1600 px; cuerpo 30 px; tarjetas 20 px; ícono de billetera 16 px; tarjetas elevadas 40 px.

## Bordes y sombras

1 px sólido `#000000` en nav, botones y tarjetas — el "contorno recortado a mano". Ninguna sombra de caja en todo el sistema; la elevación viene de las bandas de color y los contornos.

## Componentes

Pill Nav Button (radio 1600 px, borde negro, relleno blanco, Aeonik Pro 700 a 12–14 px); Filled CTA Button (radio 40 px, relleno negro, texto blanco); Outlined Ghost Button (radio 1600 px, borde y texto negros); Logo Mark ("S" circular con contorno negro); Plus Menu Button; QR Download Card (radio 20 px, fondo violeta, paneles QR/etiqueta partidos); Sticker Decoration (stickers planos ilustrados con contorno negro de 1 px, radio 16–20 px, rotados y superpuestos); Marquee Banner (banda negra a sangre, texto blanco en mayúsculas); Display Headline Block; Tagline Subhead; 3D Ribbon Element (tubo azul inflable con grano); Section Background Panel.

## Qué sí

- Mantener el interlineado del display aplastado.
- Usar los seis colores de sticker juntos por pantalla.
- Contornear en negro los elementos interactivos.
- Redondear las píldoras por completo y las tarjetas a 20–40 px.
- Acompañar siempre el tipo display con una cinta o un racimo de stickers.
- Usar tracking 0.030–0.032em en etiquetas de nav y botones.
- Alternar los tres fondos de sección para dar ritmo al scroll.

## Qué no

- Ningún radio de tarjeta menor a 16 px ni de botón menor a 1600 px.
- Ningún interlineado mayor a 0.85 en texto display.
- No usar el azul como color de CTA ni de enlace.
- Ninguna sombra de caja.
- No tratar el verde como semántica de éxito.
- No bajar la página de 1280 px de ancho.
- "Do not use gradients anywhere" (ningún degradado, en ningún lado).

## Imágenes

Dominadas por cintas azules 3D con grano que envuelven por detrás del texto, más stickers planos 2D (cohete, moneda, billetera, tilde) con contornos negros. Sin fotografía, sin retículas de ilustración — de collage y asimétrico.

## Movimiento

El marquee se desplaza en bucle continuo; las cintas y los stickers están quietos; solo transiciones mínimas al pasar el mouse por los botones. Descrito en la fuente como "printed collage, not a kinetic experience".
