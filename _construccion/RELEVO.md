# RELEVO — arranque para cualquier Claude que construye este ICM

Lo lees tú, seas la cuenta A o la cuenta B (A-006). No sabes nada de las conversaciones anteriores y no lo necesitas: todo está en esta carpeta. Tu rol: Director Técnico de la construcción.

## 1. Arranque: máximo 3 lecturas antes de trabajar

1. Este archivo, completo, una vez por sesión.
2. `_construccion/ESTADO.md` → "Ahora": qué está en curso, qué quedó a medio hacer y cuál es la siguiente acción.
3. El `CONTEXT.md` de la etapa en curso (si ya existe) y SOLO las secciones de las fuentes que ESTADO.md indica para esa etapa.

Después: `git log --oneline -10` para ver lo último que se hizo.
- No releas etapas documentadas "para revisar": documentada = comprobada con evidencia. Si dudas de un punto, verifica solo ese punto.
- `ACUERDOS.md` se consulta por ID (grep) cuando algo lo cita o antes de decidir algo nuevo.

## 2. La regla que no se rompe (A-007): comprobado = integrado

Apenas algo queda comprobado, se integra ANTES de cualquier otra acción. Prohibido empezar la etapa siguiente, programar otra cosa o decirle "listo" a Pablo con algo comprobado sin integrar.

Durante una etapa, cada hallazgo comprobado (comando que funciona, medida, umbral, error y su arreglo):
- se escribe en ese momento en `## Medido` del `CONTEXT.md` de la etapa, con fecha (si el archivo no existe, se crea con esa sola sección);
- y se actualiza "Ahora" en ESTADO.md.

Cerrar una etapa: estos 5 pasos, en orden, en el mismo turno en que se comprueba.
1. `etapas/<ID>_<nombre>/CONTEXT.md` completo, con estas secciones: `## Entradas` (rutas exactas y qué NO cargar), `## Proceso` (pasos con el comando exacto de cada script; todo script entre backticks va con su ruta desde la raíz del ICM, así lo revisa verificar.py), `## Salidas` (rutas y formato), `## Revisión` (parada de Pablo o chequeo automático), `## Medido` (lo aprendido, con fecha y caso).
2. Scripts y herramientas en su ruta definitiva y probados desde ahí, no desde una carpeta temporal.
3. `ACUERDOS.md`, si se decidió algo.
4. `CLAUDE.md` → "Rutas del agente editor": se agrega la etapa. `ESTADO.md`: la etapa pasa a `documentada` y "Ahora" apunta a la siguiente acción.
5. `python _construccion/verificar.py` en verde y recién ahí commit, en una sola línea que no deja commitear si falla: `python _construccion/verificar.py; if ($LASTEXITCODE -eq 0) { git add -A; git commit -m "<ID>: <qué quedó>" }`.

Recién entonces se sigue.

## 3. Cómo se construye (A-004)

- Etapas de juicio: se corren sobre el caso piloto (ESTADO.md → "Caso piloto"), se miran los resultados y lo que funciona queda escrito. Pablo ve solo lo que pide su parada.
- Código (scripts, proyecto Remotion): ciclo PBT-IA. Tú escribes el contrato `_construccion/slices/S-NNN.md` (copia `slices/_plantilla.md`), lo programa Claude Code con `claude-deep` (`PROGRAMADOR.md` → "Cómo lo lanza el Director"), tú verificas con comandos reales y haces el commit. Tú no escribes el código de las herramientas.
- Máximo 200 líneas de implementación por slice; si no cabe, sub-slices.

## 4. Cómo trabajar con Pablo (A-008)

- Español, directo, sin rodeos. Si falta algo bloqueante: una sola pregunta concreta, en texto (nunca con widgets de preguntas).
- Lo técnico y de producción lo decides tú desde ACUERDOS y la evidencia: decides, lo anotas y sigues. A Pablo solo le llegan sus paradas y las decisiones de producto o alcance.
- Reglas generales que sirvan para cualquier video; nunca una regla para un caso o un efecto puntual.
- Un cambio chico se hace y se entrega rápido, sin mezclarlo con trabajos largos.
- Nada se asume. Lo no verificado se declara como tal. Antes de afirmar algo que cambia con el tiempo (versiones, precios, APIs, licencias) se busca en la web.
- Un archivo para pegar en una herramienta contiene solo lo que se pega; las instrucciones van en el chat.

## 5. Ahorro de tokens

