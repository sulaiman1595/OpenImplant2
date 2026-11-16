#!/bin/bash
# Phase 5ak: tests and default-path regression after the change of openimplant/crystal.py (prior_damage / prior_rule).
# No kernel was touched.  With the option off, implant_si must give the same stopped depths as cached runs made before.
cd "$(dirname "$0")/../.." || exit 1
PY=.venv/Scripts/python.exe; L=validation/phase5ak
$PY -m pytest openimplant/tests -q -p no:cacheprovider > $L/pytest.log 2>&1; echo "pytest exit=$?"; tail -1 $L/pytest.log
$PY validation/phase4/gate4.py > $L/regress_gate4.log 2>&1; echo "gate4 exit=$?"
diff <(sed "s/([0-9.]* s)//" validation/phase5s/gate4_default400.log) <(sed "s/([0-9.]* s)//" $L/regress_gate4.log)\| s$\|ions/s\|time" validation/phase5s/gate4_default400.log) <(grep -v -i "seconds\| s$\|ions/s\|time" $L/regress_gate4.log) > $L/regress_gate4.diff; echo "gate4 against the reference log (validation/phase5s/gate4_default400.log), differing lines: $(wc -l < $L/regress_gate4.diff)"
$PY - <<'PYEOF' > $L/regress_cached.log 2>&1
import numpy as np
from openimplant import crystal as C
N_SI = 8.0 / C.A_SI ** 3 * 1e24
def depths(r):
    return r.FIN[r.FIN[:, 4] == 0, 0]
z = np.load('validation/phase5aj/runs/fig1c_As50_1.2e13__srim__REF__ox5__div0__n102400.npz')
r = C.implant_si('As', 50, 1.2e13, tilt=0.0, twist=0.0, n_ions=102400, depth=12000, oxide=5.0, divergence=0.0)
print('As 50 keV 1.2e13, default dose model (Phase 5aj run): identical %s' % np.array_equal(depths(r), z['x']))
z = np.load('validation/phase5aj/runs/fig1a_B35_2.3e13__preset__W__ox5__div0__n102400.npz')
r = C.implant_si('B', 35, 2.3e13, tilt=0.0, twist=0.0, n_ions=102400, depth=12000, oxide=5.0, divergence=0.0, preset='boron_imsil', rho_dechannel=2 * N_SI)
print('B 35 keV 2.3e13, preset, weak rule (Phase 5aj run): identical %s' % np.array_equal(depths(r), z['x']))
z = np.load('validation/phase5ai/runs/a_mid_D3_ox10_tw0.npz')
r = C.implant_si('P', 25, 1.2e14, tilt=7.0, twist=0.0, n_ions=102400, depth=8000, oxide=10.0, stopping='hobler', hobler_table='imsil', f_rec=0.8, n_sat=N_SI, rho_dechannel=2 * N_SI)
print('P 25 keV 1.2e14, IMSIL stopping, D3 (Phase 5ai run): identical %s' % np.array_equal(depths(r), z['x']))
PYEOF
cat $L/regress_cached.log
