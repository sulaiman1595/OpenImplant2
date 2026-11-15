"""Phase 5b, step 1: how many extra scattering atoms does implant_kadm put in front of the ions?
Interstitials are added as collision partners on top of the full lattice (crystal_kernel, 'interstitial
atoms left by earlier cascades'); inside amorphous cells the lattice partners are randomised but the
frozen interstitials are still added.  Reported per dose: interstitial and vacancy concentration
relative to the atom density N at the profile peak, the share of defect-atom collisions, and the
amorphous fraction there.   usage: python validation/phase5b/diagnose.py [extra Setup kw as k=v]
"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
from openimplant import crystal as C
from openimplant.kernels import crystal_kernel as CK
kw = dict(a.split('=') for a in sys.argv[1:]); kw = {k: (v == 'True' if v in ('True', 'False') else float(v) if v.replace('.', '').isdigit() else v) for k, v in kw.items()}
N = 8 / C.A_SI ** 3 * 1e24
print('extra keywords:', kw)
print('%-16s %8s %6s %10s %10s %10s %12s %10s' % ('implant', 'dose', 'win', 'max I/N', 'max V/N', 'amorph max', 'defect coll.', 'mean depth'))
for ion, kev, depth, doses, nwin in (('B', 15, 6000, (5e14, 2e15, 8e15), 8), ('As', 50, 5000, (1e14, 5e14), 16)):
    for d in doses:
        r = C.implant_kadm(ion, kev, d, n_windows=nwin, depth=depth, **kw)
        s = r.S.sum(0); x = r.stopped_depths()
        g = [np.arange(w * r.ions_per_window, (w + 1) * r.ions_per_window) for w in range(nwin)]
        m = np.array([r.FIN[i][r.FIN[i][:, 4] == 0][:, 0].mean() for i in g])
        print('%-16s %8.0e %6d %10.3f %10.3f %10.2f %11.1f%% %7.0f +- %-3.0f' % ('%s %g keV 7/30' % (ion, kev), d, nwin, r.per_cm3(6).max() / N, r.per_cm3(7).max() / N,
              r.amorphous_fraction().max(), 100 * s[CK.C_KDEFPART] / s[CK.C_NCOLL], x.mean(), m.std(ddof=1) / np.sqrt(nwin)), flush=True)
