# EDITING_STYLE — maccim-pr (reels de barbería)

Gramática sacada de 7 reels de barbería de Instagram (A-040). Valores con número: rango de `medidas.json` (mín–máx) y mediana como objetivo. Las referencias se citan como `[id s]`. La estructura narrativa de los referentes no pasa al estilo (A-015).

> Las referencias no se parecen en ritmo: la mayoría de las medidas `ritmo.*` de `medidas.json` "varía mucho" (de 6 a 77 cambios por minuto). Lo común a todas es la forma (antes → revelación sobre la música), no la cadencia exacta.

## 1. Identidad visual
- El material manda: imagen real de la barbería, el corte siempre visible, sin gráficos decorativos. Cuando aparece texto, es poco y blanco con sombra [el-mary24-DTPH5qrked4 0,0 s; edgarblessyou-DdHgeueyOug 0,0 s].
- Cuando el video tiene antes y después, lo que se ve es el cambio: cliente centrado, cabeza en el tercio superior [maccim-pr-DW0Ik7LCYxa 4,0 s].

## 2. Ritmo
- Un cambio de imagen cada 0,74–4,89 s (mediana 2,48 s; 6–77 por minuto, mediana 19,3) (`ritmo.s_por_cambio`, `ritmo.cambios_por_min`).
- Cuando se muestra el proceso del corte, los cortes se aceleran al pulso de la música: uno cada ~0,5–1,4 s [moohammad-hamze-DYEKcGnI57l 3,1–12,3 s].
- Cuando se muestra el resultado, planos de ~1,5–2 s desde ángulos distintos [edgarblessyou-DdHgeueyOug 16,7–21,8 s].
- Tramos quietos: 0 % en todas (`ritmo.quieto_pct`): nunca un plano sin movimiento ni cambio más de ~5 s [maccim-pr-DW0Ik7LCYxa 0–4,0 s es el más largo].

## 3. Tratamiento por función narrativa
- HOOK (el antes o la premisa): cuando el video abre con el antes, plano fijo del cliente sin cortar hasta la revelación o con 1–3 cortes; si hay pedido o premisa, va escrito en pantalla desde el primer cuadro [edgarblessyou-DdHgeueyOug 0–8,3 s; el-mary24-DTPH5qrked4 0 s].
- DEMOSTRACION (proceso): jump cuts del mismo encuadre que hacen avanzar el corte, al pulso [moohammad-hamze-DYEKcGnI57l 5,64 s]; un plano detalle del oficio (herramienta, cepillo) sirve de respiro entre dos planos del cliente [gsharp-DSl1BsRERyu 1,73 s].
- PAYOFF (revelación y resultado): el corte al después cae en el golpe/drop de la música [maccim-pr-DW0Ik7LCYxa 4,0 s; crescendo-men-C6UENhIo9vi 2,67 s] y sigue con 2–5 ángulos del resultado [edgarblessyou-DdHgeueyOug 16,7 s].
- CONTRASTE / CTA (cuando hay voz a cámara): una escena por oración, cambio en el inicio de la oración nueva [jjota-nickziur-DUiX5QGCSmp 3,79 s, 7,71 s, 11,21 s].

## 4. Reglas de edición
- Cuando hay un antes y un después del mismo encuadre, se unen con jump cut seco (sin transición) [maccim-pr-DW0Ik7LCYxa 4,0 s].
- Cuando no hay voz, los cortes caen en el pulso de la música (tempo 107–128 bpm, mediana 122) y no en palabras.
- Cuando hay voz, el cambio cae en el inicio de la oración nueva [jjota-nickziur-DUiX5QGCSmp].

## 5. Frases clave y subtítulos
- Subtítulos continuos: solo en 1 de 7 (jjota, con voz). Regla condicional: cuando el video tiene voz a cámara, subtítulos de 1–3 palabras, minúsculas como se dice, blancos con sombra, centrados a la altura del pecho (~55 % del alto), cambian de golpe, sin palabra activa de otro color [jjota-nickziur-DUiX5QGCSmp 4,0 s]. Alto de letra (ajustar en el primer render).
- Cuando el video va sin voz (narración en texto, A-052): el texto es la narración, en bloques cortos (una idea por golpe), blanco con sombra, centrado; la frase del gancho fija arriba durante el HOOK [el-mary24-DTPH5qrked4 0–13 s; edgarblessyou-DdHgeueyOug 0–8,6 s].

## 6. Texto en pantalla
- Gancho escrito: 1–2 líneas, blanco con sombra, arriba (~15 % del alto) o centro (~55 %) [el-mary24-DTPH5qrked4 0 s; edgarblessyou-DdHgeueyOug 0 s]. Entra de golpe, sin animación, y se va con el corte o el fundido del capítulo.

## 7. Motion graphics y animación
- Casi no hay: cuando una idea es una lista de condiciones, casillas a la izquierda con ✓ verde / ✗ roja que entran de golpe en la palabra que las nombra [jjota-nickziur-DUiX5QGCSmp 3,4 s]. El look lo da el estilo de gráficos.

