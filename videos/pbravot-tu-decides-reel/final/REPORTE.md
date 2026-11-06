# REPORTE — pbravot-tu-decides-reel

## Video
- Archivo: `final/FINAL.mp4` (igual en bytes al candidato aprobado).
- Formato reel: 1080 × 1920, 9:16, H264, 30 fps, AAC 2 canales 48000 Hz; 68,4 s; 98,7 MB.
- Tema: Tú decides qué se construye (Product Owner).
- Estilo de edición: `reels-modernos-2026` (corregido en este trabajo, ver abajo). Estilo de gráficos: `tipografia-cinetica` (fondo crema #F6F3EC, letras negras y acento #2B59FF). Sin marca y sin logo.
- Material: `videos/pBravoT-001/VID_20261011_124845.mp4` (el mismo raw del video largo) y el guion "Cómo desarrollar software con IA sin perder el control (método PBRAVOT)".
- Música: el estilo la pide y el video salió sin ella (no hay pista en el material ni en `sonidos/musica/`).

## Estructura
11 líneas del guion en el orden de `SCRIPT_LOCK.md` (HOOK → CONTEXTO → CONTEXTO → CONTEXTO → PROBLEMA → CONTRASTE → REVELACION → REVELACION → DEMOSTRACION → MATIZ → PAYOFF). 6 gráficos con pantalla dividida; efectos: whoosh 5, golpe_grave 1, pop 9, click 2, ding 1.

## QA
- B08, QA narrativo: 11 de 11 líneas del guion ubicadas en el corte (similitud mínima 0,92).
- B12, `qa_final.py`: todo en verde. Sonoridad -15,7 LUFS, pico -1,1 dBTP.
- Control de la persona: 0 cuadros tapados; 0 cuadros con "borde cortado" (la línea de la pantalla dividida bajo la cabeza que sale de su mitad; revisados a ojo, se ven bien).
- `variedad.py` marca a la persona en la mitad de abajo en casi todos los momentos: es el diseño de pantalla dividida que pidió Pablo.

## Lo que se corrigió en B11
1. Ronda 1 (persona en una ventana, fondos oscuros, subtítulos chicos): Pablo pidió pantalla dividida en dos mitades con la cabeza que a veces sale de su mitad, fondos claros, subtítulos grandes y en negrita de un color que resalte, el color del video largo, textos que se alcancen a leer y efectos de sonido. Se corrigió el estilo `reels-modernos-2026` (EDITING_STYLE §0 y §15, `ajustes.md`, `CAMBIOS.md`, `style-system.json`) y se rehicieron color, recorte, gráficos, mezcla y candidato.
2. Ronda 2: Pablo pidió quitar la línea que marcaba la división de la pantalla; se quitó y quedó como regla del estilo. Pidió dejar anotado el color brillante y vibrante: es la regla de §15.
3. ~28 s: el texto "NO ES CÓDIGO" no decía lo que dice la voz; pasó a "NO ES TÉCNICO".

## Pendiente
- Sin música: si Pablo quiere música, falta elegir la pista.
- Para el ICM (no se cambia desde aquí): la caché `.fondo` de `render.mjs` cuenta los jpg de la carpeta, y una prueba con `--cuadros` puede dejar cuadros viejos que después usa el compuesto (pasó en el reel 1 y se rehizo). `variedad.py` no conoce la pantalla dividida: marca como repetidos momentos con la persona en la mitad de abajo.

## Tiempos
```
etapa     vuelta  trabajo  espera
B01            1     0.1     0.0
B02            1     0.0     0.0
B03            1     8.8     0.0
B04            1     0.0     0.0
B05            1     0.1     1.3
B06            1    15.4     0.0
B07            1     0.0     0.0
B08            1     4.2     0.0
B09            1     0.2     0.0
B10            1     3.2     0.0
B10b           1    62.3     0.0
B10c           1     4.6     0.0
B11 (abierta)      1   600.8     0.0
B10c           2     0.9     0.0
B10c           3     1.9     0.0
B12            1     0.0     0.0
Total: 699.8 min de trabajo + 1.3 min de espera
```
Las vueltas de B10/B10b incluyen las dos rondas de cambios de B11 y renders hechos en paralelo para los 6 reels; los tiempos son aproximados.
