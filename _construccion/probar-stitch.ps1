# Prueba de Google Stitch por su servidor MCP (https://stitch.googleapis.com/mcp) sin pasar por un cliente MCP:
# crea un proyecto, genera una pantalla desde un texto y trae sus detalles. La clave se lee de .env (raiz del ICM),
# nunca se imprime ni se copia a otro archivo.
# Uso: pwsh -NoProfile -File C:\Users\pablo\Documents\icm-video-editor\_construccion\probar-stitch.ps1 -PromptArchivo <txt UTF-8> [-Titulo <titulo>] [-ProyectoId <id>] [-EditarPantallaId <id>]
# Salida: _sistema\remotion\out\stitch-<paso>.json y un resumen en stitch.log
param([Parameter(Mandatory = $true)][string]$PromptArchivo, [string]$Titulo = 'ICM video editor - prueba', [string]$ProyectoId = '', [string]$Modelo = 'GEMINI_3_8_FLASH', [string]$EditarPantallaId = '')
$ErrorActionPreference = 'Stop'
$Prompt = Get-Content -Raw -Encoding utf8 $PromptArchivo
$raiz = Split-Path $PSScriptRoot -Parent
$out = Join-Path $raiz '_sistema\remotion\out'
$log = Join-Path $out 'stitch.log'
$clave = $null
Get-Content (Join-Path $raiz '.env') | ForEach-Object { if ($_ -match '^\s*(STITCH_API_KEY|ATISTCH_API|STITCH_API)\s*=\s*(.*)$') { $clave = $Matches[2].Trim().Trim('"', "'") } }
if (-not $clave) { throw 'No encontre la clave de Stitch en .env (STITCH_API_KEY)' }
$url = 'https://stitch.googleapis.com/mcp'
$cab = @{ 'X-Goog-Api-Key' = $clave; 'Accept' = 'application/json, text/event-stream' }
$script:n = 0
function Llamar($herramienta, $argumentos, $paso) {
  $script:n++
  $cuerpo = @{ jsonrpc = '2.0'; id = $script:n; method = 'tools/call'; params = @{ name = $herramienta; arguments = $argumentos } } | ConvertTo-Json -Depth 20 -Compress
  $i = Get-Date
  $r = Invoke-WebRequest -UseBasicParsing -Method Post -Uri $url -Headers $cab -ContentType 'application/json; charset=utf-8' -Body ([Text.Encoding]::UTF8.GetBytes($cuerpo)) -TimeoutSec 900
  $f = Join-Path $out "stitch-$paso.json"
  $r.Content | Out-File -FilePath $f -Encoding utf8
  "$paso ($herramienta): $([int]((Get-Date) - $i).TotalSeconds) s -> $f" | Out-File -FilePath $log -Append -Encoding utf8
  return ($r.Content | ConvertFrom-Json)
}
"INICIO $(Get-Date -Format s)" | Out-File -FilePath $log -Encoding utf8
try {
  if (-not $ProyectoId) {
    $p = Llamar 'create_project' @{ title = $Titulo } 'proyecto'
    $txt = ($p.result.content | Where-Object { $_.type -eq 'text' } | Select-Object -First 1).text
    if ($txt -match 'projects/(\d+)') { $ProyectoId = $Matches[1] }
    "proyecto: $ProyectoId" | Out-File -FilePath $log -Append -Encoding utf8
  }
  if ($EditarPantallaId) {
    $g = Llamar 'edit_screens' @{ projectId = $ProyectoId; selectedScreenIds = @($EditarPantallaId); prompt = $Prompt; deviceType = 'MOBILE'; modelId = $Modelo } 'edicion'
  } else {
    $g = Llamar 'generate_screen_from_text' @{ projectId = $ProyectoId; prompt = $Prompt; deviceType = 'MOBILE'; modelId = $Modelo } 'pantalla'
  }
  $l = Llamar 'list_screens' @{ projectId = $ProyectoId } 'pantallas'
  "FIN OK" | Out-File -FilePath $log -Append -Encoding utf8
} catch {
  $m = $_.Exception.Message
  if ($_.ErrorDetails) { $m += ' | ' + $_.ErrorDetails.Message }
  "ERROR: $m" | Out-File -FilePath $log -Append -Encoding utf8
}
