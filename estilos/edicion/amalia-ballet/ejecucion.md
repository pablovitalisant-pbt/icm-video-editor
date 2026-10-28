# Ejecucion - estilo amalia-ballet

- A01 (2026-10-28): Instagram no ofrece video avc1 por DASH (solo VP9); el filtro de A01 falla con "Requested format is not available". Se bajo el formato progresivo mp4 (`-f "b[ext=mp4]/b"`), que viene en H.264 + AAC: no hizo falta convertir.
- A01: Instagram no informa duracion ni vistas (NA): la validacion de duracion contra la informada no se pudo hacer; se anoto la medida.
- A01: musica_declarada = si en las tres (Pablo: pop latino, funk 70/80 conocido, pop tipo Britney Spears; no sabe a cual reel corresponde cada una).
- A01: nombre del estilo: Pablo dijo "Amanda-ballet"; se uso "Amalia Ballet" (la clienta es Amalia Luna).
- A02 (2026-10-28): las tres CFR 30 fps, 720x1280. color.py dice SIN PERSONA en las tres: el estilo no tendra objetivo de color.
- A03 (2026-10-28): las tres referencias no tienen voz: todo el texto va en pantalla y suena musica. WhisperX solo saco fragmentos de letra (1, 1 y 1 segmentos; 6, 13 y 1 palabras). La sincronia con palabras de A04 no aplica; el ritmo se mide contra la musica (A05).
- A05 (2026-10-28): sin efectos en las tres; los 27 candidatos de sfx.py en DYAKZiJKoP2 son el golpe de caja de la cancion (MUSICA). musica.py da cobertura 0,26/0,28/0,98: la voz cantada queda en vocals.wav; vale la musica declarada (todo el video). El nivel bajo la voz no se pudo medir (no hay narracion).
- A06: narrativa.py corrio con secciones tomadas del texto en pantalla (no hay habla).
- A07: sonidos/musica/pistas.json esta vacio: un video con este estilo necesita traer su pista.
- A08 (2026-10-28): letras agregadas a _sistema/fuentes (Playfair Display + Italic, Great Vibes, Inter; Pinyon Script se bajo para comparar y no se usa). Great Vibes es la mas parecida a la caligrafica rosa de las referencias. audio.voz y audio.musica son valores iniciales (las referencias no tienen narracion). Estilo aprobado por chequeo de A08.
