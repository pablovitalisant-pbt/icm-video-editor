# Lanza un slice PBT-IA con Claude Code apuntado a DeepSeek, usando la configuracion
# de la funcion claude-deep del perfil de pwsh SIN modificarla y sin copiar la clave al ICM.
# Uso (desde cualquier carpeta):
#   pwsh -NoProfile -File C:\Users\pablo\Documents\icm-video-editor\_construccion\lanzar-slice.ps1 -Slice S-001
# Salida: _construccion\slices\<Slice>.log.json (respuesta JSON de claude -p) y el
# resultado escrito por el programador en la seccion "## Resultado" del contrato.
param([Parameter(Mandatory = $true)][string]$Slice)
$ErrorActionPreference = 'Stop'
$raiz = Split-Path $PSScriptRoot -Parent
$contrato = Join-Path $PSScriptRoot "slices\$Slice.md"
if (-not (Test-Path $contrato)) { throw "No existe $contrato" }

$perfil = Join-Path $env:USERPROFILE 'Documents\PowerShell\Microsoft.PowerShell_profile.ps1'
$cuerpo = [regex]::Match((Get-Content $perfil -Raw), '(?s)function\s+claude-deep\s*\{(.*?)\n\}').Groups[1].Value
if (-not $cuerpo) { throw "No encontre la funcion claude-deep en $perfil" }
$lineasEnv = ($cuerpo -split "`n") | Where-Object { $_ -match '^\s*\$env:' }
if (-not $lineasEnv) { throw "La funcion claude-deep no tiene lineas `$env:" }
Invoke-Expression ($lineasEnv -join "`n")

$log = Join-Path $PSScriptRoot "slices\$Slice.log.json"
$prompt = "Eres el Programador PBT-IA de este ICM. Lee _construccion/PROGRAMADOR.md y ejecuta completo el slice _construccion/slices/$Slice.md (fases A a D). Escribe el resultado en la seccion '## Resultado' de ese mismo archivo antes de terminar. Corre todos los comandos en primer plano y espera su salida (la suite completa tarda unos 11 min: usa timeout de 10 min y, si no alcanza, corre por archivo); nunca termines tu sesion esperando un proceso en segundo plano. No hagas commit."
$herramientas = 'Read,Write,Edit,Glob,Grep,Bash(python *),Bash(_sistema/herramientas/.venv/Scripts/python.exe *),Bash(ffmpeg *),Bash(ffprobe *),Bash(npm *),Bash(npx *),Bash(node *),Bash(git status*),Bash(git diff*)'
Set-Location $raiz
$inicio = Get-Date
claude -p $prompt --output-format json --permission-mode acceptEdits --allowedTools $herramientas | Out-File -FilePath $log -Encoding utf8
"FIN $Slice en $([int]((Get-Date) - $inicio).TotalSeconds) s -> $log" | Out-File -FilePath $log -Append -Encoding utf8
