"""Error of the KADM amorphous depth (gate_kadm): the gate value is quantised to the depth
bins (depth/100), so leaving one window out rarely moves it and the jackknife of the binned
value is mostly 0.  Candidate: jackknife (over windows) of the 50 % crossing interpolated
linearly between bin centres.  Compared here with the seed-to-seed spread of the binned
value.   usage: python validation/pc_run/error_check_amorph.py [n_seeds]
"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
from openimplant import crystal as C
from openimplant.validation.compare import jackknife, amorph_crossing

ns = int(sys.argv[1]) if len(sys.argv) > 1 else 10
seeds = [(0, 0)] + [(101 + k, 202 + k) for k in range(ns - 1)]
cases = [('As 50 keV 5e14, 32 windows', dict(ion='As', energy_kev=50, dose=5e14, n_windows=32, depth=3000)),
         ('P 80 keV 2e14, 16 windows', dict(ion='P', energy_kev=80, dose=2e14, n_windows=16, depth=6000)),
         ('P 80 keV 6e14, 16 windows', dict(ion='P', energy_kev=80, dose=6e14, n_windows=16, depth=6000)),
         ('B 15 keV 3e15, 8 windows', dict(ion='B', energy_kev=15, dose=3e15, n_windows=8, depth=3000))]
print('%-28s %9s %9s %9s %9s %9s %7s' % ('case', 'binned', 'sd', 'interp', 'sd', 'mean jk', 'jk/sd'))
for label, kw in cases:
    b, c, e = [], [], []
    for s in seeds:
        r = C.implant_kadm(seed=s, **kw)
        rows = [r.T[w:w + 1, 8, :] for w in range(r.n_windows)]
        v, err = jackknife(lambda a: amorph_crossing(a, r.binw), rows)
        b.append(r.amorphous_depth()); c.append(v); e.append(err)
    b, c, e = map(np.array, (b, c, e))
    print('%-28s %9.1f %9.1f %9.1f %9.1f %9.1f %7.2f    per-run jk: %s' % (label, b.mean(), b.std(ddof=1), c.mean(), c.std(ddof=1), e.mean(), e.mean() / b.std(ddof=1), ' '.join('%.0f' % x for x in e)), flush=True)
