# REPORTE — pbravo-tres-roles-reel

Entregado el 2026-10-01. Aprobado por Pablo en B11 (ronda 4).

## El video

- Archivo: `videos/pbravo-tres-roles-reel/final/FINAL.mp4` (no va a git; es copia exacta del candidato aprobado, mismo hash `20AA259F...`).
- Formato: reel 1080 × 1920, 30 fps, H.264 yuv420p (bt709), audio AAC 48 kHz estéreo. 50,9 s, 69,2 MB, 10,9 Mbps.
- Estilo: `servicios-digitales-pbt-ali-abdaal` (creado en este mismo pedido, A-021), tratamiento de gráficos "tarjetas".
- Material: `raw.mp4` del Método pBRAVO, tramo "Bloque 2 — los tres roles" (134,1-216,5 s del raw).
- Persona: imagen subida al encuadre del reel del Bloque 1 (escala 1,2 anclada abajo).

## Estructura

`SCRIPT_LOCK.md` v1 (opción 1 + CTA visual): HOOK (el reencuadre: no es una herramienta) → PROMESA (se trabaja con roles) → PUNTO (los tres roles, en un panel con la lista que se acumula) → PAYOFF (tú decides / el Director Técnico traduce) → CTA visual del sitio.

## Control (B12)

- `final/qa-final.json`: 36 de 36 controles en verde (formato, metadata, sonoridad −18,4 LUFS contra −18,2 ± 1, pico −4,5 dBTP, sincronía de cada palabra de las tarjetas y legibilidad de cada texto).
- QA narrativo del corte (B08): 14 de 14 líneas del guion presentes, en orden (el corte no cambió desde entonces).

## Lo que se corrigió en B11

Cuatro rondas, todas sobre el mismo problema: con la cara centrada en 9:16 no quedaba lugar para el texto sin taparla.

1. Letra más gruesa y legible, tarjetas más chicas; se fue la lista que se acumulaba arriba (tapaba la cabeza).
2. Pedido de Pablo: volver al look del reel del Bloque 1. Imagen subida (escala 1,2), tarjetas grandes de 100 px y 950 de ancho, y la lista de los tres roles de vuelta en un panel claro.
3. La lista pasó a una línea por tarjeta y el panel se acortó 140 px (`panel.y` [270, 820]): la cara entera queda debajo del panel.

## Pendiente

- El remate quedó en dos golpes ("Tú decides" y "El Director Técnico traduce") y no en tres: la banda de abajo la comparten las tarjetas del remate y el CTA, y el tercer golpe ("el Programador ejecuta") no dejaba lugar para el rótulo. Resolverlo pide un componente nuevo o un CTA en otra posición.
- La tarjeta de una sola palabra mide lo que su línea más larga (el componente dibuja la tarjeta al ancho del bloque, no al del texto): "TÚ" queda ancha. Necesita un componente nuevo.
- El CTA va sin el logo: la píldora del logo no entra en la franja de arriba. Necesita un componente nuevo.
- B13 (portada y textos de publicación): solo si Pablo lo pide.
