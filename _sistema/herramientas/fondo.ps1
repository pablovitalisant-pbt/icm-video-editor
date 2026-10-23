# fondo.ps1 (S-045): lanza un comando largo desprendido de la consola, con toda su
# salida a un log, y permite esperarlo desde otra llamada.
#
# Lanzar: pwsh -NoProfile -ExecutionPolicy Bypass -File fondo.ps1 -Log <ruta.log> -Comando '<comando>'
# Esperar: pwsh -NoProfile -ExecutionPolicy Bypass -File fondo.ps1 -Log <ruta.log> -Esperar <segundos>
#
# -Sesion (S-160): lanza con Start-Process oculto, dentro de la sesion de Windows del
# usuario, en vez de WMI. Usarlo cuando el comando abre Chrome con una sesion de Google
# (Flow): lanzado por WMI, Chrome no ve esa sesion.
#
# Salidas estables (las etapas las leen):
#   EN MARCHA pid <pid> log <ruta absoluta>   (modo lanzar; codigo 0)
#   INICIO <fecha ISO> <comando>              (primera linea del log)
#   FIN <codigo> <segundos> s                 (ultima linea del log)
#   SIGUE <ruta>                              (modo esperar; codigo 2)
#   NO HAY LOG <ruta>                         (modo esperar; codigo 3)
#
# Solo PowerShell 7 y biblioteca estandar. Archivo ASCII: sin tildes ni enie.

param(
    [string]$Log,
    [string]$Comando,
    [int]$Esperar = 0,
    [switch]$Sesion
)

$tieneLog = $PSBoundParameters.ContainsKey('Log')
$tieneComando = $PSBoundParameters.ContainsKey('Comando')
$tieneEsperar = $PSBoundParameters.ContainsKey('Esperar')

if (-not $tieneLog -or ($tieneComando -eq $tieneEsperar)) {
    Write-Output "USO: fondo.ps1 -Log <ruta.log> -Comando '<comando>'"
    Write-Output "     fondo.ps1 -Log <ruta.log> -Esperar <segundos>"
    exit 2
}

$rutaLog = $ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($Log)

if ($tieneComando) {
    # --- modo lanzar ---
    $carpeta = Split-Path -Parent $rutaLog
    if ($carpeta -and -not (Test-Path -LiteralPath $carpeta)) {
        New-Item -ItemType Directory -Path $carpeta -Force | Out-Null
    }
    # Reescribe el log ANTES de lanzar: un FIN de una corrida anterior no se confunde.
    $inicio = "INICIO " + (Get-Date).ToString('s') + " " + $Comando
    Set-Content -LiteralPath $rutaLog -Encoding utf8 -Value $inicio

    # El hijo corre por -EncodedCommand: sin comillas anidadas ni problemas de escape.
    $plantilla = @'
$log = '__LOG__'
$comando = '__COMANDO__'
# La salida de los programas nativos (python, ffmpeg, node) va en UTF-8: decodificarla
# igual. Sin esto pwsh usa el code page OEM y las tildes y la enie salen cambiadas.
try { [Console]::OutputEncoding = [System.Text.Encoding]::UTF8 } catch { }
$env:PYTHONIOENCODING = 'utf-8'
$inicio = Get-Date
$fallo = $false
try {
    # [scriptblock]::Create + *>&1: con Invoke-Expression la redireccion no llega al
    # stderr de los programas nativos de adentro y esas lineas se pierden.
    & ([scriptblock]::Create($comando)) *>&1 | ForEach-Object { Add-Content -LiteralPath $log -Value $_ -Encoding utf8 }
} catch {
    Add-Content -LiteralPath $log -Value ('ERROR ' + $_.Exception.Message) -Encoding utf8
    $fallo = $true
}
$codigo = 0
if ($LASTEXITCODE -ne $null) { $codigo = [int]$LASTEXITCODE }
elseif ($fallo) { $codigo = 1 }
$seg = [int]((Get-Date) - $inicio).TotalSeconds
Add-Content -LiteralPath $log -Value ("FIN $codigo $seg s") -Encoding utf8
'@
    $hijo = $plantilla.Replace('__LOG__', $rutaLog.Replace("'", "''")).Replace(
        '__COMANDO__', $Comando.Replace("'", "''"))
    $encoded = [Convert]::ToBase64String([System.Text.Encoding]::Unicode.GetBytes($hijo))
    $exe = (Get-Process -Id $PID).Path
    $linea = '"{0}" -NoProfile -ExecutionPolicy Bypass -EncodedCommand {1}' -f $exe, $encoded

    if ($Sesion) {
        $p = Start-Process -FilePath $exe -WindowStyle Hidden -PassThru `
            -WorkingDirectory (Get-Location).Path `
            -ArgumentList '-NoProfile', '-ExecutionPolicy', 'Bypass', '-EncodedCommand', $encoded
        Write-Output ("EN MARCHA pid " + $p.Id + " log " + $rutaLog)
        exit 0
    }

    # ShowWindow = 0: el hijo no abre ventana de terminal (S-068). Sin esto, cada
    # lanzamiento abre una ventana de Windows Terminal y una de pseudoconsola.
    $arranque = New-CimInstance -ClassName Win32_ProcessStartup -ClientOnly -Property @{
        ShowWindow = [uint16]0
    }
    $r = Invoke-CimMethod -ClassName Win32_Process -MethodName Create -Arguments @{
        CommandLine               = $linea
        CurrentDirectory          = (Get-Location).Path
        ProcessStartupInformation = $arranque
    }
    if ($r.ReturnValue -ne 0) {
        Write-Output ("FALLO al lanzar: ReturnValue " + $r.ReturnValue)
        exit 1
    }
    Write-Output ("EN MARCHA pid " + $r.ProcessId + " log " + $rutaLog)
    exit 0
}

# --- modo esperar ---
$limite = (Get-Date).AddSeconds($Esperar)
while ($true) {
    if (Test-Path -LiteralPath $rutaLog) {
        $fin = Select-String -LiteralPath $rutaLog -Pattern '^FIN ' | Select-Object -First 1
        if ($fin) {
            $codigo = [int](($fin.Line -split ' ')[1])
            Get-Content -LiteralPath $rutaLog -Tail 5 | ForEach-Object { Write-Output $_ }
            exit ([int]($codigo -ne 0))
        }
    }
    $restante = ($limite - (Get-Date)).TotalSeconds
    if ($restante -le 0) { break }
    Start-Sleep -Milliseconds ([int]([math]::Min(2000, $restante * 1000)))
}

if (-not (Test-Path -LiteralPath $rutaLog)) {
    Write-Output ("NO HAY LOG " + $rutaLog)
    exit 3
}
Get-Content -LiteralPath $rutaLog -Tail 5 | ForEach-Object { Write-Output $_ }
Write-Output ("SIGUE " + $rutaLog)
exit 2
