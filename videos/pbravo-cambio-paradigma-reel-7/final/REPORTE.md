# REPORTE — pbravo-cambio-paradigma-reel-7

Entregado el 2026-10-05. Aprobado por Pablo en B11 (ronda 6, con tres cambios).

## El video

- Archivo: `videos/pbravo-cambio-paradigma-reel-7/final/FINAL.mp4` (no va a git; es copia exacta del candidato aprobado, mismo hash).
- Formato: reel 1080 × 1920, 30 fps, H.264 yuv420p, audio AAC 48 kHz estéreo. 59,9 s, 81,6 MB.
- Estilo de edición: `servicios-digitales-pbt`. Estilo de gráficos: `stickers-pastel`.
- Material: `raw.mp4` del Método pBRAVO, tramo "Bloque 1 — el cambio de paradigma".

## Estructura

`SCRIPT_LOCK.md` v1 (aprobada por Pablo el 2026-10-01): HOOK ("la inteligencia artificial no elimina la necesidad de dirección, sino que la cambia") → REVELACION ("el cambio de paradigma") → CONTEXTO (dos alternativas) → PROBLEMA (explicar, esperar, pagar, corregir) → CONTRASTE (hoy la IA asume buena parte del trabajo técnico) → CONTRASTE ("no te vas a convertir en programador") → PAYOFF (dirigir un equipo de IA) → CTA visual de `SERVICIOSDIGITALESPBT.SITE` con el logo, sin voz, en los últimos ~4 s.

## Control (B12)

- `final/qa-final.json`: 15 de 15 controles en verde. Formato 1080 × 1920, 30 fps, H.264 yuv420p, AAC 48 kHz estéreo, faststart; sonoridad −16,8 LUFS (para −16,7 ± 1,0), pico −3,2 dBTP (≤ −1,0), sincronía a/v 0,004 s, primer cuadro 102,7 (no negro), fundido final 0 (casi negro), duración 59,904 s.
- QA narrativo del corte (B08), `montaje/qa-narrativo/ubicacion.json`: 8 de 8 líneas del guion ubicadas en el corte, similitud 1,0, `sin_ubicar` vacío (el corte no cambió en B11).
- `render/qa-cara.json`: ningún gráfico tapa la cara (118 muestras con cara).

## Lo que se corrigió en B11

Sobre el candidato que salió de B10c (ronda 6), con los tres cambios que pidió Pablo:

- **El cierre se leía chico.** La dirección web era un renglón dentro de una tarjeta blanca grande y el logo pesaba más que ella. Ahora `g10.html` es una tarjeta de 920 × 900 en la zona segura con la llamada a la acción en una banda de destacado Mentha Pop de punta a punta (56 px, `font-weight: 800`, una sola línea) y el logo arriba, más chico que el texto: el enlace es lo que mejor se lee de la pantalla. Se sacó el resplandor `#g10-brillo` (era un destello del sol detrás del texto).
- **Un pulso donde el estilo pide reposo.** g03, g05 y g10 llevaban un destacado (escala 1 → 1,06 → 1) puesto en B10c para tapar tramos `quieto`; el estilo no pide latido ahí (S-084). Se reemplazó por el reposo de DESIGN.md 7: un empuje continuo, escala 1 → 1,03, `ease: "none"`, cada pieza en su centro.
- **El lugar quedaba vacío mientras el gráfico se armaba.** En g03, g07 y g09 la primera pieza entraba chica y el panel quedaba solo hasta que llegaba lo demás. Ahora lo primero que entra lo hace con cuerpo, grande y centrado en su lugar (g03 1,333×, g07 2,133×, g09 2,909×), y recién se corre y se achica a su lugar en el golpe que llena el panel (g03 golpe 3, g07 golpe 3, g09 golpe 2).
- Controles de la ronda: `lint` 0 errores; `revisar_kit.py` OK 9 archivos (17 variables y 3 clases del kit); `check` `"ok": true`; `vuelta_graficos.py` en 355 s → `graficos/critica/r6/metricas.json` con `hallazgos: []` y `vacio` 0 s en los gráficos tocados (0,167 s en g09); `capa_final.py` OK 1798 cuadros en 1821 s (desenfoque de movimiento); `qa_graficos.py` OK 8 gráficos; `qa_cara.py` OK 118 muestras.

## Música

No lleva. `audio.musica = null` en el estilo de edición: el video va con la voz y los efectos de sonido, sin pista musical.

## Pendiente

- La falla 17 de la crítica (ritmo 7: el lector aparte ve la misma fila de tarjetas en los paneles de g05 y g07 sobre la banda del estilo). Pablo la aprobó tal como quedó en la parada de B11.
- B13 (portada y textos de publicación): solo si Pablo lo pide.
