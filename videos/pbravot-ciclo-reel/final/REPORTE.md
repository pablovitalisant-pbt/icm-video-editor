# REPORTE — pbravot-ciclo-reel

## Video
- Archivo: `final/FINAL.mp4` (igual en bytes al candidato aprobado).
- Formato reel: 1080 × 1920, 9:16, H264, 30 fps, AAC 2 canales 48000 Hz; 66,6 s; 88,5 MB.
- Tema: El ciclo A-B-C-D de cada slice.
- Estilo de edición: `reels-modernos-2026` (corregido en este trabajo, ver abajo). Estilo de gráficos: `infografia-pizarra` (pizarra blanca con trazos a mano). Sin marca y sin logo.
- Material: `videos/pBravoT-001/VID_20261011_124845.mp4` (el mismo raw del video largo) y el guion "Cómo desarrollar software con IA sin perder el control (método PBRAVOT)".
- Música: el estilo la pide y el video salió sin ella (no hay pista en el material ni en `sonidos/musica/`).

## Estructura
15 líneas del guion en el orden de `SCRIPT_LOCK.md` (HOOK → DEMOSTRACION → DEMOSTRACION → DEMOSTRACION → DEMOSTRACION → DEMOSTRACION → DEMOSTRACION → DEMOSTRACION → DEMOSTRACION → DEMOSTRACION → CONTRASTE → REVELACION → REVELACION → PAYOFF → CTA). 7 gráficos con pantalla dividida; efectos: whoosh 4, golpe_grave 1, pop 13, ding 1.

## QA
- B08, QA narrativo: 15 de 15 líneas del guion ubicadas en el corte (similitud mínima 1,00).
- B12, `qa_final.py`: todo en verde. Sonoridad -15,8 LUFS, pico -3,9 dBTP.
- Control de la persona: 0 cuadros tapados; 1 cuadros con "borde cortado" (la línea de la pantalla dividida bajo la cabeza que sale de su mitad; revisados a ojo, se ven bien).
- `variedad.py` marca a la persona en la mitad de abajo en casi todos los momentos: es el diseño de pantalla dividida que pidió Pablo.

## Lo que se corrigió en B11
1. Ronda 1 (persona en una ventana, fondos oscuros, subtítulos chicos): Pablo pidió pantalla dividida en dos mitades con la cabeza que a veces sale de su mitad, fondos claros, subtítulos grandes y en negrita de un color que resalte, el color del video largo, textos que se alcancen a leer y efectos de sonido. Se corrigió el estilo `reels-modernos-2026` (EDITING_STYLE §0 y §15, `ajustes.md`, `CAMBIOS.md`, `style-system.json`) y se rehicieron color, recorte, gráficos, mezcla y candidato.
2. Ronda 2: Pablo pidió quitar la línea que marcaba la división de la pantalla; se quitó y quedó como regla del estilo. Pidió dejar anotado el color brillante y vibrante: es la regla de §15.

## Pendiente
- Sin música: si Pablo quiere música, falta elegir la pista.
- Para el ICM (no se cambia desde aquí): la caché `.fondo` de `render.mjs` cuenta los jpg de la carpeta, y una prueba con `--cuadros` puede dejar cuadros viejos que después usa el compuesto (pasó en el reel 1 y se rehizo). `variedad.py` no conoce la pantalla dividida: marca como repetidos momentos con la persona en la mitad de abajo.

## Tiempos
```
etapa     vuelta  trabajo  espera
B01            1     0.1     0.0
B02            1     0.0     0.0
B03            1     5.4     0.0
B04            1     0.0     0.0
B05            1     0.2     1.3
B06            1    62.4     0.0
B07            1     0.0     0.0
B08            1     5.0     0.0
B09            1     0.1     0.0
B10            1     3.0     0.0
B10b           1    20.0     0.0
B10c           1     0.0     0.0
B11 (abierta)      1   600.2     0.0
B10c           2     0.0     0.0
B10c           3     2.2     0.0
B12            1     0.0     0.0
Total: 696.4 min de trabajo + 1.3 min de espera
```
Las vueltas de B10/B10b incluyen las dos rondas de cambios de B11 y renders hechos en paralelo para los 6 reels; los tiempos son aproximados.
