@echo off
rem OpenImplant: one-time set-up in this folder. Needs Python 3.13 and the internet (the packages are downloaded).
rem It makes the folder .venv here and puts numpy, numba, scipy and lunasrim into it; nothing else on the PC is changed.
rem To remove the program later: delete this folder.
rem For unattended use: set OPENIMPLANT_NO_PAUSE=1 (no "press a key"); OPENIMPLANT_PYTHON=command names the Python to use.
setlocal
cd /d "%~dp0"
set "PY="
if not "%OPENIMPLANT_PYTHON%"=="" (
  set "PY=%OPENIMPLANT_PYTHON%"
  goto check
)
py -3.13 -c "import sys" >nul 2>&1
if not errorlevel 1 (
  set "PY=py -3.13"
  goto check
)
set "PY=python"
:check
%PY% -c "import sys; sys.exit(0 if sys.version_info[:2] == (3, 13) else 1)" >nul 2>&1
if errorlevel 1 (
  echo.
  echo Python 3.13 was not found on this PC, and the program needs exactly this version.
  echo Open https://www.python.org/downloads/windows/ , find "Python 3.13.17" ^(or a later 3.13^), take its
  echo "Windows installer (64-bit)", install it ^(not the newest Python offered on the front page^),
  echo and then double-click install_openimplant.bat again. Nothing was changed.
  goto failed
)
set "RT=%SystemRoot%\System32"
if not "%OPENIMPLANT_SYSTEM32%"=="" set "RT=%OPENIMPLANT_SYSTEM32%"
if not exist "%RT%\msvcp140.dll" (
  echo This PC lacks a part of Windows that the program needs: Microsoft's "Visual C++ Redistributable"
  echo ^(the file msvcp140.dll was not found^). Get "Visual C++ Redistributable for Visual Studio 2015-2022, x64"
  echo from Microsoft: https://aka.ms/vs/17/release/vc_redist.x64.exe , install it, and run this file again.
  if "%OPENIMPLANT_NO_PAUSE%"=="" pause
  exit /b 1
)
if not exist ".venv\Scripts\python.exe" (
  echo Making the folder .venv ...
  %PY% -m venv .venv
  if errorlevel 1 goto broken
)
echo Downloading and installing numpy, numba, scipy, lunasrim ^(a few minutes^) ...
".venv\Scripts\python.exe" -m pip install --disable-pip-version-check -r requirements.txt
if errorlevel 1 goto broken
echo.
echo Checking the installed program ...
".venv\Scripts\python.exe" -m openimplant.selfcheck
if errorlevel 1 (
  echo.
  echo The check found a difference: read the lines above. The program is installed and can be started,
  echo but its numbers may differ from the validated ones.
)
echo.
echo Finished. To use the program, double-click start_openimplant.bat in this folder.
if "%OPENIMPLANT_NO_PAUSE%"=="" pause
exit /b 0
:broken
echo.
echo The set-up did not finish: read the message above ^(often: no internet connection^). You can run this file again.
:failed
if "%OPENIMPLANT_NO_PAUSE%"=="" pause
exit /b 1