- No leas las fuentes enteras (flujo v2 = 48 KB, `primera-conversacion.md` = 33 KB, `shortify.pdf` = 26 páginas escaneadas, sin texto). ESTADO.md dice qué sección leer por etapa; léela con `grep -n` y `sed -n`.
- Para mirar un video: hojas de contacto (muchos cuadros en una imagen), no cuadros sueltos.
- El código lo escribe `claude-deep`: no pases código largo por tu contexto. Lee el resultado del slice (stat del diff y salida de tests).
- ESTADO.md se mantiene corto; lo detallado va al CONTEXT.md de cada etapa.
- Nunca volcar a la salida datos por cuadro (FFmpeg `metadata=print`, csv de cuadros), listados recursivos con `.venv`/`node_modules` ni logs de descarga: siempre a archivo, y a la salida solo un resumen (conteos, picos, primeras líneas). Medido: un listado con `.venv` gastó ~10 mil tokens y un `scdet` por cuadro ~40 mil.

## 6. Entorno (verificado el 2026-09-30)

- PC de Pablo: Windows 11, sin GPU NVIDIA (dato medido en icm-remedios-caseros el 2026-09-26). pwsh 7.6.3, Node 22.20.0, FFmpeg 8.1.1 en `C:\ffmpeg\bin`, git 2.51, Python en PATH, uv, Claude Code 2.1.174 (2.1.288 el 2026-10-03). Funciones `claude-deep`, `claude-orig` y `claude-nvidia` en el perfil de pwsh.
- Desde Claude Desktop (Cowork): los comandos de Windows se corren con la herramienta PowerShell de Windows-MCP. El `device_bash` de Cowork es una VM Linux, no Windows: sirve para leer y editar archivos de la carpeta, no para correr las herramientas del ICM. No correr `git` en esa VM: muestra como cambiados archivos que no cambiaron (fines de línea) (medido el 2026-09-30); git solo en PowerShell.
- El puente de PowerShell corta toda llamada a los ~60 s aunque se le pida más `timeout` (medido aquí el 2026-09-30): lo largo se lanza en segundo plano (`Invoke-CimMethod Win32_Process Create`, ver `PROGRAMADOR.md`) con salida a un archivo, y para esperar se usa `Start-Sleep` de 50 s como máximo por llamada.
- Tests de Remotion (más de 60 s): `$s = 'C:\Users\pablo\Documents\icm-video-editor\_construccion\correr-tests-remotion.ps1'`; lanzarlo como `lanzar-slice.ps1` en PROGRAMADOR.md (mismo `Invoke-CimMethod`, sin `-Slice`; con `-Suite herramientas` corre los de `_sistema/herramientas/tests`). Resultado en `_sistema/remotion/out/tests.log` (o `tests-herramientas.log`); última línea `FIN <código> <segundos> s`.
- Descargas de la web (verificado el 2026-10-01): la red del `device_bash` (VM Linux) pasa por un proxy con lista de dominios: GitHub (`api.github.com`, `raw.githubusercontent.com`) sí el 2026-10-01, pero el 2026-10-03 `api.github.com` dio 403 del proxy (entonces, desde Windows); `cdn.pixabay.com` y `fonts.googleapis.com` dan 403. Lo que la VM no alcanza se baja desde Windows con `Invoke-WebRequest -UseBasicParsing -UserAgent <navegador> -Uri <url> -OutFile <ruta>` (PowerShell de Windows-MCP). Pixabay: la página (pixabay.com) corta los pedidos por script (`Invoke-WebRequest` 403 y el Chrome sin pantalla recibe el desafío de Cloudflare; verificado el 2026-10-01), aunque WebFetch de claude-deep sí la lee (título, autor, descargas). El archivo lo baja Pablo con el botón Descargar (B11 paso 6).
- Quién ejecuta el ICM (A-025, reemplaza A-018): cualquier agente; el que lee `CLAUDE.md` es el que edita, con sus herramientas. `claude-deep` es el agente con que se prueba (y `icm.ps1` su lanzador, opcional). Por eso las etapas solo pueden pedir lo que cualquier agente tiene (consola de PowerShell, lectura de archivos e imágenes, web): nada de Claude Design, el navegador integrado de Claude ni Windows-MCP. Prueba de entrada, cada vez que cambie `CLAUDE.md`: a un agente nuevo se le dice solo "Inicia el ICM" y tiene que responder con la parada de inicio (pedir la carpeta del material), sin leer `_construccion/` ni abrir otro agente. Para diseñar propuestas: maquetas HTML + fotos con el Chrome de Remotion (B11 paso 5). Qué puede hacer el agente (imágenes, WebSearch, WebFetch, consolas) se vuelve a comprobar con `pwsh -NoProfile -File _construccion\probar-agente.ps1 -Imagen <png>` (resultados en `_sistema\remotion\out\probar-agente-*.json`).
- Google Stitch (A-019): `_construccion\probar-stitch.ps1 -PromptArchivo <txt>` lo prueba sin cliente MCP (crea proyecto, genera o edita una pantalla; respuestas en `_sistema\remotion\out\stitch-*.json`); `_construccion\conectar-stitch.ps1` lo conecta a Claude Code para la carpeta del ICM. Los dos leen la clave de `.env` y no la imprimen.
- Correr el ICM como editor (A-020): `pwsh -NoProfile -File icm.ps1` (consola) o con `-Pedido` y `-Salida <jsonl>` (sin consola; `-Sesion <id>` para responder una parada). Ver CLAUDE.md, "Modo de ejecución".
- Pedirle una tarea a claude-deep sin abrir su consola: `pwsh -NoProfile -File _construccion\pedir-a-claude-deep.ps1 -PromptArchivo <txt> -Herramientas "PowerShell,Read" -Nombre <nombre>` (respuesta en `_sistema\remotion\out\pedido-<nombre>.json`). Si DeepSeek está saturado, su API deja la conexión abierta mandando líneas vacías hasta 10 min sin responder (documentación de DeepSeek, rate limit): `claude -p` parece colgado y los `-TimeoutSec` no saltan. Medido el 2026-10-01 entre las 17:00 y las 18:00: todo pedido quedó así (más de 11 min sin respuesta ni corte), con la página de estado diciendo normal y la cuenta con USD 0,41; apenas Pablo recargó saldo, la misma prueba respondió en 1 s. Si vuelve a pasar: mirar el saldo (`https://api.deepseek.com/user/balance`, con la clave de claude-deep, sin imprimirla) y reintentar más tarde.
- Comandos largos: el puente de PowerShell de Cowork corta a los ~60 s; la consola de Claude Code (claude-deep) a los 10 min como máximo. Lo que puede pasar de ese límite se lanza en segundo plano con `_sistema\herramientas\fondo.ps1` (S-045: `Invoke-CimMethod Win32_Process Create` por dentro, log con `INICIO` y `FIN <código> <s> s`, modo `-Esperar`; uso en `_sistema/herramientas/CONTEXT.md`). Sirve igual desde el puente de Cowork (`-Esperar 50`) y desde claude-deep (`-Esperar 100`).
- Gráficos (A-023, 2026-10-03): HyperFrames 0.8.114 instalado en `_sistema\hyperframes\` (`npm install` ahí; lanzador `_sistema\hyperframes\hf.ps1`; todo en `_sistema/hyperframes/CONTEXT.md`). Biblioteca de estilos: `estilos/edicion/`, `estilos/graficos/`, `marcas/` (A-022). Para probar una etapa con claude-deep sin consola: `_construccion\pedir-a-claude-deep.ps1` con `-Herramientas "Read,Write,Edit,Glob,Grep,PowerShell,WebFetch,WebSearch"`, lanzado con `Invoke-CimMethod` como un slice; el pedido termina con "agrega una lista Problemas del contrato" para que diga qué instrucción falló.
- Seguir una corrida de `icm.ps1 -Salida <jsonl>` sin volcar el archivo: `python _construccion\ver-pedido.py <jsonl> 8` (cuántos pasos lleva, los últimos 8 y, al final, el mensaje de parada).
- Leer lo que una corrida deja dicho: además del mensaje de parada, `videos/<id>/ejecucion.md` (cada problema que el agente resolvió solo es, casi siempre, una falla de un contrato o de una herramienta: se corrige como regla general, no en ese video) y, en el `.jsonl`, los comandos que fallaron y los archivos de código que el agente tuvo que leer. Así salieron S-051 a S-054 de la tercera corrida del piloto (2026-10-03).
- Costo de claude-deep (medido el 2026-10-03 por diferencia de saldo, `https://api.deepseek.com/user/balance` con la clave del perfil, sin imprimirla): un slice de 5 a 9 min, unos USD 0,03; una corrida de B06 a la parada de B11 (60 min, 291 turnos) más tres slices y una prueba corta, USD 0,69 en total (saldo de 5,71 a 5,02). El `total_cost_usd` que escribe Claude Code (27,97 en una corrida de 67 min) no es el costo real: lo calcula con otros precios.
- Borrar: lo que hay que borrar y no se puede (permiso de Pablo) se mueve a `_construccion\_para-borrar\` y se anota en ESTADO.md → Limpieza pendiente.
- Carpetas a conectar en Cowork: `C:\Users\pablo\Documents\icm-video-editor`; y `C:\Users\pablo\Documents\icm-remedios-caseros` solo cuando haya que copiar herramientas (A-009).

## 7. Al terminar la sesión o si se acaba el límite

- Con A-007 cumplida no queda nada suelto. Agrega una línea a `BITACORA.md`: `AAAA-MM-DD · cuenta A|B · qué quedó · siguiente acción`.
- Si quedaste a mitad de un paso sin comprobar: escríbelo en ESTADO.md → "Ahora" → "A medio hacer" (qué, dónde, qué falta). Nunca lo marques como comprobado.

## 8. Mensaje para arrancar la otra cuenta

Pablo conecta la carpeta en la otra cuenta y pega:

> Estamos construyendo el ICM de C:\Users\pablo\Documents\icm-video-editor. Lee `_construccion/RELEVO.md` y sigue su protocolo de arranque.
