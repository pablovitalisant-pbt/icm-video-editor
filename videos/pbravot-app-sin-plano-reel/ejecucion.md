# ejecucion.md

## B01
- Uno de 6 reels por tematica del guion que pidio Pablo el 2026-10-12 (edicion reels-modernos-2026; graficos tipografia-cinetica en los reels 1-2, liquid-glass en 3-4, infografia-pizarra en 5-6, por el orden en que los nombro). Sin marca ni logo (respuesta a la parada de inicio).
- Video principal: VID_20261011_124845.mp4, unico video de la carpeta.
- B01-B03 de los 6 reels corrieron encadenados en un guion en segundo plano (la consola del agente corta a los 60 s); tiempos de B03 anotados al final de la cadena.
## B02
- raw-transcript.json copiado de pbravot-software-ia-sin-perder-control-largo (mismo raw y mismo tamano, B02 paso 1).
- Tramo elegido por tematica (no por guion-tramo.txt: el guion no se dijo textual).
## B03
- Material apaisado: eventos.py y encuadres.py (todas las tomas en modo una).
## B04-B05
- content-map.json, ESTRUCTURA.md y estructura-filas.json (las filas de la opcion 1, para armar el script lock) generados con un guion de trabajo a partir de unidades-tramo.json.
- Sin musica: el estilo la pide, pero sonidos/musica/pistas.json esta vacio.
- Color: el del estilo (natural, saturacion 0,258).
## B10c / B11 (2026-10-12)
- autoeval --pasada 1: 0 fallas medidas. Revision de bordes hecha por el mismo agente sobre hoja de 32 cuadros (sin critico separado: no se pudo lanzar subagente en esta sesion).
- control-persona: 0 tapadas, 0 cortes. variedad: OK.
- fidelidad: FUERA musica (el estilo pide musica, pistas.json vacio) -> se entrega sin musica, se avisa a Pablo.
- qa_final: unico rojo faststart (salida del motor) -> se corrige en B12 con remux +faststart.
- master_voz: pico de voz sobre objetivo en algunos reels; el audio final sale de mezcla.wav (<= -1.0 dBTP), aceptado.
- Subtitulos: banda/caja fija por linea con revelado progresivo de palabras (decision de diseno, se mantiene).
- Nota: carpeta vacia videos\_reels-logs creada por error; no se borra (A-020).
- tiempos.py: estados B10b/B11 quedaron desfasados por reejecuciones concurrentes; tiempos aproximados.

## Ajustes de Pablo tras B11 (2026-10-12, 08:21)
- Pidio: fondos claros, subtitulos grandes y bold de color que resalte, color como el video largo, textos que se alcancen a leer, pantalla dividida en dos mitades (no la persona en ventana) con la cabeza que a veces sale de su mitad, y efectos de sonido.
- Estilo reels-modernos-2026 corregido (U01): EDITING_STYLE §0, ajustes.md, CAMBIOS.md, style-system.json (subtitulos, pantalla_dividida, textos, color, sfx).
- B08 color: color.py --aplicar con el filtro del video largo (montaje\color-filtro-largo.json) sobre corte-apaisado.mp4 -> corte-apaisado-color.mp4; persona-h.mp4 = ese video + audio de corte-voz.mp4; recorte.py -> render\recorte-h.
- B10b: la pagina toma la persona del material apaisado: completa en vertical sin grafico; con grafico, mitad de abajo 1:1 (S) o 1,25x con la cabeza sobre la linea usando persona(t) (O, uno de cada tres). Linea en y 900, subtitulo centrado en 900 (1180 a pantalla completa).
- Ventanas: el ultimo texto queda 2,0 s; si el grafico siguiente llega a menos de 0,8 s, se pasa directo. Textos anteriores en lista.
- B09: plan\efectos-v2.json (whoosh por grafico, pop por texto, click en catalogos, golpe_grave al abrir, ding al cierre) -> mezcla-v2.wav (mezclar.py); el candidato lleva mezcla-v2 y +faststart.
- Gancho: g01 suma el texto PEDIDO A LA IA desde 'tu' (0,14 s) para que haya texto desde el primer cuadro; SOLO FACHADA ahora queda 2 s (antes se iba a los ~0,4 s). Acento #FF4B1F sobre fondo #F6F3EC.
- Falla del motor encontrada: la cache graficos\.fondo cuenta los jpg de la carpeta; una prueba con --cuadros (hasta 45,5 s) dejo los ultimos cuadros del persona.mp4 vertical viejo y el compuesto los uso (ultimo segundo roto). Se renombro .fondo a .fondo-viejo-vertical (no se borra, A-020) y se rehizo el candidato. Arreglo propuesto para render.mjs: guardar en fondo.json los cuadros sacados, no contarlos.
- Encuadre de la mitad de abajo por segmento con rostro.json (arriba de la cara y centro de los ojos): S 1:1 con la cara desde y 960; O 1,25x con la cara desde y 870 (el pelo pasa la linea ~150-190 px); L 1,1x con la cara corrida a la izquierda. Ciclo S-O-L por grafico (uno de cada tres con la cabeza afuera).
- variedad.py marca MONOTONO (persona en media-abajo) y algunos REPITE entre graficos seguidos: es el diseno de pantalla dividida que pidio Pablo (la persona siempre ocupa la mitad de abajo de borde a borde); el cambio entre graficos lo dan el contenido, la escala S/O/L y la cabeza afuera. Se acepta y se avisa en la parada.

## B11 ronda 2 y B12 (2026-10-12)
- Pablo pidio quitar la linea de la division (sobre todo con la cabeza afuera) y aprobo con ese cambio. La pagina ya no dibuja la linea; se rehizo el candidato. Estilo: EDITING_STYLE §0 (sin linea) y §15 (color brillante y vibrante como regla).
- B12: FINAL.mp4 = candidato (mismo hash), qa_final en verde, REPORTE.md. La primera copia de B12 salio antes de terminar algunos renders (Select-String sin -CaseSensitive confundio 'fin <id>' con 'FIN'); se volvio a copiar y verificar.
- 2026-10-12 B14: limpiar_video.py liberó 1745.1 MB; queda final/FINAL.mp4.
- 2026-10-12 B14: .fondo-viejo-vertical se devolvio a su nombre .fondo para que limpiar_video.py lo borre (682.1 MB mas).

- 2026-10-13 00:14 Pablo aprobo B11 (v2). B12: final/FINAL.mp4 (copia identica del candidato), final/qa-final.json OK, final/REPORTE.md.
