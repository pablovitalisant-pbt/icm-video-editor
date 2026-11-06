# ESTRUCTURA — jeison-quintana-corte-reel

Reel sin voz (A-052): el texto en pantalla narra y la música es el audio. Duración objetivo del formato: 45–60 s.

Pista: `C:\Users\pablo\Downloads\Jeison Quintana\Barbershop Reel.mp3` (90 s, −14,9 LUFS). Entra en el segundo 18 de la pista (`musica_desde: 18`), donde la onda pasa de la intro a la sección fuerte y sigue parejo hasta ~80 s.

## Opción 1 (recomendada) — 56 s, un ritmo por cada cosa que pidió el cliente

| # | Función | Plano (clip / desde–hasta) | Qué se ve | Golpes de texto | Duración |
|---|---|---|---|---|---|
| 1 | HOOK | clip 1 / 0–6 | cliente sentado con la capa, el barber al lado | «Un solo corte.» · «De principio a fin.» | 6,0 s |
| 2 | DEMOSTRACION | clip 1 / 40–46 | máquina en las sienes | «Precisión.» · «Cada línea, medida.» | 6,0 s |
| 3 | DEMOSTRACION | clip 1 / 220–226 | corte cerrado, manos y cabeza | «Los detalles hacen el corte.» | 6,0 s |
| 4 | DEMOSTRACION | clip 1 / 560–567 | el barber pone la toalla blanca | «Toalla caliente.» | 7,0 s |
| 5 | DEMOSTRACION | clip 3 / 0–6 | primer plano de la cabeza con la toalla | «La cara descansa.» | 6,0 s |
| 6 | DEMOSTRACION | clip 1 / 470–476 | perfilado de barba | «El ritual de barba.» · «Navaja y pulso.» | 6,0 s |
| 7 | DEMOSTRACION | clip 1 / 915–922 | el barber habla con el cliente y otro hombre | «Y el consejo:» · «qué te queda mejor.» | 7,0 s |
| 8 | PAYOFF | clip 2 / 300–306 | cliente erguido de frente, peinado | «El resultado.» | 6,0 s |
| 9 | PAYOFF | clip 2 / 645–651 | le quitan la capa, el cliente se va | «Un corte completo.» | 6,0 s |

`cortes_texto.py`: OK, 9 bloques, 13 golpes, 56,0 s.

## Opción 2 — 46 s, menos golpes, más ritmo

| # | Función | Plano | Golpes | Duración |
|---|---|---|---|---|
| 1 | HOOK | clip 1 / 0–6 | «Un solo corte.» · «De principio a fin.» | 6,0 s |
| 2 | DEMOSTRACION | clip 1 / 40–47 | «Precisión.» · «Cada detalle, a mano.» | 7,0 s |
| 3 | DEMOSTRACION | clip 1 / 560–567 | «Toalla caliente.» | 7,0 s |
| 4 | DEMOSTRACION | clip 3 / 0–6 | «La cara descansa.» | 6,0 s |
| 5 | DEMOSTRACION | clip 1 / 470–476 | «El ritual de barba.» | 6,0 s |
| 6 | DEMOSTRACION | clip 1 / 915–922 | «Y el consejo:» · «qué te queda mejor.» | 7,0 s |
| 7 | PAYOFF | clip 2 / 300–307 | «El resultado.» | 7,0 s |

Queda afuera el bloque de detalles (clip 1, 220–226) y el cierre del cliente saliendo (clip 2, 645–651).

## Lectura en frío (opción 1, solo el texto)

> Un solo corte. De principio a fin. Precisión. Cada línea, medida. Los detalles hacen el corte. Toalla caliente. La cara descansa. El ritual de barba. Navaja y pulso. Y el consejo: qué te queda mejor. El resultado. Un corte completo.

Se entiende sin contexto: es el relato de un corte completo de barbería, con sus cinco partes. No hay referencias ambiguas, ni números, ni frases que dependan de algo que quedó afuera. Repetición «corte» en los bloques 1, 3 y 9: es a propósito (el gancho y el cierre). No hay CTA: el estilo solo lo usa con voz a cámara (EDITING_STYLE §3) y el cliente no pidió uno.

Riesgo: «La cara descansa.» describe lo que se ve (la toalla tapando la cara) pero es la línea más interpretativa; si molesta, se cambia por «Toalla al vapor.» o se quita.

## Gráficos previstos

Texto blanco con sombra, centrado, como pide el estilo (§5, §6): el gancho fijo arriba durante el bloque 1 y los golpes siguientes en la zona de frase clave (y 880–1250 en 1080 × 1920). Sin subtítulos (A-052). El estilo de gráficos `maccim-pr` pone el look.
