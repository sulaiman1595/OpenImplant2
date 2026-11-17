"""Phase 5bj: boron 15 / 35 / 80 keV along <110> (Cai et al., Fig. 2) on a real (110) wafer, as fixed in
validation/phase5bj/METRIC.md.        usage: python validation/phase5bj/cai_110.py
"""
import os, sys, time
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, '..', '..')
sys.path.insert(0, root); sys.path.insert(0, os.path.join(here, '..', 'phase5a'))
import compare as M
from openimplant import crystal as C
RUNS = os.path.join(here, 'runs'); os.makedirs(RUNS, exist_ok=True)
IONS = 102400; NSUB = 8; DEPTH = {15: 12000, 35: 20000, 80: 34000}; C45 = np.cos(np.pi / 4)
CAND = {'srim': {}, 'preset': dict(preset='boron_imsil')}
THEN = {(15, 'preset'): (57.9, 44.2), (35, 'preset'): (55.9, 50.4), (80, 'preset'): (39.9, 32.2), (35, 'srim'): (-12.6, -15.3), (80, 'srim'): (-20.7, -24.7)}
logf = open(os.path.join(here, 'cai_110.log'), 'w', newline='\n')
def log(s):
    print(s, flush=True); logf.write(s + '\n'); logf.flush()
def run(kev, c):
    f = os.path.join(RUNS, 'B%d_%s.npy' % (kev, c))
    if not os.path.exists(f):
        t = time.time(); r = C.implant_si('B', kev, 1e13, tilt=0.0, twist=0.0, n_ions=IONS, depth=DEPTH[kev], oxide=16.0, damage=False, wafer='110', flat=(0, 0, 1), **CAND[c])
        np.save(f, r.FIN[r.FIN[:, 4] == 0, 0]); print('   run B %d %s: %.0f s' % (kev, c, time.time() - t), flush=True)
    return np.load(f)
state = []
log("Phase 5bj: boron 1e13 along <110>, wafer='110' at normal incidence, oxide 16 A, no damage, %d ions" % IONS)
log('   depth (A) k half-decades below the own maximum: deviation from SIMS now (+- honest error) [then, emulation] | the same depth x cos 45')
for kev in (15, 35, 80):
    d = np.loadtxt(os.path.join(root, 'data', 'cai1999', 'fig2_sims_%dkeV.csv' % kev), delimiter=',', skiprows=2); d = d[np.argsort(d[:, 0], kind='stable')]; dl = {}
    for k in range(1, 9):
        L = d[:, 1].max() - 0.5 * k
        if L < 16.0:
            break
        r = M.deepest_crossing(d[:, 0], d[:, 1], L)
        if r is not None:
            dl[k] = r[0] * 1e4
    ks = sorted(dl); log(''); log('=== B %d keV | SIMS depth at levels %s: %s A' % (kev, ks, ' '.join('%.0f' % dl[k] for k in ks)))
    for c in CAND:
        x = run(kev, c); xmax = DEPTH[kev] + 2000.0
        full = M.sim_levels(x, xmax, ks); sub = [M.sim_levels(x[i::NSUB], xmax, ks) for i in range(NSUB)]; cells = []
        for j, k in enumerate(ks):
            v = full[k]; s = np.array([q[k] for q in sub]); e = s.std(ddof=1) / np.sqrt(NSUB) if np.isfinite(s).all() else float('nan')
            nb = np.count_nonzero(x >= v) if np.isfinite(v) else 0
            if nb < 20:
                cells.append('level %d: no tail' % k); continue
            rel = v / dl[k] - 1; th = THEN.get((kev, c)); t = (' [%+.1f]' % th[j]) if th and j < 2 else ''
            cells.append('level %d: %.0f A, %+.1f +- %.1f %%%s | x cos 45: %+.1f %%' % (k, v, 100 * rel, 100 * e / dl[k], t, 100 * (v * C45 / dl[k] - 1)))
            if c == 'preset':
                state.append(rel)
        log('   %-7s %s' % (c, ' ; '.join(cells)))
state = np.array(state)
log(''); log('preset, all levels: %+.1f to %+.1f %% -> %s' % (100 * state.min(), 100 * state.max(),
    'THE EXCESS STAYS' if state.min() > 0.25 else 'THE EXCESS IS REMOVED' if np.abs(state).max() <= 0.10 else 'mixed'))
