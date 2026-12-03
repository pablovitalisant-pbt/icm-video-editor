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
  [string]$Log
)
$ErrorActionPreference = 'Continue'   # en PowerShell 5.1 el stderr de un programa con Stop corta el script; Paso y Corre lo manejan
$ProgressPreference = 'SilentlyContinue'
[Console]::OutputEncoding = [Text.Encoding]::UTF8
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
function Terminar {
  if ($tabla.Count) { ($tabla | Format-Table -AutoSize | Out-String).TrimEnd() | ForEach-Object { Write-Host $_; Add-Content -Path $Log -Value $_ -Encoding UTF8 } }
  if ($falta.Count) { Di '!' ('ICM INCOMPLETO: ' + (($falta | Select-Object -Unique) -join ', ')); exit 1 }
  Di 'OK' 'ICM LISTO'; exit 0
}

if ($BuscarWinget) { Busca-Winget; exit 0 }
Write-Host "Carpeta del ICM: $Raiz"
Actualizar-Path

# a. Programas
Paso programas 'Git' { Cmd-Existe git } { Instala-Winget 'Git.Git' }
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
