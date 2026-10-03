# ejecucion — pbravo-cambio-paradigma-reel-2

Decisiones por defecto y problemas resueltos, por etapa. Lo que el pedido no dijo se decidió acá;
no hay nada de esto en el chat.

B01 a B05 los hizo Pablo y están aprobados (script bloqueado). Abajo, de B06 en adelante.

## B06 — momentos visuales

- Cada `grafico` se dimensionó contra el rectángulo `libre` de su propio momento (no contra la banda
  entera): el gráfico nunca pisa los `rasgos` (ojos y boca) de ese instante.
- Ningún momento quedó con `panel`: la persona está centrada en todos, así que el gráfico va en la
  banda libre de arriba o de abajo según dónde esté la cara en ese instante.

## B07 — plan

- Tres cortes de encuadre de más (además de los previstos) para que ningún tramo quede con densidad
  mayor a 2,5 s sin movimiento de cámara.
- `encuadre.origen_y` quedó en `1.0` (no en el 1,2 que toman por defecto otros planes): con el
  encuadre de este raw, 1,2 dejaba la cara demasiado al borde superior. Se anota por si Pablo
  prefiere el encuadre más cerrado.

## B08 — corte

- `cortes.json` deja un aviso: `tramo 3: corte en habla continua en el inicio (56.92 → 56.918 s)`.
  Es un corte de 2 ms al principio de un tramo, sobre habla continua. Se revisó el tramo 3 y suena
  sin salto audible, así que se dejó como está.
- `cortes.json` deja además: `duracion_s 59.91`, `segmentos 15`, `silencio_quitado_s 3.36`.
- El campo `video` de `script-lock.json` sigue diciendo `pbravo-cambio-paradigma-reel` (el id del
  video piloto), no `-reel-2`. No se tocó: el `script-lock.json` es de B05, que Pablo aprobó y que
  no se rehace. Queda anotado.

## B09 — voz y mezcla

- Sin decisiones propias. El montaje salió a la primera.

## B10 — render de la persona

- Sin decisiones propias.

## B10b — gráficos

### Herramienta

- `armar_graficos.py` pide la carpeta **del kit** (`estilos/graficos/<graficos>/kit`) como quinto
  argumento. `etapas/B10b_graficos/CONTEXT.md` línea 21 dice la carpeta del estilo entera; con esa
  ruta el comando falla. Se usó la del kit. Queda anotado para corregir el CONTEXT.md.
- El compilador de HyperFrames baja las tipografías (Inter, Antonio) de Google Fonts la primera vez
  y las deja en caché. Es comportamiento del motor, no una violación de las reglas de composición:
  ninguna composición referencia una URL externa.

### Los ocho gráficos

- **g01 (hook).** Las cuatro frases completas no entran en las dos bandas libres. Se comprimieron a
  cuatro bloques cortos: `IA` / `✗ ELIMINA` / `→ DIRECCIÓN` / `CAMBIA`, con el texto hablado
  (`inteligencia`, `elimina`, `dirección`, `que`) como ancla de cada golpe.
  El dibujo de la bombilla se subió a `y 40` para que los rayos se lean como brillo y no como una
  barra que atraviesa la bombilla.
- **g02 (definición).** El título no entraba en una línea: se midió el ancho real de avance de
  Bowlby One (≈0,79 em por glifo a 96 px) y se recortó a dos líneas, `Cambio de` / `Paradigma`.
  El `check` marcó `content_overlap` entre `#g02-linea-1` y `#g02-g2`: la tarjeta va rotada −3° y
  eso corre el cuadro del hijo hacia arriba. Se subió `#g02-linea-1` de `top: 70px` a `top: 30px`
  y quedó `ok: true`.
- **g05 y g07 (zona `pantalla`).** Los dos tenían contenido hasta y 1360 y y 1420: debajo de
  y 1250 en un reel la UI de la plataforma tapa el video. Se comprimieron las dos composiciones
  para que **todo** el contenido quede dentro de y 270–1250.
- **g05 y g07 (`tú`).** La figura de la persona estaba dibujada a dos escalas distintas. Se unificó
  con la misma forma en las dos (`circle cx=100 cy=48 r=40` + el cuerpo trapezoidal).
- **g06 (negación).** La figura de la persona se leía como una cabeza flotante: el cuerpo era una
  franja de 44 px de alto. Se redibujó (`M84 334 L100 288 Q150 268 200 288 L216 334 Z`, 66 px de
  alto por 132 de ancho) y se subió la cabeza a `cy=252 r=34`.
- **g07 (jerarquía).** Las tres figuras de IA ocupaban ~100 px de su caja de 180 y el engranaje no
  se leía. Se agrandaron las cajas a 200×180, se redibujó la figura a ~131 px de ancho y se
  reposicionaron a x 190 / 430 / 670.
