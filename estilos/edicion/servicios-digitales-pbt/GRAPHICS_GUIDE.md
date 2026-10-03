# GRAPHICS_GUIDE — Servicios Digitales PBT

Qué componente usa cada función editorial de este estilo, cuándo sí y cuándo no, con qué parámetros y cómo se relaciona con la voz, las frases clave y los efectos (v2 §36.1, §39). Lo usa el bloque B al planear y montar los gráficos. La regla de cada función está en `EDITING_STYLE.md` §3; qué hace y qué recibe cada componente, en `_sistema/remotion/COMPONENTES.md`. Tamaños, colores y tiempos salen de `style-system.json`: aquí no se repiten salvo para explicar.

## Reglas para todos los gráficos

- Entrada: ~0,1 s antes del inicio de la primera palabra de la idea que muestra (tiempos de palabra de la transcripción del raw). Los ítems que se nombran uno por uno entran cada uno con su palabra.
- Salida: los gráficos a pantalla completa y los paneles salen con corte seco a la imagen siguiente; los textos encima de la persona (frase clave, contador, rótulo, tarjeta) se apagan en 2 cuadros con desenfoque. Después de un gráfico, captura o b-roll siempre se vuelve a la persona.
- Tratamiento "tarjetas" (`tratamiento_graficos`; opción B del lienzo de Claude Design "Gráficos PBT — propuestas", elegida por Pablo en B11 el 2026-10-01, porque la letra delgada y el naranja sobre el video no se leían): ningún texto va en color de acento sobre el video ni en letra delgada. Todo texto encima de la persona va en una píldora (`fondo_oscuro`, letra blanca: el contexto) o en una tarjeta sólida (`fondo_claro`, letra `texto_sobre_claro`, borde y sombra dura `fondo_oscuro`, giro leve). El énfasis es el FONDO de la tarjeta que lleva la idea (`acento_principal` con letra `texto_sobre_acento`): una sola por pantalla. Lo descartado (el ANTES) va apagado (`tono` "apagado": gris, borde punteado, sin sombra).
- Paneles y lienzos sobre fondo claro (`panel.fondo` = `fondo_claro`; `Lienzo` con `fondo` "claro"); sus títulos (`MaquinaEscribir`) en `texto_sobre_claro`.
- Nada fuera de la zona segura del formato (perfil `_sistema/formatos/reel.md`).
- Legibilidad (v2 §40): ningún texto dura menos de lo que toma leerlo; lo mide el QA del bloque B. Si no alcanza, se simplifica el texto antes que alargar el plano.
- Efectos de sonido: solo con un cambio de imagen y arrancando con él (±0,05 s); nunca en un jump cut. Cuál va con cada componente está en su fila.
- Densidad del reel: un cambio cada 0,9-2,5 s. Un gráfico a pantalla completa dura 2-4 s en reel (más, solo si se sigue armando con la voz: cada parte que entra cuenta como cambio).
- Saltos de la persona: cada corte de pausa o entre tramos (`cortes.json`) cae en un cambio de encuadre (`Encuadre`, alternando 1,08 ↔ 1,25 con origen abajo en el piloto; nunca dos seguidos en el mismo sentido), en un gráfico o en un panel.
- Frase clave: la línea chica corta; las fuertes van por golpes de hasta 2 líneas de hasta 2 palabras (el componente los arma solo: cada golpe se ve desde su primera palabra hasta la primera del siguiente). Para que un golpe ponga el acento en otra línea que la última, marcar la palabra con `acento`. No comparte la banda de abajo con el rótulo de enlace.

## Por función

