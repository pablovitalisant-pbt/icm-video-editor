# Componentes Remotion (fábrica, sirven a cualquier estilo)

Desde el 2026-10-03 (A-023) el agente editor usa de aquí solo `Montaje` (el video de la persona: encuadre, zoom, paneles, luz, fundido, con `solo_persona`). Los gráficos de un video ya no son estos componentes: cada uno se escribe para su idea con HyperFrames (`etapas/B10b_graficos/CONTEXT.md`). Los componentes de gráficos (FraseClave, Contador, Lista, Flujo, DosColumnas, tarjetas...) quedan para reproducir los dos primeros videos y para los tests; no se borran.

Cada componente recibe `estilo` (el contenido de `estilos/edicion/<slug>/style-system.json`) y saca de ahí colores, tamaños y tiempos: ningún valor de un estilo va escrito en el código. Qué componente usa cada función editorial, cuándo y con qué parámetros lo dice el `GRAPHICS_GUIDE.md` de cada estilo; aquí está qué hace cada uno y qué recibe.

Los tiempos (`*_s`) son segundos desde el inicio de la composición donde se usa el componente; antes de su tiempo de entrada no se ve nada. Por ahora solo hay formato `reel` (A-013; el largo se agrega cuando haya perfil).

Para mirar uno: `npx remotion still <Demo> out/x.png --frame=N --props=props/<demo>.json --public-dir ../../marcas/servicios-digitales-pbt` desde `_sistema/remotion` (las fuentes, el logo y la foto son archivos del estilo). Las fuentes las carga cada composición una vez con `usarFuentes(estilo)` (cada archivo con su `tipografias.<rol>.rango_peso`; si falta, el render falla nombrando la tipografía); los componentes usan `estilo.tipografias.<rol>.familia` (S-017, S-023). Dentro de un pedido de edición no se agrega ninguno (A-020).

## Tratamientos, pesos y tests (S-040, S-044)

- Tratamiento de los gráficos: `tratamiento_graficos` del estilo, "texto" (por defecto, como hasta S-038) o "tarjetas" (opción B, B11 2026-10-01: cada texto en una tarjeta sólida con borde y sombra dura, giros leves; la idea principal en una tarjeta `acento_principal` con letra `texto_sobre_acento`; lo descartado en `apagado_*`). Lógica pura en `src/logica/tarjetas.ts`: `tratamiento(estilo)`, `estiloTarjeta(estilo, formato, {acento, nivel, i})`, `estiloPildora`, `estiloApagado`; tokens en `formatos.<formato>.tarjetas`. Un token que falte tira un error que lo nombra.
- Pesos de letra: siempre de los tokens (`tipografias.titulos.peso`; `tipografias.texto.pesos` = [normal, fuerte]); ningún componente escribe un peso como número (lo vigila `test_tarjetas_base`).
- Tests: renderizan con `props_fijos(<props>, "texto" | "tarjetas")` de `tests/estilo_fijo.py`, que reemplaza la clave `estilo` por un estilo FIJO de `tests/estilos/` (`texto.json` = el estilo del piloto antes de la opción B; `tarjetas.json` = la opción B del 2026-10-01). Nunca con el estilo real: `test_fuentes.test_4` corre `props/sincronizar.py`, que pisa la clave `estilo` de todos los `props/*.json` con el estilo real. `texto.json` usa `marca/fuentes/ArchivoNarrow-wght.ttf`: no borrarlo.

## FraseClave (S-011)

