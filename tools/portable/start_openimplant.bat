@echo off
rem OpenImplant, portable folder: uses the Python inside this folder (python\python.exe) and no other.
rem Without arguments it opens the page in the browser (this computer only); leave this window open meanwhile.
rem With arguments they are passed to the program:  start_openimplant.bat crystal B 35 1e13 --depth 20000 -o out
rem OPENIMPLANT_NO_PAUSE=1: no "press a key" at the end (for unattended use).
setlocal
cd /d "%~dp0"
if not exist "python\python.exe" (
  echo The folder "python" is missing next to this file, so the program cannot start.
  echo Unzip OpenImplant2-portable.zip again, whole, and start from the unzipped folder.
  if "%OPENIMPLANT_NO_PAUSE%"=="" pause
  exit /b 1
)
if "%~1"=="" (
  "python\python.exe" -m openimplant ui
) else (
  "python\python.exe" -m openimplant %*
)
if errorlevel 1 (
  if "%OPENIMPLANT_NO_PAUSE%"=="" pause
  exit /b 1
)
exit /b 0
