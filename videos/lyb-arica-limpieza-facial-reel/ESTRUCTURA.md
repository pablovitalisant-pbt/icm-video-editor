# ESTRUCTURA — lyb-arica-limpieza-facial-reel

Video sin voz (A-052): el texto en pantalla narra. Fuente del texto: la lámina del servicio (nombre, pasos, duración, precios, evaluación gratuita) y lo que se ve. Nada que no esté en el material.

Formato: reel. Duración objetivo 45-60 s (perfil de reel).

## Opción 1 (recomendada) — 48,5 s, 14 bloques

Abre con el plano más fuerte del tratamiento (primer plano del rostro con la paleta ultrasónica, 17,7 s), como pide el estilo (HOOK: entra directo en el proceso desde el primer cuadro), y después cuenta la sesión en orden hasta el cierre. El texto es corto (2-4 palabras por golpe), en el tono del estilo: pasos concretos, sin adornos.

| # | Función | Plano (raw) | Dura | Golpes de texto |
|---|---|---|---|---|
| 1 | HOOK | 17,7–21,7 | 4,0 s | «Limpieza facial» · «hidrafacial» · «deluxe» |
| 2 | DEMOSTRACION | 1,7–5,4 | 3,7 s | «Todo empieza» · «en la piel» |
| 3 | DEMOSTRACION | 6,1–10,1 | 4,0 s | «Limpieza» · «y exfoliación» |
| 4 | DEMOSTRACION | 15,7–17,7 | 2,0 s | «capa por capa» |
| 5 | DEMOSTRACION | 21,7–24,9 | 3,2 s | «Paleta ultrasónica» |
| 6 | DEMOSTRACION | 24,9–28,3 | 3,4 s | «Extracción» · «de impurezas» |
| 7 | DEMOSTRACION | 28,3–31,9 | 3,6 s | «una por una» |
| 8 | DEMOSTRACION | 39,4–42,6 | 3,2 s | «Mascarilla» · «que hidrata» |
| 9 | DEMOSTRACION | 43,7–47,0 | 3,3 s | «y trabaja» · «en profundidad» |
| 10 | DEMOSTRACION | 52,0–55,5 | 3,5 s | «Martillo frío» · «descongestiona» |
| 11 | DEMOSTRACION | 56,0–59,5 | 3,5 s | «Spray de oxígeno» |
| 12 | DEMOSTRACION | 65,2–69,0 | 3,8 s | «Masaje» · «y tonificación» |
| 13 | DEMOSTRACION | 72,2–75,0 | 2,8 s | «Hidratación» · «profunda» |
| 14 | PAYOFF | 76,0–80,5 | 4,5 s | «Protección solar» · «1 h 30» · «$40.000» · «Evaluación gratuita» |

Cada bloque dura su plano entero; `cortes_texto.py` confirma que todos los golpes caben (48,5 s, 27 golpes).

Lo que queda afuera: el pasillo del comienzo (0,0–1,0 s), el outro de CapCut (80,5–82,8 s). Y los planos de preparación de la camilla que no agregan un paso.

## Opción 2 (alternativa) — 37,6 s, 11 bloques, cronológica

Lo mismo, sin el salto de apertura: arranca en la preparación («Todo empieza en la piel») y sigue en orden. Quitando el hook del primer plano quedan afuera el plano 1 (ultrasónica) como apertura y los planos de relleno: «capa por capa» (4), «una por una» (7) y «y trabaja en profundidad» (9). Es más corta y más lineal, pero el gancho es más débil: el primero que lo ve tarda 8 s en entender que es una limpieza facial.

## Lectura en frío (texto de la opción 1, en orden)

Limpieza facial hidrafacial deluxe. Todo empieza en la piel. Limpieza y exfoliación. Capa por capa. Paleta ultrasónica. Extracción de impurezas. Una por una. Mascarilla que hidrata. Y trabaja en profundidad. Martillo frío descongestiona. Spray de oxígeno. Masaje y tonificación. Hidratación profunda. Protección solar. 1 h 30. $40.000. Evaluación gratuita.

- Se entiende sin contexto: sí. Nombra el servicio, cuenta los pasos en orden y cierra con qué incluye y cuánto cuesta.
- Números: «1 h 30» y «$40.000» salen de la lámina del servicio (sin fuente externa; C-9: la fuente es el material). La lámina dice también $43.000 con débito o crédito; no entra en el texto por espacio, y se anota en el `sin_voz` del script lock para el cierre.
- Frases que dependen de algo que quedó afuera: ninguna.
- CTA: «Evaluación gratuita» (dato de la lámina). No hay teléfono ni cuenta en el material, así que no se inventa un canal de contacto.
- Falta el PAYOFF que pide el estilo (clienta con la piel limpia abriendo los ojos o sonriendo): no existe en el material; el cierre es el rostro con la crema y el protector solar (se anota en B12 como límite del material).

## Gráficos previstos (estilo de gráficos: Tipografía Cinética)

El texto de los 27 golpes es la narración: entra palabra por palabra, con el ritmo de la pista y sin tapar la cara. Los planos cerrados (bloques 5 a 7, 9 a 13) necesitan el texto arriba o abajo, nunca sobre la nariz ni los ojos; los paneles o velos se deciden en B06-B07 con el motor.

## Decidí yo

- Estilo de edición: `limpieza-facial` (el que Pablo pidió por la referencia). Estilo de gráficos: `tipografia-cinetica`.
- Video sin voz: la pista del clip está en silencio (−91 dB), así que el texto en pantalla narra (A-052, anotado en B02).
- Música: `Glowing Skin.mp3` (la hizo Pablo con Suno), desde el segundo 70 de la pista: ahí empieza el tramo más lleno y sostenido (medido en la onda y en ventanas de 10 s: −16 a −15 dB medios, parejo). Entra de 0 y sale con el video.
- Sin marca y sin logo (Pablo no la nombró). Sin b-roll: `b-roll: sin IA`.
- Tramo: se edita la sesión completa menos el outro de CapCut; el pasillo del comienzo no entra (no aporta y no se entiende solo).
