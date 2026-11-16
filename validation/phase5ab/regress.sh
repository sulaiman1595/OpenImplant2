#!/bin/bash
# Phase 5ab: tests and default-path regression after the kernel change (f_var = 0 on every earlier path).
cd "$(dirname "$0")/../.." || exit 1
PY=.venv/Scripts/python.exe; L=validation/phase5ab
$PY -m pytest openimplant/tests -q -p no:cacheprovider > $L/pytest.log 2>&1; echo "pytest exit=$?"; tail -1 $L/pytest.log
$PY validation/phase1/determinism.py > $L/regress_determinism.log 2>&1; echo "determinism exit=$?"
$PY validation/phase3/gate3.py > $L/regress_gate3.log 2>&1; echo "gate3 exit=$?"
$PY validation/phase4/gate4.py > $L/regress_gate4.log 2>&1; echo "gate4 exit=$?"
$PY validation/phase4/gate_cascades.py > $L/regress_gate_cascades.log 2>&1; echo "cascades exit=$?"
$PY validation/phase4/gate_kadm.py > $L/regress_gate_kadm.log 2>&1; echo "kadm exit=$?"
# gate_kadm rewrites validation/phase4/kadm_series.npz: keep the new one here, restore the original
cp validation/phase4/kadm_series.npz $L/kadm_series_new.npz; git checkout -- validation/phase4/kadm_series.npz
git status --short validation/phase1 validation/phase3 validation/phase4
# the stopping='hobler' path with f_var = 0 (preset): a cached Phase 5x run (B 5 keV, 0/0, oxide 16 A, no damage) must come out identical
$PY - <<'PYEOF' > $L/regress_preset.log 2>&1
import numpy as np
from openimplant import crystal as C
z = np.load('validation/phase5x/runs/fig4_sims_0_0__preset__ox16.npz')
r = C.implant_si('B', 5, 1e13, tilt=0, twist=0, n_ions=102400, depth=6000, oxide=16.0, damage=False, preset='boron_imsil')
x = r.FIN[r.FIN[:, 4] == 0, 0]
print('preset path (stopping hobler, table imsil, f_var 0), B 5 keV 0/0, 102,400 ions: stopped depths identical to the Phase 5x run: %s' % np.array_equal(x, z['x']))
PYEOF
cat $L/regress_preset.log
