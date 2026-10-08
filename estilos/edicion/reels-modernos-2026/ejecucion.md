# Ejecución — estilo "Reels Modernos 2026"

Registro de lo que pasó al crear el estilo. Los valores del estilo se leen del estilo, no de acá.

## A01 — ingesta de referencias (2026-10-08)

- 7 referencias, todas verticales 9:16 (Shorts de YouTube), todas con el audio original en inglés.
- El comando de descarga de A01 (`[height<=1080]`) elige el formato por el alto: en un video vertical el alto es 1920, así que la rama dejaba el mejor formato en 480 × 854 (el 137 no entraba). **Decisión:** para las referencias verticales se bajó con `-S "res:1080,vcodec:h264,acodec:aac" -f "bv*+ba/b"`, que da el 137 (1080 × 1920, H.264) + 140 (AAC). Se probó primero la descarga tal como la documenta A01 y se rehizo; producto del primer intento no quedó nada (yt-dlp borra los fragmentos al unir). Vale la pena pasar la corrección al CONTEXT de A01.
- El archivo queda igual de válido: H.264 + AAC 44,1 kHz estéreo, duración a menos de 1 s de la informada en las 7.
- `musica_declarada`: la declaró Pablo en el pedido: con música en duncan-rogoff-learn-claude-code-VovQsKaz5xc, jay-e-robonuggets-4Lg1cQtOjJc, jack-roberts-AEcyhoHKuaI y nick-automates-nAK_Vr_yyqo; sin música en bart-slodyczka-skMWcNE3Fko, neil-patel-diy-uzJGtkA y brock-mesarich-ai-for-non-techies-ntQEs_4h_Bc (4 con música, 3 sin música; ver A05).

## A04 — análisis visual (2026-10-08)

