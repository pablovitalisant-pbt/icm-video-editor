# Perfil de formato: largo

Vale para cualquier estilo (A-013). Lo que cambia entre estilos va en su `EDITING_STYLE.md`; lo que impone el formato va aquí. Escrito el 2026-10-11 en A07 (estilo `alex-hormozi`).

## Técnico

Fuente: YouTube Help, "YouTube recommended upload encoding settings" (https://support.google.com/youtube/answer/1722171, consultado el 2026-10-11).

- 1920 × 1080 (16:9: "The standard aspect ratio for YouTube on a computer is 16:9").
- Cuadros por segundo: los mismos con que se grabó el material ("Content should be encoded and uploaded in the same frame rate it was recorded"); constantes. Si el material viene con frame rate variable o con rotación, se normaliza antes de montar (igual que en reel).
- Video: MP4, H.264, progresivo. Tasa recomendada para 1080p SDR: 8 Mbps a 24-30 cuadros por segundo, 12 Mbps a 48-60.
- Audio: AAC-LC, 48 kHz, estéreo a 384 kbps.

## Zonas seguras (dónde NO va nada importante)

YouTube no publica una zona segura para videos largos (en la página de pantallas finales tampoco: https://support.google.com/youtube/answer/6388789, consultado el 2026-10-11). Lo de abajo es una convención del ICM, no un dato de la plataforma: ajustar al ver el primer render.

| Zona | Píxeles en 1920 × 1080 | Qué la tapa |
|---|---|---|
| Costados | x < 96 o x > 1824 (5 %) | borde de la pantalla, recorte en televisores |
| Arriba | y < 54 (5 %) | título y botones del reproductor al pasar el mouse |
| Abajo | y > 972 (10 %) | barra de progreso, controles y subtítulos del reproductor |

Texto, cifras, caras y gráficos van dentro de x 96-1824 e y 54-972.

## Pantalla final

- Las pantallas finales de YouTube ocupan los últimos 5-20 s del video y piden un video de al menos 25 s; hasta 4 elementos en 16:9 (fuente: https://support.google.com/youtube/answer/6388789). Si Pablo pide pantalla final, los últimos segundos dejan lugar libre para esos elementos; si no la pide, el video termina como diga su estilo.

## Composición

- **Persona (P):** el material 16:9 a pantalla completa, sin recortar; si hay que cerrar el plano (jump cut), se escala desde el centro de la cara. Ojos entre y 380 y 490 (35-45 %): ajustar en el primer render.
- **Frase clave:** abajo al centro, banda y 810-918 (75-85 % del alto), ancho máximo 1400 px.
- **Persona + panel (reencuadre):** la persona se corre al tercio izquierdo (cara hacia x 480-640) y el panel ocupa la derecha, x 1150-1824, y 54-972; el lado del panel se oscurece casi a negro.
- **Gráfico a pantalla completa:** todo su contenido dentro de la zona segura; lo más importante en el centro (y 270-810).

## Ritmo y duración

- Sin duración máxima propia: la decide el guion bloqueado (B05).
- El video tiene dos densidades: la del ARRANQUE (gancho, prueba, promesa: los primeros 30-60 s) y la del DESARROLLO. Cada estilo dice cuánto vale cada una; un largo no usa la densidad de arranque de principio a fin (eso es del reel).
- El gancho tiene que estar resuelto en los primeros 5 s: primera palabra dicha en los primeros 0,3 s.
- Cada 30-60 s aparece algo nuevo que sostiene la atención (un gráfico, un panel, un cambio de cámara, un loop abierto), según el estilo.
- Mirar cuadro por cuadro un largo entero no es viable: las etapas que revisan imagen lo hacen por tramos (A-013).

## Entregables

- `FINAL.mp4` y su `REPORTE.md`.
- Miniatura y capítulos (A-013): son de B13, que todavía no está documentada; si Pablo los pide, parar y avisar.
