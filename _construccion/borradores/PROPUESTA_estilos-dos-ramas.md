# PROPUESTA — estilos en dos ramas y taller de estilos

Estado: aprobada por Pablo el 2026-10-03 (A-022), con los cambios de la sección 10. Superada en dos puntos por A-023 (mismo día): un estilo de gráficos no trae "piezas" que se rellenan (secciones 5.1 y 5.2): cada gráfico se escribe para su idea; y los componentes de Remotion no pasan a ser un estilo de gráficos (sección 5.4): quedan como historia. Lo construido está en CLAUDE.md y en las etapas; este archivo queda como registro de la propuesta. Todavía no implementada: las etapas siguen como dice A-011 hasta que ESTADO.md diga que la reestructura está hecha.

## 1. El pedido de Pablo (2026-10-03)

- Separar lo que hoy es "el estilo" en dos ramas: estilo de edición (cortes, transiciones, jump cuts, efectos de sonido; sale de un video de referencia) y estilo de gráficos (los gráficos que el agente genera).
- Las dos ramas se pueden actualizar cuando Pablo quiera (agregar, cambiar, quitar), con el agente dedicado solo a eso, sin correr el ICM completo.
- Biblioteca que crece y mejora: para cada video se elige un estilo de edición y se combina con un estilo de gráficos.
- Motivo: los gráficos de los dos videos hechos son mucho más pobres que los que otras personas logran con Claude escribiendo código.

## 2. Material analizado

- Transcripción del video de Jay (RoboNuggets) y su guía PDF de 8 páginas "Automate your video editing with Sonnet 5.5": leídas completas.
- Video de Vincent (`Downloads`, 179 s, 1920 × 1080): mirado con 6 hojas de contacto (un cuadro cada 2 s; `_sistema/remotion/out/vincent/`, fuera de git). Es una muestra de 15 estilos de unos 10 s cada uno, con música y sin voz. Por eso la transcripción en chino no sirve: es la misma frase repetida 17 veces.
- Los 15 estilos: cuadro a cuadro dibujado a mano, isométrico 2.5D, vector plano, línea, render 3D, morphing de formas, stickers explicativos, HUD cyberpunk, collage, aurora y vidrio, Bauhaus, synthwave 80, pixel art, líquido, y rótulos de variedades en 9:16 sobre una foto real. Cada uno muestra en pantalla su técnica (las etiquetas que se alcanzan a leer: Canvas, Three.js, SVG + GSAP, Blender Cycles + Python, WebGL, CSS, DOM + SVG).
- Repositorio de Vincent (`github.com/Vincentwei1021/mg-styles-15`): WebFetch leyó su README el 2026-10-03 (15 estilos, un prompt por estilo, render con Chrome sin pantalla + FFmpeg, sin licencia declarada). Desde la PC de Pablo el repositorio y el perfil dan 404 el mismo día (`git ls-remote`: "Repository not found"). No se pudo bajar ningún prompt: lo que se dice de su estructura sale solo de ese resumen.

## 3. Diagnóstico: por qué nuestros gráficos se ven pobres

1. El look está acotado por la fábrica. Hoy un estilo solo aporta tokens (`style-system.json`) y un mapa (`GRAPHICS_GUIDE.md`) hacia 13 componentes genéricos de Remotion que comparten todos los estilos; lo único que cambia la apariencia es `tratamiento_graficos`, con dos valores ("texto" y "tarjetas"). Dentro de un pedido de edición no se programa nada nuevo (A08 paso 4). Los dos estilos del repositorio terminaron con el mismo look (tarjetas; A-021).
2. El estilo de gráficos no se diseña: se deriva de la referencia de edición y de la web de la marca (A07, A08). No hay un paso que parta de una referencia visual propia.
3. Las maquetas se tiran. Las propuestas de diseño se hacen en HTML (Stitch o maquetas, B11 paso 5) y después se vuelven a programar como componentes de Remotion (S-039 a S-044 para "tarjetas").
4. Quién escribe los gráficos. Los ejemplos del material los escribió Opus 5.5 o Sonnet 5.5, con varias rondas de revisión. El ICM lo ejecuta `claude-deep` con el modelo `deepseek-v4-flash` (perfil de pwsh, leído el 2026-10-03). Cuánto de la diferencia es el modelo y cuánto el método no está medido.
5. Las correcciones de estilo no tienen casa. Lo que Pablo corrige en B11 arregla ese video; pasar la corrección al estilo se hace a mano dentro de B11 (pasos 5 y 6).

## 4. Qué sirve del material

