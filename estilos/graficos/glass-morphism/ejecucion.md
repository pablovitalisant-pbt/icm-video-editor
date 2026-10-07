# ejecucion.md — estilo "Glass Morphism"

Registro de lo que el agente decidió por defecto y de los problemas que resolvió solo (modo de ejecución de CLAUDE.md, A-020). Bloque G.

## Pedido

- Fuente del look: descripción de Pablo, guardada en `fuente/pedido.md` (Glass Morphism: vidrio esmerilado). No trae colores, tipografías ni movimiento: los tres se diseñaron para video.
- Nombre: Glass Morphism (lo dio Pablo). Slug: `glass-morphism`.
- Colores: propios (`colores: propios`). Formato: `reel`.
- Etapas corridas: G01 completa, G02 completa (pasos 1 a 6).

## Decidí yo (valores por defecto de CLAUDE.md)

- **Tipografías.** La fuente describe el material y no nombra ninguna. Se usaron **Manrope** (títulos y números, peso 800) e **Inter** (texto y etiquetas, 500/600/700), las dos de Google Fonts y variables, con su OFL guardada al lado (`kit/fuentes/`). Manrope tiene los remates rectos que sostienen un título grande sin ensuciar el vidrio; Inter es la de texto con mejor lectura a 56 px sobre un fondo que se mueve.
- **Tamaños mínimos.** Título 96, texto 56, etiqueta 44 px; rangos de uso: título 96–180, texto 56–72, etiqueta 44–52, número grande 140–220. Nada baja del mínimo aunque el bloque tenga lugar de sobra: el catálogo se mira en un teléfono.
- **Movimiento diseñado (A-033).** La fuente es una descripción de material y no trae movimiento. Se diseñó uno coherente con el look ("un vidrio se desliza y se asienta: nada rebota y nada gira"): resortes por tipo de elemento (`medio` en caja/tarjeta, `seco` en píldora, `pesado` en texto tras máscara, `{respuesta: 0.3, amortiguacion: 0.6}` en pictograma), opacidad en dos cuadros, escalonado de 0,18 s, reposo a 1,015, salida `y −60` + `power2.in` 0,30 s desde `fin − 0,35 s`. El pictograma es lo único que entra torcido (6°) y se endereza.
- **Capa oscura al 62 %.** Es lo que da el contraste de la tinta sobre un video cualquiera; el velo claro (22 %) va encima como reflejo. El `DESIGN.md` lo decía al 34 % en dos lugares (contradiciendo su propia tabla de §2): quedó en 62 % en los cuatro, que es el valor del kit.
- **Sin rotaciones.** El look no gira nada (a diferencia de los stickers): todo termina en 0° y alineado. La única pieza dibujada a mano es la línea que conecta (trazo de 10–14 px, en cian).
- **Alcance.** El estilo define solo el look. Qué gráfico lleva cada idea de un video no es parte del estilo (`_sistema/graficos/DECIDIR.md`). Tampoco lleva sonido.

## Problemas y cómo se resolvieron

- **`DESIGN.md` se contradecía.** La regla de §2 y el "bloque típico" de §4 decían capa oscura al 34 % y la tabla de §2 al 62 % (el valor del kit); el ancho de tarjeta decía 300–440 px y una serie de tres en la zona segura da 295. Se corrigieron los tres renglones para que el documento y `kit/base.css` digan lo mismo.
- **`lint` con 4 `missing_or_empty_sub_composition`.** El `index.html` referenciaba `e2`…`e5` antes de que existieran. Se escribieron los cinco y el `lint` quedó en 0 errores y 0 avisos. Por eso los cinco se escribieron antes de mirar el primero, contra lo que pide G02 paso 3 ("uno, mirarlo, y seguir"): se compensó mirando la hoja de cada ejemplo antes de aprobarlo.
- **El catálogo de pictogramas no lleva el prefijo `i-`.** La verificación de los ocho nombres dio "FALTA" porque se buscaba `^i-<nombre>`; el formato es `nombre | categorías | etiquetas` y el prefijo vive solo en el `id` del SVG. Buscando `^<nombre> \|` están los ocho (`pencil-simple`, `video-camera`, `upload-simple`, `package`, `robot`, `users-three`, `chart-line`, `arrow-right`).
- **`e1` se salía del tope de contenido.** La caja iba de 65 a 1015 (950 px, 862 de contenido) y §6 topea el contenido en 835. Pasó a `left/right: 110px`.
- **`e1` se leía chico.** Etiqueta 44 y texto 56 px en las dos filas de la comparación. Se subieron a 52 y 72 (los topes de rango de §3) y se volvió a mirar la hoja.
- **`franjas.py` marcó las dos auroras de `e3`.** 23,8 % y 20,8 % del lienzo en blanco contra un tope del 15 %: una mancha de fondo suelta se mide como bloque medio vacío. Se sacaron las dos (con sus `tweens`); §6 ya decía que el caso de piezas flotantes no necesita aurora, así que no hubo que cambiar el diseño.
- **`e4` tenía un alto fijo.** `.e4-item { height: 272px }` — §8 lo prohíbe para un bloque de texto (y la regla 14 del motor lo mide). Se sacó el alto: sale del contenido (36 + 200 + 36 = 272).
- **`e5` tenía un selector que no existía.** El JS buscaba `#e5-mascara` y el `span` solo tenía clase: el título no entraba nunca. Quedó `.k-mascara .k-titulo`.
- **`check` marcó `container_overflow` en `span.k-titulo`.** Severidad `info` (26,40 s): el texto se sale de su máscara 13,18 px arriba y 12,57 abajo. Causa: la caja de un `span` en línea es el cuadro entero de la fuente (132,81 px) y la máscara mide su renglón (107,05 px); el render no tiene nada cortado (medido en el cuadro). `data-layout-allow-overflow` no se puede usar (`revisar_kit.py` lo rechaza, y `_sistema/hyperframes/CONTEXT.md` lo prohíbe para este caso). Se agregó al kit la pieza **`.k-mascara`** —`overflow: hidden` y, adentro, el texto en bloque—, que es lo que §7 ya pedía de palabra: la caja del texto pasa a ser la de su renglón, el render queda idéntico y el hallazgo desaparece sin taparlo. `e5` la usa y §7 la nombra.
- **`index.motion.json` pedía `#e3-g2`, que no existe.** `e3` tiene `#e3-g1` (la caja) y `#e3-g3` (el riel); el golpe del medio es `#e3-numero`. El `check` lo dijo con `motion_selector_missing`.
- **`e2` quedaba con 198 px de contenido.** Tres tarjetas de 270 px no dejan lugar para el pictograma mínimo de 200. Quedaron de 295 px con 32 px de separación (la receta de §6) y rótulos de hasta seis letras: con una píldora ("PUBLICAR") la caja de contenido de 223 px se desborda.
- **`fondo.ps1` no acepta `-Comando` y `-Esperar` juntos** (responde con su `USO`). Se lanza el trabajo en una llamada y se espera con `-Esperar <segundos>` en la siguiente.

