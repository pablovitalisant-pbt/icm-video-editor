# Informe — prueba-motor-flash

## Qué hice

Un solo `index.html` con `window.seek(t)` que dibuja, cuadro a cuadro y sin estado, los gráficos de los
primeros 23,4 s sobre `persona.mp4`. Ocho tomas, cada una anclada a la palabra que la nombra: tarjeta de
vidrio con la silueta de persona y PAOLA (0,00); estrella de cinco puntas con degradado y PACIENTE ESTRELLA
(3,10); círculo con un 0 grande, BRACKETS CAÍDOS y un bracket dibujado (5,47); diente blanco dentro del
círculo y DR. MONTAÑEZ (8,21); barra de vidrio con ORTODONCIA y, debajo, el arco de alambre con siete
brackets que aparecen uno tras otro y se tensa a mitad de toma (9,53); tarjeta con PAOLA REYES, PACIENTE
(14,36); y el chip con la curva del dolor que arranca alta y cae, con su punto recorriéndola (16,29),
que a las 19,17 se asienta sola hasta quedar casi plana mientras el texto cambia con `swapAlpha` a
DESPUÉS SE ACOMODA. Los paneles son vidrio de verdad: el blanco pintado en `#vidrio` esmerila la persona
y encima va el tinte violeta→magenta→naranja y el borde claro fino. Tres orbes desenfocados flotan por
los márgenes todo el reel.

Tiempos: leer la referencia y el motor, 4 min; `guia.md` y `tomas.md`, 3 min; `index.html`, 7 min;
depuración, 8 min; mirar y corregir la hoja, 5 min; render final, 46 s de capa (63 ms por cuadro, 702
cuadros) más el encode.

## Tres problemas del motor que me costaron la mitad del tiempo

1. `--cuadros ... --sobre` con `#vidrio` pierde la capa de color: los dos PNG (máscara y color) van
   concatenados por el mismo tubo y en la hoja sale solo la persona. Lo resolví armando mi propia hoja
   con dos archivos por separado (`ffmpeg` con `-i m.png -i c.png`), que es el mismo filtro del motor.
   Vale la pena arreglarlo en `render.mjs`.
2. La letra no se cargaba: `@font-face` se pide recién al primer texto dibujado, así que `document.fonts.ready`
   se resolvía sin esperar nada y los primeros cuadros salían con la fuente de reemplazo (otra, mucho más
   ancha). Se arregla en la página con `document.fonts.load(...)` antes de definir `seek`.
3. Cuando la barra de arriba mide mal, todo el texto se sale del panel: medí los anchos reales en el
   navegador (≈0,55 em por letra, no 0,42 como había estimado) y replanteé tamaños y posiciones con eso.

## Qué no me gusta

- El texto queda chico respecto del vidrio: a 56–62 px cumple la regla del teléfono, pero los paneles de
  940 px tienen aire de sobra. Con más tiempo los acortaría o subiría el cuerpo.
- Los brackets del arco son finos y sobre la camisa blanca se pierden un poco; el alambre tiene un trazo
  oscuro abajo para despegarlo, los brackets no.
- A las 3,10 la tarjeta se ensancha de golpe de 600 a 940 en vez de cambiar de forma: era el lugar natural
  para un `track` sobre el ancho y `swapAlpha` en el texto, y no lo hice.
- La barra de ORTODONCIA es ancha y baja; se lee como barra de título más de lo que querría.