- El look sale de un sistema de diseño escrito (colores, tipografías, espacios, formas, qué sí y qué no), no del pedido. Sin él sale el look genérico.
- Los gráficos son código libre por escena (HTML, CSS, SVG, canvas, GSAP), fotografiado cuadro a cuadro con Chrome. La guía usa HyperFrames (Apache 2.0, HTML + GSAP, Node 22+ y FFmpeg, con una skill para poner gráficos sobre un video de busto parlante; README leído el 2026-10-03). En el ICM figura como complemento (A-010) pero no está instalado ni lo usa ninguna etapa.
- Un sistema de diseño se puede sacar de cualquier video con hojas de contacto (lo mismo que A04 hace para la gramática de edición), de una biblioteca (Refero Styles, `styles.refero.design`: más de 2.000 según la guía) o de una descripción.
- Dirigir: notas por tiempo ("0:42 — el título tapa la cara"), y cambiar solo lo anotado.
- Cada corrección se guarda como regla con su motivo, y el estilo mejora con cada video. Es lo que más valor tiene y lo que hoy falta.
- Del resumen del repositorio de Vincent (sin verificar en la fuente): el prompt de un estilo tiene cuatro partes (especificación de salida, ruta técnica, semilla creativa, rasgos distintivos) y solo la semilla es de una historia concreta; las otras tres son el estilo reutilizable.

Lo que el ICM ya tiene y el material no: apariciones ancladas a la palabra dicha, control con números (sincronía, legibilidad, sonoridad, cara sin tapar), script bloqueado, paradas. Eso se queda. Lo que cambia es cómo se diseñan y se producen los gráficos.

## 5. Diseño propuesto

### 5.1 Tres carpetas en vez de una

```
estilos/edicion/<slug>/     sale de un video de referencia (A01-A06)
  estilo.md                 nombre y referencia de origen
  EDITING_STYLE.md          solo gramática: ritmo, cortes, jump cuts, zoom, transiciones, sonido, música, voz, b-roll, y CUÁNDO va cada tipo de momento visual
  edit-system.json          tokens de edición y de audio
  sonidos/                  kit y sonidos de archivo
  CAMBIOS.md                cada cambio pedido: fecha, qué, por qué

estilos/graficos/<slug>/    se diseña aparte (referencia visual, sistema de diseño ya escrito o descripción)
  estilo.md                 nombre, origen, marca que usa o paleta propia
  DESIGN.md                 sistema de diseño: colores por rol, tipografías, formas, movimiento, composición, qué sí y qué no
  graphic-system.json       tokens de gráficos
  piezas/                   el código de cada pieza, una por función
  GRAPHICS_GUIDE.md         qué pieza para cada función, cuándo sí y cuándo no
  catalogo/                 demo renderizada de cada pieza (lo que Pablo mira)
  CAMBIOS.md

marcas/<dueño>/             colores por rol, tipografías, logos, foto, fuentes
```

- La marca sale a su propia carpeta porque hoy se copia dentro de cada estilo (A07 paso 1) y ya hay dos copias de la misma. Un estilo de gráficos toma los colores de una marca o trae paleta propia (un synthwave no usa el naranja de la web).
- Lo que une las dos ramas es un vocabulario único de funciones (frase clave, lista, comparación, número, rótulo, título, panel, CTA), hoy repartido entre EDITING_STYLE §3 y GRAPHICS_GUIDE "Por función". Pasa a un archivo en `_sistema/`. El estilo de edición dice cuándo va cada función; el de gráficos, cómo se ve. Así cualquier estilo de edición combina con cualquier estilo de gráficos. Si a un estilo de gráficos le falta una pieza: la más cercana y nota (como hoy).
- Efectos de sonido: del estilo de edición. La pieza declara sus eventos (entra, golpe, sale) y el estilo de edición les pone sonido (B06 ya ancla los efectos al cambio de imagen).
- Un video lleva los dos nombres en `video.md`: `estilo_edicion` y `estilo_graficos`.

### 5.2 Dónde se hace el trabajo creativo

- En el taller, una vez por estilo de gráficos: se diseña el sistema, se escriben las piezas y se itera con Pablo sobre el catálogo hasta que se ven bien. Con las rondas que hagan falta y con el mejor modelo disponible (medición 6.2).
- Al editar un video (B06-B10): el agente usa las piezas del estilo elegido, les pone el contenido y las ancla a las palabras. No diseña.

### 5.3 Rutas

| Ruta | Qué hace | Parada de Pablo |
|---|---|---|
| Crear estilo de edición | A01-A06 como están; A07 y A08 quedan con su parte de edición | EDITING_STYLE |
| Crear estilo de gráficos (nuevo) | fuente del look → `DESIGN.md` → piezas → catálogo | el catálogo, con rondas de notas |
| Actualizar un estilo (nuevo, una etapa por rama) | entra la instrucción de Pablo (y, si quiere, notas por tiempo sobre un video); se cambia el archivo que manda, se vuelve a renderizar solo lo afectado, se muestra antes y después | aprueba; queda la línea en `CAMBIOS.md` |
| Editar un video | B01-B12; B01 recibe los dos estilos | las de hoy |

- Mostrar un cambio de gráficos: la demo de la pieza en el catálogo. Mostrar un cambio de edición: volver a montar un tramo corto de un video ya editado.
- B11 pasos 5 y 6 dejan de tener procedimiento propio: si la corrección es del estilo y no de ese momento, van a "actualizar un estilo" y vuelven.

### 5.4 Migración de lo que hay (sin volver a analizar nada)

