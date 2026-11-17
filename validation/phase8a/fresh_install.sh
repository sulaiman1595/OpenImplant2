#!/bin/bash
# Phase 8a, criteria 4-8: installs the small zip and the wheel into NEW folders outside the repository (with a space in
# the path), each with its own new environment, and compares what they compute with the outputs saved from the repository.
# usage: bash validation/phase8a/fresh_install.sh WORK BEFORE > validation/phase8a/fresh_install.log 2>&1
#   WORK: an empty folder outside the repository; BEFORE: the folder written by outputs.py from the repository.
#   Needs dist/OpenImplant2.zip and the wheel (python tools/make_zip.py --wheel), `py -3.13`, and the internet.
REPO="$(pwd)"; W="$1"; BEFORE="$2"; PY="$REPO/.venv/Scripts/python.exe"
Z="$W/fresh zip"; P="$W/fresh pip"; R="$W/refused"
mkdir -p "$Z" "$P/work" "$P/home" "$R" "$W/scripts"
cp validation/phase8a/outputs.py validation/phase8a/page_check.py "$W/scripts/"
cp third_party/LunaSRIM-main/tests/reference/ArSi/TRIM.IN "$W/scripts/TRIM.IN"
export OPENIMPLANT_NO_PAUSE=1

echo "===== 1. the zip: $(head -n 1 dist/OpenImplant2.zip.files.txt)"
"$PY" -m zipfile -e dist/OpenImplant2.zip "$Z"
cd "$Z/OpenImplant2"
echo "--- install_openimplant.bat (empty input, 30 min limit)"
timeout 1800 cmd.exe //c "$(cygpath -w "$PWD/install_openimplant.bat")" < /dev/null     # by its full name: as a double-click does
echo "exit code of install_openimplant.bat: $?"
echo "--- the same runs as in the repository, with the copy in this folder"
.venv/Scripts/python.exe "$W/scripts/outputs.py" "$W/zip_out" "$W/scripts/TRIM.IN" | grep -v '^[{}]'
"$PY" "$REPO/validation/phase8a/same.py" "$BEFORE" "$W/zip_out"
echo "--- the page of this copy"
.venv/Scripts/python.exe "$W/scripts/page_check.py"
echo "--- size of the installed folder: $(du -sh . | cut -f1)"

echo
echo "===== 2. the install script without Python 3.13 (a launcher name that does not exist)"
"$PY" -m zipfile -e "$REPO/dist/OpenImplant2.zip" "$R"
cd "$R/OpenImplant2"
OPENIMPLANT_PYTHON=no_such_python_command timeout 300 cmd.exe //c "$(cygpath -w "$PWD/install_openimplant.bat")" < /dev/null
echo "exit code: $?; .venv made: $([ -d .venv ] && echo YES || echo no)"

echo
echo "===== 3. the wheel, in a new environment, used from a folder that holds no copy of the program"
cd "$P"
py -3.13 -m venv env
env/Scripts/python.exe -m pip install --disable-pip-version-check -q "$REPO"/dist/openimplant-2.0.0-py3-none-any.whl
echo "pip install exit code: $?"
echo "--- files of the wheel"
"$PY" -m zipfile -l "$REPO"/dist/openimplant-2.0.0-py3-none-any.whl
cd "$P/work"
echo "--- openimplant --help (first lines)"
"$P/env/Scripts/openimplant.exe" --help | head -n 4
echo "--- python -m openimplant.selfcheck"
"$P/env/Scripts/python.exe" -m openimplant.selfcheck
echo "exit code of the self-check: $?"
echo "--- the same runs as in the repository"
"$P/env/Scripts/python.exe" "$W/scripts/outputs.py" "$W/pip_out" "$W/scripts/TRIM.IN" | grep -v '^[{}]'
"$PY" "$REPO/validation/phase8a/same.py" "$BEFORE" "$W/pip_out"
echo "--- the page of the installed copy (home folder set to a temporary one)"
USERPROFILE="$(cygpath -w "$P/home")" HOME="$P/home" "$P/env/Scripts/python.exe" "$W/scripts/page_check.py"
echo "files left in the folder it was used from: $(ls "$P/work" | tr '\n' ' ')"
