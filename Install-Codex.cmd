@echo off
cd /d "%~dp0"
where codex >nul 2>nul
if errorlevel 1 (
  echo Install the Codex CLI first or open START-HERE.html for the example.
  pause
  exit /b 1
)
if not exist ".codex-plugin\plugin.json" (
  echo Extract docs\ICPP-Studio.zip in an empty folder and run this installer there.
  pause
  exit /b 1
)
echo This adds ICPP Studio from the current folder to the local Codex marketplace.
call codex plugin marketplace add . && call codex plugin add icpp-studio@icpp-local && echo Start a new Codex session and ask ICPP Studio for the full demo.
pause
