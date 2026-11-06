# REPORTE — pbravot-pregunta-olvidada-reel

## Video
- Archivo: `videos/pbravot-pregunta-olvidada-reel/final/FINAL.mp4` (mismo archivo que el candidato aprobado: si)
- Formato medido (ffprobe): 1080 x 1920, h264 a 30/1 cps; audio aac 48000 Hz, 2 canales
- Duracion: 43.70 s; peso: 30.8 MB
- Estilo de edicion: reels-modernos-2026; estilo de graficos: infografia-pizarra; formato: reel; sin marca ni logo
- Pedido de Pablo por encima de los estilos: fondos claros y color brillante y vibrante

## Material
- `videos/pBravoT - 002/VID_20261012_124041.mp4` (1920 x 1080, 30 cps variable, 530 s) y `guion.txt`

## Estructura (SCRIPT_LOCK.md)
- HOOK (1 filas)
- PUNTO numerado / REVELACION (8 filas)
- CTA (1 filas)

## QA
- qa_final del FINAL: OK (14 controles en verde de 14)
- Autoevaluacion B10c: ver `graficos/autoeval/veredicto.json`

## Musica
- El estilo pide musica y el video salio sin ella: sonidos/musica/pistas.json esta vacio.

## Lo que paso (de ejecucion.md)
## B01-B02
- Ingesta y transcripcion copiadas del largo pbravot-contrato-antes-del-codigo-largo (mismo raw, mismo tamano en bytes; B02 paso 1).
- Marca: ninguna, sin logo (Pablo, parada de inicio del pedido).
- Seleccion de oraciones aprobada por Pablo en la parada de B05 del largo (plan de reels R1-R6); por eso este reel no tiene parada propia en B05.

## B06-B10c
- Sin musica (pistas.json vacio). Color: filtro del largo. Cabeza fuera de su mitad: no (CORTE).
- variedad.py marco MONOTONO (5 de 9 momentos con la persona abajo): g01 y g05 pasan a tablero a pantalla completa.
- Critico: el mismo agente.
- B10c: los subtitulos escribian 'PEBRABOT' (asi lo transcribe WhisperX); corregido a 'pBravoT' en graficos/subtitulos.json y vuelto a renderizar ese tramo.

## Tiempos
```
etapa     vuelta  trabajo  espera
B03            1     3.3     0.0
B08            1     4.9     0.0
B09            1     0.3     0.0
B10            1     4.1     0.0
B11            1     0.2   365.0
B12            1     0.0     0.0
Total: 141.6 min de trabajo + 365.0 min de espera
```
