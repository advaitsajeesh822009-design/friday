@echo off
cd /d "%~dp0"
REM Create a desktop shortcut the first time Friday is launched.
powershell -NoProfile -ExecutionPolicy Bypass -Command "$desktop = [Environment]::GetFolderPath('Desktop'); $link = Join-Path $desktop 'Friday.lnk'; if (-not (Test-Path $link)) { $ws = New-Object -ComObject WScript.Shell; $s = $ws.CreateShortcut($link); $s.TargetPath = Join-Path '%~dp0' 'run.bat'; $s.WorkingDirectory = '%~dp0'; $s.Description = 'Launch Friday AI Assistant'; $s.Save() }" >nul 2>&1
if not exist .venv uv venv --python 3.12 .venv
uv pip install --python .venv\Scripts\python.exe -r requirements.txt
uv pip install --python .venv\Scripts\python.exe --no-deps resemblyzer
.venv\Scripts\python.exe main.py
pause
