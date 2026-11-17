#!/bin/bash
# Phase 8b, criteria 2-7: the portable zip, unzipped into a NEW folder outside the repository (with a space in the path).
# usage: bash validation/phase8b/check_portable.sh WORK BEFORE 2>&1 | sed "s#$(cygpath -m WORK)#WORK#g; ..." > validation/phase8b/check_portable.log
#   WORK: an empty folder outside the repository; BEFORE: the folder written by validation/phase8a/outputs.py from the
#   repository.  Needs dist/OpenImplant2-portable.zip (python tools/make_portable.py EMBED_ZIP).
REPO="$(pwd)"; W="$1"; BEFORE="$2"; PY="$REPO/.venv/Scripts/python.exe"
mkdir -p "$W/first place" "$W/scripts" "$W/empty"
cp validation/phase8a/outputs.py validation/phase8a/page_check.py "$W/scripts/"
cp third_party/LunaSRIM-main/tests/reference/ArSi/TRIM.IN "$W/scripts/TRIM.IN"
export OPENIMPLANT_NO_PAUSE=1

echo "===== 1. the zip: $(head -n 1 dist/OpenImplant2-portable.zip.files.txt)"
sed -n 2,16p dist/OpenImplant2-portable.zip.files.txt
"$PY" validation/phase8b/inspect_portable.py dist/OpenImplant2-portable.zip

echo
echo "===== 2. unzipped into a new folder with a space in its path; first use"
"$PY" -m zipfile -e dist/OpenImplant2-portable.zip "$W/first place"
A="$W/first place/OpenImplant2-portable"
cd "$A"
echo "--- self-check (first start: compiles)"
t0=$(date +%s); python/python.exe -m openimplant.selfcheck; echo "exit code $?; $(( $(date +%s) - t0 )) s"
echo "--- self-check (second start)"
t0=$(date +%s); python/python.exe -m openimplant.selfcheck | tail -n 1; echo "$(( $(date +%s) - t0 )) s"
echo "--- the same runs as in the repository, with the folder's own Python"
python/python.exe "$W/scripts/outputs.py" "$W/out1" "$W/scripts/TRIM.IN" | grep -v '^[{}]'
"$PY" "$REPO/validation/phase8a/same.py" "$BEFORE" "$W/out1"
echo "--- the page of this copy"
python/python.exe "$W/scripts/page_check.py"

echo
echo "===== 3. isolation: PATH cut down to Windows' own folders, PYTHONPATH pointing at the repository"
WIN="$(cygpath -u "$SYSTEMROOT")"
PATH="$WIN/System32:$WIN" PYTHONPATH="$(cygpath -w "$REPO")" python/python.exe -c "import sys, openimplant, numpy, numba, scipy, lunasrim; print('Python program:', sys.executable); [print(m.__name__, 'from', m.__file__) for m in (openimplant, numpy, numba, scipy, lunasrim)]"
PATH="$WIN/System32:$WIN" PYTHONPATH="$(cygpath -w "$REPO")" python/python.exe -m openimplant.selfcheck | tail -n 1

echo
echo "===== 4. the start file"
BAT="$(cygpath -w "$A/start_openimplant.bat")"
echo "--- start_openimplant.bat crystal ... (arguments passed on)"
cmd.exe //c "$BAT" crystal B 15 5e14 --depth 3000 --tilt 7 --twist 30 --oxide 10 -n 6400 --preset boron_imsil -o out_bat < /dev/null | tail -n 1
for f in profile.csv damage.csv; do cmp -s "$A/out_bat/$f" "$BEFORE/crystal/$f" && echo "$f: identical to the repository's" || echo "$f: DIFFERENT"; done
echo "--- start_openimplant.bat ui --no-browser --port 8791 (started, asked for the page, stopped)"
cmd.exe //c "$BAT" ui --no-browser --port 8791 < /dev/null > "$W/ui.txt" 2>&1 &
for k in $(seq 1 60); do curl -s -o "$W/page.html" http://127.0.0.1:8791/ && break; sleep 1; done
echo "the page answered: $(grep -c '<title>OpenImplant</title>' "$W/page.html") (1 = yes); $(wc -c < "$W/page.html") bytes"
powershell -NoProfile -Command "\$p = (Get-NetTCPConnection -LocalPort 8791 -State Listen -ErrorAction SilentlyContinue | Select-Object -First 1).OwningProcess; if (\$p) { \$q = Get-CimInstance Win32_Process -Filter \"ProcessId=\$p\"; Write-Output ('listening: ' + \$q.Name + ' inside the folder: ' + (\$q.ExecutablePath -like '*first place*')); taskkill /PID \$p /T /F | Out-Null }"
sleep 2
curl -s -m 3 -o /dev/null http://127.0.0.1:8791/ && echo "STILL ANSWERING after the stop" || echo "after the stop: no answer on the port"
powershell -NoProfile -Command "\$n = @(Get-CimInstance Win32_Process | Where-Object { \$_.ExecutablePath -like '*first place*' }).Count; Write-Output ('processes still running from the folder: ' + \$n)"
echo "--- the start file alone in an empty folder (no python folder next to it)"
cp "$A/start_openimplant.bat" "$W/empty/"
cmd.exe //c "$(cygpath -w "$W/empty/start_openimplant.bat")" < /dev/null; echo "exit code: $?"
echo "--- the start file told that the Windows folder is an empty one (as if msvcp140.dll were missing)"
OPENIMPLANT_SYSTEM32="$(cygpath -w "$W/empty")" cmd.exe //c "$BAT" < /dev/null; echo "exit code: $?"

echo
echo "===== 5. the folder moved to another place after its first use"
cd "$W"
mkdir -p "$W/second place"
mv "$A" "$W/second place/moved folder"
cd "$W/second place/moved folder"
python/python.exe -m openimplant.selfcheck | tail -n 1
python/python.exe "$W/scripts/outputs.py" "$W/out2" "$W/scripts/TRIM.IN" | grep -v '^[{}]'
"$PY" "$REPO/validation/phase8a/same.py" "$BEFORE" "$W/out2"
echo "size of the folder after use: $(du -sh . | cut -f1)"
