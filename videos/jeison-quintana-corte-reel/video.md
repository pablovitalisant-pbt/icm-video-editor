# jeison-quintana-corte-reel

- id: jeison-quintana-corte-reel
- fecha: 2026-11-04
- idioma: es
- estilo_edicion: maccim-pr
- estilo_graficos: maccim-pr
- marca: ninguna
- logo: no
- formato: reel
- carpeta_material: C:\Users\pablo\Downloads\Jeison Quintana
- narracion: texto
- video_principal: ninguno
- clips:
  - C:\Users\pablo\Downloads\Jeison Quintana\WhatsApp Video 2026-11-04 at 1.20.51 PM.mp4 — 1148,2 s, 360 × 640, con audio
  - C:\Users\pablo\Downloads\Jeison Quintana\WhatsApp Video 2026-11-04 at 1.21.08 PM.mp4 — 710,1 s, 360 × 640, con audio
  - C:\Users\pablo\Downloads\Jeison Quintana\WhatsApp Video 2026-11-04 at 1.20.52 PM.mp4 — 12,8 s, 478 × 850, con audio
- musica: C:\Users\pablo\Downloads\Jeison Quintana\Barbershop Reel.mp3
- musica_desde: 18.2
- parte_que_se_edita: los tres clips; el tramo lo elige B04 por planos
- avisos:
  - los 3 clips son VFR (usar la tabla de cuadros de tecnico)
  - audio de los clips: ambiente del local con conversación y música, sin narración inteligible (hubo que separar con Demucs para oír algo y no sale una frase usable); no va al corte (A-052)
- broll_ia: 0
- broll_propio: todos
- broll_ia_modo: texto
- broll_referencias: ninguna
- broll_clips: ninguno

## Visual (B03)

Sin cortes de plano: `eventos.py` da 0 eventos en el clip 1 y en el clip 3 y 1 evento en el clip 2 (un movimiento fuerte de cámara, no un corte). Todo lo que sigue sale de hojas cada 4–20 s.

### Clip 1 (1148 s, 360 × 640, cámara fija con movimientos de mano)
- 0–18 s: cliente sentado de frente con la capa "Born to ride", barber de pie a su lado; el local de fondo. Sirve para abrir (el antes).
- 20–160 s: corte con máquina en sienes y laterales; la cabeza del cliente ocupa el cuadro.
- 160–350 s: sigue el corte; la cámara se acerca y a veces el cuerpo del barber tapa media imagen (280 s).
- 350–540 s: cliente reclinado; perfilado de barba con máquina y peines.
- 560–800 s: ritual de toalla: a los ~565 s el barber levanta la toalla blanca y la pone sobre la cara; queda puesta hasta ~800 s (el barber se aleja y vuelve).
- 800–900 s: retira la toalla y trabaja la cabeza.
- 900–960 s: entra otro hombre de camiseta blanca y conversan con el barber (asesoramiento); el cliente sigue reclinado.
- 960–1148 s: navaja y detalles de barba, cliente reclinado, caras visibles.
- Cara: ojos en y 261 de 640 (40,8 %) y x 221 de 360 (61 %); cara de 54 px de alto (8,5 %); la cámara se mueve bastante (x ±90 px, y ±40 px). Con el recorte a 1080 × 1920 hay que subir un poco la imagen para que los ojos caigan en 29–40 % del perfil.
- Luz: fluorescente arriba y al fondo; fondo oscuro con estantes y el local. El blanco de la toalla se quema un poco.

### Clip 2 (710 s, 360 × 640, segundo ángulo de la misma sesión)
- 0–150 s: corte con máquina, detalle de manos y máquina, otro encuadre.
- 160–300 s: corte del tope; el barber da forma.
- 300–470 s: cliente erguido de frente; el barber seca y peina (se ve la cara del cliente).
- 470–640 s: acabado; el cliente mira al frente.
- 640–700 s: le quita la capa y el cliente se va; al final la cámara gira a la mesa con las herramientas.
- Cara: ojos en y 354 de 850 (41,6 %) y x 166 de 478 (35 %); cara de 78 px (9,1 %). Zona libre para el texto: el tercio inferior (la capa).
- 660–690 s: la mesa con máquinas y frascos: plano de oficio, sirve de respiro.

### Clip 3 (12,8 s, 478 × 850, primer plano)
- Todo el clip: la cabeza del cliente envuelta en la toalla blanca, vista de cerca desde arriba; el barber aparece de cuerpo entero al fondo. Es el detalle del ritual.
- `rostro.py` casi no encuentra cara (3 de 26 muestras: la toalla tapa la cara). La zona de arriba queda libre para el texto.
