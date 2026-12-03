@echo off
rem Doble clic: instala todo lo que el ICM necesita (solo ASCII en este archivo).
where pwsh >nul 2>&1 && (set "PS=pwsh") || (set "PS=powershell")
%PS% -NoProfile -ExecutionPolicy Bypass -File "%~dp0_sistema\instalar\instalar.ps1" %*
set "RC=%ERRORLEVEL%"
echo.
echo Presiona una tecla para cerrar...
pause >nul
exit /b %RC%