- Archivo: `src/componentes/FraseClave.tsx`. Demo: `DemoFrase` (`props/demo-frase.json`). Tests: `tests/test_frase_clave.py`.
- Props: `formato` ("reel"), `chica` (lista de `{texto, inicio_s}`: línea chica de contexto, puede venir vacía), `fuerte` (lista de `{texto, inicio_s}`, al menos 1), `salida_s`.
- Hace: dos niveles; la chica en `texto` 400 `texto_sobre_oscuro` de `frase_clave.linea_chica_px`; la fuerte en `titulos` 700 MAYÚSCULAS `acento_principal` de `frase_clave.linea_fuerte_px`, como máximo `max_palabras_por_linea` por línea y `max_lineas_fuertes` líneas. Cada palabra entra con desenfoque en su lugar final en su `inicio_s` (`animacion.palabra`); la frase sale entera en `salida_s` (`animacion.salida_frase`). Todo dentro de `frase_clave.banda_y`, con la sombra de `frase_clave.sombra`; una línea que no cabe en `ancho_max` achica hasta 70 %. Si las palabras fuertes dan más de `max_lineas_fuertes` líneas, el render FALLA con un mensaje: quien arma la frase (bloque B) tiene que partirla en dos frases.
- Con tratamiento "tarjetas" (S-041; lógica pura en `src/logica/golpes.ts`): las palabras fuertes llenan líneas por ancho (hasta `max_palabras_por_linea`, contando relleno y borde de la tarjeta; una palabra sola que no cabe achica hasta 70 %) y las líneas se agrupan en golpes de `max_lineas_fuertes`: el golpe k se ve desde la primera palabra suya hasta la primera del siguiente (cambio seco); nunca falla por cantidad de líneas. Cada línea es una tarjeta (`estiloTarjeta`, giros alternados en toda la frase); el acento de cada golpe es la línea con una palabra `acento: true` o, si ninguna, la última. La línea chica es una píldora que se queda en todos los golpes. Bloque anclado abajo en `banda_y[1]`; si el golpe más alto no entra en la banda, el render falla nombrando la frase. Demo: `props/demo-frase-tarjetas.json` (el gancho del piloto). Tests: `tests/test_frase_tarjetas.py`, `tests/golpes_check.mjs`.

## Contador (S-012)

- Archivo: `src/componentes/Contador.tsx` (lógica pura en `src/logica/contador.ts`: `progreso`, `valorEn`, `formatear`). Demo: `DemoContador` (`props/demo-contador.json`). Tests: `tests/test_contador.py`, `tests/contador_check.mjs`.
- Props: `formato` ("reel"), `valor` (≥ 0), `inicio_s`, `salida_s`, opcionales `prefijo` ("$"), `sufijo` (" M"), `etiqueta`, `decimales`.
- Hace: cifra en `titulos` 700 `texto_sobre_oscuro` de `contador.cifra_px`, centrada en `contador.centro_y`; entra con desenfoque (`animacion.contador.entrada_desenfoque_s`) y cuenta de 0 a `valor` en `animacion.contador.conteo_s` con freno; separadores de `numeros` (formato del estilo). La etiqueta va debajo en `acento_principal` de `contador.etiqueta_px`. Si la cifra no cabe en el ancho de la zona segura, achica hasta 70 % (`logica/caber.ts`, S-023) y la etiqueta queda a 0,2 × el tamaño ya achicado. Sale como la frase clave (`animacion.salida_frase`).

## Primitivas de gráfico (S-013)

Archivos en `src/componentes/graficos/`; curvas y tiempos puros en `src/logica/animacion.ts` (`freno`, `avance`, `escalaAsentamiento`, `escalaPop`, `opacidadPop`, `caracteresVisibles`). Demo: `DemoGraficos` (`props/demo-graficos.json`). Tests: `tests/test_graficos.py`. Todas reciben `estilo` e `inicio_s`.

- `Lienzo` — props `fondo` ("oscuro" | "claro"), `hijos`. Fondo `fondo_oscuro` / `fondo_claro` a pantalla completa; el contenido entra a `animacion.asentamiento.escala_inicial` y baja a 1 en `asentamiento.s` con freno. Para todo gráfico a pantalla completa.
- `Pop` — props `hijos`. Escala 0 → `animacion.pop.escala_max` → 1 en `pop.s` y opacidad 0 → 1 en el primer tercio. Para círculos, íconos, marcas, tarjetas.
- `Escalonado` — props `hijos` (lista), `direccion` ("vertical" por defecto | "horizontal"). El ítem i entra en `inicio_s + i × escalonado.entre_items_s`, en `escalonado.item_s` (opacidad y 20 px hacia arriba). Para partes de un gráfico que se arman solas, rápido. Si cada ítem tiene que entrar cuando la voz lo dice, usar `Lista` (tiempos por ítem).
- `MaquinaEscribir` — props `texto`, `familia` ("titulos" | "texto"), `tamano_px`, `color` (nombre de un color del estilo). Letra por letra a `maquina_de_escribir.caracteres_por_s`; el ancho de la línea completa queda reservado (el texto no se corre); respeta peso y MAYÚSCULAS de la tipografía; si el texto completo no cabe en el ancho de la zona segura, achica hasta 70 % (S-023).
- `Brillo` — props `x`, `y`, `ancho`, `alto` (rectángulo a señalar). Franja de luz que cruza el rectángulo de izquierda a derecha en `brillo.s`, a velocidad pareja, en diagonal y con mezcla `overlay`: aclara el elemento que tiene debajo (captura, fila, tarjeta), no el fondo oscuro; no sale del rectángulo (S-023).

