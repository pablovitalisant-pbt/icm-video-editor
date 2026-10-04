# ejecucion.md — estilo "Servicios Digitales PBT Ali Abdaal"

Registro de lo que el agente decidió por defecto y de los problemas que resolvió solo (modo de ejecución de CLAUDE.md, A-020). Bloque A.

## Pedido

- Referencia: https://www.youtube.com/watch?v=gtRqbbiWU30 (Ali Abdaal, "The 5 Key Principles of Productivity", 636 s).
- Material: `C:\Users\pablo\Videos\Servicios Digitales PBT\Cómo construir\Método pBRAVO`.
- El pedido no decía estilo ni nombre. Como la referencia no tenía estilo hecho (los `estilos/*/estilo.md` que había apuntaban a `referencias/alex-hormozi-21flGkcZO3A`), se corrió el bloque A completo y después el bloque B.

## Decidí yo (valores por defecto de CLAUDE.md)

- **Nombre del estilo:** "Servicios Digitales PBT Ali Abdaal" (regla: `<marca> <canal de la referencia>`); slug `servicios-digitales-pbt-ali-abdaal`.
- **Dueño y marca:** Pablo, Servicios Digitales PBT. La carpeta `marca/` se copió de `estilos/servicios-digitales-pbt/marca/` en vez de sacarla de la web (regla de A-020). Lo único que se cambió fue `marca.json`: los campos `reemplaza_en_referencia` ahora describen los roles de la referencia nueva (un color por paso del acrónimo, tarjeta azul marino).
- **Formato:** `reel`.
- **Idioma del raw:** no se decidió acá; el de la referencia es inglés (se transcribió como `en`).

## Problemas y cómo se resolvieron

- La descarga con `yt-dlp` funcionó al primer intento (31 s) con el filtro de códec ya documentado en A01 (H.264 + AAC); formato 137+140, 1920×1080 a 25 fps constantes. Sin incidentes.
- La referencia tiene 15.893 cuadros a 25 fps constantes, no VFR: no hizo falta tabla de cuadros.
- El "resto" que deja Demucs está 24 dB bajo la voz y no tiene notas sostenidas, pero el mix en las pausas largas no queda en silencio (−17 a −33 dBFS). No se pudo confirmar una cama musical continua; se anotó así, sin afirmarla.

## Medido (bloque A)

- A01: 136.368.307 bytes, sha256 `4686FF73BE35F9EEE8EAC3E1C6B11683A372048314FB2B97498DBAA36099571F`, 635,79 s.
- A02: H.264 1920×1080 16:9, 25 fps CFR, AAC 44,1 kHz estéreo; sonoridad −18,1 LUFS, LRA 3,7, pico verdadero −4,1 dBTP.
- A03: 154 segmentos, 2.615 palabras, 0 sin tiempo, 4,13 palabras/s; WhisperX 303 s.
- A04: 38 eventos (28 cortes, 10 animaciones), 3,59/min, mediana entre eventos 3,32 s; 2 tramos quietos (3,32 s). 30 candidatos bajo el umbral, todos clasificados. Sincronía: mediana +63 ms, 31/38 dentro de ±200 ms. Paleta medida con Pillow: tarjeta #303453, píldoras #00314C / #017EDA / #0F842F / #BEC901 / #83898B, texto blanco.
- A05: voz −18,2 LUFS, LRA 3,7, TP −4,0 dBTP, 68,2 % del tiempo hablando, 20 pausas de más de 0,6 s (máx. 1,8 s); resto −42,6 LUFS (26 dB bajo la voz). 8 candidatos de efectos, todos entre 0,35 y 5,45 s: son la música del gancho, no efectos diseñados. **El referente no diseña sonido.**
- A06: 15 secciones; global 57 cambios, 5,38/min, 10,96 s por cambio, 45,09 palabras por plano, 0 efectos; 24,6 % de los cambios entre oraciones; 35,1 % en palabra enfatizada.

## Lo que este estilo NO tiene (y por qué)

Sale de la gramática de la referencia, no de una decisión de diseño:

- Sin frases clave ni subtítulos (el referente no los usa).
- Sin música sostenida, sin efectos de sonido (0 candidatos en 630 s).
- Sin zoom, sin reencuadre, sin cámara B, sin paneles, sin recorte de fondo.
- El texto va suelto en blanco sobre el video, no en tarjetas (salvo la tarjeta a pantalla completa).

