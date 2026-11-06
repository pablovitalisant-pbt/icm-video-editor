# REPORTE — podologia-angie-reel

## El video

- Archivo: `videos/podologia-angie-reel/final/FINAL.mp4`
- Técnico (ffprobe): H.264 High, 1080 x 1920 (9:16, sin rotación), 30 fps, yuv420p, 5,68 Mbps; audio AAC 48 kHz estéreo 132 kbps.
- Duración: 15,500 s. Peso: 11.280.664 bytes (10,8 MB). `moov` al inicio (faststart).
- Estilo de edición: `podologia` (referencia green-eye-nails-DYX1hWsSyS4).
- Estilo de gráficos: `tipografia-cinetica`, motor propio (`motor: seek`).
- Formato: reel. Marca: ninguna. Logo: no.
- Material: `C:\Users\pablo\Downloads\Podologia clínica y depilaciones Angie\WhatsApp Video 2026-11-04 at 1.19.34 PM.mp4` (17,5 s, 478 x 850, VFR, con audio de ambiente, sin voz). Sin material de apoyo.
- Narración: texto en pantalla (video sin voz, A-052).

## Estructura (SCRIPT_LOCK.md v1, aprobado por Pablo con opción A)

| # | Función | Texto | Clip 2,0–17,5 s | Golpes |
|---|---|---|---|---|
| 1 | HOOK | «Así se limpia» · «una uña» | 2,0–5,0 s | 2 |
| 2 | DEMOSTRACION | «Fresa en el talón» · «durezas fuera» | 5,0–8,0 s | 2 |
| 3 | DEMOSTRACION | «Borde por borde» · «queda limpio» | 8,0–12,0 s | 2 |
| 4 | DEMOSTRACION | «Se apaga la fresa» | 12,0–14,0 s | 1 |
| 5 | PAYOFF | «Pie limpio» · «y suave» | 14,0–16,4 s | 2 |
| 6 | PAYOFF | «Podología Angie» | 16,4–17,5 s | 1 |

Cierre con el nombre del negocio: «Podología Angie», bloque 6.

## QA

- B12: `qa_final.py` → `OK`; `qa-final.json` con `ok: true` (9:16 sin rotación, metadata, captions sincronizados, sonoridad −14,4 LUFS / LRA 10,2 / −1,2 dBTP dentro de lo que pide el estilo).
- B08 (QA narrativo, sobre `montaje/qa-narrativo/planos.png`): los 6 planos caen sobre el bombo de la música, ningún tramo quieto pasa de 2,5 s, el texto no tapa la planta ni el pie, y el orden visual (uña → talón → borde → fresa apagada → pie → nombre) se sigue sin saltos.
- B10c: pasada 2 → LISTO; 11 de 11 heredados. El crítico separado (`autoeval/p1/critico.json`) dejó 3 señales que se revisaron una por una y quedaron documentadas en `ejecucion.md`: el salto de nivel a 6,9 s es de la pista (Pablo la hizo así), el primer cuadro blando es el freeze a 0,35 s sobre un material de 478 px, y el cierre sobre el plano más abierto estaba en el plan aprobado.

## Lo que se corrigió en B11

- **U02 (estilo de gráficos, 2026-11-04):** fondo de los textos ajustado para que el texto se lea sobre la lámpara blanca y la toalla.
- **U01 (estilo de edición `podologia`, 2026-11-05):** pedido de Pablo, "los clips de video se vean más vibrantes e iluminados". Regla nueva en `EDITING_STYLE.md` §15 y §18 y valores en `style-system.json` (`color.objetivo`: luma 0,45, contraste 0,55, saturación 0,38, temperatura +0,020, tinte −0,016; fuerza 0,9). El objetivo de `medidas.json` (luma 0,125) dejó de mandar. Resultado medido: luma media 0,316 → 0,432; piel 0,348 → 0,434; la saturación topó en 0,317 por el tope `eq saturation 1,72` con este material. Se volvió a montar, mezclar y renderizar desde el corte sin color conservado.
- **Señales del crítico:** ninguna se aplicó como cambio de imagen; las tres están explicadas en `ejecucion.md` (y arriba, en QA).