- `estilos/servicios-digitales-pbt` → edición `alex-hormozi` + gráficos `tarjetas` + marca `servicios-digitales-pbt`.
- `estilos/servicios-digitales-pbt-ali-abdaal` → edición `ali-abdaal`; gráficos y marca, los mismos de arriba.
- Los 13 componentes de la fábrica pasan a ser las piezas del estilo de gráficos `tarjetas`.

## 6. Dos mediciones antes de reestructurar

6.1 Motor de las piezas. La misma pieza hecha de tres formas: (a) componente de Remotion libre, propio del estilo; (b) pieza HTML + GSAP dentro de Remotion; (c) HyperFrames como capa transparente sobre el corte. Se mide: tiempo de render, sincronía al cuadro con la palabra, transparencia sobre el video, 1080 × 1920, y si `qa_final.py` y `qa_cara.py` siguen pudiendo controlar. Gana el que deje escribir HTML y SVG libre sin perder sincronía ni control.

6.2 Modelo del taller. El mismo encargo (un `DESIGN.md` y tres piezas del piloto: frase clave, lista, ANTES/AHORA) a `claude-deep` (deepseek-v4-flash), `claude-nvidia` (deepseek-v4-pro) y `claude-orig` (Claude, suscripción de Pablo). Salen tres catálogos para verlos lado a lado. Decide quién corre el taller; editar videos sigue siendo de `claude-deep` (A-018).

## 7. Orden de trabajo

1. Mediciones 6.1 y 6.2 (dan además la primera muestra de si la calidad sube).
2. A-022 y reestructura: carpetas, vocabulario, A07 y A08 partidas, entradas de B01, B06 y B07, rutas y valores por defecto de CLAUDE.md, `verificar.py`, migración.
3. Ruta "crear estilo de gráficos", construida con un estilo nuevo de verdad dirigido por Pablo; el reel del piloto se vuelve a renderizar con la misma edición y los gráficos nuevos (prueba de la combinación).
4. Ruta "actualizar un estilo" y el cambio de B11.

## 8. ChatCut

No reemplaza al ICM. Verificado el 2026-10-03:

- Es un producto con cuenta: se instala como plugin de Claude Code con su servidor MCP y se entra con OAuth; pide Claude Code 2.1.210 o más nuevo (la PC tiene 2.1.288). El proyecto y el timeline viven en su editor.
- Su página en español lista planes desde USD 25 al mes (100 créditos) y nombra modelos generativos (Seedance, Kling, GPT Image). Cómo hace los motion graphics no lo documenta, y no ofrece un sistema de diseño propio ni una biblioteca de estilos.
- Qué es gratis no está claro: su página no muestra plan gratis; una reseña dice que editar, transcribir, subtitular y exportar no gastan créditos y que generar sí; un post de ChatCut en X dice que es gratis si ya pagas Claude. Sin confirmar.
- La exportación de la app de escritorio es local (Windows x64), pero la sesión, las herramientas del proyecto y lo generado pasan por sus servidores.
- Si funciona con `claude-deep` (DeepSeek): sin verificar.

Choca con lo que el ICM cuida: estado en archivos, resultados reproducibles, un solo agente en silencio, y el objetivo de este pedido (una biblioteca propia de estilos). Lo que sí tiene y nos falta es una pantalla para corregir cortes y dejar notas sobre el video. Eso se puede probar aparte, como herramienta de revisión de Pablo, sin meterlo en el ICM.

## 9. Decisiones de Pablo

1. El diseño de la sección 5 (dos ramas, marca aparte, taller).
2. Las mediciones de la sección 6: usan `claude-orig` (gasta de la suscripción de Claude) y `claude-nvidia`.
3. Después de 6.2: quién corre el taller.
4. ChatCut: fuera del ICM; si se prueba aparte como revisión.

## 10. Respuesta de Pablo (2026-10-03)

- Aprueba el diseño de la sección 5.
- Lo más importante: poder actualizar los estilos cuando quiera, sin ejecutar el ICM completo.
- Creía que los gráficos ya se generaban con HyperFrames.
- La medición 6.2 (comparar modelos) no se hace: todo lo ejecuta claude-deep, y el ICM se construye para que cualquier IA lo pueda ejecutar. Lo que importa es que claude-deep lo corra de punta a punta con resultado profesional.
- ChatCut: descartado (sección 8 y decisión 4, cerradas).
- Queda la medición 6.1 (motor de las piezas), con las piezas escritas por claude-deep.

## Fuentes

- Guía PDF y transcripción de Jay (entregadas por Pablo el 2026-10-03).
- https://chatcut.io/es/claude-code-plugin · https://chatcut.io/claude · https://x.com/chatcutapp/status/2080272447975157796
- https://www.abdulazizahwan.com/2026/09/chatcut-desktop-review-edit-videos-with-claude-code-codex.html · https://omidsaffari.com/blog/chatcut-desktop-codex-claude-code-timeline-editing
- https://github.com/heygen-com/hyperframes
- https://github.com/Vincentwei1021/mg-styles-15 (404 desde la PC de Pablo el 2026-10-03)
