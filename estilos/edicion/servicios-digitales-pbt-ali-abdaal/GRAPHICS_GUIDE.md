# GRAPHICS_GUIDE — Servicios Digitales PBT Ali Abdaal

Qué componente usa cada función editorial de este estilo, cuándo sí y cuándo no, con qué parámetros y cómo se relaciona con la voz, las frases clave y los efectos (v2 §36.1, §39). Lo usa el bloque B al planear y montar los gráficos. La regla de cada función está en `EDITING_STYLE.md` §3; qué hace y qué recibe cada componente, en `_sistema/remotion/COMPONENTES.md`. Tamaños, colores y tiempos salen de `style-system.json`: aquí no se repiten salvo para explicar.

## Reglas para todos los gráficos

- Entrada: ~0,1 s antes del inicio de la primera palabra de la idea que muestra (tiempos de palabra de la transcripción del raw). Las tarjetas de una lista entran cada una con su palabra.
- Salida: las capturas y los lienzos salen con corte seco a la imagen siguiente; los textos encima de la persona (tarjetas, rótulos) se apagan en 2 cuadros con desenfoque. Después de un gráfico o una captura siempre se vuelve a la persona.
- Tratamiento "tarjetas" (`tratamiento_graficos`; decisión de Pablo en A07/A-021: la misma letra gruesa y legible del estilo "Servicios Digitales PBT"). Ningún texto va suelto en color de acento ni en letra delgada sobre el video: todo va en tarjeta sólida con borde y sombra dura. El énfasis es el FONDO de la tarjeta que lleva la idea (`acento_principal` con letra `texto_sobre_acento`): una sola por pantalla. Lo descartado o lo que todavía no llega va apagado (`apagado_*`).
- Este estilo **no usa frases clave que sigan la voz**: la tarjeta de una línea aparece en ideas clave y se queda, no se descompone palabra por palabra. Tampoco usa contador, brillo, máquina de escribir, `ZoomEnfasis` ni `TransicionLuz` (EDITING_STYLE §6, §7, §17).
- Nada fuera de la zona segura del formato (perfil `_sistema/formatos/reel.md`).
- Legibilidad (v2 §40): ningún texto dura menos de lo que toma leerlo; lo mide el QA del bloque B. Si no alcanza, se simplifica el texto antes que alargar el plano.
- Efectos de sonido (EDITING_STYLE §9): casi ninguno. Solo `golpe_grave` al entrar la tarjeta a pantalla completa y `whoosh` al entrar el rótulo de enlace. Nunca en los cortes.
- Densidad del reel: un rótulo o una tarjeta nueva cada 4-8 s; el corte de la persona sigue siendo escaso (el estilo es de ritmo lento, EDITING_STYLE §2).
- Saltos de la persona: **no hay**. Este estilo no reencuadra ni hace jump cut de encuadre (`animacion.jump_cut` con escala 1,0); los cortes de pausa del `cortes.json` caen en el cambio de rótulo, no en un zoom.
- Lista de pasos: las tarjetas se acumulan y ninguna sale hasta el final del tramo; la del paso en curso va en acento y las anteriores quedan en `fondo_oscuro` con letra blanca. El componente `Lista` con tarjetas ya lo hace (la última dicha va en acento).

## Por función