## 8. Transiciones
- Corte seco casi siempre: `CORTE_SECO` 6–38 por minuto (mediana 15,9).
- Condicional (1 de 7 cada una, responde a algo claro): `fundido_negro` de ~0,25 s para cerrar el capítulo del gancho y pasar al antes [edgarblessyou-DdHgeueyOug 8,63 s]; `desenfoque` (desenfoque + destello de color, ~0,2 s) para la revelación al después cuando no hay jump cut del mismo encuadre [edgarblessyou-DdHgeueyOug 14,7 s]. Máximo una de cada por video.

## 9. Diseño sonoro
- Las referencias no usan efectos diseñados (`efectos.por_min` 0 en las 7): el acento es la música.
- Regla: efectos mínimos, solo para la revelación: `magia` en el corte al después (−14 dB respecto de la música, ajustar al oír) y `whoosh` cuando hay `desenfoque` (de la PAUTA). Nada más.

## 10. Música
- Lleva música (declarada en las 7; medida en 5 con cobertura 0,89 de mediana; tempo 107–128 bpm, mediana 122,4).
- Sin voz: la música es la base, entera, de principio a fin; el drop o el cambio fuerte del tema se alinea con la revelación [maccim-pr-DW0Ik7LCYxa 4,0 s].
- Con voz: 12,5 dB bajo la voz [jjota-nickziur-DUiX5QGCSmp], sin ducking medible (solo una referencia lo da: −14,1, no se toma).
- Carácter: urbano, beat marcado, energético (hip-hop/trap ~120 bpm). La pista sale del material o de `sonidos/musica/`.

## 11. Voz
- Con voz: −19,3 LUFS de mediana (−56,7 a −13,3: varía mucho por la fuga de las letras), LRA 3,8. Mezcla final −14,2 LUFS de mediana (`final.lufs`). Sin voz, el video sale a −14,2 LUFS (ajuste de Pablo, 2026-10-31).

## 12. Paneles y pantalla dividida
- No se usan en ninguna referencia. Cuando el video lo necesitaría, no se hace.

## 13. Quitar el fondo
- No se usa.

## 14. B-roll
- Solo b-roll propio del local (detalles: herramientas, cepillo, sillón) como respiro [gsharp-DSl1BsRERyu 1,73 s]. Nada de b-roll ajeno.

## 15. Color
- Imagen natural de teléfono o cámara; objetivo de `medidas.json`: luma 0,457, contraste 0,729, saturación 0,191, temperatura +0,059 (cálido), tinte −0,01, viñeta 0,99.

## 16. Composición
- Vertical a pantalla completa; cabeza del cliente en el tercio superior, el corte siempre dentro de la zona segura del perfil reel.

## 17. Zoom y punch-in
- `golpe` (punch-in ~2x de ~0,5 s y vuelta) cuando hay una reacción o un detalle que remarcar [el-mary24-DTPH5qrked4 6,77 s, 11,03 s]. Sin zooms suaves.
- Jump cuts (`JUMP_CUT` en 1 de 7, 34 por minuto ahí): cuando se comprime el proceso [moohammad-hamze-DYEKcGnI57l].
- Cámara: fija o en mano natural (`SIN_EDICION` en 3 de 7); no se agregan movimientos.

## 18. Qué NO hacer
- Transiciones decorativas en cada corte; efectos en cada corte; gráficos que tapen el corte de pelo; texto largo; zooms suaves lentos; plano quieto de más de ~5 s.

## 19. Excepciones
- Si el material es muy corto, el reel puede durar 6–23 s (rango de las referencias); si hay mucho proceso, se comprime con jump cuts.

## 20. Traducción a cada formato
| Formato | Qué cambia |
|---|---|
| reel | todo lo de arriba tal cual (las referencias ya son 9:16) |
| largo | sin perfil todavía: no se usa |

## 21. Referencias y diferencias
Referencias (Instagram, búsqueda "barber", 2026-10-31): maccim-pr-DW0Ik7LCYxa, gsharp-DSl1BsRERyu, moohammad-hamze-DYEKcGnI57l, el-mary24-DTPH5qrked4, crescendo-men-C6UENhIo9vi, jjota-nickziur-DUiX5QGCSmp, edgarblessyou-DdHgeueyOug. La 8.ª (C5HCcktKMNw) no se pudo bajar.
Contradicciones (`medidas.json`) y lo decidido:
- `habla.palabras_por_s`, `habla.pausa_p90_s`, `voz.lra` varían mucho: solo 2 tienen voz real; se usa la mediana y la regla de voz es condicional.
- `color.luma_media`, `color.vineta` varían mucho: se toma la mediana.
- `visual JUMP_CUT` solo en 1 de 7: regla condicional (proceso comprimido, §17).
- `transicion TRANS_DESENFOQUE` y `TRANS_NEGRO` solo en 1 de 7: condicionales (§8), una vez por video como máximo.
- `sonido MUSICA` y `DESCARTE_VOZ`: no son del estilo.
- `visual SIN_EDICION`: no es del estilo.
- el-mary24 declarada con música y medida sin ella: manda lo declarado (A-030); no cambia la regla (la mayoría lleva música).
