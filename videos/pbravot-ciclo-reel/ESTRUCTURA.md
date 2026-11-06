# ESTRUCTURA — pbravot-ciclo-reel

Reel 9:16, "El ciclo A-B-C-D". Edición `reels-modernos-2026`, gráficos `infografia-pizarra`, sin marca ni logo. Sin música: el estilo la pide pero `sonidos/musica/pistas.json` está vacío.

## Opción 1 (recomendada): ~66 s

| # | Función | Unidades (raw) | Qué se dice |
|---|---|---|---|
| 1 | HOOK | u1 (413.63-416.78 s) | Ahora, recorramos el ciclo con nuestro pedido de ejemplo. |
| 2 | DEMOSTRACION | u2 (420.28-426.22 s) | Escribimos que debe hacer un slice, por ejemplo, guardar un pedido con cliente y producto y cantidad. |
| 3 | DEMOSTRACION | u4 (434.16-436.40 s) | Y antes de seguir, tú apruebas el plan. |
| 4 | DEMOSTRACION | u6 (447.43-452.95 s) | no preguntamos solamente qué debería hacer sino que preguntamos qué cosa podría salir mal |
| 5 | DEMOSTRACION | u7 (454.99-463.80 s) | qué pasa si dejamos una cantidad vacía por ejemplo o qué pasa si alguien intenta guardar dos veces o qué pasaría si el sistema no puede guardar el pedido |
| 6 | DEMOSTRACION | u8 (465.00-470.61 s) | entonces según los registros de ese cambio se preparan pruebas para intentar encontrar todos esos problemas |
| 7 | DEMOSTRACION | u9 (471.41-475.35 s) | siempre se incluye una prueba de flujo al final y ahora sí |
| 8 | DEMOSTRACION | u10,u11 (476.51-481.84 s) | El programador escribe el código necesario para llevar a la realidad ese slice. |
| 9 | DEMOSTRACION | u12 (482.86-485.77 s) | No debería agregar funciones que no estaban en el plan. |
| 10 | DEMOSTRACION | u13 (495.50-500.53 s) | Después se ejecutan los comandos apropiados para ese proyecto, se revisan los resultados y |
| 11 | CONTRASTE | u14 (501.51-504.45 s) | no basta con que alguien diga ya listo funciona |
| 12 | REVELACION | u15 (518.82-524.78 s) | Y además, una función nueva puede quedar apagada mediante un interruptor llamado feature flag. |
| 13 | REVELACION | u16 (525.52-533.04 s) | En palabra simple, el código está preparado, pero la función no se activa hasta que tú la revises y la apruebes. |
| 14 | PAYOFF | u17 (534.34-540.52 s) | Entonces, al final, recibes un resumen, qué cosa cambió, qué pruebas hicieron y qué cosa falta por hacer. |
| 15 | CTA | u18 (541.30-544.86 s) | Y entonces decides si lo ajustas o si lo apruebas. |

Fuera: u3 (qué partes existentes cambian), u5 (si algo está mal se corrige), "además ¿no?" al final de u6, el final de u14 (se repite en u15), u19 (cola).

## Opción 2
Sin u8-u9 (las pruebas): ~58 s; el paso B queda solo con las preguntas.

## Lectura en frío
Los rótulos "Paso A/B/C/D" no se dicen: los pone el gráfico. u8 suena "según los registros de ese cambio" (el guion dice "riesgos"): el subtítulo escribe lo que se oye. u9 dice "una prueba de flujo al final" (guion: "del flujo principal").
Subtítulos continuos (EDITING_STYLE §5): todo lo dicho va escrito, palabra por palabra.

## Gráficos previstos (la forma la decide B10b)
Riel A → B → C → D que avanza con cada paso. A: contrato "Guardar un pedido" + "Aprobar". B: "¿Qué podría salir mal?" y tres riesgos. C: "nada fuera del plan". D: "listo, funciona" tachado; interruptor feature flag apagado → encendido. PAYOFF: resumen (qué cambió / pruebas / qué falta) y Ajustar / Aprobar.
