# pbravo-medicina-reel

- Creado: 2026-10-08. Pedido de Pablo: "un reel de 60 segundos" con este material.
- estilo_edicion: `reels-modernos-2026` (`estilos/edicion/reels-modernos-2026/`). Lo nombró Pablo.
- estilo_graficos: `collage-mixto` (`estilos/graficos/collage-mixto/`). Lo nombró Pablo.
- marca: `marcas/servicios-digitales-pbt` (por defecto).
- Formato: `reel` (`_sistema/formatos/reel.md`), ~60 s.
- Carpeta del material: `C:\Users\pablo\Documents\icm-video-editor\videos\pbravo-medicina-reel\material` (no se modifica; trae solo `raw.mp4`).
- Video principal: `raw.mp4` (lo nombró Pablo, con su ruta de origen). 574 s, 1920 × 1080 horizontal, CFR 29,97 fps, audio AAC estéreo 44,1 kHz a −11,7 LUFS con pico +0,4 dBTP. Es apaisado: hay que reencuadrarlo a vertical antes de montar (B03, `encuadres.py`).
- Idioma: español (`es`).
- Música: `ninguna` (el material no trae audio aparte).
- Qué parte se edita: se elige en B02 (el reel de ~60 s sale de ahí).

## Material de apoyo

| Archivo | Qué es | Uso posible |
|---|---|---|
| (ninguno) | el pedido trae un solo archivo, sin guion ni material de apoyo | el tramo se elige por lo que se ve y se dice en el raw |

## Avisos del inventario

- Ninguno de los que da `inventario.py` (un solo video, CFR, sin rotación en metadata, con audio).
- A mano: el material es apaisado 1920 × 1080 y el formato reel es vertical 1080 × 1920: hay que reencuadrar (B03).
- A mano: el audio viene muy fuerte (integrado −11,7 LUFS, pico verdadero +0,4 dBTP, por encima de 0): hay que bajarlo, no subirlo (B09).

## Tramo (B02)

- Tramo elegido: **292,4 s → 544,7 s** del `raw.mp4` (252,3 s de tramo; 199,9 s de habla en 47 oraciones, 565 palabras). Lo eligió el agente (el pedido no dice qué parte; B02 paso 4).
- Por qué: es la idea que se entiende sola y más rinde en un reel. Se puede elegir el hospital de cada ciclo clínico, en los de primer nivel te dejan hacer más procedimientos, eso da confianza al llegar al internado, sigue la anécdota de urgencias pediatría (le dejan hacer las notas de evolución y atender pacientes) y cierra con "en general la vida de un estudiante de medicina se basa en llegar a la facultad, recibir sus clases, regresas, estudias… salir con los amigos". Empieza y termina en oración completa y no depende del resto del video (los dos primeros años y el ingreso quedan fuera; el quinto año y el internado, justo después, también).
- Justo antes (232,4-292,4 s): ciclos clínicos, "vas a los hospitales… te enseñan los médicos adscritos", "estudias mucho… llegas a tu casa y te das cuenta que aún tienes mucho que aprender". Sirve de contexto si el reel necesita una entrada más amplia.
- Justo después (544,7-554,7 s): quinto año e internado médico de pregrado (lo anuncia para el video siguiente) y el cierre del canal (suscripción, like, comentarios). No entra en el reel.
- Pausas y repeticiones del tramo (de `transcripcion/raw-segmentos-tramo.json`): 102 pausas (80,1 s), 11 repeticiones, 3 falsos arranques. Los útiles para B05: "en este en este ciclo" (441,9 s), "realizáramos las / las notas de evolución" (471,0-472,4 s), "en los de primer nivel o segundo nivel" (346,2 s).

## Visual (B03)

- Un solo plano de cámara fija en los 252 s del tramo: `eventos.py` encontró 1 solo evento (un corte en 422,6 s) y 0 tramos quietos. Una sola persona en cuadro en las 48 tomas (`encuadres.json`): `modo: una`, `persona: p1` en todas. Nada que corregir en el encuadre.
- Es un plano de **croma verde**: fondo verde plano y uniforme, sin sombras duras ni objetos. La persona va de pecho a cabeza, con bata blanca, estetoscopio al cuello y camisa azul oscuro. El fondo verde es la superficie libre para los gráficos (estilo `collage-mixto`).
- Cara y movimiento: cara en las 505 muestras cada 0,5 s (`rostro.json`), ojos en y 315,9 px (x 866,2) del cuadro 1920 × 1080, cara 403,8 px de alto, movimiento bajo (37,5 px en x, 16,2 px en y). Alcanza para que el jump cut sea fijo o con zoom sin que la cara se salga.
- Ojos en el lienzo vertical (`encuadres.json`): entre 542,2 y 613,3 px. El perfil del reel pide 560-760: quedan un poco altos (hasta 18 px por encima del borde), pero dentro de la cara; no hace falta mover el encuadre, sí mirarlo en B08.
- La toma 24 (413,4-422,6 s) queda fuera de la ventana quieta: la persona se mueve antes del corte de 422,6 s. Un solo caso en 48 y con una sola persona en cuadro; se anota y se mira en B08 al reencuadrar.
- Gestos útiles: levanta la mano derecha al hablar (tomas 5, 12, 17, 26, 37, 42 y 48 de la hoja), señala y cuenta con los dedos. Sirven para cortar ahí.
- Material de apoyo: ninguno. No hay láminas, capturas ni b-roll; todo el visual sale del plano de croma más los gráficos.
