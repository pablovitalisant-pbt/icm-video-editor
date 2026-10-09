# G01_look — de una o más fuentes a la gramática de un estilo de gráficos

Un solo trabajo: con las fuentes del look que da Pablo (una o más: imágenes, videos, enlaces o una descripción; A-040), dejar el estilo de gráficos escrito para el motor de A-039: cada fuente guardada y la gramática común en `guia.md`. Se toma la gramática de las fuentes, nunca su contenido. Al agregar fuentes a un estilo que ya existe, esta etapa se rehace con todas ("Agregar fuentes", abajo).

## Entradas

- Las fuentes del pedido.
- `estilos/graficos/<slug>/ajustes.md`, si existe: los cambios que pidió Pablo con U02; mandan sobre lo que digan las fuentes.
- `_sistema/fuentes/CONTEXT.md`: las letras disponibles y cómo agregar una de Google Fonts. El estilo no tiene marca (A-043): sus colores y letras son los suyos y la marca de cada video los reemplaza en B10b.
- `estilos/graficos/liquid-glass/guia.md`: cómo se escribe una guía (forma, no contenido).
- `_sistema/motor/CONTEXT.md`: qué puede dibujar el motor (la persona entera, desenfocada, recortada; texto, formas, imágenes).

## Proceso

1. Nombre y carpeta: slug en minúsculas con guiones; `New-Item -ItemType Directory -Force estilos\graficos\<slug>\referencia`.
2. Cada fuente en su carpeta `referencia\f<N>\` (N = 1, 2, 3... el siguiente libre): una imagen se copia; de un video, un cuadro cada 0,5 s en una hoja (`ffmpeg -v error -y -i <video> -vf "fps=2,scale=270:-2,tile=6x5" -frames:v 1 estilos\graficos\<slug>\referencia\f<N>\hoja.png`) y los cuadros que mejor muestran el look; de un enlace, la imagen o la captura de la página (`Invoke-WebRequest -UseBasicParsing -Uri <url> -OutFile ...`); de una descripción, el texto en `referencia\f<N>\pedido.md`. En `origen.md` de esa carpeta, una línea: de dónde salió (ruta, enlace o "descripción de Pablo") y la fecha.
3. Mirar todas las fuentes enteras.
4. `estilos/graficos/<slug>/guia.md`: la gramática en 9 puntos como máximo; uno de ellos, "Pictogramas" (A-047): cómo dibuja este estilo las cosas con los pictogramas del motor (`_sistema/motor/CONTEXT.md`, "Pictogramas"): el peso (thin, light, regular, bold, fill o duotone), los colores y el tratamiento (silueta, temblor, parte, recorte), sacados de cómo dibujan las fuentes; si el estilo no los usa (por ejemplo, volumen 3D), lo dice y dice con qué se dibuja. Los demás puntos (la forma de la de `liquid-glass`): el material de las piezas, el fondo, el acento con sus colores en hex sacados de las fuentes, las letras (de `_sistema/fuentes/`: las que más se parezcan a las de las fuentes; si no hay ninguna parecida, se agrega una de Google Fonts como dice `_sistema/fuentes/CONTEXT.md`), cómo se arma una pieza, los íconos, el aire y el movimiento con resortes.
   - Varias fuentes: la guía es lo que comparten. Si se contradicen (por ejemplo, dos paletas), manda lo que hacen más fuentes; con empate, la primera. Cada punto termina con las fuentes de donde sale, por su ruta: `(referencia/f1, referencia/f3)`. Cada fuente se nombra al menos una vez (lo comprueba `_sistema\herramientas\.venv\Scripts\python.exe _sistema\herramientas\estilos.py --estado <slug>`); una fuente que no aporta nada se nombra en una línea final "No usado: referencia/fN — por qué".
   - Al final, `ajustes.md` (si existe): cada línea se aplica encima, en el punto que toca, con "(ajuste de Pablo, <fecha>)".
5. `estilos/graficos/<slug>/estilo.md` (la forma del de `liquid-glass`: `nombre`, `slug`, `origen`, `motor: seek`, `letras` (las familias, de `_sistema/fuentes/`), `referencias` (lista, una línea `- referencia/f<N>` por fuente, sin sangría), `creado`; `aprobado` lo pone G02) y `CAMBIOS.md` con la línea de creación.

## Agregar fuentes

Un estilo que ya existe: paso 2 con las fuentes nuevas (N sigue la numeración) y sus líneas en `referencias` de `estilo.md`; pasos 3 y 4 con todas las fuentes; una línea en `CAMBIOS.md` con las fuentes agregadas. `aprobado` no se toca: el estilo se sigue usando como estaba hasta que G02 lo apruebe de nuevo.

## Salidas

- `estilos/graficos/<slug>/`: `referencia/f<N>/` por fuente, `guia.md`, `estilo.md`, `CAMBIOS.md`.
- Sigue G02 (muestra).

## Revisión

Sin parada (A-027). Chequeo propio: `guia.md` tiene colores en hex, letras que existen en `_sistema/fuentes/`, cada fuente nombrada y nada copiado del contenido de las fuentes; `_sistema\herramientas\.venv\Scripts\python.exe _sistema\herramientas\estilos.py --estado <slug>` dice `SIGUIENTE: G02`.

## Medido

- Hasta el 2026-10-08 esta etapa trabajaba con el motor HyperFrames (kit, ejemplos, catálogo); el texto está en la historia de git. Desde A-039 los estilos se escriben para `_sistema/motor/`.

- 2026-10-03, `stickers-pastel` (un agente solo, desde un enlace de Refero Styles): WebFetch devolvió el sistema completo como relevamiento, no textual ("I can't reproduce the page verbatim..."), con los 11 colores, las 2 tipografías con sus reemplazos, radios, componentes y reglas; agregar `.md` a la URL no sirve (devuelve la navegación). `DESIGN.md` de 12,6 KB con las 9 secciones: adaptó solo, y bien, lo que la web no trae para video (bordes de 1 px a 5-8 px, mínimos de letra, máximo de 3 colores por pantalla, movimiento de rebote). Las dos tipografías de la fuente eran de pago: quedaron Bowlby One e Inter, las que la propia fuente nombra como reemplazo.