## Composición: DisenoPanel, TarjetaTitulo, RotuloEnlace (S-014)

Archivos en `src/componentes/`. Demo: `DemoComposicion` (`props/demo-composicion.json`), se mira con `--public-dir ../../marcas/<dueño>` (desde `_sistema/remotion`) porque usa la foto y el logo del estilo. Tests: `tests/test_composicion.py`.

- `DisenoPanel` — props `formato`, `inicio_s`, `persona` (nodo: la capa de video de la persona), `panel` (nodo, con sus propias animaciones). Hasta `inicio_s`, la persona a pantalla completa; desde ahí, corte seco a: panel arriba (y `panel.y`, márgenes `panel.margen_x`, fondo `fondo_oscuro`) y la persona debajo. El fondo del panel es `colores[panel.fondo]` si el estilo trae `panel.fondo`; si no, `fondo_oscuro` (S-040). Para DEMOSTRACION y PASOS. La persona no se achica: se baja para que sus ojos (prop `persona_ojos_y`, medida en el raw por B03; por defecto la media de `persona.ojos_y`) caigan en el medio de `panel.cara_y` (S-018). Desde `inicio_s`, el fondo oscuro cubre todo el ancho de y 0 a `panel.y[1]` (S-023).
- `TarjetaTitulo` — props `formato`, `titulo`, `subtitulo` (opcional), `foto` (opcional, archivo servido con `staticFile`), `inicio_s`, `salida_s`. Foto en círculo con borde `acento_principal`, título `titulos` MAYÚSCULAS blanco, subtítulo `texto` `acento_secundario`; entra con `Pop` y sale como la frase clave. En reel va en fila (foto a la izquierda, título y subtítulo a la derecha), centrada en x, con centro en `tarjeta.centro_y` (arriba de los ojos) y tamaños de `tarjeta`; achica los textos hasta 70 % si no cabe (S-018).
- `RotuloEnlace` — props `formato`, `texto`, `inicio_s`, `salida_s`, `con_logo`, `logo` (archivo servido con `staticFile`). Caja `acento_principal` con radio y relleno de `rotulo_enlace`, texto `texto` 700 MAYÚSCULAS blanco con espaciado; centro en `rotulo_enlace.centro_y`; la caja crece de izquierda a derecha en 0,3 s; si el texto no cabe, achica; sale como la frase clave. Con `con_logo`, el logo va arriba de la caja, entra con `Pop` en `inicio_s` y mide `rotulo_enlace.logo_ancho_px` (S-018). Con tratamiento "tarjetas" (S-040): el logo va en una píldora (`estiloPildora`) y el texto en una tarjeta de acento en la tipografía de títulos, centrada en `centro_y`; la píldora entra con `Pop` en `inicio_s` y la tarjeta `escalonado.entre_items_s` después; achica hasta 70 % si no cabe en la zona segura.

## Transiciones (S-015)

Archivos en `src/componentes/transiciones/`. Demo: `DemoTransiciones` (`props/demo-transiciones.json`). Tests: `tests/test_transiciones.py`. Los hijos van en el prop `hijos` (no como children de JSX: así no se dibuja nada y no avisa).

- `EntradaDesenfoque` — props `hijos`. Desde el cuadro 0, desenfoque de 20 px a 0 en `animacion.entrada_video.desenfoque_s`. Para el primer cuadro de todo video (HOOK). Mientras está borrosa, la capa se agranda (1 + 4 × desenfoque / ancho) para que el borde no se oscurezca (S-023).
- `TransicionLuz` — props `centro_s`, `antes`, `despues`. Corta de `antes` a `despues` en `centro_s` y encima, durante `animacion.transicion_luz.s` centrado en el corte, manchas de luz cálida (`acento_principal` y blanco, mezcla `screen`) que llegan casi a blanco en el corte. Como máximo una por reel, para entrar al bloque grande de gráficos.
- `FundidoNegro` — props `fin_s`. Negro de 0 a 1 en los últimos `animacion.fundido_final.s` antes de `fin_s`, con freno. Para el cierre de todo video.

