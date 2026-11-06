# REPORTE — jeison-quintana-barberia-reel

## Video
- Archivo: `videos/jeison-quintana-barberia-reel/final/FINAL.mp4` · reel 1080 × 1920, 30 fps, H.264 + AAC 48 kHz estéreo, faststart · 37,0 s · -14,3 LUFS, pico -1,2 dBTP.
- Cliente: barbería de Jeison Quintana (Arica). Sin marca ni logo (pedido de Pablo).
- Estilo de edición: `maccim-pr` (nuevo, de 7 reels de barbería de Instagram) · estilo de gráficos: `maccim-pr` (nuevo, mismas fuentes).
- Material: 7 clips de WhatsApp (478 × 850, VFR) de `C:\Users\pablo\Downloads\barber`; se usaron los 7. WA0006 (CapCut) ampliado a 1,25 para que no se vea la marca de agua.
- Narración: sin voz; texto en pantalla (A-052).

## Estructura (SCRIPT_LOCK v1.1, opción B)
¿Cuándo fue tu último buen corte? · Así llegó. · Barbería Jeison Quintana / Arica · Primero, el corte. · Cada detalle, · a máquina y a mano. · Barba al detalle. · El ritual de la toalla. · Relájate. · Y así se fue. (revelación en el beat, 23,8 s) · Corte y barba. · Con su café, como debe ser. · Te esperamos. · Barbería Jeison Quintana · Arica.

## Música
Barbershop_Swagger (Suno, generada por Pablo), desde su segundo 2,2 con fundido de entrada; efecto `magia` en la revelación.

## B-roll
Sin b-roll IA; todo el material es propio.

## QA
- B08 (sin voz): hoja de planos contra el script; 2 planos movidos dentro de su clip (v1.1), textos iguales.
- B10c: 1 pasada, todos los bordes y muestras bien; crítico = el mismo agente (AVISO).
- B12 `qa_final.py`: todo en verde.

## Lo que se corrigió en B11
- Letras más grandes (Pablo): narración Inter 800 96 px, nombre Anton 116 px; aplicado también al estilo de gráficos (U02).
- Volumen (Pablo, al aprobar): de -21 a -14,3 LUFS; estilo de edición ajustado (U01: audio.voz.lufs -14,2). Solo se cambió el audio del candidato aprobado.

## Tiempo y costo
```
etapa         vuelta          inicio             fin  trabajo  espera
inicio             1  10-31 18:27:34  10-31 19:15:01      0.0    47.5
B01                1  10-31 19:15:01  10-31 19:16:11      1.2     0.0
B02                1  10-31 19:16:11  10-31 19:47:22      2.0    29.2
B03                1  10-31 19:47:22  10-31 19:49:41      2.3     0.0
B04                1  10-31 19:49:41  10-31 19:49:41      0.0     0.0
B05                1  10-31 19:49:41  10-31 19:56:39      0.5     6.5
B06                1  10-31 19:56:40  10-31 19:58:07      1.4     0.0
B07                1  10-31 19:58:07  10-31 19:58:21      0.2     0.0
B08                1  10-31 19:58:21  10-31 20:01:05      2.7     0.0
B09                1  10-31 20:01:05  10-31 20:01:28      0.4     0.0
B10                1  10-31 20:01:28  10-31 20:03:05      1.6     0.0
B10b               1  10-31 20:03:05  10-31 20:14:25     11.3     0.0
B10c               1  10-31 20:14:26  10-31 20:18:55      4.5     0.0
B11                1  10-31 20:18:55  10-31 21:30:52      0.3    71.6
B10b               2  10-31 21:31:13  10-31 21:35:11      4.0     0.0
B11                2  10-31 21:35:12  10-31 21:41:46      0.0     6.6
Total: 36.4 min de trabajo + 161.3 min de espera
Pedido -> aprobado: 194.2 min (trabajo 32.5 + espera 161.3 + sin registro 0.4)
AVISO B04 vuelta 1 dura 0 s (inicio y fin anotados juntos)

Costo (sin_dato): sin dato; pagado 0.0000 USD
AVISO no hay registro del programa ni gasto declarado ni tasa
```
Nota: los 47,5 min de "inicio" incluyen la creación de los dos estilos (A01-A08, G01-G02), anotada como espera.

## Pendiente
- Entrega a Andrés (agente de ventas): este ICM no tiene una carpeta suya; el video queda en `final/`.
- Calidad de imagen limitada por el material (WhatsApp 478 × 850).

## Corrección después de entregar (2026-10-31, Pablo: "el texto tapa las caras")
- Causa: el texto iba a una altura fija por bloque; en los primeros planos caía sobre ojos y boca. El control de la persona no lo detectó (mide % del cuerpo con umbral 10 %) y la autoevaluación la hizo el mismo agente.
- Arreglo: cada texto se ubica en la zona libre de la cara de su plano (rostro.py sobre persona.mp4). Mismos textos, tamaños, música y volumen. Control de la persona: 0 tapadas; qa_final en verde.
- `FINAL.mp4` = versión corregida; la anterior queda como `FINAL-v1.mp4`.
