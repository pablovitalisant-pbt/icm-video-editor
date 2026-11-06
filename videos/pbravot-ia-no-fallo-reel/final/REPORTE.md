# REPORTE — pbravot-ia-no-fallo-reel

## Video
- Archivo: `videos/pbravot-ia-no-fallo-reel/final/FINAL.mp4` (mismo archivo que el candidato aprobado: si)
- Formato medido (ffprobe): 1080 x 1920, h264 a 30/1 cps; audio aac 48000 Hz, 2 canales
- Duracion: 59.97 s; peso: 68.1 MB
- Estilo de edicion: reels-modernos-2026; estilo de graficos: liquid-glass; formato: reel; sin marca ni logo
- Pedido de Pablo por encima de los estilos: fondos claros y color brillante y vibrante

## Material
- `videos/pBravoT - 002/VID_20261012_124041.mp4` (1920 x 1080, 30 cps variable, 530 s) y `guion.txt`

## Estructura (SCRIPT_LOCK.md)
- HOOK (6 filas)
- CONTEXTO / CONTRASTE (8 filas)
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
- Sin musica: sonidos/musica/pistas.json esta vacio (el estilo la pide; no es bloqueo).
- Color: el filtro del largo (montaje/color-filtro-pablo.json del largo), pedido de Pablo de grading brillante; fidelidad marca temperatura 0,134 (banda hasta 0,117).
- La cabeza fuera de su mitad (EDITING_STYLE §0) no se uso: en este material la cabeza toca el borde de arriba del cuadro vertical y el control de la persona marcaba CORTE.
- Critico de B10c: el mismo agente (no se abrio un crítico aparte).
- B10c p1: g03 corregido (el texto 'Parece simple' entraba antes de decirse). El cierre dura 0,8 s: no hay material despues de la ultima palabra.
- Fidelidad FUERA: pausas de mas de 0,3 s 10/min (banda hasta 8,4), efectos 12,98/min (borde de la banda, los pide el §0 de Pablo), temperatura, sin musica.
- Render: AVISO 219-247 ms por cuadro con el PC cargado por otros renders en paralelo (la pagina sin otros procesos baja de 200).

## B11, notas de Pablo (2026-10-12 21:58)
- Sonidos dobles ('S dobles', 'pregunta-ta'): cortes.py ponia margen antes y despues en cada corte entre tramos, y entre oraciones seguidas casi pegadas (hueco < 0,25 s) los dos margenes se pisaban y repetian 0,1-0,25 s de audio. Arreglo: las oraciones seguidas del raw (hueco < 1 s, sin oracion salteada) van en un solo tramo y cortes.py recorta las pausas por energia (script-lock nueva version; la anterior en script-lock-v1/v2.json). --post 0,12 (antes 0,08) para no comerse el final de las palabras. Verificado: 0 solapes.
- La posicion de cada grafico, efecto y encuadre se recalculo con los tiempos nuevos (anclas por palabra dentro del rango de su oracion).

## Tiempos
```
etapa     vuelta  trabajo  espera
B03            1     9.8     0.0
B08            1     4.3     0.0
B09            1     0.3     0.0
B10            1     3.8     0.0
B10c           1    22.4     0.0
B11            1     0.3   365.6
B12            1     0.0     0.0
Total: 162.7 min de trabajo + 365.6 min de espera
```
