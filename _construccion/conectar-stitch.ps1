# Conecta Google Stitch (servidor MCP oficial) a Claude Code / claude-deep, solo para la carpeta del ICM
# (alcance "local": queda en la configuracion de Claude Code del usuario, asociada a esta carpeta).
# La clave se lee de .env (STITCH_API_KEY o ATISTCH_API) y no se imprime.
# Uso: pwsh -NoProfile -File C:\Users\pablo\Documents\icm-video-editor\_construccion\conectar-stitch.ps1
$ErrorActionPreference = 'Stop'
$raiz = Split-Path $PSScriptRoot -Parent
$clave = $null
Get-Content (Join-Path $raiz '.env') | ForEach-Object { if ($_ -match '^\s*(STITCH_API_KEY|ATISTCH_API|STITCH_API)\s*=\s*(.*)$') { $clave = $Matches[2].Trim().Trim('"', "'") } }
if (-not $clave) { throw 'No encontre la clave de Stitch en .env (STITCH_API_KEY)' }
Set-Location $raiz
claude mcp remove stitch -s local 2>$null | Out-Null
claude mcp add --transport http stitch https://stitch.googleapis.com/mcp --header "X-Goog-Api-Key: $clave" -s local | Out-Null
claude mcp list | Select-String -Pattern '^stitch' | ForEach-Object { ($_.Line -replace 'X-Goog-Api-Key:\s*\S+', 'X-Goog-Api-Key: ***') }
'Listo: Stitch conectado para esta carpeta.'
