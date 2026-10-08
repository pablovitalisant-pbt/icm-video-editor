# pbravo-ortodoncia-reel

- Creado: 2026-10-05 (B01).
- estilo_edicion: `servicios-digitales-pbt-jack-roberts` (ya existía, aprobado por Pablo el 2026-10-03; Pablo lo nombró: "Servicios Digitales PBT Jack Roberts").
- estilo_graficos: `glass-morphism` (creado en este pedido, aprobado por el chequeo de G02 el 2026-10-05, sin parada: A-027).
- marca: `marcas/servicios-digitales-pbt`.
- Formato: `reel` (`_sistema/formatos/reel.md`). Pablo no dijo otro.
- Idioma del raw: español (`es`).
- Carpeta del material: `C:\Users\pablo\Downloads` (un solo archivo, no se modifica). Copia de trabajo: `material\raw.mp4` (45.917.639 B) — la ruta original tiene paréntesis, tildes y 155 caracteres, y varias etapas la citan.
- Video principal: `raw.mp4` (lo nombró Pablo; es el único archivo del material). 163,6 s, 1920 × 1080 (16:9, sin rotación), 29,97 fps CFR, H.264 + AAC 44,1 kHz estéreo, −14,9 LUFS / +0,1 dBTP.
- Qué se edita: Pablo no lo dijo y no hay guion ("No hay guión, por lo que necesito que tú le des una estructura persuasiva utilizando el material que hay en la grabación raw"). Se edita el raw completo como fuente: B02-B05 eligen el tramo y el orden.

## Material de apoyo

| Archivo | Qué es | Uso posible |
|---|---|---|
| — | no hay | Pablo entregó un solo archivo |

## Avisos del inventario

- Ninguno: 1 video, CFR, sin rotación, con audio. La sonoridad ya está en −14,9 LUFS (el estilo pide −13,5: B09 la sube).

## Notas para las etapas siguientes

- El raw es **horizontal 16:9** y el formato es vertical 9:16: B08 corta y después lo pasa a vertical toma por toma con `analisis\encuadres.json` (A-037); el diseño es "Persona + panel" (`reel.md`, "Composición").
- Música: el material no trae ninguna pista (`musica: ninguna`). El estilo la lleva (13 dB bajo la voz, sin ducking): B09 toma una de `sonidos/musica/`; si no hay, el video sale sin música y se avisa (`estilo.md` del estilo de edición, "Sonidos").

## Tramo (B02)

- Transcripción: WhisperX `small`, `es`, 33 segmentos, 370 palabras, duración hablada 97,4 s de los 163,6 s (50 pausas, 42,6 s en pausas). Corrección a mano: 67 palabras dudosas; ninguna pausa > 0,3 s se deja dentro de una oración.
- Tramo elegido: **0,0 – 152,7 s** (todo el testimonio). Lo eligió el agente (Pablo no dijo qué parte y no hay guion): B02 paso 4 pide, sin guion, "el tramo seguido que mejor funciona solo en el formato (en reel, la idea más fuerte y completa que se entiende sin contexto, de 1-3 min de habla)". El testimonio entero tiene 126,2 s de habla y se entiende solo: arranca con la promesa ("no tiró un solo bracket"), pasa por la experiencia, el retiro, el resultado, la madre y el servicio, y termina con la invitación de la clínica.
- Qué queda fuera: 152,75–155,5 s (tarjeta blanca con el logo y el sitio: el logo lo pone el gráfico del estilo) y 155,5–160,7 s (toma falsa final: "¿Qué vas a comer? Comer una manzana y tostadas"). No se usa.
- Unidades: 38 (`transcripcion/unidades-tramo.json`), agrupadas en 8 ideas (`content-map.json`).
- Repeticiones: 3, todas falsas ("durante todo el tratamiento", "el tratamiento de", "la verdad fue"): son frases comunes repetidas, no tomas repetidas. Ninguna se elige por toma buena/mala.
- Falsos arranques: 0.

## Visual (B03)

- El material **no es una grabación de cámara**: es una pieza horizontal 1920 × 1080 ya montada. Trae, quemados en la imagen: la marca de agua "New Look Dental" arriba a la izquierda, los rótulos con los nombres (Dr. Jesús Montañez / Paola R.), una **lámina dibujada del cepillado de brackets** (≈ 41,5–47 s), dos planos del procedimiento (≈ 67,4–72 s), un rótulo con el contacto de la clínica y una **tarjeta de cierre con el logo** (153,5–155,5 s, fuera del tramo).
- Es un plano de dos: **doctor a la izquierda** (cara centrada en x ≈ 450, ojos y ≈ 170) y **Paola a la derecha** (x ≈ 1280, ojos y ≈ 250). La **mamá** aparece sola, de pie, entre 103,4 y 141 s (x ≈ 900, y ≈ 120).
- `rostro.json`: 328 muestras, 286 con cara; ojos y mediana 324,0 px (p10–p90 238,9–368,1); alto de cara mediano 311 px; movimiento de la cara 271,5 px en x y 56,6 px en y (lo mueve el cambio de persona y de plano, no la cámara).
- `eventos.json`: 38 eventos, 26 cortes, 12 animaciones, 5,2 s quieto; mediana entre eventos 3,04 s. Cortes principales: 8,31 · 12,31 · 23,2 · 34,5 · 38,5 · 41,5 · 44,9 · 47,9 · 67,4 · 69,5 · 71,9 · 77,4 · 78,7 · 85,5 · 89,8 · 100,0 · 103,4 · 112,4 · 114,7 · 122,3 · 127,5 · 134,7 · 143,6 · 147,0 · 152,75 · 155,5 · 161,6.
- Luz y fondo: interior de clínica, luz pareja, fondo claro con la mampara; el doctor viste uniforme blanco con tirantes rojos y Paola de rojo. Sin contraluz ni caras oscuras.
- `encuadres.json` (A-037): **42 tomas** en 27 planos. 28 `habla` (se encuadra a quien mueve la boca), 5 `una` (una sola persona), 4 `apilado` (dos personas, sin ganador claro) y 5 `completo` (nadie en cuadro: la tarjeta del logo y la lámina dibujada del cepillado). **Ojos en el lienzo vertical** (`ojos_lienzo`, 1080 × 1920): mediana 503,1 px, mínimo 424,9, máximo 771,6 — o sea por encima de los y 560–760 que el perfil pide para "Persona", y por eso el diseño que entra es **"Persona + panel"**, que los baja a y 1050–1200 con el panel de los gráficos arriba (y 0–960), el **estado base** del estilo (§12).
- Dos tomas dejan a la persona fuera de una ventana quieta (`se_sale`): la 19 (74,3–77,7 s, no usada) y la **20 (77,7–78,7 s, sí usada: arranque del tramo del retiro)**. En la 20 la ventana sigue a la persona y el reencuadre no avisa por ella; se mira en la parada de B11.
- Consecuencia para el reel (9:16): el material es apaisado y con dos personas; un recorte vertical apretado dejaría a alguien afuera. Con A-037 el corte se pasa a vertical **toma por toma** (B08, `reencuadre.py`), siguiendo a quien habla, en vez de meter una banda fija en el lienzo. El estilo prohíbe el zoom y el jump cut de encuadre sobre la persona (§16–17): los cortes del material se usan como los cambios de plano del estado partida.
