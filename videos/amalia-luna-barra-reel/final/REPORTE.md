# REPORTE — amalia-luna-barra-reel

## Video

- Archivo: `videos/amalia-luna-barra-reel/final/FINAL.mp4` (28,3 MB; el mismo archivo que el candidato aprobado en B11, mismo hash).
- Formato técnico (ffprobe): H.264, 1080 × 1920 (9:16, sin rotación), 30 fps constantes, `yuv420p`, 4,01 Mb/s de video; audio AAC 48 kHz estéreo a 131 kb/s; `faststart`. Duración 54,5 s; 1.635 cuadros.
- QA final (`final/qa-final.json`): `OK`, todos los controles en verde (formato, metadata, sonoridad).
- Sonoridad: −14,3 LUFS, pico verdadero −1,8 dBTP (con limitador de pico en `montaje/mezcla.wav`).

## Estilos

- Edición: `estilos/edicion/amalia-ballet` (aprobado 2026-10-28).
- Gráficos: `estilos/graficos/amalia-ballet`, motor `seek` (`_sistema/motor/`).

## Material

- `C:\Users\pablo\Downloads\raw footage ballet Amalia Luna` — 4 clips verticales 576 × 1024, VFR normalizados a 30 fps: `VID-20261027-WA0000.mp4`, `VID-20261027-WA0001.mp4`, `VID-20261027-WA0002.mp4`, `VID-20261027-WA0004.mp4`.
- Sin b-roll: 0 IA de 0 pedidos y 0 propio (A-050). No hay créditos de kie.ai.
- Música: `Brass_and_Bounce.mp3` de la misma carpeta, desde 0, 54,5 s, con 1,5 s de fundido de salida. Es el único audio del video (sin voz, A-052).
- Sin marca y sin logo (ninguna).

## Estructura (de `SCRIPT_LOCK.md`)

| # | Función | Clip y tramo | Duración | Golpes de texto |
|---|---|---|---|---|
| 1 | gancho | WA0000 43,0-53,0 | 10,0 s | Cómo tener piernas fuertes y mejor postura. · Solo necesitas una barra… · …o el respaldo de una silla. |
| 2 | definición | WA0001 28,0-38,0 | 10,0 s | Uno: equilibrio en passé. · La rodilla mira hacia afuera. · El brazo sube sin que suban los hombros. |
| 3 | definición | WA0001 72,0-77,5 | 5,5 s | Dos: arabesque inclinado. · Torso y pierna en una sola línea. · Como un balancín. |
| 4 | definición | WA0001 144,0-149,0 | 5,0 s | La pierna sube desde el glúteo, · no desde la espalda. |
| 5 | definición | WA0002 88,0-95,0 | 7,0 s | Tres: plié en segunda. · Rodillas en la misma dirección que los pies. · Y la espalda, larga. |
| 6 | definición | WA0002 164,0-173,0 | 9,0 s | Cuatro: relevés con una pelota entre los tobillos. · Aquí trabajan las pantorrillas · y la parte interna del muslo. |
| 7 | cierre | WA0004 199,0-207,0 | 8,0 s | Sígueme para más. |

## QA

- B12 (`qa-final.json`): `OK`.
- B08: 7 segmentos, 54,5 s de video y de audio, 1.635 cuadros, diferencia 0,0 s y desvío de audio 0,0 s. Sin QA narrativo: el video no tiene voz y no hay transcripción que medir (A-052).
- B10c (última pasada, `LISTO pasada 2`): 7 bordes y 5 muestras sin fallas; control de la persona `0 tapadas, 0 cortes`; variedad `7 momentos, 0 repiten`.
- Fidelidad al estilo (`fidelidad/fidelidad.json`): `FUERA 4` — `ritmo.eventos_por_min` 5,505 contra la banda 10,992–21,837 y `ritmo.mediana_entre_eventos_s` 7,700 contra 2,337–4,097 (el material son cuatro tomas largas, el estilo prohíbe jump cuts y zooms sobre la persona y se pidieron 0 b-roll); las dos líneas `habla.*` no aplican sin voz.

## Lo que se corrigió en B11

