# REPORTE — pbravot-software-ia-sin-perder-control-largo

## Video
- Archivo: `final/FINAL.mp4` (igual en bytes al candidato aprobado).
- Formato largo: 1920 × 1080, 16:9, H.264 yuv420p, 30 fps constantes, AAC estéreo 48 kHz; 6:22 (382,0 s); 373,5 MB (7,8 Mbps).
- Estilo de edición: `alex-hormozi`. Estilo de gráficos: `3d-estilizado`. Sin marca y sin logo. Sin música (el estilo no la lleva).
- Material: `videos/pBravoT-001/VID_20261011_124845.mp4` (634 s, una cámara) y el guion "Cómo desarrollar software con IA sin perder el control (método PBRAVOT)".

## Estructura
Todo el guion, de Hook a Cierre y CTA, sin las tomas fallidas: 92 líneas en el orden del guion (`SCRIPT_LOCK.md`), corte a ×1,15 de velocidad, 151 segmentos. 24 gráficos (problema, método, tres partes, ciclo A-B-C-D, la regla, el mapa, CTA y próximo video).

## QA
- B08, QA narrativo: 92 de 92 líneas ubicadas en orden; tres bajo 0,9 por variantes de la transcripción.
- B12, `qa_final.py`: todo en verde salvo "duración" (382 s contra "≤ 180 s"): el control aplica el límite del reel a un video largo; no es una falla del video.
- Sonoridad final: −14,5 LUFS, pico −2,2 dBTP.
- Control de la persona: 0 bordes cortados a la vista; 4 cuadros con una mano detrás de un panel (2:01 y 4:46). Variedad: ningún momento repite al anterior.

## Lo que se corrigió en B11
1. El video de la persona había salido vertical (la composición de Remotion toma el tamaño del reel): se rehízo en 1920 × 1080.
2. Pedido de Pablo: gráficos sobre fondo casi blanco con coral e índigo; color fresco y vibrante; voz más arriba (−16,8 → −14,5 LUFS). Quedó en los estilos `3d-estilizado` (U02) y `alex-hormozi` (U01), con sus `ajustes.md`.
3. Pedido de Pablo: el drop de los 0:10 se cambió por el whoosh de la biblioteca. Solo cambió el audio: la mezcla nueva se puso sobre el mismo video del candidato (sin volver a renderizar las imágenes) y con faststart.

## Pendiente
- El ritmo queda más rápido que el del estilo (15,7 cambios de imagen por minuto contra 5,7–7,8) y con menos pausas largas; el audio termina justo en la última palabra.
- La regla del estilo `alex-hormozi` sigue pidiendo un drop en el gancho (EDITING_STYLE §9): el cambio a whoosh fue solo para este video.
- Para el ICM (no se cambia desde aquí): B10 no dice que el formato largo necesita `--width 1920 --height 1080`; `qa_final.py` aplica a un largo el límite de duración del reel; B10c no dice cómo revisar 165 bordes.

## Tiempos
| Etapa | Vuelta | Trabajo (min) | Espera (min) |
|---|---|---|---|
| B01 | 1 | 0,4 | 0,0 |
| B02 | 1 | 6,8 | 0,0 |
| B03 | 1 | 0,0 | 0,0 |
| B04 | 1 | 0,4 | 0,0 |
| B05 | 1 | 0,8 | 2,2 |
| B06 | 1 | 5,7 | 0,0 |
| B07 | 1 | 0,1 | 0,0 |
| B08 | 1 | 12,8 | 0,0 |
| B09 | 1 | 10,3 | 0,0 |
| B10 | 1 | 14,3 | 0,0 |
| B10b | 1 | 166,4 | 0,0 |
| B10 | 2 | 15,1 | 0,0 |
| B10c | 1 | 56,1 | 0,0 |
| B11 | 1 | 6,0 | 222,2 |
| B08 | 2 | 6,0 | 0,0 |
| B09 | 2 | 2,5 | 0,0 |
| B10 | 3 | 101,0 | 0,0 |
| B11 | 2 | 2,3 | 25,7 |
| B12 | 1 | 0,3 | 0,0 |

Total: 392,3 min de trabajo + 250,1 min de espera. B10b vuelta 1 incluye el tiempo en que el primer agente dejó el video y el segundo lo retomó; B10 vuelta 3 es la cadena de persona, recorte, candidato y controles en segundo plano.