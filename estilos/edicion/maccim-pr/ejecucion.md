# Ejecución — estilo de edición maccim-pr

- A01 (2026-10-31): nombre por defecto = canal de la primera referencia (maccim_pr -> `maccim-pr`); Pablo no dio nombre.
- A01: 8 referencias pedidas; C5HCcktKMNw no se pudo bajar: Instagram devuelve "empty media response" sin sesión, y las cookies de Firefox/Edge/Chrome no sirvieron (Firefox sin sesión, Edge DPAPI, Chrome base bloqueada). Se sigue con las 7 restantes.
- A01: Instagram no ofrece H.264 (solo DASH VP9 + m4a, o progresivo de códec desconocido). Se bajó `bv*+ba/b` a `original.mp4` y se convirtió a H.264 + AAC con el comando de archivo local de A01 (`reference.mp4`). `original.mp4` queda (no se puede borrar).
- A01: `musica_declarada: si` en las 7 (Pablo: "ponle música de fondo nomás", leído como todas llevan música).
- A01: Instagram no informa duración ni vistas: `duracion_informada_s` es la del original bajado; `vistas_al_ingresar` null.
- A03: idioma sin --language (detección automática): 3 en español/inglés con habla, el resto letras de canciones.
- A04: Demucs, A04 y A05 corridos en lote con un log por etapa en la carpeta del estilo (no uno por referencia).
- A05: el-mary24 declarada con música (lectura de "ponle música de fondo nomás") y medida sin música (resto -60,7 LUFS); maccim-pr: musica.py sin tramos pero el espectrograma muestra música con drop a 4,0 s. Manda lo declarado.
- A05: ningún efecto diseñado en las 7; los candidatos de sfx.py son acentos de la música.
- A07/A08: letras Anton (títulos) e Inter (texto) de _sistema/fuentes, las más parecidas a las de las referencias.
- A08: aprobado 2026-10-31 con el chequeo (claves iguales al modelo, efectos en kit.json, música = §10).
