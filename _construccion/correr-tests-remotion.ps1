# Corre la suite de tests de Remotion en segundo plano (tarda mas que el puente de ~60 s).
# Lanzar con Invoke-CimMethod Win32_Process Create (ver RELEVO.md, Entorno).
# Resultado: _sistema/remotion/out/tests.log; la ultima linea es "FIN <codigo> <segundos> s".
$raiz = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
Set-Location $raiz
$log = Join-Path $raiz '_sistema\remotion\out\tests.log'
New-Item -ItemType Directory -Force (Split-Path $log) | Out-Null
$t0 = Get-Date
& "$raiz\_sistema\herramientas\.venv\Scripts\python.exe" -m unittest discover -s _sistema/remotion/tests -v *> $log
$codigo = $LASTEXITCODE
$s = [int]((Get-Date) - $t0).TotalSeconds
Add-Content -Path $log -Value "FIN $codigo $s s"
