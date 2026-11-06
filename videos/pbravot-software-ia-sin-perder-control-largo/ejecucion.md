# ejecucion.md

## B01
- Formato largo pedido por Pablo; estilos alex-hormozi (edicion) y 3d-estilizado (graficos) y sin marca ni logo, dichos por Pablo en la parada de inicio.
- Video principal: VID_20261011_124845.mp4, unico video de la carpeta.
- El guion no tiene extension; el inventario lo cuenta como "otro".
## B02
- WhisperX small del video entero en 300 s. 76 segmentos, 1340 palabras, todas con tiempo.
- Tramo: todo el video (el pedido dice editar el video con su guion).

## B03
- encuadres.py no corre: el material es 16:9 y el formato es largo (el paso 6 es para pasar a vertical).
- La hoja del tramo con un cuadro cada 40 s (video de 634 s).

## B05
- Dos opciones: 1 todo el guion sin tomas fallidas (~5:55 con x1,15), 2 sin u15, u45-u53, u63-u64 (~5:20).
- Musica: el estilo no lleva (EDITING_STYLE §10), nada que elegir.

## B06
- cortes.py: 382,0 s, 151 segmentos (91 entre tramos, 59 de pausa), velocidad x1,15 (2,88 -> 3,31 palabras/s).
- Se corrigio el script lock (v1, mismo dia): el tramo de u79 cortaba antes de 'funciona,'; ahora hasta 504,45 s.
- 25 momentos, 24 con grafico. Encuadre alterna 1,0/1,2 en cada salto (origen_y 0,31, la altura de los ojos).
- Sin zoom animado: la frase mas fuerte (u86) tiene dos cortes de pausa dentro y el zoom los dejaria a la vista.
- Transicion de luz al entrar al ejemplo (u11) y desenfoque al entrar a los tres roles (u33).

## B08
- montar.py salio con codigo 1: 382,067 s contra 382,000 s esperados (2,0 cuadros; 151 bordes pegados a la rejilla de 30 fps). Audio y video calzan (desvio 6 ms). Se sigue con ese corte: el desfase acumulado al final (67 ms) queda bajo los 0,15 s de tolerancia de las anclas.
- Color hacia el objetivo del estilo (fuerza 0,8): luma 0,436 -> 0,322, contraste 0,786 -> 0,698, temperatura 0,005 -> -0,034. corte-sin-color.mp4 queda como copia.
- QA narrativo: 92/92 lineas ubicadas en orden; tres bajo 0,9 por variantes de la transcripcion ('la vayas' por 'lo vayas', 'la llave' por 'las llaves', y 'que' en 377,9 s, que se oye pero WhisperX no escribe).
- tiempos: el fin de B08 quedo anotado antes de terminar el QA narrativo (corrio en paralelo con B09).

## B09
- master_voz con --lra 4,0 (el del estilo) comprimia de mas: el corte entra con LRA 4,1 (apenas sobre 4,0), toma la rama del compresor y sale en 1,7 LU (no cumple). Con --lra 4,2 entra en la rama sin compresor: -16,8 LUFS, LRA 3,5, -1,4 dBTP (cumple el rango 3-4 de EDITING_STYLE 11).
- Sin musica (el estilo no lleva).

## B10 (segunda vuelta, otro agente retoma el video)
- El primer persona.mp4 salio en 1080 x 1920 con el material horizontal achicado entre dos franjas: la composicion Montaje toma siempre el tamano de formatos.reel (Root.tsx), aunque el plan diga largo. Falta en B10_render/CONTEXT.md: para largo, el comando necesita `--width 1920 --height 1080`.
- Probado con un still del cuadro 800 (26,67 s, escala 1,2): con esos dos parametros sale 1920 x 1080, a pantalla completa y con el encuadre del plan. Se volvio a renderizar persona.mp4 con el comando de la etapa mas `--width 1920 --height 1080` (sobrescribe).
- El recorte que corria desde las 14:25 sobre el persona.mp4 vertical se detuvo (no servia); render\recorte\alfa.mp4 y contorno.mp4 quedaron a medias y se sobrescriben en B10b.
- Sobran: graficos\control-formato-persona-vs-corte.jpg y control-formato-still-1920.jpg (los cuadros de esta comprobacion).

