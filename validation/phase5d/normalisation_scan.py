"""Phase 5d: how much the unstated normalisation ("the amorphous concentration" = f x atom density)
moves the layer thickness by Tian's measure.  As 50 keV 7/30, amorphous_is_si=True, Table I settings.
usage: python validation/phase5d/normalisation_scan.py [windows]"""
import os, sys
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, '..', '..'); sys.path.insert(0, root)
sys.path.insert(0, os.path.join(here, '..', 'phase5c'))
from openimplant import crystal as C
nw = int(sys.argv[1]) if len(sys.argv) > 1 else 16
sys.argv = sys.argv[:1]
import rbs_compare as R
xc = (np.arange(100) + 0.5) * R.DEPTH / 100
out = open(os.path.join(here, 'normalisation_scan.log'), 'w', newline='\n')
def log(s):
    print(s, flush=True); out.write(s + '\n')
def prof(r, f, rows=None):
    T = r.T if rows is None else r.T[rows]
    return np.minimum(100.0 * T.sum(0)[6] / (len(T) * r.window_area_cm2 * r.binw * 1e-8) / (f * R.N), 100.0)
log('')
log('thickness (A) for 100 %% = f x atom density of interstitials; RBS 338 +- 12 (1e14), 562 +- 12 (5e14); %d windows' % nw)
log('%-8s' % 'dose' + ''.join('%-22s' % ('f = %.2f' % f) for f in (0.05, 0.10, 0.20, 0.30, 0.50, 1.00)) + 'max I/N')
for dose, ref in ((1e14, 338.0), (5e14, 562.0)):
    r = C.implant_kadm('As', 50, dose, n_windows=nw, depth=R.DEPTH, amorphous_is_si=True)
    row = '%-8.0e' % dose
    for f in (0.05, 0.10, 0.20, 0.30, 0.50, 1.00):
        t = R.thickness(xc, prof(r, f))
        if t is None:
            row += '%-22s' % 'none'; continue
        jk = [R.thickness(xc, prof(r, f, [i for i in range(nw) if i != w])) for w in range(nw)]
        jk = np.array([q[0] for q in jk if q]); e = np.sqrt((len(jk) - 1) / len(jk) * ((jk - jk.mean()) ** 2).sum())
        row += '%-22s' % ('%4.0f +- %-3.0f (z %+5.1f)' % (t[0], e, (t[0] - ref) / np.hypot(e, 12.0)))
    log(row + '%.2f' % (r.per_cm3(6).max() / R.N))
