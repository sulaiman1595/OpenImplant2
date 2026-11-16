#!/bin/bash
# Phase 5be: tests and default-path regression after adding divergence_model='cone' (engine.beam_directions and its callers;
# no kernel touched).  With the default model, cached runs made before the change must be reproduced exactly.
cd "$(dirname "$0")/../.." || exit 1
PY=.venv/Scripts/python.exe; L=validation/phase5be
$PY -m pytest openimplant/tests -q -p no:cacheprovider > $L/pytest.log 2>&1; echo "pytest exit=$?"; tail -1 $L/pytest.log
$PY validation/phase4/gate4.py > $L/regress_gate4.log 2>&1; echo "gate4 exit=$?"
diff <(sed "s/([0-9.]* s)//" validation/phase5s/gate4_default400.log) <(sed "s/([0-9.]* s)//" $L/regress_gate4.log) > $L/regress_gate4.diff; echo "gate4 against the reference log (validation/phase5s/gate4_default400.log), timings removed, differing lines: $(wc -l < $L/regress_gate4.diff)"
$PY - > $L/regress_cached.log 2>&1 <<'PYEOF'
import numpy as np
from openimplant import crystal as C
def depths(r):
    return r.FIN[r.FIN[:, 4] == 0, 0]
z = np.load('validation/phase5aw/runs/B15_t4_r30_boron_imsil.npz')
r = C.implant_si('B', 15, 1e13, tilt=4.0, twist=30.0, n_ions=102400, depth=5000, preset='boron_imsil')
print('B 15 keV 1e13, 30 / 4, no divergence (Phase 5aw run): identical %s' % np.array_equal(depths(r), z['x']))
z = np.load('validation/phase5ax/runs/B15_t4_r30_ox10_div0.250.npz')
r = C.implant_si('B', 15, 1e13, tilt=4.0, twist=30.0, n_ions=409600, depth=5000, oxide=10.0, divergence=0.25, preset='boron_imsil')
print('B 15 keV 1e13, 30 / 4, oxide 10 A, divergence 0.25 (Phase 5ax run): identical %s' % np.array_equal(depths(r), z['x']))
z = np.load('validation/phase5bd/runs/B15_8e15_row0.npz')
r = C.implant_si('B', 15.0, 8e15, twist=0.0, n_ions=819200, depth=5000, preset='boron_imsil', oxide=10.0, divergence=0.25, tilt=0.0)
print('B 15 keV 8e15 on axis, oxide 10 A, divergence 0.25, damage (Phase 5bd run): identical %s' % np.array_equal(depths(r), z['x']))
z = np.load('validation/phase5ay/runs/BF2_35_1e14_t8_r30_V.npz')
r = C.implant_si('BF2', 35.0, 1e14, tilt=8.0, twist=30.0, bf2_damage='bohmayr', oxide=10.0, divergence=0.25, temperature=253.0, preset='boron_imsil', n_ions=102400, depth=4000)
print('BF2 35 keV 1e14, 8 / 30, model A, 253 K (Phase 5ay run): identical %s' % np.array_equal(depths(r), z['x']))
PYEOF
cat $L/regress_cached.log
