# G01_look — de una fuente de estilo al sistema de diseño para video

Un solo trabajo: convertir una fuente (un sistema de diseño de Refero Styles, un video de referencia visual o una descripción) en el sistema de diseño de un estilo de gráficos, escrito para video (A-022, A-023). Sale `estilos/graficos/<slug>/DESIGN.md`.

Un estilo de gráficos define solo el look: cómo se ven y cómo se mueven los gráficos. Qué gráfico lleva cada idea de un video no es parte del estilo (se decide por video, `_sistema/graficos/DECIDIR.md`).

## Entradas

- La fuente que da Pablo, una de estas:
  - (a) un enlace de Refero Styles (`https://styles.refero.design/style/<id>`), una biblioteca de sistemas de diseño de sitios reales escritos para agentes;
  - (b) un video de referencia visual (archivo o URL);
  - (c) una descripción en palabras, o un `DESIGN.md` que entrega.
- Si los colores tienen que ser los de una marca: `marcas/<dueño>/marca.json`. Si Pablo no lo pide, el estilo usa los colores de su fuente.
- Perfil del formato: `_sistema/formatos/<formato>.md` (zonas seguras y tamaño del lienzo).
- `_sistema/hyperframes/CONTEXT.md`, solo la sección "Pictogramas" (un recurso disponible para dibujar cosas; se usa si el look de la fuente dibuja con íconos o ilustraciones simples, no por obligación).
- Modelo de la forma del resultado: `estilos/graficos/stickers-pastel/DESIGN.md` (solo su forma: las 9 secciones y el nivel de detalle; ningún valor se copia).
- NO cargar: referencias de edición (`referencias/`), estilos de edición, videos.

## Proceso

1. Nombre y slug propios, que describan el look (por ejemplo `stickers-pastel`), no el nombre de la empresa de donde viene la fuente. Crear la carpeta: `New-Item -ItemType Directory -Force estilos\graficos\<slug>\fuente`.
2. Guardar la fuente, tal cual, en `estilos/graficos/<slug>/fuente/`:
   - (a) Refero: leer la página con WebFetch pidiendo el sistema de diseño completo, sección por sección, con todos sus valores (colores con hex y rol, tipografías con pesos y tamaños y sus reemplazos, espaciado, radios, sombras, componentes, qué sí y qué no, imágenes y movimiento). WebFetch no copia la página palabra por palabra: devuelve un relevamiento; sirve si trae todos esos valores. Guardarlo como `DESIGN-origen.md`, con la URL en la primera línea. Si falta alguna de esas secciones o vienen sin valores: es un bloqueo; Pablo abre la página, usa el botón "Copy .md" y lo pega.
   - (b) Video: bajarlo o copiarlo a `fuente/` y sacar hojas de contacto (un cuadro cada 1-2 s, 16 por hoja): `ffmpeg -v error -y -i <video> -vf "fps=1/2,scale=480:-2,tile=4x4:padding=6:margin=6" -q:v 4 estilos\graficos\<slug>\fuente\hoja-%02d.jpg`. Mirarlas y anotar en `observado.md`: colores (medidos con Pillow en los cuadros, no a ojo), tipografías (grosor, ancho, mayúsculas), formas y cómo son los dibujos. Cómo se mueve cada cosa no se ve en esas hojas (un cuadro cada 2 s): `_sistema\herramientas\.venv\Scripts\python.exe _sistema\herramientas\movimiento.py <video> estilos\graficos\<slug>\fuente\movimiento --rapidos 6` deja seis tiras de 12 cuadros seguidos en los momentos de más movimiento (`tira_rapido_<n>.jpg`); mirándolas se anota, por tipo de elemento, desde dónde entra, cuántos cuadros tarda, si se pasa y vuelve (rebote) y cómo sale.
   - (c) Descripción: guardarla como `pedido.md`.
