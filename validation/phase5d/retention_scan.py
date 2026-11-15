"""Phase 5d: which choices of this implementation move the arsenic amorphous layer (As 50 keV 7/30,
1e14 and 5e14, amorphous_is_si=True) towards the RBS thicknesses of Tian Fig. 2(b) (338 +- 12 A and
562 +- 12 A, validation/phase5c)?  One setting changed at a time; thickness by Tian's measure
(interstitials / 10 % of the atom density, edge line 85-25 % extrapolated to 100 %) and by the
amorphous-cell fraction.  Diagnosis only: nothing is fitted and no default is changed.
usage: python validation/phase5d/retention_scan.py [windows]   (default 16)
"""
import os, sys
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, '..', '..')
sys.path.insert(0, root); sys.path.insert(0, os.path.join(here, '..', 'phase5c'))
from openimplant import crystal as C
sys.argv, argv = sys.argv[:1], sys.argv
import rbs_compare as R                     # importing it re-runs its table (its log is rewritten identically)
nw = int(argv[1]) if len(argv) > 1 else 16
logf = open(os.path.join(here, 'retention_scan.log'), 'w', newline='\n')
def log(s):
    print(s, flush=True); logf.write(s + '\n'); logf.flush()
xc = (np.arange(100) + 0.5) * R.DEPTH / 100
RBS = {1e14: (338.0, 12.0), 5e14: (562.0, 12.0)}
SETTINGS = [('baseline (Tian Table I: r_c 0.24 a, Pa 0.52; cell 2a, flux 1e-3)', {}),
            ('Pa 0.26 (half)', dict(pa=0.26)), ('Pa 0 (as boron)', dict(pa=0.0)),
            ('r_c 0.20 a (as boron)', dict(r_c=0.20)), ('r_c 0.30 a', dict(r_c=0.30)),
            ('amorphisation cell 3a', dict(amorph_cell=3.0)), ('amorphisation cell 4a', dict(amorph_cell=4.0)),
            ('flux 1e-5 A/cm2 (100x longer between ions)', dict(flux=1e-5)), ('flux 1e-1 A/cm2', dict(flux=1e-1)),
            ('window 20a x 20a', dict(window_cells=20)), ('temperature 350 K', dict(temperature=350.0))]

def thick(r, key):
    t = R.thickness(xc, R.measures(r)[key])
    if t is None:
        return None, None
    jk = [R.thickness(xc, R.measures(r, [i for i in range(r.n_windows) if i != w])[key]) for w in range(r.n_windows)]
    jk = np.array([q[0] for q in jk if q]); n = len(jk)
    return t[0], (np.sqrt((n - 1) / n * ((jk - jk.mean()) ** 2).sum()) if n > 1 else np.nan)

log('')
log('As 50 keV 7/30, amorphous_is_si=True, %d windows; thickness (A): I/0.10N | cells; z against RBS (338 +- 12 at 1e14, 562 +- 12 at 5e14)' % nw)
log('%-58s %-44s %-44s' % ('setting', '1e14', '5e14'))
for label, kw in SETTINGS:
    cells = []
    for dose in (1e14, 5e14):
        w = max(4, nw // 4) if kw.get('window_cells') == 20 else nw
        r = C.implant_kadm('As', 50, dose, n_windows=w, depth=R.DEPTH, amorphous_is_si=True, **kw)
        out = []
        for key in ('I/0.10N', 'cells'):
            t, e = thick(r, key)
            out.append('none' if t is None else '%4.0f +- %-3.0f (z %+5.1f)' % (t, e, (t - RBS[dose][0]) / np.hypot(e, RBS[dose][1])))
        cells.append(' | '.join(out))
    log('%-58s %-44s %-44s' % (label, *cells))
