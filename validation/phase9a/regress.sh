#!/bin/bash
# Phase 9a: tests and default-path regression after the kernel change (path-length tally behind a switch; OFF by default). Phase 6a script + the old split run.
cd "$(dirname "$0")/../.." || exit 1
PY=.venv/Scripts/python.exe; L=validation/phase9a
strip() { sed "s/([0-9.]* s)//g; s/[0-9.]* s$//; s/in [0-9.]* s//g" "$1"; }
$PY -m pytest openimplant/tests -q -p no:cacheprovider > $L/pytest.log 2>&1; echo "pytest exit=$?"; tail -1 $L/pytest.log
$PY validation/phase1/determinism.py > $L/regress_determinism.log 2>&1; echo "determinism exit=$?"
$PY validation/phase3/gate3.py > $L/regress_gate3.log 2>&1; echo "gate3 exit=$?"
$PY validation/phase4/gate4.py > $L/regress_gate4.log 2>&1; echo "gate4 exit=$?"
$PY validation/phase4/gate_cascades.py > $L/regress_gate_cascades.log 2>&1; echo "cascades exit=$?"
$PY validation/phase4/gate_kadm.py > $L/regress_gate_kadm.log 2>&1; echo "kadm exit=$?"
cp validation/phase4/kadm_series.npz $L/kadm_series_new.npz; git checkout -- validation/phase4/kadm_series.npz
for g in determinism gate3 gate_cascades gate_kadm; do
  echo "$g against validation/phase5bh/regress_$g.log, timings removed, differing lines: $(diff <(strip validation/phase5bh/regress_$g.log) <(strip $L/regress_$g.log) | grep -c '^[<>]')"
done
echo "gate4 against validation/phase5s/gate4_default400.log, timings removed, differing lines: $(diff <(strip validation/phase5s/gate4_default400.log) <(strip $L/regress_gate4.log) | grep -c '^[<>]')"
$PY - > $L/regress_cached.log 2>&1 <<'PYEOF'
import numpy as np
from openimplant import crystal as C
def depths(r):
    return r.FIN[r.FIN[:, 4] == 0, 0]
z = np.load('validation/phase5ax/runs/B15_t4_r30_ox10_div0.250.npz')
r = C.implant_si('B', 15, 1e13, tilt=4.0, twist=30.0, n_ions=409600, depth=5000, oxide=10.0, divergence=0.25, preset='boron_imsil')
print('B 15 keV 1e13, 30 / 4, oxide 10 A, divergence 0.25 (Phase 5ax run): identical %s' % np.array_equal(depths(r), z['x']))
z = np.load('validation/phase5bd/runs/B15_8e15_row0.npz')
r = C.implant_si('B', 15.0, 8e15, twist=0.0, n_ions=819200, depth=5000, preset='boron_imsil', oxide=10.0, divergence=0.25, tilt=0.0)
print('B 15 keV 8e15 on axis, oxide 10 A, damage (Phase 5bd run): identical %s' % np.array_equal(depths(r), z['x']))
z = np.load('validation/phase5ay/runs/BF2_35_1e14_t8_r30_V.npz')
r = C.implant_si('BF2', 35.0, 1e14, tilt=8.0, twist=30.0, bf2_damage='bohmayr', oxide=10.0, divergence=0.25, temperature=253.0, preset='boron_imsil', n_ions=102400, depth=4000)
print('BF2 35 keV 1e14, 8 / 30, model A, 253 K (Phase 5ay run): identical %s' % np.array_equal(depths(r), z['x']))
z = np.load('validation/phase5ba/runs/As180_t2_r22_P_div0.25.npz')
r = C.implant_si('As', 180, 1e14, tilt=2.0, twist=22.0, n_ions=819200, depth=16000, oxide=10.0, divergence=0.25, preset='arsenic_weak')
print('As 180 keV 1e14, tilt 2 / rotation 22, preset (Phase 5ba run): identical %s' % np.array_equal(depths(r), z['x']))
PYEOF
cat $L/regress_cached.log
git status --short validation/phase1 validation/phase3 validation/phase4
$PY - > $L/regress_old_split.log 2>&1 <<'PYEOF'
import os, sys
import numpy as np
sys.path.insert(0, 'validation/phase6a'); sys.path.insert(0, 'validation/phase5a')
import gate6a as G
old = dict(np.load('validation/phase6a/runs/B15_1e13_t4_split_n102400_s3_4.npz'))
new = G.run('B15_1e13_t4', 'split', seed=G.SPLIT_SEED, cache=False)
print('Phase 6a split run of case 3 (fixed depths x 10, 102,400 primary ions, seed (3, 4)) made again: depths, weights, parents, damage identical %s'
      % all(np.array_equal(old[k], new[k]) for k in ('x', 'w', 'p', 'frenkel', 'gen')))
PYEOF
cat $L/regress_old_split.log
