# sonidos — la biblioteca de sonidos del ICM

Un solo trabajo: guardar en un solo lugar los efectos de sonido y las pistas de música que puede usar cualquier video, con cualquier estilo (A-031). Los estilos de edición no tienen sonidos propios: dicen cuándo va cada sonido y a qué nivel (`EDITING_STYLE.md` §9 y §10; `audio` de `style-system.json`).

## Qué hay

| Qué | Dónde |
|---|---|
| Efectos listos para mezclar (WAV mono, 48 kHz, 24 bits, pico −3 dBFS) | `efectos/<nombre>.wav` (no van a git: se regeneran) |
| Catálogo de efectos: nombre, descripción (qué es y cuándo se usa), duración, `mas_fuerte_en_s`, `pico_en_golpe`, `nivel_db` por defecto, fuente y licencia | `efectos/kit.json` |
| De qué archivo sale cada efecto que no es sintetizado | `efectos/fuentes.json` y `efectos/originales/` (los originales no van a git) |
| Pauta de Pablo: qué efecto va con cada cosa que pasa en pantalla | `efectos/PAUTA.md` |
| Pistas de música y su catálogo | `musica/<archivo>` (no van a git) y `musica/pistas.json` |

Hoy: 15 efectos. Sintetizados: `golpe_grave`, `drop`, `click`, `tics`, `cierre`. De archivo: `ping` y `whoosh` (los que eligió Pablo el 2026-10-01), `pop`, `ding`, `teclado`, `obturador`, `magia`, `riser`, `error`, `dinero`. Ninguna pista de música.

## Quién la usa

- B06 pone en el plan nombres de `efectos/kit.json`. El estilo dice cuáles y cuándo; un video puede usar uno que su estilo no nombra, y entra con el `nivel_db` del catálogo.
- B09 mezcla con `sonidos\efectos` como kit y, si el estilo lleva música, con una pista. Cada efecto empieza en su segundo, salvo los que tienen `pico_en_golpe` (hoy, `riser`): esos suben hacia su momento, y la mezcla los adelanta para que su punto más fuerte (`mas_fuerte_en_s`) caiga en el golpe (A-033). Más de dos efectos en el mismo instante: la mezcla avisa.
- U01 es la ruta para agregar o cambiar un sonido o una pista (con parada de Pablo).

## Regenerar los efectos (si faltan los WAV)

`_sistema\herramientas\.venv\Scripts\python.exe _sistema\herramientas\sfx_kit.py sonidos\efectos --semilla 7` → `OK 15 sonidos (10 de archivo)`. Si falta un original, el comando dice cuál y su `url`: va a `efectos/originales/` con el nombre de `archivo`. Los de Mixkit se bajan con `Invoke-WebRequest -UseBasicParsing -Uri <url> -OutFile sonidos\efectos\originales\<archivo>` (comprobado el 2026-10-04: su `url` responde). Los de Pixabay (`ping`, `whoosh`) los baja Pablo con el botón Descargar de su `pagina` (Pixabay corta las descargas por script).

Desde A-057 (S-171) los originales no van a git (su licencia no deja redistribuir el archivo suelto): si falta uno, `_sistema/herramientas/sfx_kit.py` lo baja de su `url`; si no se puede (Pixabay corta las descargas por script), usa el sintetizado del mismo nombre si existe (`kit.json` lo dice en `origen`) y, si no, deja ese efecto fuera con un aviso `FALTA`. Con `--sin-red` no baja nada.

## Agregar o cambiar un efecto

1. El archivo original, a `efectos/originales/`.
2. Una entrada en `efectos/fuentes.json`: el nombre (minúsculas, números y `_`), `archivo`, `descripcion` (qué es y cuándo se usa), `nivel_db` (respecto de la voz), `pico_en_golpe` (`true` solo si el sonido sube hacia un momento y su punto más fuerte no está al principio), `fuente` {`titulo`, `autor`, `pagina`, `url`, `licencia`} y, si hace falta, `max_s`, `desde_s`, `quitar_silencio` (`_sistema/herramientas/CONTEXT.md`, sección de `sfx_kit.py`).
3. Regenerar con el comando de arriba y comprobar que los demás no cambiaron: `git diff sonidos/efectos/kit.json` muestra solo el nuevo.

Un nombre que ya existe cambia ese sonido para todos los estilos y para todo video que se mezcle después. Si Pablo lo quiere solo para un estilo, entra con otro nombre y ese estilo pasa a usarlo.

## Agregar una pista de música

1. El archivo, a `musica/`. Lo da Pablo, o lo baja él de una página cuya licencia permita uso comercial en video. La música de un video de referencia no se usa: es de otro.
2. Una entrada en `musica/pistas.json` → `pistas`: {`nombre`, `archivo`, `duracion_s` (`ffprobe -v error -show_entries format=duration -of csv=p=0 <archivo>`), `caracter` (dos o tres palabras de ritmo y energía; con eso B09 elige), `fuente` {`titulo`, `autor`, `pagina`, `licencia`}}.

## Medido

- 2026-10-04: los tres kits que tenían los estilos se unieron aquí. Los 7 de base salen byte a byte iguales a los de `servicios-digitales-pbt`; los 8 de archivo, con la misma duración (±3 ms). La mezcla de un video hecho con ese estilo da los mismos números con esta biblioteca (22 efectos, la misma ganancia cada uno). En el estilo `servicios-digitales-pbt-jack-roberts`, `whoosh` pasa a ser el de la biblioteca (el que eligió Pablo) y no el sintetizado: un video suyo vuelto a mezclar da la misma sonoridad (−14,2 LUFS) con pico −1,4 dBTP.
- 2026-10-04 (A-033, S-079): `riser` marcado con `pico_en_golpe` (su punto más fuerte está a 2,45 s de su comienzo: antes sonaba fuerte 2,45 s después del golpe). Al regenerar, los 15 WAV salen byte a byte iguales; un video sin `riser` vuelto a mezclar da los mismos números; con `riser` en t = 5,0, la mezcla lo empieza en 2,55.
