# REPORTE — servicios-digitales-pbt-testimonio-pravin-reel

## Video

- Archivo: `final/FINAL.mp4` (mismo hash que `render/candidato.mp4` aprobado).
- Formato medido con ffprobe: H.264 1080 × 1920, 30 fps, AAC; 63,000 s; 26,96 MB.
- Estilo de edición: `reels-modernos-2026`. Estilo de gráficos: `liquid-glass` (pedido como "Glass"), con la marca `servicios-digitales-pbt` y el logo.
- Material: `C:\Users\pablo\Videos\Servicios Digitales PBT\Videos Sitio Web\Testimonio Pravin\Screenrecorder-2026-06-25-16-52-50-954.mp4`, más 3 capturas de la app Vida Digital enviadas por Pablo (`graficos/assets/app-*.jpg`) y la voz clonada de Pablo para el CTA (`montaje/cta/frase06.wav`, Qwen3-TTS de `icm-remedios-caseros/_sistema/voz`).

## Estructura (SCRIPT_LOCK v3)

Gancho (casi 3/4 menos de trabajo, más tiempo para ventas) → quién es Pravin (importación/exportación, Zona Franca, Vida Digital) → ANTES (pregunta de Pablo + caja, cuentas, stock, notas de venta, clientes: "un tremendo desorden") → DESPUÉS ("desde que cambiamos en la aplicación… fue como una mágica") → hecho a medida → reposición automática a China → catálogo en segundos → recomendación por rubros → logo + CTA con la voz de Pablo: "Servicios Digitales PBT. Software a medida. ¡Hago realidad tus ideas!" (slogan de https://www.serviciosdigitalespbt.site/servicios.html).

## QA

- B12 `qa_final.py`: OK (`final/qa-final.json`, `ok: true`).
- B08 QA narrativo: 11 de 12 líneas ubicadas; la que falta es "como una mágica" (WhisperX oye "máquia"/"máquina"); comprobada aparte con recortes del audio montado.
- Bordes de palabra revisados con la energía y el espectro del audio: "Digital" (fin 167,425 s del raw), "desorden" (258,95), "mágica" (231,585). Los tres se pusieron a mano en `montaje/cortes.json` porque `cortes.py` lleva el corte al mínimo de energía a ±40 ms del fin de palabra de WhisperX y cortaba dentro de la palabra.

## Corregido en B11 (6 vueltas)

1. Palabras cortadas ("ventas", "prepararlo", "restaurante") y orden del guion que hacía parecer difícil la app → script lock v3 (antes/después).
2. "Cinco áreas" → un ícono grande por área.
3. "Digital" y "desorden" cortados; colores de los gráficos → v4.
4. "Digital" (falta la /l/) y "mágica"; b-roll animado de la app en las tres menciones (teléfono con las capturas reales: zoom a "Pendientes", toques en la barra de módulos, PDF + QR, paso al catálogo abierto); subtítulos Montserrat 800 con pop por palabra y palabra clave amarilla; fondo blanco tecnológico (rejilla, puntos, líneas de datos) → v5.
5. CTA con la voz clonada de Pablo sobre el logo → v6, aprobada.

Los cambios de look (fondo, subtítulos, b-roll) son de este video; no se pasaron a los estilos (U01/U02 si Pablo los quiere para todos).

## Música

El estilo pide música; `video.md` dice `musica: ninguna`: salió sin música.

## Pendiente / fuera del estilo

- Dura 63 s (objetivo 60 s) por el CTA.
- Fidelidad: pausas de más de 0,3 s y efectos por minuto sobre la banda de las referencias; sin música.
- B10c no se repitió entero sobre v5/v6 (solo controles de textos, persona y variedad en 0, hojas de cuadros y QA técnico).

## Tiempo y costo

```
etapa         vuelta          inicio             fin  trabajo  espera
inicio             1  10-13 15:10:16  10-13 15:15:02      4.8     0.0
B01                1  10-13 15:15:02  10-13 15:17:01      2.0     0.0
B02                1  10-13 15:17:11  10-13 15:25:40      8.5     0.0
B03                1  10-13 15:25:46  10-13 15:27:55      2.1     0.0
B04                1  10-13 15:28:00  10-13 15:29:41      1.7     0.0
B04                2  10-13 15:30:36  10-13 15:30:58      0.4     0.0
B05                1  10-13 15:31:06  10-13 15:51:56     13.6     7.2
B02                2  10-13 15:52:03  10-13 15:56:23      4.3     0.0
B03                2  10-13 15:56:29  10-13 15:56:41      0.2     0.0
B04                3  10-13 15:56:46  10-13 15:58:33      1.8     0.0
B05                2  10-13 15:58:39  10-13 16:06:47      4.5     3.7
B02                3  10-13 16:06:48  10-13 16:09:47      3.0     0.0
B03                3  10-13 16:09:47  10-13 16:12:24      2.6     0.0
B02                4  10-13 16:12:24  10-13 16:12:35      0.2     0.0
B03                4  10-13 16:12:36  10-13 16:13:01      0.4     0.0
B04                4  10-13 16:13:01  10-13 16:13:34      0.6     0.0
B02                5  10-13 16:13:34  10-13 16:13:44      0.2     0.0
B03                5  10-13 16:13:44  10-13 16:13:59      0.2     0.0
B04                5  10-13 16:13:59  10-13 16:16:29      2.5     0.0
B05                3  10-13 16:16:29  10-13 16:22:15      3.6     2.1
B06                1  10-13 16:22:15  10-13 16:26:25      4.2     0.0
B05                4  10-13 16:26:25  10-13 16:27:48      0.1     1.2
B06                2  10-13 16:27:48  10-13 16:46:26     18.6     0.0
B07                1  10-13 16:46:29  10-13 16:54:53      8.4     0.0
B08                1  10-13 16:54:56  10-13 17:00:08      5.2     0.0
B09                1  10-13 17:00:13  10-13 17:01:23      1.2     0.0
B10                1  10-13 17:01:26  10-13 17:05:27      4.0     0.0
B10b               1  10-13 17:05:29  10-13 18:05:00     59.5     0.0
B10b               2  10-13 18:45:05  10-13 19:04:01     18.9     0.0
B10c               1  10-13 19:04:01  10-13 23:20:35    256.6     0.0
B11                1  10-13 23:20:35  10-13 23:30:04      0.8     8.7
B05                5  10-13 23:33:22  10-13 23:37:56      1.1     3.5
B06                3  10-13 23:37:56  10-13 23:40:23      2.5     0.0
B07                2  10-13 23:40:23  10-13 23:40:45      0.4     0.0
B08                2  10-13 23:40:45  10-13 23:54:20     13.6     0.0
B09                2  10-13 23:54:20  10-13 23:54:34      0.2     0.0
B10                2  10-13 23:54:34  10-13 23:56:29      1.9     0.0
B10b               3  10-13 23:56:29  10-14 00:16:09     19.7     0.0
B10c               2  10-14 00:16:09  10-14 00:30:13     14.1     0.0
B11                2  10-14 00:30:14  10-14 01:34:01      0.4    63.4
B11                3  10-14 01:58:42  10-14 04:47:15      0.0   168.6
B11                4  10-14 09:24:23  10-14 09:35:40      0.0    11.3
B11                5  10-14 09:50:52  10-14 09:55:40      0.0     4.8
B12 (abierta)      1  10-14 09:55:40                      0.0     0.0
Total: 850.9 min de trabajo + 274.5 min de espera
Pedido -> aprobado: 1125.4 min (trabajo 488.4 + espera 274.5 + sin registro 362.5)
```

Notas: B10c 1 (256,6 min) incluye el tiempo en que la sesión anterior se quedó sin tokens y el video estuvo parado; los cambios de las vueltas 2 a 5 de B11 (v4–v6) se trabajaron sin abrir de nuevo cada etapa en `tiempos.tsv`, así que su trabajo queda como espera.

```
Costo (registro): 0.0000 USD a precio de API; pagado 0.0000 USD
  codex-auto-review   163 mensajes  sin precio
AVISO modelo sin precio: codex-auto-review
```

El registro que encontró `costo.py` es de otro programa (codex), no de esta sesión; el costo de esta sesión no se ve desde la PC: sin dato.