- Pablo pidió tres cambios: (1) subir el contraste de las letras rosadas y agrandar todas las letras («están demasiado pequeñas»); (2) rehacer las flechas, líneas y la pelota, que «parecían hechos por alguien que no maneja bien la herramienta de gráficos»; (3) que el gancho empiece con «Cómo tener…».
- Se actualizó el estilo de gráficos (U02): mínimo de letra 90 px (serif 96–130, caligráfica 170–240, cajas de Inter 76–96, recortes 280–340), rosa sobre pared clara en magenta `#C83070` con halo neón, flechas y líneas como trazo de pincel, pelota con degradé y luz.
- Gancho final: «Cómo tener piernas fuertes y mejor postura.» (sin «sin gimnasio», como pidió Pablo al aprobar la estructura).
- En la última revisión de B10c se agrandaron las fichas de «sin que suban los hombros» (80 → 92 px), la pelota bajó al piso oscuro junto a los tobillos para no competir con «4 relevés», y «Sígueme» arranca antes del corte de 46,4 s para que se lea entera en el corte.

## Tiempo y costo

```
etapa  vuelta          inicio             fin  trabajo  espera
inicio      1  10-28 10:49:36  10-28 10:49:52      0.3     0.0
B01         1  10-28 10:49:53  10-28 10:50:48      0.9     0.0
B03         1  10-28 10:50:48  10-28 10:52:52      2.1     0.0
B04         1  10-28 10:52:52  10-28 10:52:52      0.0     0.0
B05         1  10-28 10:52:52  10-28 11:05:54      1.6    11.4
B06         1  10-28 11:05:54  10-28 11:07:04      1.2     0.0
B07         1  10-28 11:07:05  10-28 11:07:17      0.2     0.0
B08         1  10-28 11:07:18  10-28 11:08:19      1.0     0.0
B09         1  10-28 11:08:19  10-28 11:08:35      0.3     0.0
B10         1  10-28 11:08:36  10-28 11:10:49      2.2     0.0
B10b        1  10-28 11:10:49  10-28 11:49:56     39.1     0.0
B10c        1  10-28 11:49:56  10-28 12:16:20     26.4     0.0
B11         1  10-28 12:16:20  10-28 12:56:29      4.5    35.7
U02         1  10-28 12:56:29  10-28 13:24:21      0.0    27.9
B05         2  10-28 13:24:21  10-28 13:50:35      1.6    24.6
B06         2  10-28 13:50:35  10-28 13:51:34      1.0     0.0
B07         2  10-28 13:51:35  10-28 13:52:00      0.4     0.0
B10b        2  10-28 13:52:05  10-28 14:14:28     22.4     0.0
B10c        2  10-28 14:14:44  10-28 14:32:49     18.1     0.0
B11         2  10-28 14:32:49  10-28 14:43:31      1.4     9.3
B12         1  10-28 14:43:31  10-28 14:44:24      0.9     0.0
Total: 125.9 min de trabajo + 108.9 min de espera
Pedido -> aprobado: 233.9 min (trabajo 124.6 + espera 108.9 + sin registro 0.4)
AVISO B04 vuelta 1 dura 0 s (inicio y fin anotados juntos)
```

```
Costo (registro): 0.74 USD a precio de API; pagado 0.74 USD
  deepseek-flash   646 mensajes  0.74 USD (api)
  inicio   0.0023
  B01   0.0052
  B03   0.01
  B05   0.03
  B06   0.01
  B07   0.0019
  B08   0.0039
  B09   0.0023
  B10   0.0049
  B10b   0.21
  B10c   0.13
  B11   0.04
  U02   0.01
  B05   0.02
  B06   0.0065
  B07   0.0025
  B10b   0.11
  B10c   0.11
  B11   0.02
  sin etapa   0.0042
```

## Lo que quedó pendiente

- **Es la versión 1 para la revisión de la clienta (Amalia).** Puede pedir correcciones, hasta dos tandas. Cada tanda reabre B11 sobre este mismo video (`videos/amalia-luna-barra-reel`): no se limpia nada y B14 no se corre.
- El último cuadro (54,1–54,5 s) queda con la pose doblada, la cara tapada y la música plana. Arreglarlo pide mover el corte de cierre aprobado en B05 (cortar cerca de 53,4 s) y rehacer B08, B09 y B10.
- En las tomas de g06 (37–46 s) se ve un objeto marrón desenfocado arriba a la izquierda, del propio material (alguien tapa el lente). El estilo no reencuadra ni hace zoom sobre la persona.
- Fidelidad al estilo en `FUERA 4` (ritmo y `habla.*`): explicado en QA; no se puede subir el ritmo sin romper una regla del estilo o el pedido de 0 b-roll.