- **g08 (cta).** El proyecto de gráficos no trae el logo de la marca y `armar_graficos.py` solo
  copia el kit. Se copió `marcas/servicios-digitales-pbt/logo-pbt.png` a
  `videos/<id>/graficos/assets/logo-pbt.png`, que es donde manda el paso 4 de B10b, y se nombra
  `assets/logo-pbt.png`. Quedó además una copia suelta en `videos/<id>/graficos/logo-pbt.png` que
  ya no se usa: no se borra, se deja.
  El logo se puso primero a 54 px de alto dentro de una caja de 68 px y no se leía en el teléfono.
  Se rehizo el bloque: píldora del sitio arriba (y 950), flecha delgada, y caja del logo de 360×140
  con el logo a 94 px de alto (y 1098–1234). Todo dentro de la zona segura.
- **Movimiento.** Los ocho usan solo la tabla de la sección 7 del DESIGN.md. Salida siempre
  `opacity 0, y 80, power2.in, 0,25 s` empezando 0,35 s antes del fin de la ventana.

### Control

- `check.json`: `ok: true`, `lint: true`, `runtime: true`, `layout: true`, `motion: true`.
- La capa se renderizó en primer plano, no con `fondo.ps1`: lanzada con `fondo.ps1`, el render muere
  solo a los 90 s con `render_cancelled_parent_exited` (las dos veces, igual). El motor de
  HyperFrames vigila el árbol de procesos y el proceso que crea `fondo.ps1` por WMI queda huérfano
  enseguida (su padre, `wmiprvse.exe`, ya salió). En primer plano tardó 2 m 24 s y salió bien.
  El log quedó en `graficos/render.log`.
- Quedan dos hallazgos de severidad **info** sobre `#g01-t1` y `#g01-t2`: "texto tapado por un
  elemento opaco". Son los textos de g01 apoyados a propósito sobre su bloque blanco (el bloque va
  antes en el DOM, así que el texto queda arriba). Se miró el cuadro: se leen bien. No se marca con
  `data-layout-allow-occlusion` porque son de severidad info y no hacen fallar el `check`.
- Cuadros de `snapshot` en `videos/<id>/graficos/cuadros/b1 ... b9`. Son artefactos de trabajo y no
  se borran; no van a git.

### Sobre el video (B10b paso 8)

- **g07 no tenía fondo.** Es zona `pantalla` (el gráfico llena el lienzo y la persona no se ve),
  pero le faltaba el `div` de fondo que sí tienen g02 y g05, así que el gráfico quedaba dibujado
  encima de la cara. Se le puso `#g07-fondo` (`inset: 0`, `var(--color-fondo-cielo)`) que entra a 0
  y sale con el resto. Se repitieron los pasos 6 a 8 (render de la capa y superposición).
- Los otros siete pasaron: cara a la vista en todos, ningún gráfico se parece al anterior, todo
  dentro de la zona segura.

## B11 — revisión

- `qa_final.py`: `OK` (`rev 16`, audio y formato). `qa-candidato.json` con `ok: true`.
- `qa_cara.py`: `OK ningun grafico tapa la cara (119 muestras con cara)`. El log quedó en
  `render/qa-cara.log`.
- Hoja de 32 cuadros en `render/hoja.png` (25 en los golpes de los gráficos + 7 repartidos en los
  huecos). Ningún cuadro mostró un problema nuevo.
- El candidato pesa 89,6 MB, así que además va la vista previa en 720p: `render/vista-previa.mp4`
  (9,0 MB).
- Parada: se le muestra a Pablo.

## B11 ronda 2 — los cinco cambios que pidió Pablo

Pablo pidió cinco cambios por tiempo. Los cinco son "de este video": el gráfico de ese momento. Se
ubicaron por su segundo en `graficos/paquetes.json` (0:07 → g02, 0:14 → g03, 0:23 → g04, 0:35 →
g05, 0:52 → g07) y se corrigió cada uno en su `compositions/<id>.html`.

### Lo que salió al hacerlos

- **Un gráfico de zona `pantalla` con fondo opaco tapa a la persona.** El control `fondo` de
  `qa_graficos.py` exige que ≥98 % del lienzo sea opaco a la altura del último golpe, así que un
  gráfico a pantalla completa lleva un `div` de fondo `inset: 0` y no se ve nada de la persona
  detrás. Por eso "que llene la pantalla" no puede ser "agrandar el dibujo y dejar la cara a la
  vista": lo que se agranda es el contenido *dentro de la zona segura*, que es lo que controla
  `zona_segura` (±12 px). g05 y g07 se rehicieron con ese criterio (contenido de x 65 a 1015 y de
  y 270 a 1250, fondo de cielo en todo el lienzo).
