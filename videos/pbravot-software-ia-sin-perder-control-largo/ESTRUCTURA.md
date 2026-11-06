# ESTRUCTURA — pbravot-software-ia-sin-perder-control-largo

Formato largo 16:9. Estilo de edicion `alex-hormozi`, graficos `3d-estilizado`, sin marca ni logo, sin musica (el estilo no lleva).
Material: una toma continua de 634 s, una camara. El guion se dijo con otras palabras pero en su orden; las 10 ideas del guion estan todas.

## Duracion

| | Habla sin pausas largas (pausas a 0,15 s) | Con la velocidad del estilo (x1,15, tope de `montaje`) |
|---|---|---|
| Opcion 1 (recomendada) | 408 s, 1260 palabras, 92 filas | ~5:55 |
| Opcion 2 (corta) | 368 s, 1136 palabras, 80 filas | ~5:20 |

Pablo habla a 3,1 palabras/s; el estilo pide 3,8 y acelera hasta x1,15 con el tono intacto (A-041). El guion estimaba 8-10 min; lo dicho es mas corto.

## Opcion 1 (recomendada): todo el guion en su orden, sin tomas fallidas

| # | Funcion | Unidades (raw) | Que se dice |
|---|---|---|---|
| 1 | HOOK | u1-u5 (5,75-38,79 s) | Le pides una app a la IA, te muestra algo bonito, pero nunca le dijiste que necesitabas: es como pedir una casa sin planos ni revisar el trabajo. |
| 2 | PRUEBA | u6-u7 (39,73-53,40 s) | "Yo no lo hago asi": el metodo PBRAVOT, en software en produccion en empresas. |
| 3 | PROMESA / loop | u9, u10 desde "quedate" (55,42-70,82 s) | Que vas a ver hoy; la regla del final que evita que un cambio chico se vuelva enorme. |
| 4 | CONTEXTO | u11-u17 (72,43-102,70 s) | El ejemplo inventado: app para registrar pedidos (cliente, producto, cantidad). |
| 5 | PUNTO 1 | u18-u19, u22-u32 (105,60-115,45 y 157,09-215,34 s) | Tu decides que se construye: la pregunta "¿se puede editar un pedido?" es de negocio; tu eres el Product Owner; las preguntas pendientes se marcan. |
| 6 | PUNTO 2 / PASOS | u33-u40, u42-u53 (216,18-249,08 y 259,91-308,44 s) | Tres roles: Product Owner, Director Tecnico, Programador (Claude Code); la casa: tu, el arquitecto, el equipo de construccion. |
| 7 | PUNTO 3 | u55-u65 (321,77-411,79 s) | Partes chicas: el slice (rebanada), maximo 200 lineas; no se le pide a la IA cambiar medio sistema; al final, la lista exacta de cambios. |
| 8 | PASOS A-D | u66-u78, u79 hasta "funciona," y u80-u83 (413,63-504,1 y 518,82-544,86 s) | El ciclo: A acordar, B como podria fallar, C construir, D comprobar + feature flag; resumen y tu decides. |
| 9 | PAYOFF (cierra el loop) | u84-u89 (546,94-577,02 s) | La regla: el programador no recibe permiso para cambiar todo el sistema de una vez; acordar, probar, construir, revisar. |
| 10 | PAYOFF / resumen | u90-u94 (578,56-610,26 s) | El mapa de PBRAVOT en una frase por rol; no escribes codigo, pero decides. |
| 11 | CTA + Cierre | u95-u97 (612,82-630,42 s) | Comenta que software te gustaria construir; proximo video: como acordar un cambio. Fundido a negro. |

Fuera: u8 ("asi que"), u20-u21 y la pausa 124-157 s (titubeos; la pregunta queda en u22), u41 y u54 (repetidas), el final de u79 (se repite en u80) y "ademas ¿no?" al final de u71.

## Opcion 2 (corta, ~5:20)

Lo mismo menos: u15 ("Esa es la idea inicial"), la analogia de la casa de la parte 2 (u45-u53, 33 s: la casa ya esta en el gancho) y u63-u64 ("esto no significa contar lineas..."). Se pierde el refuerzo de los roles con la casa y la aclaracion de que Pablo no cuenta lineas; gana ritmo en el desarrollo.

## Lectura en frio (opcion 1)

- Se entiende sin contexto: si; el ejemplo de los pedidos hila todo.
- Numeros y fuentes (C-9): "software en produccion en empresas que mueven un alto volumen de mercaderia" (u7) es una afirmacion personal sin respaldo en pantalla; el guion pide mantenerla solo si quieres publicarla. "200 lineas" es una regla del metodo, no un dato externo.
- Nombres: WhisperX oye "Pebrabot / PEVRABOTO / PEBRABOT" y "Cloud Code"; en pantalla va PBRAVOT y Claude Code.
- Lo dicho distinto del guion: u73 suena "segun los registros de ese cambio" (guion: "riesgos"); u74 "una prueba de flujo al final" (guion: "del flujo principal"). Si en la escucha se confirma, el grafico dice "riesgos" y "flujo principal".
- Los rotulos "Paso A/B/C/D" no se dicen: los pone el grafico del ciclo, cada uno en la primera frase de su paso (u67, u71, u74 "y ahora si", u78).
- Repeticiones utiles: la casa aparece dos veces (gancho y roles) y "partes pequenas" varias; en la opcion 1 se dejan como refuerzo.
- Frase larga: u32 (16 s) se deja entera: cierra la parte 1.
- Transiciones: cada parte abre con su frase ("Primero, una idea importante", "ahora viene la segunda parte", "¿y como evitamos...?", "Ahora, recorramos el ciclo"): ahi van los cambios de bloque.
- CTA: hablado al final (u95). No hay CTA intermedio.

## Graficos previstos (que idea se apoya; la forma la decide B10b)

- HOOK: frase clave "Hazme una app"; la casa con piezas que no se pidieron; densidad de arranque (un cambio cada ~1 s), `drop` en "nunca le dijiste exactamente que necesitabas".
- PRUEBA/PROMESA: frase clave PBRAVOT; los tres roles "Decides -> Dirige -> Ejecuta"; loop abierto de la regla con `ping`.
- CONTEXTO: tarjeta "Registrar pedidos" con cliente / producto / cantidad y el rotulo "Ejemplo ilustrativo".
- PUNTO 1: la pregunta "¿Se puede editar?" Si/No y "esta decision es del Product Owner"; pregunta pendiente marcada.
- PUNTO 2: tres tarjetas de rol que entran con la voz y quedan; la casa: tu -> arquitecto -> equipo.
- PUNTO 3: lista larga que se parte en tarjetas y queda solo "Guardar un pedido"; contador "200 lineas".
- PASOS A-D: barra A -> B -> C -> D -> Cierre que avanza con cada paso; contrato con boton "Aprobar"; tres riesgos (cantidad vacia, guardar dos veces, no se puede guardar); interruptor feature flag apagado -> revision -> disponible.
- PAYOFF: "Acordar -> Probar -> Construir -> Revisar" en golpes y X sobre "Cambiar todo de una vez".
- CTA: texto grande "¿Que software te gustaria construir?"; fundido a negro con `cierre`.
- Sin b-roll ni capturas (el material no trae); un solo plano: los cambios de imagen fuera de los graficos son jump cuts 100 % <-> 115-125 %.