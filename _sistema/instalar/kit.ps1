# f. Kit de motion graphics (A-056): vive fuera del ICM, en la version fija de kit.json
function Kit-Falla($m) { Di 'X' "kit: $m" 'kit' }
function Kit-Tiene($skill, $commit) {
  & git -C $skill cat-file -e "$commit^{commit}" 2>$null
  $LASTEXITCODE -eq 0
}
function Kit-Verifica($mg, $desde) {
  if (-not (Test-Path $Py)) { Kit-Falla 'no hay Python del entorno para kit.py'; return }
  $j = (& $Py (Join-Path $Raiz '_sistema\herramientas\kit.py') --json --raiz $mg 2>$null | Out-String)
  try { $r = $j | ConvertFrom-Json } catch { Kit-Falla 'kit.py no respondio'; return }
  if ($r.ok) { Di 'OK' "kit $($r.commit_instalado.Substring(0, 8)) $desde" 'kit' } else { Kit-Falla (@($r.problemas) -join '; ') }
}
function Kit-Instala($mg, $skill, $kj, $bundle) {
  $hay = Test-Path $bundle
  if (-not (Test-Path (Join-Path $skill '.git'))) {
    $origen = if ($hay) { $bundle } else { $kj.repo }
    Di '..' "clonando $origen"
    try { New-Item -ItemType Directory -Force $mg | Out-Null; Corre 'git' @('clone', $origen, $skill) } catch { Kit-Falla "no se pudo clonar $origen"; return }
  }
  if ((& git -C $skill rev-parse HEAD 2>$null) -ne $kj.commit) {
    if (& git -C $skill status --porcelain --untracked-files=no) { Kit-Falla "cambios sin guardar en $skill"; return }
    try {
      if ($hay) { Corre 'git' @('-C', $skill, 'fetch', $bundle) }
      if (-not (Kit-Tiene $skill $kj.commit)) { Corre 'git' @('-C', $skill, 'fetch') }
      Corre 'git' @('-C', $skill, 'checkout', '--detach', $kj.commit)
    } catch { Kit-Falla "no se pudo dejar el commit $($kj.commit.Substring(0, 8))"; return }
  }
  if (-not $KitRaiz -and [Environment]::GetEnvironmentVariable('MG_ROOT', 'User') -ne $mg) { [Environment]::SetEnvironmentVariable('MG_ROOT', $mg, 'User') }
  $solo = Kit-Solo
  $sal = & (Get-Process -Id $PID).Path -NoProfile -ExecutionPolicy Bypass -File (Join-Path $skill 'install.ps1') -Root $mg -Only $solo 2>&1 | ForEach-Object { Write-Host $_; Add-Content -Path $Log -Value "$_" -Encoding UTF8; "$_" }
  $mal = @($sal | Where-Object { $_ -match '\bFAIL\b|^\s*\[X\]' })
  if ($mal) { Kit-Falla $mal[0].Trim() }
}
if (Quiero kit) {
  $kj = Get-Content $KitJson -Raw -Encoding UTF8 | ConvertFrom-Json
  $bundle = Join-Path $Raiz '_kit\motion-graphics-pbt.bundle'
  $mg = $KitRaiz
  if (-not $mg) { $mg = [Environment]::GetEnvironmentVariable('MG_ROOT', 'User') }
  $docs = [Environment]::GetFolderPath('MyDocuments')
  if (-not $mg -and ($ligero -or (En-OneDrive $docs))) { $mg = Join-Path $env:SystemDrive 'ICM-kit' }   # fuera de OneDrive
  if (-not $mg) { $mg = Join-Path $docs 'motion-graphics' }
  $antes = $falta.Count
  if (-not $Verificar) { Kit-Instala $mg (Join-Path $mg 'skill') $kj $bundle }
  if ($falta.Count -eq $antes) {
    $desde = if (Test-Path $bundle) { '(desde el paquete)' } else { "(desde $($kj.repo))" }
    Kit-Verifica $mg $desde
  }
}
