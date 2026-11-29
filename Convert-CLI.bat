@echo off
cd /d "%~dp0"
if "%~1"=="" (
  echo Usage: Convert-CLI.bat --rom "C:\path\sm64.z64" --rom "C:\path\smash.z64" --out D:\
  pause
  exit /b 1
)
"python\python.exe" "app\convert.py" %*
pause
