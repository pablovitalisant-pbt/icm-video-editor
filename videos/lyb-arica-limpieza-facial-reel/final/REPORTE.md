# Reporte — Centro Integral LyB Arica · limpieza facial (reel)

## Tiempo y costo

```
etapa         vuelta          inicio             fin  trabajo  espera
inicio             1  11-04 13:41:41  11-04 14:06:21      0.0    24.7
B01                1  11-04 14:06:21  11-04 14:07:14      0.9     0.0
B02                1  11-04 14:07:14  11-04 14:08:29      1.2     0.0
B02                2  11-04 14:08:46  11-04 14:14:04      0.3     5.0
B03                1  11-04 14:14:04  11-04 14:16:05      2.0     0.0
B04                1  11-04 14:16:06  11-04 14:16:36      0.5     0.0
B05                1  11-04 14:16:36  11-04 14:40:35      2.0    22.0
B06                1  11-04 14:40:35  11-04 14:41:50      1.2     0.0
B07                1  11-04 14:41:50  11-04 14:42:21      0.5     0.0
B08                1  11-04 14:42:21  11-04 14:51:12      8.8     0.0
B09                1  11-04 14:51:16  11-04 14:52:36      1.3     0.0
B10                1  11-04 14:52:36  11-04 14:55:16      2.7     0.0
B10b               1  11-04 14:55:16  11-04 15:38:42     43.4     0.0
B10c               1  11-04 15:38:48  11-04 17:03:06     84.3     0.0
B11                1  11-04 17:03:07  11-05 10:17:37      0.0  1034.5
U02                1  11-05 10:17:37  11-05 10:33:38      1.6    14.4
B10b               2  11-05 10:34:00  11-05 10:56:53     22.9     0.0
B10c               2  11-05 10:56:53  11-05 11:14:35     17.7     0.0
B11                2  11-05 11:14:36  11-05 22:22:23      0.2   667.6
B12 (abierta)      1  11-05 22:22:23                      0.0     0.0
Total: 192.5 min de trabajo + 1768.2 min de espera
Pedido -> aprobado: 1960.7 min (trabajo 191.6 + espera 1768.2 + sin registro 0.9)
Costo (registro): 0.74 USD a precio de API; pagado 0.74 USD
  deepseek-flash   754 mensajes  0.74 USD (api, 1 en punta)
  inicio   0.0044
  B01   0.0038
  B02   0.0065
  B02   0.0033
  B03   0.0097
  B04   0.0045
  B05   0.02
  B06   0.01
  B07   0.0041
  B08   0.03
  B09   0.0090
  B10   0.0050
  B10b   0.16
  B10c   0.20
  B11   0.0095
  U02   0.02
  B10b   0.08
  B10c   0.13
  B11   0.04
  sin etapa   0.0056
```

## El video

- `final/FINAL.mp4`: H.264 + AAC, 1080 × 1920 (9:16), 30 fps, 48,5 s, 1455 cuadros, 38,7 MB. Sin `faststart` quedó en rojo en el QA del candidato y se rehizo el empaquetado sin recodificar antes de entregar.
- Vista previa de 720p: `render/vista-previa.mp4` (7,8 MB).

## Estilos y material

- Estilo de edición: `limpieza-facial`. Estilo de gráficos: `tipografia-cinetica` (fondo crema, Anton + Playfair Display Italic + Archivo Narrow, escala de 1,5).
- Material: un video de 82,8 s grabado con el teléfono dentro de la sala (576 × 1024, cámara en mano, 31 cortes propios) y la lámina del servicio (1080 × 1080) como fuente del texto y de los datos del cierre.
- Sin marca y sin logo (Pablo no nombró marca en la parada de inicio).
- Sin b-roll: 0 IA de 0 pedidos y 0 propio (el material no trae más clips). Sin créditos de kie.ai.

## Estructura

Reel de 14 bloques, 48,5 s: gancho con el primer plano del rostro y la paleta ultrasónica, y después la sesión en orden hasta el cierre con los datos.

