#!/bin/bash
# Phase 7c, criterion 1: `run` and `crystal` give the same output before and after the new sub-command.
# usage: bash validation/phase7c/unchanged.sh DIR   (DIR holds what was saved BEFORE the change, made on the parent
#   commit with the same commands as below: run_before/, run_before.txt, before/, before.txt, help_before.txt,
#   helprun_before.txt, help0_before.txt)
B="$1"; PY=.venv/Scripts/python.exe
$PY -m openimplant run third_party/LunaSRIM-main/tests/reference/ArSi/TRIM.IN -n 2000 -o "$B/run_after" > "$B/run_after.txt" 2>&1
$PY -m openimplant crystal B 15 5e14 --depth 3000 --tilt 7 --twist 30 --oxide 10 -n 6400 --preset boron_imsil -o "$B/after" > "$B/after.txt" 2>&1
$PY -m openimplant crystal --help > "$B/help_after.txt" 2>&1
$PY -m openimplant run --help > "$B/helprun_after.txt" 2>&1
$PY -m openimplant --help > "$B/help0_after.txt" 2>&1
for f in profiles.csv ions.csv; do cmp -s "$B/run_before/$f" "$B/run_after/$f" && echo "run $f: identical" || echo "run $f: DIFFERENT"; done
for f in profile.csv damage.csv; do cmp -s "$B/before/$f" "$B/after/$f" && echo "crystal $f: identical" || echo "crystal $f: DIFFERENT"; done
echo "files of run: $(ls "$B/run_after" | tr '\n' ' ') | files of crystal: $(ls "$B/after" | tr '\n' ' ')"
$PY - "$B" <<'PYEOF'
import json, sys, re, difflib, numpy as np
b = sys.argv[1]
rd = lambda f: open(b + '/' + f).read()
for x, y, name in (('run_before', 'run_after', 'run'), ('before', 'after', 'crystal')):
    p, q = json.loads(rd(x + '/summary.json')), json.loads(rd(y + '/summary.json')); p.pop('seconds'); q.pop('seconds')
    print(name, 'summary.json but for seconds:', 'identical' if p == q else 'DIFFERENT')
p, q = np.load(b + '/before/damage.npz'), np.load(b + '/after/damage.npz')
print('crystal damage.npz arrays:', 'identical' if sorted(p.files) == sorted(q.files) and all(np.array_equal(p[k], q[k]) for k in p.files) else 'DIFFERENT')
cl = lambda t: re.sub(r'in [0-9.]+ s', 'in N s', t).replace('_after', '_X').replace('_before', '_X').replace('/after ', '/X ').replace('/before ', '/X ')
print('run printed text but for time and folder:', 'identical' if cl(rd('run_before.txt')) == cl(rd('run_after.txt')) else 'DIFFERENT')
print('crystal printed text but for time and folder:', 'identical' if cl(rd('before.txt')) == cl(rd('after.txt')) else 'DIFFERENT')
print('crystal --help:', 'identical' if rd('help_before.txt') == rd('help_after.txt') else 'DIFFERENT')
print('run --help:', 'identical' if rd('helprun_before.txt') == rd('helprun_after.txt') else 'DIFFERENT')
d = [l for l in difflib.unified_diff(rd('help0_before.txt').splitlines(), rd('help0_after.txt').splitlines(), lineterm='', n=0) if not l.startswith(('---', '+++', '@@'))]
print('top-level help, changed lines:'); print('\n'.join('   ' + l for l in d))
PYEOF
