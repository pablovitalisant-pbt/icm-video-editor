# Perfil de formato: reel

Vale para cualquier estilo (A-013). Lo que cambia entre estilos va en su `EDITING_STYLE.md`; lo que impone el formato va aquí.

## Técnico

- 1080 × 1920 (9:16), 30 fps constantes, H.264 + AAC 48 kHz estéreo.
- Si el raw viene con rotación en metadata o con frame rate variable (ver su ficha de tecnico.py), se normaliza a lo de arriba antes de montar.

## Zonas seguras (dónde NO va nada importante)

Fuente: Hopper HQ (blog "Instagram Reel Size in 2026"), que atribuye los porcentajes a Meta; no se encontró la página de Meta con los números (verificado el 2026-09-30).

| Zona | Porcentaje | Píxeles en 1080 × 1920 | Qué la tapa |
|---|---|---|---|
| Arriba | 14 % | y < 270 | usuario, audio, "patrocinado" |
| Abajo | 35 % | y > 1250 | texto de la publicación, audio |
| Abajo a la derecha | 40 % de alto × 21 % de ancho | x > 853 y y > 1150 | me gusta, comentar, compartir, guardar |
| Costados | 6 % | x < 65 o x > 1015 | borde de la pantalla |

Texto, cifras, caras y gráficos van dentro de x 65-1015 e y 270-1250. Lo que quede fuera (cuerpo, mesa, fondo) no importa.

## Composición (traducción desde referencias 16:9)

- **Persona (P):** el raw vertical a pantalla completa; ojos entre y 560 y 760 (29-40 %). Si el raw viene más abierto o más cerrado, se reencuadra con escala y recorte, nunca estirando.
- **Frase clave:** banda entre y 1000 y 1240 (52-65 %), centrada, ancho máximo 950 px. Nunca en los 35 % de abajo.
- **Persona + panel (lo que en 16:9 va al costado):** el panel ocupa arriba, y 270-960 (14-50 %), con márgenes de 65 px; la persona queda debajo, reencuadrada con la cara hacia y 1050-1200. En este diseño no hay frase clave aparte: el texto va en el panel.
- **Gráfico a pantalla completa:** todo su contenido dentro de x 65-1015, y 270-1250; lo más importante en el centro (y 500-1100).

## Ritmo y duración

- Duración máxima según la cuenta (3 min en la cámara de Reels, informado por inro.social, julio 2026; puede variar por cuenta). Duración objetivo: la que pida el guion bloqueado (B05); inro.social informa que 45-60 s es lo que más alcance tiene.
- Un Reel es todo arranque: la densidad de cambios y de efectos que el estilo define para el ARRANQUE (gancho, prueba, promesa) se usa de principio a fin, no la del desarrollo.
- El gancho tiene que estar resuelto en los primeros 3 s: primera palabra dicha en los primeros 0,3 s, primera frase clave en pantalla desde el primer cuadro.

## Entregables

- `FINAL.mp4` y portada (`COVER_SPEC.md`, v2 §45).