| # | Función | Plano (raw) | Dura | Texto en pantalla |
|---|---|---|---|---|
| 1 | HOOK | 17,7–21,7 | 3,65 s | Limpieza facial · Hidrafacial · deluxe |
| 2 | Demostración | 1,7–5,4 | 3,35 s | Todo empieza · en la piel |
| 3 | Demostración | 6,1–10,1 | 3,65 s | Limpieza · y exfoliación |
| 4 | Demostración | 15,7–17,7 | 1,65 s | Capa · por · Capa |
| 5 | Demostración | 21,7–24,9 | 2,85 s | Paleta · ultrasónica |
| 6 | Demostración | 24,9–28,3 | 3,05 s | Extracción · de impurezas |
| 7 | Demostración | 28,8–32,2 | 3,25 s | Una · por · Una |
| 8 | Demostración | 39,4–42,6 | 2,85 s | Mascarilla · que hidrata |
| 9 | Demostración | 43,7–47,0 | 2,95 s | Y trabaja · en profundidad |
| 10 | Demostración | 53,6–57,1 | 3,15 s | Martillo frío · descongestiona |
| 11 | Demostración | 57,1–60,6 | 3,15 s | Spray · de oxígeno |
| 12 | Demostración | 65,2–69,0 | 3,45 s | Masaje · y tonificación |
| 13 | Demostración | 72,2–75,0 | 2,45 s | Hidratación · profunda |
| 14 | PAYOFF | 76,0–80,5 | 4,50 s | Protección solar · 1 H 30 · $40.000 · evaluación gratuita · sin costo |

El video es sin voz (A-052): el texto en pantalla narra y la música es la base de la pista. `textos.json` lista los 28 textos con el segundo en que se ven.

## Resultado del QA

- B12 (`final/qa-final.json`): 14 controles, 0 en rojo — formato 9:16 sin rotación, metadata, `faststart`, sonoridad de la música y color dentro de la banda del estilo.
- B08 (corte): 14 segmentos, 1455 cuadros, diferencia 0,0 s con `cortes.json`; la hoja de planos muestra en cada bloque lo que dice su texto.
- B10b (gráficos): control de la persona `90 cuadros con persona, 0 tapadas, 0 cortes`; `variedad.py` `14 momentos, 0 repiten`. `autoeval.py --veredicto`: `LISTO pasada 3: sin fallas`.
- Fidelidad al estilo de edición: color, música y efectos dentro de la banda. Quedan fuera `ritmo.eventos_por_min` 38,351 (banda 44,542–60,262) y `ritmo.mediana_entre_eventos_s` 1,283 (0,850–1,150), y las tres líneas `habla.*`, que no aplican sin voz. El ritmo está atado a los 31 cortes propios del material y el corte quedó bloqueado en B05.

## Lo que se corrigió en B11

- Pablo pidió cambiar el look de los gráficos (U02): el fondo negro pasó al crema del estilo, cada frase combina dos letras (Anton manda, Playfair Display Italic acompaña, Archivo Narrow en etiquetas) y los tamaños bajan de 1,5 en 1,5 desde el alto de la palabra. Se aprobó en U02 el 2026-11-05.
- Los gráficos se rehicieron sobre ese look: la persona va en una ventana pegada al borde de abajo, con su cuadro real, y la frase arriba sobre el crema, así nada tapa la cara.
- El crítico aparte marcó cuatro bloques con la primera línea sobre la zona legible (y < 270): se midieron con Pillow (265, 253, 245 y 259) y se bajaron las líneas de «LIMPIEZA FACIAL», «CAPA», «UNA» y «MARTILLO FRÍO» hasta 276, 286, 288 y 274. Los otros dos avisos se revisaron a tamaño real y no eran fallas.
- El primer cuadro del feed ya trae «LIMPIEZA FACIAL» puesta (el resorte arranca 0,35 s antes del 0).

## Pendientes

- Nada del video. Quedan en disco los intermedios de la corrida (`render/persona-nuevo.mp4`, `render/recorte-nuevo/`, `render/corte-sin-color.mp4`, hojas y recortes de revisión); se liberan con B14 cuando Pablo lo pida.
