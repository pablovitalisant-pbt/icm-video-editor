# Prueba que puede hacer el agente claude-deep (Claude Code + DeepSeek) en modo headless:
# leer una imagen, buscar en la web y leer una pagina. Usa las lineas $env: de la funcion
# claude-deep del perfil de pwsh SIN modificarlo y sin copiar la clave al ICM (igual que lanzar-slice.ps1).
# Uso: pwsh -NoProfile -File C:\Users\pablo\Documents\icm-video-editor\_construccion\probar-agente.ps1 -Imagen <ruta png>
# Salida: _sistema\remotion\out\probar-agente-<prueba>.json (respuesta de claude -p) y un resumen en probar-agente.log
param([Parameter(Mandatory = $true)][string]$Imagen, [string[]]$Pruebas = @('imagen','busqueda','pagina','pixabay','consola'))
$ErrorActionPreference = 'Stop'
$raiz = Split-Path $PSScriptRoot -Parent
$perfil = Join-Path $env:USERPROFILE 'Documents\PowerShell\Microsoft.PowerShell_profile.ps1'
$cuerpo = [regex]::Match((Get-Content $perfil -Raw), '(?s)function\s+claude-deep\s*\{(.*?)\n\}').Groups[1].Value
if (-not $cuerpo) { throw "No encontre la funcion claude-deep en $perfil" }
$lineasEnv = ($cuerpo -split "`n") | Where-Object { $_ -match '^\s*\$env:' }
Invoke-Expression ($lineasEnv -join "`n")
Set-Location $raiz
$out = Join-Path $raiz '_sistema\remotion\out'
$log = Join-Path $out 'probar-agente.log'
"INICIO $(Get-Date -Format s) modelo=$env:ANTHROPIC_MODEL" | Out-File -FilePath $log -Encoding utf8
$lista = @(
  @{ n = 'imagen'; t = 'Read'; p = "Usa la herramienta Read para abrir la imagen $Imagen. Responde solo: (1) si pudiste VER la imagen o no, (2) que palabras estan escritas dentro de la tarjeta naranja, (3) de que color es el fondo. Si no puedes ver imagenes, dilo literalmente." },
  @{ n = 'busqueda'; t = 'WebSearch'; p = 'Usa la herramienta WebSearch para buscar "Remotion latest version npm". Responde solo: si la herramienta funciono o dio error (copia el error), y la version que encontraste con su URL.' },
  @{ n = 'pagina'; t = 'WebFetch'; p = 'Usa la herramienta WebFetch con la URL https://www.remotion.dev/docs/sfx/whoosh y responde solo: si funciono o dio error (copia el error), y la linea de licencia del sonido.' },
  @{ n = 'pixabay'; t = 'WebFetch'; p = 'Usa la herramienta WebFetch con la URL https://pixabay.com/sound-effects/film-special-effects-simple-whoosh-382724/ y responde solo: si funciono o dio error (copia el error literal), el titulo, el autor y la cantidad de descargas que muestra la pagina.' },
  @{ n = 'consola'; t = 'Bash,PowerShell'; p = 'Primero di la lista exacta de nombres de herramientas que tienes. Despues usa tu herramienta de consola para correr: pwsh -NoProfile -Command "$PSVersionTable.PSVersion.ToString(); (Get-Location).Path"  y tambien: echo $0. Responde: que herramienta de consola usaste (nombre exacto), que shell es (bash, powershell, cmd), y la salida literal de cada comando o el error.' }
)
foreach ($x in ($lista | Where-Object { $Pruebas -contains $_.n })) {
  $f = Join-Path $out "probar-agente-$($x.n).json"
  $i = Get-Date
  claude -p $x.p --output-format json --permission-mode acceptEdits --allowedTools $x.t | Out-File -FilePath $f -Encoding utf8
  "FIN $($x.n) en $([int]((Get-Date) - $i).TotalSeconds) s -> $f" | Out-File -FilePath $log -Append -Encoding utf8
}
"FIN TODO" | Out-File -FilePath $log -Append -Encoding utf8
