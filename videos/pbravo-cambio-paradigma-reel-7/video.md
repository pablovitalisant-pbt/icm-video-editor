# pbravo-cambio-paradigma-reel-7

- Creado: 2026-10-03. Mismo material y mismo script que `pbravo-cambio-paradigma-reel` (B01 a B05 copiados de ahi), para editarlo con el proceso nuevo de graficos (A-023).
- estilo_edicion: `servicios-digitales-pbt` (`estilos/edicion/servicios-digitales-pbt/`).
- estilo_graficos: `stickers-pastel` (`estilos/graficos/stickers-pastel/`).
- marca: `marcas/servicios-digitales-pbt`.
- Formato: `reel` (`_sistema/formatos/reel.md`).
- Carpeta del material: `C:\Users\pablo\Videos\Servicios Digitales PBT\Cómo construir\Método pBRAVO` (no se modifica).
- Video principal: `raw.mp4` (lo nombró Pablo). 1741 s, se ve 1080 × 1920 (rotación 90 en metadata), VFR (~30 fps), audio AAC mono 48 kHz a −29,1 LUFS: hay que subirlo y comprimirlo a lo del estilo (EDITING_STYLE §11).
- Qué se edita: solo el tramo "BLOQUE 1 — EL CAMBIO DE PARADIGMA" del guion (`Guion Introducción  al Método pBRAVO.md`, líneas 12-69: el texto dicho son las líneas que empiezan con `>` bajo "### Guion"; la sección "### Pantalla" trae el gráfico ANTES / AHORA). Dónde cae en el raw: ver "Tramo (B02)".

## Material de apoyo

| Archivo | Qué es | Uso posible |
|---|---|---|
| `Guion Introducción  al Método pBRAVO.md` | guion de toda la introducción | ubicar el tramo (B02), estructura (B05), gráficos de "Pantalla" (B06) |
| `guion.txt`, `Introducción  al Método pBRAVO.md` | otras versiones del texto | solo si el guion principal no alcanza |
| `Slides PNG/1.png` … `21.png` (1920 × 1080) | láminas de la presentación | capturas en panel (B06/B09), si alguna corresponde al tramo |
| `Metodo_pBRAVO_Presentacion.pptx` | las mismas láminas, editables | no se usa (están las PNG) |
| `Método pBRAVO - Introducción.mp4` (1920 × 1080, 1689 s) | otra edición, horizontal | no se usa |

## Avisos del inventario

- VFR: los tiempos de cuadro están en `ingesta/raw-tecnico.frames.csv`; para editar, el tramo se pasa a 30 fps constantes.
- Rotación 90: las dimensiones de la ficha ya están corregidas.
- Más de un video: el segundo es otra edición, no otra cámara. No hay audio aparte (C-5 no aplica).

## Tramo (B02)

- Habla desde 18,0 s (antes, silencio de arranque) hasta 131,8 s; en 134,1 s empieza el Bloque 2 ("Los tres roles").
- 18,0-44,8 s: la línea 1 del guion dicha con otras palabras: "te voy a mostrar cómo usar cualquier inteligencia artificial para que sin saber programar puedas construir lo que sea que estás deseando construir…". Candidata a gancho (lo decide B05).
- 46,5 s: agrega el objetivo del bloque ("El objetivo aquí es que entiendas inmediatamente qué cambió con la IA y cuál es tu nuevo rol…") y sigue con la línea 2.
- Líneas 2-12 del guion: 56,9-131,8 s, en orden (`transcripcion/ubicacion-tramo.json`). Dice "La inteligencia artificial" donde el guion dice "la IA" (100,4 s) y agrega "Yo no lo soy" (116,5 s).
- Una sola toma: sin repeticiones ni falsos arranques. 49 pausas de más de 0,3 s (34 s en total, la mayor 2,3 s). Hablado: ~80 s.

## Visual (B03)

- Un plano fijo de celular, vertical: Pablo de frente, plano medio corto (cara de ~605 px de alto, 31 % del cuadro), biblioteca detrás, techo claro y algo quemado arriba. Luz pareja, sin sombras duras.
- Ojos a pantalla completa en y 769 (p10-p90: 737-805), x 483: un poco más abajo que lo que pide el perfil reel (y 560-760) y algo corridos a la izquierda (el centro del cuadro es 540). Para dejarlos en ~660 hay que subir la imagen ~110 px, con una escala mínima que no deje borde abajo.
- Se mueve de costado (desviación de 57 px en x, 28 px en y): en los jump cuts al 120 % el centro de la escala tiene que estar en sus ojos de ese momento, no en el centro del cuadro.
- Gestos con la mano derecha en varios momentos (entra y sale del cuadro): sirven para cortar.
- Material de apoyo: la lámina `Slides PNG/2.png` es la del Bloque 1 ("El cambio de paradigma": ANTES tú → programador → software; AHORA tú, dueño del producto → Director Técnico IA → Programador IA → producto; "La IA no elimina la necesidad de dirección. La cambia."). Mejor rehacer su idea como grafico propio que mostrarla como captura 16:9. Las láminas 1 y 21 (portada "MÉTODO pBRAVO / De idea a producto con IA / TÚ DECIDES → LA IA CONSTRUYE") sirven para una tarjeta de título o el cierre. Las demás son de otros bloques.
