# ejecucion — pbravot-ia-no-fallo-reel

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

- 2026-10-13 00:14 Pablo aprobo B11 (v2). B12: final/FINAL.mp4 (copia identica del candidato), final/qa-final.json OK, final/REPORTE.md.

- 2026-10-13 01:15 Por pedido de Pablo: finales copiados (hash verificado) a C:\Users\pablo\Videos\pBravoT-002 listos para publicar; borrados mp4/jpg/png/wav/ttf/log/csv/tsv de esta carpeta. Quedan solo md/json/html/txt como registro.
