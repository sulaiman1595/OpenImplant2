#!/bin/bash
# Phase 7, criterion 1: the command line gives the same output before and after the change to __main__.py.
# usage: bash validation/phase7/cli_unchanged.sh DIR_WITH_THE_OUTPUT_SAVED_BEFORE   (before/, before.txt, help_before.txt, help0_before.txt)
B="$1"; PY=.venv/Scripts/python.exe; A="$B/after"
$PY -m openimplant crystal B 15 5e14 --depth 3000 --tilt 7 --twist 30 --oxide 10 -n 6400 --preset boron_imsil -o "$A" > "$B/after.txt" 2>&1
$PY -m openimplant crystal --help > "$B/help_after.txt" 2>&1
$PY -m openimplant --help > "$B/help0_after.txt" 2>&1
for f in profile.csv damage.csv; do cmp -s "$B/before/$f" "$A/$f" && echo "$f: identical" || echo "$f: DIFFERENT"; done
$PY - "$B" <<'PYEOF'
import json, sys, re, numpy as np
b = sys.argv[1]
x = json.load(open(b + '/before/summary.json')); y = json.load(open(b + '/after/summary.json')); x.pop('seconds'); y.pop('seconds')
print('summary.json but for seconds:', 'identical' if x == y else 'DIFFERENT')
p = np.load(b + '/before/damage.npz'); q = np.load(b + '/after/damage.npz')
print('damage.npz arrays:', 'identical' if sorted(p.files) == sorted(q.files) and all(np.array_equal(p[k], q[k]) for k in p.files) else 'DIFFERENT')
cl = lambda t: re.sub(r'in [0-9.]+ s', 'in N s', t).replace('/after ', '/X ').replace('/before ', '/X ')
print('printed text but for time and folder:', 'identical' if cl(open(b + '/before.txt').read()) == cl(open(b + '/after.txt').read()) else 'DIFFERENT')
print('crystal --help:', 'identical' if open(b + '/help_before.txt').read() == open(b + '/help_after.txt').read() else 'DIFFERENT')
import difflib
d = [l for l in difflib.unified_diff(open(b + '/help0_before.txt').read().splitlines(), open(b + '/help0_after.txt').read().splitlines(), lineterm='', n=0) if not l.startswith(('---', '+++', '@@'))]
print('top-level help, changed lines:'); print('\n'.join('   ' + l for l in d))
PYEOF
