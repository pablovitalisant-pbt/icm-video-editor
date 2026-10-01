# PROGRAMADOR — Claude Code en un slice de este ICM

## Si eres Claude Code (claude-deep)

1. Lee el contrato `_construccion/slices/S-NNN.md` que te pasaron. Es autocontenido: no leas otras partes del ICM salvo las que el contrato nombra.
2. Fase A: revisa el contrato contra el árbol de archivos (impacto lateral: ¿qué archivo existente debe cambiar para que esto quede integrado?). Si el contrato tiene un error o falta algo bloqueante, NO sigas: escríbelo en `## Resultado` y termina.
3. Fase B: marca los riesgos de la lista de abajo que aplican, escribe los tests que intentan romper el slice y córrelos: tienen que fallar. Guarda la salida real. Antes de esta corrida no escribas ningún archivo de implementación, tampoco los de lógica pura (`logica/`): el rojo de cada test se tiene que ver.
4. Fase C: implementación mínima para pasar los tests. Máximo 200 líneas de implementación. Las composiciones `Demo*` y sus props son andamiaje de los tests: no cuentan, igual que los tests. Si el contrato no entra en 200, se dice en `## Resultado` con la cuenta por archivo.
5. Fase D: corre los tests (y lint si el contrato lo pide). Guarda la salida real. Todo comando se corre en primer plano y se espera su salida (tu Bash acepta hasta 10 min de timeout); nada en segundo plano: tu sesión termina sin ver el resultado y `## Resultado` queda vacío. Escribe `## Resultado` antes de terminar, aunque algo haya fallado.
6. Escribe en `## Resultado` del contrato: archivos tocados, `git diff --stat`, riesgos cubiertos, salida roja, salida verde y dudas. No pegues el código: queda en git.
7. No hagas commit. No toques archivos fuera de "Archivos" del contrato. No inventes rutas, comandos ni dependencias.

Reglas del código en este ICM:
- Corre en Windows: rutas con espacios, tildes y ñ. Usar `pathlib`; abrir texto con `encoding="utf-8"`; en scripts que imprimen, `sys.stdout.reconfigure(encoding="utf-8")`.
- Tests con medios sintéticos generados con FFmpeg (`-f lavfi`: testsrc2, sine, anullsrc), nunca con videos reales de Pablo.
- Solo las dependencias que el contrato autoriza.
- Tests de Remotion: renderizan con `props_fijos(<props>, "texto" | "tarjetas")` de `_sistema/remotion/tests/estilo_fijo.py` (estilos fijos en `_sistema/remotion/tests/estilos/`), NUNCA con el `estilo` que traen los `props/*.json`: `test_fuentes` corre `props/sincronizar.py`, que pisa esa clave con el estilo real, y un cambio de tokens del estilo rompería tests que no tienen nada que ver (S-044). Valores esperados: los del estilo fijo, no los del estilo real. No tocar `tests/estilos/*.json` (los mantiene el Director).

## Riesgos de herramientas de medios (Fase B; reemplaza la lista web, A-005)

- [ ] Rutas Windows con espacios, tildes o ñ.
- [ ] Video sin pista de audio, o audio sin video.
- [ ] Frame rate variable (VFR) o timestamps que no empiezan en 0.
- [ ] Rotación en metadata (vertical guardado como horizontal + rotate).
- [ ] Códecs que alguna herramienta no lee (AV1, HEVC): normalizar a H.264.
- [ ] Archivo corrupto, vacío o truncado.
- [ ] Duraciones distintas entre contenedor, pista de video y pista de audio.
- [ ] Sample rate o canales distintos entre archivos que se mezclan.
- [ ] Procesos largos en CPU (sin GPU): tiempo y memoria; nunca cargar un video entero en RAM.
- [ ] Salida JSON: esquema estable; tiempos en segundos (float) y en cuadros cuando corresponda.
- [ ] Idempotencia: correr dos veces no duplica ni corrompe salidas.
- [ ] Dependencia externa (red, modelo que se descarga, API con cupo): qué pasa si falla.

Si no aplica ninguno: igual hay 1 test de humo del flujo principal y se escribe por qué no hay más.

## Cómo lo lanza el Director (headless, sin Pablo de mensajero)

Comando (verificado con S-001 el 2026-09-30: arranca y el programador escribe archivos), lanzado en segundo plano porque el puente de PowerShell corta a ~60 s:

```powershell
$s = 'C:\Users\pablo\Documents\icm-video-editor\_construccion\lanzar-slice.ps1'
$cmd = "`"C:\Program Files\PowerShell\7\pwsh.exe`" -NoProfile -ExecutionPolicy Bypass -File `"$s`" -Slice S-NNN"
Invoke-CimMethod -ClassName Win32_Process -MethodName Create -Arguments @{ CommandLine = $cmd; CurrentDirectory = 'C:\Users\pablo\Documents\icm-video-editor' }
```

- `lanzar-slice.ps1` (script de arranque; lo escribió el Director porque el programador no puede escribir su propio lanzador) toma solo las líneas `$env:` de la función `claude-deep` del perfil de pwsh (DeepSeek, `deepseek-v4-flash`, effort low) sin modificar el perfil ni copiar la clave, y corre `claude -p` con `--output-format json --permission-mode acceptEdits --allowedTools "Read,Write,Edit,Glob,Grep,Bash(python *),Bash(_sistema/herramientas/.venv/Scripts/python.exe *),Bash(ffmpeg *),Bash(ffprobe *),Bash(npm *),Bash(npx *),Bash(node *),Bash(git status*),Bash(git diff*)"`.
- `claude-deep` a secas no sirve para headless: la función llama a `claude` sin pasarle argumentos.
- Cada llamada es una conversación nueva: el contrato tiene que ser autocontenido.
- Seguimiento: el proceso `claude.exe` es hijo del `pwsh` lanzado; la respuesta queda en `_construccion/slices/S-NNN.log.json` al terminar (la última línea dice `FIN S-NNN en N s`). Mientras corre, el log está vacío.
- Después: el Director verifica con comandos reales (corre él mismo los tests), revisa `git diff --stat` y hace commit (A-005).
