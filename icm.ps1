# icm.ps1 (A-020): abre claude-deep en la carpeta del ICM en modo de ejecucion en
# silencio, en modo de permisos auto (el que Pablo usa con claude-deep; un clasificador
# revisa cada accion en vez de preguntar). Con -Modo dontAsk, en cambio, lo permitido corre
# y lo demas se rechaza solo. Toma las lineas $env: de la funcion claude-deep del perfil
# de pwsh, sin modificar el perfil ni copiar la clave.
#
# Uso, desde cualquier carpeta:
#   pwsh -NoProfile -File C:\Users\pablo\Documents\icm-video-editor\icm.ps1
#   pwsh -NoProfile -File C:\Users\pablo\Documents\icm-video-editor\icm.ps1 -Pedido "Referencia: <url>. Material: <carpeta>"
# La primera vez en esta carpeta, Claude Code pregunta si se confia en ella: si.
# Sin consola: -Salida <archivo.jsonl> corre claude -p con -Pedido y va escribiendo ahi
# cada evento (stream-json); la ultima linea (type result) trae el mensaje de parada y el
# session_id. Para responder la parada: el mismo comando con -Sesion <session_id> y la
# respuesta de Pablo como -Pedido.
param([string]$Pedido, [string]$Salida, [string]$Sesion, [ValidateSet('auto', 'dontAsk')][string]$Modo = 'auto')
$ErrorActionPreference = 'Stop'
$raiz = $PSScriptRoot

$perfil = Join-Path $env:USERPROFILE 'Documents\PowerShell\Microsoft.PowerShell_profile.ps1'
$cuerpo = [regex]::Match((Get-Content $perfil -Raw), '(?s)function\s+claude-deep\s*\{(.*?)\n\}').Groups[1].Value
if (-not $cuerpo) { throw "No encontre la funcion claude-deep en $perfil" }
$lineasEnv = ($cuerpo -split "`n") | Where-Object { $_ -match '^\s*\$env:' }
if (-not $lineasEnv) { throw "La funcion claude-deep no tiene lineas `$env:" }
Invoke-Expression ($lineasEnv -join "`n")

# Lo que el agente puede usar sin preguntar (en auto, PowerShell igual pasa por el clasificador).
$permitidas = 'Read,Write,Edit,Glob,Grep,PowerShell,WebFetch,WebSearch,mcp__stitch,WaitForMcpServers'
# Prohibido aunque este permitido arriba: Bash (las etapas son de PowerShell), el widget
# de preguntas, el modo plan (pide aprobacion), borrar y tocar la historia de git (los
# commits los aprueba Pablo).
$prohibidas = 'Bash,AskUserQuestion,EnterPlanMode,mcp__stitch__delete_project,PowerShell(Remove-Item *),PowerShell(git commit *),PowerShell(git push *),PowerShell(git reset *),PowerShell(git checkout *),PowerShell(git clean *),PowerShell(git restore *)'
$regla = 'Eres el agente editor de este ICM: sigue CLAUDE.md. Modo de ejecucion en silencio (A-020): despues del pedido de Pablo no le escribes nada hasta la proxima parada (las paradas que lista CLAUDE.md: M01, A07 o G02 si la marca o el estilo es nuevo, B05, B11, U01 o U02 si se actualiza un estilo, el fin en B12, o un bloqueo real). No confirmes que entendiste, no informes avances, no preguntes si sigues ni pidas permiso: al cerrar una etapa abres la siguiente sin terminar tu turno. Lo que el pedido no dice lo decides con los valores por defecto de CLAUDE.md y lo anotas en ejecucion.md; los errores los resuelves tu y los anotas. Tu turno termina solo con un mensaje de parada, de fin o de bloqueo con el formato de CLAUDE.md. Escribe en espanol neutro con tu (elige, quieres), nunca con vos (elegi, queres).'

Set-Location $raiz
$opciones = @('--permission-mode', $Modo, '--allowedTools', $permitidas, '--disallowedTools', $prohibidas, '--append-system-prompt', $regla)
if ($Salida) {
    if (-not $Pedido) { throw 'Con -Salida hace falta -Pedido' }
    $extra = @()
    if ($Sesion) { $extra = @('--resume', $Sesion) }
    claude -p $Pedido @opciones @extra --output-format stream-json --verbose | Out-File -FilePath $Salida -Encoding utf8
} elseif ($Pedido) {
    claude @opciones $Pedido
} else {
    claude @opciones
}
