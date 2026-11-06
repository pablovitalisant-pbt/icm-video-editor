# REPORTE — pbravot-fase-a-bloqueante-reel

## Video
- Archivo: `videos/pbravot-fase-a-bloqueante-reel/final/FINAL.mp4` (mismo archivo que el candidato aprobado: si)
- Formato medido (ffprobe): 1080 x 1920, h264 a 30/1 cps; audio aac 48000 Hz, 2 canales
- Duracion: 51.10 s; peso: 35.6 MB
- Estilo de edicion: reels-modernos-2026; estilo de graficos: tipografia-cinetica; formato: reel; sin marca ni logo
- Pedido de Pablo por encima de los estilos: fondos claros y color brillante y vibrante

## Material
- `videos/pBravoT - 002/VID_20261012_124041.mp4` (1920 x 1080, 30 cps variable, 530 s) y `guion.txt`

## Estructura (SCRIPT_LOCK.md)
- HOOK (1 filas)
- REVELACION / MATIZ (9 filas)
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
- B10c: los subtitulos escribian 'PEBRABOT' (asi lo transcribe WhisperX); corregido a 'pBravoT' en graficos/subtitulos.json y vuelto a renderizar ese tramo.
- Tipografia cinetica sobre fondo claro (pedido de Pablo; la guia pide negro). Sin musica. Color: filtro del largo. Cabeza fuera de su mitad: no (CORTE).
- variedad.py: g02 repetia a g01 y 5 de 8 momentos con la persona abajo: g02 y g05 pasan a pantalla completa.
- Critico: el mismo agente.

## Tiempos
```
etapa     vuelta  trabajo  espera
B03            1     2.9     0.0
B08            1     3.9     0.0
B09            1     0.4     0.0
B10            1     4.8     0.0
B12            1     0.0     0.0
Total: 498.5 min de trabajo + 0.0 min de espera
```
