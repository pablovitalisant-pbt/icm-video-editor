# Corre una suite de tests en segundo plano (tardan mas que el puente de ~60 s).
# Lanzar con Invoke-CimMethod Win32_Process Create (ver RELEVO.md, Entorno).
# -Suite remotion (por defecto) o herramientas. Resultado: _sistema/remotion/out/tests.log
# (o tests-herramientas.log); la ultima linea es "FIN <codigo> <segundos> s".
param([string]$Suite = 'remotion')
$raiz = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
Set-Location $raiz
$nombre = if ($Suite -eq 'herramientas') { 'tests-herramientas.log' } else { 'tests.log' }
$log = Join-Path $raiz "_sistema\remotion\out\$nombre"
New-Item -ItemType Directory -Force (Split-Path $log) | Out-Null
$t0 = Get-Date
& "$raiz\_sistema\herramientas\.venv\Scripts\python.exe" -m unittest discover -s "_sistema/$Suite/tests" -v *> $log
$codigo = $LASTEXITCODE
$s = [int]((Get-Date) - $t0).TotalSeconds
Add-Content -Path $log -Value "FIN $codigo $s s"