| Función | Componentes | Cuándo sí | Cuándo no | Parámetros y posición | Voz, frase clave y efectos |
|---|---|---|---|---|---|
| HOOK | `EntradaDesenfoque` (cuadro 0), `FraseClave`, `Contador` si se dice una cifra | Siempre en el primer cuadro del reel | — | Frase: banda y 880-1250, anclada abajo; contador: centro y 820 | Cada palabra de la frase entra con su palabra dicha. Ping al aparecer la frase; drop con retumbo una vez, en la palabra fuerte del gancho |
| PRUEBA (cifras, autoridad) | `Contador` (+ captura o b-roll a pantalla completa detrás, si existe) | Cada cifra dicha que sostiene la idea | Cifras de relleno o que el raw no dice; cifras sin fuente (C-9: se marcan en B05) | `valor` = la cifra dicha; `prefijo`/`sufijo` según se diga ("$", " M"); `etiqueta` = qué mide, en una o dos palabras | El conteo arranca con la palabra de la cifra. Si una `FraseClave` ya nombra la cifra, el contador va sin `etiqueta` (no se repite lo mismo dos veces). Tics seguidos mientras cuenta; golpe grave en el corte a la captura |
| PROMESA / loop abierto | `FraseClave` | La frase que abre el loop | — | La línea que abre el loop va en `fuerte` | Ping al aparecer la línea fuerte |
| CONTEXTO, PROBLEMA, PUNTO | `Lienzo` claro + partes que se arman en orden: `MaquinaEscribir` (títulos y rótulos), `Pop` (círculos, íconos), `Escalonado` (partes rápidas); "número uno" = `MaquinaEscribir` con el número | Cuando la idea se entiende mejor dibujada que dicha (un marco, una relación, un antes/después) | Ideas que ya se entienden con la persona y una frase clave; más de un gráfico a pantalla completa seguido sin volver a la persona | Contenido centrado en y 500-1100; títulos en `titulos` `texto_sobre_claro`; secundarios en tarjetas | Cada parte entra con la palabra que la nombra. Golpe grave al entrar el `Lienzo`. Sin frase clave encima: el texto lo pone el gráfico |
| Marco de dos opuestos (antes/ahora, A/B) | `DosColumnas`, cada columna con `Lista` o `Flujo` | La idea es una comparación de dos lados | Más de dos lados (usar `Lista`) | Títulos de columna cortos (1-2 palabras); como mucho 4 pasos o 3 ítems por columna; el lado descartado con `tono` "apagado"; un solo `destacado` (el que la frase subraya) | Cada título y cada ítem entra con su palabra. Al terminar de armarse: `Marca` "x" debajo del lado descartado y, con la palabra siguiente, "check" debajo del elegido, con ping (la campanita) en el check; las dos a la misma altura (piloto: y 1165, 150 px, columnas desde y0 300) y el lienzo se queda hasta la frase siguiente para que se vean ~2 s (pedido de Pablo en B11, 2026-10-01) |
| Cadena o proceso (A → B → C) | `Lienzo` + `Flujo` | Se explica quién hace qué o en qué orden pasan las cosas | Pasos que no se nombran en voz | Como mucho 5 pasos; un solo `destacado` (el que la frase subraya) | Cada paso entra con su palabra; la flecha, con el paso de abajo |
| HISTORIA | Solo jump cuts (`Encuadre`) y alguna `FraseClave` | Tramos narrativos | Gráficos, contadores, efectos | Jump cut 100 % ↔ 115-125 %, nunca dos seguidos en el mismo sentido | Sin efectos |
| DEMOSTRACION | `DisenoPanel` con capturas o filas que entran con `Escalonado`; `Brillo` sobre la fila de la que se habla | Hay datos o material real que mostrar (capturas, resultados, una herramienta) | Material inventado o de relleno | Panel y 270-960, persona debajo | Las filas se arman al entrar el panel; el `Brillo` arranca con la palabra que nombra la fila. Golpe grave al entrar el panel |
| CONTRASTE / negación | `Marca` "x" sobre lo que se descarta; "flecha_abajo" (`negativo`) / "flecha_arriba" (`positivo`) | Se niega o se descarta algo que ya está en pantalla | Si lo descartado no está en pantalla, primero hay que mostrarlo (por ejemplo, la palabra en una `FraseClave`) | Encima del elemento; `tamano_px` ≈ el ancho de lo que tacha (en tarjetas la marca lleva contorno oscuro: se ve sobre la tarjeta naranja) | La marca entra con la palabra de la negación ("no", "nunca", "deja de") |
| REVELACION / concepto con nombre | `TarjetaTitulo` (o `Lienzo` + `MaquinaEscribir` con el nombre en grande) | Se nombra un concepto, método o recurso propio | Nombres de terceros que no se van a volver a usar | Reel: tarjeta en fila arriba de los ojos (`tarjeta.centro_y`); el nombre en grande, `titulos` `acento_principal` | Entra con la palabra del nombre; golpe grave (entrada de gráfico) |
| CTA | `RotuloEnlace` (`con_logo` en el último CTA del reel) | Se dice adónde ir o qué hacer | Más de un rótulo a la vez | Centro y 1150; el logo en una píldora y el sitio en una tarjeta naranja | La píldora entra con la palabra que nombra el destino y la tarjeta un instante después. Whoosh al volver a la persona |
| PASOS | `DisenoPanel` + `Lista` (reel: arriba; la persona debajo) | Se enumeran pasos, viñetas, costos o requisitos | Un solo ítem (usar `FraseClave`) | `items` anclados a la palabra que nombra cada renglón, cada uno con `icono` si hay uno que diga lo mismo (charla, reloj, billete, ciclo, codigo, persona, check, x); en tarjetas los `*asteriscos*` no pintan nada: el renglón que se está diciendo va en acento; `persona_ojos_y` del panel = los ojos medidos en B03, con el encuadre en 1,0 durante el panel | Cada renglón con su palabra dicha. Golpe grave al entrar el panel; sin efectos por renglón |
| PAYOFF | `FraseClave`, una por golpe | Remate final en frases paralelas | — | Cada golpe es una frase clave nueva | Cada golpe con su palabra; ping en cada golpe (cada uno es una frase clave) |
| Cierre | `FundidoNegro` | Fin de todo video | — | Últimos `fundido_final.s` | Sonido de cierre con el fundido |
| Entrada a un bloque grande de gráficos | `TransicionLuz` | Como máximo una por reel, para entrar al bloque de gráficos principal | Entre planos de la persona; más de una por reel | Centrada en el corte | Golpe grave en el corte |
| Énfasis en la persona | `ZoomEnfasis` | La frase más fuerte o cuando muestra un objeto; como máximo uno por reel | En jump cuts o junto a un gráfico; encima de un encuadre ya cerrado (las escalas se multiplican) | Desde la palabra fuerte hasta el corte siguiente; `origen_y` en los ojos (≈0,4) | Sin efecto propio |

## Excepciones

- El foley real de la escena se conserva aunque coincida con un gráfico.
- El b-roll grabado en mano conserva su movimiento; las capturas llevan deriva lenta (zoom o paneo suave) mientras están en pantalla.
- Aviso legal chico (`texto`, blanco, abajo al centro dentro de la zona segura) solo si el tema lo pide.

## Lo que el estilo usa y todavía no tiene componente

Se construye con un slice cuando el primer video lo necesite (v2 §43: se reutiliza lo que hay antes de crear algo nuevo):

- Documento en perspectiva (3D) que la cámara recorre, para mostrar un recurso completo [321-348 s del referente].
- Persona recortada delante de un muro de capturas (quitar el fondo) [33-38,6 s].
- `Contador` y `TarjetaTitulo` todavía no tienen el tratamiento "tarjetas": se dibujan como antes (letra sobre el video). La primera vez que un video los use con este estilo, slice para pasarlos a tarjetas (como S-041 a S-043) antes de renderizar.
- Íconos: hay 8 propios de trazo en `_sistema/remotion/src/componentes/graficos/iconos.tsx` (S-042); si un video necesita otro, se agrega ahí (dibujo propio, 24 × 24).
