"""Phase 5av: diagnosis of the weak channeling of 10 keV boron at 15-30 deg tilt (validation/phase5av/METRIC.md):
one change at a time, junction depth X_j (depth at 1e18 cm^-3) and maximum concentration.  Runs cached in runs/.
usage: python validation/phase5av/scan.py
"""
import os, sys, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, '..', '..')
sys.path.insert(0, root); sys.path.insert(0, os.path.join(here, '..', 'phase5a'))
import compare as M
from openimplant import crystal as C
RUNS = os.path.join(here, 'runs'); os.makedirs(RUNS, exist_ok=True)
IONS = 51200; NG = 20; BIN = 25.0; DOSE = 5e14; N_SI = C.N_SI_CM3
BASE = dict(preset='boron_imsil')
logf = open(os.path.join(here, 'scan.log'), 'w', newline='\n')
def log(s):
    print(s, flush=True); logf.write(s + '\n'); logf.flush()


def run(tag, tilt, twist, **kw):
    f = os.path.join(RUNS, tag + '.npz')
    if not os.path.exists(f):
        opts = dict(BASE); opts.update(kw); t = time.time()
        r = C.implant_si('B', 10, DOSE, tilt=float(tilt), twist=float(twist), n_ions=IONS, depth=6000, **opts)
        np.savez_compressed(f, x=np.where(r.FIN[:, 4] == 0, r.FIN[:, 0], np.nan)); print('   run %s: %.0f s' % (tag, time.time() - t), flush=True)
    xall = np.load(f)['x']; grp = np.arange(len(xall)) % NG; edges = np.arange(0.0, 6500.0 + BIN, BIN); c = 0.5 * (edges[:-1] + edges[1:])
    def one(sel, nn):
        x = xall[sel]; x = x[np.isfinite(x)]; h = np.histogram(x, edges)[0] * DOSE / (nn * BIN * 1e-8)
        with np.errstate(divide='ignore'):
            y = np.log10(h)
        y[~np.isfinite(y)] = -30.0; q = M.deepest_crossing(c, y, 18.0)
        return np.array([np.nan if q is None else q[0] / 10.0, np.convolve(h, np.ones(3) / 3, mode='same').max()])
    full = one(np.ones(len(xall), bool), len(xall)); jk = np.array([one(grp != g, len(xall) * (NG - 1) / NG) for g in range(NG)])
    return full[0], float(np.sqrt((NG - 1) / NG * np.nansum((jk[:, 0] - np.nanmean(jk[:, 0])) ** 2))), full[1]


def line(label, tag, tilt, twist, **kw):
    xj, e, pk = run(tag, tilt, twist, **kw)
    log('   %-52s X_j %6.1f +- %4.1f nm | maximum %.1e' % (label, xj, e, pk))


log('Phase 5av: B 10 keV, 5e14, boron_imsil, bare, %d ions; measured (Claudio 2004): 15 deg 177 nm / 5.4e19; 30 deg 157 nm / 6.8e19; 0 deg 216 nm / 5.1e19' % IONS)
log(''); log('=== A. tilt near low-index directions')
for tw, tilts in ((0.0, (10.0, 12.0, 14.0, 15.0, 15.8, 17.0, 19.5, 22.0, 25.2, 28.0, 30.0)), (45.0, (11.3, 12.5, 14.0, 15.0, 16.0, 18.4, 22.0, 26.6, 30.0))):
    for t in tilts:
        line('tilt %4.1f, twist %g' % (t, tw), 'A_t%g_tw%g' % (t, tw), t, tw)
log(''); log('=== B. twist at tilt 15')
for tw in (0.0, 2.0, 5.0, 10.0, 22.5, 35.0, 40.0, 43.0, 45.0):
    line('tilt 15, twist %4.1f' % tw, 'A_t15_tw%g' % tw, 15.0, tw)
log(''); log('=== C. beam divergence (standard deviation, deg)')
for tw in (0.0, 22.5):
    for dv in (0.5, 1.0, 2.0):
        line('tilt 15, twist %4.1f, divergence %g' % (tw, dv), 'C_tw%g_div%g' % (tw, dv), 15.0, tw, divergence=dv)
log(''); log('=== D. dose model')
for tw in (0.0, 22.5):
    line('tilt 15, twist %4.1f, no damage' % tw, 'D_tw%g_nodmg' % tw, 15.0, tw, damage=False)
    line('tilt 15, twist %4.1f, weak de-channeling rule' % tw, 'D_tw%g_weak' % tw, 15.0, tw, rho_dechannel=2 * N_SI)
log(''); log('=== E. lattice vibration')
for tw in (0.0, 22.5):
    line('tilt 15, twist %4.1f, 77 K' % tw, 'E_tw%g_77K' % tw, 15.0, tw, temperature=77.0)
log(''); log('=== F. transport options')
for tw in (0.0, 22.5):
    line('tilt 15, twist %4.1f, pmax 2.715 A' % tw, 'F_tw%g_pmax' % tw, 15.0, tw, pmax=C.A_SI / 2)
    line("tilt 15, twist %4.1f, rules 'mcimpl-as-read'" % tw, 'F_tw%g_rules' % tw, 15.0, tw, rules='mcimpl-as-read')
log(''); log('=== G. randomised lattice (amorphous limit of the same kernel)')
line('tilt 15, randomised lattice, no damage', 'G_random', 15.0, 0.0, damage=False, sigma_vib=1.0, pmax=C.A_SI)
