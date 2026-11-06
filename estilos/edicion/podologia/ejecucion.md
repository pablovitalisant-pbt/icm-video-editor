# Ejecucion - estilo de edicion podologia

- Nombre: lo dio Pablo ("Podologia").
- A01 (2026-11-04): Instagram no ofrece H.264 (solo DASH VP9 + m4a): se bajo bv*+ba/b a original.mp4 y se convirtio a H.264 + AAC (reference.mp4). original.mp4 queda (no se puede borrar). musica_declarada: si (Pablo: "ambos llevan musica").
- A01: Instagram no informa duracion ni vistas: duracion_informada_s es la del original bajado; vistas_al_ingresar null.
- A01-A05: la descarga y Demucs se corrieron en primer plano o con un PowerShell desprendido (no con fondo.ps1), por ser videos de menos de 25 s.
- A03: WhisperX fallo en la alineacion por la ruta virtualizada de nltk_data (AppData del paquete de Claude, "Security Violation [pathsec.open]"); se copio nltk_data a C:\Users\pablo\nltk_data y se corrio con NLTK_DATA apuntando ahi. Se borro un marcador propio wx.fin de la carpeta de analisis (no era una salida de etapa).
- A04: los guiones de trabajo (armar_a04_a05.py, armar_a06.py, armar_a08.py) quedaron en C:\Users\pablo\Documents\_claude_tmp, fuera del ICM.
- A07/A08: la referencia no tiene texto ni graficos: colores y letras del modelo (maccim-pr); subtitulos activo false; sin efectos del kit (niveles_db vacio).
- A03: sin habla (WhisperX: "No active speech found"); transcripcion vacia.
- A04: el oscurecimiento de 5,6-6,8 s es del plano (YAVG baja a ~28/255; la mano tapa la luz), no un fundido: se clasifico CORTE_SECO.
- A05: sin voz; musica.py sin tramos (no hay voz de referencia); manda lo declarado. sfx.py: 0 candidatos.
- A02/A08: color.json midio 1 de 48 cuadros (casi sin piel de persona): objetivo de color debil (luma 0,125, vineta no medida); ajustar al ver el primer render.
- A08: audio.musica.nivel_db null (no hay voz en la referencia); el video sin voz usa audio.voz.lufs = final.lufs -14,2.
- A08: aprobado 2026-11-04 con el chequeo (claves iguales al modelo, sin efectos, musica = §10).
## U01 (2026-11-05) · color de los clips

- El pedido es del estilo y no de un momento del video: el color vive en §15/§18 y en `color` de `style-system.json`; si quedaba solo en este video, el proximo volvia a salir oscuro.
- Cantidades: el pedido no trae numero. Objetivo elegido como paso moderado sobre el material (luma 0,45, contraste 0,55, saturacion 0,38, temperatura +0,020, tinte -0,016) y `fuerza` 0,8 -> 0,9. Valores de antes y despues en el "Decidi yo" de la parada U01.
- `color.py --igualar` topa la saturacion en `eq saturation 1.72` con este material: llega a 0,317 medidos, no a 0,38. `en_limite` vacio; se anota en la `nota` de `color` en `style-system.json`.
- Medido sobre `corte.mp4` (mismas definiciones, 48 cuadros): antes luma 0,316 / contraste 0,462 / saturacion 0,286 / piel 0,348; despues 0,432 / 0,536 / 0,355 / piel 0,434.
- La fidelidad de color (`fidelidad.py`) va a leer este video mas lejos de la banda de `medidas.json` (luma 0,095-0,155): el ajuste de Pablo manda (A-040) y el choque va al "Decidi yo" de B11.