## B10b (segunda vuelta, desde el paso 2)
- recorte.py sobre el persona.mp4 nuevo (1920 x 1080): 11460 cuadros en 2968 s (258 ms por cuadro).
- La primera tanda de hojas (hoja-2 a hoja-4) salio con cuadros viejos de la persona: graficos\.fondo\30 tenia los cuadros del persona.mp4 vertical y el motor solo volvio a sacar los que cada hoja pedia. Se arreglo sola cuando una hoja pidio el video entero; las hojas se repitieron.
- Las hojas .png de 25 cuadros pesan mas de 1 MB y no se pueden leer: se pasaron a .jpg (hoja-N.jpg).
- Critica propia en graficos\revision.md (2 vueltas). Cambios: persona en ventana con su fondo en V y R; estudio de 800 px y persona solo en su lado en I y D; g03 a V, g09, g13 y g17 a D, g18 a R.
- Control de la persona: 0 CORTE; quedan 4 TAPADA (121,5 s, 125,5 s, 286,5 s y 287 s: una mano que sale del cuadro o queda detras del estudio en dos gestos). No se arreglo (habria que dejar 10 y 20 s sin la persona): va a "Decidi yo" de B11.
- variedad.py en OK.
- Candidato: 11460 cuadros en 1763 s (152 ms por cuadro), 1920 x 1080, con --fundido 0,4.

## B10c
- autoeval.py --pasada 1: 165 bordes y 5 muestras en 739 s, 0 fallas medidas (duracion igual, -16,8 LUFS, pico -4,0 dBTP).
- Con 165 bordes (150 cortes) no se pudieron mirar todos. Se miraron en tandas (p1\tandas\v01 a v06 y muestras.jpg) los 42 bordes donde entra o sale un grafico y las 5 muestras; los 123 bordes que son solo un corte quedaron en null en revision.json. De esos solo se midio la luz de cada cuadro del candidato (signalstats): ningun cuadro blanco o negro suelto; el unico pico es la transicion de luz del plan (50,67 s) y el ultimo cuadro del fundido.
- Por eso no hay veredicto de autoeval.py (revision.json incompleto) ni critico aparte: el programa de este agente no abre subagentes sin que Pablo lo pida. Falta en el contrato de B10c como se revisa un largo.
- Fallas vistas: (1) borde 165: el grafico del cierre salia 0,8 s antes del final. Arreglado en index.html (el ultimo grafico se queda hasta el fundido). El render por tramos (--tramos 380.9-382.009) marco "fuera de los tramos cambio t=0,27 s (y 464 mas)" e hizo el render completo (1715 s). (2) muestra fin: el audio termina con la ultima palabra ("programarlo") y el fundido de 0,4 s cae sobre ella: cierre corto. No se arreglo: nace en el corte (B06/B08) y pide rehacer de B06 en adelante. Va a B11.
- fidelidad.py: FUERA 4. ritmo.eventos_por_min 15,7 (banda 5,7-7,8) y mediana entre eventos 2,1 s (banda 4,9-6,6): el plan alterna el encuadre 1,0/1,2 en cada salto; habla.pausas_mas_03_por_min 6,3 (banda 15,5-21,0); efectos.por_min 3,0 (banda 0,45-2,45). No se arreglo en esta pasada: pide rehacer B06 a B10b (unas 2,5 h). Va a "Decidi yo" de B11 para que Pablo decida.

## B11
- qa_final.py: 2 controles en rojo. faststart (el moov va despues del mdat en el candidato del motor) y duracion (382 s contra "<= 180 s": el control aplica el limite del reel a un largo). El resto en verde.
- Hoja de 32 cuadros (render\hoja.png y hoja.jpg): sin hallazgos nuevos.
- Vista previa en 720p: render\vista-previa.mp4.

