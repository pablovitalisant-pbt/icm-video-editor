# REPORTE — pbravo-roles-reel

Entregado el 2026-10-04. Segunda entrega del mismo día: Pablo aprobó el candidato en B11 y después pidió efectos de sonido (U01); `FINAL.mp4` es el candidato con efectos que aprobó (mismo hash). La imagen no cambió respecto de la primera entrega; cambió solo el audio.

## El video

- `videos/pbravo-roles-reel/final/FINAL.mp4`
- Reel 9:16, 1080 × 1920, 30 fps, H.264 yuv420p + AAC 48 kHz estéreo, faststart. 61,33 s, 53,2 MB (medido con ffprobe).
- Sonoridad −14,2 LUFS, pico −3,2 dBTP.

## Estilos

- Edición: `servicios-digitales-pbt-jack-roberts` (creado en este pedido desde https://www.youtube.com/shorts/wSZOGKzo3qE; aprobado por Pablo en A07).
- Gráficos: `producto-celeste` (creado en este pedido desde el mismo video; aprobado por Pablo en G02 en la segunda vuelta: la primera no se parecía al video de Jack).
- Marca: `marcas/servicios-digitales-pbt`.

## Material

- `C:\Users\pablo\Videos\Servicios Digitales PBT\Cómo construir\Método pBRAVO\raw.mp4`, tramo 138,09-218,6 s (Bloque 2 del guion, "Los tres roles").

## Estructura (SCRIPT_LOCK versión 1, opción 1)

14 tramos: gancho ("Tienes que olvidarte... de pensar en la inteligencia artificial como una herramienta y comenzar a pensar en ella como trabajadores que están trabajando para ti"), el método se trabaja con roles, rol 1 (tú, dueño del producto: negocio, problema, producto), rol 2 (Director Técnico: una IA como Claude o ChatGPT; toma tu visión y la convierte en estrategia técnica), rol 3 (Programador: otra IA como Claude Code o Codex; ejecuta lo definido), remate (tú decides, el Director Técnico traduce, el Programador ejecuta). CTA escrito en el último gráfico: Método pBRAVO + serviciosdigitalespbt.site.

## Montaje

- 16 momentos: 8 de pantalla partida (gráfico arriba, persona abajo), 6 de gráfico a pantalla completa, 2 con la persona a pantalla completa (0-2,6 s y 52,8-54,2 s). 14 gráficos, 37 golpes; cortes secos.
- Subtítulos continuos: 70 grupos de 1 a 3 palabras.
- Efectos de sonido: 25, según la pauta del estilo (EDITING_STYLE §9): 7 whoosh (los cortes a pantalla completa y la entrada del primer gráfico, 2,6 s), 7 ding, 5 pop, 2 teclados, 1 error (5,7 s), 1 riser (53,4-55,9 s), 1 bass drop (55,9 s), 1 revelación mágica (59,4 s). Todos bajo la voz (−10 a −18 dB).
- Sin música.

## QA

- `qa_final.py` sobre `FINAL.mp4` (con efectos): 14 de 14 controles (`final/qa-final.json`).
- QA narrativo (B08): 14 de 14 líneas del script ubicadas en orden; tres con similitud 0,84-0,89 por variantes de la transcripción automática ("Cloud Code", "sea definido"), no por palabras cortadas.
- Gráficos: `lint` 0 errores, `check` `"ok": true`, `revisar_kit.py` OK, `qa_graficos.py` OK 14 gráficos.
- Cara: `qa_cara.py` OK, 123 muestras con cara, ningún tramo tapado.

## Corregido en B11 (antes de mostrar el candidato)

- Subtítulos que quedaban sobre la cara al cambiar de estado, y el de la costura tocando la zona de los ojos: reubicados (y 932 en pantalla partida).
- Tarjetas "Rol 2" y "Rol 3" vacías hasta que se decía el nombre: ahora muestran el número grande.
- El número 1 tapado por su ficha encendida en el gráfico del método.

## Pendiente o a tener en cuenta

- Voz: −14,2 LUFS con rango 1,9 LU; el estilo pide −13,5 ± 1 y 2,5-3,5 LU. El raw está a −29,4 LUFS y subirlo 17,5 dB con limitador la deja más pareja de lo pedido.
- Efectos: los sonidos se eligieron por nombre en Mixkit sin poder oírlos, y los niveles son iniciales; Pablo los aprobó al oír el candidato. El texto completo de la licencia de efectos de sonido de Mixkit no se pudo leer (solo su resumen oficial: uso comercial sin atribución).
- Música: el estilo la pide (el referente la lleva 13 dB bajo la voz) y el video no tiene: no hay archivo ni herramienta que la mezcle.
- Subtítulos: no hay etapa ni herramienta del ICM para ellos; se hicieron con `videos/pbravo-roles-reel/armar_subtitulos.py`, solo para este video. Un video nuevo con este estilo necesita lo mismo.
- En pantalla partida el subtítulo pisa unos 20 px del borde de abajo de dos gráficos (34,5-37,6 s y 49,7-52,8 s).
- El subtítulo "primer rol" (14,1 s) empieza en minúscula.
- Los gráficos no tienen animación de salida y van pegados uno al otro, sin los 0,3 s de separación de B06: es lo que pide el estilo de edición (cortes secos), y se aparta de la regla 13 del motor.
- El filtro de descarga de A01 (`height<=1080`) baja 480p en videos verticales: en este pedido se corrigió a mano.
- Nada de esto está en git: el modo de ejecución no hace commits.
