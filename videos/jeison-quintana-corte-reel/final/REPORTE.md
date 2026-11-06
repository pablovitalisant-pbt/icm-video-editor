# REPORTE — jeison-quintana-corte-reel

## El video

- Archivo: `videos/jeison-quintana-corte-reel/final/FINAL.mp4` (62,9 MB)
- Técnico (ffprobe): H.264 1080 × 1920, 30 fps, `yuv420p`, AAC 48 kHz estéreo, 56,000 s, 8,99 Mbps.
- Estilo de edición: `maccim-pr`. Estilo de gráficos: `maccim-pr`. Sin marca, sin logo.
- Material: los tres clips de `C:\Users\pablo\Downloads\Jeison Quintana` (WhatsApp, 1.20.51 PM, 1.21.08 PM y 1.20.52 PM), más la pista `Barbershop Reel.mp3` desde el segundo 18,2 (hecha en Suno por Pablo).
- Sin voz (A-052): el texto en pantalla narra; la música es el audio.

## Estructura (SCRIPT_LOCK.md, versión 2, aprobado por Pablo)

| # | Función | Clip | Desde–hasta | Texto en pantalla |
|---|---|---|---|---|
| 1 | HOOK | clip 1 | 0–6 s | «Tu mejor versión.» · «Empieza aquí.» |
| 2 | DEMOSTRACION | clip 1 | 40–46 s | «A medida.» · «Cada línea, en su lugar.» |
| 3 | DEMOSTRACION | clip 2 | 28–34 s | «El detalle se nota.» |
| 4 | DEMOSTRACION | clip 1 | 566–573 s | «Calor que relaja.» |
| 5 | DEMOSTRACION | clip 3 | 0–6 s | «Cinco minutos sin apuro.» |
| 6 | DEMOSTRACION | clip 1 | 470–476 s | «Barba perfilada.» · «Navaja, pulso y temple.» |
| 7 | DEMOSTRACION | clip 1 | 936–943 s | «Te asesoramos.» · «Lo que te queda a ti.» |
| 8 | PAYOFF | clip 2 | 644–650 s | «El cambio.» |
| 9 | PAYOFF | clip 2 | 370–376 s | «Ahora mírate.» |

## Resultado del QA

- B08, QA narrativo (sin voz): la duración de `corte.mp4` es la de `cortes.json` (56,0 s, ±1 cuadro) y `montaje/qa-narrativo/planos.png` muestra que cada bloque enseña lo que dice su plano. Regenerado en B12 con el bloque 8 nuevo.
- B10b: `control-persona.json` `OK 113 cuadros con persona, 0 tapadas, 0 cortes`; `variedad.py` `OK 9 momentos, 0 repiten`.
- B10c: `autoeval.py --veredicto` `LISTO pasada 3: sin fallas` (14 imágenes miradas una por una). `fidelidad.py` (sin `--estilo`, A-052): `FUERA 4`, las tres de `habla` que no aplican sin voz y `efectos.por_min` 1,07 por la revelación de §8 del estilo.
- B12: `qa_final.py` en verde (`final/qa-final.json`, `ok: true`), `FINAL.mp4` idéntico al candidato aprobado (mismo hash).

## Lo que se corrigió en B11 (pedido de Pablo)

1. **Textos sobre caras**: g03 (12,0–17,6 s) cruzaba la cabeza del barbero; pasó a la columna izquierda. En la segunda pasada se corrigieron además g01 (la segunda línea partía en dos renglones sobre el pelo del cliente; quedó en uno) y g07 (el extremo derecho cruzaba la cara de un hombre de pie; las dos líneas pasaron de ancho 918 a 780).
2. **Copy**: los 13 textos se reescribieron por el deseo en vez del nombre del paso (fuentes consultadas: Reelry, SocialCTL, Viterno, Booksy, Turbiner, barberiaclub).
3. **Variedad**: el bloque 8 pasaba a la banda media y disparaba `MONOTONO`; se cambió al plano abierto del cliente ya sin la capa (clip 2, 644–650 s) y se rehízo el montaje, el color, la persona y el recorte.

## B-roll

Sin b-roll IA (se pidieron 0). B-roll propio: todo el material son los tres clips del local.

## Pendiente

- Pablo envía `FINAL.mp4` en HD por WhatsApp al cliente.

## Tiempo y costo

```
etapa       vuelta          inicio             fin  trabajo  espera
inicio           1  11-04 13:37:29  11-04 14:02:28      0.0    25.0
B01              1  11-04 14:02:28  11-04 14:43:01     22.7    17.9
B02              1  11-04 14:43:01  11-04 14:43:02      0.0     0.0
B03              1  11-04 14:43:02  11-04 14:47:41      4.7     0.0
B04              1  11-04 14:47:41  11-04 14:48:44      1.1     0.0
B05              1  11-04 14:48:44  11-04 14:50:22      0.0     1.6
B06              1  11-04 14:50:22  11-04 14:55:15      4.9     0.0
B07              1  11-04 14:55:26  11-04 14:55:36      0.2     0.0
B08              1  11-04 14:55:37  11-04 15:01:08      5.5     0.0
B09              1  11-04 15:01:08  11-04 15:01:28      0.3     0.0
B10              1  11-04 15:01:29  11-04 15:05:29      4.0     0.0
B10b             1  11-04 15:05:30  11-04 15:47:33     42.0     0.0
B10              2  11-04 15:47:34  11-04 15:51:11      3.6     0.0
B10b             2  11-04 15:51:11  11-04 16:18:45     27.6     0.0
B10              3  11-04 16:18:45  11-04 16:21:55      3.2     0.0
B10b             3  11-04 16:21:56  11-04 16:42:30     20.6     0.0
B10              4  11-04 16:42:30  11-04 16:45:25      2.9     0.0
B10b             4  11-04 16:45:25  11-04 17:07:02     21.6     0.0
B10c             1  11-04 17:07:02  11-04 17:10:16      3.2     0.0
B11              1  11-04 17:10:16  11-05 10:14:49      1.6  1022.9
B11 cambios      1  11-05 10:14:49  11-05 11:09:43     54.9     0.0
B11              2  11-05 11:09:50  11-05 22:11:19      0.1   661.4
Total: 225.1 min de trabajo + 1728.8 min de espera
Pedido -> aprobado: 1953.8 min (trabajo 224.7 + espera 1728.8 + sin registro 0.4)
```

```
Costo (registro): 0.56 USD a precio de API; pagado 0.56 USD
  deepseek-flash   698 mensajes  0.56 USD (api, 1 en punta)
  inicio   0.0028
  B01   0.03
  B03   0.03
  B04   0.0073
  B05   0.0013
  B06   0.04
  B07   0.0019
  B08   0.01
  B09   0.0019
  B10   0.0047
  B10b   0.20
  B10   0.0033
  B10b   0.02
  B10   0.0043
  B10b   0.02
  B10   0.0018
  B10b   0.02
  B10c   0.01
  B11   0.01
  B11 cambios   0.15
  B11   0.0021
  sin etapa   0.0026
```

Sin b-roll IA, no hay créditos de kie.ai.
