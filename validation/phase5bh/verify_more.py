"""Phase 5bh, second addendum of METRIC.md: E1-E3, the rotated kernel path against the default path for the SAME (100) wafer.
usage: python validation/phase5bh/verify_more.py
"""
import os, sys
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.join(here, '..', '..'); sys.path.insert(0, root)
from openimplant import crystal as C
NS = 4; allok = True
logf = open(os.path.join(here, 'verify_more.log'), 'w', newline='\n')
def log(s):
    print(s, flush=True); logf.write(s + '\n'); logf.flush()
def stats(d, extra=()):
    return np.array([d.mean(), np.percentile(d, 50), np.percentile(d, 90), np.percentile(d, 99)] + list(extra))
def compare(name, a, b, labels=('mean', '50 %', '90 %', '99 %')):
    global allok
    a = np.array(a); b = np.array(b); d = b.mean(0) - a.mean(0); se = np.sqrt(a.var(0, ddof=1) / NS + b.var(0, ddof=1) / NS)
    ok = (np.abs(d) <= 3 * se) | (np.abs(d) <= 0.005 * np.abs(a.mean(0))); allok = allok and bool(ok.all()); log('   ' + name)
    for q, x, y, dd, s, o in zip(labels, a.mean(0), b.mean(0), d, se, ok):
        log('      %-16s %9.1f | %9.1f | %+7.1f A = %+.2f %% = %.1f standard errors%s' % (q, x, y, dd, 100 * dd / x if x else 0.0, abs(dd) / s if s > 0 else 0.0, '' if o else '   NOT EQUIVALENT'))
def perfect(seed, tilt, twist, **kw):
    F = C.simulate_si('B', 45.0, tilt=tilt, twist=twist, n_ions=51200, thickness=30000.0, preset='boron_imsil', seed=(seed, 0), **kw).FIN
    return stats(F[F[:, 4] == 0, 0])
def dosed(seed, **kw):
    r = C.implant_si('As', 50, 5e14, tilt=7.0, twist=30.0, n_ions=25600, depth=3000, oxide=10.0, seed=(seed, 0), **kw)
    L = r.amorphous_layers(); return stats(r.FIN[r.FIN[:, 4] == 0, 0], [L[0][1] if L else 0.0])
log('Phase 5bh, E1-E3: default path | rotated path describing the same (100) wafer; depths in A; 4 seeds each way')
log(''); log('E1: wafer=(0,1,0), flat=(1,0,1); boron 45 keV, perfect crystal')
compare('tilt 7 / twist 30', [perfect(s, 7.0, 30.0) for s in range(NS)], [perfect(s + 10, 7.0, 30.0, wafer=(0, 1, 0), flat=(1, 0, 1)) for s in range(NS)])
compare('tilt 0', [perfect(s, 0.0, 0.0) for s in range(NS)], [perfect(s + 10, 0.0, 0.0, wafer=(0, 1, 0), flat=(1, 0, 1)) for s in range(NS)])
LAB = ('mean', '50 %', '90 %', '99 %', 'amorphous to')
log(''); log('E2: dose model with 10 A oxide, As 50 keV 5e14, 7 / 30, preset arsenic_weak; wafer=(1,0,0), flat=(0,1,1)')
compare('default rule', [dosed(s, preset='arsenic_weak') for s in range(NS)], [dosed(s + 10, preset='arsenic_weak', wafer=(1, 0, 0), flat=(0, 1, 1)) for s in range(NS)], LAB)
log(''); log("E3: as E2 with dechanneling='interstitial', vacancy_sites='remove' (no preset: default stopping)")
kw = dict(dechanneling='interstitial', vacancy_sites='remove')
compare('interstitial mode', [dosed(s, **kw) for s in range(NS)], [dosed(s + 10, wafer=(1, 0, 0), flat=(0, 1, 1), **kw) for s in range(NS)], LAB)
log(''); log('-> %s' % ('ALL EQUIVALENT' if allok else 'NOT ALL EQUIVALENT'))