## Respuesta de Pablo en la parada de A07 (2026-10-01)

- Aprueba la gramática.
- Pide `tarjetas` en vez de texto suelto: letra gruesa y legible, igual que en "Servicios Digitales PBT". **Propuesta que Pablo rechazó:** quedarse con el texto suelto del referente (fiel a la gramática). Queda anotado en A-021 y en `EDITING_STYLE.md` (secciones 1, 5, 6, 7, 19 y 20).

## A08 — Style System (2026-10-01)

- Fuentes: se reutilizan los archivos de `marca/fuentes/` (Archivo Narrow, Archivo SemiCondensed instanciada a `wdth=87.5`, Hanken Grotesk), los mismos del estilo "Servicios Digitales PBT" (A-021).
- `style-system.json`: `tratamiento_graficos` "tarjetas". Los tiempos de `animacion` que el referente no usa (zoom de énfasis, transición de luz, jump cut de encuadre, máquina de escribir, brillo) quedan en su valor neutro con una `nota` que dice que este estilo no los usa: los tokens existen para que los componentes no fallen, pero el plan no los incluye.
- Kit de efectos: se copió `sonidos/` del estilo PBT (mismos whoosh y ping de archivo) y se regeneró con `sfx_kit.py --semilla 7` (7 sonidos, 2 de archivo). `audio.sfx.niveles_db` conserva los 7 tipos para que `mezclar.py` no falle, con nota: el plan de este estilo solo usa `golpe_grave` (tarjeta a pantalla completa) y `whoosh` (rótulo de enlace).
- Componentes: no hizo falta construir ninguno. Dos piezas del referente no tienen componente propio y el estilo usa el más cercano, anotado en `GRAPHICS_GUIDE.md`: la fila horizontal de píldoras (hoy `Lista` con tarjetas, vertical) y la tarjeta a pantalla completa de dos niveles (hoy `Lienzo` oscuro + `Escalonado`).
- Catálogo: 6 demos renderizadas en 71 s (`out/catalogo-ali/`, fuera de git) y unidas en `catalogo.mp4` (31 s). Comparadas con las secuencias de A04: jerarquía chica/fuerte, un solo acento, gráficos que se arman por partes; las diferencias son las buscadas (colores y letras de la marca, texto en tarjeta por A-021).
- **`DemoPersona` falló y no se incluyó**: sus props traen un jump cut de encuadre a 1,2 y este estilo tiene `jump_cut` en [1, 1] (no reencuadra, EDITING_STYLE §17). Es el comportamiento correcto, no un problema: el catálogo de este estilo no incluye persona/zoom.
- Los props del repositorio se devolvieron al estilo "Servicios Digitales PBT" con `sincronizar.py` (sin cambios en git).

## Ajustes hechos en el bloque B (2026-10-01, `pbravo-tres-roles-reel`)

Los tokens de este estilo se corrigieron cuatro veces con el primer video, a pedido de Pablo en B11. Los valores finales:

- `animacion.jump_cut`: de [1,0, 1,0] a **[1,0, 1,25] (`escala_cerrada` 1,2)**. El rango de [1,1] impedía el encuadre base; después Pablo pidió subir a la persona al encuadre del reel del Bloque 1. El estilo sigue sin alternar encuadres: el rango existe solo para el encuadre base, y el plan de este video usa una sola escala desde el cuadro 0.
- `formatos.reel.frase_clave`: `banda_y` **[960, 1250]**, `linea_fuerte_px` **100**, `ancho_max` **950** (tarjetas grandes y gruesas, como el estilo "Servicios Digitales PBT").
- `formatos.reel.panel.y`: **[270, 820]** (140 px más corto que el del otro estilo): con la imagen a escala 1,2 la cara es más grande y el panel a 960 le tapaba la nariz.
- `rotulo_enlace`: `centro_y` 1150 y texto 48 px.
- Este video va **sin la línea chica** (`chica` vacía): la píldora de contexto sumaba alto y hacía subir el bloque hasta la cara. El estilo sigue definiendo las dos líneas; en reel, con la cara grande, hoy no entran.
- El `whoosh` quedó en el CTA (único efecto), como dice EDITING_STYLE §9.
