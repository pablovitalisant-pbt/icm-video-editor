# Corre el HyperFrames instalado en esta carpeta (version fija en package.json),
# sin que se actualice solo y sin telemetria. Uso, desde la raiz del ICM:
#   pwsh -NoProfile -File _sistema\hyperframes\hf.ps1 <comando> [opciones]
# Ejemplo: pwsh -NoProfile -File _sistema\hyperframes\hf.ps1 lint videos\mi-video\graficos
$env:HYPERFRAMES_NO_UPDATE_CHECK = '1'
$env:HYPERFRAMES_NO_TELEMETRY = '1'
# Un render lanzado en segundo plano (fondo.ps1) no se cancela cuando termina el proceso que lo lanzo:
# sin esto HyperFrames corta a los ~90 s con render_cancelled_parent_exited (medido el 2026-10-03).
$env:HYPERFRAMES_RENDER_DETACHED = '1'
$bin = Join-Path $PSScriptRoot 'node_modules\hyperframes\bin\hyperframes.mjs'
if (-not (Test-Path $bin)) { Write-Error "Falta instalar: Set-Location _sistema\hyperframes; npm install"; exit 2 }
& node $bin @args
exit $LASTEXITCODE