3. Tipografías. Las de la fuente si son libres y están en Google Fonts. Si son de pago o no están: la alternativa libre más parecida (primero las que la propia fuente nombra como reemplazo), y se anota el cambio. Comprobar que cada familia existe antes de escribirla: `Invoke-WebRequest -UseBasicParsing -Uri https://raw.githubusercontent.com/google/fonts/main/ofl/<familia en minúsculas sin espacios>/METADATA.pb` responde 200.
4. Escribir `estilos/graficos/<slug>/DESIGN.md` con estas 9 secciones, en este orden. Todo valor es concreto (hex, px, segundos); nada de "moderno" o "limpio" sin decir cómo.
   1. Idea del look: 2 o 3 oraciones que lo distinguen de cualquier otro.
   2. Colores por rol: fondo de bloque, tinta, acentos (cuántos se usan por pantalla), color de borde, qué color nunca va como letra sobre el video. Cada uno con hex.
   3. Tipografías: familia, archivo, pesos y uso (títulos, texto, números), mayúsculas, interlineado. Tamaños MÍNIMOS en px del lienzo (reel 1080 × 1920): título ≥ 90, texto ≥ 52, etiqueta ≥ 40.
   4. Formas: radios, grosor de bordes, sombras (o que no hay), rotaciones, cómo es un bloque típico.
   5. Con qué se muestra cada cosa: los recursos visuales del look, tal como son en la fuente. Pueden ser piezas de interfaz (ventana de app, tarjeta, caja de pedido, línea de tiempo con barras, interruptor, marco con brillo: se arman con HTML y CSS), ilustraciones, pictogramas (los del motor: `_sistema/hyperframes/CONTEXT.md`, "Pictogramas"), fotos o capturas, o solo tipografía. Por cada recurso que la fuente usa: cómo se construye, sus colores y efectos, sus tamaños mínimos en px del lienzo y para qué se usa. No se cambia un recurso de la fuente por otro: si la fuente muestra pantallas de un producto, el estilo muestra pantallas (diseñadas para lo que dice el video, porque las del producto ajeno no se pueden usar); no se las reemplaza por íconos. Si el look dibuja con pictogramas: cómo los viste (línea, relleno, colores, sueltos o en un bloque) y su lado mínimo. Lo que muestra la idea es el protagonista del gráfico, no un adorno al lado de un texto.
   6. Composición: márgenes, alineación, cuánto ocupa un gráfico; el fondo de un gráfico con panel (la persona baja y el gráfico usa la parte de arriba del lienzo, a todo el ancho) y el de uno a pantalla completa, como son en la fuente: liso, degradado, oscuro con un resplandor... con sus valores de CSS. Sobre el video todo texto va en un bloque con fondo propio (la letra suelta sobre la persona no se lee). Zonas: la segura del formato.
   7. Movimiento (A-033): por cada tipo de elemento (bloque, texto, etiqueta, dibujo, ícono), su dureza de resorte (`seco`, `medio`, `pesado` o `jugueton`: `_sistema/hyperframes/CONTEXT.md`, "Resortes"), cómo entra y cómo sale (de las maneras de "Entrar, salir y quedarse" de ese archivo; nunca solo opacidad); el escalonado entre elementos; el reposo (qué hace lo que se queda en pantalla más de 2 s: por ejemplo crecer muy lento de 1,00 a 1,03) y lo que nunca se hace. Las curvas con nombre de GSAP, con su duración, solo para lo que no es una entrada ni una salida (un trazo que se dibuja, un número que cuenta). Si la fuente es un video, sale de lo anotado al mirar sus tiras; si es una web y no dice nada de movimiento, se diseña uno coherente con el look (un look de stickers rebota: `jugueton`; uno sobrio se desliza: `medio` y `pesado`).
   8. Qué sí y qué no: reglas cortas, cada una con su motivo.
   9. Origen: la fuente, qué se tomó tal cual y qué se adaptó para video (tamaños, contraste sobre video, tipografías reemplazadas, movimiento agregado).
5. Escribir `estilos/graficos/<slug>/estilo.md`: frontmatter `nombre`, `slug`, `origen` (URL o archivo), `colores` (`propios` o `marca <dueño>`), `creado`, `aprobado` (vacío hasta que G02 pase su chequeo) y, solo si el look dibuja las cosas con pictogramas, `pictogramas_min: 0.5` (la parte de los golpes de un gráfico que tiene que llevar pictograma; sin esa línea el plan de un video no está obligado a usar ninguno) y dos líneas: qué look es y de dónde viene.

## Salidas

- `estilos/graficos/<slug>/fuente/` (la fuente guardada), `DESIGN.md`, `estilo.md`.
- Sigue G02 (kit, ejemplos y catálogo).

## Revisión

Sin parada de Pablo (A-027). Antes de seguir, chequeo propio: las 9 secciones están, todo color tiene hex, toda tipografía existe como archivo libre, hay tamaños mínimos y cada tipo de elemento tiene su dureza de resorte, su entrada, su salida y su reposo.

## Medido

- 2026-10-03, `stickers-pastel` (un agente solo, desde un enlace de Refero Styles): WebFetch devolvió el sistema completo como relevamiento, no textual ("I can't reproduce the page verbatim..."), con los 11 colores, las 2 tipografías con sus reemplazos, radios, componentes y reglas; agregar `.md` a la URL no sirve (devuelve la navegación). `DESIGN.md` de 12,6 KB con las 9 secciones: adaptó solo, y bien, lo que la web no trae para video (bordes de 1 px a 5-8 px, mínimos de letra, máximo de 3 colores por pantalla, movimiento de rebote). Las dos tipografías de la fuente eran de pago: quedaron Bowlby One e Inter, las que la propia fuente nombra como reemplazo.
