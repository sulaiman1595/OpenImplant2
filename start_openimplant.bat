@echo off
rem OpenImplant: opens the page in the browser (this computer only). Leave this window open while you use the page.
cd /d "%~dp0"
if exist ".venv\Scripts\python.exe" (
  ".venv\Scripts\python.exe" -m openimplant ui
) else (
  python -m openimplant ui
)
if errorlevel 1 pause
