# Le pide una tarea a claude-deep (Claude Code + DeepSeek) en modo headless, desde la raiz del ICM.
# Usa las lineas $env: de la funcion claude-deep del perfil de pwsh SIN modificarlo y sin copiar la clave
# (igual que lanzar-slice.ps1).
# Uso: pwsh -NoProfile -File C:\Users\pablo\Documents\icm-video-editor\_construccion\pedir-a-claude-deep.ps1 -PromptArchivo <txt UTF-8> -Herramientas "PowerShell,Read" -Nombre <nombre>
# Salida: _sistema\remotion\out\pedido-<nombre>.json (respuesta de claude -p); ultima linea del .log: FIN <nombre> en N s
param([Parameter(Mandatory = $true)][string]$PromptArchivo, [Parameter(Mandatory = $true)][string]$Herramientas, [Parameter(Mandatory = $true)][string]$Nombre)
$ErrorActionPreference = 'Stop'
$raiz = Split-Path $PSScriptRoot -Parent
$perfil = Join-Path $env:USERPROFILE 'Documents\PowerShell\Microsoft.PowerShell_profile.ps1'
$cuerpo = [regex]::Match((Get-Content $perfil -Raw), '(?s)function\s+claude-deep\s*\{(.*?)\n\}').Groups[1].Value
if (-not $cuerpo) { throw "No encontre la funcion claude-deep en $perfil" }
$lineasEnv = ($cuerpo -split "`n") | Where-Object { $_ -match '^\s*\$env:' }
Invoke-Expression ($lineasEnv -join "`n")
Set-Location $raiz
# El pedido va en una sola linea (los saltos de linea se cambian por espacios).
$prompt = ((Get-Content -Raw -Encoding utf8 $PromptArchivo) -replace '\s*\r?\n\s*', ' ').Trim()
$out = Join-Path $raiz '_sistema\remotion\out'
$f = Join-Path $out "pedido-$Nombre.json"
$log = Join-Path $out "pedido-$Nombre.log"
$i = Get-Date
"INICIO $Nombre $(Get-Date -Format s)" | Out-File -FilePath $log -Encoding utf8
claude -p $prompt --output-format json --permission-mode acceptEdits --allowedTools $Herramientas | Out-File -FilePath $f -Encoding utf8
"FIN $Nombre en $([int]((Get-Date) - $i).TotalSeconds) s -> $f" | Out-File -FilePath $log -Append -Encoding utf8