## Persona: Encuadre y ZoomEnfasis (S-022)

Archivos en `src/componentes/persona/`. Demo: `DemoPersona` (`props/demo-persona.json`). Tests: `tests/test_persona.py`. Envuelven la capa de video de la persona (prop `hijos`).

- `Encuadre` — props `cortes` [{`desde_s`, `escala`}], `origen_y` (fracción del alto donde se ancla la escala; por defecto 0,35, los ojos en reel). En cada `desde_s` la escala cambia seca (jump cut). Antes del primer corte, escala 1. Una escala fuera de `animacion.jump_cut.escala_min`-`escala_max` hace FALLAR el render con un mensaje. Con `origen_y` 1 (anclado abajo) y escala > 1 sirve también para subir a la persona en el cuadro (encuadre base).
- `ZoomEnfasis` — props `inicio_s`, `origen_y`. Escala 1 → `animacion.zoom_enfasis.escala_final` en `zoom_enfasis.s` con freno, y se queda. Dentro de `Encuadre`, las escalas se multiplican. Como máximo uno por reel.

## Marca y Lista (S-016)

Archivos en `src/componentes/graficos/`. Demo: `DemoFuncionales` (`props/demo-funcionales.json`). Tests: `tests/test_funcionales.py`.

- `Marca` — props `tipo` ("x" | "check" | "flecha_arriba" | "flecha_abajo"), `x`, `y` (centro), `tamano_px` (por defecto 160), `inicio_s`. SVG de trazo (0,12 × tamaño, puntas redondeadas): "x" y "flecha_abajo" en `negativo`, "check" y "flecha_arriba" en `positivo`. Entra con `Pop`. Para tachar, `tamano_px` ≈ el ancho de lo que tacha. Con tratamiento "tarjetas" (S-043) cada trazo lleva un contorno `fondo_oscuro` (se dibuja primero más grueso): se distingue sobre una tarjeta naranja.
- `Lista` — props `items` [{`texto`, `aparece_s`}], `x0`, `y0`, `ancho` (950), `tamano_px` (56), `interlineado` (1,5). Viñeta cuadrada `acento_principal` + texto `texto` 400 blanco; `*palabra*` sale en `acento_principal` 700. Cada renglón entra en su `aparece_s` (opacidad y 20 px hacia arriba, `escalonado.item_s`) y se queda; un texto largo salta de línea con sangría.
- `Lista` con tratamiento "tarjetas" (S-042): cada renglón es una tarjeta (`estiloTarjeta`, nivel texto) de ancho `ancho − tarjetas.escalon_px`, en escalera (los impares corridos `escalon_px`); adentro, el número en un círculo `fondo_oscuro` de `circulo_px`, el texto en `texto` fuerte sin asteriscos y, si el ítem trae `icono`, el ícono a la derecha (`icono_px`). En cada instante va en acento la tarjeta del último ítem ya dicho. Íconos: `src/componentes/graficos/iconos.tsx` (`ICONOS`, `Icono`; charla, reloj, billete, ciclo, codigo, persona, check, x; un nombre que no existe hace fallar el render). Demo: `DemoFuncionales` con `props/demo-funcionales-tarjetas.json` (la composición lee `items`, `x0`, `y0` y `tamano_px` de los props). Tests: `tests/test_lista_tarjetas.py`.

## Flujo y DosColumnas (S-026)

Archivos en `src/componentes/graficos/`. Demo: `DemoComparacion` (`props/demo-comparacion.json`: la lámina ANTES / AHORA del piloto). Tests: `tests/test_comparacion.py`.