Tandas de correcciones del cliente: ninguna (`video.md` no tiene `correcciones_cliente`).

## Música

`Clinical Precision.mp3` (20,01 s, −15 LUFS, hecha por Pablo con Suno), desde 2,6 s; entra en el cuadro 1 y cierra con fundido de salida. Mezcla final −14,4 LUFS (A-052: sin voz, el texto narra y la música es el audio).

## B-roll

sin b-roll (0 b-roll IA pedidos, 0 propios: el material es una sola toma continua).

## Pendiente

- Nada bloqueante. Si Pablo quiere afinar el color más allá de lo que deja el material, el límite es la fuente de 478 px y el tope de saturación de `color.py` con este clip; se resolvería con un material de mayor resolución.
- B13 (portada y textos de publicación) y B14 (limpieza) solo si Pablo los pide.

## Tiempo y costo

```
etapa         vuelta          inicio             fin  trabajo  espera
inicio             1  11-04 13:46:02  11-04 14:07:48      0.0    21.8
B01                1  11-04 14:07:48  11-04 14:08:20      0.5     0.0
B02                1  11-04 14:08:20  11-04 14:16:29      2.3     5.8
B03                1  11-04 14:16:30  11-04 14:16:56      0.4     0.0
B04                1  11-04 14:16:56  11-04 14:17:14      0.3     0.0
B05                1  11-04 14:17:15  11-04 14:40:29      1.1    22.2
B06                1  11-04 14:40:29  11-04 14:41:52      1.4     0.0
B07                1  11-04 14:41:52  11-04 14:42:04      0.2     0.0
B08                1  11-04 14:42:04  11-04 14:44:00      1.9     0.0
B09                1  11-04 14:44:00  11-04 14:44:22      0.4     0.0
B10                1  11-04 14:44:23  11-04 14:46:36      2.2     0.0
B10b               1  11-04 14:46:36  11-04 15:02:14     15.6     0.0
B10c               1  11-04 15:02:15  11-04 15:15:11     12.9     0.0
B11                1  11-04 15:15:11  11-04 16:04:16      1.2    47.9
U02                1  11-04 16:04:31  11-04 16:46:25      3.2    38.7
B10b               2  11-04 16:46:25  11-04 16:52:25      6.0     0.0
B10c               2  11-04 16:52:25  11-04 17:03:02     10.6     0.0
B11                2  11-04 17:03:03  11-05 10:19:58      0.8  1036.2
U01                1  11-05 10:19:59  11-05 10:33:11      2.1    11.1
B08                2  11-05 10:34:24  11-05 10:34:24      0.0     0.0
B09                2  11-05 10:34:24  11-05 10:34:24      0.0     0.0
B10                2  11-05 10:34:25  11-05 10:35:27      1.0     0.0
B10b               3  11-05 10:35:28  11-05 10:39:59      4.5     0.0
B10c               3  11-05 10:39:59  11-05 10:54:45     14.8     0.0
B11                3  11-05 10:54:45  11-05 22:22:50      0.9   687.1
B12 (abierta)      1  11-05 22:22:59                      0.0     0.0
Total: 86.2 min de trabajo + 1870.7 min de espera
Pedido -> aprobado: 1956.8 min (trabajo 84.5 + espera 1870.7 + sin registro 1.6)
AVISO B08 vuelta 2 dura 0 s (inicio y fin anotados juntos)
AVISO B09 vuelta 2 dura 0 s (inicio y fin anotados juntos)
Costo (registro): 0.44 USD a precio de API; pagado 0.44 USD
  deepseek-flash   382 mensajes  0.44 USD (api, 1 en punta)
  inicio   0.0057
  B01   0.0030
  B02   0.01
  B03   0.0030
  B04   0.0029
  B05   0.0099
  B06   0.01
  B07   0.0018
  B08   0.0070
  B09   0.0013
  B10   0.0016
  B10b   0.06
  B10c   0.07
  B11   0.0082
  U02   0.02
  B10b   0.02
  B10c   0.05
  B11   0.02
  U01   0.0086
  B10   0.0048
  B10b   0.0068
  B10c   0.09
  B11   0.0074
  sin etapa   0.0055
```
