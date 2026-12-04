# Instalador del ICM (S-167): deja la carpeta lista en un Windows 10/11. Idempotente.
# Uso: INSTALAR.cmd (doble clic), o instalar.ps1 [-Verificar] [-SinMusicaIA] [-Solo programas,python,node,modelos,efectos,kit,claves]
# Solo ASCII en este archivo: Windows PowerShell 5.1 lee mal el UTF-8 sin BOM.
param(
  [switch]$Verificar,
  [switch]$BuscarWinget,   # solo imprime la ruta de winget que se usaria (para el test)
  [string[]]$Solo,
  [string]$Raiz = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path,
  [string]$ArchivoModelos = (Join-Path $PSScriptRoot 'modelos.json'),
  [string]$CarpetaModelos,
  [switch]$SinMusicaIA,    # el kit sin ACE-Step (musica local, lo mas pesado)
  [string]$KitJson,
  [string]$KitRaiz,        # carpeta del kit (para el test: no toca MG_ROOT de usuario)
  [string]$Log,
  [string]$Perfil,         # perfil.json (para el test; por defecto el de _sistema\kit)
  [string]$Destino = (Join-Path $env:SystemDrive 'ICM'),   # adonde se copia el ICM si esta en OneDrive o su ruta es larga
  [string]$CarpetaOneDrive = $env:OneDrive,
  [int]$LibreMinGB = 15,
  [switch]$SinPolitica,    # solo para tests: no toca la politica de ejecucion del PC
  [switch]$PlanKit,        # solo imprime el plan del kit (para el test)
  [string]$PoliticaLista   # solo para el test: 'Scope=Valor,...' -> cambiar | avisar | nada
)
$ErrorActionPreference = 'Continue'   # en PowerShell 5.1 el stderr de un programa con Stop corta el script; Paso y Corre lo manejan
$ProgressPreference = 'SilentlyContinue'
[Console]::OutputEncoding = [Text.Encoding]::UTF8
if (-not $Perfil) { $Perfil = Join-Path $Raiz '_sistema\kit\perfil.json' }
$cfg = $null; if (Test-Path $Perfil) { $cfg = Get-Content $Perfil -Raw -Encoding UTF8 | ConvertFrom-Json }
$ligero = $cfg -and $cfg.perfil -eq 'ligero'
$sinMusicaPorPerfil = $cfg -and ($cfg.musica_ia -eq $false)
if ($sinMusicaPorPerfil) { $SinMusicaIA = [switch]$true }
function Kit-Solo { $s = 'self,bart-motion-graphics,earshot'; if (-not $SinMusicaIA) { $s += ',ace-step' }; $s }
function Politica-Accion($l) {   # Process no cuenta: es solo de esta consola
  if (($l.MachinePolicy -and $l.MachinePolicy -ne 'Undefined') -or ($l.UserPolicy -and $l.UserPolicy -ne 'Undefined')) { return 'avisar' }
  $ef = 'Undefined'
  foreach ($k in 'CurrentUser', 'LocalMachine') { if ($l[$k] -and $l[$k] -ne 'Undefined') { $ef = $l[$k]; break } }
  if ('Restricted', 'Undefined', 'AllSigned' -contains $ef) { 'cambiar' } else { 'nada' }
}
function En-Carpeta($ruta, $base) {
  if (-not $base) { return $false }
  $r = $ruta.TrimEnd('\', '/') + '\'; $b = $base.TrimEnd('\', '/') + '\'
  $r.StartsWith($b, [StringComparison]::OrdinalIgnoreCase)
}
function En-OneDrive($ruta) { foreach ($b in $CarpetaOneDrive, $env:OneDriveConsumer, $env:OneDriveCommercial) { if (En-Carpeta $ruta $b) { return $true } }; $false }
if ($PlanKit) { Kit-Solo; exit 0 }
if ($PoliticaLista) {
  $h = @{}; foreach ($par in $PoliticaLista -split ',') { $kv = $par -split '=', 2; $h[$kv[0]] = $kv[1] }
  Politica-Accion $h; exit 0
}
if (-not $CarpetaModelos) { $CarpetaModelos = Join-Path $Raiz '_sistema\herramientas\modelos' }
if (-not $KitJson) { $KitJson = Join-Path $Raiz '_sistema\kit\kit.json' }
if (-not $Log) { $Log = Join-Path $Raiz ('_sistema\instalar\instalar-{0:yyyyMMdd-HHmmss}.log' -f (Get-Date)) }
New-Item -ItemType Directory -Force (Split-Path $Log) | Out-Null
$Py = Join-Path $Raiz '_sistema\herramientas\.venv\Scripts\python.exe'
$tabla = New-Object System.Collections.ArrayList
$falta = New-Object System.Collections.ArrayList

function Di($est, $msg, $nombre) {
  $l = "[$est] $msg"
  Write-Host $l
  Add-Content -Path $Log -Value $l -Encoding UTF8
  if ($nombre) { [void]$tabla.Add([pscustomobject]@{ Parte = $nombre; Estado = $est }) }
  if ($est -eq 'X' -and $nombre) { [void]$falta.Add($nombre) }
}
function Corre($exe, $argumentos) {   # se ve el avance (torch y whisperx tardan minutos) y queda en el log
  $ErrorActionPreference = 'Continue'
  & $exe @argumentos 2>&1 | ForEach-Object { Write-Host $_; Add-Content -Path $Log -Value "$_" -Encoding UTF8 }
  if ($LASTEXITCODE -ne 0) { throw "$exe termino con codigo $LASTEXITCODE" }
}
function Quiero($p) { (-not $Solo) -or ($Solo -contains $p) }
function Paso($grupo, $nombre, [scriptblock]$ok, [scriptblock]$hacer) {
  if (-not (Quiero $grupo)) { return }
  if (& $ok) { Di 'OK' "$nombre ya estaba" $nombre; return }
  if ($Verificar) { Di 'X' "$nombre falta" $nombre; return }
  Di '..' "instalando $nombre"
  try { & { $ErrorActionPreference = 'Stop'; & $hacer } } catch { Di 'X' "$nombre : $_" $nombre; return }
  if (& $ok) { Di 'OK' "$nombre listo" $nombre } else { Di 'X' "$nombre no quedo listo" $nombre }
}
function Cmd-Existe($n) { [bool](Get-Command $n -ErrorAction SilentlyContinue) }
function Version-Min($exe, $argumentos, $min) {
  if (-not (Cmd-Existe $exe)) { return $false }
  $m = [regex]::Match((& $exe @argumentos 2>&1 | Out-String), '(\d+)\.(\d+)')
  $m.Success -and ([version]$m.Value -ge [version]$min)
}
function Actualizar-Path { $env:Path = [Environment]::GetEnvironmentVariable('Path', 'Machine') + ';' + [Environment]::GetEnvironmentVariable('Path', 'User') }
function Busca-Winget {   # winget puede existir sin estar en el PATH de la consola: se mira tambien en WindowsApps
  $c = Get-Command winget -CommandType Application -ErrorAction SilentlyContinue
  if ($c) { return $c.Source }
  $r = Join-Path $env:LOCALAPPDATA 'Microsoft\WindowsApps\winget.exe'
  if (Test-Path $r) { $r }
}
function Instala-Winget($id) {
  $w = Busca-Winget
  if (-not $w) {
    Di 'X' 'winget no esta: instala "App Installer" desde Microsoft Store (o actualiza Windows) y vuelve a correr INSTALAR.cmd' 'winget'
    Terminar
  }
  Di '..' "winget encontrado en $w"
  Corre $w @('install', '--id', $id, '-e', '--silent', '--accept-package-agreements', '--accept-source-agreements')
  Actualizar-Path
}
function Chrome { @("$env:ProgramFiles\Google\Chrome\Application\chrome.exe", "${env:ProgramFiles(x86)}\Google\Chrome\Application\chrome.exe", "$env:LOCALAPPDATA\Google\Chrome\Application\chrome.exe") | Where-Object { Test-Path $_ } }
function Sin-Suspension([bool]$si) {   # ES_CONTINUOUS | ES_SYSTEM_REQUIRED; sin administrador ni cambiar el plan de energia
  try {
    if (-not ('IcmEnergia' -as [type])) { Add-Type -Name IcmEnergia -MemberDefinition '[DllImport("kernel32.dll")] public static extern uint SetThreadExecutionState(uint f);' }
    [void][IcmEnergia]::SetThreadExecutionState($(if ($si) { 2147483649 } else { 2147483648 }))
  } catch { }
}
function Terminar {
  Sin-Suspension $false
  if ($tabla.Count) { ($tabla | Format-Table -AutoSize | Out-String).TrimEnd() | ForEach-Object { Write-Host $_; Add-Content -Path $Log -Value $_ -Encoding UTF8 } }
  if ($falta.Count) { Di '!' ('ICM INCOMPLETO: ' + (($falta | Select-Object -Unique) -join ', ')); exit 1 }
  Di 'OK' 'ICM LISTO'
  if ($ligero) { Write-Host "Falta: abre una consola en $Raiz, escribe claude, inicia sesion con tu cuenta de Claude y escribe: Inicia el ICM" }
  exit 0
}

if ($BuscarWinget) { Busca-Winget; exit 0 }
# Preflight (antes de instalar nada)
$so = Get-CimInstance Win32_OperatingSystem
$build = [Environment]::OSVersion.Version.Build
$libreGB = [math]::Round(([IO.DriveInfo]::new([IO.Path]::GetPathRoot($Raiz)).AvailableFreeSpace) / 1GB, 1)
$ramLibre = [math]::Round($so.FreePhysicalMemory / 1MB, 1)
Di 'OK' "Windows $($so.Caption) build $build, $(if ([Environment]::Is64BitOperatingSystem) { '64' } else { '32' }) bits"
Di 'OK' ("RAM total {0} GB, libre {1} GB" -f [math]::Round($so.TotalVisibleMemorySize / 1MB, 1), $ramLibre)
Di 'OK' "Espacio libre en la unidad del ICM: $libreGB GB"
$admin = [bool]((whoami /groups 2>$null | Out-String) -match 'S-1-5-32-544')
if (-not $admin) { Di '!' 'esta cuenta no es administradora: winget pedira una clave de administrador' }
if ($ramLibre -lt 4) { Di '!' 'queda poca RAM libre: cierra programas y vuelve a correr si algo falla' }
if ($build -lt 17763) { Di '!' "Windows demasiado viejo (build $build, hace falta 17763 o mas)"; exit 1 }
if (-not [Environment]::Is64BitOperatingSystem) { Di '!' 'hace falta Windows de 64 bits'; exit 1 }
if ($libreGB -lt $LibreMinGB) { Di '!' "Espacio libre insuficiente: $libreGB GB, hacen falta $LibreMinGB GB"; exit 1 }
if ($sinMusicaPorPerfil) { Di '!' 'perfil ligero: sin musica con IA (no se instala ace-step)' }

# Carpeta fuera de OneDrive y corta
$mover = ($ligero -or $PSBoundParameters.ContainsKey('Destino')) -and ($Raiz -ne $Destino) -and ((En-OneDrive $Raiz) -or $Raiz.Length -gt 50)
if ($mover -and $Verificar) { Di 'X' 'la carpeta esta en OneDrive o es muy larga' 'carpeta'; $mover = $false }
if ($mover) {
  Di '..' "copiando el ICM a $Destino"
  & robocopy $Raiz $Destino /E /XD .venv node_modules .git /NFL /NDL /NJH /NJS /NP | ForEach-Object { Add-Content -Path $Log -Value "$_" -Encoding UTF8 }
  if ($LASTEXITCODE -ge 8) { Di '!' 'no se pudo copiar el ICM'; exit 1 }
  $fwd = @{} + $PSBoundParameters; $fwd['Raiz'] = $Destino
  & (Join-Path $Destino '_sistema\instalar\instalar.ps1') @fwd
  $cod = $LASTEXITCODE
  Write-Host "El ICM quedo en $Destino. Abre Claude Code en esa carpeta. La carpeta original ya no hace falta."
  exit $cod
}
Sin-Suspension $true

# Politica de ejecucion y desbloqueo
if (-not $Verificar) {
  if (-not $SinPolitica) {
    $l = @{}; Get-ExecutionPolicy -List | ForEach-Object { $l["$($_.Scope)"] = "$($_.ExecutionPolicy)" }
    switch (Politica-Accion $l) {
      'cambiar' { try { Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned -Force; Di 'OK' 'politica de ejecucion: RemoteSigned (usuario actual)' } catch { Di '!' "no se pudo cambiar la politica: $_" } }
      'avisar' { Di '!' 'la politica de ejecucion la fija el administrador: no se cambia' }
    }
  }
  Get-ChildItem $Raiz -Recurse -File -Force -ErrorAction SilentlyContinue | Where-Object { $_.FullName -notmatch '\\(\.venv|node_modules|\.git)\\' } | Unblock-File -ErrorAction SilentlyContinue
}
Write-Host "Carpeta del ICM: $Raiz"
Actualizar-Path

# a. Programas
Paso programas 'Git' { Cmd-Existe git } { Instala-Winget 'Git.Git' }
if ($cfg -and $cfg.claude_code -eq $true) { Paso programas 'Claude Code' { Cmd-Existe claude } { Instala-Winget 'Anthropic.ClaudeCode' } }
Paso programas 'uv' { Cmd-Existe uv } { Instala-Winget 'astral-sh.uv' }
Paso programas 'Python 3.13' { (Cmd-Existe uv) -and ((& uv python find 3.13 2>$null) -and $LASTEXITCODE -eq 0) } { Instala-Winget 'Python.Python.3.13' }
Paso programas 'Node.js' { Version-Min node @('-v') '20.0' } { Instala-Winget 'OpenJS.NodeJS.LTS' }
Paso programas 'FFmpeg' { (Cmd-Existe ffmpeg) -and (Cmd-Existe ffprobe) } { Instala-Winget 'Gyan.FFmpeg' }
Paso programas 'Google Chrome' { [bool](Chrome) } { Instala-Winget 'Google.Chrome' }

# b. Entorno de Python
$lock = Join-Path $Raiz '_sistema\herramientas\requirements.lock'
Paso python 'Entorno de Python' {
  (Test-Path $Py) -and (Test-Path $lock) -and ((& uv pip install --python $Py -r $lock --dry-run 2>&1 | Out-String) -match 'Would make no changes')
} {
  if (-not (Test-Path $Py)) { Corre 'uv' @('venv', (Join-Path $Raiz '_sistema\herramientas\.venv'), '--python', '3.13') }
  Corre 'uv' @('pip', 'install', '--python', $Py, '-r', $lock)
}

# c. Node
foreach ($d in 'remotion', 'hyperframes', 'flow') {
  $dir = Join-Path $Raiz "_sistema\$d"
  Paso node "npm $d" {
    $oculto = Join-Path $dir 'node_modules\.package-lock.json'
    (Test-Path $oculto) -and ((Get-Item $oculto).LastWriteTime -ge (Get-Item (Join-Path $dir 'package-lock.json')).LastWriteTime)
  } { Corre 'npm' @('ci', '--prefix', $dir) }
}
Paso node 'Navegador de Remotion' { Test-Path (Join-Path $Raiz '_sistema\remotion\node_modules\.remotion\chrome-headless-shell') } {
  Push-Location (Join-Path $Raiz '_sistema\remotion'); try { Corre 'npx' @('remotion', 'browser', 'ensure') } finally { Pop-Location }
}

# d. Modelos (los de modelos.json)
function Sha256($f) {   # .NET: Get-FileHash no siempre esta en Windows PowerShell 5.1
  $h = [Security.Cryptography.SHA256]::Create(); $s = [IO.File]::OpenRead($f)
  try { [BitConverter]::ToString($h.ComputeHash($s)).Replace('-', '') } finally { $s.Dispose() }
}
function Huella-Buena($m, $f) { (Test-Path $f) -and ((Get-Item $f).Length -eq $m.bytes) -and ((Sha256 $f) -eq $m.sha256) }
if (Quiero modelos) {
  foreach ($m in (Get-Content $ArchivoModelos -Raw -Encoding UTF8 | ConvertFrom-Json)) {
    $f = Join-Path $CarpetaModelos $m.nombre
    Paso modelos "Modelo $($m.nombre)" { Huella-Buena $m $f } {
      Remove-Item $f -Force -ErrorAction SilentlyContinue   # el archivo malo no se queda
      New-Item -ItemType Directory -Force $CarpetaModelos | Out-Null
      Write-Host "descargando $($m.nombre) ($([math]::Round($m.bytes / 1MB, 1)) MB)"
      Invoke-WebRequest -Uri $m.url -OutFile "$f.part"
      if (Huella-Buena $m "$f.part") { Move-Item "$f.part" $f } else { Remove-Item "$f.part" -Force; throw 'la huella de lo descargado no coincide' }
    }
  }
}

# e. Efectos de sonido
$kit = Join-Path $Raiz 'sonidos\efectos\kit.json'
Paso efectos 'Efectos de sonido' {
  (Test-Path $kit) -and -not (@((Get-Content $kit -Raw -Encoding UTF8 | ConvertFrom-Json).archivos.PSObject.Properties.Name) | Where-Object { -not (Test-Path (Join-Path $Raiz "sonidos\efectos\$_.wav")) })
} { Corre $Py @((Join-Path $Raiz '_sistema\herramientas\sfx_kit.py'), (Join-Path $Raiz 'sonidos\efectos'), '--semilla', '7') }

. (Join-Path $PSScriptRoot 'kit.ps1')   # f. kit de motion graphics (A-056)

# g. Claves (.env): nunca se muestran ni van al log; no se pisan las que ya estan
if (Quiero claves) {
  $env_ = Join-Path $Raiz '.env'
  foreach ($k in 'KIE_API', 'ATISTCH_API') {
    $txt = ''; if (Test-Path $env_) { $txt = [IO.File]::ReadAllText($env_) }
    if ($txt -match "(?m)^$k=\S") { Di 'OK' "$k ya estaba" $k; continue }
    $v = [Environment]::GetEnvironmentVariable("ICM_CLAVE_$k")   # para instalar sin preguntar
    if (-not $v -and -not $Verificar -and -not [Console]::IsInputRedirected) {   # sin teclado no se pregunta
      try { $v = [Net.NetworkCredential]::new('', (Read-Host "$k (Enter para omitir)" -AsSecureString)).Password } catch { $v = '' }
    }
    if ($v -and -not $Verificar) {
      if ($txt -and -not $txt.EndsWith("`n")) { $txt += "`n" }
      [IO.File]::WriteAllText($env_, "$txt$k=$v`n", (New-Object Text.UTF8Encoding $false))
      Di 'OK' "$k guardada"
    } elseif ($k -eq 'KIE_API') { Di '!' 'KIE_API vacia: sin b-roll IA' } else { Di '!' 'ATISTCH_API vacia (opcional)' }
  }
}

# h. Prueba de humo (sin material de nadie)
function Humo($nombre, [scriptblock]$prueba) {
  $r = $false; try { $r = [bool](& $prueba) } catch { }
  if ($r) { Di 'OK' "$nombre responde" $nombre } else { Di 'X' "$nombre no responde" $nombre }
}
if (Quiero verificar) {
  Humo 'ffprobe' { & ffprobe -version *> $null; $LASTEXITCODE -eq 0 }
  Humo 'ffmpeg' { & ffmpeg -version *> $null; $LASTEXITCODE -eq 0 }
  Humo 'Python: cv2, mediapipe, whisperx, torch' { if (-not (Test-Path $Py)) { return $false }; & $Py -c 'import cv2, mediapipe, whisperx, torch' *> $null; $LASTEXITCODE -eq 0 }
  Humo 'Motor de graficos' { $o = & node (Join-Path $Raiz '_sistema\motor\render.mjs') 2>&1 | Out-String; $o -match 'falta la carpeta' }
}
Terminar