| Función | Componentes | Cuándo sí | Cuándo no | Parámetros y posición | Voz, frase clave y efectos |
|---|---|---|---|---|---|
| HOOK | `Lista` con tarjetas (hoy vertical) y `EntradaDesenfoque` (cuadro 0); `FraseClave` con tratamiento tarjetas para la promesa | Siempre en el primer cuadro del reel | — | Las palabras clave del tema, una tarjeta por palabra, entrando de a una; en reel, dentro de la zona segura arriba (y 270-560) | Cada píldora entra con su palabra dicha. Sin efectos (EDITING_STYLE §9) |
| CONTEXTO / PRUEBA (autoridad) | Ninguno: la persona sola | El referente no pone nada en pantalla acá | Gráficos de relleno | — | Sin efectos |
| PROBLEMA | Ninguno, o `Lista` con tarjetas si el problema se enumera | El problema es una enumeración que se puede mostrar | Ideas que se entienden con la persona sola (el referente las deja sin gráfico) | Cada ítem entra escalonado con su palabra | Sin efectos por renglón |
| PROMESA / loop abierto | `Lista` con tarjetas (la lista de pasos del proceso, acumulativa) | Se nombra un proceso con nombre propio (unas letras o unos pasos que después se desarrollan) | Procesos que no se van a repetir | Arriba dentro de la zona segura; una tarjeta por paso, la del paso en curso en acento | Cada tarjeta entra con la palabra del paso |
| PUNTO (paso numerado) | `Lista` con tarjetas (`Lista` vertical, números en círculo, escalera) + `FraseClave` en tarjeta para el resumen del paso | Siempre que el tramo sea un paso del proceso | Pasos de una sola idea (usar la tarjeta de una línea) | La lista arriba, el resumen del paso abajo en la banda de frase clave | Cada renglón con su palabra; resumen con la palabra del paso. Sin efectos por renglón |
| ERROR PROPIO / CONTRASTE | `FraseClave` en tarjeta para la frase mala + captura a pantalla completa del ejemplo | El ejemplo malo está en una pantalla | — | Captura a pantalla completa; la frase en tarjeta | La captura entra con la palabra que la nombra. Sin efectos (a diferencia del estilo PBT, acá no hay golpe grave) |
| DEMOSTRACIÓN con captura | Captura a pantalla completa (capa `OffthreadVideo` o imagen dentro de un `Lienzo` claro) | Se nombra una app, una web o una lista concreta | Material inventado o de relleno | A pantalla completa, dentro de la zona segura; corte seco de entrada y salida | Entra con la palabra que la nombra; sale al terminar la idea |
| DESAFÍO / tarea | `Lienzo` oscuro + dos textos (`Escalonado` o `FraseClave` en tarjeta) | La instrucción final del video | Más de una vez por reel | Título arriba en `titulos` `acento_principal`, cuerpo centrado en `texto` blanco; márgenes 100 px | `golpe_grave` al entrar el lienzo. Dura lo que toma leer la instrucción |
| PAYOFF / recapitulación | `Lista` con tarjetas (la misma lista de pasos) y la persona | El video cierra repitiendo el proceso | — | La lista se queda; la persona vuelve a pantalla completa | Sin efectos |
| CTA | `RotuloEnlace` (`con_logo` en el último CTA del reel) | Se dice adónde ir o qué hacer | Más de un rótulo a la vez | Centro y 1150; el logo en una píldora y el sitio en una tarjeta naranja | La píldora entra con la palabra que nombra el destino y la tarjeta un instante después. `whoosh` al volver a la persona |
| Cierre | `FundidoNegro` | Fin de todo video | — | Últimos `fundido_final.s` (el referente corta a negro; el fundido es mínimo) | Sin sonido de cierre (EDITING_STYLE §9) |
| Énfasis en la persona | Ninguno | — | — | — | Este estilo no usa `ZoomEnfasis` (EDITING_STYLE §17) |

## Excepciones

- El CTA rompe el ritmo del estilo a propósito (EDITING_STYLE §19): es lo único que puede ser denso, como en el referente [bloque del patrocinador, 3,1 s por cambio].
- En reel el gancho se comprime a 3-4 s: la misma gramática, con la primera tarjeta desde el cuadro 1.
- No hay foley ni b-roll grabado que conservar: el referente no los usa.

## Lo que el estilo usa y todavía no tiene componente

No está construido (v2 §43: se reutiliza lo que hay antes de crear algo nuevo). Dentro de un pedido de edición no se programa nada (modo de ejecución de CLAUDE.md, A-020): se usa el componente más cercano y se anota acá.

- **Fila horizontal de píldoras** (el gancho del referente): hoy el componente más cercano es `Lista` con tarjetas, que arma la columna vertical. La fila horizontal no está construida.
- **Tarjeta a pantalla completa con dos niveles** (título + cuerpo, como "ACTIONABLE TASK" / "WRITE DOWN EVERYTHING..."): hoy se arma con `Lienzo` oscuro y un `Escalonado` de dos textos; no hay componente propio.
- `Contador` y `TarjetaTitulo` todavía no tienen el tratamiento "tarjetas" (vienen del estilo PBT): este estilo no los usa, así que no hace falta hasta que un video los pida.
- **Capturas a pantalla completa**: no hay componente; se montan como una capa de imagen o video dentro de la composición `Montaje` (capa `OffthreadVideo` o `Img` en un `Lienzo` claro).