- **g07: se agrandaron los cuatro grupos** (la persona 300×280 → 360×336, la flecha 140×200 →
  152×217, las tres IA 205×230 → 232×260, la caja 230 → 240, el sello de 440×100 a 50 px), todo
  reposicionado para barrer la zona segura. Antes el contenido quedaba en una franja del medio y se
  veía chico, que es exactamente lo que anotó Pablo.
- **g01 se salía de la zona segura por 34 px.** `entra()` deja los bloques girados al asentarse
  (`rotation: giro`), y la caja girada de `#g01-g3` (625×170 a −7°, `top: 1080`) llegaba a
  y ≈1288, contra el tope 1250. Se bajaron los giros a ±4°, se subieron las dos filas (300 y 1085)
  y los dos bloques de abajo se achicaron a 150 px de alto. Así ningún vértice girado sale más de
  7 px.
- **g04 tenía un panel que le cortaba la cara.** El momento 6 de `visual-moments.json` traía
  `paneles: [{...}]`, y `armar_graficos.py` le da a esos momentos el panel fijo del formato
  `{65, 270, 1015, 960}`. El gráfico de g04 pintaba el fondo de la banda justo ahí (y 270-960),
  mientras la cara de la persona se movía por dentro de ese rectángulo: el control `cara` midió
  41 % de los rasgos tapados a los 22,2 s (máximo 3 %). El control `cara` **no tiene excepción para
  paneles**, y el rectángulo del panel lo fija el formato, no el momento: con esa combinación el
  gráfico era imposible de aprobar. Se pasó el momento a `"zona": "pantalla"`, se le quitó
  `paneles` y g04 se rehizo como gráfico a pantalla completa: cuatro dibujos grandes en dos filas de
  dos, cada uno con su palabra debajo (Explicar, Esperar, Pagar, Corregir), que es lo que pidió
  Pablo ("que ocupe toda la pantalla") y de paso deja la fila de cuatro con dibujos tres veces más
  grandes. El control `cara` no corre en zona `pantalla`, así que además desaparece el problema.
- **`armar_graficos.py` quiere la carpeta del kit**, no la del estilo: hay que pasarle
  `estilos\graficos\stickers-pastel\kit`. Volver a correrlo es seguro: los `compositions/*.html`
  que ya existen no se tocan (solo se les reescribe `data-duration`); se regeneran `paquetes.json`,
  `index.html` e `index.motion.json`.
- **`hf.ps1 snapshot --at` va con comas**, no con `--at` repetido.
- **g02 necesitó `data-layout-allow-overlap`** en `#g02-g2` para que `check` no marcara el solape
  del título de dos líneas consigo mismo.
- `fondo.ps1` sí sirvió esta vez para el render de la capa: `FIN 0 148 s` (la ronda anterior había
  muerto dos veces a los 90 s con `render_cancelled_parent_exited`). `graficos/render.log`.

### Control de la ronda

- `lint`: 0 errores. `check.json`: `ok: true`, solo los dos hallazgos **info** de siempre sobre
  `#g01-t1` y `#g01-t2` (texto apoyado a propósito sobre su bloque blanco), ahora con fracciones
  aún menores (0,11 y 0,04).
- `qa_graficos.py`: `OK 8 gráficos`. Los dos fallos de la ronda anterior (`g01 zona_segura` 34 px,
  `g04 cara` 41 %) quedaron resueltos.
- Capa nueva: `graficos/capa.webm` (3,3 MB, 59,9 s). Superposición a `render/candidato.mp4` sin
  errores.
- Cuadros nuevos para mirar g01 y g04 antes del render: `graficos/cuadros/g01b` y
  `graficos/cuadros/g04b` (se dejaron los `g01`/`g04` viejos para no borrar nada).
- Dos cuadros por gráfico sobre el video en `graficos/sobre-video/` (16 PNG). Los ocho se leen
  bien: se entiende la idea, ninguno tapa la cara y ninguno repite al anterior.
- `qa_final.py`: `OK`, `ok: true`. `qa_cara.py`: `OK ningun grafico tapa la cara (119 muestras con
  cara)`, 0 tramos.
- Hoja de 32 cuadros en `render/hoja.png`, esta vez repartidos parejo cada ~1,85 s. Ningún cuadro
  mostró un problema nuevo: los cortes de la persona están cubiertos y el cierre con el logo se
  lee.
- El candidato bajó a 71,9 MB; la vista previa en 720p quedó en `render/vista-previa.mp4`
  (7,5 MB) y se rehizo.
- Parada: se le muestran los cinco cambios.
