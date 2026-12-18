@echo off
setlocal
cd /d "%~dp0"
set "FRIDAY_DIR=%~dp0"
set "SHORTCUT_NAME=Friday.lnk"
powershell -NoProfile -ExecutionPolicy Bypass -Command "$ws = New-Object -ComObject WScript.Shell; $desktop = [Environment]::GetFolderPath('Desktop'); $s = $ws.CreateShortcut((Join-Path $desktop 'Friday.lnk')); $s.TargetPath = Join-Path $env:FRIDAY_DIR 'run.bat'; $s.WorkingDirectory = $env:FRIDAY_DIR; $s.Description = 'Launch Friday AI Assistant'; $s.Save()"
if errorlevel 1 (
  echo Could not create the desktop shortcut automatically.
  echo You can still run Friday by double-clicking run.bat.
  pause
  exit /b 1
)
echo Desktop shortcut created: Friday
 echo You can now launch Friday from your desktop anytime.
pause
