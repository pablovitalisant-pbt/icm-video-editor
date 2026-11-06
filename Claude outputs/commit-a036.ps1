# Commit y push de A-036 (autoevaluacion de B10c) y de lo pendiente desde el 2026-10-05.
# Correr en pwsh en tu PC. Se detiene si verificar.py no da OK o si algo falla.
$ErrorActionPreference = 'Stop'
$icm  = 'C:\Users\pablo\Documents\icm-video-editor'
$cons = 'C:\Users\pablo\Documents\icm-video-editor-construccion'
$firma = "`n`nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`nClaude-Session: https://claude.ai/code/session_013ieJsxxKz4si3EJWpqKQNL"

# 1. verificar.py tiene que dar OK
$v = & python "$cons\verificar.py" 2>&1
$v | Select-Object -Last 3
if (-not ($v | Select-Object -Last 1 | Select-String -SimpleMatch 'OK')) { throw 'verificar.py no dio OK: no se hace commit' }

# 2. ICM: solo lo de estos trabajos (lo que dejaste fuera de git sigue fuera)
Set-Location $icm
git add -- ACUERDOS.md CLAUDE.md CONTEXT.md `
  _sistema/graficos `
  _sistema/herramientas/CONTEXT.md _sistema/herramientas/autoeval.py _sistema/herramientas/autoeval_veredicto.py `
  _sistema/herramientas/vista_tiempo.py _sistema/herramientas/franjas.py _sistema/herramientas/limpiar_video.py `
  _sistema/herramientas/movimiento.py _sistema/herramientas/qa_graficos.py _sistema/herramientas/vuelta_graficos.py `
  _sistema/herramientas/tests/test_autoeval.py _sistema/herramientas/tests/test_vista_tiempo.py `
  _sistema/herramientas/tests/test_franjas.py _sistema/herramientas/tests/test_limpiar_video.py `
  _sistema/herramientas/tests/test_movimiento.py _sistema/herramientas/tests/test_qa_graficos.py `
  _sistema/herramientas/tests/test_vuelta_graficos.py `
  _sistema/hyperframes/CONTEXT.md _sistema/hyperframes/cajas.mjs `
  etapas `
  estilos/graficos/glass-morphism `
  videos/pbravo-ortodoncia-reel
'--- ICM, lo que entra:'; git diff --cached --stat | Select-Object -Last 1
git commit -m ("A-036: B10c pasa a autoevaluacion con tope de 3 pasadas (S-096 a S-099); bloques medio vacios (S-093 a S-095); estilo glass-morphism; video pbravo-ortodoncia-reel" + $firma)
git push

# 3. Construccion
Set-Location $cons
git add -- ESTADO.md BITACORA.md slices
'--- Construccion, lo que entra:'; git diff --cached --stat | Select-Object -Last 1
git commit -m ("A-036 y S-093 a S-099: contratos, estado y bitacora" + $firma)
git push

'--- Quedan sin commit (a proposito):'
Set-Location $icm; git status --short
Set-Location $cons; git status --short
