# EDITING_STYLE — Podología (reels de tratamiento de pies)

Gramática sacada de 1 reel de Instagram de un spa de pies (A-040). Con una sola referencia, cada valor con número es el de `medidas.json` (mín = máx = mediana). Las referencias se citan como `[id s]`. La estructura narrativa del referente no pasa al estilo (A-015).

## 1. Identidad visual
- El material manda: primeros planos reales de la planta del pie y la herramienta, estética oscura (fondo casi negro, guantes negros, un tubo de luz blanca), sin gráficos ni texto [green-eye-nails-DYX1hWsSyS4 0–13,96 s].
- Cuando se muestra un paso, la planta llena el cuadro en vertical y la herramienta entra desde abajo [green-eye-nails-DYX1hWsSyS4 0,87 s; 9,4 s].

## 2. Ritmo
- Un cambio de imagen cada 1,16 s (47,3 por minuto; mediana entre cambios 1,22 s) (`ritmo.s_por_cambio`, `ritmo.cambios_por_min`), en golpes del bombo de la música [green-eye-nails-DYX1hWsSyS4 0,87–5,43 s].
- Tramos quietos: 0 % (`ritmo.quieto_pct`): cuando un plano pasa de ~2,5 s sin cambio, se corta [el más largo: green-eye-nails-DYX1hWsSyS4 11,27–13,83 s, el remate].

## 3. Tratamiento por función narrativa
- HOOK: cuando el video arranca, entra directo en el proceso (la herramienta trabajando sobre el talón) desde el primer cuadro, sin texto [green-eye-nails-DYX1hWsSyS4 0,0 s].
- DEMOSTRACION: cuando se muestra el proceso, cada plano es un paso (fresa, aceite, masaje) o un ángulo nuevo del mismo paso, al bombo [green-eye-nails-DYX1hWsSyS4 2,63–8,43 s].
- Cuando la música tiene un quiebre (sin bombo), el plano se oscurece (la mano tapa la luz) y la imagen vuelve con la música [green-eye-nails-DYX1hWsSyS4 5,43–7,3 s].
- PAYOFF: cuando llega el resultado, la planta lisa y brillante de frente, bien iluminada, y el remate con aceite cayendo, sostenido ~2,5 s [green-eye-nails-DYX1hWsSyS4 9,4–13,96 s].

## 4. Reglas de edición
- Cuando se cambia de plano, corte seco en un golpe del bombo, cada 1–2 golpes [green-eye-nails-DYX1hWsSyS4 2,63 s; 4,0 s].
- Cuando la música entra después de un quiebre, el corte cae con su vuelta [green-eye-nails-DYX1hWsSyS4 7,3 s].
- Sin voz: los cortes siguen la música, nunca palabras.

## 5. Frases clave y subtítulos
- Subtítulos continuos: no hay en la referencia (A-041). Cuando el video va sin voz con narración en texto (A-052), el texto lo decide el plan del video con el estilo de gráficos; este estilo no le pone forma.

## 6. Texto en pantalla
- No hay texto en la referencia. Cuando un video lo necesita, va poco y sin tapar la planta (ajustar en el primer render).

## 7. Motion graphics y animación
- No hay en la referencia. Cuando una idea pide apoyo visual, lo decide el plan con el estilo de gráficos; el proceso real tiene prioridad.

## 8. Transiciones
- Corte seco siempre: `CORTE_SECO` 43,1 por minuto [green-eye-nails-DYX1hWsSyS4 0,87 s]. El oscurecimiento del quiebre es del plano (luz), no una transición: no se agrega `fundido_negro` [green-eye-nails-DYX1hWsSyS4 6,23 s].

## 9. Diseño sonoro
- La referencia no tiene efectos (`efectos.por_min` 0; `efectos.detectados_por_min` 0): el acento es el bombo de la música.
- Regla: sin efectos del kit.

## 10. Música
- Lleva música (declarada; `musica.py` sin tramos porque no hay voz con que compararla; manda lo declarado, A-030): la música es la base, entera, de principio a fin [green-eye-nails-DYX1hWsSyS4 0–13,96 s].
- Nivel bajo la voz: sin dato (no hay voz en la referencia). Ducking: no medido. Tempo: no medido.
- Entra en el cuadro 1; el quiebre de la música (sin bombo ~1,2 s) se alinea con un plano oscuro o de pausa [green-eye-nails-DYX1hWsSyS4 5,6–6,8 s].
- Carácter: beat marcado, oscuro, con quiebre y vuelta (bombo cada ~0,6 s en el espectrograma). La pista sale del material o de `sonidos/musica/`.

## 11. Voz
- No hay voz. Mezcla final −14,2 LUFS (`final.lufs`); es la sonoridad del video sin voz.

## 12. Paneles y pantalla dividida
- No se usan.

## 13. Quitar el fondo
- No se usa.

## 14. B-roll
- Solo planos propios del tratamiento. Nada de b-roll ajeno.

## 15. Color
- Imagen clara y viva (ajuste de Pablo, 2026-11-05): los clips se ven iluminados y con color, nunca apagados: objetivo luma 0,45, contraste 0,55, saturación 0,38, temperatura +0,020, tinte −0,016, con fuerza 0,9. El objetivo de color de `medidas.json` (luma 0,125) no manda: manda este. Se conserva la luz del material (el de esta referencia es una clínica con luz blanca) y se levanta el color de la piel; la viñeta no se busca.

## 16. Composición
- Vertical a pantalla completa; planta del pie llenando el cuadro, dedos arriba; la herramienta entra desde abajo, dentro de la zona segura del perfil reel [green-eye-nails-DYX1hWsSyS4 9,4 s].

## 17. Zoom y punch-in
- No hay zooms animados (`ZOOM_ANIMADO` 0). Cámara en mano casi fija (`SIN_EDICION` 8,6 por minuto); no se agregan movimientos.

## 18. Qué NO hacer
- Transiciones decorativas; efectos del kit; texto o gráficos sobre la planta; zooms; cortar fuera del bombo; apagar la escena ni desaturar el color (ajuste de Pablo, 2026-11-05: la imagen va clara y viva).

## 19. Excepciones
- Cuando la pista no tiene quiebre, no se fuerza el plano oscuro; el resultado igual va al final.

## 20. Traducción a cada formato
| Formato | Qué cambia |
|---|---|
| reel | todo lo de arriba tal cual (la referencia ya es 9:16) |
| largo | sin perfil todavía: no se usa |

## 21. Referencias y diferencias
Referencia: green-eye-nails-DYX1hWsSyS4 (Instagram, https://www.instagram.com/reel/DYX1hWsSyS4/, green_eye_nails_, 2026-05-15).
Contradicciones (`medidas.json`): ninguna (una sola referencia).
Decidido: `musica.py` no dio tramos y Pablo la declaró con música: manda lo declarado. El objetivo de color sale de un solo cuadro medido: ajustar al ver el primer render. `SIN_EDICION` no es del estilo.