- `Flujo` — props `pasos` [{`texto`, `aparece_s`, `destacado`?}], `x_centro`, `y0`, `ancho`, `tamano_px` (44). Cajas con borde `acento_secundario` de 3 px y radio de `rotulo_enlace.radio_px`, texto `texto` 700 MAYÚSCULAS blanco (salta de línea si no cabe); el `destacado` va lleno de `acento_principal`. Flecha hacia abajo entre pasos, que aparece con el de abajo. Cada paso entra con `Pop`.
- `DosColumnas` — props `izquierda`, `derecha` ({`titulo`, `titulo_aparece_s`, `forma` "lista" | "flujo", `items`}), `y0` (300). Dos columnas en x 65-1015 con 40 px entre ellas y una línea `linea` al medio (hasta el pie de la zona segura) que aparece con el primer título; títulos `titulos` 700 MAYÚSCULAS `acento_principal` de 72 px con `MaquinaEscribir`; debajo, `Lista` (48 px) o `Flujo`. Lee la zona segura de `formatos.reel` (hoy el único perfil).
- Con tratamiento "tarjetas" (S-043): `Columna` y `Flujo` aceptan `tono` ("normal" | "apagado"). Títulos de columna en píldora (normal: `estiloPildora`; apagado: fondo `apagado_borde`, letra `apagado_texto`, sin giro) con el `MaquinaEscribir` adentro. Pasos: tono normal → `estiloTarjeta` sin giro; `destacado` → tarjeta de acento con giro; apagado → `estiloApagado` (borde punteado, sin sombra). Letra de títulos en MAYÚSCULAS. Flechas `fondo_oscuro` (o `apagado_borde`). Sin línea al medio. Demo: `DemoComparacion` con `props/demo-comparacion-tarjetas.json` (la composición lee `fondo` y el `tono` de cada columna de los props). Tests: `tests/test_comparacion_tarjetas.py`.

## Montaje (S-029): el video entero desde un plan

Archivo: `src/composiciones/Montaje.tsx` (tipos y validación del plan en `src/logica/plan.ts`). Demo: `props/demo-montaje.json`. Tests: `tests/test_montaje.py`. Ningún video tiene código propio: el plan (`plan.json`, lo arma `armar_plan.py`) dice todo.

- `solo_persona: true` (S-046, lo usa `qa_cara.py`): la persona igual (encuadre, zoom, desenfoque, el desplazamiento del panel, luz y fundido) sin ninguna capa ni el fondo ni el contenido de los paneles. Ausente o `false`: el render de siempre.
- Plan: `estilo`, `formato`, `video` {`archivo`, `duracion_s`} (el `corte-voz.mp4`), `audio` (null o {`archivo`}: la mezcla; con ella el video va muteado), `encuadre` {`origen_y`, `cortes` [{`desde_s`, `escala`}]}, `zoom` (null o {`inicio_s`, `hasta_s`, `origen_y`}), `paneles` [{`desde_s`, `hasta_s`, `capas`, `persona_ojos_y`?}], `capas` [{`componente`, `desde_s`, `hasta_s`, `props`}], `luz` (null o {`centro_s`}), `fundido` (null o {`fin_s`}), `entrada_desenfoque`.
- Pila: persona (`OffthreadVideo` en `Encuadre`, `ZoomEnfasis` hasta `hasta_s`, `EntradaDesenfoque`), paneles (`DisenoPanel`), capas en orden (cada una solo entre `desde_s` y `hasta_s`), luz, fundido. Tiempos absolutos (nada reinicia el reloj).
- La validación hace fallar el render nombrando la capa: componente desconocido, tiempos al revés o fuera del video, paneles que se pisan, más de un zoom o una luz.
- Render: desde `_sistema/remotion`, `npx remotion render Montaje <salida.mp4> --props=<plan.json> --public-dir <carpeta con corte-voz.mp4, mezcla.wav y copia de marcas/<dueño>/> --pixel-format yuv420p --color-space bt709` (sin `--color-space bt709` sale `yuvj420p`). 60 s de reel ≈ 2 min.
- `caja` (S-038): toda capa acepta {`x`, `y`, `ancho`, `alto`, `alinear` ("centro" | "izquierda" | "derecha"), `vertical` ("centro" | "arriba" | "abajo")} y se dibuja dentro de ese recuadro. Lo que no se posiciona solo (`MaquinaEscribir`) la necesita.
- Coordenadas: las capas sueltas y las de un `Lienzo` van en px de la composición (1080 × 1920); las de un panel, relativas al recuadro del panel (x 0 = su borde izquierdo, en x 65 de la pantalla; y 0 = su borde de arriba, en `panel.y[0]`). Vale para `caja` y para `x0`/`y0` de `Lista` y `Flujo`.
