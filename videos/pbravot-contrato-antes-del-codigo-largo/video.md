# pbravot-contrato-antes-del-codigo-largo

- id: pbravot-contrato-antes-del-codigo-largo
- fecha: 2026-10-12
- idioma: es
- estilo_edicion: alex-hormozi
- estilo_graficos: liquid-glass
- marca: ninguna
- logo: no
- formato: largo
- carpeta del material: C:\Users\pablo\Documents\icm-video-editor\videos\pBravoT - 002
- video principal: C:\Users\pablo\Documents\icm-video-editor\videos\pBravoT - 002\VID_20261012_124041.mp4
- material de apoyo:
  - guion.txt: guion del video (texto que se dice; sirve para B02/B05 y para el script lock)
- musica: ninguna
- qué parte se edita: todo (video largo completo, guion entero)

## Tramo (B02)

- Desde 7,955 s hasta 521,467 s (00:07-08:41, 513,5 s); antes de 7,1 s no se habla.
- WhisperX: 78 segmentos, 1182 palabras (todas con tiempo); 303,5 s hablados; 165 pausas (131,1 s), 18 repeticiones, 2 falsos arranques, 96 dudosas.
- Guion ubicado: 70 de 71 lineas. Sin ubicar: linea 49 "Ahora mira este otro acuerdo"; se dijo "Ahora mira esta otra version de ese acuerdo" (336,4-339,5 s).
- Tomas repetidas: "Si tu le dices a la IA, agrega un boton para exportar / parece que esta muy clara..." dicho dos veces (65,8-79,5 s y 79,6-88,4 s); "¿Por que? Porque cambiar una frase en este punto es muy sencillo" dicho dos veces (411,7-416,0 s cortado y 419,6-434,2 s completo).
- Texto distinto del guion: "pBravoT" sale transcrito "pebrabot" (nombre del metodo); "cachai" / "cacha" (353,1 s / 333,4 s); "El usuario va a haber un boton" (158,0 s, la transcripcion dice "haber").
- Inconsistencia del propio guion (va a la lectura en frio de B05): el contrato dice formato CSV (164,5 s) y la segunda pregunta dice "archivo de Excel" (218,7 s); el acuerdo bueno dice Excel (341,0 s).
- Pausas largas notables: 41,7-43,1; 63,8-65,8; 176,8-180,5 (3,7 s); 312,8-317,1; 443,2-446,1; 473,2-476,1 s.

## Visual (B03)

- Una sola toma fija, una camara, sin cortes ni cambios de plano en todo el tramo (eventos.py: 0 eventos, 0 tramos quietos).
- Ojos (rostro.py, 1028 muestras, cara en todas): y mediana 276 px (25,5 % del alto; p10-p90 248-298), x mediana 1070 px (110 px a la derecha del centro). El perfil largo pide ojos en y 380-490: a pantalla completa sin escalar quedan ~105-215 px arriba de lo pedido. Moverlos sin barras exige escalar: el plano cerrado del jump cut (115-125 %) centrado un poco arriba de la cara los baja. En plano normal se deja tal cual (subirlo dejaria la cabeza cortada); anotarlo para el primer render.
- Movimiento: 52 px en x, 21 px en y; la persona se mueve poco: el jump cut puede tener centro fijo.
- Cara: alto mediano 459 px (42 % del cuadro): plano medio corto, la cabeza queda cerca del borde de arriba.
- Luz y fondo: luz natural de dia, pareja; fondo claro (pared crema, puerta de madera, plantas y girasoles a la izquierda). Ya cumple el pedido de fondos claros; el grading tiene que subir brillo y saturacion sin quemar la pared.
- Gestos: manos que entran al cuadro al explicar (abiertas, hacia el pecho); utiles como golpe para jump cuts en preguntas y enumeraciones.
- Material de apoyo: solo el guion (sin laminas, capturas ni b-roll). Todo apoyo visual sale de graficos (B10b).

## Lo que los avisos obligan a tener en cuenta

- VFR: 15.910 cuadros, 30,004 fps de promedio (nominal 30): normalizar a 30 fps constantes antes de montar (perfil largo).
- Sin rotación: 1920 x 1080 16:9, igual que la salida.
- Sonoridad baja: -30,8 LUFS integrados, pico -8,6 dBTP, audio mono AAC 48 kHz.

## Pedido de Pablo que vale para todo el video (por encima del estilo)

- Todos los fondos (backgrounds) claros: ningún fondo oscuro ni casi negro, tampoco en el panel de "persona + panel" que el perfil largo oscurece.
- Color grading brillante y vibrante.

## Serie

Este largo es el primero de una serie pedida el 2026-10-12: el video largo y todos los reels de ~60 s que salgan naturalmente de él (estilo de edición reels-modernos-2026; gráficos rotando cada 2 reels: liquid-glass, infografia-pizarra, tipografia-cinetica; mismos fondos claros y grading brillante; sin marca ni logo). Cada reel es un video aparte en videos/.
