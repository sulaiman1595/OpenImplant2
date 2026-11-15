"""Reference runs for the Gate 1 matrix (untouched lunasrim engine).
usage: make_refs.py <part> <nparts> [seconds per case]"""
import sys, os, json, time
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))
import numpy as np
import openimplant as oi
from openimplant.validation import cases, reference

part, nparts = int(sys.argv[1]), int(sys.argv[2])
budget = float(sys.argv[3]) if len(sys.argv) > 3 else 120.0
out = os.path.join(os.path.dirname(__file__), 'refs')
os.makedirs(out, exist_ok=True)
UNIT = 64
NMAX = 16384
for k, (name, ion, kev, layers, calc, angle) in enumerate(cases.MATRIX):
    if k % nparts != part:
        continue
    npz = os.path.join(out, name + '.npz')
    if os.path.exists(npz):
        continue
    # size the open last layer with a pilot run of the fast engine (geometry only)
    fixed = sum(l[1] for l in layers if isinstance(l, tuple))
    pilot = oi.simulate(cases.trim_input(ion, kev, layers, 1, angle, 1.0e7), n_ions=2000, chunk=UNIT)
    xs = pilot.FIN[pilot.FIN[:, 4] == 0][:, 0]
    deep = float(np.max(xs)) if len(xs) else fixed + 100.0
    if calc == 3:
        width = cases.nice_width(max(1.3 * deep - fixed, 30.0))
    else:
        width = cases.nice_width(max(1.5 * deep - fixed, 50.0))
    ti = cases.trim_input(ion, kev, layers, calc, angle, width, n_ions=NMAX)
    ti.write(os.path.join(out, name + '.TRIM.IN'))
    t0 = time.time()
    res = reference.run_reference(ti, NMAX, unit=UNIT, max_seconds=budget)
    reference.save(res, npz)
    print('%-26s width %-9g ions %5d  %.0f s' % (name, width, res.n_ions, time.time() - t0), flush=True)
