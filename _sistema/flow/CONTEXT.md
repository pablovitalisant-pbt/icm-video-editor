# Google Flow: una imagen con pasos fijos (`flow_imagen.mjs`, S-158)

Hace la imagen de un b-roll `ia_imagen` (A-051) en Google Flow con la cuenta de Pablo, sin kie.ai. Siempre los mismos pasos, con clics reales del navegador (puppeteer): los menús de Flow no responden a `element.click()` de JavaScript.

## Instalación (una vez)

```
cd _sistema\flow; npm ci
```
Solo `puppeteer-core` (versión fija). Usa el Chrome instalado: `C:\Program Files\Google\Chrome\Application\chrome.exe`, u otro con `CHROME_EXECUTABLE_PATH`.

## Sesión

```
node _sistema\flow\flow_imagen.mjs --login [--perfil <carpeta>]
```
Abre Flow con el perfil (por defecto `%LOCALAPPDATA%\google-flow-mcp\profile`, que ya tiene la sesión). Se inicia sesión y se cierra la ventana a mano: Chrome nunca se mata, porque matarlo pierde la sesión. Corre en la sesión de Windows del usuario: lanzado por WMI, Chrome no ve la sesión.

## Una imagen

```
node _sistema\flow\flow_imagen.mjs --referencia <foto> --prompt-archivo <txt> --salida <png> [--aspecto 9:16|16:9] [--perfil <carpeta>] [--timeout 240]
```
- Manda un solo mensaje: `1 imagen, x1, modelo Nano Banana Pro, vertical 9:16, con la imagen adjunta como referencia.` (u `horizontal 16:9`), un espacio y el texto del archivo, con sus líneas unidas por espacios. Se envía con Enter.
- Pasos: `abrir`, `proyecto`, `aviso`, `adjuntar`, `escribir`, `esperar`, `bajar`. Cada corrida crea un proyecto nuevo en Flow y sube la foto a la biblioteca de la cuenta.
- Salida: `<salida>` (siempre PNG, con el tamaño `=s1920` si la URL lo trae) y `<salida>.json` = `{ok, proyecto, segundos, ancho, alto, respuesta_flow, pasos: {<paso>: s}}`. Sin cookies ni correo.
- Códigos:
  - 0: listo, o ya estaba hecho (`.json` con `ok`; no genera otra).
  - 1: faltan argumentos.
  - 2: `SIN SESION: corre --login`.
  - 3: `FALLA <paso>: <motivo>`.
  - 4: la imagen no llegó en `--timeout`.

  En toda falla queda `<salida>.<paso>.png` (captura) y el `.json` con `ok: false`, `paso` y `motivo`.
- `--url` es solo para los tests (la página falsa de `tests/falso/`).

Tests: `node --test _sistema/flow/tests/flow_imagen.test.mjs` (~70 s; abren ventanas de Chrome con perfiles temporales).

## Medido

2026-10-23, perfil real, foto `S13-referencia.jpg` (1080 × 1920, una mano con un vaso), texto de `ugc_real.prompt_imagen(..., persona=False)`:
- Tiempo total: 60,8 s.

  | Paso | Segundos |
  |---|---|
  | abrir | 0,7 |
  | proyecto | 0,6 |
  | aviso | 5 (no apareció; es el tiempo que se le espera) |
  | adjuntar | 9,6 |
  | escribir | 3,4 |
  | esperar | 40,1 |
  | bajar | 1 |
- Salida: PNG de 768 × 1376, una imagen nueva (no la referencia), con el mismo encuadre y los mismos objetos. El cambio pedido en la mano (otra persona, piel medio clara) casi no se notó: es del contenido, no de la herramienta.
- `respuesta_flow`: `null`. No se encontró en la página un texto con "Nano Banana", así que no está medido si la respuesta de Flow nombró Nano Banana Pro y 9:16. El tamaño (768 × 1376) es el mismo que dio Nano Banana Pro 9:16 en la prueba del MCP.
- Créditos de Flow por imagen: SIN MEDIR.
- Lo que la pantalla real mostró distinto de lo que se esperaba (cada caso está en la página falsa y en los tests):
  - "Upload media" tiene antes, en el DOM, un tooltip oculto con el mismo texto. Por eso los botones se buscan como `button` visible con ese texto.
  - El nombre del archivo aparece primero en otro botón. La fila es un `role=option`.
  - A veces el clic en la fila ya agrega la foto al cuadro y no aparece "Add to prompt".
  - El cuadro del mensaje es un `div` editable (ProseMirror).
  - La referencia aparece en la grilla con URL firmada (`flow-content.google/image/<id>?Expires=...`). La imagen nueva se reconoce comparando las URLs sin la firma ni el `=s<n>`.
  - Esta vez no apareció ni el aviso de novedades ni "I agree".
- Flow con Chrome sin pantalla: SIN MEDIR (la herramienta abre la ventana).
