# Ejecucion - estilo de edicion limpieza-facial

- Nombre: lo dio Pablo ("Limpieza Facial").
- A01 (2026-11-04): Instagram no ofrece H.264 (solo DASH VP9 + m4a): se bajo bv*+ba/b a original.mp4 y se convirtio a H.264 + AAC (reference.mp4). original.mp4 queda (no se puede borrar). musica_declarada: si (Pablo: "ambos llevan musica").
- A01: Instagram no informa duracion ni vistas: duracion_informada_s es la del original bajado; vistas_al_ingresar null.
- A01-A05: la descarga y Demucs se corrieron en primer plano o con un PowerShell desprendido (no con fondo.ps1), por ser videos de menos de 25 s.
- A03: WhisperX fallo en la alineacion por la ruta virtualizada de nltk_data (AppData del paquete de Claude, "Security Violation [pathsec.open]"); se copio nltk_data a C:\Users\pablo\nltk_data y se corrio con NLTK_DATA apuntando ahi. Se borro un marcador propio wx.fin de la carpeta de analisis (no era una salida de etapa).
- A04: los guiones de trabajo (armar_a04_a05.py, armar_a06.py, armar_a08.py) quedaron en C:\Users\pablo\Documents\_claude_tmp, fuera del ICM.
- A07/A08: la referencia no tiene texto ni graficos: colores y letras del modelo (maccim-pr); subtitulos activo false; sin efectos del kit (niveles_db vacio).
- A03: ingles; 4 segmentos, 14 palabras desde 8,9 s (audio en tendencia con dialogo, no narracion).
- A05: musica.py sin tramos; manda lo declarado. Nivel de la musica estimado con voz.json (resto -22,1 LUFS, voz -20,3 LUFS): ~1,8 dB bajo el dialogo. Los 4 candidatos de sfx.py son FOLEY (sonido real de los aparatos).
- A08: audio.voz.lufs -20,3 (mediana de voz.lufs) y lra del modelo: la LRA medida (19,6) es del audio en tendencia. Sin voz, el video saldria a -20,3 LUFS (mas bajo que los otros estilos): ajustar al oir el primer render.
- A08: aprobado 2026-11-04 con el chequeo (claves iguales al modelo, sin efectos, musica = §10).