## Medido

- Fuente: una descripción de material, sin colores, tipografías ni movimiento. 9 roles de color propios (`DESIGN.md` §2), radios 999 / 64 / 48 / 28, bordes de 2 y 3 px, `blur(40px) saturate(150%)`.
- Kit: `base.css` 10.211 B; 2 fuentes libres (Manrope-wght 164.700 B, Inter-wght 876.576 B) con su OFL; `gsap.min.js` 72.927 B y `resortes.js` 4.800 B de `_sistema/hyperframes/`.
- Ejemplos: 5 gráficos de 5 s en una línea de 27 s (arranques 0 / 5,5 / 11 / 16,5 / 22, con 0,5 s entre uno y otro).
- `lint`: 0 errores, 0 avisos. `revisar_kit.py`: `OK 6 archivos: usan 0 variables y 10 clases del kit, 8 pictogramas`.
- `check --json --at 4.4,9.9,15.4,20.9,26.4`: `"ok": true`, 0 hallazgos en `lint`, `runtime`, `layout` (5 muestras), `motion` (300 muestras) y `contrast`; 65 s. `revisar_kit.py --check`: `OK`. `franjas.py`: `OK 5 gráficos: ningún bloque medio vacío` (el bloque más vacío, `#e5-g1`, 7,8 % contra un tope del 15 %).
- Render: `capa.webm` 4.674.638 B (4,5 MB), 27,0 s, 1 m 56,1 s (captura 1 m 3,6 s + encode 47,5 s), Chrome sin pantalla con GPU por hardware.
- Catálogo: `catalogo.mp4` 1.445.667 B (sobre `0x2b2b2b`, x264 crf 18, sin audio), `hoja.jpg` 134.739 B (15 cuadros, 5 × 3). La hoja se miró contra `REVISAR.md` y contra `DESIGN.md` §1: se reconocen el vidrio, el borde fino claro, el filo de luz de arriba y el color solo en las manchas de atrás.
- `movimiento.py ... --rapidos 6`: 810 cuadros, 27 eventos, `quieto máximo 1,0 s`. Las seis `tira_rapido_<n>.jpg` miradas contra §7 y `REVISAR.md` 13 y 15: ninguna entrada es solo opacidad (la caja crece y se asienta, el texto sube tras la máscara, el pictograma entra torcido y se endereza, el riel se llena, la pila se apila, el número cuenta), la salida sube antes de apagarse en dos cuadros, y lo que se queda tiene el reposo a 1,015.

## Lo que quedó en disco y no se borró (A-020)

- `catalogo/cuadros-e1` … `cuadros-e5`: las hojas de control de cada ejemplo (`snapshot` de G02 paso 3).
- `catalogo/check.json` (el JSON del `check`, como pide el paso 4), `render.log` (paso 5) y `movimiento.log`.
- `catalogo/movimiento/`: las seis tiras de cuadros seguidos y `metricas.json`.
- `catalogo/c01.png` … `c15.png`: los cuadros sueltos que arman `hoja.jpg`.
- `ejemplos/estilo/`: la copia del kit que pide G02 paso 2. Al agregar `.k-mascara` al kit se copió otra vez `base.css` archivo por archivo (no con `Copy-Item <carpeta> <carpeta> -Recurse`, que con el destino ya creado mete la carpeta adentro; ver `stickers-pastel`).
- Las hojas temporales de la verificación del texto tras la máscara quedaron en la carpeta temporal del sistema, no acá.

## Respuesta de Pablo en la parada de G02

No la hubo: crear un estilo no tiene parada (A-027). El estilo queda aprobado por el chequeo de G02 y Pablo lo ve en la parada de B05 (en "Mirar", `catalogo/hoja.jpg`) y en el candidato de B11; si quiere otra cosa, lo cambia con `etapas/U02_actualizar-graficos/CONTEXT.md`.
