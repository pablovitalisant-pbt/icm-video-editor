# EDITING_STYLE — Limpieza Facial (reels de tratamiento facial)

Gramática sacada de 1 reel de Instagram de una esteticista (A-040). Con una sola referencia, cada valor con número es el de `medidas.json` (mín = máx = mediana). Las referencias se citan como `[id s]`. La estructura narrativa del referente no pasa al estilo (A-015).

## 1. Identidad visual
- El material manda: primeros planos reales del tratamiento sobre la cara, sin gráficos ni texto [tayloredbeauty-il-C_jOqyIyEvs 0–22,9 s].
- Cuando se muestra un paso del tratamiento, el aparato o las manos y la piel llenan el cuadro; un paso distinto por plano [tayloredbeauty-il-C_jOqyIyEvs 2,0 s; 14,9 s].

## 2. Ritmo
- Un cambio de imagen cada 1,09 s (52,4 por minuto; mediana entre cambios 1,0 s) (`ritmo.s_por_cambio`, `ritmo.cambios_por_min`): cadencia pareja y regular, sin acelerar ni frenar de principio a fin [tayloredbeauty-il-C_jOqyIyEvs 1,0–12,77 s: un corte cada 1,0 s exacto].
- Tramos quietos: 0 % (`ritmo.quieto_pct`): cuando un plano pasa de ~2 s sin un paso nuevo, se corta [el más largo: tayloredbeauty-il-C_jOqyIyEvs 12,77–14,9 s].

## 3. Tratamiento por función narrativa
- HOOK: cuando el video arranca, entra directo en el proceso desde el primer cuadro (el aparato trabajando sobre la piel), sin premisa ni texto [tayloredbeauty-il-C_jOqyIyEvs 0,0 s].
- DEMOSTRACION: cuando se muestra el proceso, cada plano es un paso distinto del tratamiento (limpieza, toalla, mascarilla, extracción, alta frecuencia, masaje, producto), al mismo pulso [tayloredbeauty-il-C_jOqyIyEvs 2,0–19,87 s]; cuando un paso se repite, jump cut del mismo encuadre [18,9 s].
- PAYOFF: cuando llega el resultado, plano de la clienta con la piel limpia que abre los ojos o sonríe, sostenido hasta el final (~2 s) [tayloredbeauty-il-C_jOqyIyEvs 20,87–22,9 s].

## 4. Reglas de edición
- Cuando se cambia de paso, corte seco al pulso de la música, no a la palabra (cambios dentro de una oración 0 % en énfasis, 20 % entre oraciones: `ritmo.cambios_en_enfasis_pct`, `ritmo.cambios_entre_oraciones_pct`) [tayloredbeauty-il-C_jOqyIyEvs 9,77 s].
- Cuando el material trae un audio o diálogo encima, los cortes siguen igual el pulso; el diálogo no manda el corte [tayloredbeauty-il-C_jOqyIyEvs 8,9–22,9 s].
- Cuando hay muchos pasos, se elige un plano de ~1 s por paso y se descarta el resto.

## 5. Frases clave y subtítulos
- Subtítulos continuos: no hay en la referencia (A-041) [tayloredbeauty-il-C_jOqyIyEvs: sin texto en todo el video]. Cuando el video va sin voz con narración en texto (A-052), el texto lo decide el plan del video con el estilo de gráficos; este estilo no le pone forma.

## 6. Texto en pantalla
- No hay texto en la referencia. Cuando un video lo necesita, va poco y sin tapar la cara (ajustar en el primer render).

## 7. Motion graphics y animación
- No hay en la referencia. Cuando una idea pide apoyo visual, lo decide el plan con el estilo de gráficos; el proceso real tiene prioridad sobre cualquier gráfico.

## 8. Transiciones
- Corte seco siempre: `CORTE_SECO` 49,8 por minuto [tayloredbeauty-il-C_jOqyIyEvs 1,0 s]. Ninguna otra transición (no hay `TRANS_*` en la referencia).

## 9. Diseño sonoro
- La referencia no usa efectos diseñados (`efectos.por_min` 0): los 4 sonidos detectados son el ruido real de los aparatos (`FOLEY`, 10,5 por minuto) [tayloredbeauty-il-C_jOqyIyEvs 1,2 s espátula ultrasónica; 13,8 s alta frecuencia].
- Regla: sin efectos del kit. Cuando el material trae el sonido real de un aparato, se deja bajo la música.

## 10. Música
- Lleva música (declarada; `musica.py` sin tramos, manda lo declarado, A-030): pista sostenida de principio a fin, sin cortes [tayloredbeauty-il-C_jOqyIyEvs 0–22,9 s].
- Nivel: ~1,8 dB bajo el diálogo (estimado con `voz.json`: resto −22,1 LUFS contra voz −20,3 LUFS; ajustar al oír el primer render). Ducking: no medido. Tempo: no medido.
- Entra en el cuadro 1 y sale con el video.
- Carácter: suave, constante, sin golpes marcados (en el espectrograma no hay pulsos de bombo). La pista sale del material o de `sonidos/musica/`.

## 11. Voz
- La referencia no tiene narración propia: el diálogo es un audio en tendencia (1,05 palabras por segundo, 77,5 % del tiempo desde 8,9 s). Voz −20,3 LUFS, LRA 19,6 (`voz.lufs`, `voz.lra`); mezcla final −19,2 LUFS (`final.lufs`).

## 12. Paneles y pantalla dividida
- No se usan.

## 13. Quitar el fondo
- No se usa.

## 14. B-roll
- Solo planos propios del tratamiento. Nada de b-roll ajeno.

## 15. Color
- Imagen clara de cabina, piel cálida: objetivo de `medidas.json`: luma 0,483, contraste 0,837, saturación 0,329, temperatura +0,159 (cálido), tinte −0,051, viñeta 0,70.

## 16. Composición
- Vertical a pantalla completa; la cara de la clienta llena el cuadro, ojos en el tercio medio; manos y herramienta siempre dentro de la zona segura del perfil reel [tayloredbeauty-il-C_jOqyIyEvs 15,9 s].

## 17. Zoom y punch-in
- No hay zooms animados (`ZOOM_ANIMADO` 0). Jump cut solo cuando un mismo paso se repite [tayloredbeauty-il-C_jOqyIyEvs 18,9 s].
- Cámara: en mano casi fija (`SIN_EDICION` 5,2 por minuto); no se agregan movimientos.

## 18. Qué NO hacer
- Transiciones decorativas; efectos del kit; texto o gráficos sobre la cara; zooms; planos de más de ~2 s en el proceso; cortar en la palabra en vez del pulso.

## 19. Excepciones
- Cuando el material es muy corto, menos pasos pero el mismo pulso de ~1 s; el resultado siempre al final.

## 20. Traducción a cada formato
| Formato | Qué cambia |
|---|---|
| reel | todo lo de arriba tal cual (la referencia ya es 9:16) |
| largo | sin perfil todavía: no se usa |

## 21. Referencias y diferencias
Referencia: tayloredbeauty-il-C_jOqyIyEvs (Instagram, https://www.instagram.com/reel/C_jOqyIyEvs/, tayloredbeauty.il, 2024-09-05).
Contradicciones (`medidas.json`): ninguna (una sola referencia).
Decidido: `musica.py` no dio tramos y Pablo la declaró con música: manda lo declarado; el nivel se estimó con `voz.json`. `FOLEY` y `SIN_EDICION` no son del estilo.