- La vista general del paso 1 (`fps=1/10,scale=240:-1,tile=8x8`) supone material apaisado: en un reel de 81 s deja 8 cuadros de 240 × 427 en un lienzo de 1920 × 3416, casi todo negro. **Decisión:** se generó `vista_cada2s.png` con `fps=1/2,scale=200:-1,tile=10x5:padding=4:margin=4`, que da 50 cuadros de 200 × 356 y entra completo. Se dejó también la vista tal como la pide A04 (`vista_cada10s.png`) para no romper la Salida. Vale la pena pasar la corrección al CONTEXT de A04.
- Lo mismo con la tira de secuencia del paso 5 (`scale` apaisado): para las referencias verticales se armó con `fps=12,scale=150:-2,tile=6x4:padding=3`.
- `drawtext` de la tira imprime `Fontconfig error: Cannot load default config file` pero dibuja la marca de tiempo igual (ya anotado en el "Medido" de A04). No se corrigió.
- Las 7 referencias quedaron clasificadas: 16, 18, 5, 22, 24, 17 y 13 eventos; 2, 10, 20, 6, 8, 12 y 5 cambios bajo el umbral. Cada `reference-visual.json` tiene sus eventos y sus suaves clasificados, y `_exploracion\` los dos TSV.
- Ninguna de las 7 tenía secuencias pedidas por A04; se armaron igual las de bart, duncan, jay y neil (las que hacían falta para decidir estados) y se dejaron en `secuencias\`. Para jack, brock y nick la hoja de eventos alcanzó.

## A05 — audio (2026-10-08)

- Demucs sobre las 7 referencias en un solo trabajo de fondo: 162 s en total (271 s de audio). `voz.py` y `musica.py` corrieron sin problema; `sfx.py` tardó 11 s para las 7.
- **Música (lo que midió `musica.py`, cruzado con lo que declaró Pablo, que manda por A-030):**
  - Con música declarada y tramos medidos: duncan (2 tramos, 1,0-22,0 s y 23,5-37,0 s, cobertura 89,7 %, 19,9 y 17,9 dB bajo la voz, tempo 176,5), jay (1 tramo 3,5-32,0 s, cobertura 87,9 %, 15,4 dB, tempo 120,0) y jack (2 tramos, 6,0-15,5 s y 22,5-36,0 s, cobertura 60,5 %, 9,8 y 10,7 dB, tempo 109,1).
  - **nick: Pablo declaró que lleva música y `musica.py` no marcó ningún tramo** (cobertura 0 %). Vale lo que dijo Pablo: `hay: true`, y el nivel se estimó con `voz.json` (el resto queda 25,1 dB bajo la voz). El espectrograma muestra pulsos anchos y regulares de 40-100 Hz de punta a punta, con forma de pista. El tempo y el ducking quedan "no medido". Esto es lo que A05 pide anotar acá.
  - Sin música declarada y sin tramos (coinciden): bart, neil y brock. El resto queda 43,2 / 43,7 / 19,3 dB bajo la voz y no tiene notas ni pulso.
  - En ninguna de las 7 se midió ducking: la voz no para lo suficiente dentro de los tramos.
- **Efectos: `sfx.py` encontró muy pocos candidatos** (1 en bart, 7 en duncan, 0 en jay, 6 en neil, 0 en jack, 7 en brock, 0 en nick). Se miraron las 4 hojas y los 4 candidatos. La lectura: en estas referencias de 2026 el sonido no marca los cortes, los marca la música. Clasificación: 1 DROP_BOOM y 5 CLICK y 1 COLA en brock, 1 DROP_BOOM y 4 CLICK y 1 INCIERTO en neil, 1 MUSICA y 6 DESCARTE_VOZ en duncan, 1 DESCARTE_VOZ en bart.
- **Decisión de criterio (revisable):** los candidatos que caen dentro de los ±250 ms del ataque de una palabra y solo muestran una raya ancha vertical en la banda de la voz se clasificaron DESCARTE_VOZ (residuo de Demucs), no como efectos. Es lo que pasa con los 6 de duncan y el de bart. Los que caen pegados a un corte y son una raya fina aguda de 0,05-0,2 s se clasificaron CLICK (los 5 de brock en la racha de avatares y 4 de neil en los cambios de ronda).
- Los 3 TSV de `sfx_clasificados.tsv` que quedaron sin filas (jay, jack, nick, porque no hubo candidatos) había que dejarlos igual: se escribieron con solo el encabezado. `narrativa.py` de A06 falla si el archivo no existe ("No such file or directory"), así que la Salida de A05 tiene que existir aunque esté vacía. Vale la pena pasar la corrección al CONTEXT de A05.

## A06 — narrativa (2026-10-08)

- Las 7 secciones.json y los 7 `narrativa\densidad.json` los generó `narrativa.py` sin problema (7 a 10 secciones cada referencia).
- **Desvío:** A06 pide copiar `armar_narrativa.py` a la carpeta de cada referencia y cambiarle los textos. Para 7 referencias eso son 7 copias del mismo guion; se escribieron los 7 `reference-narrative.json` directo, con la misma forma que el modelo (regla, estructura, gramática, densidad, dispositivos_de_retencion, patron_de_retencion) y la densidad salida de `densidad.json`. El resultado es el mismo archivo que produciría el guion.
- Lo que muestran las 7 juntas: ninguna de las 7 referencias usa efectos para marcar los cortes (la suma de efectos de las 7 es 11, contra 15 en una sola referencia de 2024 como `alex-hormozi-21flGkcZO3A`). El ritmo se hace con el corte y, en las que llevan, con la música. Todas cierran con un CTA por palabra clave en los comentarios (menos jay, que no tiene CTA, y jack, que pide suscribirse).

## A07 — estilo (2026-10-08)

- `juntar.py` con las 7 referencias en el orden de `estilo.md` salió con código 0. `marcas\servicios-digitales-pbt\marca.json` ya estaba y `_sistema\formatos\reel.md` también: no hizo falta M01 ni escribir un perfil nuevo.
- **`juntar.py` no sirve para las clases de `visual` y `transicion` de estas referencias.** En `medidas.json` la clase de `visual` quedó con la frase descriptiva de cada evento ("el pie crece a 'can post'…", 0,000 por minuto cada una) y la de `transicion` quedó con la palabra que arranca el cambio ("transicion And", "transicion API"). La causa: los `reference-visual.json` de A04 de estas 7 marcan la transición como `transicion: "CORTE_SECO"` / `"TRANS_DESENFOQUE"` y el cambio visual como una frase en `que`, sin un campo `clase`; `juntar.py` arma la clase con otro campo. Para escribir las secciones 8 y 17 se contaron las clases sobre los 7 `reference-visual.json` directamente: 104 eventos con transición anotada, 101 corte seco y 3 `TRANS_DESENFOQUE` (los 3 en jay), y ninguna clase `ZOOM_ANIMADO`, `MOV_3D` ni `SIN_EDICION` (la cámara es fija en las 7; el único movimiento es el b-roll en mano de brock, 18-20 s, que no quedó como clase propia). Vale la pena pasar la corrección al CONTEXT de A04 (un campo `clase` por evento) o al de A07.
- Las medidas del estilo salieron de `medidas.json` (rango y mediana) y, para el color y la música, de los JSON de cada referencia. La decisión sobre la música (4 de 7 la llevan) es la única que manda por mayoría sobre una contradicción de `medidas.json` que cambia el resultado del video; quedó en la sección 10 y en `audio.musica`.
- Las 21 secciones están, cada regla es condicional y con su ejemplo entre corchetes, y la sección 21 lista las referencias, las contradicciones y lo que se decidió en cada una. `EDITING_STYLE.md` no copia el orden ni las proporciones narrativas de las referencias (A-015).
- El nombre "Reels Modernos 2026" lo dio Pablo: no salió por defecto, así que no hay nada que anotar por eso.

## A08 — valores de edición (2026-10-08)

- `style-system.json` con las mismas claves de primer nivel, de `formatos.reel` y de `animacion` que el modelo (comprobado contra `servicios-digitales-pbt-jack-roberts`). Los cuatro efectos de `audio.sfx.niveles_db` (`golpe_grave`, `click`, `ding`, `pop`) existen en `sonidos/efectos/kit.json`.
- `audio.musica` dice lo mismo que §10: `nivel_db` −15 (la mediana de `musica.bajo_la_voz_db`), `ducking_db` 0 (no medido), cama continua. `formatos.reel.subtitulos` quedó activo con `palabras_max` 5, palabra por palabra (`animacion: "pop"`), sin caja y con la palabra fuerte en el acento naranja (`color_activa`), según §5; los valores que §5 no mide (caracteres_max, sostener_s, ancho_max) quedaron como en el modelo y están marcados en la `nota`.
- `montaje` (0,2 / 0,15 / 3,4 / 1,15) y `color` (medianas de `color.*` con fuerza 0,8) salieron de `medidas.json`.
- **Decisión no medida:** `jump_cut.escala_max` 1,25 y `zoom_enfasis` con el valor del modelo. §4 y §17 dicen que la cámara es fija y que el encuadre cambia de golpe por recorte, pero ninguna de las 7 mide a qué escala; queda marcado "ajustar en el primer render". El zoom animado no se usa: la clave se deja con el valor del modelo porque `Montaje` la lee aunque el estilo no la use.
- `CAMBIOS.md` creado con el encabezado y la línea de la primera versión. `estilo.md` quedó con `aprobado: 2026-10-08 (chequeo de A08, sin parada: A-027)`: el estilo aparece primero en `estilos.py --lista` como "Reels Modernos 2026 (reels-modernos-2026) · 7 referencias · aprobado 2026-10-08".