## B11 (cambios de Pablo, 2026-10-11 21:49)
- Pidio: graficos con fondo claro y paleta fresca y moderna con iconos que resalten; la voz un poco mas arriba; color fresco, vibrante y brillante (no apagado). Son del look y del montaje en general: U02 (3d-estilizado) y U01 (alex-hormozi).
- U02: guia.md puntos 4, 6, 7, 8 y 9 (estudio claro #F5F7FB, coral #FF5A36, indigo #4B4DFF, tinta #0F172A, pictogramas de color); muestra/index.html y su hoja rehechas (control de la persona en 0). estilo.md sigue diciendo "estudio oscuro" en su descripcion: se cambia al aprobar.
- U01: EDITING_STYLE 11 (voz -16,7 a -14,0 LUFS; "un poquito" = paso moderado, y -14 es el nivel al que normaliza YouTube) y 15 (color: luma 0,293 a 0,46, contraste 0,677 a 0,82, saturacion 0,354 a 0,44, temperatura -0,039 a 0,0, fuerza 0,8 a 1,0); mismos valores en style-system.json. La fidelidad de B10c va a marcar color y sonoridad fuera de las bandas de medidas.json: manda el ajuste.
- En este video: graficos\index.html con la paleta nueva (la version oscura queda en graficos\index-oscuro.html); montaje\color-filtro.json recalculado sobre corte-sin-color.mp4 (eq brightness 0,030, contrast 1,056, saturation 1,50), todavia sin aplicar.
- Las dos paradas (U02 paso 3 y U01 paso 4) se juntaron en una, con cuadros de este video (render\vista\graficos-paleta-nueva.jpg y color-antes-despues.jpg), antes de rehacer B08 color, B09, B10, recorte y B10b (unas 2 h).
- Sobra: render\vista\color-prueba.jpg, hoja-9.jpg (pruebas).

## Vuelta 2 (Pablo aprobo el look nuevo, 2026-10-11 21:55)
- U02 y U01 anotados: ajustes.md y CAMBIOS.md de 3d-estilizado y de alex-hormozi; estilo.md con aprobado 2026-10-11.
- B08 color: color.py --aplicar sobre corte-sin-color.mp4 con el filtro nuevo, salida corte.mp4 (303 s). El corte no cambio: no se repite el QA narrativo.
- B09: master_voz --lufs -14.0 --lra 4.2 (con 4.0 toma la rama del compresor, como en la primera vuelta): sale -14,5 LUFS, LRA 2,7, -1,4 dBTP, cumple; el limitador baja 10,8 dB (antes 7,3): escuchar las oclusivas. Mezcla -14,5 LUFS, -1,5 dBTP.
- La consola de este agente corta a los 60 s: B10, recorte, candidato, control, variedad y las vistas previas van encadenados en un solo guion en segundo plano (log render\cadena.log); tiempos.tsv anota B10 y B10b a mano al final.
- Cadena en segundo plano: persona 1920 x 1080 (14,6 min), recorte (2864 s), candidato (1825 s, 157 ms por cuadro), control 0 CORTE y las mismas 4 TAPADA de antes (121,5, 125,5, 286,5 y 287 s), variedad OK. Total 6041 s.
- qa_final: los mismos dos rojos conocidos (faststart y el limite de duracion del reel). Hoja de 32 cuadros (render\hoja.png) sin hallazgos.
- Vistas: render\vista-previa.mp4 (720p) y render\vista\candidato-480p.mp4 (para el telefono).

## B11 (vuelta 3) y B12
- Pablo pidio cambiar el efecto de los 0:10 por un whoosh mas agradable y con eso aprobo. Era el drop del gancho (10,37 s): en visual-moments.json pasa a whoosh (el de la biblioteca, elegido por Pablo el 2026-10-01); B07 de nuevo y B09 mezcla (-14,5 LUFS, -2,2 dBTP). Es un cambio de este video: la regla del estilo sigue pidiendo el drop.
- Solo cambio el audio: en vez de rehacer persona, recorte y candidato (~1,5 h, mismas imagenes), se puso mezcla.wav sobre el video del candidato con ffmpeg (video copiado, AAC 384k, faststart). Eso tambien saca el rojo de faststart.
- B12: FINAL.mp4 igual en bytes al candidato; qa_final solo con el rojo de duracion (limite del reel).
- 2026-10-12: qa_final.py corregido con permiso de Pablo (el tope de 3 min y el aviso de 60 s solo para formato reel); qa_final de nuevo sobre FINAL.mp4 (largo): ok true.
- 2026-10-12 B14: limpiar_video.py libero 11318.7 MB; queda final/FINAL.mp4.

- 2026-10-13 00:14 Pablo aprobo B11 (v2). B12: final/FINAL.mp4 (copia identica del candidato), final/qa-final.json OK, final/REPORTE.md.
